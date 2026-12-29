// LOODLINE 2027 for Windows: the main thread owns the window, the loading picture and the opening film; another one owns DirectX 12 and the game. The twins are ../android/main.cpp and ../ios/main.mm.
#include "../src/game.h"      // before windows.h, which takes words like near and small for itself
#include "WasapiBackend.h"
#include "rhi/d3d12/D3D12Device.h"
#ifndef NOMINMAX
#define NOMINMAX
#endif
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <windowsx.h>
#include <objidl.h>
#include <shellapi.h>
#include <shlobj.h>
#include <xinput.h>
#include <algorithm>
using std::max; using std::min;
#include <gdiplus.h>
#include <initguid.h>
#include <mfplay.h>
#include <atomic>
#include <chrono>
#include <cmath>
#include <condition_variable>
#include <cstdio>
#include <mutex>
#include <thread>
namespace {
using namespace nx;
HWND win=nullptr, film=nullptr; HINSTANCE inst=nullptr; FILE* book=nullptr; std::mutex bookMu; WINDOWPLACEMENT was{sizeof(WINDOWPLACEMENT)}; bool full=false;
constexpr UINT kAskName=WM_APP+1, kFailed=WM_APP+2, kReady=WM_APP+3, kPointer=WM_APP+4;
// What the window hears, for the thread of the game.
struct Shared { std::mutex mu; bool key[256]={}, hit[256]={}, button[2]={}; float dx=0, dy=0; int wheel=0; struct Click { int phase; float x, y; }; std::vector<Click> clicks; bool sized=false, named=false; uint32_t w=1280, h=720; std::string name, error, save; } g;
std::atomic<bool> quit{false}, ended{false}, filmOver{false}, active{true}, locked{false}; std::atomic<int> percent{0};
void say(const char* s){ std::lock_guard<std::mutex> l(bookMu); if(book){ std::fprintf(book,"%s\n",s); std::fflush(book); } }
std::string utf8(const std::wstring& w){ std::string s((size_t)WideCharToMultiByte(CP_UTF8,0,w.c_str(),(int)w.size(),nullptr,0,nullptr,nullptr),0); WideCharToMultiByte(CP_UTF8,0,w.c_str(),(int)w.size(),s.data(),(int)s.size(),nullptr,nullptr); return s; }
std::wstring wide(const std::string& s){ std::wstring w((size_t)MultiByteToWideChar(CP_UTF8,0,s.c_str(),(int)s.size(),nullptr,0),0); MultiByteToWideChar(CP_UTF8,0,s.c_str(),(int)s.size(),w.data(),(int)w.size()); return w; }
void lock(bool on){      // the pointer belongs to the game, or is free to choose things
  if(on&&GetForegroundWindow()!=win) on=false; if(on==locked) return; locked=on; if(on){ RECT r; GetClientRect(win,&r); MapWindowPoints(win,nullptr,(POINT*)&r,2); ClipCursor(&r); while(ShowCursor(FALSE)>=0){} } else { ClipCursor(nullptr); while(ShowCursor(TRUE)<0){} } }
void fullscreen(){
  const DWORD st=(DWORD)GetWindowLongPtrW(win,GWL_STYLE); const bool held=locked; lock(false); if(!full){ MONITORINFO m{}; m.cbSize=sizeof m; GetWindowPlacement(win,&was); GetMonitorInfoW(MonitorFromWindow(win,MONITOR_DEFAULTTOPRIMARY),&m); SetWindowLongPtrW(win,GWL_STYLE,(LONG_PTR)(st&~(DWORD)WS_OVERLAPPEDWINDOW)); SetWindowPos(win,HWND_TOP,m.rcMonitor.left,m.rcMonitor.top,m.rcMonitor.right-m.rcMonitor.left,m.rcMonitor.bottom-m.rcMonitor.top,SWP_NOOWNERZORDER|SWP_FRAMECHANGED); }
  else { SetWindowLongPtrW(win,GWL_STYLE,(LONG_PTR)(st|WS_OVERLAPPEDWINDOW)); SetWindowPlacement(win,&was); SetWindowPos(win,nullptr,0,0,0,0,SWP_NOMOVE|SWP_NOSIZE|SWP_NOZORDER|SWP_NOOWNERZORDER|SWP_FRAMECHANGED); } full=!full; lock(held); }

// ---- the game, on its own thread
void picture(rhi::ID3D12RenderDevice& dev){
  std::vector<uint8_t> px; uint32_t w=0,h=0; if(!dev.readbackDrawable(px,w,h)) return; wchar_t* p=nullptr; std::wstring dir; if(SUCCEEDED(SHGetKnownFolderPath(FOLDERID_Pictures,0,nullptr,&p))){ dir=std::wstring(p)+L"\\LOODLINE 2027"; CoTaskMemFree(p); } CreateDirectoryW(dir.c_str(),nullptr); SYSTEMTIME t; GetLocalTime(&t); wchar_t n[64]; swprintf(n,64,L"\\captura %02d-%02d %02d.%02d.%02d.png",t.wDay,t.wMonth,t.wHour,t.wMinute,t.wSecond);
  Gdiplus::Bitmap b((INT)w,(INT)h,(INT)w*4,PixelFormat32bppRGB,px.data()); CLSID png; CLSIDFromString(L"{557cf406-1a04-11d3-9a73-0000f81ef32e}",&png); b.Save((dir+n).c_str(),&png,nullptr); say("captura guardada"); }
void play(std::string assets,std::string save){
  const auto fail=[&](const std::string& s){ say(("ERROR: "+s).c_str()); { std::lock_guard<std::mutex> l(g.mu); g.error=s; } ended=true; PostMessageW(win,kFailed,0,0); };
  std::string err; std::unique_ptr<rhi::ID3D12RenderDevice> dev; std::unique_ptr<royale::Game> game; bool vsync=true, free_=false, stats=true; int shots=0;
  try{
    rhi::D3D12DeviceDesc d; { std::lock_guard<std::mutex> l(g.mu); d.width=g.w; d.height=g.h; g.sized=false; } d.window=win; d.shaders=assets+"/shaders"; d.software=std::getenv("NX_WARP")!=nullptr; d.debug=std::getenv("NX_VALID")!=nullptr; dev=rhi::createD3D12Device(d,&err); if(!dev){ fail(err); return; }
    { char t[300]; std::snprintf(t,sizeof t,"placa: %s, %zu MB, DirectX 12",dev->deviceName().c_str(),dev->videoMemory()>>20); say(t); }
    royale::GameDesc q; q.pc=true; q.assets=assets; q.save=save; q.rules="rules.dll"; q.width=d.width; q.height=d.height; q.deviceMemory=dev->videoMemory(); q.gpu=dev->deviceName(); q.log=say; q.lobby=true; q.progress=[](int p){ percent=p; }; game=std::make_unique<royale::Game>(); if(!game->start(*dev,q,err)){ fail(err); return; } game->showStats=stats;
    percent=100; while(!filmOver&&!quit) Sleep(10); if(!game->attachAudio(audio::makeWasapiBackend())) say("sin sonido");
    using Pad=DWORD(WINAPI*)(DWORD,XINPUT_STATE*); Pad pad=nullptr; for(const char* n:{"xinput1_4.dll","xinput9_1_0.dll"}) if(HMODULE x=LoadLibraryA(n)){ pad=(Pad)(void*)GetProcAddress(x,"XInputGetState"); if(pad) break; } WORD padWas=0; float padSleep=0;
    auto last=std::chrono::steady_clock::now(); int frames=0, over=0; const int limit=std::getenv("NX_FRAMES")?std::atoi(std::getenv("NX_FRAMES")):0; double sum=0; int count=0;
    while(!quit){
      if(!active){ Sleep(30); }      // behind other windows it does not take the whole machine
      Shared now; { std::lock_guard<std::mutex> l(g.mu); std::copy_n(g.key,256,now.key); std::copy_n(g.hit,256,now.hit); std::copy_n(g.button,2,now.button); now.dx=g.dx; now.dy=g.dy; now.wheel=g.wheel; now.clicks.swap(g.clicks); now.sized=g.sized; now.w=g.w; now.h=g.h; now.named=g.named; now.name=g.name; g.dx=g.dy=0; g.wheel=0; g.sized=g.named=false; std::fill_n(g.hit,256,false); }
      if(!now.w||!now.h){ Sleep(50); last=std::chrono::steady_clock::now(); continue; } if(now.sized){ dev->resize(now.w,now.h); game->resize(now.w,now.h); } if(now.named) game->rename(now.name);
      royale::Ui& ui=game->ui(); royale::Input in; const auto hit=[&](int k){ return now.hit[k]; }; const auto held=[&](int k){ return now.key[k]; }; const royale::RulesOut& can=game->rules(); const bool training=can.stage==royale::Stage::Training;
      if(hit(VK_ESCAPE)){ if(!game->inLobby()&&ui.pointer()&&(ui.bagOpen()||ui.mapOpen())){ ui.closeAll(); free_=false; } else if(!game->inLobby()){ free_=!free_; if(free_&&!training) ui.toggle(true); } else ui.closeAll(); }
      if(hit(VK_F3)) game->showStats=stats=!stats; if(hit(VK_F10)){ vsync=!vsync; dev->setVsync(vsync); }
      const bool pointer=ui.pointer()||free_; for(const auto& c:now.clicks){ if(pointer){ if(c.phase==0&&free_&&!ui.over(c.x,c.y)&&!ui.pointer()) free_=false; ui.touch(0,c.phase,c.x,c.y); } } if(game->inLobby()) free_=false; if(pointer==locked) PostMessageW(win,kPointer,pointer?0:1,0);
      if(!pointer){
        in.moveX=(held('D')||held(VK_RIGHT)?1.f:0.f)-(held('A')||held(VK_LEFT)?1.f:0.f); in.moveY=(held('W')||held(VK_UP)?1.f:0.f)-(held('S')||held(VK_DOWN)?1.f:0.f); if(const float l=std::hypot(in.moveX,in.moveY);l>1){ in.moveX/=l; in.moveY/=l; } in.sprint=held(VK_SHIFT)&&in.moveY>.1f&&!now.button[1];
        const float k=.00125f*ui.sensitivity*ui.slow(); in.lookX=now.dx*k; in.lookY=-now.dy*k; in.fire=now.button[0]; in.aim=now.button[1]; in.jump=hit(VK_SPACE); if(hit('C')||hit(VK_CONTROL)) in.stance=1; if(hit('Z')||hit('X')) in.stance=2; in.reload=hit('R'); in.throwIt=hit('G'); in.heal=hit('5')||hit('H'); for(int i=0;i<4;i++) if(hit('1'+i)) in.slot=i; if(now.wheel) in.slot=((can.slot+(now.wheel>0?-1:1))%4+4)%4; if((hit('F')||hit('E'))&&ui.nearest()>=0){ in.action=1; in.arg=ui.nearest(); } if(training&&hit(VK_RETURN)) in.action=7; if(training&&hit('T')) in.restart=true; }
      if(!game->inLobby()&&can.alive&&(hit(VK_TAB)||hit('I'))) ui.toggle(false); if(!game->inLobby()&&hit('M')) ui.toggle(true);
      const auto t=std::chrono::steady_clock::now(); const float dt=std::chrono::duration<float>(t-last).count(); last=t;
      if(pad&&(padSleep-=dt)<0){ XINPUT_STATE s{}; if(pad(0,&s)!=ERROR_SUCCESS) padSleep=2; else if(!pointer){ const auto ax=[](SHORT v){ const float f=(float)v/32767.f; return std::fabs(f)<.16f?0.f:(f-(f>0?.16f:-.16f))/.84f; }; const auto& p=s.Gamepad; const WORD down=p.wButtons&(WORD)~padWas; const auto one=[&](WORD b){ return (down&b)!=0; }; if(std::hypot(ax(p.sThumbLX),ax(p.sThumbLY))>0){ in.moveX=ax(p.sThumbLX); in.moveY=ax(p.sThumbLY); in.sprint|=std::hypot(in.moveX,in.moveY)>.96f&&in.moveY>.5f; }
          const float r=2.6f*ui.sensitivity*ui.slow()*dt; const float lx=ax(p.sThumbRX), ly=ax(p.sThumbRY); in.lookX+=lx*std::fabs(lx)*r; in.lookY+=ly*std::fabs(ly)*r*.7f; in.fire|=p.bRightTrigger>60; in.aim|=p.bLeftTrigger>60; in.jump|=one(XINPUT_GAMEPAD_A); if(one(XINPUT_GAMEPAD_B)) in.stance=1; in.reload|=one(XINPUT_GAMEPAD_X); if(one(XINPUT_GAMEPAD_Y)) in.slot=(can.slot+1)%4; in.throwIt|=one(XINPUT_GAMEPAD_RIGHT_SHOULDER); in.heal|=one(XINPUT_GAMEPAD_LEFT_SHOULDER); if(one(XINPUT_GAMEPAD_DPAD_UP)&&ui.nearest()>=0){ in.action=1; in.arg=ui.nearest(); } if(one(XINPUT_GAMEPAD_DPAD_DOWN)) in.stance=2; if(training&&one(XINPUT_GAMEPAD_START)) in.action=7; padWas=p.wButtons; } }
      game->frame(dt>0?std::min(dt,.1f):.016f,in); game->buzz(); if(++frames==2) PostMessageW(win,kReady,0,0); if(game->asksName()) PostMessageW(win,kAskName,0,0); if(hit(VK_F12)||(limit&&frames==limit)) picture(*dev), shots++;
      if(frames>10){ sum+=dt; count++; } if(frames%900==0||(limit&&frames==limit)){ const auto& s=game->stats(); char b[300]; std::snprintf(b,sizeof b,"%.0f fps, placa %.1f ms, procesador %.1f ms, %ux%u, %u dibujos, %u triangulos, %zu MB, avisos %zu",count/std::max(1e-6,sum),dev->lastGpuFrameMs(),game->cpuMs(),s.renderWidth,s.renderHeight,s.drawCalls,s.triangles,dev->allocatedBytes()>>20,dev->diagnostics().size()); say(b); sum=0; count=0; for(const auto& m:dev->diagnostics()) if(over++<20) say(m.c_str()); }
      if(dev->lost()){ for(const auto& m:dev->diagnostics()) say(m.c_str()); fail("La placa de video dejó de responder. Suele arreglarse actualizando el controlador de NVIDIA."); break; } if(limit&&frames>=limit) quit=true; }
    game.reset(); dev.reset(); say("cerrado bien"); } catch(const std::exception& e){ fail(e.what()); } ended=true; PostMessageW(win,WM_NULL,0,0); }

// ---- while it loads: the picture of the game, a bar that tells the truth and what the keys do
Gdiplus::Image* art=nullptr;
const wchar_t* kTips[]={L"W A S D para caminar, SHIFT para correr, ESPACIO para saltar.",L"Clic izquierdo dispara, clic derecho apunta. La rueda cambia de arma.",L"F levanta lo que tenés adelante. TAB abre la mochila y M el mapa.",L"R recarga, G tira una granada, 5 te cura.",L"C para agacharte y Z para tirarte al piso.",L"Fuera de la zona perdés vida: mirá el mapa antes de que se cierre.",L"F11 cambia entre ventana y pantalla completa. F12 saca una captura."};
void paint(HDC dc){
  RECT r; GetClientRect(win,&r); const int W=r.right, H=r.bottom; if(W<=0||H<=0) return; HDC m=CreateCompatibleDC(dc); HBITMAP b=CreateCompatibleBitmap(dc,W,H); HGDIOBJ o=SelectObject(m,b); { Gdiplus::Graphics q(m); q.SetInterpolationMode(Gdiplus::InterpolationModeHighQualityBilinear); q.SetSmoothingMode(Gdiplus::SmoothingModeAntiAlias); q.SetTextRenderingHint(Gdiplus::TextRenderingHintAntiAlias); q.Clear(Gdiplus::Color(0,0,0));
    if(art&&art->GetWidth()){ const float k=std::max((float)W/(float)art->GetWidth(),(float)H/(float)art->GetHeight()), w=(float)art->GetWidth()*k, h=(float)art->GetHeight()*k; q.DrawImage(art,((float)W-w)*.5f,((float)H-h)*.35f,w,h); }
    const float u=(float)H/720.f; Gdiplus::LinearGradientBrush dark(Gdiplus::PointF(0,(float)H-190*u),Gdiplus::PointF(0,(float)H+1),Gdiplus::Color(0,0,0,0),Gdiplus::Color(225,0,0,0)); q.FillRectangle(&dark,0.f,(float)H-189*u,(float)W,190*u); const float x=56*u, w=(float)W-112*u, y=(float)H-62*u; Gdiplus::SolidBrush back(Gdiplus::Color(170,8,10,16)), red(Gdiplus::Color(255,226,26,32)), white(Gdiplus::Color(255,255,255,255)); q.FillRectangle(&back,x,y,w,12*u); q.FillRectangle(&red,x,y,w*(float)std::clamp((int)percent,2,100)/100.f,12*u);
    Gdiplus::FontFamily fam(L"Segoe UI"); Gdiplus::Font f(&fam,21*u,Gdiplus::FontStyleRegular,Gdiplus::UnitPixel), f2(&fam,25*u,Gdiplus::FontStyleBold,Gdiplus::UnitPixel); q.DrawString(kTips[(GetTickCount64()/5000)%7],-1,&f,Gdiplus::PointF(x-4*u,y-40*u),&white); wchar_t t[16]; swprintf(t,16,L"%d %%",(int)percent); Gdiplus::StringFormat right; right.SetAlignment(Gdiplus::StringAlignmentFar); q.DrawString(t,-1,&f2,Gdiplus::RectF(x,y-44*u,w,36*u),&right,&white); }
  BitBlt(dc,0,0,W,H,m,0,0,SRCCOPY); SelectObject(m,o); DeleteObject(b); DeleteDC(m); }
IMFPMediaPlayer* player=nullptr; ULONGLONG filmFrom=0;
struct Watcher final:IMFPMediaPlayerCallback { STDMETHODIMP QueryInterface(REFIID i,void** p) override{ if(IsEqualGUID(i,IID_IUnknown)||IsEqualGUID(i,IID_IMFPMediaPlayerCallback)){ *p=this; return S_OK; } *p=nullptr; return E_NOINTERFACE; } STDMETHODIMP_(ULONG) AddRef() override{ return 1; } STDMETHODIMP_(ULONG) Release() override{ return 1; }
  void STDMETHODCALLTYPE OnMediaPlayerEvent(MFP_EVENT_HEADER* e) override{ if(e->eEventType==MFP_EVENT_TYPE_PLAYBACK_ENDED||e->eEventType==MFP_EVENT_TYPE_ERROR||FAILED(e->hrEvent)) PostMessageW(win,kReady,1,0); } } watcher;
void endFilm(){ if(filmOver) return; filmOver=true; if(player){ player->Shutdown(); player->Release(); player=nullptr; } if(film){ DestroyWindow(film); film=nullptr; } InvalidateRect(win,nullptr,FALSE); }
void startFilm(const std::wstring& path){
  if(std::getenv("NX_FRAMES")||GetFileAttributesW(path.c_str())==INVALID_FILE_ATTRIBUTES){ filmOver=true; return; } RECT r; GetClientRect(win,&r); film=CreateWindowExW(0,L"loodlineFilm",L"",WS_CHILD|WS_VISIBLE,0,0,r.right,r.bottom,win,nullptr,inst,nullptr); filmFrom=GetTickCount64(); using Make=HRESULT(WINAPI*)(LPCWSTR,WINBOOL,MFP_CREATION_OPTIONS,IMFPMediaPlayerCallback*,HWND,IMFPMediaPlayer**); HMODULE m=LoadLibraryW(L"mfplay.dll"); const Make make=m?(Make)(void*)GetProcAddress(m,"MFPCreateMediaPlayer"):nullptr;
  if(!make||FAILED(make(path.c_str(),TRUE,0,&watcher,film,&player))){ say("sin video de inicio"); endFilm(); } }
// ---- her name
HWND edit=nullptr;
void askName(){
  lock(false); RECT r; GetClientRect(win,&r); const int w=460, h=150; HWND box=CreateWindowExW(WS_EX_DLGMODALFRAME,L"loodlineName",L"Tu nombre en el juego",WS_POPUP|WS_CAPTION|WS_VISIBLE,0,0,w,h,win,nullptr,inst,nullptr); RECT a; GetWindowRect(win,&a); SetWindowPos(box,HWND_TOP,(a.left+a.right-w)/2,(a.top+a.bottom-h)/2,0,0,SWP_NOSIZE); HFONT f=CreateFontW(-22,0,0,0,FW_NORMAL,0,0,0,DEFAULT_CHARSET,0,0,CLEARTYPE_QUALITY,0,L"Segoe UI");
  edit=CreateWindowExW(WS_EX_CLIENTEDGE,L"EDIT",L"",WS_CHILD|WS_VISIBLE|ES_AUTOHSCROLL,16,18,w-150,36,box,nullptr,inst,nullptr); HWND ok=CreateWindowExW(0,L"BUTTON",L"Listo",WS_CHILD|WS_VISIBLE|BS_DEFPUSHBUTTON,w-122,18,90,36,box,(HMENU)1,inst,nullptr); SendMessageW(edit,WM_SETFONT,(WPARAM)f,TRUE); SendMessageW(ok,WM_SETFONT,(WPARAM)f,TRUE); SendMessageW(edit,EM_SETLIMITTEXT,14,0); SetFocus(edit); }
void takeName(HWND box){ wchar_t t[64]={}; if(edit) GetWindowTextW(edit,t,63); std::wstring s(t); while(!s.empty()&&s.back()==L' ') s.pop_back(); if(!s.empty()){ std::lock_guard<std::mutex> l(g.mu); g.name=utf8(s); g.named=true; } edit=nullptr; DestroyWindow(box); SetFocus(win); }
LRESULT CALLBACK nameProc(HWND h,UINT m,WPARAM w,LPARAM l){ if(m==WM_COMMAND&&LOWORD(w)==1){ takeName(h); return 0; } if(m==WM_CLOSE){ edit=nullptr; DestroyWindow(h); return 0; } return DefWindowProcW(h,m,w,l); }
LRESULT CALLBACK filmProc(HWND h,UINT m,WPARAM w,LPARAM l){ if(m==WM_PAINT){ PAINTSTRUCT p; BeginPaint(h,&p); if(player) player->UpdateVideo(); EndPaint(h,&p); return 0; } if(m==WM_LBUTTONDOWN){ if(GetTickCount64()-filmFrom>600) endFilm(); return 0; } return DefWindowProcW(h,m,w,l); }
bool ready=false;
LRESULT CALLBACK proc(HWND h,UINT m,WPARAM w,LPARAM l){
  const auto key=[&](int k,bool down){ std::lock_guard<std::mutex> q(g.mu); if(down&&!g.key[k&255]) g.hit[k&255]=true; g.key[k&255]=down; };
  switch(m){
    case WM_CLOSE: quit=true; return 0; case WM_ERASEBKGND: return 1;
    case WM_PAINT: { PAINTSTRUCT p; HDC dc=BeginPaint(h,&p); if(!ready&&!film) paint(dc); EndPaint(h,&p); return 0; }
    case WM_TIMER: if(!ready&&!film) InvalidateRect(h,nullptr,FALSE); if(film&&GetTickCount64()-filmFrom>14000) endFilm(); return 0;
    case WM_SIZE: { const UINT a=LOWORD(l), b=HIWORD(l); { std::lock_guard<std::mutex> q(g.mu); g.w=w==SIZE_MINIMIZED?0:a; g.h=w==SIZE_MINIMIZED?0:b; g.sized=true; } if(film){ MoveWindow(film,0,0,(int)a,(int)b,TRUE); if(player) player->UpdateVideo(); } return 0; }
    case WM_ACTIVATE: active=LOWORD(w)!=WA_INACTIVE; if(!active){ lock(false); std::lock_guard<std::mutex> q(g.mu); std::fill_n(g.key,256,false); g.button[0]=g.button[1]=false; } return 0;
    case WM_KEYDOWN: case WM_SYSKEYDOWN: if(film&&GetTickCount64()-filmFrom>600){ endFilm(); return 0; } if(w==VK_F4&&m==WM_SYSKEYDOWN){ quit=true; return 0; } if(w==VK_F11||(w==VK_RETURN&&m==WM_SYSKEYDOWN)){ if(!(l>>30&1)) fullscreen(); return 0; } key((int)w,true); return 0;
    case WM_KEYUP: case WM_SYSKEYUP: key((int)w,false); return 0; case WM_SYSCOMMAND: if((w&0xFFF0)==SC_KEYMENU) return 0; break;
    case WM_LBUTTONDOWN: case WM_LBUTTONUP: { const bool d=m==WM_LBUTTONDOWN; if(d) SetCapture(h); else ReleaseCapture(); std::lock_guard<std::mutex> q(g.mu); g.button[0]=d&&locked; g.clicks.push_back({d?0:2,(float)GET_X_LPARAM(l),(float)GET_Y_LPARAM(l)}); return 0; }
    case WM_RBUTTONDOWN: case WM_RBUTTONUP: { std::lock_guard<std::mutex> q(g.mu); g.button[1]=m==WM_RBUTTONDOWN&&locked; return 0; }
    case WM_MOUSEMOVE: if(!locked){ std::lock_guard<std::mutex> q(g.mu); if((w&MK_LBUTTON)&&g.clicks.size()<256) g.clicks.push_back({1,(float)GET_X_LPARAM(l),(float)GET_Y_LPARAM(l)}); } return 0;
    case WM_MOUSEWHEEL: { std::lock_guard<std::mutex> q(g.mu); g.wheel+=GET_WHEEL_DELTA_WPARAM(w)>0?1:-1; return 0; }
    case WM_INPUT: { RAWINPUT r; UINT n=sizeof r; if(locked&&GetRawInputData((HRAWINPUT)l,RID_INPUT,&r,&n,sizeof(RAWINPUTHEADER))!=(UINT)-1&&r.header.dwType==RIM_TYPEMOUSE&&!(r.data.mouse.usFlags&MOUSE_MOVE_ABSOLUTE)){ std::lock_guard<std::mutex> q(g.mu); g.dx+=(float)r.data.mouse.lLastX; g.dy+=(float)r.data.mouse.lLastY; } break; }
    case WM_SETCURSOR: if(LOWORD(l)==HTCLIENT){ SetCursor(locked?nullptr:LoadCursorW(nullptr,IDC_ARROW)); return TRUE; } break;
    case kPointer: lock(w!=0); return 0; case kAskName: askName(); return 0; case kReady: if(w) endFilm(); else { ready=true; KillTimer(h,1); } return 0;
    case kFailed: { lock(false); std::string e; { std::lock_guard<std::mutex> q(g.mu); e=g.error; } if(!std::getenv("NX_FRAMES")) MessageBoxW(h,(wide(e)+L"\n\nEl detalle quedó en:\n"+wide(g.save)+L"\\loodline.log").c_str(),L"LOODLINE 2027",MB_ICONERROR); quit=true; return 0; } }
  return DefWindowProcW(h,m,w,l); }
}
int WINAPI wWinMain(HINSTANCE hi,HINSTANCE,LPWSTR,int){
  inst=hi; { wchar_t p[MAX_PATH]; GetModuleFileNameW(nullptr,p,MAX_PATH); if(wchar_t* s=wcsrchr(p,L'\\')){ *s=0; SetCurrentDirectoryW(p); } } CoInitializeEx(nullptr,COINIT_APARTMENTTHREADED);
  std::wstring dir=L"."; { wchar_t* p=nullptr; if(SUCCEEDED(SHGetKnownFolderPath(FOLDERID_LocalAppData,0,nullptr,&p))){ dir=std::wstring(p)+L"\\LOODLINE 2027"; CoTaskMemFree(p); } CreateDirectoryW(dir.c_str(),nullptr); } g.save=utf8(dir); book=_wfopen((dir+L"\\loodline.log").c_str(),L"w"); say("LOODLINE 2027 para Windows");
  ULONG_PTR gdi=0; Gdiplus::GdiplusStartupInput gi; Gdiplus::GdiplusStartup(&gdi,&gi,nullptr); art=Gdiplus::Image::FromFile(L"datos\\inicio\\carga.jpg");
  WNDCLASSEXW c{}; c.cbSize=sizeof c; c.hInstance=hi; c.lpfnWndProc=proc; c.lpszClassName=L"loodline"; c.hIcon=LoadIconW(hi,MAKEINTRESOURCEW(1)); c.hIconSm=c.hIcon; RegisterClassExW(&c); c.lpfnWndProc=filmProc; c.lpszClassName=L"loodlineFilm"; c.hbrBackground=(HBRUSH)GetStockObject(BLACK_BRUSH); RegisterClassExW(&c); c.lpfnWndProc=nameProc; c.lpszClassName=L"loodlineName"; c.hbrBackground=(HBRUSH)(COLOR_BTNFACE+1); c.hCursor=LoadCursorW(nullptr,IDC_ARROW); RegisterClassExW(&c);
  RECT r{0,0,1600,900}; { RECT a; SystemParametersInfoW(SPI_GETWORKAREA,0,&a,0); if(a.right-a.left<1650||a.bottom-a.top<960) r={0,0,1280,720}; } if(const char* s=std::getenv("NX_SIZE")) std::sscanf(s,"%ldx%ld",&r.right,&r.bottom); AdjustWindowRect(&r,WS_OVERLAPPEDWINDOW,FALSE); win=CreateWindowExW(0,L"loodline",L"LOODLINE 2027",WS_OVERLAPPEDWINDOW,CW_USEDEFAULT,CW_USEDEFAULT,r.right-r.left,r.bottom-r.top,nullptr,nullptr,hi,nullptr); if(!win) return 1; RECT cr; GetClientRect(win,&cr); g.w=(uint32_t)cr.right; g.h=(uint32_t)cr.bottom;
  ShowWindow(win,SW_SHOW); if(!std::getenv("NX_SIZE")) fullscreen(); GetClientRect(win,&cr); { std::lock_guard<std::mutex> l(g.mu); g.w=(uint32_t)cr.right; g.h=(uint32_t)cr.bottom; } UpdateWindow(win); SetTimer(win,1,33,nullptr); RAWINPUTDEVICE rd{1,2,0,win}; RegisterRawInputDevices(&rd,1,sizeof rd); startFilm(L"datos\\inicio\\apertura.mp4"); std::thread t(play,std::string("datos"),g.save);
  MSG m; while(!ended||!quit){ if(quit&&ended) break; if(MsgWaitForMultipleObjects(0,nullptr,FALSE,50,QS_ALLINPUT)==WAIT_TIMEOUT&&quit) { if(ended) break; } while(PeekMessageW(&m,nullptr,0,0,PM_REMOVE)){ if(edit&&m.message==WM_KEYDOWN&&m.hwnd==edit&&(m.wParam==VK_RETURN||m.wParam==VK_ESCAPE)){ if(m.wParam==VK_RETURN) takeName(GetParent(edit)); else SendMessageW(GetParent(edit),WM_CLOSE,0,0); continue; } TranslateMessage(&m); DispatchMessageW(&m); } }
  endFilm(); lock(false); t.join(); const bool bad=!g.error.empty(); if(book) std::fclose(book); book=nullptr; delete art; Gdiplus::GdiplusShutdown(gdi); return bad?1:0; }
