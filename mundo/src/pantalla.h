#pragma once
// The screen of the open world: a stick on the left, looking on the right, jump, a small map; the big map takes her to any portal that is touched.
#include "input.h"
#include "render/Renderer.h"
#include "world.h"
#include <string>
#include <string_view>
namespace mundo {
class Taller;
class Pantalla {
  friend class Taller;      // the workshop draws with the same pen
public:
  struct Seen { Vec3 at; float yaw=0; Land land=kAlba; std::string note; float dark=0; float age=0; /* since she came into this land */ std::string_view place; };
  bool create(Renderer& r,const World& w,const std::string& assets,std::string& err); void resize(float w,float h,float inset); void touch(int finger,int phase,float x,float y); void take(royale::Input& in); void draw(const Seen& s); const UiLayer& layer()const{ return l_; }
  int chosen(){ const int c=chosen_; chosen_=-1; return c; }      // the place she wants to go to
  bool mapOpen()const{ return open_; } void press(const std::string& n);      // tools: "map", "jump", "portal<k>"
private:
  void push(float x,float y,float w,float h,const float (&uv)[4],Vec3 c,float a,const float (&s)[4]); void box(float x,float y,float w,float h,Vec3 c,float a,float r=0,float border=0); void ring(float x,float y,float r,float in,Vec3 c,float a); void icon(int k,float x,float y,float s,Vec3 c,float a); float width(std::string_view s,float size)const; void text(std::string_view s,float x,float y,float size,Vec3 c,float a,float align=0); void picture(float x,float y,float w,float h,float u,float v,float uw,float vh,float a,float r); void chart(float& x,float& y,float& w,float& h)const;
  const World* world_=nullptr; UiLayer l_; float w_=1600, h_=720, u_=1, inset_=0; int stick_=-1, look_=-1, jumpF_=-1, chosen_=-1; float bx_=0, by_=0, sx_=0, sy_=0, lx_=0, ly_=0, dx_=0, dy_=0; bool run_=false, jump_=false, open_=false;
};
const char* landName(Land l); const char* landWords(Land l);
}
