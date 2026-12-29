// RAGON for Windows: one thread owns the window, DirectX 12 and the program. What the window hears waits in a list until the next picture, because a question to the system (open a file) also runs the messages of the window. The twins are ../ios/main.mm and ../mac/main.mm.
#include "../studio.h"      // before windows.h, which takes words like near and small for itself
#include "WasapiBackend.h"
#include "rhi/d3d12/D3D12Device.h"
#include "imgui.h"
#ifndef NOMINMAX
#define NOMINMAX
#endif
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <windowsx.h>
#include <dwmapi.h>
#include <shellapi.h>
#include <shlobj.h>
#include <shobjidl.h>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
namespace {
using namespace nx;
struct Event { enum What { Move, Button, Wheel, Key, Text, Drop, Focus } what; int id=0; bool down=false; float x=0, y=0; std::string s; };
HWND win=nullptr; FILE* book=nullptr; std::vector<Event> events; bool busy=false, sized=false, over=false, full=false, held=false, active=true; int buttons=0; uint32_t W=1600, H=900; WINDOWPLACEMENT was{}; POINT grip{}; wchar_t high=0; bool isGame=false;
std::unique_ptr<rhi::ID3D12RenderDevice> dev; std::unique_ptr<ragon::Studio> app; std::chrono::steady_clock::time_point last; int frames=0; float kept=0; std::string dead;
void say(const std::string& s){ if(book){ std::fprintf(book,"%s\n",s.c_str()); std::fflush(book); } }
std::string utf8(const std::wstring& w){ std::string s((size_t)WideCharToMultiByte(CP_UTF8,0,w.c_str(),(int)w.size(),nullptr,0,nullptr,nullptr),0); WideCharToMultiByte(CP_UTF8,0,w.c_str(),(int)w.size(),s.data(),(int)s.size(),nullptr,nullptr); return s; }
std::wstring wide(const std::string& s){ std::wstring w((size_t)MultiByteToWideChar(CP_UTF8,0,s.c_str(),(int)s.size(),nullptr,0),0); MultiByteToWideChar(CP_UTF8,0,s.c_str(),(int)s.size(),w.data(),(int)w.size()); return w; }
float scale(){ const UINT d=GetDpiForWindow(win); return std::clamp((float)(d?d:96)/96.f,1.f,3.f); }
void fullscreen(){
  const DWORD st=(DWORD)GetWindowLongPtrW(win,GWL_STYLE); if(!full){ MONITORINFO m{}; m.cbSize=sizeof m; was.length=sizeof was; GetWindowPlacement(win,&was); GetMonitorInfoW(MonitorFromWindow(win,MONITOR_DEFAULTTOPRIMARY),&m); SetWindowLongPtrW(win,GWL_STYLE,(LONG_PTR)(st&~(DWORD)WS_OVERLAPPEDWINDOW)); SetWindowPos(win,HWND_TOP,m.rcMonitor.left,m.rcMonitor.top,m.rcMonitor.right-m.rcMonitor.left,m.rcMonitor.bottom-m.rcMonitor.top,SWP_NOOWNERZORDER|SWP_FRAMECHANGED); }
  else { SetWindowLongPtrW(win,GWL_STYLE,(LONG_PTR)(st|WS_OVERLAPPEDWINDOW)); SetWindowPlacement(win,&was); SetWindowPos(win,nullptr,0,0,0,0,SWP_NOMOVE|SWP_NOSIZE|SWP_NOZORDER|SWP_NOOWNERZORDER|SWP_FRAMECHANGED); } full=!full; }
// ---- questions to the system
std::string ask(bool folder,const char* title,const char* kinds){
  IFileOpenDialog* d=nullptr; if(FAILED(CoCreateInstance(CLSID_FileOpenDialog,nullptr,CLSCTX_INPROC_SERVER,IID_PPV_ARGS(&d)))) return {}; std::string out; DWORD o=0; d->GetOptions(&o); d->SetOptions(o|FOS_FORCEFILESYSTEM|(folder?FOS_PICKFOLDERS:FOS_FILEMUSTEXIST)); const std::wstring t=wide(title?title:""); d->SetTitle(t.c_str());
  std::wstring f; if(!folder&&kinds){ std::string s=kinds; size_t i=0; while(i<=s.size()){ size_t j=s.find(';',i); if(j==std::string::npos) j=s.size(); if(j>i) f+=(f.empty()?L"*.":L";*.")+wide(s.substr(i,j-i)); i=j+1; } } COMDLG_FILTERSPEC k{f.c_str(),f.c_str()}; if(!f.empty()) d->SetFileTypes(1,&k);
  IShellItem* i=nullptr; if(SUCCEEDED(d->Show(win))&&SUCCEEDED(d->GetResult(&i))){ wchar_t* p=nullptr; if(SUCCEEDED(i->GetDisplayName(SIGDN_FILESYSPATH,&p))){ out=utf8(p); CoTaskMemFree(p); } i->Release(); } d->Release(); std::replace(out.begin(),out.end(),'\\','/'); return out; }
void show(const std::string& path){ std::wstring p=wide(path); std::replace(p.begin(),p.end(),L'/',L'\\'); ShellExecuteW(win,L"open",p.c_str(),nullptr,nullptr,SW_SHOWNORMAL); }
void hold(bool on){ if(on&&GetForegroundWindow()!=win) on=false; if(on==held) return; held=on; if(on){ GetCursorPos(&grip); RECT r; GetClientRect(win,&r); MapWindowPoints(win,nullptr,(POINT*)&r,2); ClipCursor(&r); while(ShowCursor(FALSE)>=0){} } else { ClipCursor(nullptr); SetCursorPos(grip.x,grip.y); while(ShowCursor(TRUE)<0){} } }
int keyOf(WPARAM w,LPARAM l){
  const bool ext=(l>>24)&1; if(w>='A'&&w<='Z') return ImGuiKey_A+(int)(w-'A'); if(w>='0'&&w<='9') return ImGuiKey_0+(int)(w-'0'); if(w>=VK_F1&&w<=VK_F12) return ImGuiKey_F1+(int)(w-VK_F1); if(w>=VK_NUMPAD0&&w<=VK_NUMPAD9) return ImGuiKey_Keypad0+(int)(w-VK_NUMPAD0);
  switch(w){ case VK_TAB: return ImGuiKey_Tab; case VK_LEFT: return ImGuiKey_LeftArrow; case VK_RIGHT: return ImGuiKey_RightArrow; case VK_UP: return ImGuiKey_UpArrow; case VK_DOWN: return ImGuiKey_DownArrow; case VK_PRIOR: return ImGuiKey_PageUp; case VK_NEXT: return ImGuiKey_PageDown; case VK_HOME: return ImGuiKey_Home; case VK_END: return ImGuiKey_End; case VK_INSERT: return ImGuiKey_Insert; case VK_DELETE: return ImGuiKey_Delete; case VK_BACK: return ImGuiKey_Backspace; case VK_SPACE: return ImGuiKey_Space; case VK_RETURN: return ext?ImGuiKey_KeypadEnter:ImGuiKey_Enter; case VK_ESCAPE: return ImGuiKey_Escape;
    case VK_SHIFT: return MapVirtualKeyW((UINT)(l>>16)&0xff,MAPVK_VSC_TO_VK_EX)==VK_RSHIFT?ImGuiKey_RightShift:ImGuiKey_LeftShift; case VK_CONTROL: return ext?ImGuiKey_RightCtrl:ImGuiKey_LeftCtrl; case VK_MENU: return ext?ImGuiKey_RightAlt:ImGuiKey_LeftAlt; case VK_OEM_COMMA: return ImGuiKey_Comma; case VK_OEM_PERIOD: return ImGuiKey_Period; case VK_OEM_MINUS: return ImGuiKey_Minus; case VK_OEM_PLUS: return ImGuiKey_Equal; case VK_DECIMAL: return ImGuiKey_KeypadDecimal; case VK_ADD: return ImGuiKey_KeypadAdd; case VK_SUBTRACT: return ImGuiKey_KeypadSubtract; case VK_MULTIPLY: return ImGuiKey_KeypadMultiply; case VK_DIVIDE: return ImGuiKey_KeypadDivide; default: return 0; } }
void picture(const std::wstring& to){ std::vector<uint8_t> px; uint32_t w=0,h=0; if(!dev->readbackDrawable(px,w,h)) return; if(FILE* f=_wfopen(to.c_str(),L"wb")){ std::fprintf(f,"P6 %u %u 255\n",w,h); std::vector<uint8_t> t((size_t)w*h*3); for(size_t i=0;i<(size_t)w*h;i++) for(size_t z=0;z<3;z++) t[i*3+z]=px[i*4+2-z]; std::fwrite(t.data(),1,t.size(),f); std::fclose(f); } }

// ---- one picture
void frame(){
  if(busy||!app||!dead.empty()||!W||!H) return; busy=true;
  try{
    if(sized){ sized=false; app->resize(W,H,scale()); }
    std::vector<Event> now; now.swap(events); for(const Event& e:now) switch(e.what){ case Event::Move: app->mouse(e.x,e.y); break; case Event::Button: app->button(e.id,e.down); break; case Event::Wheel: app->wheel(e.x,e.y); break; case Event::Key: app->key(e.id,e.down); break; case Event::Text: app->text(e.s.c_str()); break; case Event::Drop: app->drop(e.s); break; case Event::Focus: app->focus(e.down); break; }
    const auto t=std::chrono::steady_clock::now(); const float dt=std::chrono::duration<float>(t-last).count(); last=t; app->frame(dt>0?std::min(dt,.1f):.016f); frames++;
    if(!isGame&&(kept+=dt)>60&&app->editor().dirty()&&!app->editor().isPlaying()&&app->editor().project().isOpen()){ kept=0; app->keep(); }
    if(frames%1200==0){ char b[200]; std::snprintf(b,sizeof b,"placa %.1f ms, %zu MB, avisos %zu",dev->lastGpuFrameMs(),dev->allocatedBytes()>>20,dev->diagnostics().size()); say(b); }
    if(dev->lost()){ for(const auto& m:dev->diagnostics()) say(m); dead="La placa de video dejó de responder. Suele arreglarse actualizando su controlador."; }
  } catch(const std::exception& e){ dead=e.what(); }
  busy=false; }
LRESULT CALLBACK proc(HWND h,UINT m,WPARAM w,LPARAM l){
  const auto put=[](Event e){ if(events.size()<4096) events.push_back(std::move(e)); }; const auto button=[&](int b,bool d){ if(d){ if(!buttons) SetCapture(h); buttons|=1<<b; } else { buttons&=~(1<<b); if(!buttons) ReleaseCapture(); } put({Event::Move,0,false,(float)GET_X_LPARAM(l),(float)GET_Y_LPARAM(l),{}}); put({Event::Button,b,d,0,0,{}}); return (LRESULT)0; };
  switch(m){
    case WM_CLOSE: over=true; return 0; case WM_ERASEBKGND: return 1; case WM_PAINT: ValidateRect(h,nullptr); return 0;
    case WM_GETMINMAXINFO: ((MINMAXINFO*)l)->ptMinTrackSize={960,600}; return 0;
    case WM_SIZE: if(w==SIZE_MINIMIZED) W=H=0; else { W=LOWORD(l); H=HIWORD(l); sized=true; } return 0;
    case WM_DPICHANGED: { const RECT* r=(const RECT*)l; SetWindowPos(h,nullptr,r->left,r->top,r->right-r->left,r->bottom-r->top,SWP_NOZORDER|SWP_NOACTIVATE); sized=true; return 0; }
    case WM_ENTERSIZEMOVE: SetTimer(h,1,15,nullptr); return 0; case WM_EXITSIZEMOVE: KillTimer(h,1); return 0; case WM_TIMER: frame(); return 0;      // the picture goes on while the window is dragged
    case WM_SETFOCUS: case WM_KILLFOCUS: active=m==WM_SETFOCUS; put({Event::Focus,0,active,0,0,{}}); if(!active) hold(false); return 0;
    case WM_LBUTTONDOWN: return button(0,true); case WM_LBUTTONUP: return button(0,false); case WM_RBUTTONDOWN: return button(1,true); case WM_RBUTTONUP: return button(1,false); case WM_MBUTTONDOWN: return button(2,true); case WM_MBUTTONUP: return button(2,false);
    case WM_MOUSEMOVE: if(!events.empty()&&events.back().what==Event::Move) events.pop_back(); put({Event::Move,0,false,(float)GET_X_LPARAM(l),(float)GET_Y_LPARAM(l),{}}); return 0;
    case WM_INPUT: { RAWINPUT q; UINT n=sizeof q; if(held&&app&&GetRawInputData((HRAWINPUT)l,RID_INPUT,&q,&n,sizeof(RAWINPUTHEADER))!=(UINT)-1&&q.header.dwType==RIM_TYPEMOUSE&&!(q.data.mouse.usFlags&MOUSE_MOVE_ABSOLUTE)) app->look((float)q.data.mouse.lLastX,(float)q.data.mouse.lLastY); break; }
    case WM_MOUSEWHEEL: put({Event::Wheel,0,false,0,(float)GET_WHEEL_DELTA_WPARAM(w)/WHEEL_DELTA,{}}); return 0; case WM_MOUSEHWHEEL: put({Event::Wheel,0,false,-(float)GET_WHEEL_DELTA_WPARAM(w)/WHEEL_DELTA,0,{}}); return 0;
    case WM_KEYDOWN: case WM_SYSKEYDOWN: if(w==VK_F4&&m==WM_SYSKEYDOWN){ over=true; return 0; } if(w==VK_F11){ if(!(l>>30&1)) fullscreen(); return 0; } if(const int k=keyOf(w,l)) put({Event::Key,k,true,0,0,{}}); return 0;
    case WM_KEYUP: case WM_SYSKEYUP: if(const int k=keyOf(w,l)) put({Event::Key,k,false,0,0,{}}); return 0; case WM_SYSCOMMAND: if((w&0xFFF0)==SC_KEYMENU) return 0; break;
    case WM_CHAR: { const wchar_t c=(wchar_t)w; if(c>=0xD800&&c<0xDC00){ high=c; return 0; } std::wstring s; if(c>=0xDC00&&c<0xE000){ if(!high) return 0; s=high; } high=0; s+=c; if(c>=32&&c!=127) put({Event::Text,0,false,0,0,utf8(s)}); return 0; }
    case WM_DROPFILES: { HDROP d=(HDROP)w; const UINT n=DragQueryFileW(d,0xFFFFFFFF,nullptr,0); for(UINT i=0;i<n;i++){ std::wstring p(DragQueryFileW(d,i,nullptr,0),0); DragQueryFileW(d,i,p.data(),(UINT)p.size()+1); std::string s=utf8(p); std::replace(s.begin(),s.end(),'\\','/'); put({Event::Drop,0,false,0,0,s}); } DragFinish(d); return 0; }
    case WM_SETCURSOR: if(LOWORD(l)==HTCLIENT){ const wchar_t* c=IDC_ARROW; if(ImGui::GetCurrentContext()) switch(ImGui::GetMouseCursor()){ case ImGuiMouseCursor_TextInput: c=IDC_IBEAM; break; case ImGuiMouseCursor_ResizeEW: c=IDC_SIZEWE; break; case ImGuiMouseCursor_ResizeNS: c=IDC_SIZENS; break; case ImGuiMouseCursor_ResizeNWSE: c=IDC_SIZENWSE; break; case ImGuiMouseCursor_ResizeNESW: c=IDC_SIZENESW; break; case ImGuiMouseCursor_ResizeAll: c=IDC_SIZEALL; break; case ImGuiMouseCursor_Hand: c=IDC_HAND; break; default: break; } SetCursor(LoadCursorW(nullptr,c)); return TRUE; } break; }
  return DefWindowProcW(h,m,w,l); }
std::wstring known(REFKNOWNFOLDERID id,const wchar_t* sub){ wchar_t* p=nullptr; std::wstring d=L"."; if(SUCCEEDED(SHGetKnownFolderPath(id,0,nullptr,&p))){ d=p; CoTaskMemFree(p); } d+=sub; CreateDirectoryW(d.c_str(),nullptr); return d; }
}
int WINAPI wWinMain(HINSTANCE hi,HINSTANCE,LPWSTR,int){
  { wchar_t p[MAX_PATH]; GetModuleFileNameW(nullptr,p,MAX_PATH); if(wchar_t* s=wcsrchr(p,L'\\')){ *s=0; SetCurrentDirectoryW(p); } } CoInitializeEx(nullptr,COINIT_APARTMENTTHREADED); const char* test=std::getenv("NX_FRAMES"); const int limit=test?std::atoi(test):0;
  ragon::GameInfo inside; isGame=ragon::gameInside("datos",inside); const std::wstring own=isGame?wide(ragon::gameSlug(inside.name)):L"RAGON", title=isGame?wide(inside.name):L"RAGON"; const std::wstring logs=known(FOLDERID_LocalAppData,(L"\\"+own).c_str()); std::string home=isGame?utf8(logs):utf8(known(FOLDERID_Documents,L"\\RAGON")); std::replace(home.begin(),home.end(),'\\','/'); book=_wfopen((logs+(isGame?L"\\juego.log":L"\\ragon.log")).c_str(),L"w"); say(isGame?inside.name+", hecho con RAGON 0.1":"RAGON 0.1 para Windows");
  WNDCLASSEXW c{}; c.cbSize=sizeof c; c.hInstance=hi; c.lpfnWndProc=proc; c.lpszClassName=L"ragon"; c.hIcon=LoadIconW(hi,MAKEINTRESOURCEW(1)); c.hIconSm=c.hIcon; c.hbrBackground=CreateSolidBrush(RGB(20,21,27)); RegisterClassExW(&c);
  RECT a; SystemParametersInfoW(SPI_GETWORKAREA,0,&a,0); RECT r{0,0,1600,900}; bool size=false; if(const char* s=std::getenv("NX_SIZE")) size=std::sscanf(s,"%ldx%ld",&r.right,&r.bottom)==2; AdjustWindowRect(&r,WS_OVERLAPPEDWINDOW,FALSE); win=CreateWindowExW(isGame?0:WS_EX_ACCEPTFILES,L"ragon",title.c_str(),WS_OVERLAPPEDWINDOW,CW_USEDEFAULT,CW_USEDEFAULT,r.right-r.left,r.bottom-r.top,nullptr,nullptr,hi,nullptr); if(!win) return 1;
  { BOOL dark=TRUE; DwmSetWindowAttribute(win,20,&dark,sizeof dark); } ShowWindow(win,size||isGame?SW_SHOW:SW_SHOWMAXIMIZED); if(isGame){ if(!size) fullscreen(); RAWINPUTDEVICE rd{1,2,0,win}; RegisterRawInputDevices(&rd,1,sizeof rd); } UpdateWindow(win); { RECT q; GetClientRect(win,&q); W=(uint32_t)std::max(1L,q.right); H=(uint32_t)std::max(1L,q.bottom); }
  std::string err; busy=true;
  try{
    rhi::D3D12DeviceDesc d; d.width=W; d.height=H; d.window=win; d.shaders="datos/shaders"; d.software=std::getenv("NX_WARP")!=nullptr; d.debug=std::getenv("NX_VALID")!=nullptr; dev=rhi::createD3D12Device(d,&err); if(!dev) dead=err.empty()?"Esta computadora no tiene DirectX 12.":err;
    else { say("placa: "+dev->deviceName()+", "+std::to_string(dev->videoMemory()>>20)+" MB, DirectX 12"); ragon::StudioDesc q; q.assets="datos"; q.home=home; q.gpu=dev->deviceName(); q.width=W; q.height=H; q.scale=scale(); q.memory=dev->videoMemory();
      q.host.openFile=[](const char* t,const char* k){ hold(false); return ask(false,t,k); }; q.host.openFolder=[](const char* t){ hold(false); return ask(true,t,nullptr); }; q.host.show=show; q.host.holdMouse=hold; q.host.title=[](const std::string& t){ SetWindowTextW(win,wide(t).c_str()); }; q.host.close=[]{ over=true; };
      app=std::make_unique<ragon::Studio>(*dev); if(!app->start(q,err)) dead=err.empty()?"No se pudo abrir.":err; else if(!app->attachAudio(audio::makeWasapiBackend())) say("sin sonido"); } } catch(const std::exception& e){ dead=e.what(); }
  busy=false; last=std::chrono::steady_clock::now(); MSG m;
  while(!over&&dead.empty()){
    while(PeekMessageW(&m,nullptr,0,0,PM_REMOVE)){ if(m.message==WM_QUIT) over=true; TranslateMessage(&m); DispatchMessageW(&m); } if(app->quit) over=true;
    if(!W||!H){ WaitMessage(); last=std::chrono::steady_clock::now(); continue; } if(!active&&!limit&&!app->editor().isPlaying()) Sleep(40);      // behind other windows it leaves the machine alone
    if(limit&&frames==20&&!isGame) app->create("Prueba",1); frame(); if(limit&&frames>=limit){ picture(L"ragon.ppm"); over=true; } }
  if(app&&dead.empty()&&!limit&&!isGame&&app->editor().dirty()&&app->editor().project().isOpen()){ if(app->editor().isPlaying()) app->editor().perform("play.stop"); app->keep(); }      // closing never loses the work
  hold(false); app.reset(); dev.reset(); say(dead.empty()?"cerrado bien":"ERROR: "+dead); if(book) std::fclose(book); if(!dead.empty()&&!limit) MessageBoxW(win,(wide(dead)+L"\n\nEl detalle quedó en:\n"+logs+(isGame?L"\\juego.log":L"\\ragon.log")).c_str(),title.c_str(),MB_ICONERROR); return dead.empty()?0:1; }
