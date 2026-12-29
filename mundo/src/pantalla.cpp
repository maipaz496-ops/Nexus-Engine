#include "pantalla.h"
#include "ink.h"
#include <algorithm>
#include <cmath>
#include <ranges>
namespace mundo {
using namespace royale;
namespace { constexpr Vec3 kCream{1.f,.90f,.70f}, kInk{.02f,.03f,.07f}, kSky{.12f,.75f,.95f};
uint32_t next(std::string_view& s){ const auto b=[&](size_t i){ return i<s.size()?(uint32_t)(uint8_t)s[i]:0u; }; uint32_t c=b(0); size_t n=1; if((c&0xe0)==0xc0){ c=(c&31)<<6|(b(1)&63); n=2; } else if((c&0xf0)==0xe0){ c='?'; n=3; } s.remove_prefix(std::min(n,s.size())); return c; }
const Glyph* glyph(uint32_t c){ const auto i=std::ranges::lower_bound(kGlyphs,c,{},&Glyph::code); if(i!=std::end(kGlyphs)&&i->code==c) return i; const auto j=std::ranges::find(kGlyphs,c,&Glyph::code); return j!=std::end(kGlyphs)?j:nullptr; } }
const char* landName(Land l){ static const char* n[]={"Prados de Alba","Sakurami","Skaldheim","Kuntur","Qamar","Yaxkin","Nemora","Corven","Tierras de Brasa","Marismas de Bruma","Zuberi"}; return n[std::min<int>(l,10)]; }
const char* landWords(Land l){ static const char* n[]={"Donde todo empieza","Bajo los cerezos","Nieve y auroras","Cumbres del cóndor","Arena y estrellas","La selva que recuerda","Árboles más viejos que el tiempo","El reino de las torres","Ceniza y fuego","Faroles en la niebla","El sol sobre los baobabs"}; return n[std::min<int>(l,10)]; }
bool Pantalla::create(Renderer& r,const World& w,const std::string& dir,std::string& err){ world_=&w; l_.picture=r.textures().load(dir+"/mundo/mapa.jpg",TextureUsage::BaseColor,&err); if(!l_.picture.valid()) return false; l_.atlas=r.textures().load(dir+"/royale/textures/ui.png",TextureUsage::Data,&err); return l_.atlas.valid(); }
void Pantalla::resize(float w,float h,float inset){ w_=w-2*inset; h_=h; inset_=inset; u_=std::min(w_,h_)/720.f; }
void Pantalla::push(float x,float y,float w,float h,const float (&uv)[4],Vec3 c,float a,const float (&s)[4]){ if(a<=0||l_.quads.size()>=UiLayer::kMaxQuads) return; UiQuad q; q.rect[0]=x+inset_; q.rect[1]=y; q.rect[2]=w; q.rect[3]=h; std::copy_n(uv,4,q.uv); q.color[0]=c.x; q.color[1]=c.y; q.color[2]=c.z; q.color[3]=a; std::copy_n(s,4,q.shape); l_.quads.push_back(q); }
void Pantalla::box(float x,float y,float w,float h,Vec3 c,float a,float r,float b){ push(x,y,w,h,{0,0,0,0},c,a,{0,r,b,0}); } void Pantalla::ring(float x,float y,float r,float in,Vec3 c,float a){ push(x-r,y-r,2*r,2*r,{0,0,0,0},c,a,{2,in,0,1}); }
void Pantalla::icon(int k,float x,float y,float s,Vec3 c,float a){ const float* p=kIcons[k]; push(x-s*.5f,y-s*.5f,s,s,{p[0]/kAtlasW,p[1]/kAtlasH,(p[0]+kIconPx)/kAtlasW,(p[1]+kIconPx)/kAtlasH},c,a,{1,0,0,0}); }
void Pantalla::picture(float x,float y,float w,float h,float u,float v,float uw,float vh,float a,float r){ push(x,y,w,h,{u,v,u+uw,v+vh},{1,1,1},a,{3,r,0,0}); }
float Pantalla::width(std::string_view s,float size)const{ const float k=size/kGlyphPx; float w=0; while(!s.empty()){ const uint32_t c=next(s); const Glyph* g=c==' '?nullptr:glyph(c); w+=(g?g->advance:kSpace)*k; } return w; }
void Pantalla::text(std::string_view s,float x,float y,float size,Vec3 c,float a,float al){ const float k=size/kGlyphPx; x-=width(s,size)*al; while(!s.empty()){ const uint32_t u=next(s); const Glyph* g=u==' '?nullptr:glyph(u); if(g){ for(int p=0;p<2;p++) push(x-2*k+(p?0:1.5f*u_),y-kGlyphBase*k+(p?0:1.5f*u_),g->w*k,kGlyphH*k,{g->x/kAtlasW,g->y/kAtlasH,(g->x+g->w)/kAtlasW,(g->y+kGlyphH)/kAtlasH},p?c:Vec3{0,0,0},p?a:a*.55f,{1,0,0,0}); } x+=(g?g->advance:kSpace)*k; } }
void Pantalla::chart(float& x,float& y,float& w,float& h)const{ h=h_*.94f; w=h*43.f/63.f; x=w_*.5f-w*.5f; y=h_*.03f; }
void Pantalla::touch(int f,int phase,float x,float y){
  const float jx=w_-120*u_, jy=h_-150*u_; if(phase==0){
    if(open_){ float X,Y,W,H; chart(X,Y,W,H); int best=-1; float d=30*u_; if(x>=X&&x<=X+W&&y>=Y&&y<=Y+H) for(size_t i=0;i<world_->places().size();i++){ const Place& p=world_->places()[i]; if(p.kind!=2&&p.kind!=0) continue; const auto m=world_->map(p.x,p.z); const float q=std::hypot(X+m.x*W-x,Y+m.y*H-y); if(q<d){ d=q; best=(int)i; } } if(best>=0) chosen_=best; open_=false; return; }
    if(std::hypot(x-105*u_,y-105*u_)<92*u_){ open_=true; stick_=look_=-1; sx_=sy_=0; return; } if(std::hypot(x-jx,y-jy)<78*u_){ jump_=true; jumpF_=f; if(look_<0){ look_=f; lx_=x; ly_=y; } return; }
    if(x<w_*.42f){ if(stick_<0){ stick_=f; bx_=std::max(x,120*u_); by_=std::min(y,h_-120*u_); sx_=sy_=0; } } else if(look_<0){ look_=f; lx_=x; ly_=y; } return; }
  if(f==stick_){ const float R=92*u_; float dx=(x-bx_)/R, dy=(by_-y)/R; const float l=std::hypot(dx,dy); run_=l>1.04f; if(l>1){ dx/=l; dy/=l; } sx_=dx; sy_=dy; if(phase==2){ stick_=-1; sx_=sy_=0; run_=false; } } if(f==look_){ if(phase==1){ dx_+=x-lx_; dy_+=ly_-y; lx_=x; ly_=y; } else look_=-1; } if(phase==2&&f==jumpF_) jumpF_=-1; }
void Pantalla::press(const std::string& n){ if(n=="map") open_=!open_; else if(n=="jump") jump_=true; else if(n.rfind("portal",0)==0) chosen_=std::atoi(n.c_str()+6); }
void Pantalla::take(royale::Input& in){ if(stick_>=0){ in.moveX=sx_; in.moveY=sy_; in.sprint=run_; } in.lookX+=dx_*.0042f/u_; in.lookY+=dy_*.0036f/u_; dx_=dy_=0; in.jump|=jump_; jump_=false; }
void Pantalla::draw(const Seen& s){
  l_.quads.clear(); const float u=u_; const auto me=world_->map(s.at.x,s.at.z); const auto arrow=[&](float x,float y,float r){ ring(x,y,r,0,kInk,.85f); ring(x,y,r*.74f,0,kCream,1); const float a=-s.yaw; for(int i=1;i<5;i++) ring(x+std::sin(a)*r*.42f*(float)i,y-std::cos(a)*r*.42f*(float)i,r*(.42f-.07f*(float)i),0,kCream,.95f); };
  if(open_){ box(-inset_,0,w_+2*inset_,h_,kInk,.72f); float x,y,w,h; chart(x,y,w,h); picture(x,y,w,h,0,0,1,1,1,14*u); box(x-4*u,y-4*u,w+8*u,h+8*u,kCream,.9f,16*u,3*u); for(const Place& p:world_->places()) if(p.kind==0){ const auto m=world_->map(p.x,p.z); ring(x+m.x*w,y+m.y*h,9*u,6*u,kCream,1); } arrow(x+me.x*w,y+me.y*h,9*u); const float tx=x+w+(w_-x-w)*.5f; text("MAPA",tx,h_*.30f,44*u,kCream,1,.5f); text("Tocá un portal",tx,h_*.40f,25*u,kWhite,.95f,.5f); text("celeste o una",tx,h_*.445f,25*u,kWhite,.95f,.5f); text("ciudad para viajar",tx,h_*.49f,25*u,kWhite,.95f,.5f); text("Tocá afuera",tx,h_*.62f,22*u,kWhite,.7f,.5f); text("para cerrar",tx,h_*.66f,22*u,kWhite,.7f,.5f); }
  else {
    const float M=172*u, X=20*u, Y=20*u, span=.10f; const float uw=span, vh=span*43.f/63.f, U=std::clamp(me.x-uw*.5f,0.f,1-uw), V=std::clamp(me.y-vh*.5f,0.f,1-vh); picture(X,Y,M,M,U,V,uw,vh,.96f,M*.5f); ring(X+M*.5f,Y+M*.5f,M*.5f+3*u,M*.5f-1*u,kCream,.95f); arrow(X+(me.x-U)/uw*M,Y+(me.y-V)/vh*M,7*u); text("N",X+M*.5f,Y+20*u,20*u,kWhite,1,.5f);
    const float bx=stick_>=0?bx_:185*u, by=stick_>=0?by_:h_-185*u, a=stick_>=0?.75f:.38f; ring(bx,by,92*u,88*u,kWhite,a); ring(bx+sx_*70*u,by-sy_*70*u,38*u,0,kWhite,a*.7f); if(run_) ring(bx,by,104*u,99*u,kCream,.9f);
    const float jx=w_-120*u, jy=h_-150*u; ring(jx,jy,62*u,0,kInk,.38f); ring(jx,jy,62*u,58*u,jumpF_>=0?kCream:kWhite,.8f); icon((int)Icon::Jump,jx,jy,58*u,kWhite,.95f);
    if(!s.note.empty()) text(s.note,w_-20*u,30*u,19*u,kWhite,.75f,1); if(!s.place.empty()) text(s.place,X+M+22*u,46*u,26*u,kWhite,.95f);
    if(s.age<5){ const float k=std::min({1.f,s.age*1.6f,(5-s.age)*1.2f}); text(landName(s.land),w_*.5f,h_*.24f,64*u,kCream,k,.5f); const float w=width(landName(s.land),64*u); box(w_*.5f-w*.5f,h_*.24f+14*u,w,2*u,kCream,k*.8f); text(landWords(s.land),w_*.5f,h_*.24f+48*u,27*u,kWhite,k,.5f); } }
  if(s.dark>0) box(-inset_-2,-2,w_+2*inset_+4,h_+4,kInk,s.dark); }
}
