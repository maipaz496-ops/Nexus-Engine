// The open world on the iPhone: one thread owns Metal and the game, the main thread hands over the layer and the fingers. The Android twin is ../android/main.cpp.
#import <CoreText/CoreText.h>
#import <UIKit/UIKit.h>
#import "MetalDevice.h"
#include "../src/aventura.h"
#include "AppleAudioBackend.h"
#include <chrono>
#include <condition_variable>
#include <mutex>
#include <pthread.h>
namespace {
using namespace nx; using Clock=std::chrono::steady_clock;
struct Finger { int id, phase; float x, y; };
struct Shared { std::mutex mu; std::condition_variable cv; bool started=false, paused=false, idle=false, sized=false; CAMetalLayer* layer=nil; uint32_t w=0, h=0; float inset=0; std::string assets, save, status="load"; std::vector<Finger> fingers; } g;
void status(std::string s){ NSLog(@"Mundo %s",s.c_str()); std::lock_guard<std::mutex> l(g.mu); g.status=std::move(s); }
void run(){
  std::unique_ptr<rhi::IRenderDevice> dev; std::unique_ptr<mundo::Aventura> game; std::string err; bool dead=false; int frames=0; float inset=0; auto last=Clock::now(); std::vector<Finger> fingers;
  for(;;) @autoreleasepool {
    bool sized; uint32_t w, h; { std::unique_lock<std::mutex> l(g.mu); if(g.paused||dead){ g.idle=true; g.cv.notify_all(); g.cv.wait(l,[&]{ return !g.paused&&!dead; }); last=Clock::now(); } g.idle=false; sized=g.sized; g.sized=false; w=g.w; h=g.h; inset=g.inset; fingers.swap(g.fingers); g.fingers.clear(); }
    if(!dev){
      dev=rhi::createMetalDeviceForLayer(g.layer,w,h); if(!dev){ dead=true; status("error Metal no está disponible"); continue; }
      mundo::Start q; q.assets=g.assets; q.save=g.save; q.width=w; q.height=h; q.memory=NSProcessInfo.processInfo.physicalMemory; q.gpu=rhi::metalDeviceName(*dev); if(q.gpu.find("Apple")==q.gpu.npos) q.gpu="Apple "+q.gpu;
      game=std::make_unique<mundo::Aventura>(); bool ok=false; try{ ok=game->start(*dev,q,err); } catch(const std::exception& e){ err=e.what(); }
      if(!ok){ dead=true; status("error "+err+" ["+q.gpu+"]"); continue; } game->resize(w,h,inset); if(!game->attachAudio(audio::makeAppleAudioBackend())) NSLog(@"Mundo no sound"); status("ok "+q.gpu); last=Clock::now(); continue; }
    if(sized) game->resize(w,h,inset);
    for(const Finger& f:fingers) game->screen().touch(f.id,f.phase,f.x-inset,f.y);
    const auto now=Clock::now(); const float dt=std::chrono::duration<float>(now-last).count(); last=now;
    try{ game->frame(dt>0?std::min(dt,.1f):.016f,{}); } catch(const std::exception& e){ dead=true; status(std::string("error ")+e.what()); }
    if(++frames%300==0){ const auto d=rhi::metalDiagnostics(*dev); const auto& s=game->stats(); NSLog(@"Mundo %ux%u, %u calls, %u tris, cpu %.1f ms, gpu %.1f ms, %u errors",s.renderWidth,s.renderHeight,s.drawCalls,s.triangles,game->cpuMs(),dev->lastGpuFrameMs(),d.commandBufferErrors+d.pipelineFailures+d.missingFunctions); for(size_t i=0;i<d.messages.size()&&i<4;i++) NSLog(@"Mundo %s",d.messages[i].c_str()); }
  } }
void* entry(void*){ pthread_setname_np("mundo"); pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE,0); run(); return nullptr; }
void pause(bool p){ std::unique_lock<std::mutex> l(g.mu); g.paused=p; g.cv.notify_all(); if(p&&g.started) g.cv.wait_for(l,std::chrono::seconds(2),[]{ return g.idle; }); }      // the GPU may not be touched once the app is in the background
}
@interface Surface : UIView @end
@implementation Surface { NSMapTable<UITouch*,NSNumber*>* ids_; }
+ (Class)layerClass { return CAMetalLayer.class; }
- (void)pass:(NSSet<UITouch*>*)t phase:(int)p {
  if(!ids_) ids_=[NSMapTable mapTableWithKeyOptions:NSPointerFunctionsObjectPointerPersonality valueOptions:NSPointerFunctionsStrongMemory]; const float k=(float)((CAMetalLayer*)self.layer).contentsScale;
  for(UITouch* u in t){ NSNumber* n=[ids_ objectForKey:u]; if(!n){ int i=0; for(;;i++){ bool used=false; for(UITouch* q in ids_) if([[ids_ objectForKey:q] intValue]==i) used=true; if(!used) break; } n=@(i); [ids_ setObject:n forKey:u]; }
    const CGPoint a=[u locationInView:self]; { std::lock_guard<std::mutex> l(g.mu); if(g.fingers.size()<512||p!=1) g.fingers.push_back({n.intValue,p,(float)a.x*k,(float)a.y*k}); } if(p==2) [ids_ removeObjectForKey:u]; } }
