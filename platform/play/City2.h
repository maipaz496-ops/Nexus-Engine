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
#include <array>
#include <cstdint>
#include <map>
#include <string>
#include <vector>
namespace nx::play {
class City2 {
public:
  void create(World& w,Renderer& r,Scene& s,const std::string& assets);
  bool update(Vec3 at,Vec3 velocity,bool night,float dt=0.f);          // true when pieces were added or taken away
  bool inside()const{ return ok_&&at_.x>x0_-800.f+2.f; }
  bool away()const{ return first_.level!=0; }             // the first city is drawn as one mesh
  int cornerAt(float x,float z,float& u,float& v)const;    // which kind of corner lies there and where in it (metres from its north-west); -1: none
  Entity spawn(const std::string& kit); void move(Entity e,Vec3 at,float yaw); void drop(Entity e);        // loose pieces of the kit (chips); an invalid entity until the kit is loaded
  struct Solo { bool ok=false; Vec3 at{}; int turn=0, level=0; }; Solo solo(const std::string& name)const; Vec3 from(const Solo& s,Vec3 p)const;   // a building of its own (the dealership): where it stands, a point of its axes in the world
  bool sheltered(Vec3 p)const;                            // under the roof of one of those
  float roof(float x,float z)const;                       // height of the building, motorway or railway above a point of the second city or the bridge; -1 open sky
  struct Open { int id=0, kind=0, turn=0; Vec3 at{}; }; void open(std::vector<Open>& out)const;   // the furnished shops around the player
  int counterAt(Vec3 p)const; const std::string& shopName(int kind)const{ return rooms_[(size_t)kind].name; }   // kind of shop whose counter p stands at, -1 none
  const std::string& district()const{ return here_; }     // the one the player is in ("" outside the second city); it changes 15 m past the limit
  std::string report()const;                              // "2 D7": the corner the player is at (row letter, column number), or "puente"
  const std::vector<Vec3>& posts()const{ return posts_; } // trunks and lamp posts next to the player: x, radius, z
  const std::vector<CarSim::Box>& walls()const{ return walls_; }   // buildings next to the player
  int floorAt(Vec3 p)const;                               // inside one of the shops: kind of floor for the footsteps; -1 outside
  bool room(Vec3 p,float r[5])const;                      // the open shop next to p: x0 x1 z0 z1 height
  static bool land(float x,float z,float in,Vec3& push,float& depth);   // false: outside the drivable ground, with the way back
  float tall=70.f;                                        // a building is whole within this distance; its light version is always there
  float show=45.f, mid=200.f, far=1150.f;                 // metres
  float reach=200.f;                                      // half a side of the square around the player in which the shops can be seen into
private:
  struct Kind { std::vector<CarSim::Box> solid; std::vector<AABB> hides; std::vector<Vec3> glow; float top=0; }; struct Lot { int kind=0, turn=0; Vec3 at{}; };
  struct Lamp { float x,z,hx,hz,yaw,y; }; struct Tree { int kind; float x,z; }; struct Corner { std::vector<Tree> trees; std::vector<Lamp> lamps; };
  struct Piece { uint8_t level=0; std::vector<Entity> parts; };   // 0 nothing, 1 light, 2 whole
  using Kit=std::vector<Drawable>;
  // elevated motorway and railway (tools/park_elevados.py): 100 m units, near and far; trains and distant cars run on two closed loops
  struct Unit { std::string kind; Vec3 at; int turn=0, col=0; }; std::vector<Unit> units_; std::vector<Piece> up_; std::vector<CarSim::Box> feet_;
  struct Loop { float x0=0,x1=0,z0=0,z1=0,r=30,y=0; float length()const{ return 2*(x1-x0+z1-z0)-8*r+2*kPi*r; } void at(float s,float side,Vec3& p,float& yaw)const; float nearest(Vec3 q)const; } road_, rail_;
  struct Mover { Entity e; int kind=0; int64_t slot=INT64_MIN; }; std::vector<Mover> cars_, train_; std::vector<Vec3> stops_; double clock_=0; void traffic(float dt);
  struct Room { float w=6.f, d=11.f, h=4.2f, door=1.05f, slide=.98f, near=26.f; bool solo=false;   /* half width, depth, height, half the doorway; solo: a building of its own */ std::string name; std::vector<std::array<float,6>> solid; std::vector<ObjectId> boxes; int floor=6, laid=-1; }; struct Shop { Vec3 at; int turn=0, kind=0, lot=0; Piece p; float open=0; }; std::vector<Room> rooms_; std::vector<Shop> shops_; int near_=-1; void premises(float dt);
  Vec3 within(const Shop& s,Vec3 p)const;                 // in the room's own axes: +z = street
  bool collect(); void put(Piece& p,const Kit& k,Vec3 at,float yaw=0.f,float scale=1.f,bool light=false); void clear(Piece& p); void pools(bool night);
  void cell(int c,int level); void stretch(int k,int level); static float gap(Vec3 p,float x0,float x1,float z0,float z1);
  World* w_=nullptr; Renderer* r_=nullptr; Scene* s_=nullptr; bool ok_=false, ready_=false, night_=false; float x0_=0,z0_=0,size_=100; int ni_=0,nj_=0; Vec3 at_{}, pool_{0,-999.f,0};
  std::vector<int> kind_; std::vector<Corner> corner_; std::vector<Lamp> bridgeLamps_; std::map<std::string,Kit> kit_; std::vector<Piece> cells_, blocks_, spans_, built_; std::vector<Kind> kinds_; std::vector<Lot> lots_; std::vector<CarSim::Box> walls_; Piece deck_, towers_, first_;
  std::vector<LightHandle> lights_; std::vector<Vec3> posts_; std::vector<ObjectId> solids_; ObjectId kitId_=0, treesId_=0; bool dirty_=false, dead_=false; std::vector<std::string> names_; std::string here_; static int district(float x,float z);
};
}
