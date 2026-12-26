#pragma once
// The body in the air: belly to the ground with arms and legs open, head down in a dive, or hanging from the parachute with a hand on each side. Runs after the clips and replaces them while it lasts.
#include "animation/Animator.h"
#include "animation/PoseTools.h"
#include <array>
namespace royale {
using namespace nx;
struct FlyIn { bool fall=false, chute=false; float dive=0, bank=0, pitch=0, dt=0; };
class FlyPose {
public:
  void setup(const anim::Skeleton& sk); void pose(anim::Pose& p,const FlyIn& in); int chest()const{ return trunk_[3]; }
private:
  const anim::Skeleton* sk_=nullptr; bool ok_=false; std::array<int,6> trunk_{}; struct Limb { int b=-1; Vec3 bind; Quat q; }; std::array<std::array<Limb,4>,2> limb_; std::array<Quat,6> bindQ_; anim::GlobalPose g_; float w_=0, fall_=0, dive_=0, time_=0;      // limb: arm, forearm, thigh, shin; side 0 right
};
}
