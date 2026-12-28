// The Android side of the engine: one thread owns the GPU and the game; the UI thread only hands over the window and the fingers.
#include "../src/game.h"
#include "AAudioBackend.h"
#include "rhi/vulkan/VulkanDevice.h"
#include <android/log.h>
#include <android/native_window_jni.h>
#include <jni.h>
#include <vulkan/vulkan_android.h>
#include <chrono>
#include <condition_variable>
#include <mutex>
#include <thread>
namespace {
using namespace nx;
void say(const char* s){ __android_log_print(ANDROID_LOG_INFO,"Royale","%s",s); }
struct Finger { int id, phase; float x, y; };
struct Shared { std::mutex mu; std::condition_variable cv; bool running=false, paused=true, resized=false; ANativeWindow *want=nullptr, *have=nullptr; uint32_t w=0, h=0; std::string assets, save, status="..."; uint64_t memory=0; std::vector<Finger> fingers; int buzz=0; bool asks=false, named=false; std::string name; } g;
void status(std::string s){ say(s.c_str()); std::lock_guard<std::mutex> l(g.mu); g.status=std::move(s); }
void loop(){
  std::unique_ptr<rhi::IVulkanDevice> dev; std::unique_ptr<royale::Game> game; bool dead=false; std::string err; audio::AndroidAudio* sound=nullptr; auto last=std::chrono::steady_clock::now(); std::vector<Finger> fingers;
  for(;;){ bool resized; uint32_t w,h; { std::unique_lock<std::mutex> l(g.mu);
      if(g.have!=g.want){ if(dev) dev->releaseSurface(); if(g.have) ANativeWindow_release(g.have); g.have=g.want; g.cv.notify_all(); }      // the old window is let go before surfaceDestroyed returns
      const bool idle=!g.want||g.paused||dead; if(idle){ if(sound) sound->setPaused(true); g.cv.wait(l,[&]{ return g.have!=g.want||(g.want&&!g.paused&&!dead); }); if(sound&&g.want&&!g.paused) sound->setPaused(false); last=std::chrono::steady_clock::now(); continue; }
      resized=g.resized; g.resized=false; w=g.w; h=g.h; fingers.swap(g.fingers); g.fingers.clear(); if(game&&g.named){ g.named=false; game->rename(g.name); } }
    if(!dev){ rhi::VulkanDeviceDesc d; d.width=w; d.height=h; d.instanceExtensions={VK_KHR_SURFACE_EXTENSION_NAME,VK_KHR_ANDROID_SURFACE_EXTENSION_NAME}; d.shaderManifest=g.assets+"/shaders/manifest.json"; d.surface=[](VkInstance i)->VkSurfaceKHR{ VkAndroidSurfaceCreateInfoKHR c{VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR}; c.window=g.have; VkSurfaceKHR s=VK_NULL_HANDLE; return g.have&&vkCreateAndroidSurfaceKHR(i,&c,nullptr,&s)==VK_SUCCESS?s:VK_NULL_HANDLE; };
      dev=rhi::createVulkanDevice(d,&err); if(!dev){ dead=true; status("error Video (Vulkan): "+err); continue; }
      royale::GameDesc q; q.assets=g.assets; q.save=g.save; q.rules="librules.so"; q.width=w; q.height=h; q.deviceMemory=g.memory; q.log=say; q.lobby=true; q.gpu=dev->deviceName(); q.progress=[](int p){ std::lock_guard<std::mutex> l(g.mu); g.status="load "+std::to_string(p); }; game=std::make_unique<royale::Game>(); bool ok=false; try{ ok=game->start(*dev,q,err); } catch(const std::exception& e){ err=e.what(); } if(!ok){ dead=true; status("error "+err+" ["+dev->deviceName()+"]"); continue; } { auto a=audio::makeAAudioBackend(); audio::AndroidAudio* p=a.get(); if(game->attachAudio(std::move(a))) sound=p; } status("ok "+dev->deviceName()); last=std::chrono::steady_clock::now(); continue; }
    if(sound) sound->service();
    if(!dev->restoreSurface(w,h)){ std::this_thread::sleep_for(std::chrono::milliseconds(50)); continue; } if(resized) game->resize(w,h);
    for(const Finger& f:fingers) game->ui().touch(f.id,f.phase,f.x,f.y); const auto now=std::chrono::steady_clock::now(); const float dt=std::chrono::duration<float>(now-last).count(); last=now; try{ game->frame(dt>0?dt:.016f); if(const int b=game->buzz()){ std::lock_guard<std::mutex> l(g.mu); g.buzz=b; } if(game->asksName()){ std::lock_guard<std::mutex> l(g.mu); g.asks=true; } } catch(const std::exception& e){ dead=true; status(std::string("error ")+e.what()); } } }
std::string text(JNIEnv* e,jstring s){ const char* c=e->GetStringUTFChars(s,nullptr); std::string r=c?c:""; if(c) e->ReleaseStringUTFChars(s,c); return r; }
}
#define JNI(R,N) extern "C" JNIEXPORT R JNICALL Java_com_aether_royale_Native_##N
JNI(void,start)(JNIEnv* e,jclass,jstring assets,jstring save,jlong memory){ std::lock_guard<std::mutex> l(g.mu); if(g.running) return; g.running=true; g.assets=text(e,assets); g.save=text(e,save); g.memory=(uint64_t)memory; std::thread(loop).detach(); }
JNI(void,surface)(JNIEnv* e,jclass,jobject s,jint w,jint h){ std::unique_lock<std::mutex> l(g.mu); if(!s){ g.want=nullptr; g.cv.notify_all(); if(g.running) g.cv.wait(l,[]{ return g.have==nullptr; }); return; } ANativeWindow* n=ANativeWindow_fromSurface(e,s); if(n==g.want) ANativeWindow_release(n); else g.want=n; g.w=(uint32_t)w; g.h=(uint32_t)h; g.resized=true; g.cv.notify_all(); }
JNI(void,paused)(JNIEnv*,jclass,jboolean p){ std::lock_guard<std::mutex> l(g.mu); g.paused=p; g.cv.notify_all(); }
JNI(void,touch)(JNIEnv*,jclass,jint id,jint phase,jfloat x,jfloat y){ std::lock_guard<std::mutex> l(g.mu); if(g.fingers.size()<512||phase!=1) g.fingers.push_back({id,phase,x,y}); }
JNI(jint,buzz)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); const int b=g.buzz; g.buzz=0; return b; }
JNI(jboolean,asks)(JNIEnv*,jclass){ std::lock_guard<std::mutex> l(g.mu); const bool a=g.asks; g.asks=false; return a; }
JNI(void,named)(JNIEnv* e,jclass,jstring s){ std::lock_guard<std::mutex> l(g.mu); g.name=text(e,s); g.named=true; }
JNI(jstring,status)(JNIEnv* e,jclass){ std::lock_guard<std::mutex> l(g.mu); return e->NewStringUTF(g.status.c_str()); }
