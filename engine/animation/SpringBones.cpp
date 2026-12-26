#include "SpringBones.h"
namespace nx::anim {
static bool starts(const std::string& s,const char* p){ return s.rfind(p,0)==0; }
static bool isSoft(const std::string& n){ return starts(n,"spring_soft"); }
static bool isHair(const std::string& n){ return starts(n,"spring_hair"); }
static Vec3 closest(const Vec3& a,const Vec3& b,const Vec3& x){ const Vec3 d=b-a; const float l=nx::dot(d,d); return l<1e-10f?a:a+d*clamp01(nx::dot(x-a,d)/l); }
static float sq(float v){ return v*v; }
static Vec3 unit(Vec3 v,Vec3 fallback){ const float l=nx::dot(v,v); return l>1e-14f?v*(1.f/std::sqrt(l)):fallback; }
// ------------------------------------------------------------------------------------------------ parameters
SpringParams SpringBones::defaults(const std::string& n){
  if(starts(n,"spring_jacket")) return {170.f,15.f,5.f,.12f,.5f,30.f};
  if(starts(n,"spring_strap")) return {75.f,6.f,8.f,.20f,.8f,40.f};
  return {}; }
SoftParams SpringBones::softDefaults(const std::string& n){
  SoftParams p;                                                                                                              // breast
  if(starts(n,"spring_soft_glute")){ p.hz={3.6f,3.f,3.8f}; p.damping=.42f; p.gain=.26f; p.gravity=.12f; p.limit={.007f,.012f,.008f}; p.dead=.003f; p.lever=.08f; p.rotate=.35f; p.stretch=.3f; }
  else if(starts(n,"spring_soft_thigh")){ p.hz={3.8f,3.4f,3.8f}; p.damping=.5f; p.gain=.18f; p.gravity=0; p.limit={.008f,.008f,.008f}; p.dead=.003f; p.lever=.07f; p.rotate=.2f; p.stretch=.2f; }
  return p; }
HairParams SpringBones::hairDefaults(const std::string& n){
  HairParams p;                                                                                                              // short strands (back, sides)
  if(starts(n,"spring_hairlong")){ p.rootHz=2.4f; p.tipHz=.45f; p.damping=4.f; p.limitRoot=24.f; p.limitTip=28.f; p.thickness=.012f; p.couple=4.f; const char e=n.size()>16?n[16]:' '; p.spread=e=='A'||e=='F'?.040f:.015f; }
  else if(starts(n,"spring_hair_front")){ p.rootHz=2.8f; p.tipHz=.6f; p.damping=5.f; p.inertiaLoss=2.5f; p.limitRoot=24.f; p.limitTip=27.f; p.thickness=.010f; p.drag=.2f; p.spread=.028f; }
  else if(starts(n,"spring_hair_fringe")){ p.rootHz=8.f; p.tipHz=5.f; p.damping=9.f; p.limitRoot=14.f; p.limitTip=22.f; p.drag=.12f; p.thickness=.004f; p.shield=.3f; }
  return p; }
void SpringBones::setParams(const std::string& prefix,const SpringParams& p){ for(Joint& j:j_) if(starts(sk_.bone(j.bone).name,prefix.c_str())) j.p=p; }
void SpringBones::setSoft(const std::string& prefix,const SoftParams& p){ for(Soft& s:soft_) if(starts(sk_.bone(s.bone).name,prefix.c_str())) s.p=p; }
void SpringBones::setHair(const std::string& prefix,const HairParams& p){ for(Chain& c:chain_) if(starts(c.name,prefix.c_str())){ c.p=p; applyHair(c); if(!vol_.empty()) margins(c); } }
void SpringBones::applyHair(Chain& c){
  for(int i=1;i<=c.n;i++){ Seg& s=seg_[(size_t)(c.first+i)]; const float u=c.n>1?(float)(i-1)/(float)(c.n-1):0.f, hz=c.p.rootHz*std::pow(std::max(.01f,c.p.tipHz)/std::max(.01f,c.p.rootHz),u);
    s.w2=sq(2.f*kPi*hz); const float lim=lerp(c.p.limitRoot,c.p.limitTip,u)*kPi/180.f; s.cosLim=std::cos(lim); s.sinLim=std::sin(lim); } }
int SpringBones::substeps(float dt){ const float h=dt<=.028f?1.f/120:dt<=.045f?1.f/90:1.f/60; return std::max(1,std::min(4,(int)std::ceil(dt/h-.05f))); }
// ------------------------------------------------------------------------------------------------ construction
SpringBones::SpringBones(const Skeleton& sk):sk_(sk),skirt_(sk){
  std::vector<int> toJoint(sk.boneCount(),-1); std::vector<char> used(sk.boneCount(),0); Pose bind; bind.setBind(sk); g_.compute(sk,bind);
  auto down=[&](int par){ return g_.q[(size_t)par].conjugate().rotate({0,-1,0}); };
  for(size_t i=0;i<sk.boneCount();i++){ const Bone& b=sk.bone((int)i); if(b.parent<0) continue;
    if(isSoft(b.name)){ Soft s{}; s.bone=(int)i; s.parent=b.parent; s.p=softDefaults(b.name); s.toBody=g_.q[(size_t)b.parent]; s.dir=g_.q[i].rotate({0,1,0}); const bool right=b.name.back()=='R'; s.side=right?-1.f:1.f; s.tune=right?1.045f:1.f; used[i]=1; soft_.push_back(s); }
    else if(isHair(b.name)&&!isHair(sk.bone(b.parent).name)){ Chain c{}; c.first=(int)seg_.size(); c.parent=b.parent; c.name=b.name; c.p=hairDefaults(b.name); c.seed=(float)(chain_.size()*37%64)*.1f; seg_.push_back({});
      for(int k=(int)i;k>=0;){ Seg s; s.bone=k; used[(size_t)k]=1; int child=-1; for(int q:sk.childrenOf(k)) if(isHair(sk.bone(q).name)){ child=q; break; }
        const float cl=child>=0?length(sk.bone(child).bind.t):0.f; if(cl>1e-4f){ s.bindLen=cl; s.axis=sk.bone(child).bind.t*(1.f/cl); } else { const float l=k!=(int)i?length(sk.bone(k).bind.t):0.f; s.bindLen=l>1e-4f?l:.07f; }   // the last bone points along its own +Y (Blender / glTF convention), as long as the one before
        seg_.push_back(s); c.n++; k=cl>1e-4f?child:-1; }
      c.lat=g_.q[(size_t)b.parent].conjugate().rotate({1,0,0}); applyHair(c); chain_.push_back(c); } }
  for(size_t i=0;i<sk.boneCount();i++){ const Bone& b=sk.bone((int)i); if(used[i]||!starts(b.name,"spring_")||b.parent<0) continue;
    Joint j{}; j.bone=(int)i; j.parent=b.parent; j.par=toJoint[(size_t)b.parent]; j.p=defaults(b.name); j.seed=(float)(i*37%64)*.1f;
    int child=-1; for(int c:sk.childrenOf((int)i)) if(starts(sk.bone(c).name,"spring_")){ child=c; break; }
    if(child>=0&&length(sk.bone(child).bind.t)>1e-4f){ j.len=length(sk.bone(child).bind.t); j.axis=sk.bone(child).bind.t*(1.f/j.len); }
    else { j.axis={0,1,0}; const float l=j.par>=0?length(b.bind.t):0.f; j.len=l>.01f?l:.07f; }
    j.bindDown=down(j.parent); toJoint[i]=(int)j_.size(); j_.push_back(j); }
  out_.resize(j_.size());
  for(Soft& s:soft_) s.bindUp=down(s.parent)*-1.f;
  if(!j_.empty()){
    auto cap=[&](const char* a,const char* b,Vec3 oa,Vec3 ob,float r){ const int ia=humanBone(sk,a), ib=humanBone(sk,b); if(ia<0||ib<0||c_.size()>=8) return;
      Col c{}; c.a=ia; c.b=ib; c.oa=g_.q[(size_t)ia].conjugate().rotate(oa); c.ob=g_.q[(size_t)ib].conjugate().rotate(ob); c.r=r; c_.push_back(c); };
    cap("Head","Head",{0,.10f,.015f},{0,.10f,.015f},.105f); cap("Spine1","Neck",{0,0,0},{0,-.05f,0},.125f);
    cap("LeftUpLeg","LeftLeg",{},{},.085f); cap("RightUpLeg","RightLeg",{},{},.085f);
    for(Joint& j:j_) for(size_t k=0;k<c_.size();k++){ const Col& c=c_[k]; const Vec3 a=g_.p[(size_t)c.a]+g_.q[(size_t)c.a].rotate(c.oa), b=g_.p[(size_t)c.b]+g_.q[(size_t)c.b].rotate(c.ob);
      const Vec3 t=g_.p[(size_t)j.bone]+g_.q[(size_t)j.bone].rotate(j.axis*j.len); j.r[k]=std::min(c.r,length(t-closest(a,b,t))*.97f); } }   // modelled closer than the volume: keep the modelled distance
  if(chain_.empty()) return;
  const size_t n=seg_.size(); x_.resize(n); x0_.resize(n); v_.resize(n); touch_.resize(n); side_.assign(n,0.f); gap_.assign(n,0.f); gapDir_.resize(n);
  for(Chain& c:chain_){ x_[(size_t)c.first]=g_.p[(size_t)seg_[(size_t)c.first+1].bone]; const Quat pq=g_.q[(size_t)c.parent].conjugate(); Vec3 next{}; float Tn=0;
    for(int i=1;i<=c.n;i++){ const Seg& s=seg_[(size_t)(c.first+i)]; x_[(size_t)(c.first+i)]=g_.p[(size_t)s.bone]+g_.q[(size_t)s.bone].rotate(s.axis*(s.bindLen*g_.s[(size_t)s.bone])); }
    for(int i=c.n;i>=1;i--){ Seg& s=seg_[(size_t)(c.first+i)]; const Vec3 d=g_.q[(size_t)s.bone].rotate(s.axis); const float m=(float)(c.n-i+1), T=std::max(-d.y*m,.1f*m);     // tension that carries the weight below; the rest is support
      s.support=s.support0=pq.rotate(d*T-next*Tn-Vec3{0,-1,0}); next=d; Tn=T; }
    std::string b=c.name.substr(0,c.name.rfind('_')); if(b.size()>2&&b[b.size()-2]=='_'&&b.back()>='A'&&b.back()<'Z'){ b.back()++; b+="_"; for(size_t k=0;k<chain_.size();k++) if(starts(chain_[k].name,b.c_str())) c.next=(int)k; } }
  for(Chain& c:chain_) if(c.next>=0) for(int i=1;i<=std::min(c.n,chain_[(size_t)c.next].n);i++) { const Vec3 d=x_[(size_t)(chain_[(size_t)c.next].first+i)]-x_[(size_t)(c.first+i)]; const size_t p=(size_t)(c.first+i); gap_[p]=length(d); gapDir_[p]=g_.q[(size_t)c.parent].conjugate().rotate(unit(d,{1,0,0})); }
  buildVolumes(); }
// Body volumes of a humanoid, measured on a 1.70 m woman and scaled with the distance hips - head.
void SpringBones::buildVolumes(){
  const int hips=humanBone(sk_,"Hips"), head=humanBone(sk_,"Head"); if(head<0) return; auto P=[&](int b){ return g_.p[(size_t)b]; }; unit_=hips>=0?std::max(.05f,(P(head).y-P(hips).y)/.544f):1.f;
  auto H=[&](const char* n){ return humanBone(sk_,n); }; const int s2=H("Spine2");
  auto loc=[&](int b,Vec3 w){ return g_.q[(size_t)b].conjugate().rotate(w-P(b))*(1.f/std::max(1e-6f,g_.s[(size_t)b])); };
  auto add=[&](int ref0,Vec3 o0,int ref1,Vec3 o1,float r0,float r1,float w0=0,float w1=0,Vec3 lat={1,0,0},bool torso=false,int at=-1,bool breast=false){ if(ref0<0||ref1<0||vol_.size()>=32) return;
    Vol v{}; v.a=at>=0?at:ref0; v.b=at>=0?at:ref1; v.oa=loc(v.a,P(ref0)+o0*unit_); v.ob=loc(v.b,P(ref1)+o1*unit_); v.la=g_.q[(size_t)v.a].conjugate().rotate(lat); v.lb=g_.q[(size_t)v.b].conjugate().rotate(lat);
    v.ra=r0*unit_; v.rb=r1*unit_; v.wa=w0*unit_; v.wb=w1*unit_; v.torso=torso; v.breast=breast; v.shoulder=ref0==s2&&!torso&&!breast; vol_.push_back(v); };
  const int sp=H("Spine"), s1=H("Spine1"), nk=H("Neck"); const Vec3 X{1,0,0}, Z{0,0,1};
  add(head,{0,.060f,.005f},head,{0,.122f,-.002f},.093f,.095f,.010f,.012f,Z); add(nk,{0,.020f,-.015f},head,{0,-.005f,-.015f},.050f,.048f);
  add(hips,{0,-.076f,-.013f},sp,{0,-.009f,.024f},.105f,.085f,.070f,.042f,X,true); add(sp,{0,-.009f,.024f},s1,{0,-.012f,.052f},.085f,.076f,.042f,.020f,X,true);
  add(s1,{0,-.012f,.052f},s2,{0,-.016f,.028f},.076f,.096f,.020f,.020f,X,true); add(s2,{0,-.016f,.028f},s2,{0,.054f,.008f},.096f,.103f,.020f,.030f,X,true);
  add(s2,{0,.054f,.008f},s2,{0,.129f,-.012f},.103f,.078f,.030f,.075f,X,true);
  for(int k=0;k<2;k++){ const float s=k?-1.f:1.f; const std::string L=k?"Right":"Left", e=k?"_R":"_L"; const int ar=H((L+"Arm").c_str()), fo=H((L+"ForeArm").c_str()), ha=H((L+"Hand").c_str());
    add(s2,{.047f*s,.135f,-.019f},ar,{},.058f,.053f); add(ar,{},fo,{},.050f,.041f); if(ar>=0&&fo>=0) vol_.back().arm=true; add(fo,{},ha,{},.041f,.030f); if(fo>=0&&ha>=0) vol_.back().arm=true;
    add(hips,{.074f*s,-.031f,-.036f},hips,{.074f*s,-.031f,-.036f},.083f,.083f,0,0,X,false,sk_.find("spring_soft_glute"+e)); add(s2,{.062f*s,.016f,.069f},s2,{.062f*s,.016f,.069f},.058f,.058f,0,0,X,false,sk_.find("spring_soft_breast"+e),true); }
  vs_.resize(vol_.size()); for(size_t k=0;k<vol_.size();k++) if(vol_[k].torso) topTorso_=(int)k;
  for(Chain& c:chain_) margins(c); }
// How far from the surface of each volume a particle / segment middle rests: the half thickness of the strand; the modelled distance when the hair is modelled deeper, or lying on the trunk
// (the curtain keeps its modelled layer over back and chest). Weight that the trunk carries in the modelled shape is not supported from the head: leaning forward lets the strand fall away from the body.
void SpringBones::margins(Chain& c){
  Pose bind; bind.setBind(sk_); g_.compute(sk_,bind); const size_t nv=vol_.size(), n=seg_.size(); bindD_.resize(n*nv,0.f); bindM_.resize(n*nv,0.f); auto P=[&](int b){ return g_.p[(size_t)b]; }; const float layer=.028f*unit_;
  auto D=[&](Vec3 x,const Vol& v,Vec3& nrm){ const Vec3 a=P(v.a)+g_.q[(size_t)v.a].rotate(v.oa*g_.s[(size_t)v.a]), b=P(v.b)+g_.q[(size_t)v.b].rotate(v.ob*g_.s[(size_t)v.b]), e=g_.q[(size_t)v.a].rotate(v.la); const float l=nx::dot(b-a,b-a), t=l>1e-10f?clamp01(nx::dot(x-a,b-a)/l):0.f;
    const Vec3 q=lerp(a,b,t); const float w=lerp(v.wa,v.wb,t), s=std::max(-w,std::min(w,nx::dot(x-q,e))); const Vec3 y=x-q-e*s; nrm=unit(y,{0,0,1}); if(v.torso) c.sideN=nx::dot(y,cross(e,b-a))<0?-1.f:1.f; return length(y)-lerp(v.ra,v.rb,t); };
  Vec3 x=g_.p[(size_t)seg_[(size_t)c.first+1].bone]; const Quat pq=g_.q[(size_t)c.parent];
  for(int i=1;i<=c.n;i++){ const size_t p=(size_t)(c.first+i); Seg& s=seg_[p]; const Vec3 y=g_.p[(size_t)s.bone]+g_.q[(size_t)s.bone].rotate(s.axis*(s.bindLen*g_.s[(size_t)s.bone])), m=(x+y)*.5f; float near=1e9f; Vec3 nn{}; s.support=s.support0;
    for(size_t k=0;k<nv;k++){ const Vol& v=vol_[k]; const bool trunk=v.torso||v.breast; const float pad=(c.p.thickness+(v.arm?c.p.spread:0.f))*unit_; Vec3 nr; const float dm=D(m,v,nr), d=D(y,v,nr), eps=.0005f*unit_; if(v.torso&&d<near) side_[p]=c.sideN; if((v.torso||v.breast)&&d<near){ near=d; nn=nr; }
      auto M=[&](float q){ return q<=pad||(trunk&&q<=layer)?q-eps:pad; }; bindD_[p*nv+k]=M(d); bindM_[p*nv+k]=M(dm); }
    if(topTorso_>=0){ const Vol& v=vol_[(size_t)topTorso_]; const Vec3 a=P(v.a)+g_.q[(size_t)v.a].rotate(v.oa*g_.s[(size_t)v.a]), b=P(v.b)+g_.q[(size_t)v.b].rotate(v.ob*g_.s[(size_t)v.b]); const float f=nx::dot(y-a,normalize(cross(g_.q[(size_t)v.a].rotate(v.la),b-a))); s.front=f+.03f*unit_; if(i==1) c.behind=true; else if(f>-.03f*unit_) c.behind=false; }
    if(near<=layer){ const Vec3 w=pq.rotate(s.support); const float o=nx::dot(w,nn); if(o>0) s.support=pq.conjugate().rotate(w-nn*o); }
    x=y; } }
// ------------------------------------------------------------------------------------------------ frame
void SpringBones::update(Pose& pose,const BoneXform& root,float dt){
  if(empty()) return; g_.compute(sk_,pose); skirt_.update(sk_,pose,g_); maxAngle_=maxOffset_=0; if(!(dt>0)) dt=0;
  if(dt>.25f||length(root.t-lastRoot_)>std::max(1.5f,25.f*dt)||!finite(root.t)) fresh_=true;
  const bool fresh=fresh_; time_+=dt; if(time_>3600.f) time_-=3600.f; if(fresh) age_=0;
  if(!soft_.empty()) softStep(pose,root,dt,fresh);
  if(!j_.empty()) jointStep(pose,root,dt,fresh);
  if(!chain_.empty()) hairStep(pose,root,dt,fresh);
  if(dt>0||fresh){ lastRoot_=root.t; lastRot_=root.r.normalized(); age_=std::min(age_+1,1000); } fresh_=false; }
// ------------------------------------------------------------------------------------------------ soft tissue
void SpringBones::softStep(Pose& pose,const BoneXform& root,float dt,bool fresh){
  const Quat R=root.r.normalized(); const float S=root.s.x; const Vec3 dr=fresh?Vec3{}:root.t-lastRoot_; const int m=std::max(1,std::min(4,(int)std::ceil(dt*60.f-.05f))); const float h=dt/(float)m;
  for(Soft& s:soft_){ const SoftParams& P=s.p; BoneXform& L=pose.local[(size_t)s.bone]; const Quat pw=R*g_.q[(size_t)s.parent], F=(pw*s.toBody.conjugate()).normalized();                     // F: body axes (x lateral, y up, z front) carried by the parent
    const Vec3 a=R.rotate((g_.p[(size_t)s.bone]+(g_.q[(size_t)s.parent]*s.toBody.conjugate()).rotate(s.dir)*(P.lever*.6f*unit_))*S);                                                        // centre of the tissue, relative to the root
    if(fresh||!finite(s.o)||!finite(s.v)){ s.o=s.v=s.vf={}; s.a0=a; }
    else if(dt>1e-5f){ const Vec3 V=(a-s.a0+dr)*(1.f/dt); s.a0=a; Vec3 acc{}; if(age_<2) s.vf=V; else { const Vec3 nv=s.vf+(V-s.vf)*expStep(dt,.018f); acc=(nv-s.vf)*(1.f/dt); s.vf=nv; }
      const Vec3 drive=F.conjugate().rotate(acc*-P.gain+(Vec3{0,-1,0}+pw.rotate(s.bindUp))*(9.8f*P.gravity));
      float *o=&s.o.x, *v=&s.v.x; const float *d=&drive.x, *hz=&P.hz.x, *lim=&P.limit.x;
      for(int k=0;k<m;k++) for(int i=0;i<3;i++){ const float l=lim[i]+P.dead, q=o[i]/l; float w=2.f*kPi*hz[i]*s.tune; if(i==1&&o[i]>0) w*=1.12f;                                        // the skin holds the lift more than the fall
          w*=std::sqrt(1.f+std::min(4.f,q*q*q*q)); const float z=std::min(.95f,P.damping*(s.side<0?1.08f:1.f)), wd=w*std::sqrt(1.f-z*z), e=d[i]/(w*w), y=o[i]-e, E=std::exp(-z*w*h), C=std::cos(wd*h), Sn=std::sin(wd*h), B=(v[i]+z*w*y)/wd;
          o[i]=e+E*(y*C+B*Sn); v[i]=E*((B*wd-z*w*y)*C-(y*wd+z*w*B)*Sn); const float vm=l*w*1.5f; v[i]=std::max(-vm,std::min(vm,v[i])); o[i]=std::max(-1.8f*l,std::min(1.8f*l,o[i])); } }
    const float N=std::sqrt(sq(s.o.x/(P.limit.x+P.dead))+sq(s.o.y/(P.limit.y+P.dead))+sq(s.o.z/(P.limit.z+P.dead))); const float ab=length(s.o), soft=P.dead>0?ab/(ab+P.dead):1.f; Vec3 o{};                 // dead zone, then elliptic saturation
    if(N>1e-7f){ o=s.o*soft; o.x+=s.side*.10f*std::fabs(o.y); const float n=std::sqrt(sq(o.x/P.limit.x)+sq(o.y/P.limit.y)+sq(o.z/P.limit.z)); o=o*(1.f/std::pow(1.f+n*n*n,1.f/3)); }
    maxOffset_=std::max(maxOffset_,length(o)); const Quat toP=s.toBody.conjugate(); L.t=L.t+toP.rotate(o)*(unit_/std::max(1e-6f,S*g_.s[(size_t)s.parent]));
    const Vec3 rel=o*(1.f/P.lever), ax=cross(s.dir,rel)*P.rotate; const Quat q{ax.x*.5f,ax.y*.5f,ax.z*.5f,1.f}; L.r=(toP*q.normalized()*s.toBody*L.r).normalized();
    const float st=1.f+P.stretch*std::max(-.12f,std::min(.12f,nx::dot(rel,s.dir)-.35f*rel.y)), sd=1.f/std::sqrt(st); L.s=mulv(L.s,{sd,st,sd}); g_.one(sk_,pose,s.bone); g_.s[(size_t)s.bone]/=sd; } }
// ------------------------------------------------------------------------------------------------ single joints
void SpringBones::jointStep(Pose& pose,const BoneXform& root,float dt,bool fresh){
  const Quat R=root.r.normalized(); const float S=root.s.x; auto W=[&](Vec3 p){ return root.t+R.rotate(p*S); };
  for(Col& c:c_){ c.wa=W(g_.p[(size_t)c.a]+g_.q[(size_t)c.a].rotate(c.oa)); c.wb=W(g_.p[(size_t)c.b]+g_.q[(size_t)c.b].rotate(c.ob)); }
  const int n=fresh?1:std::max(1,std::min(6,(int)std::ceil(dt*75.f))); const float h=dt/(float)n;
  // Joints are ordered parents first. `q` / `head` of a simulated parent come from its own result of this sub-step.
  std::vector<Out>& o=out_;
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
}
// ------------------------------------------------------------------------------------------------ strands
// Pushes x out of the body volumes. `side` = which face of the torso the particle belongs to: a particle that ends up beyond the middle plane goes back to the face it came from.
bool SpringBones::contact(Vec3& x,const Vec3& x0,const float* margin,float mu,uint32_t mask,float& side,bool track,Touch* touch,const Vec3* back)const{
  bool hit=false; const size_t nv=vs_.size();
  for(size_t k=0;k<nv;k++){ if(!(mask>>k&1u)) continue; const VolS& V=vs_[k]; const Vec3 d=x-V.a; const float t=clamp01(nx::dot(d,V.ab)*V.inv), w=V.wa+V.dw*t; Vec3 y=d-V.ab*t; bool face=false;
    if(w>0){ const float s=nx::dot(y,V.e); face=std::fabs(s)<w; y=y-V.e*std::max(-w,std::min(w,s)); }
    const float r=std::max(0.f,V.ra+V.dr*t+margin[k]*S_), l2=nx::dot(y,y);
    if(l2>=r*r){ if(track&&V.torso&&t>0&&(t<1||V.top)){ const float dn=nx::dot(y,V.n); if(sq(dn)>.25f*l2) side=dn<0?-1.f:1.f; } continue; }
    const float l=std::sqrt(l2); Vec3 nrm; float pen; auto out=[&](Vec3 u){ const float b=nx::dot(y,u); return std::sqrt(std::max(0.f,b*b-l2+r*r))-b; };   // way out along u
    if(V.torso&&face){ nrm=V.n*side; pen=out(nrm); } else if(back&&V.nape){ nrm=unit(y*(l>1e-6f?.6f/l:0.f)+*back,*back); pen=out(nrm); }   // the curtain slides off nape and shoulders backwards, it is not parted over them
    else { nrm=l>1e-6f?y*(1.f/l):V.n; pen=r-l; }
    x=x+nrm*pen; hit=true; if(touch){ touch->n=nrm; touch->surf=V.da+V.dab*t; touch->on=true; }
    if(mu>0){ Vec3 rel=x-x0-V.da-V.dab*t; rel=rel-nrm*nx::dot(rel,nrm); const float lt=length(rel); if(lt>1e-8f) x=x-rel*std::min(1.f,mu*std::min(pen,.004f)/lt); } }
  return hit; }
// One pass root -> tip with the parent fixed: exact lengths, bend limit, contact. Leaves the orientation of every segment in seg_.q / rest.
void SpringBones::finish(Chain& c){
  const size_t nv=vs_.size(); Quat pq=c.q1; Vec3 bv; const Vec3* bk=nullptr; if(c.behind){ bv=vs_[(size_t)topTorso_].n*-1.f; bk=&bv; }
  for(int i=1;i<=c.n;i++){ const size_t p=(size_t)(c.first+i); Seg& s=seg_[p]; const Vec3 a=x_[p-1]; const Quat rest=(pq*s.rest).normalized(); const Vec3 rd=rest.rotate(s.axis); Vec3 d=unit(x_[p]-a,rd);
    for(int it=0;it<3;it++){ const float cs=nx::dot(d,rd); if(it<2&&cs<s.cosLim) d=rd*s.cosLim+unit(d-rd*cs,unit(cross(rd,Vec3{0,0,1}),{1,0,0}))*s.sinLim;
      Vec3 x=a+d*s.len; const bool h1=contact(x,x_[p],&bindD_[p*nv],0,s.mask,side_[p],false,&touch_[p],bk); d=unit(x-a,d); bool h2=false;
      { Vec3 m=a+d*(s.len*.5f); const Vec3 m0=m; h2=contact(m,m,&bindM_[p*nv],0,s.mask,side_[p],false,&touch_[p],bk); if(h2) d=unit(d*s.len+(m-m0)*2.f,d); }
      if(!h1&&!h2) break; }
    x_[p]=a+d*s.len; s.q=(fromTo(rd,d)*rest).normalized(); pq=s.q; } }
// Lengths of a whole strand at once (tridiagonal solve for the tensions): the root feels the weight and the whip of everything below it whatever the sub-step is.
void SpringBones::tension(const Chain& c){
  constexpr int M=16; Vec3 d[M+2]; float l[M+2], up[M+2]; const int n=std::min(c.n,M); Vec3* x=&x_[(size_t)c.first];
  for(int i=1;i<=n;i++){ const Vec3 e=x[i]-x[i-1]; const float q=length(e); d[i]=q>1e-7f?e*(1.f/q):Vec3{0,-1,0}; l[i]=q-seg_[(size_t)(c.first+i)].len; }
  float off=0; up[0]=0; l[0]=0; for(int i=1;i<=n;i++){ const float m=1.f/((i==1?1.f:2.f)-off*up[i-1]), nx_=i<n?-nx::dot(d[i],d[i+1]):0.f; l[i]=(l[i]-off*l[i-1])*m; up[i]=nx_*m; off=nx_; }
  for(int i=n-1;i>=1;i--) l[i]-=up[i]*l[i+1];
  for(int i=1;i<=n;i++){ x[i]=x[i]-d[i]*l[i]; if(i<n) x[i]=x[i]+d[i+1]*l[i+1]; } }
void SpringBones::backrest(Chain& c){
  if(!rest_.on) return; const Quat R=rotNow_, I=R.conjugate(); for(int i=1;i<=c.n;i++){ Vec3& x=x_[(size_t)(c.first+i)]; const Vec3 l=I.rotate(x)*(1.f/S_); float off=0; if(l.y<rest_.top) off=rest_.wing*std::max(0.f,std::min(1.f,(std::fabs(l.x-rest_.p.x)-rest_.half)/.05f));
    const float d=nx::dot(l-rest_.p,rest_.n)-off; if(d<0) x=x-R.rotate(rest_.n)*(d*S_); } }
void SpringBones::hairSub(float h,float f,bool settle){
  const size_t nv=vs_.size();
  for(size_t k=0;k<nv;k++){ const Vol& v=vol_[k]; VolS& s=vs_[k]; s.a=lerp(v.A0,v.A1,f); const Vec3 b=lerp(v.B0,v.B1,f); s.ab=b-s.a; s.e=lerp(v.E0,v.E1,f); const float l=nx::dot(s.ab,s.ab); s.inv=l>1e-10f?1.f/l:0.f; if(v.torso) s.n=normalize(cross(s.e,s.ab));
    const float g=dt0_>1e-6f?h/dt0_:0.f; s.da=(v.A1-v.A0)*g; s.dab=(v.B1-v.B0)*g-s.da; }
  // ---- forces, prediction, bending
  const float damp=.5f*expStep(h,.4f); for(Chain& c:chain_) if(c.next>=0){ const Chain& o=chain_[(size_t)c.next]; for(int i=1;i<=std::min(c.n,o.n);i++){ Vec3 &A=v_[(size_t)(c.first+i)], &B=v_[(size_t)(o.first+i)]; const Vec3 d=(B-A)*damp; A=A+d; B=B-d; } }
  for(Chain& c:chain_){ const HairParams& P=c.p; const Vec3 r=lerp(c.r0,c.r1,f); const Quat q=nlerp(c.q0,c.q1,f); const float fd=expStep(h,1.f/std::max(1e-3f,settle?12.f:P.damping)), fh=expStep(h,1.f/std::max(1e-3f,P.inertiaLoss));
    const float gu=P.wind*(settle?0.f:1.f)*(.6f+.4f*std::sin(time_*1.1f+c.seed*.35f))*(.65f+.35f*std::sin(time_*3.7f+c.seed*.6f)), wa=time_*.23f+.5f*std::sin(time_*.61f); const Vec3 air=wind_+c.rv*P.shield+Vec3{std::sin(wa)*gu,0,std::cos(wa)*gu};
    x_[(size_t)c.first]=r; v_[(size_t)c.first]=c.rv; Quat pq=q; const float G=P.gravity*h; const Vec3 X=q.rotate(c.lat);
    for(int i=1;i<=c.n;i++){ const size_t p=(size_t)(c.first+i); Seg& s=seg_[p]; Vec3 v=v_[p]; const Vec3 vr=air-v; const float k=(P.dragLin+P.drag*length(vr))*h;
      v=(v+air*k+(Vec3{0,-1,0}+q.rotate(s.support))*G)*(1.f/(1.f+k)); v=v+(v_[p-1]-v)*fd; { const Vec3 e=c.rv-v; v=v+e*fh+X*(nx::dot(e,X)*fh*2.f); } v_[p]=v; x0_[p]=x_[p]; touch_[p].on=false; x_[p]=x_[p]+v*h; }
    tension(c);
    for(int i=1;i<=c.n;i++){ const size_t p=(size_t)(c.first+i); Seg& s=seg_[p]; Vec3 x=x_[p];
      const Quat rest=(pq*s.rest).normalized(); const Vec3 rd=rest.rotate(s.axis); const float w=s.w2*h*h; x=x+(x_[p-1]+rd*s.len-x)*(w/(1.f+w)); x_[p]=x; pq=(fromTo(rd,x-x_[p-1])*rest).normalized(); }
}
  // ---- neighbours of the curtain: soft inside 0.8 .. 1.15 of the modelled gap, stiff outside; strands keep their order across the head
  for(int it=0;it<2;it++) for(Chain& c:chain_) if(c.next>=0){ const Chain& o=chain_[(size_t)c.next]; const float w=sq(2.f*kPi*c.p.couple*h), ks=w/(1.f+w); const Quat Q=nlerp(c.q0,c.q1,f);
    for(int i=1;i<=std::min(c.n,o.n);i++){ Vec3 &A=x_[(size_t)(c.first+i)], &B=x_[(size_t)(o.first+i)]; const Vec3 d=B-A; const float l=length(d), g=gap_[(size_t)(c.first+i)]*S_; if(l<1e-5f||g<1e-4f) continue;
      float e=(l-g)*ks; const float lo=.8f*g, hi=1.15f*g; if(l<lo) e+=(l-lo)*.4f; else if(l>hi) e+=(l-hi)*.6f; Vec3 m=d*(.5f*e/l); const Vec3 gd=Q.rotate(gapDir_[(size_t)(c.first+i)]); const float ord=nx::dot(d,gd)-.45f*g; if(ord<0) m=m+gd*(ord*.25f); A=A+m; B=B-m; } }
  // ---- contact with friction, exact pass, velocities
  const float ih=1.f/h, visc=expStep(h,.12f);
  for(Chain& c:chain_){ Vec3 bv; const Vec3* bk=nullptr;
    if(c.behind){ const VolS& T=vs_[(size_t)topTorso_]; bv=T.n*-1.f; bk=&bv; for(int i=2;i<=c.n;i++){ Vec3& x=x_[(size_t)(c.first+i)]; const float o=nx::dot(x-T.a,T.n)-seg_[(size_t)(c.first+i)].front*S_; if(o>0) x=x-T.n*(o*.6f); } }   // the curtain stays behind the shoulders
    if(nv) for(int i=1;i<=c.n;i++){ const size_t p=(size_t)(c.first+i); contact(x_[p],x0_[p],&bindD_[p*nv],c.p.friction,seg_[p].mask,side_[p],true,&touch_[p],bk); }
    backrest(c); const Quat q1=c.q1; c.q1=nlerp(c.q0,c.q1,f); finish(c); c.q1=q1; backrest(c);
    for(int i=1;i<=c.n;i++){ const size_t p=(size_t)(c.first+i); Vec3 v=(x_[p]-x0_[p])*ih; const Touch& T=touch_[p]; if(T.on){ const float o=nx::dot(v-T.surf*ih,T.n); if(o>0) v=v-T.n*o; const Vec3 t=v-T.surf*ih; v=v-(t-T.n*nx::dot(t,T.n))*visc; }   // no bounce: being pushed out of the body adds no speed
      const Vec3 rel=v-c.rv; const float l=length(rel); if(l>9.f) v=c.rv+rel*(9.f/l); v_[p]=settle?v*.8f:v; } } }
void SpringBones::hairStep(Pose& pose,const BoneXform& root,float dt,bool fresh){
  const Quat R=root.r.normalized(); rotNow_=R; S_=root.s.x; auto W=[&](Vec3 p){ return R.rotate(p*S_); };                                 // positions are kept relative to the root: no precision loss far from the origin
  const Vec3 dr=root.t-lastRoot_; Quat turn{}; bool snap=false; if(!fresh&&std::fabs(anim::dot(R,lastRot_))<.64f&&dt<.12f){ turn=(R*lastRot_.conjugate()).normalized(); snap=true; }   // turned by more than 100° in one frame: carry the strands
  auto carry=[&](Vec3 p){ return snap?turn.rotate(p):p-dr; };
  for(size_t p=0;p<seg_.size();p++){ Seg& s=seg_[p]; if(s.bone<0) continue; s.rest=pose.local[(size_t)s.bone].r; s.len=s.bindLen*S_*g_.s[(size_t)s.bone]; }
  for(Chain& c:chain_){ c.r0=carry(c.r1); c.q0=snap?(turn*c.q1).normalized():c.q1; c.r1=W(g_.p[(size_t)seg_[(size_t)c.first+1].bone]); c.q1=(R*g_.q[(size_t)c.parent]).normalized(); if(!fresh&&length(c.r1-c.r0)>std::max(.6f,25.f*dt)) fresh=true; }
  for(Vol& v:vol_){ v.A0=carry(v.A1); v.B0=carry(v.B1); v.E0=snap?turn.rotate(v.E1):v.E1; const size_t a=(size_t)v.a, b=(size_t)v.b; v.A1=W(g_.p[a]+g_.q[a].rotate(v.oa*g_.s[a])); v.B1=W(g_.p[b]+g_.q[b].rotate(v.ob*g_.s[b])); v.E1=R.rotate(g_.q[a].rotate(v.la));
    const float rr=(std::max(v.ra,v.rb)+std::max(v.wa,v.wb))*S_; const Vec3 e{rr,rr,rr}; v.lo=vmin(vmin(v.A0,v.A1),vmin(v.B0,v.B1))-e; v.hi=vmax(vmax(v.A0,v.A1),vmax(v.B0,v.B1))+e; }
  for(size_t p=0;p<x_.size();p++){ if(!finite(x_[p])||!finite(v_[p])) fresh=true; x_[p]=carry(x_[p]); if(snap) v_[p]=turn.rotate(v_[p]); }
  for(size_t k=0;k<vol_.size();k++){ const Vol& v=vol_[k]; VolS& s=vs_[k]; s.ra=v.ra*S_; s.dr=(v.rb-v.ra)*S_; s.wa=v.wa*S_; s.dw=(v.wb-v.wa)*S_; s.torso=v.torso; s.nape=v.torso||k==1||v.shoulder; s.top=v.torso&&(k+1>=vol_.size()||!vol_[k+1].torso); }
  int n=std::min(substeps(dt),std::max(1,maxSubsteps));
  if(fresh){ for(Vol& v:vol_){ v.A0=v.A1; v.B0=v.B1; v.E0=v.E1; }
    for(Chain& c:chain_){ c.r0=c.r1; c.q0=c.q1; c.rv={}; x_[(size_t)c.first]=c.r1; Quat pq=c.q1; for(int i=1;i<=c.n;i++){ Seg& s=seg_[(size_t)(c.first+i)]; s.mask=~0u; pq=(pq*s.rest).normalized(); x_[(size_t)(c.first+i)]=x_[(size_t)(c.first+i-1)]+pq.rotate(s.axis)*s.len; v_[(size_t)(c.first+i)]={}; } }
    dt0_=1.f; for(int k=0;k<24;k++) hairSub(1.f/120,1.f,true);                                                                 // drape over the first pose
    for(Vec3& v:v_) v={}; }
  else { if(dt>.1f){ const float l=1.f-.1f/dt; for(Chain& c:chain_){ const Vec3 m=(c.r1-c.r0)*l; for(int i=0;i<=c.n;i++) x_[(size_t)(c.first+i)]=x_[(size_t)(c.first+i)]+m; c.r0=c.r0+m; c.q0=nlerp(c.q0,c.q1,l); }        // frame spike: only the last 0.1 s is simulated
      for(Vol& v:vol_){ v.A0=lerp(v.A0,v.A1,l); v.B0=lerp(v.B0,v.B1,l); v.E0=lerp(v.E0,v.E1,l); } dt=.1f; }
    if(dt<1e-5f) n=0; dt0_=dt;
    for(Chain& c:chain_){ if(n) c.rv=(c.r1-c.r0)*(1.f/dt);
      const Vec3 grow=Vec3{1,1,1}*((.045f+c.p.thickness+c.p.spread)*unit_*S_); Vec3 lo=vmin(c.r0,c.r1), hi=vmax(c.r0,c.r1);                                                                     // volumes within reach of each segment during this frame
      for(int i=1;i<=c.n;i++){ Seg& s=seg_[(size_t)(c.first+i)]; const Vec3 p=x_[(size_t)(c.first+i)], q=p+v_[(size_t)(c.first+i)]*dt, l=vmin(p,q), u=vmax(p,q), a=vmin(lo,l)-grow, b=vmax(hi,u)+grow; lo=l; hi=u; s.mask=0;
        for(size_t k=0;k<vol_.size();k++){ const Vol& v=vol_[k]; if(v.lo.x<b.x&&v.hi.x>a.x&&v.lo.y<b.y&&v.hi.y>a.y&&v.lo.z<b.z&&v.hi.z>a.z) s.mask|=1u<<k; } } }
    const float h=n?dt/(float)n:0.f; for(int k=1;k<=n;k++) hairSub(h,(float)k/(float)n,false);
    if(!n){ for(size_t k=0;k<vol_.size();k++){ const Vol& v=vol_[k]; VolS& s=vs_[k]; s.a=v.A1; s.ab=v.B1-v.A1; s.e=v.E1; const float l=nx::dot(s.ab,s.ab); s.inv=l>1e-10f?1.f/l:0.f; if(v.torso) s.n=normalize(cross(s.e,s.ab)); } for(Chain& c:chain_){ x_[(size_t)c.first]=c.r1; finish(c); } } }
  for(Chain& c:chain_){ Quat pq=c.q1; for(int i=1;i<=c.n;i++){ const Seg& s=seg_[(size_t)(c.first+i)]; const Quat l=(pq.conjugate()*s.q).normalized(); pose.local[(size_t)s.bone].r=l; maxAngle_=std::max(maxAngle_,std::acos(std::max(-1.f,std::min(1.f,nx::dot(l.rotate(s.axis),s.rest.rotate(s.axis)))))*180.f/kPi); pq=s.q; } } }
float SpringBones::penetration()const{
  float worst=-1.f; const size_t nv=vs_.size();
  for(const Chain& c:chain_) for(int i=1;i<=c.n;i++) for(int h=0;h<2;h++){ const size_t p=(size_t)(c.first+i); const Vec3 x=h?(x_[p]+x_[p-1])*.5f:x_[p]; const float* m=h?&bindM_[p*nv]:&bindD_[p*nv];
    for(size_t k=0;k<nv;k++){ const VolS& V=vs_[k]; const Vec3 d=x-V.a; const float t=clamp01(nx::dot(d,V.ab)*V.inv), w=V.wa+V.dw*t; Vec3 y=d-V.ab*t; const float s=w>0?nx::dot(y,V.e):0.f; if(w>0) y=y-V.e*std::max(-w,std::min(w,s));
      const float own=vol_[k].arm?std::min(m[k],c.p.thickness*unit_):m[k];   // the room kept for the edge of the lock is not the arm yet
      const float r=std::max(0.f,V.ra+V.dr*t+own*S_); float in=r-length(y); if(c.behind&&V.torso&&t>0&&t<1&&std::fabs(s)<w&&nx::dot(y,V.n)>0) in=r+length(y); worst=std::max(worst,in); } }   // on the wrong side of the back counts as inside
  return worst; }
}
