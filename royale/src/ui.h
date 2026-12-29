#pragma once
// The screen: touch controls and what the rules want to say. Same code and same picture on every device; the platform only passes fingers in pixels.
#include "input.h"
#include "render/Renderer.h"
#include <array>
#include <string>
#include <string_view>
namespace royale {
using namespace nx;
struct Hud { bool lobby=false; int shown=2; float age=0; float health=100, stamina=1; Stance stance=Stance::Stand; bool sprinting=false, alive=true; std::string text; bool mark=false; float markX=0, markY=0, markDist=0; std::string stats; float x=0, z=0, yaw=0; int region=0; float below=0, sink=0, burn=0;      // mark: place on the screen, pixels
  RulesOut can; bool aiming=false, glass=false; float gap=20; float hitAge=9; bool hitHead=false, hitFell=false; struct Number { float x, y, age, damage; bool head; }; std::vector<Number> numbers; };       // gap: half opening of the sight, pixels
class Ui {
public:
  bool create(Renderer& r,const std::string& assets,const Image& chart,std::string& err); void resize(float w,float h,float inset=0);      // inset: pixels at the left and the right that the glass of the phone rounds off or a camera covers; what fills the screen still fills it
  void touch(int finger,int phase,float x,float y);                      // phase: 0 down, 1 move, 2 up / lost
  void take(Input& in); bool aiming()const{ return aim_; } bool mapOpen()const{ return map_; } bool bagOpen()const{ return bag_; }                                                  // what the fingers did since the last call
  bool lobby=false, closeUp=false; int mode=0, quality=-1, best=3; int page()const{ return page_; } void quiet(); /* mode: 50, 25 or 10 people; quality: -1 by itself, 0..3 */ void draw(const Hud& h); const UiLayer& layer()const{ return l_; } float sensitivity=1.f; bool controls=true, keys=false;      /* keys: keyboard and mouse: no buttons on the glass; what can be chosen is chosen with the pointer */ bool pointer()const{ return lobby||bag_||map_||over_; } int nearest()const{ return near_; } void closeAll(){ bag_=map_=false; page_=0; } void toggle(bool map){ if(map){ map_=!map_; bag_=false; } else { bag_=!bag_; map_=false; } aim_=false; }
  float textWidth(std::string_view s,float size)const;
private:
  enum { kFire, kFire2, kAim, kJump, kCrouch, kProne, kReload, kNade, kHeal, kBag, kAgain, kMap, kButtons }; void ringOn(float X,float Y,float s,float x0,float z0,float metres,const RulesOut& o); void match(const Hud& h); void front(const Hud& h); void title(float x,float y,float w,float a); void button(float x,float y,float w,float h,std::string_view s,int icon_,Vec3 edge,float a,int action,int arg); void arm(int item,float x,float y,float w,Vec3 c,float a); int page_=0, weapon_=2; float opened_=9; void photo(int item,float x,float y,float w,float a);
  struct Held { int n=0, state=0, item=0, mag=0; std::string_view name, rounds, mode; }; struct Row { int item=0, n=0; std::string_view name; bool use=false; }; void pack(const Hud& h,const Row* row,int rows,const Held* hands,int held,int load,int room); int chosen_=-1; float pullX_[2]{}, pullY_[2]{}, lift_=0; bool changed_=false; int near_=-1; struct Button { float x=0,y=0,r=0; bool down=false, hit=false, shown=true; }; struct Zone { float x,y,w,h; int action,arg; };      // zones: rows and slots that can be touched, as drawn last
  void box(float x,float y,float w,float h,Vec3 c,float a,float radius=0,float border=0); void ring(float x,float y,float r,float inner,Vec3 c,float a,float from=0,float to=1); void icon(int k,float x,float y,float size,Vec3 c,float a); void compass(float x,float y,float r,float yaw,Vec3 c); void text(std::string_view s,float x,float y,float size,Vec3 c,float a,float align=0); void push(const float (&rect)[4],const float (&uv)[4],Vec3 c,float a,const float (&shape)[4]);
  enum Pic { pTienda, pMisiones, pCarrera, pEntrenar, pAjustes, pAlmacen, pArmas, pPersonaje, pFicha, pMedalla, pReloj }; TextureId chart_, front_; void pic(float x,float y,float w,float h,float sx,float sy,float sw,float sh,float a,float radius=0,Vec3 c={1,1,1}); void solid(Pic i,float x,float y,float size,float a);      // from the picture of the lobby: tools/arte/lobby.py
  UiLayer l_; float w_=1600,h_=720,u_=1,inset_=0; std::array<Button,kButtons> b_; float baseX_=0,baseY_=0,homeX_=0,homeY_=0,stickX_=0,stickY_=0,lookX_=0,lookY_=0,lastX_=0,lastY_=0; int stick_=-1, look_=-1; std::array<int,kButtons> held_; bool over_=false, sprint_=false, aim_=false, bag_=false, map_=false; int region_=0; float told_=9; std::vector<Zone> zones_; int slot_=-1, action_=0, arg_=0; float fov_=1;
public: void zoom(float k){ fov_=k; } float slow()const{ return fov_; } bool over(float x,float y)const{ for(const Zone& z:zones_) if(x>=z.x&&x<=z.x+z.w&&y>=z.y&&y<=z.y+z.h) return true; return false; }                                    // looking is slower through a sight
  bool precise=false; bool changed(){ const bool c=changed_; changed_=false; return c; }      // the way of aiming, kept by the game
  void drag(float dx,float dy,int finger=3){ touch(finger,1,lastX_+dx*u_,lastY_+dy*u_); }           // tests: the finger that looks, in units of the screen
  bool press(const std::string& button,bool down,int finger=7);          // tests: by name
};
}
