#pragma once
// Third person, over the right shoulder. It follows with a little give, comes closer when something solid is in between and never goes through a wall.
#include "player.h"
#include "render/Camera.h"
namespace royale {
class FollowCamera {
public:
  void turn(float right,float up){ yaw_=std::remainder(yaw_-right,2*kPi); pitch_=std::clamp(pitch_+up,-1.25f,1.05f); } void set(float yaw,float pitch){ yaw_=yaw; pitch_=pitch; first_=true; }
  void aimAt(Vec3 p,float share){ const Vec3 d=p-c_.position; const float y=std::atan2(-d.x,-d.z), q=std::atan2(d.y,std::hypot(d.x,d.z)); yaw_=std::remainder(yaw_+std::remainder(y-yaw_,2*kPi)*share,2*kPi); pitch_=std::clamp(pitch_+(q-pitch_)*share,-1.25f,1.05f); }      // part of the way to a point
  void update(float dt,const Player& p,float alpha,const phys::PhysicsWorld& w,bool down=false,float aimFov=0,Air air=Air::Ground);    // aimFov: degrees while aiming, 0 otherwise; under 20 she looks through the glass
  const Camera& get()const{ return c_; } float yaw()const{ return yaw_; } float distance()const{ return dist_; } float aimed()const{ return aim_; } bool glass()const{ return glass_; } void kick(float up,float side){ kick_+=up; pitch_=std::min(1.05f,pitch_+up); yaw_=std::remainder(yaw_+side,2*kPi); }
private:
  Camera c_; float yaw_=0, pitch_=-.14f, dist_=3.1f, eye_=1.5f, side_=.42f, fov_=62, far_=3.1f, tip_=0, aim_=0, kick_=0; bool glass_=false; Vec3 at_{}; bool first_=true;
};
}
