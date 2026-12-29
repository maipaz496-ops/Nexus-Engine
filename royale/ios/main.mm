// LOODLINE 2027 on the iPhone: one thread owns Metal and the game, the main thread hands over the layer and the fingers. The Android twin is ../android/main.cpp.
#import <AVFoundation/AVFoundation.h>
#import <CoreText/CoreText.h>
#import <UIKit/UIKit.h>
#import "MetalDevice.h"
#include "../src/game.h"
#include "AppleAudioBackend.h"
#include <chrono>
#include <condition_variable>
#include <mutex>
#include <pthread.h>

namespace {
using namespace nx;
struct Finger { int id, phase; float x, y; };
struct Shared { std::mutex mu; std::condition_variable cv; bool started=false, paused=false, idle=false, sized=false, named=false, asks=false; CAMetalLayer* layer=nil; uint32_t w=0, h=0; float inset=0; std::string assets, save, rules, name, status="load 0"; std::vector<Finger> fingers; int buzz=0; } g;
void say(const char* s){ NSLog(@"Royale %s",s); }
void status(std::string s){ say(s.c_str()); std::lock_guard<std::mutex> l(g.mu); g.status=std::move(s); }

void run(){
  std::unique_ptr<rhi::IRenderDevice> dev; std::unique_ptr<royale::Game> game; std::string err; bool dead=false; int frames=0; float inset=0; auto last=std::chrono::steady_clock::now(); std::vector<Finger> fingers;
  for(;;) @autoreleasepool {
    bool sized; uint32_t w, h; { std::unique_lock<std::mutex> l(g.mu); if(g.paused||dead){ g.idle=true; g.cv.notify_all(); g.cv.wait(l,[&]{ return !g.paused&&!dead; }); last=std::chrono::steady_clock::now(); } g.idle=false;
      sized=g.sized; g.sized=false; w=g.w; h=g.h; inset=g.inset; fingers.swap(g.fingers); g.fingers.clear(); if(game&&g.named){ g.named=false; game->rename(g.name); } }
    if(!dev){
      dev=rhi::createMetalDeviceForLayer(g.layer,w,h); if(!dev){ dead=true; status("error Metal no está disponible"); continue; }
      royale::GameDesc q; q.assets=g.assets; q.save=g.save; q.rules=g.rules; q.width=w; q.height=h; q.deviceMemory=NSProcessInfo.processInfo.physicalMemory; q.log=say; q.lobby=true; q.gpu=rhi::metalDeviceName(*dev); if(q.gpu.find("Apple")==q.gpu.npos) q.gpu="Apple "+q.gpu;
      q.progress=[](int p){ std::lock_guard<std::mutex> l(g.mu); g.status="load "+std::to_string(p); }; game=std::make_unique<royale::Game>(); bool ok=false; try{ ok=game->start(*dev,q,err); } catch(const std::exception& e){ err=e.what(); }
      if(!ok){ dead=true; status("error "+err+" ["+q.gpu+"]"); continue; } game->resize(w,h,inset); if(!game->attachAudio(audio::makeAppleAudioBackend())) say("no sound"); game->showStats=[NSUserDefaults.standardUserDefaults boolForKey:@"fps"]; status("ok "+q.gpu); last=std::chrono::steady_clock::now(); continue; }
    if(sized) game->resize(w,h,inset);
    for(const Finger& f:fingers) game->ui().touch(f.id,f.phase,f.x-inset,f.y);
    const auto now=std::chrono::steady_clock::now(); const float dt=std::chrono::duration<float>(now-last).count(); last=now;
    try{ game->frame(dt>0?std::min(dt,.1f):.016f); if(const int b=game->buzz()){ std::lock_guard<std::mutex> l(g.mu); g.buzz=b; } if(game->asksName()){ std::lock_guard<std::mutex> l(g.mu); g.asks=true; } } catch(const std::exception& e){ dead=true; status(std::string("error ")+e.what()); }
    if(++frames%600==0){ const auto d=rhi::metalDiagnostics(*dev); const auto& s=game->stats(); char t[200]; std::snprintf(t,sizeof t,"%ux%u, %u calls, %u tris, cpu %.1f ms, gpu %.1f ms, %u errors",s.renderWidth,s.renderHeight,s.drawCalls,s.triangles,game->cpuMs(),dev->lastGpuFrameMs(),d.commandBufferErrors+d.pipelineFailures+d.missingFunctions); say(t); for(size_t i=0;i<d.messages.size()&&i<4;i++) say(d.messages[i].c_str()); }
  } }
void* entry(void*){ pthread_setname_np("royale"); pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE,0); run(); return nullptr; }
void pause(bool p){ std::unique_lock<std::mutex> l(g.mu); g.paused=p; g.cv.notify_all(); if(p&&g.started) g.cv.wait_for(l,std::chrono::seconds(2),[]{ return g.idle; }); }      // the GPU may not be touched once the app is in the background
}

