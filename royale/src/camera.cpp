#include "camera.h"
namespace royale {
void FollowCamera::update(float dt,const Player& p,float alpha,const phys::PhysicsWorld& w,bool down){
  const auto ease=[&](float tau){ return first_?1.f:1.f-std::exp(-dt/tau); }; const Vec3 f=p.feet(alpha); const Stance s=p.stance(); const uint32_t solid=(1u<<kSolid)|(1u<<kProps);
  at_.x=f.x; at_.z=f.z; at_.y+=(f.y-at_.y)*ease(.07f); if(std::fabs(f.y-at_.y)>1.2f) at_.y=f.y+std::copysign(1.2f,at_.y-f.y);                    // steps are smoothed, falls are not left behind
  eye_+=((down?.4f:s==Stance::Stand?1.52f:s==Stance::Crouch?1.08f:.62f)-eye_)*ease(.12f); fov_+=((p.sprinting()&&p.speed()>4.5f?68.f:62.f)-fov_)*ease(.25f);
  c_.yaw=yaw_; tip_+=((down?1.f:0.f)-tip_)*ease(.35f); c_.pitch=pitch_+(-.75f-pitch_)*tip_; c_.nearZ=.08f; c_.farZ=900; c_.fovY=fov_*kPi/180.f; phys::ShapeDesc ball; ball.type=phys::ShapeType::Sphere; ball.radius=.17f; const auto reach=[&](Vec3 from,Vec3 by){ phys::ShapeHit h; return w.sweep(ball,{from,Quat{}},by,h,solid,p.body(),.02f)?h.hit.toi:1.f; };
  const Vec3 head=at_+Vec3{0,eye_,0}; const float want=s==Stance::Prone?.30f:.42f; const Vec3 r=c_.right(); const float free=want*reach(head,r*want); side_+=(free-side_)*(free<side_?1.f:ease(.15f)); const Vec3 shoulder=head+r*side_;
  far_+=((down?4.6f:s==Stance::Prone?2.6f:3.1f)-far_)*ease(.2f); const float far=far_; const Vec3 back=c_.forward()*-1.f; const float room=std::max(.35f,far*reach(shoulder,back*far)); dist_=room<dist_?room:dist_+(room-dist_)*ease(.22f); c_.position=shoulder+back*dist_; first_=false; }
}
