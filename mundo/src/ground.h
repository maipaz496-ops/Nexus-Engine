#pragma once
// What is seen of the world from where she stands: ground and water in squares that get finer the closer they are, groves, grass round her feet, and what is solid. Squares are made by a thread of their own; the picture never waits for them.
#include "physics/PhysicsWorld.h"
#include "render/Renderer.h"
#include "scene/Scene.h"
#include "shapes.h"
#include "world.h"
#include <atomic>
#include <condition_variable>
#include <map>
#include <memory>
#include <mutex>
#include <thread>
namespace mundo {
struct Reach { float detail=1.5f; /* squares part when nearer than this many times their side */ float grass=46, trees=150, groves=1100; float blades=14; /* a square metre */ };
class Ground {
public:
  ~Ground(); bool open(Renderer& r,Scene& s,phys::PhysicsWorld& p,World& w,const std::string& assets,Reach reach,std::string& err);
  void settle(Vec3 at); void update(Vec3 at,Vec3 look);      // settle: everything round a place now (a start, a portal); update: a little every picture
  Entity add(const GpuMesh& m,Vec3 at,float yaw=0,float scale=1,bool leaves=false,bool shade=true,float upTo=0); void block(Vec3 c,Vec3 half,float yaw=0);      // things that stay
  MaterialHandle paint()const{ return solid_; } MaterialHandle leaf()const{ return soft_; } GpuMesh upload(const MeshData& m){ own_.push_back(r_->uploadMesh(m)); return own_.back(); } size_t waiting()const{ return pending_.load(); } void clear(float x,float z,float r){ clear_.push_back({x,z,r}); } struct Clear { float x,z,r; }; void keepFree(std::vector<Clear> v); void again(float x,float z,float r);      // what is built with the workshop: its own list, and the squares round a place made anew
       // clear: no trees, no grass there
private:
  struct Key { int kind; /* 0 ground, 1 grass, 2 grove from afar */ int size, i, j; auto operator<=>(const Key&)const=default; };
  struct Tree { float x,y,z,yaw,k; uint8_t kind, form; }; struct Made { Key key; MeshData ground, water, leaves; std::vector<Tree> trees; };
  struct Tile { bool ready=false, shown=false; GpuMesh ground, water, leaves; std::vector<Tree> trees; Entity e; uint32_t used=0; };
  void build(Made& m)const; void groundMesh(Made& m)const; void grassMesh(Made& m)const; void groveMesh(Made& m)const; std::vector<Tree> grove(int i,int j)const; bool open(float x,float z,float room)const; void work(); void ask(const Key& k,float rank); void take(size_t most); void show(const Key& k,Tile& t,bool on); bool walk(int size,int i,int j,Vec3 at,std::vector<Key>& out); void solids(Vec3 at,bool all); void nearTrees(Vec3 at);
  Renderer* r_=nullptr; Scene* s_=nullptr; phys::PhysicsWorld* p_=nullptr; World* w_=nullptr; Reach reach_; MaterialHandle solid_, soft_, water_; Entity root_; std::map<Key,Tile> tiles_; uint32_t now_=0; std::vector<GpuMesh> own_; GpuMesh trees_[4][3][2]; uint32_t levels_[4][3], near_at_=0; MeshData heap_[4][3];
  std::thread thread_; std::mutex m_; std::condition_variable cv_; std::map<Key,float> wanted_; std::vector<std::unique_ptr<Made>> done_; bool stop_=false; std::atomic<size_t> pending_{0};
  std::vector<Clear> clear_; std::shared_ptr<const std::vector<Clear>> built_; mutable std::mutex mb_; struct Body { int i,j; phys::BodyHandle b; std::vector<phys::BodyHandle> trunks; }; std::vector<Body> bodies_; struct Near { Key k; size_t n; Entity e; }; std::map<std::pair<Key,size_t>,Entity> near_; Vec3 last_{1e9f,0,0};
};
}
