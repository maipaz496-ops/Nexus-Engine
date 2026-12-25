#pragma once
// Third person, over the right shoulder. It follows with a little give, comes closer when something solid is in between and never goes through a wall.
#include "player.h"
#include "render/Camera.h"
namespace royale {
class FollowCamera {
public:
  void turn(float right,float up){ yaw_=std::remainder(yaw_-right,2*kPi); pitch_=std::clamp(pitch_+up,-1.25f,1.05f); } void set(float yaw,float pitch){ yaw_=yaw; pitch_=pitch; first_=true; }
  void update(float dt,const Player& p,float alpha,const phys::PhysicsWorld& w,bool down=false); const Camera& get()const{ return c_; } float yaw()const{ return yaw_; } float distance()const{ return dist_; }
private:
  Camera c_; float yaw_=0, pitch_=-.14f, dist_=3.1f, eye_=1.5f, side_=.42f, fov_=62, far_=3.1f, tip_=0; Vec3 at_{}; bool first_=true;
};
}