// ---- where the game is drawn
@interface Surface : UIView @end
@implementation Surface { NSMapTable<UITouch*,NSNumber*>* ids_; }
+ (Class)layerClass { return CAMetalLayer.class; }
- (void)pass:(NSSet<UITouch*>*)t phase:(int)p {
  if(!ids_) ids_=[NSMapTable mapTableWithKeyOptions:NSPointerFunctionsObjectPointerPersonality valueOptions:NSPointerFunctionsStrongMemory]; const float k=(float)((CAMetalLayer*)self.layer).contentsScale;
  for(UITouch* u in t){ NSNumber* n=[ids_ objectForKey:u]; if(!n){ int i=0; for(;;i++){ bool used=false; for(UITouch* q in ids_) if([[ids_ objectForKey:q] intValue]==i) used=true; if(!used) break; } n=@(i); [ids_ setObject:n forKey:u]; } const CGPoint a=[u locationInView:self]; { std::lock_guard<std::mutex> l(g.mu); if(g.fingers.size()<512||p!=1) g.fingers.push_back({n.intValue,p,(float)a.x*k,(float)a.y*k}); } if(p==2) [ids_ removeObjectForKey:u]; } }
- (void)touchesBegan:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:0]; }
- (void)touchesMoved:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:1]; }
- (void)touchesEnded:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:2]; }
- (void)touchesCancelled:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { [self pass:t phase:2]; }
@end

