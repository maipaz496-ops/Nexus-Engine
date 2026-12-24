// JNI layer of the Android app. One engine thread owns the device and the game; the UI thread only writes input and hands over the window.
#include "AAudioBackend.h"
#include "platform/play/PlayHost.h"
#include "core/Log.h"
#include "rhi/vulkan/VulkanDevice.h"
#include <android/log.h>
#include <android/native_window_jni.h>
#include <jni.h>
#include <vulkan/vulkan_android.h>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <exception>
#include <mutex>
#include <thread>
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO,"Nexus",__VA_ARGS__)
namespace {
struct Engine {
  std::mutex mu; std::condition_variable cv; std::thread thread; bool started=false, paused=false;
  // window hand-over: `want` is what the UI thread has, `have` what the engine thread is drawing to
  ANativeWindow* want=nullptr; ANativeWindow* have=nullptr; uint32_t w=0,h=0; bool sizeChanged=false;
  std::string assets,data; uint64_t memory=0; std::string status="cargando", gpu;
  float mx=0,my=0,lookX=0,lookY=0,zoom=1; bool jump=false,camera=false,night=false,sound=true;
} g;
void setStatus(const std::string& s){ std::lock_guard<std::mutex> l(g.mu); g.status=s; }
void run(){
  std::unique_ptr<nx::rhi::IVulkanDevice> dev; std::unique_ptr<nx::play::PlayHost> host; nx::audio::AndroidAudio* audio=nullptr; bool sound=true; std::string err; auto last=std::chrono::steady_clock::now(); bool isNight=false, dead=false; int frames=0; uint32_t w=0,h=0;
  for(;;){
    ANativeWindow* win; bool resized; float mx,my,lx,ly,zoom; bool jump,cam,night;
    { std::unique_lock<std::mutex> l(g.mu);
      if(g.have!=g.want){                                              // let go of the old window before the UI thread returns from surfaceDestroyed
        if(dev) dev->releaseSurface(); if(g.have) ANativeWindow_release(g.have); g.have=g.want; g.cv.notify_all(); }
      if(audio) audio->setPaused(!g.want||g.paused);   // silent in the background
      g.cv.wait(l,[&]{ return g.have!=g.want||(g.want&&!g.paused&&!dead); }); if(g.have!=g.want) continue; if(audio) audio->setPaused(false); if(sound!=g.sound){ sound=g.sound; if(host) host->setVolume(sound?1.f:0.f); }
      win=g.have; resized=g.sizeChanged; g.sizeChanged=false; w=g.w; h=g.h; mx=g.mx; my=g.my; lx=g.lookX; ly=g.lookY; zoom=g.zoom; jump=g.jump; cam=g.camera; night=g.night; g.lookX=g.lookY=0; g.zoom=1; g.jump=g.camera=g.night=false; }
    if(!dev){
      nx::rhi::VulkanDeviceDesc d; d.width=w; d.height=h; d.framesInFlight=2; d.instanceExtensions={VK_KHR_SURFACE_EXTENSION_NAME,VK_KHR_ANDROID_SURFACE_EXTENSION_NAME}; d.shaderManifest=g.assets+"/shaders/manifest.json";
      d.surface=[](VkInstance vi)->VkSurfaceKHR{ VkAndroidSurfaceCreateInfoKHR ci{VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR}; ci.window=g.have; VkSurfaceKHR s=VK_NULL_HANDLE; return g.have&&vkCreateAndroidSurfaceKHR(vi,&ci,nullptr,&s)==VK_SUCCESS?s:VK_NULL_HANDLE; };
      dev=nx::rhi::createVulkanDevice(d,&err); if(!dev){ setStatus("error: Video (Vulkan): "+err); dead=true; continue; }
      LOGI("GPU: %s",dev->deviceName().c_str()); { std::lock_guard<std::mutex> l(g.mu); g.gpu=dev->deviceName(); }
      nx::play::HostDesc hd; hd.assetsRoot=g.assets; hd.projectDir=g.data; hd.width=w; hd.height=h; hd.deviceMemory=g.memory; hd.quality=nx::play::Quality::Low;
      host=std::make_unique<nx::play::PlayHost>(); bool ok=false; try{ ok=host->start(*dev,hd,&err); } catch(const std::exception& e){ err=e.what(); }
      if(!ok){ setStatus("error: "+err+" ["+dev->deviceName()+"]"); dead=true; continue; }
      { auto a=nx::audio::makeAAudioBackend(); nx::audio::AndroidAudio* p=a.get(); if(host->attachAudio(std::move(a))) audio=p; }
      last=std::chrono::steady_clock::now(); continue; }
    if(audio) audio->service();
    if(dev->headless()) continue;
    if(!dev->restoreSurface(w,h)){ std::this_thread::sleep_for(std::chrono::milliseconds(50)); continue; }
    if(resized) host->resize(w,h);
    host->move(mx,my); if(lx!=0||ly!=0) host->look(lx,ly); if(zoom!=1) host->zoom(zoom); if(jump) host->jump(); if(cam) host->cycleCamera(); if(night){ isNight=!isNight; host->setTimeOfDay(isNight?21.5f:10.f); }
    const auto now=std::chrono::steady_clock::now(); const float dt=std::chrono::duration<float>(now-last).count(); last=now;
    host->frame(dt>0.f?dt:.016f); (void)win;
    if(frames++%20==0){ std::string s="ok\n"+dev->deviceName()+"\n"+host->stats(); { s+="\n"; for(const auto& t:dev->passTimes()){ char b[48]; std::snprintf(b,sizeof b,"%s %.1f  ",t.name.c_str(),t.ms); s+=b; } } const auto di=dev->diagnostics(); if(!di.empty()) s+="\nAviso: "+di.front().substr(0,90)+" ("+std::to_string(di.size())+")"; setStatus(s); }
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
JNI(void,camera)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.camera=true; }
JNI(void,night)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); g.night=true; }
JNI(void,sound)(JNIEnv*,jclass,jboolean on){ std::lock_guard<std::mutex> l(g.mu); g.sound=on; }
JNI(jstring,status)(JNIEnv* e,jclass){ std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.status; } return e->NewStringUTF(s.c_str()); }
