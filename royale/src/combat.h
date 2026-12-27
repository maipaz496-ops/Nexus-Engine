#pragma once
// What a shot does in the world: rays, holes, sparks, tracers, grenades; and the things and targets the rules put there. The rules (C#) say how much and whether; here is only where and how it looks and sounds.
#include "arms.h"
#include "land.h"
#include "level.h"
#include "render/Camera.h"
#include "rules.h"
#include "sound.h"
#include "ware.h"
#include <random>
#include <utility>
namespace royale {
enum : uint8_t { kTargets=3 };
class Combat {
public:
  struct Mark { Vec3 at; float damage=0, age=0; bool head=false, fell=false; };                         // numbers that float over a hit
  ~Combat(); bool create(Renderer& r,Scene& s,phys::PhysicsWorld& w,Sounds& a,const Land& land,const std::string& assets,std::string& err);
  void shoot(const Camera& c,float cameraDistance,Vec3 muzzle,const RulesOut& o,Rules& rules,phys::BodyHandle self); void throwIt(const Camera& c,Vec3 hand);
  void update(float dt,const Camera& c,Rules& rules,const RulesOut& o,Vec3 player,bool alive);           // after the physics
  // Who is nearest to the middle of the sight: chest and head, seen from the camera; false when nobody is inside `cone` (radians) or something solid is in between
  struct Prey { int id=-1; Vec3 chest, head; }; bool prey(const Camera& c,float reach,float cone,int keep,Prey& out)const;
  struct Somebody { int id; Vec3 chest, head; }; std::vector<Somebody> people;      // the other people of the match, for the aim and for explosions: bots.cpp keeps it
  bool trace(Vec3 from,Vec3 dir,float reach,phys::RayHit& h,uint32_t what,phys::BodyHandle self={})const;
  void bang(int item,Vec3 muzzle,Vec3 dir,float away); void flight(Vec3 muzzle,Vec3 end,const phys::RayHit* wall,bool flesh,bool loud);      // somebody else's shot: flash and noise; what is seen of the bullet
  const std::vector<Ware>& wares()const{ return wares_; } MaterialHandle material()const{ return mat_; } MaterialHandle coat(int paint)const{ return coats_[(size_t)std::clamp(paint,0,5)]; }/* the skin of the arms in each paint of rules/Career.cs */ const std::vector<Mark>& marks()const{ return marks_; } float hitAge()const{ return hitAge_; } bool hitHead()const{ return hitHead_; } bool hitFell()const{ return hitFell_; } int uidOf(int item,float* x,float* y,float* z)const{ for(const auto& t:things_) if(t.item==item){ const Vec3 p=std::as_const(*s_).get(t.e).position; *x=p.x; *y=p.y; *z=p.z; return t.uid; } return -1; } size_t flying()const{ return flying_.size(); }
private:
  struct Bit { Vec3 at, v; float size=0, life=1, age=0, long_=0, fall=0; float c[4]={1,1,1,1}; bool add=false; }; struct Shown { int uid=0; Entity e; int item=0; }; struct Dummy { Entity base, vest, helmet; phys::BodyHandle body, head; float tilt=0; bool up=true; }; struct Nade { phys::BodyHandle b; Entity e; float fuse=0; };
  void struck(int target,const HitResult& h,Vec3 at); void hole(Vec3 at,Vec3 n); void puff(Vec3 at,Vec3 n,bool metal); void blast(Vec3 at,Rules& rules,Vec3 player,bool alive); float rnd(float a=0,float b=1){ return a+(b-a)*(float)(dice_()&0xFFFFFF)/16777216.f; } Vec3 ball(){ return {rnd(-1),rnd(-1),rnd(-1)}; }
  Renderer* r_=nullptr; Scene* s_=nullptr; phys::PhysicsWorld* w_=nullptr; Sounds* a_=nullptr; std::vector<Ware> wares_; std::array<MaterialHandle,6> coats_; std::vector<GpuMesh> meshes_; std::vector<uint32_t> groups_; GpuMesh hole_; MaterialHandle mat_, holeMat_; TextureId soft_; std::vector<Shown> things_; int revision_=-1; Vec3 asked_{1e9f,0,0}; const Land* land_=nullptr; std::vector<Dummy> dummies_; std::vector<Entity> holes_; size_t nextHole_=0; std::vector<Bit> bits_; std::vector<ParticleInstanceGPU> plain_, glow_; std::vector<Nade> flying_; std::vector<Mark> marks_; float hitAge_=9; bool hitHead_=false, hitFell_=false; std::minstd_rand dice_;
};
}
