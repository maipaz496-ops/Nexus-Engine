#pragma once
// The screen: touch controls and what the rules want to say. Same code and same picture on every device; the platform only passes fingers in pixels.
#include "input.h"
#include "render/Renderer.h"
#include <array>
#include <string>
#include <string_view>
namespace royale {
using namespace nx;
struct Hud { float health=100, stamina=1; Stance stance=Stance::Stand; bool sprinting=false; std::string text; bool mark=false; float markX=0, markY=0, markDist=0; std::string stats; };   // mark: place on the screen, pixels
class Ui {
public:
  bool create(Renderer& r,const std::string& assets,std::string& err); void resize(float w,float h);
  void touch(int finger,int phase,float x,float y);                      // phase: 0 down, 1 move, 2 up / lost
  void take(Input& in);                                                  // what the fingers did since the last call
  void draw(const Hud& h); const UiLayer& layer()const{ return l_; } float sensitivity=1.f; bool controls=true;
  float textWidth(std::string_view s,float size)const;
private:
  enum { kJump, kCrouch, kProne, kAgain, kButtons }; struct Button { float x=0,y=0,r=0; bool down=false, hit=false; };
  void box(float x,float y,float w,float h,Vec3 c,float a,float radius=0,float border=0); void ring(float x,float y,float r,float inner,Vec3 c,float a,float from=0,float to=1); void icon(int k,float x,float y,float size,Vec3 c,float a); void text(std::string_view s,float x,float y,float size,Vec3 c,float a,float align=0); void push(const float (&rect)[4],const float (&uv)[4],Vec3 c,float a,const float (&shape)[4]);
  UiLayer l_; float w_=1600,h_=720,u_=1; std::array<Button,kButtons> b_; float baseX_=0,baseY_=0,homeX_=0,homeY_=0,stickX_=0,stickY_=0,lookX_=0,lookY_=0,lastX_=0,lastY_=0; int stick_=-1, look_=-1; std::array<int,kButtons> held_{-1,-1,-1,-1}; bool sprint_=false;
};
}
