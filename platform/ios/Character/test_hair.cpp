// g++ -std=c++17 -O2 -Wall -Wextra -Werror test_hair.cpp NXHairSprings.cpp -o t && ./t
#include "NXCharacterLook.h"
#include "NXHairSprings.h"
#include <chrono>
#include <cmath>
#include <cstdio>
using namespace nx::character;
static float dist(V3 a, V3 b) { return std::sqrt((a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y)+(a.z-b.z)*(a.z-b.z)); }
int main() {
  static_assert(sizeof(NXVertex) == 72 && sizeof(nx_vec4) == 16 && sizeof(NXFrame) == 224 && sizeof(NXMaterial) == 128 && sizeof(NXToneParams) == 48, "layout"); int bad = 0; const auto check = [&](bool ok, const char* n, float v) { std::printf("%s %s %.4f\n", ok ? "ok  " : "FAIL", n, v); bad += !ok; };
  std::vector<Bone> rest(6); rest[0].position = {0, 1.6f, 0}; for (int i = 1; i < 6; i++) rest[(size_t)i].position = {.09f, 1.6f - .11f * (float)i, .02f};
  for (float fps : {30.f, 60.f, 120.f}) {
    HairSprings h; HairParams p; h.build(rest, 0, {1, 2, 3, 4, 5}, .1f, p); auto pose = rest; const float dt = 1 / fps; for (float t = 0; t < 3; t += dt) { pose[0] = rest[0]; h.update(pose, dt); } check(dist(pose[5].position, rest[5].position) < .02f, "at rest it keeps its shape", dist(pose[5].position, rest[5].position));
    float back = 0, z = 0; for (float t = 0; t < 1.5f; t += dt) { z += 6 * dt; pose[0].position = {0, 1.6f, z}; h.update(pose, dt); back = std::max(back, z + .02f - pose[5].position.z); for (int i = 2; i < 6; i++) if (std::fabs(dist(pose[(size_t)i].position, pose[(size_t)i - 1].position) - .11f) > 1e-3f) bad++; } check(back > .08f && back < .5f, "running at 6 m/s the tips stay behind", back);
    float swing = 0; for (float t = 0; t < 3; t += dt) { h.update(pose, dt); if (t < .5f) swing = std::max(swing, pose[5].position.z - z - .02f); } check(swing > .01f, "stopping throws them forward", swing); check(dist(pose[5].position, {.09f, 1.05f, z + .02f}) < .02f, "and they settle", dist(pose[5].position, {.09f, 1.05f, z + .02f}));
    h.setWind({1.15f, .05f, .55f}); float lo = 9, hi = -9; for (float t = 0; t < 8; t += dt) { h.update(pose, dt); lo = std::min(lo, pose[5].position.x); hi = std::max(hi, pose[5].position.x); } check(hi - lo > .002f && hi - lo < .12f, "the breeze moves them", hi - lo);
    const Sphere s{{.09f, 1.15f, z + .06f}, .08f}; for (float t = 0; t < 2; t += dt) h.update(pose, dt, &s, 1); float in = 1; for (int i = 2; i < 6; i++) in = std::min(in, dist(pose[(size_t)i].position, s.centre)); check(in > .072f, "a shoulder keeps them out", in);
  }
  HairSprings h; HairParams p; for (int k = 0; k < 8; k++) h.build(rest, 0, {1, 2, 3, 4, 5}, .1f, p); auto pose = rest; const auto t0 = std::chrono::steady_clock::now(); for (int i = 0; i < 20000; i++) h.update(pose, 1 / 60.f); std::printf("40 bones: %.4f ms a frame on this machine\n", std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count() / 20000);
  return bad;
}
