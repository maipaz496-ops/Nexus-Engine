// RAGON for the Mac: one thread owns the window, Metal and the program. What the window hears waits in a list until the next picture, because a question to the system (open a file) also runs the messages. The twins are ../windows/main.cpp and ../ios/main.mm.
#import <Cocoa/Cocoa.h>
#import <QuartzCore/CAMetalLayer.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#import "MetalDevice.h"
#import "ImageIODecoder.h"
#include "../studio.h"
#include "AppleAudioBackend.h"
#include "imgui.h"
#include <chrono>
#include <cstdlib>
namespace {
using namespace nx; using Clock=std::chrono::steady_clock;
struct Event { enum What { Move, Button, Wheel, Key, Text, Drop, Focus } what; int id=0; bool down=false; float x=0, y=0; std::string s; };
NSWindow* win=nil; NSView* view=nil; CAMetalLayer* layer=nil; std::vector<Event> events; std::vector<int> held; bool busy=false, sized=true, hidden=false, active=true, over=false; uint32_t W=0, H=0; float scale=2, kept=0; int frames=0, limit=0; Clock::time_point last;
std::unique_ptr<rhi::IRenderDevice> dev; std::unique_ptr<ragon::Studio> app; std::string dead, home;
void put(Event e){ if(events.size()<4096) events.push_back(std::move(e)); }
std::string ask(bool folder,const char* title,const char* kinds){
  NSOpenPanel* p=[NSOpenPanel openPanel]; p.canChooseDirectories=folder; p.canChooseFiles=!folder; p.canCreateDirectories=folder; p.allowsMultipleSelection=NO; p.message=[NSString stringWithUTF8String:title?title:""];
  if(kinds){ NSMutableArray* k=[NSMutableArray array]; for(NSString* e in [[NSString stringWithUTF8String:kinds] componentsSeparatedByString:@";"]) if(UTType* t=[UTType typeWithFilenameExtension:e]) [k addObject:t]; if(k.count) p.allowedContentTypes=k; } return [p runModal]==NSModalResponseOK&&p.URL?std::string(p.URL.path.UTF8String):std::string(); }
int keyOf(unsigned short c){
  static const std::pair<unsigned short,int> k[]={{0,ImGuiKey_A},{11,ImGuiKey_B},{8,ImGuiKey_C},{2,ImGuiKey_D},{14,ImGuiKey_E},{3,ImGuiKey_F},{5,ImGuiKey_G},{4,ImGuiKey_H},{34,ImGuiKey_I},{38,ImGuiKey_J},{40,ImGuiKey_K},{37,ImGuiKey_L},{46,ImGuiKey_M},{45,ImGuiKey_N},{31,ImGuiKey_O},{35,ImGuiKey_P},{12,ImGuiKey_Q},{15,ImGuiKey_R},{1,ImGuiKey_S},{17,ImGuiKey_T},{32,ImGuiKey_U},{9,ImGuiKey_V},{13,ImGuiKey_W},{7,ImGuiKey_X},{16,ImGuiKey_Y},{6,ImGuiKey_Z},
    {29,ImGuiKey_0},{18,ImGuiKey_1},{19,ImGuiKey_2},{20,ImGuiKey_3},{21,ImGuiKey_4},{23,ImGuiKey_5},{22,ImGuiKey_6},{26,ImGuiKey_7},{28,ImGuiKey_8},{25,ImGuiKey_9},{36,ImGuiKey_Enter},{76,ImGuiKey_KeypadEnter},{48,ImGuiKey_Tab},{49,ImGuiKey_Space},{51,ImGuiKey_Backspace},{117,ImGuiKey_Delete},{53,ImGuiKey_Escape},{123,ImGuiKey_LeftArrow},{124,ImGuiKey_RightArrow},{125,ImGuiKey_DownArrow},{126,ImGuiKey_UpArrow},{115,ImGuiKey_Home},{119,ImGuiKey_End},{116,ImGuiKey_PageUp},{121,ImGuiKey_PageDown},{27,ImGuiKey_Minus},{24,ImGuiKey_Equal},{43,ImGuiKey_Comma},{47,ImGuiKey_Period},
    {122,ImGuiKey_F1},{120,ImGuiKey_F2},{99,ImGuiKey_F3},{118,ImGuiKey_F4},{96,ImGuiKey_F5},{97,ImGuiKey_F6},{98,ImGuiKey_F7},{100,ImGuiKey_F8},{101,ImGuiKey_F9},{109,ImGuiKey_F10},{103,ImGuiKey_F11},{111,ImGuiKey_F12}}; for(auto& q:k) if(q.first==c) return q.second; return 0; }
void key(int k,bool down){ if(!k) return; put({Event::Key,k,down}); auto it=std::find(held.begin(),held.end(),k); if(down&&it==held.end()) held.push_back(k); if(!down&&it!=held.end()) held.erase(it); }
void letGo(){ for(int k:std::vector<int>(held)) key(k,false); }      // the Mac does not tell when a key is let go together with the command key
void measure(){ if(!view) return; const CGFloat k=win.backingScaleFactor; const NSSize z=view.bounds.size; const uint32_t w=(uint32_t)lround(z.width*k), h=(uint32_t)lround(z.height*k); if(w!=W||h!=H||scale!=(float)k){ W=w; H=h; scale=(float)k; sized=true; layer.contentsScale=k; } }
void picture(){ std::vector<uint8_t> px; uint32_t w=0,h=0; if(!dev->readbackDrawable(px,w,h)) return; if(FILE* f=std::fopen("ragon-mac.ppm","wb")){ std::fprintf(f,"P6 %u %u 255\n",w,h); std::vector<uint8_t> t((size_t)w*h*3); for(size_t i=0;i<(size_t)w*h;i++) for(size_t z=0;z<3;z++) t[i*3+z]=px[i*4+2-z]; std::fwrite(t.data(),1,t.size(),f); std::fclose(f); } }
void begin(){
  std::string err; busy=true; try{
    setPlatformImageDecoder(&platform::decodeWithImageIO); dev=rhi::createMetalDeviceForLayer(layer,W,H); if(!dev){ dead="Metal no está disponible en esta Mac."; busy=false; return; }
    ragon::StudioDesc q; q.assets=[NSBundle.mainBundle.resourcePath stringByAppendingString:@"/datos"].UTF8String; q.home=home; q.width=W; q.height=H; q.scale=scale; q.memory=NSProcessInfo.processInfo.physicalMemory; q.gpu=rhi::metalDeviceName(*dev);
    q.host.openFile=[](const char* t,const char* k){ return ask(false,t,k); }; q.host.openFolder=[](const char* t){ return ask(true,t,nullptr); }; q.host.show=[](const std::string& p){ [NSWorkspace.sharedWorkspace openURL:[NSURL fileURLWithPath:[NSString stringWithUTF8String:p.c_str()]]]; }; q.host.title=[](const std::string& s){ win.title=[NSString stringWithUTF8String:s.c_str()]; }; q.host.close=[]{ over=true; }; q.host.holdMouse=[](bool on){ static bool was=false; if(on!=was){ was=on; if(on) [NSCursor hide]; else [NSCursor unhide]; } };
    app=std::make_unique<ragon::Studio>(*dev); if(!app->start(q,err)) dead=err.empty()?"No se pudo abrir.":err; else if(!app->attachAudio(audio::makeAppleAudioBackend())) NSLog(@"Ragon no sound"); NSLog(@"Ragon ok %s",q.gpu.c_str()); } catch(const std::exception& e){ dead=e.what(); } busy=false; last=Clock::now(); }
void frame(){
  if(busy||!dead.empty()||over) return; measure(); if(!W||!H||hidden) return; if(!app){ begin(); return; } if(!active&&!limit&&!app->editor().isPlaying()&&std::chrono::duration<float>(Clock::now()-last).count()<.05f) return; busy=true;      // behind other windows it leaves the machine alone
  try{
    if(sized){ sized=false; app->resize(W,H,scale); } std::vector<Event> now; now.swap(events); for(const Event& e:now) switch(e.what){ case Event::Move: app->mouse(e.x,e.y); break; case Event::Button: app->button(e.id,e.down); break; case Event::Wheel: app->wheel(e.x,e.y); break; case Event::Key: app->key(e.id,e.down); break; case Event::Text: app->text(e.s.c_str()); break; case Event::Drop: app->drop(e.s); break; case Event::Focus: app->focus(e.down); break; }
    if(limit&&frames==20) app->create("Prueba",1); if(limit&&frames==limit/2) app->create("Isla",3); const auto t=Clock::now(); const float dt=std::chrono::duration<float>(t-last).count(); last=t; app->frame(dt>0?std::min(dt,.1f):.016f); frames++; if((kept+=dt)>60&&app->editor().dirty()&&!app->editor().isPlaying()&&app->editor().project().isOpen()){ kept=0; app->keep(); }
    if(frames%300==0){ const auto d=rhi::metalDiagnostics(*dev); NSLog(@"Ragon frame %d, gpu %.1f ms, %u errors",frames,dev->lastGpuFrameMs(),d.commandBufferErrors+d.pipelineFailures+d.missingFunctions); for(size_t i=0;i<d.messages.size()&&i<4;i++) NSLog(@"Ragon %s",d.messages[i].c_str()); }
  } catch(const std::exception& e){ dead=e.what(); }
  busy=false; if(limit&&frames==limit) picture(); if(app->quit||(limit&&frames>=limit)) over=true; }
void finish(){ if(app&&dead.empty()&&!limit&&app->editor().dirty()&&app->editor().project().isOpen()){ if(app->editor().isPlaying()) app->editor().perform("play.stop"); app->keep(); } app.reset(); dev.reset(); }      // closing never loses the work
}
@interface Surface : NSView @end
@implementation Surface
- (CALayer*)makeBackingLayer { return [CAMetalLayer layer]; }
- (BOOL)wantsUpdateLayer { return YES; }
- (BOOL)acceptsFirstResponder { return YES; }
- (BOOL)acceptsFirstMouse:(NSEvent*)e { return YES; }
- (void)updateTrackingAreas { [super updateTrackingAreas]; for(NSTrackingArea* a in self.trackingAreas) [self removeTrackingArea:a]; [self addTrackingArea:[[NSTrackingArea alloc] initWithRect:self.bounds options:NSTrackingMouseMoved|NSTrackingActiveInKeyWindow|NSTrackingInVisibleRect owner:self userInfo:nil]]; }
- (void)move:(NSEvent*)e { const NSPoint p=[self convertPoint:e.locationInWindow fromView:nil]; if(!events.empty()&&events.back().what==Event::Move) events.pop_back(); put({Event::Move,0,false,(float)p.x*scale,(float)(self.bounds.size.height-p.y)*scale}); }
- (void)press:(NSEvent*)e button:(int)b down:(bool)d { [self move:e]; put({Event::Button,b,d}); }
- (void)mouseMoved:(NSEvent*)e { [self move:e]; }
- (void)mouseDragged:(NSEvent*)e { [self move:e]; }
- (void)rightMouseDragged:(NSEvent*)e { [self move:e]; }
- (void)otherMouseDragged:(NSEvent*)e { [self move:e]; }
- (void)mouseDown:(NSEvent*)e { [self press:e button:0 down:true]; }
- (void)mouseUp:(NSEvent*)e { [self press:e button:0 down:false]; }
- (void)rightMouseDown:(NSEvent*)e { [self press:e button:1 down:true]; }
- (void)rightMouseUp:(NSEvent*)e { [self press:e button:1 down:false]; }
- (void)otherMouseDown:(NSEvent*)e { [self press:e button:2 down:true]; }
- (void)otherMouseUp:(NSEvent*)e { [self press:e button:2 down:false]; }
- (void)scrollWheel:(NSEvent*)e { const float k=e.hasPreciseScrollingDeltas?.04f:1.f; put({Event::Wheel,0,false,(float)e.scrollingDeltaX*k,(float)e.scrollingDeltaY*k}); }
- (void)magnifyWithEvent:(NSEvent*)e { put({Event::Wheel,0,false,0,(float)e.magnification*12}); }
- (BOOL)performKeyEquivalent:(NSEvent*)e { if(!(e.modifierFlags&NSEventModifierFlagCommand)||[e.charactersIgnoringModifiers isEqualToString:@"q"]||[e.charactersIgnoringModifiers isEqualToString:@"h"]) return NO; if(!e.isARepeat) key(keyOf(e.keyCode),true); return YES; }
- (void)keyDown:(NSEvent*)e { key(keyOf(e.keyCode),true); if(!(e.modifierFlags&(NSEventModifierFlagCommand|NSEventModifierFlagControl))){ NSString* s=e.characters; if(s.length){ const unichar c=[s characterAtIndex:0]; if(c>=32&&c!=127&&(c<0xF700||c>0xF8FF)) put({Event::Text,0,false,0,0,s.UTF8String}); } } }
- (void)keyUp:(NSEvent*)e { key(keyOf(e.keyCode),false); }
- (void)flagsChanged:(NSEvent*)e { static NSEventModifierFlags was=0; const NSEventModifierFlags f=e.modifierFlags; const std::pair<NSEventModifierFlags,int> k[]={{NSEventModifierFlagShift,ImGuiKey_LeftShift},{NSEventModifierFlagControl,ImGuiKey_LeftCtrl},{NSEventModifierFlagOption,ImGuiKey_LeftAlt},{NSEventModifierFlagCommand,ImGuiKey_LeftSuper}}; if((was&NSEventModifierFlagCommand)&&!(f&NSEventModifierFlagCommand)) letGo(); for(auto& q:k) if((was^f)&q.first) key(q.second,(f&q.first)!=0); was=f; }
- (NSDragOperation)draggingEntered:(id<NSDraggingInfo>)i { return NSDragOperationCopy; }
- (BOOL)performDragOperation:(id<NSDraggingInfo>)i { for(NSURL* u in [i.draggingPasteboard readObjectsForClasses:@[NSURL.class] options:@{NSPasteboardURLReadingFileURLsOnlyKey:@YES}]) put({Event::Drop,0,false,0,0,u.path.UTF8String}); return YES; }
@end
@interface App : NSObject <NSApplicationDelegate,NSWindowDelegate> @end
@implementation App { NSTimer* timer_; }
- (void)applicationDidFinishLaunching:(NSNotification*)n {
  NSMenu *bar=[NSMenu new], *m=[NSMenu new]; NSMenuItem* i=[NSMenuItem new]; [bar addItem:i]; [m addItemWithTitle:@"Ocultar RAGON" action:@selector(hide:) keyEquivalent:@"h"]; [m addItemWithTitle:@"Salir de RAGON" action:@selector(terminate:) keyEquivalent:@"q"]; i.submenu=m; NSApp.mainMenu=bar;
  if(const char* t=getenv("NX_FRAMES")) limit=atoi(t); NSURL* d=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject; home=std::string(d.path.UTF8String)+"/RAGON"; if(const char* t=getenv("NX_HOME")) home=t; [NSFileManager.defaultManager createDirectoryAtPath:[NSString stringWithUTF8String:home.c_str()] withIntermediateDirectories:YES attributes:nil error:nil];
  const NSRect s=NSScreen.mainScreen?NSScreen.mainScreen.visibleFrame:NSMakeRect(0,0,1440,860); win=[[NSWindow alloc] initWithContentRect:NSMakeRect(NSMinX(s),NSMinY(s),std::min(1600.,s.size.width),std::min(960.,s.size.height-28)) styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable|NSWindowStyleMaskResizable backing:NSBackingStoreBuffered defer:NO];
  win.title=@"RAGON"; win.contentMinSize=NSMakeSize(960,600); win.releasedWhenClosed=NO; win.delegate=self; win.collectionBehavior=NSWindowCollectionBehaviorFullScreenPrimary; win.appearance=[NSAppearance appearanceNamed:NSAppearanceNameDarkAqua]; win.backgroundColor=[NSColor colorWithRed:.078 green:.082 blue:.106 alpha:1];
  view=[[Surface alloc] initWithFrame:NSMakeRect(0,0,100,100)]; view.wantsLayer=YES; view.layerContentsRedrawPolicy=NSViewLayerContentsRedrawDuringViewResize; layer=(CAMetalLayer*)view.layer; layer.opaque=YES; [view registerForDraggedTypes:@[NSPasteboardTypeFileURL]]; win.contentView=view; [win center]; [win makeFirstResponder:view]; [win makeKeyAndOrderFront:nil]; [NSApp activateIgnoringOtherApps:YES];
  timer_=[NSTimer timerWithTimeInterval:1./120 target:self selector:@selector(tick) userInfo:nil repeats:YES]; [NSRunLoop.mainRunLoop addTimer:timer_ forMode:NSRunLoopCommonModes]; }      // the screen itself sets the pace: Metal waits for it
