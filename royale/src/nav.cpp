#include "nav.h"
#include "level.h"
namespace royale {
void Nav::build(const phys::PhysicsWorld& w,const Land& land){
  shut_.assign((size_t)kN*(kN/64),0); roof_=shut_; closed_=0; constexpr float kGirth=.24f, kKnee=.45f, kHead=1.65f;
  for(int j=0;j<kN;j++) for(int i=0;i<kN;i++){ const float x=mid(i), z=mid(j), h=land.height(x,z); if(h<kSea-1.3f||std::fabs(x)>470||std::fabs(z)>470){ set(shut_,i,j); continue; } if(std::hypot(land.height(x+.6f,z)-land.height(x-.6f,z),land.height(x,z+.6f)-land.height(x,z-.6f))>1.2f*1.25f) set(shut_,i,j); }      // deep water, the edge, cliffs
  std::vector<phys::BodyHandle> all; phys::ShapeDesc s; s.halfExtents={kHalf,300,kHalf}; w.overlap(s,{{0,0,0},Quat{}},all,1u<<kSolid);
  for(const auto b:all){ phys::ShapeDesc d; phys::Pose p; if(!w.shapeOf(b,d,p)||w.type(b)!=phys::BodyType::Static) continue; Vec3 h=d.halfExtents; if(d.type==phys::ShapeType::Sphere) h={d.radius,d.radius,d.radius}; else if(d.type==phys::ShapeType::Capsule) h={d.radius,d.height*.5f,d.radius}; else if(d.type!=phys::ShapeType::Box) continue;
    const AABB a=w.aabb(b); if(a.max.x-a.min.x>400&&a.max.z-a.min.z>400) continue; const Quat back=p.q.conjugate(); const Vec3 up=back.rotate({0,1,0}), g=h+Vec3{kGirth*(1-std::fabs(up.x)),kGirth*(1-std::fabs(up.y)),kGirth*(1-std::fabs(up.z))};      // as wide as a person, not taller
    for(int j=std::max(0,cell(a.min.z-kGirth));j<=std::min(kN-1,cell(a.max.z+kGirth));j++) for(int i=std::max(0,cell(a.min.x-kGirth));i<=std::min(kN-1,cell(a.max.x+kGirth));i++){
      const float x=mid(i), z=mid(j), y=land.height(x,z); if(a.max.y<y+kKnee) continue; const auto cut=[&](float y0,float y1,Vec3 e){ const Vec3 o=back.rotate(Vec3{x,y0,z}-p.p), q=up*(y1-y0); float t0=0, t1=1; for(int k=0;k<3;k++){ const float O=k==0?o.x:k==1?o.y:o.z, D=k==0?q.x:k==1?q.y:q.z, E=k==0?e.x:k==1?e.y:e.z; if(std::fabs(D)<1e-6f){ if(std::fabs(O)>E) return false; continue; } float u=(-E-O)/D, v=(E-O)/D; if(u>v) std::swap(u,v); t0=std::max(t0,u); t1=std::min(t1,v); if(t0>t1) return false; } return true; };
      if(cut(y+kKnee,y+kHead,g)) set(shut_,i,j); else if(cut(y+kHead,y+60,h)) set(roof_,i,j); } }
  for(uint64_t v:shut_) closed_+=(size_t)__builtin_popcountll(v); }
bool Nav::straight(Vec3 a,Vec3 b)const{
  const float dx=b.x-a.x, dz=b.z-a.z, l=std::hypot(dx,dz); const int n=std::max(1,(int)(l/(kCell*.45f))); for(int k=1;k<=n;k++){ const float t=(float)k/(float)n; if(!open(a.x+dx*t,a.z+dz*t)) return false; } return true; }
bool Nav::nearest(Vec3& p,float reach,bool sky)const{
  const int ci=cell(p.x), cj=cell(p.z), R=(int)(reach/kCell); const auto ok=[&](int i,int j){ return inside(i,j)&&!get(shut_,i,j)&&(!sky||!get(roof_,i,j)); }; if(ok(ci,cj)) return true;
  for(int r=1;r<=R;r++){ int best=1<<30, bi=0, bj=0; for(int k=-r;k<=r;k++) for(const auto& [i,j]:{std::pair{ci+k,cj-r},std::pair{ci+k,cj+r},std::pair{ci-r,cj+k},std::pair{ci+r,cj+k}}) if(ok(i,j)){ const int d=(i-ci)*(i-ci)+(j-cj)*(j-cj); if(d<best){ best=d; bi=i; bj=j; } } if(best<(1<<30)){ p.x=mid(bi); p.z=mid(bj); return true; } } return false; }
namespace { constexpr int kDi[8]={1,1,0,-1,-1,-1,0,1}, kDj[8]={0,1,1,1,0,-1,-1,-1}; }
void Nav::ask(Vec3 a,Vec3 b){
  if(win_.empty()) win_.resize((size_t)kWin*kWin); if(++stamp_==0){ for(Step& s:win_) s.stamp=0; stamp_=1; } const float l=std::hypot(b.x-a.x,b.z-a.z), most=kWin*kCell*.40f; if(l>most){ b.x=a.x+(b.x-a.x)*most/l; b.z=a.z+(b.z-a.z)*most/l; } nearest(a,3); nearest(b,8);
  wi_=std::clamp((cell(a.x)+cell(b.x))/2-kWin/2,0,kN-kWin); wj_=std::clamp((cell(a.z)+cell(b.z))/2-kWin/2,0,kN-kWin); const auto at=[&](Vec3 p){ return std::clamp(cell(p.z)-wj_,0,kWin-1)*kWin+std::clamp(cell(p.x)-wi_,0,kWin-1); }; start_=at(a); goal_=at(b); best_=start_; bestH_=1e9f; heap_.clear(); Step& s=win_[(size_t)start_]; s={0,stamp_,8,false}; heap_.push_back({0,start_}); spent_=0; }
int Nav::search(int steps,std::vector<Vec3>& path){
  const int gi=goal_%kWin, gj=goal_/kWin; const auto far=[&](int c){ const float dx=(float)std::abs(c%kWin-gi), dz=(float)std::abs(c/kWin-gj); return std::max(dx,dz)+.4142f*std::min(dx,dz); }; const auto worse=[](const auto& a,const auto& b){ return a.first>b.first; }; bool there=false;
  while(steps-->0&&!heap_.empty()){ std::pop_heap(heap_.begin(),heap_.end(),worse); const int c=heap_.back().second; heap_.pop_back(); Step& s=win_[(size_t)c]; if(s.done) continue; s.done=true; spent_++; const float h=far(c); if(h<bestH_){ bestH_=h; best_=c; } if(c==goal_){ there=true; break; } const int i=c%kWin, j=c/kWin;
    for(int k=0;k<8;k++){ const int ni=i+kDi[k], nj=j+kDj[k]; if(ni<0||nj<0||ni>=kWin||nj>=kWin||get(shut_,ni+wi_,nj+wj_)) continue; if((k&1)&&(get(shut_,i+kDi[k]+wi_,j+wj_)||get(shut_,i+wi_,j+kDj[k]+wj_))) continue; const int n=nj*kWin+ni; Step& q=win_[(size_t)n]; if(q.stamp!=stamp_) q={1e9f,stamp_,8,false}; const float g=s.g+((k&1)?1.4142f:1.f); if(q.done||g>=q.g) continue; q.g=g; q.from=(uint8_t)k; heap_.push_back({g+far(n)*1.25f,n}); std::push_heap(heap_.begin(),heap_.end(),worse); } }
  if(!there&&!heap_.empty()&&spent_<26000) return 0; path.clear(); std::vector<Vec3> all; for(int c=best_;;){ all.push_back({mid(c%kWin+wi_),0,mid(c/kWin+wj_)}); const int k=win_[(size_t)c].from; if(k>7) break; c-=kDj[k]*kWin+kDi[k]; } if(all.size()<2) return there?1:-1; std::reverse(all.begin(),all.end());
  size_t at=0; while(at+1<all.size()){ size_t to=at+1; for(size_t step=64;step>=1;step/=2) while(to+step<all.size()&&straight(all[at],all[to+step])) to+=step; path.push_back(all[to]); at=to; } return 1; }      // only the corners
}
