#define VK_USE_PLATFORM_METAL_EXT 1
#import "NXPark.h"
#import <pthread.h>
#include "AppleAudioBackend.h"
#include "PlayHost.h"
#include "rhi/vulkan/VulkanDevice.h"
#include <algorithm>
#include <cstdio>
#include <chrono>
#include <condition_variable>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
namespace {
struct Engine {
  std::mutex mu; std::condition_variable cv; bool started=false, paused=false, idle=true; CAMetalLayer* layer=nil; uint32_t w=0,h=0; bool sized=false; std::string assets,data; uint64_t memory=0; std::string status="cargando";
  float mx=0,my=0,lookX=0,lookY=0,zoom=1,hour=-1,clock=0,volume=.8f,sharp=.7f,steer=0,gas=0,brake=0; int detail=1,shift=0,floor=-1; bool shadows=true,gfx=false,hand=false,jump=false,camera=false,action=false,lamps=false,manual=false,use=false; float car[9]={}, place[6]={}; int answer=-9, weather=-1; std::string dialog, captions; float where[8]={}; std::vector<float> dots;
} g;
void status(const std::string& s){ std::lock_guard<std::mutex> l(g.mu); g.status=s; }
void run(){
  std::unique_ptr<nx::rhi::IVulkanDevice> dev; std::unique_ptr<nx::play::PlayHost> host; std::string err; float volume=-1; bool dead=false; int frames=0; auto last=std::chrono::steady_clock::now();
  for(;;) @autoreleasepool {
    bool sized,jump,cam,gfx,hand,act,lamps,manual,use; float mx,my,lx,ly,zoom,hour,steer,gas,brake,vol; int shift,floor,answer,weather; std::vector<float> dots; uint32_t w,h; nx::play::GraphicsOptions opt;
    { std::unique_lock<std::mutex> l(g.mu);
      if(g.paused||dead){ g.idle=true; g.cv.notify_all(); g.cv.wait(l,[&]{ return !g.paused&&!dead; }); last=std::chrono::steady_clock::now(); } g.idle=false;
      sized=g.sized; g.sized=false; w=g.w; h=g.h; mx=g.mx; my=g.my; lx=g.lookX; ly=g.lookY; g.lookX=g.lookY=0; zoom=g.zoom; g.zoom=1; hour=g.hour; g.hour=-1; steer=g.steer; gas=g.gas; brake=g.brake; hand=g.hand; vol=g.volume;
      jump=g.jump; cam=g.camera; act=g.action; lamps=g.lamps; manual=g.manual; use=g.use; g.jump=g.camera=g.action=g.lamps=g.manual=g.use=false; shift=g.shift; g.shift=0; floor=g.floor; g.floor=-1; answer=g.answer; g.answer=-9; weather=host?g.weather:-1; if(host) g.weather=-1;
      gfx=g.gfx&&host; if(gfx) g.gfx=false; opt.detail=(nx::play::Detail)g.detail; opt.shadows=g.shadows; opt.sharpness=g.sharp; }
    if(!dev){
      nx::rhi::VulkanDeviceDesc d; d.width=w; d.height=h; d.framesInFlight=2; d.instanceExtensions={VK_KHR_SURFACE_EXTENSION_NAME,VK_EXT_METAL_SURFACE_EXTENSION_NAME}; d.shaderManifest=g.assets+"/shaders/manifest.json";
      d.surface=[](VkInstance vi)->VkSurfaceKHR{ VkMetalSurfaceCreateInfoEXT ci{VK_STRUCTURE_TYPE_METAL_SURFACE_CREATE_INFO_EXT}; ci.pLayer=g.layer; VkSurfaceKHR s=VK_NULL_HANDLE; return vkCreateMetalSurfaceEXT(vi,&ci,nullptr,&s)==VK_SUCCESS?s:VK_NULL_HANDLE; };
      dev=nx::rhi::createVulkanDevice(d,&err); if(!dev){ status("error: Video: "+err); dead=true; continue; }
      nx::play::HostDesc hd; hd.assetsRoot=g.assets; hd.projectDir=g.data; hd.width=w; hd.height=h; hd.deviceMemory=g.memory; hd.quality=nx::play::Quality::Low; hd.economy=0; hd.frameMs=16.7f; host=std::make_unique<nx::play::PlayHost>(); bool ok=false;
      try{ ok=host->start(*dev,hd,&err); } catch(const std::exception& e){ err=e.what(); }
      if(!ok){ status("error: "+err+" ["+dev->deviceName()+"]"); dead=true; continue; }
      host->attachAudio(nx::audio::makeAppleAudioBackend()); last=std::chrono::steady_clock::now(); continue; }
    if(volume!=vol){ volume=vol; host->setVolume(vol*1.25f); }
    if(!dev->restoreSurface(w,h)){ std::this_thread::sleep_for(std::chrono::milliseconds(50)); continue; }
    if(sized) host->resize(w,h);
    host->move(mx,my); host->drive(steer,gas,brake,hand); if(act) host->carAction(); if(lamps) host->carLights(); if(shift) host->carShift(shift); if(manual) host->carManual(); if(use) host->use(); if(floor>=0) host->goToFloor(floor);
    if(lx!=0||ly!=0) host->look(lx,ly); if(zoom!=1) host->zoom(zoom); if(jump) host->jump(); if(cam) host->cycleCamera(); if(hour>=0) host->setTimeOfDay(hour); if(gfx) host->setGraphics(opt); if(answer>=-1) host->answer(answer); if(weather>=0) host->setWeather(weather);
    const auto now=std::chrono::steady_clock::now(); const float dt=std::chrono::duration<float>(now-last).count(); last=now; host->frame(dt>0.f?dt:.016f);
    { const auto c=host->car(); const auto p=host->place(); const float cv[9]={(float)c.near,(float)c.driving,c.kmh,c.gear=='D'?2.f:c.gear=='R'?1.f:0.f,(float)c.lights,(float)c.inside,(float)c.braking,(float)c.number,(float)c.manual}, pv[6]={(float)p.prompt,(float)p.cabin,(float)p.moving,(float)p.floors,(float)p.level,(float)p.target};
      std::string dl=host->dialog(), cp=host->captions(); float wh[8]; host->where(wh,dots);
      std::lock_guard<std::mutex> l(g.mu); std::copy(cv,cv+9,g.car); std::copy(pv,pv+6,g.place); g.dialog.swap(dl); g.captions.swap(cp); std::copy(wh,wh+8,g.where); g.dots.swap(dots); }
    if(frames++%20==0){ std::string s="ok|"+host->district()+"|"+host->moneyText()+"|"+host->moneyEvent()+"\n"+dev->deviceName()+"\n"+host->stats(); const auto di=dev->diagnostics(); if(!di.empty()) s+="\nAviso: "+di.front().substr(0,90)+" ("+std::to_string(di.size())+")"; const float t=host->timeOfDay(); std::lock_guard<std::mutex> l(g.mu); g.status=s; g.clock=t; }
  } }
void* entry(void*){ pthread_setname_np("nexus.engine"); pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE,0); run(); return nullptr; }
template<class F> void put(F f){ std::lock_guard<std::mutex> l(g.mu); f(); }
}
@implementation NXPark
+ (void)startWithAssets:(NSString*)assets data:(NSString*)data layer:(CAMetalLayer*)layer width:(int)w height:(int)h {
  { std::lock_guard<std::mutex> l(g.mu); if(g.started) return; g.started=true; g.assets=assets.UTF8String; g.data=data.UTF8String; g.layer=layer; g.w=(uint32_t)w; g.h=(uint32_t)h; g.memory=NSProcessInfo.processInfo.physicalMemory; }
  pthread_attr_t a; pthread_attr_init(&a); pthread_attr_setstacksize(&a,8u<<20); pthread_attr_setdetachstate(&a,PTHREAD_CREATE_DETACHED); pthread_t t; pthread_create(&t,&a,entry,nullptr); pthread_attr_destroy(&a); }   // 512 KB, the default of a second thread here, is little for building the city
