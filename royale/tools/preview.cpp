// The game without a phone: the same code on a software GPU, driven by a script on stdin; writes pictures.   preview <manifest> <assets> <save dir> <rules lib> <out prefix> [WxH] [lite|high]
//   run n | hold x y (joystick, -1..1; more than 1 = sprint) | free | press jump|crouch|prone|again | view yaw pitch (degrees) | turn dx dy (degrees) | tp x y z | shot name | say | expect stance|mark|state|alive|y ...
#include "../src/game.h"
#include "rhi/vulkan/VulkanDevice.h"
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>
using namespace royale;
int main(int c,char** v){
  if(c<6){ std::printf("usage: preview manifest assets save rules out [WxH] [lite|high]\n"); return 2; } GameDesc g; g.assets=v[2]; g.save=v[3]; g.rules=v[4]; g.fixedResolution=true; g.log=[](const char* s){ std::printf("%s\n",s); }; if(c>6) std::sscanf(v[6],"%ux%u",&g.width,&g.height); if(c>7) g.lite=std::string(v[7])!="high";
  rhi::VulkanDeviceDesc d; d.width=g.width; d.height=g.height; d.shaderManifest=v[1]; d.enableValidation=std::getenv("NX_VALID")!=nullptr; std::string e; auto dev=rhi::createVulkanDevice(d,&e); if(!dev){ std::printf("device: %s\n",e.c_str()); return 1; } int bad=0;
  { Game game; if(!game.start(*dev,g,e)){ std::printf("start: %s\n",e.c_str()); return 1; } game.showStats=std::getenv("NX_STATS")!=nullptr; const float W=(float)g.width, H=(float)g.height, u=std::min(W,H)/720.f; std::string line; bool stick=false;
    while(std::getline(std::cin,line)){ std::istringstream in(line); std::string k; in>>k; float x=0,y=0,z=0; Ui& ui=game.ui();
      if(k=="run"){ int n=1; in>>n; const bool draw=std::getenv("NX_FAST")==nullptr; (void)draw; for(int i=0;i<n;i++) game.frame(1.f/30.f); }
      else if(k=="hold"){ in>>x>>y; const float bx=190*u, by=H-190*u; if(!stick){ ui.touch(1,0,bx,by); stick=true; } ui.touch(1,1,bx+x*92*u,by-y*92*u); } else if(k=="free"){ ui.touch(1,2,0,0); stick=false; }
      else if(k=="press"){ std::string b; in>>b; const float px=b=="jump"?W-120*u:b=="crouch"?W-150*u:b=="prone"?W-282*u:W-56*u, py=b=="jump"?H-250*u:b=="crouch"?H-108*u:b=="prone"?H-84*u:56*u; ui.touch(2,0,px,py); game.frame(1.f/30.f); ui.touch(2,2,px,py); }
      else if(k=="view"){ in>>x>>y; game.camera().set(x*kPi/180.f,y*kPi/180.f); } else if(k=="turn"){ in>>x>>y; game.camera().turn(x*kPi/180.f,y*kPi/180.f); } else if(k=="tp"){ in>>x>>y>>z; game.player().teleport({x,y,z},game.camera().yaw()); }
      else if(k=="shadows"){ int on=1; in>>on; game.renderer().settings.shadows.enabled=on!=0; }
      else if(k=="say"){ const Vec3 f=game.player().feet(); const auto& s=game.stats(); std::printf("at %.2f %.2f %.2f speed %.2f stance %d %s | %s | cam %.2f | hp %.0f breath %.2f | drawn %u tris %u calls %u cpu %.1f | shadows %u views %u casters, sun %.2f %.2f %.2f, %zu lights, %zu drawables\n",f.x,f.y,f.z,game.player().speed(),(int)game.player().stance(),game.figure().c_str(),game.text().c_str(),game.camera().distance(),game.rules().health,game.rules().stamina,s.drawn,s.triangles,s.drawCalls,game.cpuMs(),s.shadowViews,s.shadowCasters,game.renderer().skyState().sunDirection.x,game.renderer().skyState().sunDirection.y,game.renderer().skyState().sunDirection.z,game.renderer().lightCount(),game.renderer().drawableCount()); }
      else if(k=="expect"){ std::string w, a; in>>w>>a; std::string got; if(w=="stance") got=std::to_string((int)game.player().stance()); else if(w=="mark") got=std::to_string(game.rules().checkpoint); else if(w=="state") got=game.figure(); else if(w=="alive") got=std::to_string(game.rules().alive); else if(w=="above"||w=="below"){ const float f=game.player().feet().y; got=(w=="above"?f>std::stof(a):f<std::stof(a))?a:std::to_string(f); } const bool ok=got==a; bad+=!ok; std::printf("%s  %s %s%s\n",ok?"ok ":"BAD",w.c_str(),a.c_str(),ok?"":(" but "+got).c_str()); }
      else if(k=="shot"){ std::string n; in>>n; std::vector<uint8_t> px; uint32_t w=0,h=0; if(!dev->readbackDrawable(px,w,h)) continue; std::ofstream o(std::string(v[5])+n+".ppm",std::ios::binary); o<<"P6\n"<<w<<" "<<h<<"\n255\n"; std::vector<char> t((size_t)w*h*3); for(size_t i=0;i<(size_t)w*h;i++) for(int q=0;q<3;q++) t[i*3+(size_t)q]=(char)px[i*4+2-(size_t)q]; o.write(t.data(),(std::streamsize)t.size()); } } }
  std::printf("validation errors: %zu\n",dev->validationErrorCount()); for(auto& m:dev->diagnostics()) std::printf("diag: %.300s\n",m.c_str()); return bad||dev->validationErrorCount()?1:0; }
