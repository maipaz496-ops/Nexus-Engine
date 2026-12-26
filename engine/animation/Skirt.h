#pragma once
// A skirt without a cloth solver at run time. The dress was simulated as cloth walking, running, crouching and sitting (tools/animation/falda); what it did was summed up in a cage of
// bones "skirt_00" ... around the hips, children of Hips, that slide with the direction of the two thighs. Any pose drives it, whoever wrote it: clips, blends, the seat of a car.
#include "PoseTools.h"
namespace nx::anim {
class Skirt {
public:
  explicit Skirt(const Skeleton& sk);                      // does nothing unless the skeleton carries the cage
  bool empty()const{ return bone_.empty(); }
  void update(const Skeleton& sk,Pose& pose,const GlobalPose& g)const;   // g: globals of `pose`; writes only the bones of the cage
private:
  std::vector<int> bone_; std::vector<Vec3> at_; int hips_=-1, thigh_[2]={-1,-1}, knee_[2]={-1,-1}; Vec3 down_[2]; Quat hipsBind_;
};
}
