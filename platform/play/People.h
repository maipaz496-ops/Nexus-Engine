#pragma once
// The people of the city: ten characters (tools/gente, gente.bin), a pool of eighteen at a time around the player.
//   staff      behind the counters of the shops: they greet, sell and chat
//   passers-by on the pavements (graph of gente.json): they turn at corners, cross at the crossings, keep out of the way, open umbrellas or run when it rains
//   residents  in corridors, flats and halls: couples that talk to each other, others alone with their phone
// Every pose is a ready-made palette (28 joints, 20 per second); on top of it head, eyes and eyelids are turned live: some look at the player, some pretend not to.
#include "core/Math.h"
#include "render/Renderer.h"
#include "scene/Scene.h"
#include <array>
#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <vector>
namespace nx { class Json; namespace play {
class City2; class Places; class Bits; class Garage;
class People {
public:
  int walkers=11;                                         // passers-by at once

  Garage* garage=nullptr;                                 // what the seller of the dealership offers
  void create(Renderer& r,Scene& s,City2& c,Places& p,Bits& b,const std::string& assets);
  struct Around { Vec3 at{}, eye{}, look{0,0,-1}, car{}, carV{}; bool driving=false, night=false; float rain=0, cloud=0; float hour=12; };
  void update(float dt,const Around& a);
  int prompt()const;                                       // 0, 5 someone who sells, 6 someone to talk to
  bool partner(Vec3& face)const;                           // where the face of whoever the player talks to is
  void talk(); void answer(int option); void bye(); bool talking()const{ return talk_.on; }        // option -1: leave
  std::string dialog()const;                               // "name\tline\toption\toption..." while a conversation is open
  std::string captions(const Camera& c,float aspect)const; // what couples say to each other: "x|y|size|text" lines, x y in 0..1 of the screen
  void dots(std::vector<float>& xz)const;                  // for the minimap: x, z, kind (0 passer-by, 1 staff)
  std::string report()const;
  std::function<float(Vec3)> ground;                       // height of the floor under a point
private:
  struct Clip { std::string name; int frames=0; float len=1, speed=0; const float* data=nullptr; };
  struct Body { std::string id; GpuMesh lod[3]; uint32_t shadow=kNoSkin; MaterialHandle mat; bool man=false; };
  struct Want { uint64_t key=0; Vec3 at{}; float yaw=0, d=0; int body=-1, role=0, clip=0, shop=-1; uint64_t mate=0; };   // role: 0 resident, 1 staff, 2 passer-by, 3 half of a couple
  struct Actor { bool on=false; Want w; int body=0; Entity e; Vec3 at{}; float yaw=0, scale=1, t=0, t1=0, mix=1, rate=1; int clip=0, from=0; float headYaw=0, headPitch=0, eyeYaw=0, eyePitch=0, blink=-1, wait=2, mood=0, hold=0, glance=0; int gaze=0; bool looking=false; int held=-1; float wet=0, stuck=0, scare=0, side=0; int a=0,b=0; float lane=.6f, pace=1; float say=0; std::string line; };
  struct Edge { int to; bool cross; }; struct Talk { bool on=false; uint64_t key=0; std::string who, line; std::vector<std::string> opt; std::vector<int> act; int step=0; float t=0; };
  int clip(const char* n)const; void play(Actor& a,int c); void spawn(const Want& w); void leave(Actor& a); void hold(Actor& a,int obj); void walk(Actor& a,float dt,const Around& q); void gaze(Actor& a,float dt,const Around& q); void pose(Actor& a,float dt); void residents(std::vector<Want>& out,const Around& q); void crowd(const Around& q); void chatter(float dt,const Around& q);
  void menu(Actor& a,const std::string& line); void speak(Actor& a,const std::string& s); Actor* find(uint64_t key); const Actor* nearest()const; const std::string& pick(const Json& list); float rnd(float a=0.f,float b=1.f); std::string sale(const Actor& a)const;
  Renderer* r_=nullptr; Scene* s_=nullptr; City2* city_=nullptr; Places* places_=nullptr; Bits* bits_=nullptr; std::vector<char> blob_; int joints_=0; std::vector<Vec3> pivot_, axis_; std::vector<Clip> clips_; std::vector<Body> bodies_; std::vector<GpuMesh> objects_; MaterialHandle objMat_;
  static constexpr int kPool=18; std::array<Actor,kPool> pool_; std::array<uint32_t,kPool> skin_{}; std::vector<Vec3> nodes_; std::vector<std::vector<Edge>> edges_; std::shared_ptr<Json> plan_, words_; bool ok_=false; Around q_; float think_=0, clock_=0; uint32_t seed_=0x9E3779B9u; uint64_t born_=0; Talk talk_; int ask_=-1;
  struct Couple { uint64_t a=0,b=0; int script=0, line=-1; float t=3; }; std::map<uint64_t,Couple> couples_; std::vector<int> usedBodies_;
};
} }
