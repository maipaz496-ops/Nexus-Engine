#include "player.h"
namespace royale {
namespace { float wrap(float a){ return std::remainder(a,2*kPi); } }
bool Player::create(phys::PhysicsWorld& w,Vec3 feet,uint64_t id,std::string& err){
  phys::CharacterDesc d; d.position=feet; d.radius=.29f; d.height=heightOf(Stance::Stand); d.stepOffset=.38f; d.slopeLimitDeg=46; d.layer=kBodies; d.userData=id; d.pushPower=.6f; cc_=std::make_unique<phys::CharacterController>(w,d,&err); before_=feet; return cc_->valid(); }
void Player::teleport(Vec3 f,float h){ cc_->teleport(f); before_=f; heading_=h; pace_=turn_=fall_=landed_=0; run_={}; facing_=false; if(cc_->setHeight(heightOf(Stance::Stand))) stance_=Stance::Stand; }
void Player::step(float dt,const Input& in,float yaw,const RulesOut& can,bool facing){
  // ---- stance: changes only on the ground and only when the new body fits (no standing up inside the tunnel)
  const bool low=stance_!=Stance::Stand; if(in.stance>=0&&cc_->grounded()&&can.alive){ const Stance s=(Stance)in.stance; if(cc_->setHeight(heightOf(s))) stance_=s; }
  if(low&&!cc_->grounded()){ air_+=dt; if(air_>.35f&&cc_->setHeight(heightOf(Stance::Stand))) stance_=Stance::Stand; } else air_=0;
  if(in.jump&&can.alive){ if(low){ if(cc_->setHeight(heightOf(Stance::Stand))) stance_=Stance::Stand; } else cc_->jump(can.jumpSpeed); }        // from the ground the button first stands up
  // ---- momentum: she turns with an eased rate and walks where she faces
  const Vec3 ahead{-std::sin(yaw),0,-std::cos(yaw)}, right{std::cos(yaw),0,-std::sin(yaw)}; Vec3 to=ahead*in.moveY+right*in.moveX; const float push=std::min(1.f,length(to)); const bool moving=push>.08f&&can.alive, air=!cc_->grounded(); float want=0, diff=0;
  if(moving){ diff=wrap(std::atan2(-to.x,-to.z)-heading_); want=can.maxSpeed*(stance_==Stance::Stand&&push<.62f?.42f*push/.62f:1.f); const float a=std::fabs(diff); want*=a<.8f?1.f:std::max(.15f,1.f-(a-.8f)*.62f); } sprinting_=in.sprint&&can.canSprint&&moving&&stance_==Stance::Stand&&!facing;
  if(speed_<pace_*.5f&&pace_>1.f) pace_+=(speed_-pace_)*std::min(1.f,dt*10.f);                                                              // against a wall: no running on the spot
  if(facing!=facing_){ if(!facing&&pace_>.6f){ const float m=std::atan2(-run_.x,-run_.z); if(std::fabs(wrap(m-heading_))<1.9f) heading_=m; else pace_*=.3f; } facing_=facing; turn_=0; }
  if(facing){                                                             // chest to the view; the course is free, backwards and sideways a little slower
    const float d=wrap(yaw-heading_), most=stance_==Stance::Prone?5.f:16.f; heading_=wrap(heading_+std::clamp(d*(1.f-std::exp(-dt*22.f)),-most*dt,most*dt)); const float l=std::max(1e-4f,length(to)), full=can.maxSpeed*(in.moveY<-.3f*l?.72f:1.f); const Vec3 want=moving?to*(std::min(1.f,push/.62f)*full/l):Vec3{}, gap=want-run_; const float g=length(gap), step=(moving?15.f:18.f)*(air?.22f:1.f)*dt; run_=g>step?run_+gap*(step/g):want; pace_=length(run_); }
  else {
  const float most=(stance_==Stance::Prone?2.4f:stance_==Stance::Crouch?7.f:10.f)*(air?.3f:1.f), rate=std::clamp(diff*12.f,-most,most); turn_+=(rate-turn_)*(1.f-std::exp(-dt/.045f)); if(!moving) turn_*=std::exp(-dt/.04f); float st=turn_*dt; if(moving&&std::fabs(st)>std::fabs(diff)&&st*diff>0) st=diff; heading_=wrap(heading_+st);
  const float up=stance_==Stance::Stand?14.f:9.f, down=stance_==Stance::Stand?17.f:12.f, k=air?.22f:1.f; pace_+=std::clamp(want-pace_,-down*k*dt,up*k*dt); if(pace_<.01f) pace_=0; run_=Vec3{-std::sin(heading_),0,-std::cos(heading_)}*pace_; }
  // ---- the step itself
  before_=cc_->position(); const float vy=cc_->state().velocity.y; const bool was=cc_->grounded(); cc_->move(run_,dt); const Vec3 m=cc_->state().moved; moved_={m.x/dt,0,m.z/dt}; speed_=std::hypot(moved_.x,moved_.z);
  if(!cc_->grounded()) fall_=std::max(fall_,-cc_->state().velocity.y); else { if(!was) landed_=std::max({landed_,fall_,-vy}); fall_=0; }
  if(cc_->position().y<-30.f){ landed_=99.f; cc_->teleport({cc_->position().x,.5f,cc_->position().z}); } }                                     // out of the world
}
