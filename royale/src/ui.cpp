#include "ui.h"
#include <algorithm>
#include <cmath>
#include <ranges>
namespace royale {
#include "atlas.inc"
namespace {
constexpr Vec3 kWhite{.92f,.95f,1.f}, kCyan{.05f,.80f,.95f}, kAmber{1.f,.55f,.08f}, kRed{.95f,.10f,.08f}, kDark{.010f,.014f,.024f};
uint32_t next(std::string_view& s){ const auto b=[&](size_t i){ return i<s.size()?(uint32_t)(uint8_t)s[i]:0u; }; uint32_t c=b(0); size_t n=1; if((c&0xe0)==0xc0){ c=(c&31)<<6|(b(1)&63); n=2; } else if((c&0xf0)==0xe0){ c='?'; n=3; } else if((c&0xf8)==0xf0){ c='?'; n=4; } s.remove_prefix(std::min(n,s.size())); return c; }
const Glyph* glyph(uint32_t c){ const auto i=std::ranges::lower_bound(kGlyphs,c,{},&Glyph::code); if(i!=std::end(kGlyphs)&&i->code==c) return i; const auto j=std::ranges::find(kGlyphs,c,&Glyph::code); return j!=std::end(kGlyphs)?j:nullptr; }
constexpr int kIconOf[]={(int)Icon::Jump,(int)Icon::Crouch,(int)Icon::Prone,(int)Icon::Again};
}
bool Ui::create(Renderer& r,const std::string& assets,std::string& err){ l_.atlas=r.textures().load(assets+"/royale/textures/ui.png",TextureUsage::Data,&err); return l_.atlas.valid(); }
void Ui::resize(float w,float h){ w_=w; h_=h; u_=std::min(w,h)/720.f; homeX_=190*u_; homeY_=h-190*u_; b_[kJump]={w-120*u_,h-250*u_,56*u_}; b_[kCrouch]={w-150*u_,h-108*u_,50*u_}; b_[kProne]={w-282*u_,h-84*u_,44*u_}; b_[kAgain]={w-56*u_,56*u_,32*u_}; if(stick_<0){ baseX_=homeX_; baseY_=homeY_; } }
void Ui::touch(int f,int phase,float x,float y){
  if(phase==0){ if(!controls) return; for(int i=0;i<kButtons;i++) if(std::hypot(x-b_[(size_t)i].x,y-b_[(size_t)i].y)<b_[(size_t)i].r*1.25f){ b_[(size_t)i].down=b_[(size_t)i].hit=true; held_[(size_t)i]=f; if(i!=kAgain&&look_<0){ look_=f; lastX_=x; lastY_=y; } return; }      // the thumb that jumps can also look
    if(x<w_*.42f){ if(stick_<0){ stick_=f; baseX_=std::max(x,120*u_); baseY_=std::min(y,h_-120*u_); stickX_=stickY_=0; } } else if(look_<0){ look_=f; lastX_=x; lastY_=y; } return; }
  if(f==stick_){ const float R=92*u_; float dx=(x-baseX_)/R, dy=(baseY_-y)/R; const float l=std::hypot(dx,dy); sprint_=l>1.f&&dy>.55f*l; if(l>1){ dx/=l; dy/=l; } stickX_=dx; stickY_=dy; if(phase==2){ stick_=-1; stickX_=stickY_=0; sprint_=false; baseX_=homeX_; baseY_=homeY_; } }
  if(f==look_){ if(phase==1){ lookX_+=x-lastX_; lookY_+=lastY_-y; lastX_=x; lastY_=y; } else look_=-1; }
  if(phase==2) for(size_t i=0;i<kButtons;i++) if(held_[i]==f){ held_[i]=-1; b_[i].down=false; } }
void Ui::take(Input& in){
  if(stick_>=0){ in.moveX=stickX_; in.moveY=stickY_; in.sprint=sprint_; } const float k=.0040f/u_*sensitivity; in.lookX+=lookX_*k; in.lookY+=lookY_*k; lookX_=lookY_=0; const auto hit=[&](int i){ const bool h=b_[(size_t)i].hit; b_[(size_t)i].hit=false; return h; };
  if(hit(kJump)) in.jump=true; if(hit(kAgain)) in.restart=true; if(hit(kCrouch)) in.stance=1; if(hit(kProne)) in.stance=2; }
void Ui::push(const float (&rect)[4],const float (&uv)[4],Vec3 c,float a,const float (&shape)[4]){ if(l_.quads.size()>=UiLayer::kMaxQuads||a<=0) return; UiQuad q; std::copy_n(rect,4,q.rect); std::copy_n(uv,4,q.uv); q.color[0]=c.x; q.color[1]=c.y; q.color[2]=c.z; q.color[3]=a; std::copy_n(shape,4,q.shape); l_.quads.push_back(q); }
void Ui::box(float x,float y,float w,float h,Vec3 c,float a,float r,float border){ push({x,y,w,h},{0,0,0,0},c,a,{0,r,border,0}); }
void Ui::ring(float x,float y,float r,float inner,Vec3 c,float a,float from,float to){ push({x-r,y-r,2*r,2*r},{0,0,0,0},c,a,{2,inner,from,to}); }
void Ui::icon(int k,float x,float y,float s,Vec3 c,float a){ const float* p=kIcons[k]; push({x-s*.5f,y-s*.5f,s,s},{p[0]/kAtlasW,p[1]/kAtlasH,(p[0]+kIconPx)/kAtlasW,(p[1]+kIconPx)/kAtlasH},c,a,{1,0,0,0}); }
float Ui::textWidth(std::string_view s,float size)const{ const float k=size/kGlyphPx; float w=0; while(!s.empty()){ const uint32_t c=next(s); const Glyph* g=c==' '?nullptr:glyph(c); w+=(g?g->advance:kSpace)*k; } return w; }
void Ui::text(std::string_view s,float x,float y,float size,Vec3 c,float a,float align){ const float k=size/kGlyphPx; x-=textWidth(s,size)*align; while(!s.empty()){ const uint32_t u=next(s); const Glyph* g=u==' '?nullptr:glyph(u); if(g) push({x-2*k,y-kGlyphBase*k,g->w*k,kGlyphH*k},{g->x/kAtlasW,g->y/kAtlasH,(g->x+g->w)/kAtlasW,(g->y+kGlyphH)/kAtlasH},c,a,{1,0,0,0}); x+=(g?g->advance:kSpace)*k; } }
void Ui::draw(const Hud& h){
  l_.quads.clear(); const float u=u_;
  // ---- lines from the rules
  std::string_view t=h.text; float y=h_*.24f; while(!t.empty()){ const size_t e=t.find('\n'); const std::string_view line=t.substr(0,e); t.remove_prefix(e==t.npos?t.size():e+1); const size_t k=line.find('|'); if(k==line.npos) continue; const std::string_view kind=line.substr(0,k), s=line.substr(k+1);
    if(kind=="goal"){ const float w=textWidth(s,27*u); box(w_*.5f-w*.5f-22*u,18*u,w+44*u,46*u,kDark,.62f,10*u); box(w_*.5f-w*.5f-22*u,58*u,w+44*u,3*u,kCyan,.9f); text(s,w_*.5f,50*u,27*u,kWhite,1,.5f); }
    else if(kind=="big"){ text(s,w_*.5f+2*u,h_*.45f+3*u,84*u,kDark,.8f,.5f); text(s,w_*.5f,h_*.45f,84*u,kRed,1,.5f); } else { text(s,w_*.5f+1.5f*u,y+2*u,34*u,kDark,.85f,.5f); text(s,w_*.5f,y,34*u,kAmber,1,.5f); y+=42*u; } }
  if(h.mark){ const float x=std::clamp(h.markX,60*u,w_-60*u), v=std::clamp(h.markY,110*u,h_-150*u); icon((int)Icon::Mark,x,v-26*u,54*u,kDark,.7f); icon((int)Icon::Mark,x,v-27*u,46*u,kCyan,1); char m[16]; std::snprintf(m,sizeof m,"%.0f m",h.markDist); text(m,x+1.5f*u,v+22*u,22*u,kDark,.8f,.5f); text(m,x,v+21*u,22*u,kWhite,1,.5f); }
  // ---- health and breath, bottom centre
  { const float W=330*u, x=w_*.5f-W*.5f, v=h_-58*u, k=std::clamp(h.health/100.f,0.f,1.f); box(x-34*u,v-11*u,W+48*u,52*u,kDark,.55f,10*u); icon((int)Icon::Heart,x-14*u,v+5*u,24*u,k<.3f?kRed:kWhite,1); box(x+8*u,v-3*u,W-8*u,16*u,kWhite,.14f,4*u); box(x+8*u,v-3*u,(W-8*u)*k,16*u,k<.3f?kRed:kWhite,.95f,4*u); icon((int)Icon::Bolt,x-14*u,v+27*u,20*u,h.stamina<.33f?kAmber:kCyan,1); box(x+8*u,v+23*u,W-8*u,8*u,kWhite,.14f,3*u); box(x+8*u,v+23*u,(W-8*u)*std::clamp(h.stamina,0.f,1.f),8*u,h.stamina<.33f?kAmber:kCyan,.95f,3*u); }
  if(controls){ const float R=108*u; ring(baseX_,baseY_,R,0,kDark,stick_>=0?.34f:.24f); ring(baseX_,baseY_,R,R-3*u,sprint_?kCyan:kWhite,stick_>=0?.75f:.4f); const float kx=baseX_+stickX_*(R-26*u), ky=baseY_-stickY_*(R-26*u); ring(kx,ky,44*u,0,kWhite,stick_>=0?.62f:.36f); if(sprint_){ icon((int)Icon::Run,baseX_,baseY_-R-34*u,46*u,kCyan,1); }
    for(int i=0;i<kButtons;i++){ const Button& b=b_[(size_t)i]; const bool on=(i==kCrouch&&h.stance==Stance::Crouch)||(i==kProne&&h.stance==Stance::Prone); ring(b.x,b.y,b.r,0,on?kCyan:kDark,b.down?.72f:on?.50f:.42f); ring(b.x,b.y,b.r,b.r-2.5f*u,kWhite,.55f); icon(on?(int)Icon::Stand:kIconOf[i],b.x,b.y,b.r*1.3f,kWhite,1); } }
  if(!h.stats.empty()) text(h.stats,16*u,30*u,20*u,kWhite,.75f); }
}
