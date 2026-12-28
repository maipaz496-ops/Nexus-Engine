#include "ixa.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#ifdef _WIN32
#else
#include <dlfcn.h>
#endif
#define STB_TRUETYPE_IMPLEMENTATION
#define STBTT_STATIC
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#include "../third_party/stb_truetype.h"
#pragma GCC diagnostic pop
namespace ixa {
constexpr int kAtlas=2048, kPx=48, kPad=7; constexpr float kEdge=128.f, kDist=kEdge/kPad;
struct Glyph { float u0,v0,u1,v1,ox,oy,w,h,adv; bool ink; };
struct Font { std::vector<uint8_t> file; stbtt_fontinfo f{}; float up=0,scale=0; std::unordered_map<uint32_t,Glyph> g; };
struct Pic { uint32_t t=0; int w=0,h=0; uint64_t used=0; std::vector<uint8_t> px; };
struct Scroll { float at=0,vel=0,content=0,view=0,to=-1; bool held=false; };
struct Region { uint64_t id; float x,y,w,h; int axis; };      // axis 0: something to tap, 1 up and down, 2 sideways, 3: takes the finger itself (sliders)
struct Spring { float v=0,s=0; };
// what C# may call. Order = app/Host.cs
struct Api { void* self;
  void (*box)(void*,float x,float y,float w,float h,float radius,float cut,uint32_t c0,uint32_t c1,int dir,float stroke,float soft,float skew);
  void (*photo)(void*,const char* key,int n,float x,float y,float w,float h,float radius,float cut,uint32_t c0,uint32_t c1,int dir,float zoom,float fx,float fy);
  float (*text)(void*,const char* s,int n,float x,float y,float size,int font,uint32_t c,float maxw,int align,float outline);
  float (*para)(void*,const char* s,int n,float x,float y,float w,float size,float line,int font,uint32_t c,int maxlines,int draw);
  void (*dots)(void*,float x,float y,float w,float h,float cell,uint32_t c,int dir,float radius,float cut);
  void (*ring)(void*,float x,float y,float r,float thick,float part,uint32_t on,uint32_t off);
  void (*clip)(void*,float x,float y,float w,float h); void (*unclip)(void*);
  float (*scroll)(void*,uint64_t id,float x,float y,float w,float h,float content,int axis); void (*scrollto)(void*,uint64_t id,float at);
  int (*hit)(void*,uint64_t id,float x,float y,float w,float h); float (*press)(void*,uint64_t id); int (*grab)(void*,uint64_t id,float x,float y,float w,float h,float* px,float* py);
  float (*spring)(void*,uint64_t id,float target,float speed); void (*jump)(void*,uint64_t id,float v); void (*moving)(void*);
  int (*has)(void*,const char* key,int n); void (*forget)(void*,const char* key,int n); void (*fog)(void*,const char* from,int n,const char* to,int m,int radius); int (*palette)(void*,const char* key,int n,uint32_t* out,int count);
  void (*parse)(void*,const char* file,int n,char* series,char* title,int room,int* season,float* episode);
  void (*call)(void*,int op,float a,float b,const char* s,int n); void (*clear)(void*,uint32_t c); };
struct Engine::Impl {
  std::unique_ptr<Backend> gpu; std::string dir,data; Platform os; Font font[5]; uint32_t letters=0; int ax=0,ay=0,row=0; std::vector<Quad> q; uint32_t bound=0; std::unordered_map<std::string,Pic> pics; std::vector<std::array<float,4>> clips; float W=0,H=0,D=1,dt=0; float ink[4]={0,0,0,1}; uint64_t turn=0; bool busy=false; Api api{};
  std::unordered_map<uint64_t,Scroll> scrolls; std::unordered_map<uint64_t,Spring> springs; std::vector<Region> now,last; bool down=false,drag=false; float x0=0,y0=0,px=0,py=0,lx=0,ly=0,vx=0,vy=0; uint64_t hot=0,clicked=0,mover=0,grabbed=0; int moverAxis=0; float held=0;
  void (*cFrame)(float,float,float,const float*)=nullptr; void (*cEvent)(int,double,double,const char*,int)=nullptr; int (*cBack)()=nullptr;
  void flush(){ if(!q.empty()){ gpu->draw(q,bound,letters); q.clear(); } }
  void push(Quad k,uint32_t tex=0){ if(tex&&tex!=bound){ if(bound) flush(); bound=tex; } const auto& c=clips.back(); k.x*=D; k.y*=D; k.w*=D; k.h*=D; k.radius*=D; k.cut*=D; k.soft*=D; if(k.mode!=kLetter) k.stroke*=D; if(k.mode==kDots) k.extra*=D; for(int i=0;i<4;i++) k.clip[i]=c[(size_t)i]*D; if(k.x>k.clip[2]+k.soft||k.y>k.clip[3]+k.soft||k.x+k.w<k.clip[0]-k.soft-std::fabs(k.skew)*k.h||k.y+k.h<k.clip[1]-k.soft) return; q.push_back(k); if(q.size()>6000) flush(); }
  bool load(int i,const char* n,int from){ FILE* f=std::fopen((dir+"/"+n).c_str(),"rb"); if(!f){ std::fprintf(stderr,"ixa: no %s\n",n); return false; } std::fseek(f,0,SEEK_END); font[i].file.resize((size_t)std::ftell(f)); std::fseek(f,0,SEEK_SET); const size_t got=std::fread(font[i].file.data(),1,font[i].file.size(),f); std::fclose(f); (void)from; if(got!=font[i].file.size()||!stbtt_InitFont(&font[i].f,font[i].file.data(),0)) return false; font[i].scale=stbtt_ScaleForPixelHeight(&font[i].f,(float)kPx); int a,d,l; stbtt_GetFontVMetrics(&font[i].f,&a,&d,&l); font[i].scale=stbtt_ScaleForMappingEmToPixels(&font[i].f,(float)kPx); font[i].up=(float)a*font[i].scale/kPx; return true; }
  void atlas(){ std::vector<uint8_t> z((size_t)kAtlas*kAtlas); letters=gpu->texture(kAtlas,kAtlas,1,z.data()); ax=ay=row=0; for(Font& f:font) f.g.clear(); }
  const Glyph* glyph(int fi,uint32_t cp){ Font& f=font[fi]; if(auto it=f.g.find(cp);it!=f.g.end()) return &it->second; const int gi=stbtt_FindGlyphIndex(&f.f,(int)cp); if(!gi){ if(fi!=3&&fi!=4&&cp>127) if(const Glyph* o=stbtt_FindGlyphIndex(&font[3].f,(int)cp)?glyph(3,cp):nullptr) return o; return nullptr; } Glyph g{}; int adv,lsb; stbtt_GetGlyphHMetrics(&f.f,gi,&adv,&lsb); g.adv=(float)adv*f.scale/kPx; int w=0,h=0,ox=0,oy=0; if(uint8_t* s=stbtt_GetGlyphSDF(&f.f,f.scale,gi,kPad,(uint8_t)kEdge,kDist,&w,&h,&ox,&oy)){ if(ax+w+1>kAtlas){ ax=0; ay+=row+1; row=0; } if(ay+h+1>kAtlas){ stbtt_FreeSDF(s,nullptr); return nullptr; } gpu->update(letters,ax,ay,w,h,s); stbtt_FreeSDF(s,nullptr); g.u0=(float)ax/kAtlas; g.v0=(float)ay/kAtlas; g.u1=(float)(ax+w)/kAtlas; g.v1=(float)(ay+h)/kAtlas; g.ox=(float)ox/kPx; g.oy=(float)oy/kPx; g.w=(float)w/kPx; g.h=(float)h/kPx; g.ink=true; ax+=w+1; row=std::max(row,h); } return &f.g.emplace(cp,g).first->second; }
  static uint32_t next(const char*& p,const char* e){ const auto c=(uint8_t)*p++; if(c<0x80) return c; int n=c>=0xF0?3:c>=0xE0?2:c>=0xC0?1:0; uint32_t v=c&(0x3F>>n); while(n--&&p<e) v=v<<6|((uint8_t)*p++&0x3F); return v; }
  float width(const char* p,const char* e,float size,int f){ float w=0; while(p<e) if(const Glyph* g=glyph(f,next(p,e))) w+=g->adv*size; return w; }
  void run(const char* p,const char* e,float x,float y,float size,int f,uint32_t c,float outline){ const float base=y+font[f].up*size; while(p<e){ const Glyph* g=glyph(f,next(p,e)); if(!g) continue; if(g->ink){ Quad k{}; k.x=x+g->ox*size; k.y=base+g->oy*size; k.w=g->w*size; k.h=g->h*size; k.u0=g->u0; k.v0=g->v0; k.u1=g->u1; k.v1=g->v1; k.c0=k.c1=c; k.mode=kLetter; k.stroke=outline; push(k); } x+=g->adv*size; } }
  const Region* find(float x,float y,int axis) const { for(auto r=last.rbegin();r!=last.rend();++r) if(x>=r->x&&y>=r->y&&x<r->x+r->w&&y<r->y+r->h){ if(r->axis==axis||(axis==0&&r->axis==3)) return &*r; if(r->axis==4) return nullptr; } return nullptr; }      // 4: a sheet that hides what is behind it
  void region(uint64_t id,float x,float y,float w,float h,int axis){ const auto& c=clips.back(); const float a=std::max(x,c[0]), b=std::max(y,c[1]), X=std::min(x+w,c[2]), Y=std::min(y+h,c[3]); if(X>a&&Y>b) now.push_back({id,a,b,X-a,Y-b,axis}); }
  void motion(){ for(auto& [id,s]:scrolls){ const float end=std::max(0.f,s.content-s.view); if(s.held) continue; if(s.to>=0){ const float t=std::min(s.to,end); s.at+=(t-s.at)*(1-std::exp(-dt*11)); s.vel=0; if(std::fabs(t-s.at)<.4f){ s.at=t; s.to=-1; } busy=true; continue; } if(std::fabs(s.vel)>4){ s.at+=s.vel*dt; s.vel*=std::exp(-dt*2.1f); busy=true; } else s.vel=0; const float over=s.at<0?s.at:s.at>end?s.at-end:0; if(over!=0){ s.vel*=std::exp(-dt*18); s.at-=over*(1-std::exp(-dt*13)); if(std::fabs(over)<.4f&&s.vel==0) s.at-=over; busy=true; } }
    const float to=down&&!drag&&hot?1.f:0.f; held+=(to-held)*(1-std::exp(-dt*(to>held?26.f:12.f))); if(std::fabs(to-held)>.004f) busy=true; else held=to; }
};
namespace {
using I=Engine::Impl; I& of(void* p){ return *(I*)p; } std::string str(const char* s,int n){ return {s,(size_t)n}; }
void aBox(void* p,float x,float y,float w,float h,float r,float cut,uint32_t c0,uint32_t c1,int dir,float stroke,float soft,float skew){ Quad k{}; k.x=x; k.y=y; k.w=w; k.h=h; k.radius=std::min(r,std::min(w,h)*.5f); k.cut=cut; k.c0=c0; k.c1=c1; k.dir=(float)dir; k.stroke=stroke; k.soft=soft; k.skew=skew; of(p).push(k); }
void aPhoto(void* p,const char* s,int n,float x,float y,float w,float h,float r,float cut,uint32_t c0,uint32_t c1,int dir,float zoom,float fx,float fy){ I& i=of(p); const auto it=i.pics.find(str(s,n)); if(it==i.pics.end()||!it->second.t) return; Pic& c=it->second; c.used=i.turn; Quad k{}; k.x=x; k.y=y; k.w=w; k.h=h; k.radius=std::min(r,std::min(w,h)*.5f); k.cut=cut; k.c0=c0; k.c1=c1; k.dir=(float)dir; k.mode=kPhoto; const float a=w/h, b=(float)c.w/(float)c.h; float uw=1,vh=1; if(a>b) vh=b/a; else uw=a/b; uw/=zoom; vh/=zoom; k.u0=(1-uw)*fx; k.v0=(1-vh)*fy; k.u1=k.u0+uw; k.v1=k.v0+vh; i.push(k,c.t); }
float aText(void* p,const char* s,int n,float x,float y,float size,int f,uint32_t c,float maxw,int align,float outline){ I& i=of(p); const char* e=s+n; float w=i.width(s,e,size,f); if(maxw>0&&w>maxw){ const float dot=i.width("...","..."+3,size,f); const char* q=s; float a=0; while(q<e){ const char* o=q; const Glyph* g=i.glyph(f,I::next(q,e)); const float b=g?g->adv*size:0; if(a+b+dot>maxw){ q=o; break; } a+=b; } while(q>s&&q[-1]==' '){ q--; } a=i.width(s,q,size,f); if(c>>24){ const float ox=x-(align==1?(a+dot)*.5f:align==2?a+dot:0); i.run(s,q,ox,y,size,f,c,outline); i.run("...","..."+3,ox+a,y,size,f,c,outline); } return a+dot; } if(c>>24) i.run(s,e,x-(align==1?w*.5f:align==2?w:0),y,size,f,c,outline); return w; }
float aPara(void* p,const char* s,int n,float x,float y,float w,float size,float line,int f,uint32_t c,int maxl,int draw){ I& i=of(p); const char* e=s+n; int l=0; while(s<e&&l<maxl){ const char* cut=nullptr; const char* q=s; float a=0; bool full=false; while(q<e&&*q!='\n'){ const char* o=q; const uint32_t cp=I::next(q,e); if(cp==' ') cut=o; const Glyph* g=i.glyph(f,cp); a+=g?g->adv*size:0; if(a>w){ full=true; if(!cut||cut<=s) cut=o; break; } } const char* to=full?cut:q; if(draw){ if(l==maxl-1&&to<e&&full){ aText(p,s,(int)(std::min(e,to+24)-s),x,y+(float)l*line,size,f,c,w-size*.2f,0,0); } else i.run(s,to,x,y+(float)l*line,size,f,c,0); } l++; s=to; while(s<e&&(*s==' '||*s=='\n')) s++; } return (float)l*line; }
void aDots(void* p,float x,float y,float w,float h,float cell,uint32_t c,int dir,float r,float cut){ Quad k{}; k.radius=r; k.cut=cut; k.x=x; k.y=y; k.w=w; k.h=h; k.mode=kDots; k.c0=k.c1=c; k.dir=(float)dir; k.extra=cell; of(p).push(k); }
void aRing(void* p,float x,float y,float r,float t,float part,uint32_t on,uint32_t off){ Quad k{}; k.x=x-r; k.y=y-r; k.w=k.h=2*r; k.stroke=t; k.mode=kRing; k.c0=on; k.c1=off; k.extra=part; of(p).push(k); }
void aClip(void* p,float x,float y,float w,float h){ I& i=of(p); auto c=i.clips.back(); i.clips.push_back({std::max(c[0],x),std::max(c[1],y),std::min(c[2],x+w),std::min(c[3],y+h)}); } void aUnclip(void* p){ of(p).clips.pop_back(); }
float aScroll(void* p,uint64_t id,float x,float y,float w,float h,float content,int axis){ I& i=of(p); Scroll& s=i.scrolls[id]; s.content=content; s.view=axis==1?h:w; if(content>s.view+.5f||axis==1) i.region(id,x,y,w,h,axis); if(!s.held&&s.at>std::max(0.f,content-s.view)+400) s.at=std::max(0.f,content-s.view); return s.at; }
void aScrollto(void* p,uint64_t id,float at){ Scroll& s=of(p).scrolls[id]; if(at<0){ s.at=-at-1; s.vel=0; s.to=-1; } else s.to=at; of(p).busy=true; }
int aHit(void* p,uint64_t id,float x,float y,float w,float h){ I& i=of(p); i.region(id,x,y,w,h,id==0?4:0); if(i.clicked==id&&id){ i.clicked=0; i.busy=true; return 1; } return 0; }
float aPress(void* p,uint64_t id){ I& i=of(p); return i.hot==id?i.held:0; }
int aGrab(void* p,uint64_t id,float x,float y,float w,float h,float* px,float* py){ I& i=of(p); i.region(id,x,y,w,h,3); *px=i.px; *py=i.py; if(i.grabbed==id) return i.down?1:(i.grabbed=0,2); return 0; }
float aSpring(void* p,uint64_t id,float to,float speed){ I& i=of(p); auto [it,fresh]=i.springs.try_emplace(id); Spring& s=it->second; if(fresh){ s.v=to; return to; } const float k=speed*speed, dt=std::min(i.dt,.032f); for(int n=0;n<2;n++){ s.s+=(-k*(s.v-to)-1.72f*speed*s.s)*dt*.5f; s.v+=s.s*dt*.5f; } if(std::fabs(s.v-to)<.0015f*std::max(1.f,std::fabs(to))&&std::fabs(s.s)<.02f*std::max(1.f,std::fabs(to))){ s.v=to; s.s=0; } else i.busy=true; return s.v; }
void aJump(void* p,uint64_t id,float v){ of(p).springs[id]={v,0}; } void aMoving(void* p){ of(p).busy=true; }
int aHas(void* p,const char* s,int n){ I& i=of(p); const auto it=i.pics.find(str(s,n)); if(it==i.pics.end()) return 0; it->second.used=i.turn; return it->second.t?1:0; }
void aForget(void* p,const char* s,int n){ I& i=of(p); if(const auto it=i.pics.find(str(s,n));it!=i.pics.end()){ if(it->second.t){ i.flush(); if(i.bound==it->second.t) i.bound=0; i.gpu->drop(it->second.t); } i.pics.erase(it); } }
void aFog(void* p,const char* a,int n,const char* b,int m,int radius){ I& i=of(p); const auto it=i.pics.find(str(a,n)); if(it==i.pics.end()||it->second.px.empty()) return; const Pic& s=it->second; const auto o=blur(s.px.data(),s.w,s.h,radius*s.w/100); const int w=s.w,h=s.h; aForget(p,b,m); Pic& d=i.pics[str(b,m)]; d.w=w; d.h=h; d.used=i.turn; d.t=i.gpu->texture(w,h,4,o.data()); }
int aPalette(void* p,const char* s,int n,uint32_t* out,int count){ I& i=of(p); const auto it=i.pics.find(str(s,n)); if(it==i.pics.end()||it->second.px.empty()) return 0; const auto t=tones(it->second.px.data(),it->second.w,it->second.h,count); for(size_t k=0;k<t.size();k++) out[k]=t[k].rgb; return (int)t.size(); }
void aParse(void*,const char* f,int n,char* series,char* title,int room,int* season,float* ep){ const Name r=read({f,(size_t)n}); std::snprintf(series,(size_t)room,"%s",r.series.c_str()); std::snprintf(title,(size_t)room,"%s",r.title.c_str()); *season=r.season; *ep=r.episode; }
void aCall(void* p,int op,float a,float b,const char* s,int n){ of(p).os.call(op,a,b,{s,(size_t)n}); }
void aClear(void* p,uint32_t c){ I& i=of(p); for(int k=0;k<4;k++) i.ink[k]=(float)(c>>(8*k)&255)/255.f; }
}
Engine::Engine(std::unique_ptr<Backend> b,std::string a,std::string d,Platform p):i(std::make_unique<Impl>()){ i->gpu=std::move(b); i->dir=std::move(a); i->data=std::move(d); i->os=std::move(p); const char* n[]={"outfit400.ttf","outfit600.ttf","outfit800.ttf","dela.ttf","icons.ttf"}; for(int k=0;k<5;k++) i->load(k,n[k],0); i->atlas(); i->clips.push_back({0,0,1e6f,1e6f});
  i->api={i.get(),aBox,aPhoto,aText,aPara,aDots,aRing,aClip,aUnclip,aScroll,aScrollto,aHit,aPress,aGrab,aSpring,aJump,aMoving,aHas,aForget,aFog,aPalette,aParse,aCall,aClear}; }
Engine::~Engine()=default;
bool Engine::start(void* lib){ const auto s=(int(*)(const Api*,const char*,int))dlsym(lib,"ixa_start"); i->cFrame=(decltype(i->cFrame))dlsym(lib,"ixa_frame"); i->cEvent=(decltype(i->cEvent))dlsym(lib,"ixa_event"); i->cBack=(decltype(i->cBack))dlsym(lib,"ixa_back"); if(!s||!i->cFrame||!i->cEvent||!i->cBack) return false; return s(&i->api,i->data.c_str(),(int)i->data.size())==1; }
void Engine::lost(std::unique_ptr<Backend> b){ i->gpu=std::move(b); i->bound=0; i->q.clear(); i->pics.clear(); i->atlas(); event(1,0,0,"gpu"); }
bool Engine::back(){ return i->cBack&&i->cBack()!=0; }
void Engine::event(int t,double a,double b,std::string_view s){ if(i->cEvent) i->cEvent(t,a,b,s.data(),(int)s.size()); i->busy=true; }
void Engine::photo(std::string_view key,int w,int h,const uint8_t* px){ const std::string k(key); aForget(i.get(),k.data(),(int)k.size()); Pic& p=i->pics[k]; p.w=w; p.h=h; p.used=i->turn; p.t=i->gpu->texture(w,h,4,px); if(k.starts_with("fondo")) p.px.assign(px,px+(size_t)w*h*4); i->busy=true; event(2,w,h,key); }
void Engine::touch(int ph,float x,float y){ Impl& s=*i; x/=s.D; y/=s.D; if(ph==0){ s.down=true; s.drag=false; s.x0=s.px=s.lx=x; s.y0=s.py=s.ly=y; s.vx=s.vy=0; s.mover=s.grabbed=0; const Region* r=s.find(x,y,0); s.hot=r?r->id:0; if(r&&r->axis==3){ s.grabbed=r->id; s.hot=0; } bool stop=false; for(int a:{1,2}) if(const Region* m=s.find(x,y,a)){ Scroll& c=s.scrolls[m->id]; if(std::fabs(c.vel)>60) stop=true; c.vel=0; c.to=-1; } if(stop) s.hot=0; }
  else if(ph==1&&s.down){ const float dx=x-s.px, dy=y-s.py; s.px=x; s.py=y; if(!s.drag&&!s.grabbed&&std::hypot(x-s.x0,y-s.y0)>9){ s.drag=true; const int a=std::fabs(x-s.x0)>std::fabs(y-s.y0)?2:1; const Region* m=s.find(s.x0,s.y0,a); s.mover=m?m->id:0; s.moverAxis=a; if(m) s.scrolls[m->id].held=true; } if(s.drag&&s.mover){ Scroll& c=s.scrolls[s.mover]; const float d=s.moverAxis==1?dy:dx, end=std::max(0.f,c.content-c.view); c.at-=d*(c.at<0||c.at>end?.42f:1.f); } }
  else if(ph==2&&s.down){ s.px=x; s.py=y; s.down=false; if(s.mover){ Scroll& c=s.scrolls[s.mover]; c.held=false; c.vel=-(s.moverAxis==1?s.vy:s.vx); c.vel=std::clamp(c.vel,-7000.f,7000.f); } else if(!s.drag&&s.hot) s.clicked=s.hot; else if(s.drag&&!s.grabbed) event(3,x-s.x0,y-s.y0,"arrastre"); s.mover=0; } else if(ph==3){ s.down=false; if(s.mover) s.scrolls[s.mover].held=false; s.mover=s.hot=s.grabbed=0; } s.busy=true; }
bool Engine::frame(float w,float h,float density,float dt,const float in[4]){ Impl& s=*i; s.D=density; s.W=w/density; s.H=h/density; s.dt=std::min(dt,.05f); s.busy=false; s.turn++; s.clips.assign(1,{0,0,s.W,s.H}); if(s.down){ const float k=1-std::exp(-dt*28); if(dt>0){ s.vx+=((s.px-s.lx)/dt-s.vx)*k*1.6f; s.vy+=((s.py-s.ly)/dt-s.vy)*k*1.6f; } s.lx=s.px; s.ly=s.py; s.busy=true; } s.motion(); s.last.swap(s.now); s.now.clear(); s.bound=0;
  s.gpu->begin((int)w,(int)h,s.ink); const float inset[4]={in[0]/density,in[1]/density,in[2]/density,in[3]/density}; if(s.cFrame) s.cFrame(s.W,s.H,s.dt,inset); s.flush(); s.gpu->end(); const uint64_t miss=s.clicked; if(miss){ s.clicked=0; } s.last=s.now;
  if(s.turn%600==0) for(auto it=s.pics.begin();it!=s.pics.end();) if(it->second.px.empty()&&s.turn-it->second.used>1800){ s.gpu->drop(it->second.t); it=s.pics.erase(it); } else ++it;
  return s.busy; }
}