// ---- the way in: the film of the studio, then the picture of the game with a bar that tells the truth. A touch skips the film.
@interface Entry : UIView
@property(nonatomic) float goal; @property(nonatomic,copy) void (^enter)(void); @property(nonatomic) BOOL asleep;
@end
@implementation Entry { AVPlayer* film_; AVPlayerLayer* screen_; UIImageView *art_, *plane_; NSArray<UIImageView*>* men_; CAShapeLayer *trough_, *done_; CAGradientLayer *dark_, *red_; UILabel *tip_, *share_; CADisplayLink* clock_; CFTimeInterval born_, since_, tipAt_; float now_; BOOL over_, gone_; int tipN_; UIFont* font_; }
static NSString* const kTips[]={@"Con la mira asistida, deslizá el botón de disparo hacia arriba para pegar en la cabeza.",@"En Precisa apuntás donde quieras, sin ayuda. La cambiás desde el lobby.",@"Las balas de tu arma se juntan solas cuando pasás por encima.",@"Si el arco rojo aparece abajo, te disparan de atrás.",@"Fuera de la zona perdés vida: mirá el mapa antes de que se cierre.",@"La AWM rinde de lejos. De cerca, sacá la M870.",@"Para curarte tenés que quedarte quieta."};
- (UIImage*)pic:(NSString*)n { return [UIImage imageWithContentsOfFile:[NSBundle.mainBundle.bundlePath stringByAppendingFormat:@"/drawable-nodpi/%@",n]]; }
- (instancetype)initWithFrame:(CGRect)f {
  self=[super initWithFrame:f]; self.backgroundColor=UIColor.blackColor; self.clipsToBounds=YES; born_=CACurrentMediaTime(); tipN_=(int)arc4random_uniform(7);
  NSURL* u=[NSURL fileURLWithPath:[NSBundle.mainBundle.bundlePath stringByAppendingString:@"/font/rajdhani_bold.ttf"]]; CTFontManagerRegisterFontsForURL((__bridge CFURLRef)u,kCTFontManagerScopeProcess,nullptr); font_=[UIFont fontWithName:@"Rajdhani-Bold" size:20]?:[UIFont boldSystemFontOfSize:18];
  art_=[[UIImageView alloc] initWithImage:[self pic:@"carga.jpg"]]; plane_=[[UIImageView alloc] initWithImage:[self pic:@"avion.png"]]; NSMutableArray* m=[NSMutableArray array]; for(int i=1;i<4;i++) [m addObject:[[UIImageView alloc] initWithImage:[self pic:[NSString stringWithFormat:@"para%d.png",i]]]]; men_=m;
  [self addSubview:art_]; [art_ addSubview:plane_]; for(UIImageView* v in men_) [art_ addSubview:v];
  dark_=[CAGradientLayer layer]; dark_.colors=@[(id)UIColor.clearColor.CGColor,(id)[UIColor colorWithWhite:0 alpha:.85].CGColor]; [self.layer addSublayer:dark_];
  trough_=[CAShapeLayer layer]; trough_.fillColor=[UIColor colorWithRed:.03 green:.04 blue:.06 alpha:.7].CGColor; trough_.strokeColor=[UIColor colorWithRed:.91 green:.08 blue:.11 alpha:1].CGColor; trough_.lineWidth=1.2; [self.layer addSublayer:trough_];
  red_=[CAGradientLayer layer]; red_.colors=@[(id)[UIColor colorWithRed:1 green:.23 blue:.2 alpha:1].CGColor,(id)[UIColor colorWithRed:.7 green:.04 blue:.07 alpha:1].CGColor]; done_=[CAShapeLayer layer]; red_.mask=done_; [self.layer addSublayer:red_];
  const auto label=[&](CGFloat size){ UILabel* l=[UILabel new]; l.font=[self->font_ fontWithSize:size]; l.textColor=UIColor.whiteColor; l.shadowColor=[UIColor colorWithWhite:0 alpha:.8]; l.shadowOffset=CGSizeMake(1,1); [self addSubview:l]; return l; }; tip_=label(16); share_=label(20); share_.textAlignment=NSTextAlignmentRight;
  film_=[AVPlayer playerWithURL:[NSURL fileURLWithPath:[NSBundle.mainBundle.bundlePath stringByAppendingString:@"/raw/apertura.mp4"]]]; screen_=[AVPlayerLayer playerLayerWithPlayer:film_]; screen_.videoGravity=AVLayerVideoGravityResizeAspectFill; screen_.backgroundColor=UIColor.blackColor.CGColor; [self.layer addSublayer:screen_];
  [NSNotificationCenter.defaultCenter addObserver:self selector:@selector(filmEnds) name:AVPlayerItemDidPlayToEndTimeNotification object:film_.currentItem]; [film_ play]; clock_=[CADisplayLink displayLinkWithTarget:self selector:@selector(tick)]; [clock_ addToRunLoop:NSRunLoop.mainRunLoop forMode:NSRunLoopCommonModes]; return self; }
