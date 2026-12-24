#pragma once
// The second city (2000 x 1500 m) and the bridge to it, drawn from a kit of a few meshes (tools/park_ciudad2.py). Nothing is read from disk while playing.
//   near the player   whole street corners: lines, kerbs, trees, lamps, each piece lit by the lamps next to it
//   around that       the same corners as one light mesh each (equal corners are drawn together)
//   to the horizon    blocks of 25 corners as one mesh
// Real lamp lights and the solid trunks and posts exist only around the player: small pools that move along.
#include "core/Math.h"
#include "scene/Scene.h"
#include "render/Renderer.h"
#include "world/World.h"
#include "CarSim.h"
#include <map>
#include <string>
#include <vector>
namespace nx::play {
class City2 {
public:
  void create(World& w,Renderer& r,Scene& s,const std::string& assets);
  bool update(Vec3 at,Vec3 velocity,bool night);          // true when pieces were added or taken away
  bool inside()const{ return ok_&&at_.x>x0_-800.f+2.f; }
  bool away()const{ return first_.level!=0; }             // the first city is drawn as one mesh
  int cornerAt(float x,float z,float& u,float& v)const;    // which kind of corner lies there and where in it (metres from its north-west); -1: none
  std::string report()const;                              // "2 D7": the corner the player is at (row letter, column number), or "puente"
  const std::vector<Vec3>& posts()const{ return posts_; } // trunks and lamp posts next to the player: x, radius, z
  const std::vector<CarSim::Box>& walls()const{ return walls_; }   // buildings next to the player
  static bool land(float x,float z,float in,Vec3& push,float& depth);   // false: outside the drivable ground, with the way back
  float tall=70.f;                                        // a building is whole within this distance; its light version is always there
  float show=45.f, mid=200.f, far=1150.f;                 // metres
private:
  struct Kind { std::vector<CarSim::Box> solid; std::vector<AABB> hides; std::vector<Vec3> glow; float top=0; }; struct Lot { int kind=0, turn=0; Vec3 at{}; };
  struct Lamp { float x,z,hx,hz,yaw,y; }; struct Tree { int kind; float x,z; }; struct Corner { std::vector<Tree> trees; std::vector<Lamp> lamps; };
  struct Piece { uint8_t level=0; std::vector<Entity> parts; };   // 0 nothing, 1 light, 2 whole
  using Kit=std::vector<Drawable>;
  bool collect(); void put(Piece& p,const Kit& k,Vec3 at,float yaw=0.f,float scale=1.f,bool light=false); void clear(Piece& p); void pools(bool night);
  void cell(int c,int level); void stretch(int k,int level); static float gap(Vec3 p,float x0,float x1,float z0,float z1);
  World* w_=nullptr; Renderer* r_=nullptr; Scene* s_=nullptr; bool ok_=false, ready_=false, night_=false; float x0_=0,z0_=0,size_=100; int ni_=0,nj_=0; Vec3 at_{}, pool_{0,-999.f,0};
  std::vector<int> kind_; std::vector<Corner> corner_; std::vector<Lamp> bridgeLamps_; std::map<std::string,Kit> kit_; std::vector<Piece> cells_, blocks_, spans_, built_; std::vector<Kind> kinds_; std::vector<Lot> lots_; std::vector<CarSim::Box> walls_; Piece deck_, towers_, first_;
  std::vector<LightHandle> lights_; std::vector<Vec3> posts_; std::vector<ObjectId> solids_; ObjectId kitId_=0, treesId_=0; bool dirty_=false, dead_=false;
};
}
