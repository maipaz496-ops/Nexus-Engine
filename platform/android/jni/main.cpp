// JNI layer of the Android app. One engine thread owns the device and the game; the UI thread only writes input and hands over the window.
#include "AAudioBackend.h"
#include "platform/play/PlayHost.h"
#include "core/Log.h"
#include "rhi/vulkan/VulkanDevice.h"
#include <android/log.h>
#include <android/native_window_jni.h>
#include <jni.h>
#include <vulkan/vulkan_android.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <exception>
#include <mutex>
#include <thread>
#include <vector>
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO,"Nexus",__VA_ARGS__)
namespace {
struct Engine {
  std::mutex mu; std::condition_variable cv; std::thread thread; bool started=false, paused=false;
  // window hand-over: `want` is what the UI thread has, `have` what the engine thread is drawing to
  ANativeWindow* want=nullptr; ANativeWindow* have=nullptr; uint32_t w=0,h=0; bool sizeChanged=false;
  std::string assets,data; uint64_t memory=0; std::string status="cargando", gpu;
  float mx=0,my=0,lookX=0,lookY=0,zoom=1; bool jump=false,camera=false; float hour=-1, clock=0, volume=.8f, sharp=.7f; int detail=1; bool shadows=true, gfx=false; float steer=0,gas=0,brake=0; bool hand=false,action=false,lamps=false; int shift=0; bool manual=false; float car[9]={}; bool use=false; int floor=-1; float place[6]={}; int answer=-9, weather=-1; std::string dialog, captions; float where[8]={}; std::vector<float> dots;
} g;
void setStatus(const std::string& s){ std::lock_guard<std::mutex> l(g.mu); g.status=s; }
void run(){
  std::unique_ptr<nx::rhi::IVulkanDevice> dev; std::unique_ptr<nx::play::PlayHost> host; nx::audio::AndroidAudio* audio=nullptr; float volume=-1; std::string err; auto last=std::chrono::steady_clock::now(); bool dead=false; int frames=0; uint32_t w=0,h=0;
  for(;;){
    ANativeWindow* win; bool resized; float mx,my,lx,ly,zoom,hour; bool jump,cam,gfx,hand,act,lamps,manual,use; int answer,weather; int shift,floor; float steer,gas,brake; nx::play::GraphicsOptions opt;
    { std::unique_lock<std::mutex> l(g.mu);
      if(g.have!=g.want){                                              // let go of the old window before the UI thread returns from surfaceDestroyed
        if(dev) dev->releaseSurface(); if(g.have) ANativeWindow_release(g.have); g.have=g.want; g.cv.notify_all(); }
      if(audio) audio->setPaused(!g.want||g.paused);   // silent in the background
      g.cv.wait(l,[&]{ return g.have!=g.want||(g.want&&!g.paused&&!dead); }); if(g.have!=g.want) continue; if(audio) audio->setPaused(false); if(audio&&volume!=g.volume){ volume=g.volume; host->setVolume(volume*1.25f); }
      win=g.have; resized=g.sizeChanged; g.sizeChanged=false; w=g.w; h=g.h; mx=g.mx; my=g.my; lx=g.lookX; ly=g.lookY; zoom=g.zoom; jump=g.jump; cam=g.camera; hour=g.hour; gfx=g.gfx&&host; opt.detail=(nx::play::Detail)g.detail; opt.shadows=g.shadows; opt.sharpness=g.sharp; if(host){ g.gfx=false; g.hour=-1; } g.lookX=g.lookY=0; g.zoom=1; g.jump=g.camera=false; steer=g.steer; gas=g.gas; brake=g.brake; hand=g.hand; act=g.action; lamps=g.lamps; g.action=g.lamps=false; shift=g.shift; g.shift=0; manual=g.manual; g.manual=false; use=g.use; g.use=false; floor=g.floor; g.floor=-1; answer=g.answer; g.answer=-9; weather=host?g.weather:-1; if(host) g.weather=-1; }
    if(!dev){
      nx::rhi::VulkanDeviceDesc d; d.width=w; d.height=h; d.framesInFlight=2; d.instanceExtensions={VK_KHR_SURFACE_EXTENSION_NAME,VK_KHR_ANDROID_SURFACE_EXTENSION_NAME}; d.shaderManifest=g.assets+"/shaders/manifest.json";
      d.surface=[](VkInstance vi)->VkSurfaceKHR{ VkAndroidSurfaceCreateInfoKHR ci{VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR}; ci.window=g.have; VkSurfaceKHR s=VK_NULL_HANDLE; return g.have&&vkCreateAndroidSurfaceKHR(vi,&ci,nullptr,&s)==VK_SUCCESS?s:VK_NULL_HANDLE; };
      dev=nx::rhi::createVulkanDevice(d,&err); if(!dev){ setStatus("error: Video (Vulkan): "+err); dead=true; continue; }
      LOGI("GPU: %s",dev->deviceName().c_str()); { std::lock_guard<std::mutex> l(g.mu); g.gpu=dev->deviceName(); }
      nx::play::HostDesc hd; hd.assetsRoot=g.assets; hd.projectDir=g.data; hd.width=w; hd.height=h; hd.deviceMemory=g.memory; hd.quality=nx::play::Quality::Low; hd.economy=1;
      host=std::make_unique<nx::play::PlayHost>(); bool ok=false; try{ ok=host->start(*dev,hd,&err); } catch(const std::exception& e){ err=e.what(); }
      if(!ok){ setStatus("error: "+err+" ["+dev->deviceName()+"]"); dead=true; continue; }
      { auto a=nx::audio::makeAAudioBackend(); nx::audio::AndroidAudio* p=a.get(); if(host->attachAudio(std::move(a))) audio=p; }
      last=std::chrono::steady_clock::now(); continue; }
    if(audio) audio->service();
    if(dev->headless()) continue;
    if(!dev->restoreSurface(w,h)){ std::this_thread::sleep_for(std::chrono::milliseconds(50)); continue; }
    if(resized) host->resize(w,h);
    host->move(mx,my); host->drive(steer,gas,brake,hand); if(act) host->carAction(); if(lamps) host->carLights(); if(shift) host->carShift(shift); if(manual) host->carManual(); if(use) host->use(); if(floor>=0) host->goToFloor(floor); if(lx!=0||ly!=0) host->look(lx,ly); if(zoom!=1) host->zoom(zoom); if(jump) host->jump(); if(cam) host->cycleCamera(); if(hour>=0) host->setTimeOfDay(hour); if(gfx) host->setGraphics(opt); if(answer>=-1) host->answer(answer); if(weather>=0) host->setWeather(weather);
    const auto now=std::chrono::steady_clock::now(); const float dt=std::chrono::duration<float>(now-last).count(); last=now;
    host->frame(dt>0.f?dt:.016f); (void)win; { std::string d=host->dialog(), c=host->captions(); float w[8]; static std::vector<float> dots; dots.clear(); host->where(w,dots); std::lock_guard<std::mutex> l(g.mu); g.dialog.swap(d); g.captions.swap(c); std::copy(w,w+8,g.where); g.dots.swap(dots); }
    { const auto c=host->car(); std::lock_guard<std::mutex> l(g.mu); g.car[0]=c.near; g.car[1]=c.driving; g.car[2]=c.kmh; g.car[3]=c.gear=='D'?2.f:c.gear=='R'?1.f:0.f; g.car[4]=c.lights; g.car[5]=c.inside; g.car[6]=c.braking; g.car[7]=(float)c.number; g.car[8]=c.manual; const auto p=host->place(); g.place[0]=(float)p.prompt; g.place[1]=p.cabin; g.place[2]=p.moving; g.place[3]=(float)p.floors; g.place[4]=(float)p.level; g.place[5]=(float)p.target; }
    if(frames++%20==0){ std::string s="ok|"+host->district()+"|"+host->moneyText()+"|"+host->moneyEvent()+"\n"+dev->deviceName()+"\n"+host->stats(); { s+="\n"; for(const auto& t:dev->passTimes()){ char b[48]; std::snprintf(b,sizeof b,"%s %.1f  ",t.name.c_str(),t.ms); s+=b; } } const auto di=dev->diagnostics(); if(!di.empty()) s+="\nAviso: "+di.front().substr(0,90)+" ("+std::to_string(di.size())+")"; setStatus(s); std::lock_guard<std::mutex> l(g.mu); g.clock=host->timeOfDay(); }
  }
}
}
#define JNI(ret,name) extern "C" JNIEXPORT ret JNICALL Java_com_nexus_engine_Native_##name
static std::string str(JNIEnv* e,jstring s){ const char* c=e->GetStringUTFChars(s,nullptr); std::string o=c?c:""; if(c) e->ReleaseStringUTFChars(s,c); return o; }
JNI(void,start)(JNIEnv* e,jclass,jstring assets,jstring data,jlong mem){
  std::lock_guard<std::mutex> l(g.mu); if(g.started) return;             // the activity can be recreated while the process lives
  g.started=true; g.assets=str(e,assets); g.data=str(e,data); g.memory=(uint64_t)mem; g.thread=std::thread(run); g.thread.detach(); }
