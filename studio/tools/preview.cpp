// RAGON without a window: a script on stdin, pictures out.   ragon_preview <manifest> <assets> <home> <out prefix> [WxH] [scale] [phone]
//   run n | new name sample | open folder | click x y | drag x y x y | finger x y | fdrag x y x y | right x y dx dy | do action {json} | tab name | shot name | say panel        (units of the interface, not pixels)
#include "studio.h"
#ifdef NX_D3D12
#include "rhi/d3d12/D3D12Device.h"
#else
#include "rhi/vulkan/VulkanDevice.h"
#endif
#include <cstdio>
#include <fstream>
#ifdef __linux__
#include <malloc.h>
#endif
#include <iostream>
#include <sstream>
#include <thread>
using namespace nx;
int main(int c,char** v){
  if(c<5) return 2; ragon::StudioDesc g; g.assets=v[2]; g.home=v[3]; if(c>5) std::sscanf(v[5],"%ux%u",&g.width,&g.height); if(c>6) g.scale=(float)std::atof(v[6]); g.phone=c>7; std::string e;
#ifdef NX_D3D12
  rhi::D3D12DeviceDesc d; d.width=g.width; d.height=g.height; d.shaders=v[1]; d.software=std::getenv("NX_WARP")!=nullptr; d.debug=std::getenv("NX_VALID")!=nullptr; auto dev=rhi::createD3D12Device(d,&e);
#else
  rhi::VulkanDeviceDesc d; d.width=g.width; d.height=g.height; d.shaderManifest=v[1]; d.enableValidation=std::getenv("NX_VALID")!=nullptr; auto dev=rhi::createVulkanDevice(d,&e);
#endif
  if(!dev){ std::printf("device: %s\n",e.c_str()); return 1; } g.gpu=dev->deviceName(); if(g.phone){ g.left=g.right=44*g.scale; }
  { ragon::Studio s(*dev); if(!s.start(g,e)){ std::printf("start: %s\n",e.c_str()); return 1; } const auto run=[&](int n){ for(int i=0;i<n;i++) s.frame(1.f/30); }; const float k=g.scale; std::string line; while(std::getline(std::cin,line)){ std::istringstream in(line); std::string w; in>>w; float x=0,y=0,a=0,b=0;
      if(w=="run"){ int n=1; in>>n; run(n); } else if(w=="wait"){ int n=1; in>>n; for(int i=0;i<n;i++){ std::this_thread::sleep_for(std::chrono::milliseconds(200)); run(1); } } else if(w=="new"){ std::string n; int q=0; in>>n>>q; std::printf("new %s: %d\n",n.c_str(),s.create(n,q)); } else if(w=="open"){ std::string f; std::getline(in>>std::ws,f); std::printf("open: %d\n",s.open(f)); } else if(w=="tab"){ std::string n; in>>n; s.tab(n); run(2); }
      else if(w=="click"||w=="right"||w=="drag"){ in>>x>>y>>a>>b; const int q=w=="right"?1:0; s.mouse(x*k,y*k); run(2); s.button(q,true); run(1); if(w!="click"){ const float ex=w=="drag"?a:x+a, ey=w=="drag"?b:y+b; for(int i=1;i<=6;i++){ s.mouse((x+(ex-x)*(float)i/6)*k,(y+(ey-y)*(float)i/6)*k); run(1); } } s.button(q,false); run(2); }
      else if(w=="finger"||w=="fdrag"){ in>>x>>y>>a>>b; s.finger(5,0,x*k,y*k); run(2); if(w=="fdrag") for(int i=1;i<=6;i++){ s.finger(5,1,(x+(a-x)*(float)i/6)*k,(y+(b-y)*(float)i/6)*k); run(1); } else { a=x; b=y; } s.finger(5,2,a*k,b*k); run(2); }
      else if(w=="export"){ std::string n, f, q; in>>n; const bool ok=s.makeGame(n=="phone",f,q); std::printf("export %s: %d %s %s\n",n.c_str(),ok,f.c_str(),q.c_str()); }
      else if(w=="wear"){ std::string n; in>>n; std::printf("wear %s: %d\n",n.c_str(),s.dress(n)); }
      else if(w=="balls"){ int per=6, i=0; in>>per; std::string n; auto& e=s.editor(); { const Json r=e.perform("create.cube"); const ObjectId id=(ObjectId)r["id"].asU64(); Transform t=e.world().local(id); t.position={5,4,-1.4f}; t.scale={40,30,.1f}; e.world().setLocal(id,t); e.setProperty(id,"MeshRenderer","castShadows",false); const std::string m=e.createMaterial("Fondo"); MaterialAsset a; a.name="Fondo"; a.baseColor[0]=.10f; a.baseColor[1]=.11f; a.baseColor[2]=.14f; a.roughness=1; e.setMaterialAsset(m,a); e.assignMaterial(id,m); } while(in>>n){ const std::string kind=n.find("portal")==0?"create.plane":"create.sphere"; const Json r=e.perform(kind); const ObjectId id=(ObjectId)r["id"].asU64(); Transform t=e.world().local(id); t.position={(float)(i%per)*1.25f,(float)(i/per)*-1.25f+6.6f,0}; t.scale={1,1,1}; if(kind=="create.plane"){ t.rotation=Quat::fromAxisAngle({1,0,0},1.5708f); } e.world().setLocal(id,t); e.select(id); const size_t c=n.find('@'); if(c!=std::string::npos){ s.dress(n.substr(c+1)); n.resize(c); } s.dress(n); i++; } e.showGrid=e.showAxes=false; e.clearSelection(); }      // one ball for each, in rows
      else if(w=="hold"){ int n=30; in>>x>>y>>a>>b>>n; s.finger(7,0,x*k,y*k); run(2); s.finger(7,1,a*k,b*k); run(n); }      // a finger that stays: let go with "free"
      else if(w=="free"){ s.finger(7,2,0,0); run(1); }
#ifdef __GLIBC__
      else if(w=="trim"){ malloc_trim(0); const struct mallinfo2 m=mallinfo2(); std::printf("heap in use %zu MB, large blocks %zu MB\n",m.uordblks>>20,m.hblkhd>>20); std::ifstream f("/proc/self/status"); for(std::string l;std::getline(f,l);) if(l.rfind("Rss",0)==0) std::printf("%s\n",l.c_str()); }
#endif
      else if(w=="bare"){ s.bare=true; auto& e=s.editor(); auto& q=e.world().renderer().settings; q.dynamicResolution.enabled=false; q.renderScale=1; q.shadows.maxDistance=110; q.shadows.cascadeCount=3; e.showGrid=e.showAxes=e.showIcons=false; e.camera.farZ=2500; }
      else if(w=="cam"){ float c=0, d=0; in>>x>>y>>a>>b>>c>>d; auto& m=s.editor().camera; m.target={x,y,a}; m.distance=b; m.pitch=c; m.yaw=d; }      // where it looks x y z, how far, pitch, yaw
      else if(w=="wheel"){ in>>x; s.mouse(700*k,300*k); run(1); for(int i=0;i<std::abs((int)x);i++){ s.wheel(0,x>0?1.f:-1.f); run(1); } }
      else if(w=="do"){ std::string q, j; in>>q; std::getline(in,j); Json o=Json::object(); if(!j.empty()) Json::parse(j,o); std::printf("%s: %s\n",q.c_str(),s.editor().perform(q,o).dump().substr(0,300).c_str()); } else if(w=="say"){ std::string q; in>>q; std::printf("%s\n",s.editor().panel(q).dump().substr(0,1500).c_str()); }
      else if(w=="shot"){ std::string n; in>>n; std::vector<uint8_t> px; uint32_t W=0,H=0; if(dev->readbackDrawable(px,W,H)){ FILE* f=std::fopen((std::string(v[4])+n+".ppm").c_str(),"wb"); std::fprintf(f,"P6 %u %u 255\n",W,H); std::vector<uint8_t> t((size_t)W*H*3); for(size_t i=0;i<(size_t)W*H;i++) for(size_t z=0;z<3;z++) t[i*3+z]=px[i*4+2-z]; std::fwrite(t.data(),1,t.size(),f); std::fclose(f); } } } }
  for(const auto& l:Log::instance().snapshot(LogLevel::Warning)) std::printf("%s: %s\n",l.level==LogLevel::Error?"error":"warning",l.message.c_str()); std::printf("validation errors: %zu\n",dev->validationErrorCount()); for(auto& m:dev->diagnostics()) std::printf("diag: %.300s\n",m.c_str()); return 0; }
