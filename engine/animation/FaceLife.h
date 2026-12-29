#pragma once
// Life in the face without clips or morph targets: blinks, small eye movements and a hint of smile, written on the optional bones
//   face_lid_L/R    turn about their own +X: kLidClosed = shut (the weights of the head are made for that angle)
//   face_fold_L/R   optional, the same turn plus kFold backwards: carries the eyeliner strip, which starts out on the thick fold over the eye
//   face_eye_L/R    turn about X / Y (a glance of a few degrees) and sink a little behind the closing lid
//   face_mouth_L/R  corners of the mouth, moved by millimetres
// Runs after the clips, starts from the bind pose of those bones, never allocates and is deterministic for a given seed.
#include "PoseTools.h"
namespace nx::anim {
class FaceLife {
public:
  static constexpr float kLidClosed=46.f*kPi/180.f, kClose=.070f, kOpen=.130f, kSink=.0016f, kFold=.006f;
  explicit FaceLife(const Skeleton& sk,uint32_t seed=1);
  bool empty()const{ return lid_[0]<0&&lid_[1]<0; }
  // `root` = skeleton space -> world: its speed tells idle from moving.
  void update(Pose& pose,const BoneXform& root,float dt);
  void blink(){ if(t_<0) t_=0; }
  float lid()const{ return c_; } float smile()const{ return smile_; } float cheer=1;      /* how much of that smile this person has: 0 stays serious */
  float gazeYaw()const{ return yaw_; } float gazePitch()const{ return pitch_; }   // 0 open .. 1 shut; 0..1; radians
private:
  float rnd(float a,float b);
  const Skeleton& sk_; int lid_[2], fold_[2], eye_[2], mouth_[2]; uint32_t s_;
  float t_=-1, wait_=2, hold_=1, c_=0, yaw_=0, pitch_=0, yawTo_=0, pitchTo_=0, smile_=0, still_=0, time_=0; bool again_=false, have_=false; Vec3 last_{};
};
}
