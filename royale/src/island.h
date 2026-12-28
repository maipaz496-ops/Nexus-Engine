#pragma once
// Puts the buildings, trees and rocks of the plan on the land, with a lighter picture of each for afar.
#include "assets/AssetManager.h"
#include "houses.h"
#include "land.h"
namespace royale {
class Island {
public:
  // sites: what has places for loot, for the tests. follow: the tall grass grows only round her
  struct Loot { Vec3 at; int tier, region; };
  ~Island(); bool build(Renderer& r,Scene& s,AssetManager& a,phys::PhysicsWorld& w,Land& land,const std::string& assets,std::string& err);
  const std::vector<Loot>& loot()const{ return loot_; } size_t solids()const{ return solids_; } size_t placed()const{ return things_.size(); } struct Site { int kind; Vec3 at; float reach; size_t first, last; }; const std::vector<Site>& sites()const{ return sites_; } bool indoors(Vec3 p)const; void follow(Vec3 p);
  std::vector<Vec3> where(int m)const{ std::vector<Vec3> p; for(const Thing& t:things_) if(t.m==m) p.push_back({t.x,t.y,t.z}); return p; }      // for the pictures
private:
  struct Thing { Model m; float x,y,z,yaw; int paint; }; struct Look { const char* picture; Vec3 tint; float rough, metal; };
  struct Made { Kit kit; std::map<std::string,GpuMesh> out, in; GpuMesh far; };
  void put(Model m,float x,float z,float yaw=0,int paint=-1,float y=-999); void basin(float x,float z,float up,float hx,float hz,int sides); MaterialHandle basin_; void plan(); void dressUp(); void wilds(); void strew(const Pad& p,std::initializer_list<Model> what,int count,float road,uint32_t dice); void draw(); void nature(); struct Grove { MeshData m; MaterialHandle h; bool wind; }; std::map<std::pair<int,uint32_t>,Grove> groves_; static constexpr int kBlades=38; struct Blade { Entity e; int cx=1<<30, cz=0, kind=0; }; std::vector<Blade> blades_; int blade_=1<<30, bladeZ_=0; MaterialHandle material(const std::string& look,int paint); bool taken(float x,float z,float r)const; float rnd(float a=0,float b=1){ seed_^=seed_<<13; seed_^=seed_>>17; seed_^=seed_<<5; return a+(b-a)*(float)(seed_&0xFFFFFF)/16777216.f; } void fence(Model m,float x0,float z0,float x1,float z1,float gap); Made& made(Model m,int seed);
  Renderer* r_=nullptr; Scene* s_=nullptr; AssetManager* a_=nullptr; phys::PhysicsWorld* w_=nullptr; Land* land_=nullptr; std::string dir_; Entity root_; std::vector<Thing> things_; std::map<int,Made> made_; std::map<std::string,MaterialHandle> mats_; std::vector<GpuMesh> gpu_; std::vector<uint32_t> groups_; ModelHandle trees_; std::vector<Loot> loot_; std::vector<Site> sites_; struct Area { float x,z,c,s,hx,hz,cx,cz,top; bool room; }; std::vector<Area> areas_; size_t solids_=0; uint32_t seed_=20261; std::vector<uint8_t> light_; std::map<int,std::pair<size_t,size_t>> baked_; int dark_=0; public: size_t dark()const{ return (size_t)dark_; } std::vector<int> kinds()const{ std::vector<int> k; for(const auto& [n,m]:made_) k.push_back(n); return k; }
};
}
