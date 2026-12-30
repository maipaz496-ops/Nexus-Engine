// RAGON on the iPhone: one thread owns Metal and the program, the main thread hands over the layer, the fingers, the letters and the files.
#import <AVFAudio/AVFAudio.h>
#import <UIKit/UIKit.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#import "MetalDevice.h"
#import "ImageIODecoder.h"
#include "../studio.h"
#include "AppleAudioBackend.h"
#include "imgui.h"
#include <chrono>
#include <condition_variable>
#include <mutex>
#include <pthread.h>
namespace {
using namespace nx; using Clock=std::chrono::steady_clock;
struct Event { int what; /* 0 finger, 1 letters, 2 key, 3 file */ int id=0, phase=0; float x=0, y=0; std::string s; };
struct Shared { std::mutex mu; std::condition_variable cv; bool started=false, paused=false, idle=false, sized=false; CAMetalLayer* layer=nil; uint32_t w=0, h=0; float scale=3, left=0, right=0; std::string assets, home, status="load"; std::vector<Event> events; } g;
void (^onKeyboard)(bool)=nil; void (^onImport)(void)=nil; void (^onShare)(NSString*)=nil; bool isGame=false;
void status(std::string s){ NSLog(@"Ragon %s",s.c_str()); std::lock_guard<std::mutex> l(g.mu); g.status=std::move(s); }
void send(Event e){ std::lock_guard<std::mutex> l(g.mu); if(g.events.size()<1024||e.phase!=1) g.events.push_back(std::move(e)); }
void run(){
  std::unique_ptr<rhi::IRenderDevice> dev; std::unique_ptr<ragon::Studio> app; std::string err; bool dead=false; int frames=0; float saved=0; auto last=Clock::now(); std::vector<Event> events; const bool test=!isGame&&[NSUserDefaults.standardUserDefaults boolForKey:@"prueba"];
  for(;;) @autoreleasepool {
    bool sized, leaving=false; uint32_t w, h; float scale, left, right; { std::unique_lock<std::mutex> l(g.mu); if(g.paused&&app&&!isGame&&app->editor().dirty()&&!app->editor().isPlaying()) leaving=true; if(!leaving&&(g.paused||dead)){ g.idle=true; g.cv.notify_all(); g.cv.wait(l,[&]{ return !g.paused&&!dead; }); last=Clock::now(); } g.idle=false; sized=g.sized; g.sized=false; w=g.w; h=g.h; scale=g.scale; left=g.left; right=g.right; events.swap(g.events); g.events.clear(); }
    if(leaving){ if(!app->keep()){ std::unique_lock<std::mutex> l(g.mu); g.idle=true; g.cv.notify_all(); g.cv.wait(l,[&]{ return !g.paused; }); last=Clock::now(); } continue; }      // what she made is kept when the app is left
    if(!dev){
      setPlatformImageDecoder(&platform::decodeWithImageIO); dev=rhi::createMetalDeviceForLayer(g.layer,w,h); if(!dev){ dead=true; status("error Metal no está disponible"); continue; }
      ragon::StudioDesc q; q.assets=g.assets; q.home=g.home; q.width=w; q.height=h; q.scale=scale; q.left=left; q.right=right; q.phone=true; q.memory=NSProcessInfo.processInfo.physicalMemory; q.gpu=rhi::metalDeviceName(*dev); q.host.keyboard=[](bool on){ dispatch_async(dispatch_get_main_queue(),^{ if(onKeyboard) onKeyboard(on); }); }; q.host.import=[]{ dispatch_async(dispatch_get_main_queue(),^{ if(onImport) onImport(); }); }; q.host.share=[](const std::string& p){ NSString* s=[NSString stringWithUTF8String:p.c_str()]; dispatch_async(dispatch_get_main_queue(),^{ if(onShare) onShare(s); }); };
      app=std::make_unique<ragon::Studio>(*dev); bool ok=false; try{ ok=app->start(q,err); } catch(const std::exception& e){ err=e.what(); } if(!ok){ dead=true; status("error "+err+" ["+q.gpu+"]"); continue; } if(!app->attachAudio(audio::makeAppleAudioBackend())) NSLog(@"Ragon no sound"); status("ok "+q.gpu); last=Clock::now(); continue; }
    if(sized){ app->edges(left,right); app->resize(w,h,scale); }
    try{
      for(const Event& e:events) switch(e.what){ case 0: app->finger(e.id,e.phase,e.x,e.y); break; case 1: app->text(e.s.c_str()); break; case 2: app->key(e.id,true); app->key(e.id,false); break; default: app->drop(e.s); }
      const auto now=Clock::now(); const float dt=std::chrono::duration<float>(now-last).count(); last=now; if(test){ if(frames==90) app->create("Prueba",1); if(frames==240) app->editor().perform("play.start"); if(frames==600){ app->editor().perform("play.stop"); app->create("Sierra",2); } if(frames==1100) app->create("Isla",3); if(frames==2600){ app->create("Efectos",0); auto& e=app->editor(); int i=0; for(const char* n:{"lava","portal","rubi","deshace","holograma","escudo","fuego","hielo","dibujo","galaxia","mojado","slime","relampagos","burbuja","pantalla","roble"}){ const Json r=e.perform("create.sphere"); const ObjectId id=(ObjectId)r["id"].asU64(); Transform t=e.world().local(id); t.position={(float)(i%8)*1.2f-4.2f,2.4f-(float)(i/8)*1.2f,0}; t.scale={1,1,1}; e.world().setLocal(id,t); e.select(id); app->dress(n); i++; } e.clearSelection(); e.camera.target={0,1.8f,0}; e.camera.distance=6; e.camera.pitch=-.05f; e.camera.yaw=0; } } app->frame(dt>0?std::min(dt,.1f):.016f); if(!isGame&&(saved+=dt)>30&&app->editor().dirty()&&!app->editor().isPlaying()&&app->editor().project().isOpen()){ saved=0; app->keep(); }
    } catch(const std::exception& e){ dead=true; status(std::string("error ")+e.what()); }
    if(++frames%300==0){ const auto d=rhi::metalDiagnostics(*dev); NSLog(@"Ragon frame %d, gpu %.1f ms, %u errors",frames,dev->lastGpuFrameMs(),d.commandBufferErrors+d.pipelineFailures+d.missingFunctions); for(size_t i=0;i<d.messages.size()&&i<4;i++) NSLog(@"Ragon %s",d.messages[i].c_str()); }
  } }
void* entry(void*){ pthread_setname_np("ragon"); pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE,0); run(); return nullptr; }
void pause(bool p){ std::unique_lock<std::mutex> l(g.mu); g.paused=p; g.cv.notify_all(); if(p&&g.started) g.cv.wait_for(l,std::chrono::seconds(3),[]{ return g.idle; }); }      // the GPU may not be touched once the app is in the background
}
@interface Surface : UIView <UIKeyInput> @end
@implementation Surface { NSMapTable<UITouch*,NSNumber*>* ids_; }
+ (Class)layerClass { return CAMetalLayer.class; }
- (BOOL)canBecomeFirstResponder { return YES; }
- (BOOL)hasText { return YES; }
- (UITextAutocorrectionType)autocorrectionType { return UITextAutocorrectionTypeNo; }
- (UIReturnKeyType)returnKeyType { return UIReturnKeyDone; }
- (void)insertText:(NSString*)t { if([t isEqualToString:@"\n"]) send({2,ImGuiKey_Enter}); else send({1,0,0,0,0,t.UTF8String}); }
- (void)deleteBackward { send({2,ImGuiKey_Backspace}); }
- (void)pass:(NSSet<UITouch*>*)t phase:(int)p {
  if(!ids_) ids_=[NSMapTable mapTableWithKeyOptions:NSPointerFunctionsObjectPointerPersonality valueOptions:NSPointerFunctionsStrongMemory]; const float k=(float)((CAMetalLayer*)self.layer).contentsScale;
  for(UITouch* u in t){ NSNumber* n=[ids_ objectForKey:u]; if(!n){ int i=0; for(;;i++){ bool used=false; for(UITouch* q in ids_) if([[ids_ objectForKey:q] intValue]==i) used=true; if(!used) break; } n=@(i); [ids_ setObject:n forKey:u]; }
    const CGPoint a=[u locationInView:self]; send({0,n.intValue,p,(float)a.x*k,(float)a.y*k}); if(p==2) [ids_ removeObjectForKey:u]; } }
