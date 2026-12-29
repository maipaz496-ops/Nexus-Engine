#include "FaceLife.h"
namespace nx::anim {
static float ease(float t){ t=clamp01(t); return t*t*(3.f-2.f*t); }
float FaceLife::rnd(float a,float b){ s_^=s_<<13; s_^=s_>>17; s_^=s_<<5; return a+(b-a)*((float)(s_>>8)*(1.f/16777216.f)); }
FaceLife::FaceLife(const Skeleton& sk,uint32_t seed):sk_(sk),s_(seed*2654435761u|1u){
  const char* sd[2]={"L","R"}; for(int i=0;i<2;i++){ lid_[i]=sk.find(std::string("face_lid_")+sd[i]); fold_[i]=sk.find(std::string("face_fold_")+sd[i]); eye_[i]=sk.find(std::string("face_eye_")+sd[i]); mouth_[i]=sk.find(std::string("face_mouth_")+sd[i]); }
  wait_=rnd(1.f,3.f); hold_=rnd(.5f,1.5f); }
void FaceLife::update(Pose& pose,const BoneXform& root,float dt){
  if(empty()) return; if(!(dt>0.f)) dt=0.f; dt=std::min(dt,.25f); time_+=dt; if(time_>1256.f) time_-=1256.637f;
  if(dt>0.f){ const Vec3 d=root.t-last_; const float v=have_?std::sqrt(d.x*d.x+d.z*d.z)/dt:0.f; last_=root.t; have_=true; still_=v>.25f?0.f:std::min(still_+dt,10.f);
    // blink: every 2.5 - 6 s, one in six is double; the shut frame is always shown, however long the frame is
    if(t_<0.f){ c_=0.f; if((wait_-=dt)<=0.f) t_=0.f; }
    else { const float a=t_; t_+=dt; c_=a<kClose?(t_<kClose?ease(t_/kClose):1.f):1.f-ease((t_-kClose)/kOpen);
      if(t_>=kClose+kOpen&&a>=kClose){ t_=-1.f; c_=0.f; again_=!again_&&rnd(0,1)<1.f/6.f; wait_=again_?.08f:rnd(2.5f,6.f); } }
    // glances: quick jump, then hold; mostly back towards the middle
    if((hold_-=dt)<=0.f){ const float k=rnd(0,1)<.35f?.15f:1.f; yawTo_=rnd(-3.f,3.f)*k*kPi/180.f; pitchTo_=rnd(-1.2f,1.6f)*k*kPi/180.f; hold_=rnd(.5f,2.6f); }
    const float e=expStep(dt,.018f); yaw_+=(yawTo_-yaw_)*e; pitch_+=(pitchTo_-pitch_)*e;
    const float want=still_>.8f?.62f+.38f*std::sin(time_*.45f):.12f; smile_+=(want-smile_)*expStep(dt,.7f); }
  const float shut=clamp01(c_+std::max(0.f,pitch_)*.8f*(1.f-c_)); const size_t n=pose.size(); auto ok=[&](int b){ return b>=0&&(size_t)b<n; };
  for(int i=0;i<2;i++){
    if(ok(lid_[i])) pose.local[(size_t)lid_[i]].r=(sk_.bone(lid_[i]).bind.r*Quat::fromAxisAngle({1,0,0},shut*kLidClosed)).normalized();
    if(ok(fold_[i])){ const BoneXform& b=sk_.bone(fold_[i]).bind; BoneXform& o=pose.local[(size_t)fold_[i]]; o.r=(b.r*Quat::fromAxisAngle({1,0,0},shut*kLidClosed)).normalized(); o.t=b.t+b.r.rotate({0,0,-kFold*shut}); }
    if(ok(eye_[i])){ const BoneXform& b=sk_.bone(eye_[i]).bind; BoneXform& o=pose.local[(size_t)eye_[i]]; o.r=(b.r*Quat::fromAxisAngle({0,1,0},yaw_)*Quat::fromAxisAngle({1,0,0},pitch_)).normalized(); o.t=b.t+b.r.rotate({0,0,-kSink*std::min(1.f,shut*2.f)}); }
    if(ok(mouth_[i])){ const BoneXform& b=sk_.bone(mouth_[i]).bind; pose.local[(size_t)mouth_[i]].t=b.t+b.r.rotate(Vec3{i?-.0011f:.0011f,.0019f,-.0008f}*(smile_*cheer)); } } }
}
