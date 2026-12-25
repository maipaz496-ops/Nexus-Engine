#pragma once
// Locomotion driver: runs the state machine and the procedural layer of a character that owns a private clip pack (AnimationController::loco.enabled).
//   ground   Idle (+ an idle variation after some seconds) <-> Loco (walk / run / sprint tree) -> RunStop -> Idle
//            the tree is phase synced and its playback rate follows the real speed: feet travel exactly as far as the body
//   jump     JumpUp -> Air -> Fall -> LandSoft | LandHard (by impact speed) | LandRun (moving, enters the run cycle in phase) | Loco (walking)
//   on top   lean into acceleration and turns, head towards the camera's view, two-bone leg IK (feet on kerbs and slopes while standing, landing dip,
//            feet lifted instead of dragged while a stop blends in)
// The controller only supplies the states and the blend tree; every transition is decided here from the physics velocity.
#include "Animator.h"
#include "PoseTools.h"
namespace nx::anim {
struct LocomotionInput {
  float dt=0; Vec3 velocity{}; bool character=false, grounded=true, swimming=false; float bodyYaw=0;   // world velocity (m/s), heading of the model's +Z (yawOf)
  bool hasView=false; Vec3 viewDir{};                                                                 // where the camera looks (world)
  BoneXform root;                                                                                     // skeleton space -> world
  bool footHit[2]={false,false}; float footGround[2]={0,0};                                           // ground under each foot, metres above the character's feet
};
class Locomotion {
public:
  enum St { Idle, IdleB, Loco, RunStop, JumpUp, Air, Fall, LandSoft, LandHard, LandRun, kCount };
  static const char* name(St s);
  Locomotion(const Skeleton& sk,const LocoDesc& d);
  void drive(Animator& an,const LocomotionInput& in);     // before Animator::update
  void post(Pose& pose);                                  // after the clips (Animator::postProcess)
  // Another stance (crouched, prone, driving...) takes the state machine away and gives it back: while away only `state` plays, without the procedural layer.
  void leave(Animator& an,const std::string& state,float fade){ away_=true; an.crossFadeToState(0,state,fade); } void back(Animator& an,float speed,float fade){ away_=false; first_=true; s_=peak_=speed; a_=0; airT_=minVy_=0; haveFoot_=false; go(an,speed>.5f?Loco:Idle,fade,speed>.5f?.72f:0.f); } bool away()const{ return away_; }
  St state()const{ return st_; } float speed()const{ return s_; } float rate()const{ return rate_; }
  Vec3 footModel(int side)const{ return foot_[side]; }     // ankle position of the last pose, skeleton space
  bool wantsGround()const{ return st_!=JumpUp&&st_!=Air&&st_!=Fall&&s_<.6f; }
  bool footIK=true;
private:
  void go(Animator& an,St s,float fade,float phase=0.f);
  void leg(Pose& p,int side,Vec3 target);
  const Skeleton& sk_; LocoDesc d_; St st_=Idle; float s_=0, a_=0, lat_=0, yaw_=0, yawRate_=0, peak_=0, airT_=0, minVy_=0, idleT_=0, nextVar_=7.f, rate_=1, stT_=0; int var_=0; bool first_=true, away_=false;
  float leanP_=0, leanR_=0, lookY_=0, lookP_=0, lookW_=0, dip_=0, dipV_=0, off_[2]={0,0}, ikW_=0, lift_[2]={0,0}; Vec3 foot_[2]{}, footW_[2]{}; bool haveFoot_=false;
  LocomotionInput in_; GlobalPose g_; int hips_=-1, chest_=-1, neck_=-1, head_=-1, up_[2], lo_[2], an_[2]; Quat headBind_{}; int pGait_=-1, pRate_=-1, pLand_=-1; bool ok_=false;
};
}
