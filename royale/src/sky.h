#pragma once
// What flies: the transport plane, the parachute over her shoulders, and the wall of the ring. The rules say where; here is how it looks and sounds.
#include "render/Camera.h"
#include "rules.h"
#include "sound.h"
#include "render/Renderer.h"
#include "scene/Scene.h"
#include <array>
namespace royale {
class Sky {
public:
  ~Sky(); bool create(Renderer& r,Scene& s,Sounds& a,MaterialHandle arms,const std::string& assets,std::string& err);
  struct Hang { bool open=false, seen=true; Vec3 at; float yaw=0, bank=0, pitch=0, speed=0; };        // at: between her shoulders
  void update(float dt,const RulesOut& o,const Hang& h,const Camera& c); float open()const{ return open_; }      // open: 0 packed, 1 full
  GpuMesh canopy()const{ return m_[2]; } static Vec3 seat(const RulesOut& o){ return {o.planeX,o.planeY-1.2f,o.planeZ}; }
private:
  void hide(Entity e,bool hidden); Entity put(const char* name,GpuMesh m,MaterialHandle h);
  Renderer* r_=nullptr; Scene* s_=nullptr; Sounds* a_=nullptr; std::array<GpuMesh,3> m_; GpuMesh ring_; Entity plane_, chute_, wall_; std::array<Entity,4> props_; MaterialHandle wallMat_; float spin_=0, open_=0, age_=0, fallen_=9, time_=0, near_=0; Vec3 left_{}; float leftYaw_=0; bool was_=false; int tiles_=0;
};
}
