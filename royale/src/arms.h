#pragma once
// Hands on a weapon. Runs after the clips and the legs: turns the trunk to where she aims, puts the weapon at the shoulder (or low and across the body), then both arms reach it (two-bone IK)
// and the fingers close. Works the same standing, running, crouched and prone, so no weapon needs clips of its own.
#include "animation/Animator.h"
#include "animation/PoseTools.h"
#include <array>
#include <vector>
namespace royale {
using namespace nx;
#include "arms.inc"
struct ArmsIn { int item=-1; bool ready=false; Vec3 aim{0,0,1}; float turn=0;   /* aim: skeleton space; turn: how far the chest must turn when not ready (legs that run sideways) */ float reload=0, kick=0, swing=0, draw=0; int from=7, to=7, fromSlot=3, toSlot=3, pack=-1; bool pick=false;   /* draw: changing arms, 0..1: half to put `from` away, half to take `to` (7: bare hands); pick: `to` comes from the ground */ float dt=0, run=0, lean=0;   /* run: 0 walking, 1 at full speed */   /* lean: of the trunk while running, radians */ };
class Arms {
public:
  void setup(const anim::Skeleton& sk); void pose(anim::Pose& p,const ArmsIn& in); const anim::BoneXform& gun()const{ return gun_; } const anim::BoneXform& magazine(int& where)const{ where=magAt_; return mag_; }      // where: 0 in its place, 1 in the free hand, 2 out of sight
  bool holds()const{ return item_>=0&&ok_; } const anim::BoneXform& back()const{ return back_; } anim::BoneXform stowed(int item,int slot,int pack)const;      // where an arm waits: across the back, the pistol on the thigh
        // skeleton space; back: between the shoulder blades
private:
  struct Side { int shoulder=-1, arm=-1, fore=-1, hand=-1; Quat handBind; Vec3 fingers, palm, thumb; std::vector<std::pair<int,Quat>> closed; }; void reach(anim::Pose& p,const Side& s,Vec3 wrist,const Quat& hand,Vec3 pole,float w);
  const anim::Skeleton* sk_=nullptr; bool ok_=false; Side r_, l_; int spine_[3]={-1,-1,-1}, neck_=-1, head_=-1; Quat headBind_, chestBind_; anim::GlobalPose g_; anim::BoneXform gun_, back_, mag_; int magAt_=0; Vec3 left0_{}; float env_=0, lastQ_=0, jolt_=0; bool chain_=false, wasLoading_=false; int thigh_=-1, foot_[2]={-1,-1}; float run_=0, swing_=0, course_=0; Vec3 at_{}, atV_{}, nose_{0,0,1}, noseV_{}; bool sprung_=false; void loose(anim::Pose& p,const Side& s,float curl); Quat thighBind_; int item_=-1; float ready_=0, held_=0, kick_=0;
};
}
