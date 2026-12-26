// Headless preview of the phone build: runs PlayHost on the Vulkan backend (software device on CI) and writes PPM screenshots.
// usage: play_preview <spv manifest> <assets dir> <work dir> <out prefix> [WxH] [low|medium]
// Script on stdin, one command per line:  run <frames> | move x y | look dx dy | jump | camera | zoom f | hour h | tp x y z | drive steer gas brake hand | action (car in/out) | lights | car x z yaw | carinfo | shot name | rec name shots every (a sequence: name_00.ppm, one picture each `every` frames) | wav name (raw 48 kHz stereo floats since the last one)
#include "platform/play/PlayHost.h"
#ifdef NX_METAL
#include "platform/macos/MetalPreview.h"
#else
#include "rhi/vulkan/VulkanDevice.h"
#endif
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include "core/Profiler.h"
#include <sstream>
int main(int argc,char** argv){
  if(argc<5){ std::printf("usage: play_preview manifest assets workdir outprefix [WxH] [low|medium]\n"); return 2; }
  nx::play::HostDesc d; d.width=360; d.height=800; if(argc>5) std::sscanf(argv[5],"%ux%u",&d.width,&d.height); if(argc>6&&std::string(argv[6])=="medium") d.quality=nx::play::Quality::Medium;
  if(const char* s=std::getenv("NX_SAMPLES")) d.samples=(uint32_t)std::atoi(s);
  d.fixedResolution=!std::getenv("NX_DYNRES");                       // the software device is slow: show what a real GPU would
#ifdef NX_METAL
  const bool window=false; std::string e; auto dev=MetalPreview::create(d.width,d.height,argv[1],&e);      // the first argument is the .metallib
#else
  nx::rhi::VulkanDeviceDesc vd; const bool window=std::getenv("NX_WINDOW")!=nullptr;   // NX_WINDOW=1: real swapchain on VK_EXT_headless_surface (no screenshots), to exercise presentation
  if(window){ vd.instanceExtensions={"VK_KHR_surface","VK_EXT_headless_surface"}; vd.surface=[](VkInstance i)->VkSurfaceKHR{ auto fn=(PFN_vkCreateHeadlessSurfaceEXT)vkGetInstanceProcAddr(i,"vkCreateHeadlessSurfaceEXT"); VkHeadlessSurfaceCreateInfoEXT ci{VK_STRUCTURE_TYPE_HEADLESS_SURFACE_CREATE_INFO_EXT}; VkSurfaceKHR s=VK_NULL_HANDLE; return fn&&fn(i,&ci,nullptr,&s)==VK_SUCCESS?s:VK_NULL_HANDLE; }; } vd.width=d.width; vd.height=d.height; vd.shaderManifest=argv[1]; vd.enableValidation=!std::getenv("NX_NOVALID"); std::string e; auto dev=nx::rhi::createVulkanDevice(vd,&e);
#endif
  if(!dev){ std::printf("device: %s\n",e.c_str()); return 1; } d.assetsRoot=argv[2]; d.projectDir=argv[3];
  int rc=0; { nx::play::PlayHost host; if(!host.start(*dev,d,&e)){ std::printf("start: %s\n",e.c_str()); return 1; }
    std::vector<float> pcm; std::string line, worstAt; double worst=0; int slow=0; while(std::getline(std::cin,line)){ std::istringstream in(line); std::string c; in>>c; float x=0,y=0,z=0; int n=0;
      if(c=="run"){ in>>n; for(int k=0;k<n;k++){ const uint64_t t0=nx::cpuClockNs(); host.frame(1.f/30.f); const double ms=(double)(nx::cpuClockNs()-t0)*1e-6; if(ms>worst){ worst=ms; worstAt=host.stats(); } slow+=ms>60; pcm.resize(pcm.size()+3200); host.renderAudio(&pcm[pcm.size()-3200],1600); } }
      else if(c=="wav"){ std::string name; in>>name; std::ofstream o(std::string(argv[4])+name+".f32",std::ios::binary); o.write((const char*)pcm.data(),(std::streamsize)(pcm.size()*4)); std::printf("%s: %.1f s | %s\n",name.c_str(),(double)pcm.size()/96000.0,host.audioReport().c_str()); pcm.clear(); }
      else if(c=="move"){ in>>x>>y; host.move(x,y); } else if(c=="look"){ in>>x>>y; host.look(x,y); } else if(c=="jump") host.jump(); else if(c=="camera") host.cycleCamera(); else if(c=="zoom"){ in>>x; host.zoom(x); }
      else if(c=="hour"){ in>>x; host.setTimeOfDay(x); } else if(c=="tp"){ in>>x>>y>>z; host.teleport(x,y,z); }
      else if(c=="drive"){ int h=0; in>>x>>y>>z>>h; host.drive(x,y,z,h!=0); } else if(c=="action") host.carAction(); else if(c=="lights") host.carLights(); else if(c=="shift"){ in>>x; host.carShift((int)x); } else if(c=="manual") host.carManual(); else if(c=="use") host.use(); else if(c=="floor"){ in>>x; host.goToFloor((int)x); } else if(c=="placeinfo"){ const auto p=host.place(); std::printf("place: prompt %d cabin %d moving %d floors %d level %d\n",p.prompt,(int)p.cabin,(int)p.moving,p.floors,p.level); } else if(c=="car"){ in>>x>>y>>z; host.placeCar(x,y,z); }
      else if(c=="carinfo"){ const auto s=host.car(); std::printf("car: near %d driving %d %.1f km/h %c%d%s lights %d height %.3f\n",(int)s.near,(int)s.driving,s.kmh,s.gear,s.number,s.manual?"m":"",(int)s.lights,s.height); }
      else if(c=="gfx"){ nx::play::GraphicsOptions o; int q=1,sh=1; in>>q>>sh>>o.sharpness; o.detail=(nx::play::Detail)q; o.shadows=sh!=0; host.setGraphics(o); }
      else if(c=="prof"){   // prof N: runs N frames and prints main-thread CPU ms per frame and zone
        in>>n; auto& P=nx::Profiler::instance(); P.setCpuClock(true); P.setEnabled(true); P.reset(); std::map<std::string,double> sum; double all=0; for(int k=0;k<n;k++){ const uint64_t t=nx::cpuClockNs(); host.frame(1.f/30.f); all+=(double)(nx::cpuClockNs()-t)*1e-6; P.endFrame(); for(auto& z:P.lastFrame()) sum[z.name]+=z.ms; }
        std::printf("CPU/frame %.2f ms:",all/n); for(auto& z:sum) if(z.second/n>.01) std::printf(" %s %.2f",z.first.c_str(),z.second/n); std::printf("\n"); P.setEnabled(false); }
      else if(c=="people") std::printf("people: %s\n",host.people().c_str());
      else if(c=="nivel"){ int k=0; in>>k; host.setEconomy(k); }
      else if(c=="fly"){   // fly out.mp4 frames back  x y z yaw pitch fov (start)  x y z yaw pitch fov (end): films a camera move at 30 fps, the player waits `back` metres behind the lens (back<0: she stays where she is and may walk)
        std::string name; float back=0, A[6], B[6]; in>>name>>n>>back; for(float& q:A) in>>q; for(float& q:B) in>>q; char cmd[512]; std::snprintf(cmd,sizeof cmd,"ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s %ux%u -r 30 -i - -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p %s%s",d.width,d.height,argv[4],name.c_str()); FILE* p=popen(cmd,"w"); if(!p){ std::printf("no ffmpeg\n"); break; }
        for(int k=-24;k<n;k++){ float t=std::max(0.f,(float)k/(float)std::max(1,n-1)), C[6]; for(int i=0;i<6;i++) C[i]=A[i]+(B[i]-A[i])*t; host.film(true,C[0],C[1],C[2],C[3],C[4],C[5]); if(back>=0){ const float a=C[3]*3.14159265f/180.f; host.teleport(C[0]+std::sin(a)*back,.3f,C[2]+std::cos(a)*back); } host.frame(1.f/30.f); if(k<0) continue; std::vector<uint8_t> px; uint32_t w=0,h=0; if(!dev->readbackDrawable(px,w,h)){ rc=1; break; } fwrite(px.data(),1,(size_t)w*h*4,p); }
        pclose(p); host.film(false); std::printf("%s | %s\n",name.c_str(),host.stats().c_str()); }
      else if(c=="detail"){ int k=1; float q=.7f; in>>k>>q; nx::play::GraphicsOptions o; o.detail=(nx::play::Detail)k; o.sharpness=q; host.setGraphics(o); }      // 0 = 70 % of the size, as a phone that is short of time
      else if(c=="weather"){ int k=0; in>>k; host.setWeather(k); }
      else if(c=="sky") std::printf("sky: %s\n",host.weatherReport().c_str());
      else if(c=="answer"){ int k=0; in>>k; host.answer(k); }
      else if(c=="dialog"){ std::string s=host.dialog(); for(char& q:s) if(q=='\t') q='|'; std::printf("dialog: %s\ncaption: %s\n",s.c_str(),host.captions().c_str()); }
      else if(c=="money") std::printf("money: %s | %s | prompt %d\n",host.moneyText().c_str(),host.moneyEvent().c_str(),host.place().prompt);
      else if(c=="district") std::printf("district: %s\n",host.district().c_str());
      else if(c=="passes"){ for(auto& t:dev->passTimes()) std::printf("%s %.1f | ",t.name.c_str(),t.ms); std::printf("%s\n",host.stats().c_str()); }
      else if(c=="worst"){ std::printf("worst frame %.1f ms, %d over 60 | %s\n",worst,slow,worstAt.c_str()); worst=0; slow=0; }   // main-thread time of the slowest frame since the last call
      else if(c=="background"){ dev->releaseSurface(); for(int k=0;k<3;k++) host.frame(1.f/30.f); if(!dev->restoreSurface(d.width,d.height)){ std::printf("restoreSurface failed\n"); rc=1; } }
      else if(c=="shot"&&window) std::printf("%s\n",host.stats().c_str());
      else if(c=="shot"||c=="rec"){ std::string name; in>>name; int shots=1, every=0; if(c=="rec") in>>shots>>every;
        for(int k=0;k<shots;k++){ for(int f=0;f<every;f++){ const uint64_t t0=nx::cpuClockNs(); host.frame(1.f/30.f); const double ms=(double)(nx::cpuClockNs()-t0)*1e-6; if(ms>worst){ worst=ms; worstAt=host.stats(); } slow+=ms>60; } std::vector<uint8_t> px; uint32_t w=0,h=0; if(!dev->readbackDrawable(px,w,h)){ std::printf("readback failed\n"); rc=1; break; }
        char num[8]=""; if(c=="rec") std::snprintf(num,sizeof num,"_%02d",k);
        std::ofstream o(std::string(argv[4])+name+num+".ppm",std::ios::binary); o<<"P6\n"<<w<<" "<<h<<"\n255\n"; for(size_t k=0;k<(size_t)w*h;k++){ const char t[3]={(char)px[k*4+2],(char)px[k*4+1],(char)px[k*4]}; o.write(t,3); }
        if(k==0||k==shots-1) std::printf("%s: feet %.2f %.2f %.2f swim %d | %s\n",name.c_str(),host.feetX(),host.feetY(),host.feetZ(),(int)host.swimming(),host.stats().c_str()); } } } }
  std::printf("validation errors: %zu\n",dev->validationErrorCount()); int shown=0; for(auto& m:dev->diagnostics()) if(shown++<12) std::printf("diag: %.600s\n",m.c_str());
  return rc||dev->validationErrorCount()?1:0; }
