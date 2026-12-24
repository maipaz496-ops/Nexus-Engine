#pragma once
// Nube's driving model: a rigid body on four sprung wheels. x forward, y up, z right (left = -z), metres, kilograms, newtons, seconds.
//   wheels  ray to the ground along the car's own up axis, spring + damper + anti-roll bar, tyre force from the slip angle (Pacejka shape) inside a friction circle
//   gears   six, automatic or by hand (shift): each one trades push for speed, a short cut in the push while it changes, limiter at the red line
//   motor   constant force up to the power limit, both axles, limited to 150 km/h; ABS-like brakes, regeneration when nothing is pressed, handbrake on the rear axle
//   steering less lock the faster it goes, a little automatic counter-steer
//   city    the solid boxes and trunks of park_layout.json, in plan view, with impulse and friction
// No engine systems inside: tested on its own (tests/car_tests.cpp). Never allocates in step().
#include "core/Math.h"
#include <cstdint>
#include <functional>
#include <vector>
namespace nx::play {
struct CarInput { float steer=0, gas=0, brake=0; bool hand=false; };       // steer: right positive
struct CarWheel { Vec3 at{}; float ground=0, delta=0, rate=0, load=0, steer=0, spin=0, spinV=0, slip=0; bool contact=false; };   // delta: hub above its rest position
struct CarSpec { float mass=1650.f, com=.43f, axleF=1.44f, axleR=-1.42f, track=.835f, radius=.355f, halfL=2.32f, halfW=.96f, topSpeed=150.f/3.6f, reverse=32.f/3.6f, power=390000.f, force=14200.f, brake=17500.f;
  float redline=8000.f, shiftTime=.15f, gearTop[6]={48.f,72.f,97.f,122.f,145.f,168.f}, gearPush[6]={1.f,.86f,.70f,.58f,.50f,.44f}; };   // km/h at the red line; share of `force` in each gear
class CarSim {
public:
  using Ground=std::function<bool(float x,float z,float from,float& y)>;    // highest walkable surface below `from`
  CarSpec spec; Ground ground; CarWheel wheel[4];                          // front left, front right, rear left, rear right
  void addBox(float x0,float x1,float z0,float z1,float y0,float y1); void addPost(float x,float z,float r,float y1=3.f); void finish(); size_t solids()const{ return boxes_.size()+posts_.size(); }
  void place(Vec3 at,float yaw);                                           // at: on the ground under the middle of the car
  void step(float dt,const CarInput& in);
  Vec3 position()const{ return p_; } Quat rotation()const{ return q_; } Vec3 velocity()const{ return v_; } Vec3 spin()const{ return w_; }
  Vec3 origin()const{ return p_-q_.rotate({0,spec.com,0}); }               // model origin (ground plane of the car at rest)
  Vec3 forward()const{ return q_.rotate({1,0,0}); } float yaw()const{ const Vec3 f=forward(); return std::atan2(-f.z,f.x); }
  float speed()const{ return dot(v_,forward()); } float kmh()const{ return std::fabs(speed())*3.6f; }
  bool reversing()const{ return rev_; } bool braking()const{ return braking_; } float steerAngle()const{ return steer_; } float skid()const{ return skid_; } float throttle()const{ return gas_; }
  int gear()const{ return gear_; } float rpm()const{ return rpm_; } bool manual()const{ return manual_; } void setManual(bool m){ manual_=m; }
  bool shift(int d);                                                       // one gear up or down by hand (switches to manual); false when the motor would go past the red line
  int takeShifts(){ const int n=shifts_; shifts_=0; return n; }            // gear changes since the last call
  float takeImpact(){ const float i=impact_; impact_=0; return i; }        // strongest hit (m/s) since the last call
  struct Box { float x0,x1,z0,z1,y0,y1; }; std::vector<Box> nearBoxes;     // walls that come and go with the player, like nearPosts
  bool clear(Vec3 at,float r)const;                                        // no solid within r of that point
  using Land=std::function<bool(float x,float z,Vec3& push,float& depth)>; Land land;   // false: that point is off the drivable ground, with the way back
  std::vector<Vec3> nearPosts;                                             // x, radius, z of posts that come and go with the player (second city)
private:
  struct Post { float x,z,r,y1; };
  void sub(float dt,const CarInput& in); void collide(); void hit(Vec3 point,Vec3 n,float depth); int cell(float v)const;
  Vec3 p_{},v_{},w_{}; Quat q_{}; float steer_=0, gas_=0, brk_=0, skid_=0, impact_=0, stopT_=0; bool rev_=false, braking_=false; int gear_=1, shifts_=0; float rpm_=900.f, cut_=0, held_=0; bool manual_=false; void gears(float dt,float v,float gas);
  std::vector<Box> boxes_; std::vector<Post> posts_; static constexpr int kN=42; std::vector<uint16_t> grid_[kN*kN];
};
}