- (void)tick { @autoreleasepool { frame(); if(!dead.empty()){ [timer_ invalidate]; NSLog(@"Ragon error %s",dead.c_str()); if(!limit){ NSAlert* a=[NSAlert new]; a.messageText=@"RAGON no se pudo abrir"; a.informativeText=[NSString stringWithUTF8String:dead.c_str()]; [a runModal]; } finish(); exit(1); } if(over){ [timer_ invalidate]; [NSApp terminate:nil]; } } }
- (BOOL)windowShouldClose:(NSWindow*)w { over=true; return NO; }
- (void)windowDidBecomeKey:(NSNotification*)n { active=true; put({Event::Focus,0,true}); }
- (void)windowDidResignKey:(NSNotification*)n { active=false; letGo(); put({Event::Focus,0,false}); }
- (void)windowDidChangeOcclusionState:(NSNotification*)n { hidden=!limit&&!(win.occlusionState&NSWindowOcclusionStateVisible); }
- (void)applicationWillTerminate:(NSNotification*)n { if(busy) return; busy=true; finish(); }
@end
int main(){ @autoreleasepool { NSApplication* a=NSApplication.sharedApplication; a.activationPolicy=NSApplicationActivationPolicyRegular; static App* d=[App new]; a.delegate=d; [a run]; } return 0; }