+ (void)resizeWidth:(int)w height:(int)h { put([&]{ if(g.w!=(uint32_t)w||g.h!=(uint32_t)h){ g.w=(uint32_t)w; g.h=(uint32_t)h; g.sized=true; } }); }
+ (void)setPaused:(BOOL)p { std::unique_lock<std::mutex> l(g.mu); g.paused=p; g.cv.notify_all(); if(p&&g.started) g.cv.wait_for(l,std::chrono::seconds(2),[]{ return g.idle; }); }
+ (void)moveX:(float)x y:(float)y { put([&]{ g.mx=x; g.my=y; }); }
+ (void)lookX:(float)x y:(float)y { put([&]{ g.lookX+=x; g.lookY+=y; }); }
+ (void)zoom:(float)f { put([&]{ g.zoom*=f; }); }
+ (void)driveSteer:(float)s gas:(float)a brake:(float)b hand:(BOOL)h { put([&]{ g.steer=s; g.gas=a; g.brake=b; g.hand=h; }); }
+ (void)jump { put([]{ g.jump=true; }); }
+ (void)camera { put([]{ g.camera=true; }); }
+ (void)action { put([]{ g.action=true; }); }
+ (void)lamps { put([]{ g.lamps=true; }); }
+ (void)manual { put([]{ g.manual=true; }); }
+ (void)use { put([]{ g.use=true; }); }
+ (void)shift:(int)d { put([&]{ g.shift=d; }); }
+ (void)goToFloor:(int)n { put([&]{ g.floor=n; }); }
+ (void)setHour:(float)h { put([&]{ g.hour=h; }); }
+ (float)hour { std::lock_guard<std::mutex> l(g.mu); return g.clock; }
+ (void)setVolume:(float)v { put([&]{ g.volume=v; }); }
+ (void)setDetail:(int)d shadows:(BOOL)s sharpness:(float)k { put([&]{ g.detail=d<0?0:d>3?3:d; g.shadows=s; g.sharp=k; g.gfx=true; }); }
+ (float)car:(int)i { std::lock_guard<std::mutex> l(g.mu); return i>=0&&i<9?g.car[i]:0.f; }
+ (float)place:(int)i { std::lock_guard<std::mutex> l(g.mu); return i>=0&&i<6?g.place[i]:0.f; }
+ (NSString*)dialog { std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.dialog; } return [NSString stringWithUTF8String:s.c_str()]?:@""; }
+ (NSString*)captions { std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.captions; } return [NSString stringWithUTF8String:s.c_str()]?:@""; }
+ (void)answer:(int)n { put([&]{ g.answer=n<-1?-1:n; }); }
+ (void)setWeather:(int)k { put([&]{ g.weather=k; }); }
+ (NSArray<NSNumber*>*)mapState { std::vector<float> v; { std::lock_guard<std::mutex> l(g.mu); v.assign(g.where,g.where+8); v.insert(v.end(),g.dots.begin(),g.dots.end()); } NSMutableArray<NSNumber*>* a=[NSMutableArray arrayWithCapacity:v.size()]; for(float f:v) [a addObject:@(f)]; return a; }
+ (NSString*)status { std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.status; } return [NSString stringWithUTF8String:s.c_str()]?:@"cargando"; }
@end
