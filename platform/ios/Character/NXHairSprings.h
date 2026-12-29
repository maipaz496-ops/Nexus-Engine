// NEXUS ENGINE - light springs for the bones of the hair: inertia, damping, gravity, wind, and spheres she does not let the locks through. No heap after build(), about 0.01 ms for 40 bones.
#pragma once
#include <cstddef>
#include <vector>
namespace nx::character {

struct V3 { float x = 0, y = 0, z = 0; };
struct Q4 { float x = 0, y = 0, z = 0, w = 1; };
struct Bone { V3 position; Q4 rotation; };      // in the world

struct HairParams {
  float stiffness = 90.f;       // 1/s2 at the root: how strongly a lock returns to its modelled shape
  float tipSoftness = .55f;     // the last joint keeps (1 - this) of the stiffness
  float damping = 7.f;          // 1/s
  float gravity = 2.2f;         // m/s2; the modelled shape already hangs, so far less than 9.8
  float inertia = .85f;         // 0 = glued to the head, 1 = stays behind like free hair
  float wind = 1.f;             // share of the wind that moves it
  float maxAngle = 48.f;        // degrees away from the modelled shape, for each joint
  float radius = .012f;         // half the thickness of a lock, m
};
struct Sphere { V3 centre; float radius; };

class HairSprings {
public:
  // `joints`: indices in the skeleton from root to tip; the first one hangs from `parent` (the head). `rest`: the pose of the whole skeleton in which the hair was modelled. `tip`: length of the last bone.
  void build(const std::vector<Bone>& rest, int parent, const std::vector<int>& joints, float tip, const HairParams& p);
  void setWind(V3 metresPerSecond, float gusts = .45f) { wind_ = metresPerSecond; gusts_ = gusts; }      // afternoon by the sea: {1.15, .05, .55}
  // After the animation and before the skin matrices: reads the parents from `pose` and writes the rotation and position of the hair bones. `spheres`: head, neck, shoulders, chest.
  void update(std::vector<Bone>& pose, float dt, const Sphere* spheres = nullptr, size_t count = 0);
  void reset() { fresh_ = true; }      // after a teleport (a jump of more than a metre resets by itself)
private:
  struct Joint { int bone, up; V3 offset, axis; Q4 turn; float length, stiffness; V3 x, v; };      // offset, turn: to the bone above; axis: towards the end of this bone, in its own space; x, v: the end of the bone, in the world
  struct Chain { size_t first, n; HairParams p; V3 last; };
  std::vector<Joint> j_; std::vector<Chain> c_; V3 wind_{}; float gusts_ = .45f, time_ = 0; bool fresh_ = true;
};
}