- (void)touchesBegan:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:0]; }
- (void)touchesMoved:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:1]; }
- (void)touchesEnded:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:2]; }
- (void)touchesCancelled:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:2]; }
@end
@interface Screen : UIViewController <UIDocumentPickerDelegate> @end
@implementation Screen { Surface* view_; UILabel* message_; NSTimer* timer_; }
- (BOOL)prefersStatusBarHidden { return YES; }
- (UIRectEdge)preferredScreenEdgesDeferringSystemGestures { return UIRectEdgeAll; }
- (UIInterfaceOrientationMask)supportedInterfaceOrientations { return UIInterfaceOrientationMaskLandscape; }
- (void)viewDidLoad {
  [super viewDidLoad]; UIColor* night=[UIColor colorWithRed:.043 green:.047 blue:.067 alpha:1]; self.view.backgroundColor=night; const UIViewAutoresizing all=UIViewAutoresizingFlexibleWidth|UIViewAutoresizingFlexibleHeight; view_=[[Surface alloc] initWithFrame:self.view.bounds]; view_.multipleTouchEnabled=YES; view_.autoresizingMask=all; [self.view addSubview:view_];
  message_=[[UILabel alloc] initWithFrame:self.view.bounds]; message_.autoresizingMask=all; message_.numberOfLines=0; message_.textAlignment=NSTextAlignmentCenter; message_.backgroundColor=night; message_.textColor=[UIColor colorWithRed:.96 green:.64 blue:.22 alpha:1]; message_.font=[UIFont systemFontOfSize:40 weight:UIFontWeightBold]; { ragon::GameInfo in; isGame=ragon::gameInside([NSBundle.mainBundle.bundlePath stringByAppendingString:@"/datos"].UTF8String,in); message_.text=isGame?[NSString stringWithUTF8String:in.name.c_str()]:@"RAGON"; } [self.view addSubview:message_];
  __weak Screen* me=self; onKeyboard=^(bool on){ Screen* s=me; if(!s) return; if(on) [s->view_ becomeFirstResponder]; else [s->view_ resignFirstResponder]; }; onImport=^{ Screen* s=me; if(!s) return; NSMutableArray* k=[NSMutableArray array]; for(NSString* e in @[@"glb",@"gltf",@"obj",@"png",@"jpg",@"jpeg"]) if(UTType* t=[UTType typeWithFilenameExtension:e]) [k addObject:t]; UIDocumentPickerViewController* d=[[UIDocumentPickerViewController alloc] initForOpeningContentTypes:k asCopy:YES]; d.delegate=s; [s presentViewController:d animated:YES completion:nil]; };
  onShare=^(NSString* p){ Screen* s=me; if(!s) return; UIActivityViewController* a=[[UIActivityViewController alloc] initWithActivityItems:@[[NSURL fileURLWithPath:p]] applicationActivities:nil]; a.popoverPresentationController.sourceView=s.view; a.popoverPresentationController.sourceRect=CGRectMake(s.view.bounds.size.width/2,s.view.bounds.size.height/2,1,1); [s presentViewController:a animated:YES completion:nil]; };
  NSNotificationCenter* c=NSNotificationCenter.defaultCenter; [c addObserver:self selector:@selector(leave) name:UIApplicationWillResignActiveNotification object:nil]; [c addObserver:self selector:@selector(back) name:UIApplicationDidBecomeActiveNotification object:nil]; timer_=[NSTimer scheduledTimerWithTimeInterval:.1 target:self selector:@selector(poll) userInfo:nil repeats:YES]; }
