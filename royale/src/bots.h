#pragma once
// The bodies of the other people of the match: they fly down, walk round what is in the way, look, shoot and are shot at. What they want comes from the rules (rules/Bots.cs), twenty times a second.
#include "combat.h"
#include "folk.h"
#include "nav.h"
#include <vector>
namespace royale {
class Bots {
public:
  struct Her { Vec3 feet; float height=1.72f; bool there=false; };       // the player, as a target
  bool create(Renderer& r,Scene& s,phys::PhysicsWorld& w,Sounds& a,const Land& land,Combat& c,const FigureKind& k,const std::string& assets,std::string& err);
  void begin(); void end();                                              // a match starts; back to the training ground
  void update(float dt,Rules& rules,const RulesOut& o,const Her& her,const Camera& c,const std::function<bool(Vec3)>& indoors,bool draw=true);
  void canopy(GpuMesh m,MaterialHandle h){ folk_.canopy(m,h); } int alive()const; int count()const{ return n_; } int shown=16; float lastMs()const{ return ms_; } const Nav& nav()const{ return nav_; } struct Man; const std::vector<Man>& men()const{ return men_; }
  void model(int body,const Act& a,float dt,const Camera& c){ folk_.show(body,a,dt,length(a.at-c.position),true); folk_.finish(); } void hide(int body){ folk_.hide(body); }      // for pictures
  struct Man { Vec3 at, v, goal, land; float yaw=0, sink=0, kick=0, stuck=0, wait=0, stride=0, floor=0; Air air=Air::Plane; std::vector<Vec3> path; size_t next=0; bool asking=false, asked=false, lost=false, near=false; phys::BodyHandle body, head; BotOut want; int target=-1; Vec3 aim{0,0,1}; };
private:
  void think(Rules& rules,const RulesOut& o,const Her& her,const Camera& c); void move(Man& m,float dt,const RulesOut& o); void fly(Man& m,float dt,const RulesOut& o); void shoot(int i,Rules& rules,const Her& her,const Camera& c); Vec3 eye(const Man& m)const; static float tall(const Man& m){ return m.want.stance==0?1.72f:m.want.stance==1?1.18f:.55f; } float rnd(){ return (float)(dice_()&0xFFFFFF)/16777216.f; } bool clear(Vec3 a,Vec3 b)const;
  Renderer* r_=nullptr; phys::PhysicsWorld* w_=nullptr; Sounds* a_=nullptr; const Land* land_=nullptr; Combat* c_=nullptr; Folk folk_; Nav nav_; std::vector<Man> men_; int n_=0, asking_=-1, turn_=0; float acc_=0, ms_=0; bool on_=false; std::minstd_rand dice_;
};
}