JNI(void,surface)(JNIEnv* e,jclass,jobject surface,jint w,jint h){
  ANativeWindow* win=surface?ANativeWindow_fromSurface(e,surface):nullptr; std::unique_lock<std::mutex> l(g.mu);
  if(win&&win==g.want){ ANativeWindow_release(win); if(g.w!=(uint32_t)w||g.h!=(uint32_t)h){ g.w=(uint32_t)w; g.h=(uint32_t)h; g.sizeChanged=true; } return; }
  g.want=win; if(win){ g.w=(uint32_t)w; g.h=(uint32_t)h; g.sizeChanged=true; } g.cv.notify_all();
  if(!win) g.cv.wait(l,[]{ return g.have==g.want; }); }                    // Android destroys the window as soon as we return
JNI(void,paused)(JNIEnv*,jclass,jboolean p){ std::lock_guard<std::mutex> l(g.mu); g.paused=p; g.cv.notify_all(); }
JNI(void,move)(JNIEnv*,jclass,jfloat x,jfloat y){ std::lock_guard<std::mutex> l(g.mu); g.mx=x; g.my=y; }
JNI(void,look)(JNIEnv*,jclass,jfloat x,jfloat y){ std::lock_guard<std::mutex> l(g.mu); g.lookX+=x; g.lookY+=y; }
JNI(void,zoom)(JNIEnv*,jclass,jfloat f){ std::lock_guard<std::mutex> l(g.mu); g.zoom*=f; }
JNI(void,jump)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.jump=true; }
JNI(void,drive)(JNIEnv*,jclass,jfloat steer,jfloat gas,jfloat brake,jboolean hand){ std::lock_guard<std::mutex> l(g.mu); g.steer=steer; g.gas=gas; g.brake=brake; g.hand=hand; }
JNI(void,action)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.action=true; }
JNI(void,lamps)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.lamps=true; }
JNI(void,shift)(JNIEnv*,jclass,jint d){ std::lock_guard<std::mutex> l(g.mu); g.shift=d; }
JNI(void,manual)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.manual=true; }
JNI(void,use)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.use=true; }
JNI(void,floor)(JNIEnv*,jclass,jint n){ std::lock_guard<std::mutex> l(g.mu); g.floor=n; }
JNI(void,place)(JNIEnv* e,jclass,jfloatArray out){ float v[6]; { std::lock_guard<std::mutex> l(g.mu); for(int i=0;i<6;i++) v[i]=g.place[i]; } e->SetFloatArrayRegion(out,0,6,v); }
JNI(void,car)(JNIEnv* e,jclass,jfloatArray out){ float v[9]; { std::lock_guard<std::mutex> l(g.mu); for(int i=0;i<9;i++) v[i]=g.car[i]; } e->SetFloatArrayRegion(out,0,9,v); }
JNI(void,camera)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.camera=true; }
JNI(void,setHour)(JNIEnv*,jclass,jfloat h){ std::lock_guard<std::mutex> l(g.mu); g.hour=h; }
JNI(jfloat,hour)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); return g.clock; }
JNI(void,volume)(JNIEnv*,jclass,jfloat v){ std::lock_guard<std::mutex> l(g.mu); g.volume=v; }
JNI(void,graphics)(JNIEnv*,jclass,jint detail,jboolean shadows,jfloat sharp){ std::lock_guard<std::mutex> l(g.mu); g.detail=detail<0?0:detail>3?3:detail; g.shadows=shadows; g.sharp=sharp; g.gfx=true; }
JNI(void,answer)(JNIEnv*,jclass,jint n){ std::lock_guard<std::mutex> l(g.mu); g.answer=n<-1?-1:n; }
JNI(void,weather)(JNIEnv*,jclass,jint n){ std::lock_guard<std::mutex> l(g.mu); g.weather=n; }
JNI(jint,where)(JNIEnv* e,jclass,jfloatArray now,jfloatArray dots){ float w[8]; std::vector<float> d; { std::lock_guard<std::mutex> l(g.mu); std::copy(g.where,g.where+8,w); d=g.dots; } e->SetFloatArrayRegion(now,0,8,w); const jsize room=e->GetArrayLength(dots), n=(jsize)d.size(); if(n&&n<=room) e->SetFloatArrayRegion(dots,0,n,d.data()); return n; }
JNI(jstring,dialog)(JNIEnv* e,jclass){ std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.dialog; } return e->NewStringUTF(s.c_str()); }
JNI(jstring,captions)(JNIEnv* e,jclass){ std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.captions; } return e->NewStringUTF(s.c_str()); }
JNI(jstring,status)(JNIEnv* e,jclass){ std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.status; } return e->NewStringUTF(s.c_str()); }
