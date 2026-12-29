#include "world.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <fstream>
namespace mundo {
namespace { float corner(int x,int z,int s){ uint32_t h=(uint32_t)x*374761393u+(uint32_t)z*668265263u+(uint32_t)s*2147483647u; h=(h^(h>>13))*1274126177u; return (float)((h^(h>>16))&0xFFFFu)/32767.5f-1.f; } }
float noise(float x,float z,int s){ const int i=(int)std::floor(x), j=(int)std::floor(z); float u=x-(float)i, v=z-(float)j; u=u*u*(3-2*u); v=v*v*(3-2*v); return std::lerp(std::lerp(corner(i,j,s),corner(i+1,j,s),u),std::lerp(corner(i,j+1,s),corner(i+1,j+1,s),u),v); }
float fbm(float x,float z,int n,int s){ float a=.5f, v=0; for(int i=0;i<n;i++){ v+=a*noise(x,z,s+i); x*=2.03f; z*=2.03f; a*=.5f; } return v; }
bool World::load(const std::string& file,std::string& err){
  std::ifstream f(file,std::ios::binary); std::vector<char> b((std::istreambuf_iterator<char>(f)),{}); size_t k=0; const auto take=[&](void* to,size_t n){ if(k+n>b.size()) return false; std::memcpy(to,b.data()+k,n); k+=n; return true; };
  char id[4]; uint32_t v=0, w=0, h=0, lines=0, places=0; if(!take(id,4)||std::memcmp(id,"NXW1",4)||!take(&v,4)||!take(&w,4)||!take(&h,4)||!take(&c_,4)||!take(&lines,4)||!take(&places,4)||w>8192||h>8192||lines>1000000||places>10000){ err="cannot read the world: "+file; return false; }
  w_=(int)w; hgt_=(int)h; const size_t n=(size_t)w*h; std::vector<uint16_t> q(n); h_.resize(n); water_.resize(n); land_.resize(n); if(!take(q.data(),n*2)) return false; for(size_t i=0;i<n;i++) h_[i]=(float)q[i]/16.f-500.f; if(!take(q.data(),n*2)) return false; for(size_t i=0;i<n;i++) water_[i]=q[i]?(float)q[i]/16.f-500.f:kNone; if(!take(land_.data(),n)) return false;
  lines_.resize(lines); if(!take(lines_.data(),lines*sizeof(Line))) return false; for(uint32_t i=0;i<places;i++){ int kind; float p[2]; char s[48]; if(!take(&kind,4)||!take(p,8)||!take(s,48)) return false; places_.push_back({kind,p[0],p[1],std::string(s,strnlen(s,48))}); }
  if(!places_.empty()){ ox_=places_[0].x; oz_=places_[0].z; } for(Place& p:places_){ p.x-=ox_; p.z-=oz_; }
  gw_=(int)std::ceil((float)w_*c_/kGrid); gh_=(int)std::ceil((float)hgt_*c_/kGrid); std::vector<std::vector<uint32_t>> g((size_t)gw_*(size_t)gh_); for(uint32_t i=0;i<lines;i++){ const Line& l=lines_[i]; const float r=l.half+kReach; for(int y=std::max(0,(int)((std::min(l.az,l.bz)-r)/kGrid));y<=std::min(gh_-1,(int)((std::max(l.az,l.bz)+r)/kGrid));y++) for(int x=std::max(0,(int)((std::min(l.ax,l.bx)-r)/kGrid));x<=std::min(gw_-1,(int)((std::max(l.ax,l.bx)+r)/kGrid));x++) g[(size_t)y*(size_t)gw_+(size_t)x].push_back(i); }
  for(const auto& q2:g){ first_.push_back((uint32_t)list_.size()); list_.insert(list_.end(),q2.begin(),q2.end()); } first_.push_back((uint32_t)list_.size()); return true; }
Land World::land(float x,float z)const{ const int i=std::clamp((int)((x+ox_)/c_+.5f*noise(x*.013f,z*.013f,71)*3),0,w_-1), j=std::clamp((int)((z+oz_)/c_+.5f*noise(x*.013f,z*.013f,72)*3),0,hgt_-1); return (Land)land_[(size_t)j*(size_t)w_+(size_t)i]; }
float World::coarse(float x,float z)const{      // B-spline: round shapes, no trace of the grid
  const float u=(x+ox_)/c_-.5f, v=(z+oz_)/c_-.5f; const int i=(int)std::floor(u), j=(int)std::floor(v); const float a=u-(float)i, b=v-(float)j; const auto w=[](float t,float* o){ const float s=1-t; o[0]=s*s*s/6; o[1]=(3*t*t*t-6*t*t+4)/6; o[2]=(3*s*s*s-6*s*s+4)/6; o[3]=t*t*t/6; }; float wx[4], wz[4]; w(a,wx); w(b,wz); float h=0; for(int m=0;m<4;m++) for(int n=0;n<4;n++) h+=wz[m]*wx[n]*cell(i-1+n,j-1+m); return h; }
World::Spot World::at(float x,float z)const{
  Spot s; const float X=x+ox_, Z=z+oz_; const float h0=coarse(x,z), dx=coarse(x+18,z)-coarse(x-18,z), dz=coarse(x,z+18)-coarse(x,z-18), steep=std::min(1.2f,std::hypot(dx,dz)/36.f); const int i=std::clamp((int)(X/c_),0,w_-1), j=std::clamp((int)(Z/c_),0,hgt_-1); s.water=water_[(size_t)j*(size_t)w_+(size_t)i];
  const float edge=s.water>kNone+1?smooth(-1.f,5.f,h0-s.water):1.f; float h=h0+edge*((1.f+13.f*steep)*fbm(x*.021f,z*.021f,4,1)+(.9f+2.2f*steep)*fbm(x*.085f,z*.085f,2,7)); if(steep>.42f) h+=6.f*smooth(.42f,.9f,steep)*(1-std::fabs(fbm(x*.011f,z*.011f,3,5))*2.6f);
  for(const Pad& p:pads_){ const float d=std::hypot(x-p.x,z-p.z); if(d<p.r+p.soft) h=std::lerp(p.y,h,smooth(p.r,p.r+p.soft,d)); }
  const int gx=(int)(X/kGrid), gz=(int)(Z/kGrid); if(gx>=0&&gz>=0&&gx<gw_&&gz<gh_){ const size_t g=(size_t)gz*(size_t)gw_+(size_t)gx; float rd=1e9f, rh=0, wl=0, bed=0, ry=0, rk=0, rr=1e9f; for(uint32_t q=first_[g];q<first_[g+1];q++){ const Line& l=lines_[list_[q]]; const float ex=l.bx-l.ax, ez=l.bz-l.az, len=ex*ex+ez*ez, t=len>0?std::clamp(((X-l.ax)*ex+(Z-l.az)*ez)/len,0.f,1.f):0.f, d=std::hypot(X-l.ax-ex*t,Z-l.az-ez*t); if(l.kind<.5f){ if(d-l.half<rd-rh){ rd=d; rh=l.half; bed=std::lerp(l.ay,l.by,t); } } else if(d-l.half<rr){ rr=d-l.half; ry=std::lerp(l.ay,l.by,t); rk=l.kind; } }
    const bool river=rd<rh+kReach; if(river){ const float e=rd-rh+2.2f*noise(x*.06f,z*.06f,9); wl=bed; const float deep=.7f+.055f*rh; h=std::min(h,std::lerp(wl-deep,std::max(h,wl+.35f),smooth(-rh*.55f,9.f,e))); if(e<14&&e>-1) h=std::max(h,wl+std::lerp(-.2f,.35f,smooth(-1,2,e))*smooth(14,6,e)+(h-wl)*(1-smooth(14,6,e))); if(e<7&&wl>s.water) s.water=wl; }
    if(rr<kReach-6){ const float w=1.1f*noise(x*.05f,z*.05f,13), e=rr+w; const bool wet=river&&rd<rh+3; if(!wet){ h=std::lerp(std::max(ry,s.water>kNone+1?s.water+.8f:-1e9f),h,smooth(1.f,rk<1.5f?15.f:9.f,e)); s.road=std::min(8.f,e); s.roadKind=rk; } } }
  if(std::fabs(x)<400&&std::fabs(z)<400) for(const Lane& l:lanes_){ const float ex=l.bx-l.ax, ez=l.bz-l.az, q=ex*ex+ez*ez, t=q>0?std::clamp(((x-l.ax)*ex+(z-l.az)*ez)/q,0.f,1.f):0.f, e=std::hypot(x-l.ax-ex*t,z-l.az-ez*t)-l.half+.7f*noise(x*.23f,z*.23f,17); if(e<s.road){ s.road=e; s.roadKind=2; } }      // the paths of a town lie on the ground as it is
  s.h=std::max(h,-14.f); return s; }
Vec3 World::normal(float x,float z,float e)const{ return normalize(Vec3{height(x-e,z)-height(x+e,z),2*e,height(x,z-e)-height(x,z+e)}); }
}
