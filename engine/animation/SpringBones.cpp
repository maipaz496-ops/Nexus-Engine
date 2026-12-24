#include "SpringBones.h"
namespace nx::anim {
static bool starts(const std::string& s,const char* p){ return s.rfind(p,0)==0; }
static Vec3 closest(const Vec3& a,const Vec3& b,const Vec3& x){ const Vec3 d=b-a; const float l=nx::dot(d,d); return l<1e-10f?a:a+d*clamp01(nx::dot(x-a,d)/l); }
SpringParams SpringBones::defaults(const std::string& n){
  if(starts(n,"spring_hair")) return {260.f,15.f,5.f,.10f,.7f,32.f};
  if(starts(n,"spring_jacket")) return {170.f,15.f,5.f,.12f,.5f,30.f};
  if(starts(n,"spring_strap")) return {75.f,6.f,8.f,.20f,.8f,40.f};
  return {}; }
SpringBones::SpringBones(const Skeleton& sk):sk_(sk){
  std::vector<int> toJoint(sk.boneCount(),-1); Pose bind; bind.setBind(sk);
  for(size_t i=0;i<sk.boneCount();i++){ const Bone& b=sk.bone((int)i); if(!starts(b.name,"spring_")||b.parent<0) continue;
    Joint j{}; j.bone=(int)i; j.parent=b.parent; j.par=toJoint[(size_t)b.parent]; j.p=defaults(b.name); j.seed=(float)(i*37%64)*.1f;
    int child=-1; for(int c:sk.childrenOf((int)i)) if(starts(sk.bone(c).name,"spring_")){ child=c; break; }
    if(child>=0&&length(sk.bone(child).bind.t)>1e-4f){ j.len=length(sk.bone(child).bind.t); j.axis=sk.bone(child).bind.t*(1.f/j.len); }
    else { j.axis={0,1,0}; const float l=j.par>=0?length(b.bind.t):0.f; j.len=l>.01f?l:.07f; }                  // the last bone of a chain points along its own +Y (Blender / glTF convention)
    toJoint[i]=(int)j_.size(); j_.push_back(j); }
  if(j_.empty()) return;
  g_.compute(sk,bind); for(Joint& j:j_) j.bindDown=g_.q[(size_t)j.parent].conjugate().rotate({0,-1,0});
  auto cap=[&](const char* a,const char* b,Vec3 oa,Vec3 ob,float r){ const int ia=humanBone(sk,a), ib=humanBone(sk,b); if(ia<0||ib<0||c_.size()>=8) return;
    Col c{}; c.a=ia; c.b=ib; c.oa=g_.q[(size_t)ia].conjugate().rotate(oa); c.ob=g_.q[(size_t)ib].conjugate().rotate(ob); c.r=r; c_.push_back(c); };
  cap("Head","Head",{0,.10f,.015f},{0,.10f,.015f},.105f); cap("Spine1","Neck",{0,0,0},{0,-.05f,0},.125f);
  cap("LeftUpLeg","LeftLeg",{},{},.085f); cap("RightUpLeg","RightLeg",{},{},.085f);
  for(Joint& j:j_) for(size_t k=0;k<c_.size();k++){ const Col& c=c_[k]; const Vec3 a=g_.p[(size_t)c.a]+g_.q[(size_t)c.a].rotate(c.oa), b=g_.p[(size_t)c.b]+g_.q[(size_t)c.b].rotate(c.ob);
    const Vec3 t=g_.p[(size_t)j.bone]+g_.q[(size_t)j.bone].rotate(j.axis*j.len); j.r[k]=std::min(c.r,length(t-closest(a,b,t))*.97f); } }   // modelled closer than the volume: keep the modelled distance
void SpringBones::setParams(const std::string& prefix,const SpringParams& p){ for(Joint& j:j_) if(starts(sk_.bone(j.bone).name,prefix.c_str())) j.p=p; }
void SpringBones::update(Pose& pose,const BoneXform& root,float dt){
  if(j_.empty()) return; g_.compute(sk_,pose); maxAngle_=0;
  const Quat R=root.r.normalized(); const float S=root.s.x; auto W=[&](Vec3 p){ return root.t+R.rotate(p*S); };
  if(dt>.25f||length(root.t-lastRoot_)>std::max(1.5f,25.f*dt)||!finite(root.t)) fresh_=true; lastRoot_=root.t;
  for(Col& c:c_){ c.wa=W(g_.p[(size_t)c.a]+g_.q[(size_t)c.a].rotate(c.oa)); c.wb=W(g_.p[(size_t)c.b]+g_.q[(size_t)c.b].rotate(c.ob)); }
  const bool fresh=fresh_; const int n=fresh?1:std::max(1,std::min(6,(int)std::ceil(dt*75.f))); const float h=dt/(float)n; time_+=dt;
  // Joints are ordered parents first. `q` / `head` of a simulated parent come from its own result of this sub-step.
  struct Out { Quat q; Vec3 head; }; static thread_local std::vector<Out> o; o.resize(j_.size());
  for(int k=1;k<=n;k++){ const float f=(float)k/(float)n;
    for(size_t i=0;i<j_.size();i++){ Joint& j=j_[i]; const BoneXform& L=pose.local[(size_t)j.bone];
      Quat pq; Vec3 head;
      if(j.par<0){ const Quat pt=R*g_.q[(size_t)j.parent]; const Vec3 ht=W(g_.p[(size_t)j.bone]); if(fresh){ j.q0=pt; j.h0=ht; } pq=nlerp(j.q0,pt,f); head=lerp(j.h0,ht,f); if(k==n){ j.q0=pt; j.h0=ht; } }
      else { const Out& P=o[(size_t)j.par]; pq=P.q; head=P.head+P.q.rotate(L.t*(S*g_.s[(size_t)j.parent])); }
      Quat rest=(pq*L.r).normalized(); const Vec3 rd=rest.rotate(j.axis); const float len=j.len*S*g_.s[(size_t)j.bone]; const Vec3 target=head+rd*len;
      if(fresh||!finite(j.x)){ j.x=target; j.v={}; j.hp=head; }
      else if(h>1e-6f){ const Vec3 hv=(head-j.hp)*(1.f/h); j.hp=head;
        const SpringParams& P=j.p; const Vec3 up{0,1,0}; const float w=P.wind*(.55f+.45f*std::sin(time_*1.7f+j.seed))*(.6f+.4f*std::sin(time_*4.3f+j.seed*2.f));
        const Vec3 a=(up*-1.f-pq.rotate(j.bindDown))*P.gravity+Vec3{w*.8f,0,w*.6f}; const Vec3 vr=hv*(1.f-P.drag);
        j.v=(j.v+(target-j.x)*(h*P.stiffness)+a*h+vr*(h*P.damping))*(1.f/(1.f+h*P.damping+h*h*P.stiffness)); Vec3 x=j.x+j.v*h;
        for(int it=0;it<2;it++){
          Vec3 d=x-head; float l=length(d); d=l>1e-6f?d*(1.f/l):rd;
          const float cs=nx::dot(d,rd), lim=P.limitDeg*kPi/180.f; if(cs<std::cos(lim)){ Vec3 s=d-rd*cs; const float sl=length(s); s=sl>1e-6f?s*(1.f/sl):cross(rd,Vec3{0,0,1}); d=normalize(rd*std::cos(lim)+s*std::sin(lim)); }
          x=head+d*len; if(it) break; bool hit=false;
          for(size_t c=0;c<c_.size();c++){ const Vec3 q=closest(c_[c].wa,c_[c].wb,x); const Vec3 e=x-q; const float el=length(e), r=j.r[c]*S; if(el<r&&el>1e-6f){ x=q+e*(r/el); hit=true; } }
          if(!hit) break; }
        j.v=(x-j.x)*(1.f/h); j.x=x; }
      const Vec3 dir=j.x-head; const Quat sw=fromTo(rd,dir); o[i]={(sw*rest).normalized(),head};
      if(k==n){ pose.local[(size_t)j.bone].r=(pq.conjugate()*o[i].q).normalized(); const float dl=length(dir); maxAngle_=std::max(maxAngle_,std::acos(std::max(-1.f,std::min(1.f,dl>1e-6f?nx::dot(dir,rd)/dl:1.f)))*180.f/kPi); } } }
  fresh_=false; }
}
