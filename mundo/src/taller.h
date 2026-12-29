#pragma once
// The workshop: she builds the world with her fingers, on the phone. A free camera, a shelf of things, and the sky; what is built stays in taller.txt (one line for each thing) and is solid when she walks.
#include "ground.h"
#include "pantalla.h"
#include "shapes.h"
#include <functional>
#include <string>
#include <vector>
namespace mundo {
class Taller {
public:
  struct Solid { Vec3 c, half; float yaw=0; }; struct Kind { std::string key, name; int shelf=0; GpuMesh mesh; bool leaves=false; std::vector<Solid> solid; float room=0; /* no grass, no trees so near */ float size=1; };
  struct Sky { float hour=9.6f, clouds=.46f, mist=0, wind=1; }; float hourNow=9.6f, clock=0;      // hourNow: what the day has come to since; in the workshop it stands still
  bool open(Renderer& r,Scene& s,phys::PhysicsWorld& p,World& w,Ground& g,Pantalla& pen,const std::string& save); size_t add(Kind k){ kinds_.push_back(std::move(k)); return kinds_.size()-1; } void load();      // add: before load
  bool on()const{ return on_; } void enter(const Camera& c); std::function<void(Vec3,float)> play;      // play: she stands there
  bool touch(int f,int phase,float x,float y); void frame(float dt); void draw(); void door(); bool atDoor(float x,float y)const; void light(RenderSettings& s)const;      /* door: the button that leads in */ const Camera& camera()const{ return cam_; } Sky sky; size_t count()const{ return things_.size(); }
  void put(const std::string& key,float x,float z,float yaw=0,float k=1); void press(const std::string& what);      // tools
private:
  struct Thing { size_t kind=0; float x=0,z=0,yaw=0,k=1,lift=0; Entity e; std::vector<phys::BodyHandle> bodies; }; struct Zone { float x,y,w,h; int what,arg; }; struct Past { int what; /* 0 was put, 1 was moved, 2 was taken away */ size_t i; Thing was; };
  float ground(float x,float z)const; Vec3 ray(float x,float y)const; bool hit(float x,float y,Vec3& at)const; bool project(Vec3 p,float& x,float& y)const; int under(float x,float y)const; void show(Thing& t); void place(Thing& t); void hide(Thing& t); void solids(Thing& t,bool on); void around(const Thing& t); void keep(); void remember(int what,size_t i); void undo(); void act(int what,int arg); void change(const std::function<void(Thing&)>& f); void button(float x,float y,float w,float h,std::string_view s,int icon,int what,int arg,bool lit=false); void line();
  Renderer* r_=nullptr; Scene* s_=nullptr; phys::PhysicsWorld* p_=nullptr; World* w_=nullptr; Ground* g_=nullptr; Pantalla* pen_=nullptr; std::string file_; std::vector<Kind> kinds_; std::vector<Thing> things_; std::vector<Past> past_; std::vector<Zone> zones_; Entity root_, mark_; GpuMesh ring_; Camera cam_;
  bool on_=false, skyOpen_=false, dirty_=false; int shelf_=0, chosen_=-1, stick_=-1, look_=-1, drag_=-1, slide_=-1, shelfF_=-1, pinch_=-1; float bx_=0,by_=0,sx_=0,sy_=0, lx_=0,ly_=0, dx_=0,dy_=0, moved_=0, held_=0, scroll_=0, gx_=0,gz_=0, up_=0, still_=0; std::string say_; float sayAge_=9;
};
}
