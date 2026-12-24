#pragma once
// A door leaf with weight: pushed by whoever walks into it, slowed by friction, bouncing off its stops, caught by its latch. No engine systems inside (tests/car_tests.cpp).
#include <algorithm>
#include <cmath>
namespace nx::play {
struct Hinge { float angle=0, speed=0; bool latched=true, closing=false; };       // radians; positive: away from somebody standing on the +normal side
constexpr float kHingeStop=1.78f, kHingeDrag=1.7f; inline float hingeClamp(float v,float a,float b){ return std::max(a,std::min(b,v)); }
// The handle: opens away from the player, or swings shut. px, pz: the player in the frame of the closed leaf (hinge at the origin, leaf along +x).
inline void pushHinge(Hinge& h,float px,float pz){
  if(h.latched){ const float side=pz>=0?1.f:-1.f; h.latched=false; h.closing=false; h.angle=side*.05f; h.speed=side*3.1f; }
  else { h.closing=true; h.speed=h.angle>0?-1.2f:1.2f; } (void)px; }
// One step; r: radius of the player. Returns 1 when it just latched, 2 when it hit a stop.
inline int stepHinge(Hinge& h,float width,float px,float pz,float r,float dt){
  if(h.latched||!(dt>0)) return 0; int ev=0; dt=std::min(dt,.1f); const int n=std::max(1,(int)std::ceil(dt*120.f)); const float s=dt/n;
  for(int i=0;i<n&&!h.latched;i++){ const float was=h.angle;
    if(h.closing){ const float want=(h.angle>0?-1.f:1.f)*(.55f+1.9f*std::min(1.f,std::fabs(h.angle))); h.speed+=(want-h.speed)*std::min(1.f,s*7.f); }              // a hand on the handle: slows down before it meets the frame
    else h.speed*=std::exp(-s*kHingeDrag);
    h.angle+=h.speed*s;
    const float c=std::cos(h.angle), q=std::sin(h.angle), u=px*c-pz*q, v=px*q+pz*c;                                                                              // along the leaf, and off it
    if(u>.02f&&u<width+r*.5f&&std::fabs(v)<r){ const float pen=(r-std::fabs(v))*(v>=0?1.f:-1.f), da=pen/std::max(u,.28f); h.angle+=hingeClamp(da,-.12f,.12f); const float push=hingeClamp(da/s,-2.4f,2.4f); if(push*h.speed<0||std::fabs(push)>std::fabs(h.speed)) h.speed=push; h.closing=false; }
    if(std::fabs(h.angle)>kHingeStop){ h.angle=h.angle>0?kHingeStop:-kHingeStop; if(std::fabs(h.speed)>1.f) ev=2; h.speed*=-.28f; }
    const bool crossed=(was>0)!=(h.angle>0)||std::fabs(h.angle)<.012f; const bool clear=!(px>-.1f&&px<width+.1f&&std::fabs(pz)<r*.95f);
    if(crossed&&clear&&(h.closing||std::fabs(h.speed)<1.6f)){ h=Hinge{}; ev=1; } }
  return ev; }
}