- (void)touchesBegan:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:0]; }
- (void)touchesMoved:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:1]; }
- (void)touchesEnded:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:2]; }
- (void)touchesCancelled:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:2]; }
@end
@interface Screen : UIViewController @end
@implementation Screen { Surface* game_; UIImageView* art_; UILabel* message_; NSTimer* timer_; }
- (BOOL)prefersStatusBarHidden { return YES; }
- (UIRectEdge)preferredScreenEdgesDeferringSystemGestures { return UIRectEdgeAll; }      // the joystick lies next to the edges
- (UIInterfaceOrientationMask)supportedInterfaceOrientations { return UIInterfaceOrientationMaskLandscape; }
- (void)viewDidLoad {
  [super viewDidLoad]; self.view.backgroundColor=UIColor.blackColor; const UIViewAutoresizing all=UIViewAutoresizingFlexibleWidth|UIViewAutoresizingFlexibleHeight; game_=[[Surface alloc] initWithFrame:self.view.bounds]; game_.multipleTouchEnabled=YES; game_.autoresizingMask=all; [self.view addSubview:game_];
  art_=[[UIImageView alloc] initWithImage:[UIImage imageWithContentsOfFile:[NSBundle.mainBundle.bundlePath stringByAppendingString:@"/drawable-nodpi/carga.jpg"]]]; art_.contentMode=UIViewContentModeScaleAspectFill; art_.frame=self.view.bounds; art_.autoresizingMask=all; art_.clipsToBounds=YES; [self.view addSubview:art_];
  CTFontManagerRegisterFontsForURL((__bridge CFURLRef)[NSURL fileURLWithPath:[NSBundle.mainBundle.bundlePath stringByAppendingString:@"/font/rajdhani_bold.ttf"]],kCTFontManagerScopeProcess,nullptr); message_=[[UILabel alloc] initWithFrame:self.view.bounds]; message_.autoresizingMask=all; message_.numberOfLines=0; message_.textAlignment=NSTextAlignmentCenter; message_.textColor=UIColor.whiteColor; message_.shadowColor=[UIColor colorWithWhite:0 alpha:.7]; message_.shadowOffset=CGSizeMake(1,1); message_.font=[UIFont fontWithName:@"Rajdhani-Bold" size:22]?:[UIFont boldSystemFontOfSize:20]; message_.text=@"Entrando al mundo…"; [self.view addSubview:message_];
  NSNotificationCenter* c=NSNotificationCenter.defaultCenter; [c addObserver:self selector:@selector(leave) name:UIApplicationWillResignActiveNotification object:nil]; [c addObserver:self selector:@selector(back) name:UIApplicationDidBecomeActiveNotification object:nil]; timer_=[NSTimer scheduledTimerWithTimeInterval:.1 target:self selector:@selector(poll) userInfo:nil repeats:YES]; }
- (void)leave { pause(true); }
- (void)back { pause(false); }
- (void)viewDidLayoutSubviews {
  [super viewDidLayoutSubviews]; const CGSize b=self.view.bounds.size; if(b.width<=b.height||b.width<10) return; const CGFloat k=UIScreen.mainScreen.nativeScale;      // every dot of the screen; the 3D picture gives way by itself when the GPU is late (dynamicResolution)
  CAMetalLayer* l=(CAMetalLayer*)game_.layer; l.contentsScale=k; l.opaque=YES; const uint32_t w=(uint32_t)lround(b.width*k), h=(uint32_t)lround(b.height*k); const UIEdgeInsets e=self.view.safeAreaInsets; const float inset=(float)(MAX(e.left,e.right)*.80*k);
  std::unique_lock<std::mutex> q(g.mu); if(g.started){ if(g.w!=w||g.h!=h||g.inset!=inset){ g.w=w; g.h=h; g.inset=inset; g.sized=true; } return; }
  NSFileManager* f=NSFileManager.defaultManager; NSURL* d=[[f URLsForDirectory:NSApplicationSupportDirectory inDomains:NSUserDomainMask].firstObject URLByAppendingPathComponent:@"save"]; [f createDirectoryAtURL:d withIntermediateDirectories:YES attributes:nil error:nil];
  g.started=true; g.w=w; g.h=h; g.inset=inset; g.layer=l; g.save=d.path.UTF8String; g.assets=[NSBundle.mainBundle.bundlePath stringByAppendingString:@"/mundo"].UTF8String; q.unlock();
  pthread_attr_t a; pthread_attr_init(&a); pthread_attr_setstacksize(&a,8u<<20); pthread_attr_setdetachstate(&a,PTHREAD_CREATE_DETACHED); pthread_t t; pthread_create(&t,&a,entry,nullptr); pthread_attr_destroy(&a); }
- (void)poll {
  std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.status; }
  if(s.rfind("error",0)==0){ [timer_ invalidate]; art_.hidden=NO; art_.alpha=.35; message_.hidden=NO; message_.alpha=1; message_.text=[NSString stringWithFormat:@"No se pudo abrir el juego\n\n%s\n\n%@, iOS %@\nSacale una captura a esta pantalla.",s.c_str()+6,UIDevice.currentDevice.model,UIDevice.currentDevice.systemVersion]; }
  else if(s.rfind("ok",0)==0&&!art_.hidden&&art_.alpha==1) [UIView animateWithDuration:.6 delay:.5 options:0 animations:^{ self->art_.alpha=0; self->message_.alpha=0; } completion:^(BOOL f){ self->art_.hidden=YES; self->message_.hidden=YES; }]; }
@end
@interface App : UIResponder <UIApplicationDelegate> @property(nonatomic,strong) UIWindow* window; @end
@implementation App
- (BOOL)application:(UIApplication*)a didFinishLaunchingWithOptions:(NSDictionary*)o { a.idleTimerDisabled=YES; self.window=[[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds]; self.window.rootViewController=[Screen new]; [self.window makeKeyAndVisible]; return YES; }
@end
int main(int c,char** v){ @autoreleasepool { return UIApplicationMain(c,v,nil,NSStringFromClass(App.class)); } }