- (void)layoutSubviews { [super layoutSubviews]; [CATransaction begin]; [CATransaction setDisableActions:YES]; screen_.frame=self.bounds; [CATransaction commit]; }      // the film covers all of it until it ends
- (void)setAsleep:(BOOL)a { _asleep=a; if(!over_) a?[film_ pause]:[film_ play]; }
- (void)filmEnds { if(over_) return; over_=YES; since_=tipAt_=CACurrentMediaTime(); [CATransaction begin]; [CATransaction setAnimationDuration:.35]; screen_.opacity=0; [CATransaction commit]; dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC/2),dispatch_get_main_queue(),^{ [self->film_ pause]; [self->screen_ removeFromSuperlayer]; self->film_=nil; }); }
- (void)touchesBegan:(NSSet<UITouch*>*)t withEvent:(UIEvent*)e { if(CACurrentMediaTime()-born_>.6) [self filmEnds]; }
static CGPathRef bar(CGFloat x0,CGFloat x1,CGFloat y,CGFloat h) CF_RETURNS_RETAINED { const CGFloat e=h/2, r=MAX(x0+e,x1-e); CGMutablePathRef p=CGPathCreateMutable(); CGPathMoveToPoint(p,nil,x0,y); CGPathAddLineToPoint(p,nil,x0+e,y-e); CGPathAddLineToPoint(p,nil,r,y-e); CGPathAddLineToPoint(p,nil,r+e,y); CGPathAddLineToPoint(p,nil,r,y+e); CGPathAddLineToPoint(p,nil,x0+e,y+e); CGPathCloseSubpath(p); return p; }
- (void)tick {
  const CFTimeInterval t=CACurrentMediaTime(); if(!over_&&!_asleep&&t-born_>9.5) [self filmEnds]; now_+=(self.goal-now_)*.07f; if(self.goal>=100&&now_>99.4f) now_=100;
  const CGFloat W=self.bounds.size.width, H=self.bounds.size.height, s=over_?t-since_:0, k=MAX(W/1920,H/1080)*(1.012+.012*sin(s*.22)), v=H/360, side=MAX(28*v,self.safeAreaInsets.left+10), y=H-39*v, a=MIN(26,s), u=1.2;
  [CATransaction begin]; [CATransaction setDisableActions:YES]; art_.transform=CGAffineTransformIdentity; art_.bounds=CGRectMake(0,0,1920,1080); art_.center=CGPointMake(W/2,-MAX(0,1080*k-H)*.10+540*k); art_.transform=CGAffineTransformMakeScale(k,k);
  const auto lay=[&](UIImageView* i,CGFloat x,CGFloat yy,CGFloat z,CGFloat turn){ const CGSize q=i.image.size; i.transform=CGAffineTransformIdentity; i.bounds=CGRectMake(0,0,q.width*u*z,q.height*u*z); i.center=CGPointMake(x*u+q.width*u*z/2,yy*u+q.height*u*z/2); i.transform=CGAffineTransformMakeRotation(turn); };
  lay(plane_,905-a*9.5,145+a*1.5,1+a*.004,0); static const CGFloat at[3][2]={{522,376},{740,304},{1156,256}}; for(int i=0;i<3;i++) lay(men_[(NSUInteger)i],at[i][0]+sin(s*.5+i*2)*5,at[i][1]+a*(3.1+i*.5),1,sin(s*.9+i*1.7)*.07);
  dark_.frame=CGRectMake(0,H-115*v,W,115*v); CGPathRef p=bar(side,W-side,y,12*v); trough_.path=p; CGPathRelease(p); red_.frame=self.bounds; p=bar(side,side+(W-2*side)*MAX(.02,now_/100),y,12*v); done_.path=p; CGPathRelease(p); red_.startPoint=CGPointMake(.5,(y-6*v)/H); red_.endPoint=CGPointMake(.5,(y+6*v)/H); [CATransaction commit];
  if(over_&&t-tipAt_>5){ tipAt_=t; tipN_=(tipN_+1)%7; } tip_.text=kTips[tipN_]; tip_.font=[font_ fontWithSize:13*v]; share_.font=[font_ fontWithSize:16*v]; share_.text=[NSString stringWithFormat:@"%d %%",(int)now_]; tip_.frame=CGRectMake(side,y-30*v,W-2*side-60*v,20*v); share_.frame=CGRectMake(W-side-60*v,y-30*v,60*v,20*v);
  if(over_&&now_>=100&&s>1.3&&!gone_&&!_asleep){ gone_=YES; if(self.enter) self.enter(); [UIView animateWithDuration:.65 delay:.18 options:0 animations:^{ self.alpha=0; } completion:^(BOOL f){ [self->clock_ invalidate]; self->clock_=nil; [self removeFromSuperview]; }]; } }
