#include "Skirt.h"
#include <algorithm>
#include <cmath>
namespace nx::anim {
#include "Skirt.inc"     // kCage bones, kTerms numbers for each axis of each one: fitted by tools/animation/falda/falda.py, opened where legs came through by abrir.py
Skirt::Skirt(const Skeleton& sk){
  const int hips=humanBone(sk,"Hips"); if(hips<0||sk.find("skirt_00")<0) return; Pose p; p.setBind(sk); GlobalPose g; g.compute(sk,p); hips_=hips; hipsBind_=g.q[(size_t)hips];
  for(int s=0;s<2;s++){ thigh_[s]=humanBone(sk,s?"RightUpLeg":"LeftUpLeg"); knee_[s]=humanBone(sk,s?"RightLeg":"LeftLeg"); if(thigh_[s]<0||knee_[s]<0) return; down_[s]=normalize(g.p[(size_t)knee_[s]]-g.p[(size_t)thigh_[s]]); }
  for(int i=0;i<kCage;i++){ char n[16]={'s','k','i','r','t','_',(char)('0'+i/10),(char)('0'+i%10),0}; const int b=sk.find(n); if(b<0||sk.bone(b).parent!=hips){ bone_.clear(); return; } bone_.push_back(b); at_.push_back(sk.bone(b).bind.t); } }
void Skirt::update(const Skeleton&,Pose& pose,const GlobalPose& g)const{
  if(bone_.empty()) return; const Quat turn=(g.q[(size_t)hips_]*hipsBind_.conjugate()).normalized(), back=turn.conjugate(); float d[6], f[kTerms];
  for(int s=0;s<2;s++){ const Vec3 e=g.p[(size_t)knee_[s]]-g.p[(size_t)thigh_[s]]; const float l=length(e); const Vec3 v=l>1e-5f?back.rotate(e*(1.f/l))-down_[s]:Vec3{}; d[s*3]=v.x; d[s*3+1]=v.y; d[s*3+2]=v.z; }
  int k=0; for(int i=0;i<6;i++) f[k++]=d[i]; for(int i=0;i<6;i++) for(int j=i;j<6;j++) f[k++]=d[i]*d[j]; f[k++]=1.f; const Quat in=hipsBind_.conjugate();
  for(size_t b=0;b<bone_.size();b++){ float t[3]={0,0,0}; for(int a=0;a<3;a++) for(int i=0;i<kTerms;i++) t[a]+=kSkirt[b*3+(size_t)a][i]*f[i]; const float l=std::sqrt(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]), m=l>.55f?.55f/l:1.f;
    pose.local[(size_t)bone_[b]].t=at_[b]+in.rotate({t[0]*m,t[1]*m,t[2]*m}); } }
}
