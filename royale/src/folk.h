#pragma once
// The picture of the other people: light bodies of 28 joints with three levels of detail (tools/gente.py), moved by the same clips as hers, baked once at the start; arms by reaching for the weapon.
// A few are drawn at a time: whoever is nearest. Nothing here decides anything.
#include "animation/Animator.h"
#include "figure.h"
#include "ware.h"
#include <array>
namespace royale {
struct Act { Vec3 at, v, aim{0,0,1}; float yaw=0; Stance stance=Stance::Stand; Air air=Air::Ground; bool alive=true, ready=false; int weapon=7, vest=0, helmet=0, pack=0; float reload=0, kick=0, dead=0; };      // yaw: where the chest looks, +z is 0
class Folk {
public:
  static constexpr int kPool=24, kJ=22;
  ~Folk(); bool create(Renderer& r,Scene& s,const FigureKind& k,const std::vector<Ware>& wares,const std::string& assets,std::string& err);
  void show(int id,const Act& a,float dt,float far,bool seen); void hide(int id); void clear(); Vec3 muzzle(int id)const; int bodies()const{ return (int)bodies_.size(); }      // show: once a picture for everybody who is drawn; far: metres from the eye
  void canopy(GpuMesh m,MaterialHandle h){ canopy_=m; canopyMat_=h; } void finish();                                                         // after all of them: levels of detail and shadows
private:
  struct Bone { Quat q; Vec3 p; }; using Set=std::array<Bone,kJ>; struct Clip { std::vector<Set> f; float len=1; bool loop=true; }; struct Body { GpuMesh lod[3]; uint32_t shadow=kNoSkin; MaterialHandle skin; };
  enum { cIdle, cWalk, cRun, cSprint, cCrouch, cCrouchWalk, cProne, cCrawl, cFall, cDie, kClips };
  struct Worn { Entity e; int item=-1; }; struct One { int id=-1; Entity e; float phase=0, t=0, fade=1, legs=0, ready=0, run=0, load=0, far=0, blend=0; int state=-1, body=0; Set last{}, from{}; Worn hand, vest, helmet, pack, chute; Vec3 muzzle; bool seen=true; };
  void sample(Set& o,int clip,float phase)const; static void blend(Set& a,const Set& b,float t); static void turn(Set& s,int joint,const Quat& q); void reach(Set& s,int side,Vec3 wrist,const Quat& hand,Vec3 pole,float w)const; void wear(Worn& w,int item); void place(const Worn& w,const One& o,const Act& a,const Bone& at,Vec3 off,const Quat& q);
  Renderer* r_=nullptr; Scene* s_=nullptr; const std::vector<Ware>* wares_=nullptr; std::array<Vec3,28> pivot_{}; std::array<Clip,kClips> clips_; std::vector<Body> bodies_; std::array<One,kPool> one_; std::array<uint32_t,kPool> skin_{}; GpuMesh canopy_; MaterialHandle canopyMat_;
};
}