- (void)stop { [clock_ invalidate]; clock_=nil; [film_ pause]; [self removeFromSuperview]; }
@end

@interface Screen : UIViewController @end
@implementation Screen { Surface* game_; Entry* entry_; UILabel* message_; NSTimer* timer_; BOOL ready_, playing_, active_; UIImpactFeedbackGenerator *soft_, *hard_; }
- (BOOL)prefersStatusBarHidden { return YES; }
- (BOOL)prefersHomeIndicatorAutoHidden { return NO; }
- (UIRectEdge)preferredScreenEdgesDeferringSystemGestures { return UIRectEdgeAll; }      // the joystick lies next to the edges
- (UIInterfaceOrientationMask)supportedInterfaceOrientations { return UIInterfaceOrientationMaskLandscape; }
- (void)viewDidLoad {
  [super viewDidLoad]; active_=YES; self.view.backgroundColor=UIColor.blackColor; const UIViewAutoresizing all=UIViewAutoresizingFlexibleWidth|UIViewAutoresizingFlexibleHeight; game_=[[Surface alloc] initWithFrame:self.view.bounds]; game_.multipleTouchEnabled=YES; game_.autoresizingMask=all; [self.view addSubview:game_];
  message_=[[UILabel alloc] initWithFrame:self.view.bounds]; message_.autoresizingMask=all; message_.numberOfLines=0; message_.textAlignment=NSTextAlignmentCenter; message_.textColor=UIColor.whiteColor; message_.backgroundColor=[UIColor colorWithRed:.04 green:.055 blue:.09 alpha:1]; message_.hidden=YES; [self.view addSubview:message_];
  if([NSUserDefaults.standardUserDefaults boolForKey:@"prueba"]) playing_=YES; else { entry_=[[Entry alloc] initWithFrame:self.view.bounds]; entry_.autoresizingMask=all; __weak Screen* me=self; entry_.enter=^{ Screen* s=me; if(!s) return; s->playing_=YES; s->entry_=nil; pause(!s->active_); }; [self.view addSubview:entry_]; }
  soft_=[[UIImpactFeedbackGenerator alloc] initWithStyle:UIImpactFeedbackStyleLight]; hard_=[[UIImpactFeedbackGenerator alloc] initWithStyle:UIImpactFeedbackStyleHeavy];
  NSNotificationCenter* c=NSNotificationCenter.defaultCenter; [c addObserver:self selector:@selector(leave) name:UIApplicationWillResignActiveNotification object:nil]; [c addObserver:self selector:@selector(back) name:UIApplicationDidBecomeActiveNotification object:nil]; timer_=[NSTimer scheduledTimerWithTimeInterval:1/30. target:self selector:@selector(poll) userInfo:nil repeats:YES]; }