- (void)documentPicker:(UIDocumentPickerViewController*)c didPickDocumentsAtURLs:(NSArray<NSURL*>*)u { for(NSURL* a in u) send({3,0,0,0,0,a.path.UTF8String}); }
- (void)leave { pause(true); }
- (void)back { pause(false); }
- (void)viewDidLayoutSubviews {
  [super viewDidLayoutSubviews]; const CGSize b=self.view.bounds.size; if(b.width<=b.height||b.width<10) return; const CGFloat k=UIScreen.mainScreen.nativeScale; CAMetalLayer* l=(CAMetalLayer*)view_.layer; l.contentsScale=k; l.opaque=YES; const uint32_t w=(uint32_t)lround(b.width*k), h=(uint32_t)lround(b.height*k); const UIEdgeInsets e=self.view.safeAreaInsets; const float left=(float)(e.left*k), right=(float)(e.right*k);
  std::unique_lock<std::mutex> q(g.mu); if(g.started){ if(g.w!=w||g.h!=h||g.left!=left||g.right!=right){ g.w=w; g.h=h; g.left=left; g.right=right; g.sized=true; } return; }
  NSURL* d=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject; g.started=true; g.w=w; g.h=h; g.scale=(float)k; g.left=left; g.right=right; g.layer=l; g.home=d.path.UTF8String; g.assets=[NSBundle.mainBundle.bundlePath stringByAppendingString:@"/datos"].UTF8String; q.unlock();
  pthread_attr_t a; pthread_attr_init(&a); pthread_attr_setstacksize(&a,16u<<20); pthread_attr_setdetachstate(&a,PTHREAD_CREATE_DETACHED); pthread_t t; pthread_create(&t,&a,entry,nullptr); pthread_attr_destroy(&a); }
- (void)poll {
  std::string s; { std::lock_guard<std::mutex> l(g.mu); s=g.status; }
  if(s.rfind("error",0)==0){ [timer_ invalidate]; message_.hidden=NO; message_.alpha=1; message_.font=[UIFont systemFontOfSize:17]; message_.text=[NSString stringWithFormat:@"%@ no se pudo abrir\n\n%s\n\n%@, iOS %@\nSacale una captura a esta pantalla.",isGame?@"El juego":@"RAGON",s.c_str()+6,UIDevice.currentDevice.model,UIDevice.currentDevice.systemVersion]; }
  else if(s.rfind("ok",0)==0&&!message_.hidden&&message_.alpha==1) [UIView animateWithDuration:.5 delay:.3 options:0 animations:^{ self->message_.alpha=0; } completion:^(BOOL f){ self->message_.hidden=YES; }]; }
@end
@interface App : UIResponder <UIApplicationDelegate> @property(nonatomic,strong) UIWindow* window; @end
@implementation App
- (BOOL)application:(UIApplication*)a didFinishLaunchingWithOptions:(NSDictionary*)o { a.idleTimerDisabled=YES; [AVAudioSession.sharedInstance setCategory:AVAudioSessionCategoryAmbient error:nil]; self.window=[[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds]; self.window.rootViewController=[Screen new]; [self.window makeKeyAndVisible]; return YES; }
@end
int main(int c,char** v){ @autoreleasepool { return UIApplicationMain(c,v,nil,NSStringFromClass(App.class)); } }
