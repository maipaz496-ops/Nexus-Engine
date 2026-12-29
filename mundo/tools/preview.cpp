// The open world without a phone: a script on stdin, pictures out.   mundo_preview <manifest> <assets> <out prefix> [WxH] [level]
//   go x z yawDeg | run n | hold x y (more than 1: runs) | free | jump | look yawDeg pitchDeg | film dx dy dz tx ty tz (from her feet) | eye x y z yaw pitch (y over the ground) | hour h | shot name | say
#include "../src/aventura.h"
#include "core/Log.h"
#ifdef NX_METAL      // the same pictures from the Metal code of the iPhone: the first argument is the .metallib
#include "MetalPreview.h"
#else
#include "rhi/vulkan/VulkanDevice.h"
#endif
#include <chrono>
#include <cstdio>
#include <iostream>
#include <sstream>
using namespace mundo;
int main(int c,char** v){
  if(c<4) return 2; Start g; g.assets=v[2]; g.fixed=true; g.level=3; if(c>4) std::sscanf(v[4],"%ux%u",&g.width,&g.height); if(c>5) g.level=std::atoi(v[5]); std::string e;
#ifdef NX_METAL
  auto dev=MetalPreview::create(g.width,g.height,v[1],&e); g.gpu="Apple";
#else
  rhi::VulkanDeviceDesc d; d.width=g.width; d.height=g.height; d.shaderManifest=v[1]; d.enableValidation=std::getenv("NX_VALID")!=nullptr; auto dev=rhi::createVulkanDevice(d,&e);
#endif
  if(!dev){ std::printf("device: %s\n",e.c_str()); return 1; }
  { Aventura w; const auto t0=std::chrono::steady_clock::now(); if(!w.start(*dev,g,e)){ std::printf("start: %s\n",e.c_str()); return 1; } std::printf("ready in %.1f s\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count()); royale::Input hold; std::string line; while(std::getline(std::cin,line)){ std::istringstream in(line); std::string k; in>>k; float a=0,b=0,q=0,p=0,r=0,s=0; if(k=="go"){ in>>a>>b>>q; w.film=nullptr; w.go(a,b,q*kPi/180); } else if(k=="run"){ int n=1; in>>n; for(int i=0;i<n;i++){ w.frame(1.f/30,hold); hold.jump=false; } } else if(k=="hold"){ in>>a>>b; const float l=std::hypot(a,b); hold.sprint=l>1.01f; hold.moveX=l>1?a/l:a; hold.moveY=l>1?b/l:b; } else if(k=="free") hold={}; else if(k=="jump") hold.jump=true; else if(k=="look"){ in>>a>>b; w.look(a*kPi/180,b*kPi/180); } else if(k=="hour"){ in>>a; w.sky(a); }
      else if(k=="film"){ in>>a>>b>>q>>p>>r>>s; const Vec3 o{a,b,q}, t{p,r,s}; w.film=[o,t,&w](const Camera& c2){ Camera n=c2; const Vec3 f=w.her().feet(); n.position=f+o; const Vec3 dir=normalize(f+t-n.position); n.yaw=std::atan2(-dir.x,-dir.z); n.pitch=std::asin(dir.y); n.nearZ=.05f; return n; }; } else if(k=="eye"){ in>>a>>b>>q>>p>>r; const Vec3 at{a,w.world().height(a,q)+b,q}; const float yy=p*kPi/180, pp=r*kPi/180; w.film=[at,yy,pp](const Camera& c2){ Camera n=c2; n.position=at; n.yaw=yy; n.pitch=pp; return n; }; } else if(k=="ui"){ int o=1; in>>o; w.ui=o!=0; } else if(k=="press"){ std::string n; in>>n; w.screen().press(n); } else if(k=="shop"){ std::string n; in>>n; if(n=="in"){ w.touch(9,0,g.width-62*g.height/720.f,96*g.height/720.f); w.touch(9,2,0,0); } else w.workshop().press(n); } else if(k=="tap"||k=="drag"){ in>>a>>b; w.touch(9,0,a,b); if(k=="drag"){ in>>q>>p; for(int i=1;i<=8;i++) w.touch(9,1,a+(q-a)*i/8,b+(p-b)*i/8); a=q; b=p; } w.touch(9,2,a,b); } else if(k=="follow") w.film=nullptr;
      else if(k=="shot"){ std::string n; in>>n; std::vector<uint8_t> px; uint32_t W=0,H=0; if(dev->readbackDrawable(px,W,H)){ FILE* f=std::fopen((std::string(v[3])+n+".ppm").c_str(),"wb"); std::fprintf(f,"P6 %u %u 255\n",W,H); std::vector<uint8_t> t((size_t)W*H*3); for(size_t q2=0;q2<(size_t)W*H;q2++) for(size_t z=0;z<3;z++) t[q2*3+z]=px[q2*4+2-z]; std::fwrite(t.data(),1,t.size(),f); std::fclose(f); } } else if(k=="say"){ const Vec3 f=w.her().feet(); std::printf("at %.1f %.1f %.1f  triangles %u  draws %u  waiting %zu\n",f.x,f.y,f.z,w.stats().triangles,w.stats().drawCalls,w.ground().waiting()); } } }
  { int n=0; for(const auto& l:Log::instance().snapshot(LogLevel::Warning)) if(n++<12) std::printf("warning: %s\n",l.message.c_str()); } std::printf("validation errors: %zu\n",dev->validationErrorCount()); for(auto& m:dev->diagnostics()) std::printf("diag: %.300s\n",m.c_str()); return 0; }