- (void)leave { active_=NO; pause(true); entry_.asleep=YES; }
- (void)back { active_=YES; if(!ready_||playing_) pause(false); entry_.asleep=NO; }
- (void)viewDidLayoutSubviews {
  [super viewDidLayoutSubviews]; const CGSize b=self.view.bounds.size; if(b.width<=b.height||b.width<10) return; const CGFloat k=UIScreen.mainScreen.nativeScale;      // every dot of the screen; the 3D picture gives way by itself when the GPU is late (dynamicResolution)
   CAMetalLayer* l=(CAMetalLayer*)game_.layer; l.contentsScale=k; l.opaque=YES; const uint32_t w=(uint32_t)lround(b.width*k), h=(uint32_t)lround(b.height*k); const UIEdgeInsets e=self.view.safeAreaInsets; const float inset=(float)(MAX(e.left,e.right)*.80*k);      // a little of the round corner may be used
  std::unique_lock<std::mutex> q(g.mu); if(g.started){ if(g.w!=w||g.h!=h||g.inset!=inset){ g.w=w; g.h=h; g.inset=inset; g.sized=true; } return; }
  NSFileManager* f=NSFileManager.defaultManager; NSURL* d=[[f URLsForDirectory:NSApplicationSupportDirectory inDomains:NSUserDomainMask].firstObject URLByAppendingPathComponent:@"save"]; [f createDirectoryAtURL:d withIntermediateDirectories:YES attributes:nil error:nil];
  g.started=true; g.w=w; g.h=h; g.inset=inset; g.layer=l; g.save=d.path.UTF8String; g.assets=[NSBundle.mainBundle.bundlePath stringByAppendingString:@"/royale"].UTF8String; g.rules=[NSBundle.mainBundle.privateFrameworksPath stringByAppendingString:@"/rules.framework/rules"].UTF8String; q.unlock();
  pthread_attr_t a; pthread_attr_init(&a); pthread_attr_setstacksize(&a,8u<<20); pthread_attr_setdetachstate(&a,PTHREAD_CREATE_DETACHED); pthread_t t; pthread_create(&t,&a,entry,nullptr); pthread_attr_destroy(&a); }
- (void)poll {
  std::string s; int buzz; bool asks; { std::lock_guard<std::mutex> l(g.mu); s=g.status; buzz=g.buzz; g.buzz=0; asks=g.asks; g.asks=false; }
  if(s.rfind("error",0)==0){ [entry_ stop]; entry_=nil; [timer_ invalidate]; message_.hidden=NO; message_.text=[NSString stringWithFormat:@"No se pudo abrir el juego\n\n%s\n\n%@, iOS %@\nSacale una captura a esta pantalla.",s.c_str()+6,UIDevice.currentDevice.model,UIDevice.currentDevice.systemVersion]; return; }
  if(s.rfind("load ",0)==0) entry_.goal=MAX(entry_.goal,.97f*(float)atof(s.c_str()+5)); else if(!ready_){ ready_=YES; entry_.goal=100; if(!playing_) dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED,0),^{ pause(true); }); }
  if(buzz>0&&playing_) [(buzz>30?hard_:soft_) impactOccurred]; if(asks) [self askName]; }
- (void)askName {
  UIAlertController* a=[UIAlertController alertControllerWithTitle:@"¿Cómo te llamás en el juego?" message:nil preferredStyle:UIAlertControllerStyleAlert]; [a addTextFieldWithConfigurationHandler:^(UITextField* t){ t.placeholder=@"Tu nombre"; t.autocapitalizationType=UITextAutocapitalizationTypeWords; t.autocorrectionType=UITextAutocorrectionTypeNo; }];
  [a addAction:[UIAlertAction actionWithTitle:@"Cancelar" style:UIAlertActionStyleCancel handler:nil]]; [a addAction:[UIAlertAction actionWithTitle:@"Listo" style:UIAlertActionStyleDefault handler:^(UIAlertAction*){ NSString* n=[a.textFields.firstObject.text stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceCharacterSet]; if(n.length>14) n=[n substringToIndex:14]; if(!n.length) return; std::lock_guard<std::mutex> l(g.mu); g.name=n.UTF8String; g.named=true; }]]; [self presentViewController:a animated:YES completion:nil]; }
@end

@interface App : UIResponder <UIApplicationDelegate> @property(nonatomic,strong) UIWindow* window; @end
@implementation App
- (BOOL)application:(UIApplication*)a didFinishLaunchingWithOptions:(NSDictionary*)o { a.idleTimerDisabled=YES; self.window=[[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds]; self.window.rootViewController=[Screen new]; [self.window makeKeyAndVisible]; return YES; }
@end
int main(int c,char** v){ @autoreleasepool { [NSUserDefaults.standardUserDefaults registerDefaults:@{@"fps":@YES}]; return UIApplicationMain(c,v,nil,NSStringFromClass(App.class)); } }
