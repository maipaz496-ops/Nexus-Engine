#pragma once
// Secondary motion: every bone whose name starts with "spring_" hangs from its animated parent as a damped spring (hair, jacket tails, straps).
//   spring_hair_*   stiff, spring_jacket_* medium, spring_strap_* loose, anything else medium. Chains follow the bone hierarchy (…_1 -> …_2 -> …_3).
// The rest shape is the animated pose itself (gravity is relative to the bind pose), so a character that stands still looks exactly as modelled.
// Implicit integration in fixed-size sub-steps: stable at any frame rate. The swing is limited and the bones are kept out of the head, chest and thighs
// (a bone that is modelled inside such a volume keeps its own distance). A teleport or a long pause resets the chains.
#include "PoseTools.h"
namespace nx::anim {
struct SpringParams { float stiffness=220.f, damping=14.f, gravity=5.f, drag=.12f, wind=.6f, limitDeg=35.f; };   // stiffness 1/s², damping 1/s, gravity / wind m/s², drag: share of the travel speed felt as air
class SpringBones {
public:
  explicit SpringBones(const Skeleton& sk);
  bool empty()const{ return j_.empty(); } size_t count()const{ return j_.size(); }
  static SpringParams defaults(const std::string& boneName);
  void setParams(const std::string& prefix,const SpringParams& p);      // every bone whose name starts with `prefix`
  void reset(){ fresh_=true; }
  // Simulates `dt` seconds and writes the local rotations of the spring bones. `root` = skeleton space -> world.
  void update(Pose& pose,const BoneXform& root,float dt);
  float maxAngleDeg()const{ return maxAngle_; }                           // largest swing of the last update
private:
  struct Joint { int bone, parent; int par; /* index in j_ of the parent joint, -1 = driven by the animation */ Vec3 axis; float len; SpringParams p; Vec3 bindDown; Vec3 x{}, v{}, hp{}; Vec3 h0{}; Quat q0{}; float r[8]; float seed; };
  struct Col { int a, b; Vec3 oa, ob; float r; Vec3 wa{}, wb{}; };        // capsule between two bones (a==b: sphere)
  const Skeleton& sk_; std::vector<Joint> j_; std::vector<Col> c_; GlobalPose g_; Vec3 lastRoot_{}; float time_=0, maxAngle_=0; bool fresh_=true;
};
}
