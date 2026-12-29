#include "NXHairSprings.h"
#include <algorithm>
#include <cmath>
namespace nx::character {
namespace {
V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
V3 operator*(V3 a, float k) { return {a.x * k, a.y * k, a.z * k}; }
float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
float length(V3 a) { return std::sqrt(dot(a, a)); }
V3 unit(V3 a) { const float l = length(a); return l > 1e-6f ? a * (1.f / l) : V3{0, -1, 0}; }
Q4 operator*(Q4 a, Q4 b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
Q4 inverse(Q4 q) { return {-q.x, -q.y, -q.z, q.w}; }
V3 rotate(Q4 q, V3 v) { const V3 u{q.x, q.y, q.z}, t = cross(u, v) * 2.f; return v + t * q.w + cross(u, t); }
Q4 between(V3 a, V3 b) { const float d = dot(a, b); if (d < -.9999f) return {1, 0, 0, 0}; const V3 c = cross(a, b); const float s = std::sqrt((1 + d) * 2); return {c.x / s, c.y / s, c.z / s, s * .5f}; }
}

void HairSprings::build(const std::vector<Bone>& rest, int parent, const std::vector<int>& joints, float tip, const HairParams& p) {
  const size_t first = j_.size(), n = joints.size(); int up = parent;
  for (size_t i = 0; i < n; i++) {
    const Bone &a = rest[(size_t)up], &b = rest[(size_t)joints[i]]; const V3 end = i + 1 < n ? rest[(size_t)joints[i + 1]].position : b.position + unit(b.position - a.position) * tip; const float t = n > 1 ? (float)i / (float)(n - 1) : 0.f;
    j_.push_back({joints[i], up, rotate(inverse(a.rotation), b.position - a.position), unit(rotate(inverse(b.rotation), end - b.position)), inverse(a.rotation) * b.rotation, std::max(length(end - b.position), .005f), p.stiffness * (1 - p.tipSoftness * t), end, {}}); up = joints[i];
  }
  c_.push_back({first, n, p, rest[(size_t)parent].position}); fresh_ = true;
}

void HairSprings::update(std::vector<Bone>& pose, float dt, const Sphere* spheres, size_t count) {
  if (dt <= 0 || c_.empty()) return;
  const int steps = std::clamp((int)std::ceil(std::min(dt, .1f) * 120.f), 1, 6); const float h = std::min(dt, .1f) / (float)steps; time_ += dt; bool fresh = fresh_; fresh_ = false;
  for (const Chain& c : c_) if (length(pose[(size_t)j_[c.first].up].position - c.last) > 1.f) fresh = true;
  for (size_t k = 0; k < c_.size(); k++) {
    Chain& c = c_[k]; const Bone& head = pose[(size_t)j_[c.first].up]; const V3 carried = (head.position - c.last) * ((1 - c.p.inertia) / (float)steps), from = c.last, way = head.position - c.last; c.last = head.position; const float limit = std::cos(c.p.maxAngle * 3.14159265f / 180.f);
    const float g = 1.f + gusts_ * (.65f * std::sin(time_ * 1.9f + (float)k * .8f) + .35f * std::sin(time_ * 4.7f + (float)k * 2.1f)); const V3 push = wind_ * (g * c.p.wind);
    for (int s = 1; s <= steps; s++) {
      Bone up{fresh ? head.position : from + way * ((float)s / (float)steps), head.rotation};
      for (size_t i = c.first; i < c.first + c.n; i++) {
        Joint& q = j_[i]; const V3 root = up.position + rotate(up.rotation, q.offset); const Q4 still = up.rotation * q.turn; const V3 goal = rotate(still, q.axis), aim = root + goal * q.length;
        if (fresh) { q.x = aim; q.v = {}; }
        q.x = q.x + carried; const V3 air = push - q.v; V3 a = (aim - q.x) * q.stiffness + air * (.40f * c.p.wind * length(air)) + V3{0, -c.p.gravity, 0};
        q.v = (q.v + a * h) * (1.f / (1.f + c.p.damping * h)); const V3 before = q.x; q.x = q.x + q.v * h;
        for (size_t b = 0; b < count; b++) { const V3 d = q.x - spheres[b].centre; const float r = spheres[b].radius + c.p.radius, l = length(d); if (l < r) q.x = spheres[b].centre + unit(d) * r; }
        V3 dir = unit(q.x - root); const float cs = dot(dir, goal); if (cs < limit) { const V3 side = unit(dir - goal * cs); dir = goal * limit + side * std::sqrt(1 - limit * limit); }      // never folds over
        q.x = root + dir * q.length; if (!fresh) q.v = q.v + (q.x - before - q.v * h) * (.9f / h);      // what the length and the body took away is taken from the speed as well
        up = {root, between(goal, dir) * still}; if (s == steps) pose[(size_t)q.bone] = up;
      }
    }
  }
}
}
