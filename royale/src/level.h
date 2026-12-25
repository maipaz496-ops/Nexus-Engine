#pragma once
// A piece of world made of boxes: what is drawn and what is solid come from the same call, so they cannot disagree.
#include "assets/AssetManager.h"
#include "physics/PhysicsWorld.h"
#include "render/Renderer.h"
#include "scene/Scene.h"
#include <map>
#include <string>
#include <vector>
namespace royale {
using namespace nx;
enum Layer : uint8_t { kSolid=0, kProps=1, kBodies=2 };                 // physics layers: the camera looks through bodies
class Level {
public:
  ~Level();
  bool buildTraining(Renderer& r,Scene& s,AssetManager& a,phys::PhysicsWorld& w,const std::string& assets,std::string& err);   // phase 1, see rules/Training.cs for the marks
  void syncProps();                                                      // moves the pictures of the loose crates after a physics step
  size_t solids()const{ return solids_; }
private:
  struct Look { std::string picture; float size=1; Vec3 tint{1,1,1}; float rough=.8f, metal=0; };
  void look(const std::string& name,const Look& l); MeshData& mesh(const std::string& look,Vec3 at);
  void box(const std::string& look,Vec3 min,Vec3 max,bool solid=true,float bevel=.02f); void slab(const std::string& look,Vec3 centre,Vec3 size,float yaw,float pitch,bool solid=true);
  void crate(Vec3 at,float size,float yaw); void house(); void upload(); bool trees(std::string& err);
  Renderer* r_=nullptr; Scene* s_=nullptr; AssetManager* a_=nullptr; phys::PhysicsWorld* w_=nullptr; std::string dir_; Entity root_; std::map<std::string,Look> looks_; std::map<std::string,MaterialHandle> mats_; std::map<std::string,MeshData> parts_; std::vector<GpuMesh> gpu_; ModelHandle trees_;
  struct Prop { phys::BodyHandle body; Entity e; }; std::vector<Prop> props_; GpuMesh crateMesh_; size_t solids_=0;
};
}
