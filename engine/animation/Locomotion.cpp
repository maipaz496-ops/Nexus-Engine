#include "Locomotion.h"
namespace nx::anim {
namespace { float wrapPi(float a){ while(a>kPi) a-=2*kPi; while(a<-kPi) a+=2*kPi; return a; } float clampf(float v,float a,float b){ return std::max(a,std::min(b,v)); }
float smooth(float a,float b,float x){ const float t=clamp01((x-a)/(b-a)); return t*t*(3-2*t); }
const char* kNames[]={"Idle","IdleB","Loco","RunStop","JumpUp","Air","Fall","LandSoft","LandHard","LandRun"};
constexpr float kStartPhase=.72f; }                     // the left foot passes under the body: what a standing character lifts first
const char* Locomotion::name(St s){ return kNames[s]; }
Locomotion::Locomotion(const Skeleton& sk,const LocoDesc& d):sk_(sk),d_(d){
  hips_=humanBone(sk,"Hips"); chest_=humanBone(sk,"Spine2"); neck_=humanBone(sk,"Neck"); head_=humanBone(sk,"Head"); const char* S[2]={"Left","Right"};
  ok_=hips_>=0&&chest_>=0&&neck_>=0&&head_>=0;
  for(int i=0;i<2;i++){ up_[i]=humanBone(sk,std::string(S[i])+"UpLeg"); lo_[i]=humanBone(sk,std::string(S[i])+"Leg"); an_[i]=humanBone(sk,std::string(S[i])+"Foot"); ok_=ok_&&up_[i]>=0&&lo_[i]>=0&&an_[i]>=0; }
  if(ok_){ Pose b; b.setBind(sk); g_.compute(sk,b); headBind_=g_.q[(size_t)head_]; } }
void Locomotion::go(Animator& an,St s,float fade,float phase){ if(st_==s&&!first_) return; an.crossFadeToState(0,kNames[s],fade,phase); st_=s; stT_=0; if(s==Idle||s==IdleB) idleT_=0; }
void Locomotion::drive(Animator& an,const LocomotionInput& in){
  if(away_) return;
  auto done=[&]{ return !an.inTransition()&&an.finished(); };
  in_=in; const float dt=in.dt;
  if(first_){ pGait_=an.paramIndex("Gait"); pRate_=an.paramIndex("LocoRate"); pLand_=an.paramIndex("LandRate"); yaw_=in.bodyYaw; first_=false; }
  if(dt<=0.f) return;
  // ---- measured motion
  const float raw=std::sqrt(in.velocity.x*in.velocity.x+in.velocity.z*in.velocity.z), old=s_; s_+=(raw-s_)*expStep(dt,.045f); if(s_<.01f) s_=0;
  a_+=(clampf((s_-old)/dt,-25.f,25.f)-a_)*expStep(dt,.08f); const float yr=clampf(wrapPi(in.bodyYaw-yaw_)/dt,-10.f,10.f); yaw_=in.bodyYaw; yawRate_+=(yr-yawRate_)*expStep(dt,.10f);
  lat_=s_*yawRate_; peak_=std::max(s_,peak_*std::exp(-dt/.8f)); stT_+=dt;
  // ---- gait: standing pose (shorter steps) -1 .. walk 0 .. run 1 .. sprint 2, playback rate so that the planted foot moves back at exactly the travel speed
  const float g=s_<1.f?-(1.f-s_)*.5f:(s_<2.7f?smooth(1.9f,2.7f,s_):1.f+clamp01((s_-d_.run-.2f)/(d_.sprint-d_.run-.2f)));
  { const float ws=std::max(0.f,-g), ww=g<0?1.f-ws:std::max(0.f,1.f-g), wp=std::max(0.f,g-1.f), wr=g>0?1.f-ww-wp:0.f;
    const float D=ws*d_.walkT+ww*d_.walkT+wr*d_.runT+wp*d_.sprintT, S=ww*d_.walkT*d_.walk+wr*d_.runT*d_.run+wp*d_.sprintT*d_.sprint; rate_=clampf(s_*D/std::max(.1f,S),.35f,1.7f); }
  an.setFloat(pGait_,g); an.setFloat(pRate_,rate_); an.setFloat(pLand_,clampf(s_/d_.run,.8f,1.5f));
  // ---- states
  const float vy=in.velocity.y; const bool air=in.character&&!in.grounded&&!in.swimming; const bool inAir=st_==JumpUp||st_==Air||st_==Fall;
  if(air){ airT_+=dt; minVy_=std::min(minVy_,vy);
    if(!inAir){ if(vy>1.5f) go(an,JumpUp,.07f); else if(airT_>.16f||vy<-3.f) go(an,Fall,.22f); }                       // short drops (kerbs, steps) keep the ground clip
    else if(st_!=Fall&&vy<-1.f) go(an,Fall,.30f); else if(st_==JumpUp&&done()) go(an,Air,.10f); }
  else { const float impact=-minVy_, t=airT_; airT_=0; minVy_=0;
    if(inAir){                                                                                                           // touch down
      if(s_>1.9f){ go(an,LandRun,.07f); dipV_-=clampf((impact-4.5f)*.22f,0.f,1.3f); }
      else if(s_>.45f){ go(an,Loco,.14f,0.f); dipV_-=clampf(impact*.22f,.2f,1.5f); }
      else if(impact>7.8f) go(an,LandHard,.06f); else if(impact>1.8f||t>.3f) go(an,LandSoft,.07f); else go(an,Idle,.2f); }
    else { const bool moving=s_>.28f&&a_>-1.f;
      switch(st_){
        case Idle: idleT_+=dt; if(moving) go(an,Loco,.17f,kStartPhase); else if(idleT_>nextVar_){ go(an,IdleB,.35f); var_++; nextVar_=9.f+(float)((var_*5)%7); } break;
        case IdleB: if(moving) go(an,Loco,.17f,kStartPhase); else if(done()) go(an,Idle,.30f); break;
        case Loco: if(s_<1.7f&&peak_>2.5f&&a_<-5.f) go(an,RunStop,.17f,.12f); else if(s_<.40f&&a_<-.5f) go(an,Idle,.26f); else if(s_<.06f&&stT_>.2f) go(an,Idle,.26f); break;
        case RunStop: peak_=s_; if(s_>.5f&&a_>1.5f) go(an,Loco,.22f,.30f); else if(done()) go(an,Idle,.15f); break;
        case LandSoft: if(s_>.5f) go(an,Loco,.18f,kStartPhase); else if(done()) go(an,Idle,.15f); break;
        case LandHard: if(s_>.6f&&stT_>.25f) go(an,Loco,.25f,kStartPhase); else if(done()) go(an,Idle,.2f); break;
        case LandRun: if(s_<1.2f) go(an,RunStop,.15f,.12f); else if(done()) go(an,Loco,.10f,d_.landRunPhase); break;
        default: go(an,Idle,.2f); } } }
  // ---- targets of the procedural layer
  const bool gr=!air; const float k=expStep(dt,.17f); leanP_+=((gr?clampf(a_*.85f,-5.5f,7.f):0.f)*kPi/180.f-leanP_)*k; leanR_+=((gr?clampf(lat_*.9f,-8.5f,8.5f):0.f)*kPi/180.f-leanR_)*k;
  float ly=0,lp=0,lw=0; if(in.hasView&&length(in.viewDir)>.1f){ const float wy=wrapPi(std::atan2(in.viewDir.x,in.viewDir.z)-in.bodyYaw), l=length(in.viewDir); const float aw=std::fabs(wy)*180.f/kPi;
    ly=clampf(wy,-.95f,.95f); lp=clampf(std::asin(clampf(in.viewDir.y/l,-1.f,1.f))*.35f+.05f,-.22f,.30f); lw=(1.f-smooth(105.f,150.f,aw))*(st_==Idle?.75f:st_==Loco?.45f:st_==IdleB?.0f:.25f); }
  lookY_+=(ly-lookY_)*expStep(dt,.22f); lookP_+=(lp-lookP_)*expStep(dt,.22f); lookW_+=(lw-lookW_)*expStep(dt,.25f);
  { const int n=std::max(1,(int)std::ceil(dt*90.f)); const float h=dt/(float)n; for(int i=0;i<n;i++){ dipV_+=(-190.f*dip_-20.f*dipV_)*h; dip_+=dipV_*h; } dip_=clampf(dip_,-.22f,.02f); }
  const bool stand=footIK&&gr&&s_<.5f; ikW_+=((stand?1.f:0.f)-ikW_)*expStep(dt,.10f);
  for(int i=0;i<2;i++){ const float want=stand&&in.footHit[i]?clampf(in.footGround[i],-.24f,.24f):0.f; off_[i]+=(want-off_[i])*expStep(dt,.09f); } }
void Locomotion::leg(Pose& p,int s,Vec3 T){
  const size_t A=(size_t)up_[s],B=(size_t)lo_[s],E=(size_t)an_[s]; const Vec3 a=g_.p[A],b=g_.p[B],e=g_.p[E]; const Quat qe=g_.q[E]; const float l1=length(b-a),l2=length(e-b); Vec3 d=T-a; float L=length(d); if(L<1e-4f||l1<1e-4f||l2<1e-4f) return;
  const Vec3 u=d*(1.f/L); L=clampf(L,std::fabs(l1-l2)+.02f,(l1+l2)*.9985f); Vec3 k=b-a; k=k-u*nx::dot(k,u); float kl=length(k); if(kl<2e-3f){ k=g_.q[(size_t)hips_].rotate({0,0,1}); k=k-u*nx::dot(k,u); kl=length(k); } k=k*(1.f/std::max(1e-6f,kl));
  const float x=(l1*l1-l2*l2+L*L)/(2.f*L), h=std::sqrt(std::max(0.f,l1*l1-x*x)); const Vec3 K=a+u*x+k*h, F=a+u*L;
  const Quat qa=(fromTo(b-a,K-a)*g_.q[A]).normalized(); p.local[A].r=(g_.parentQ(sk_,up_[s]).conjugate()*qa).normalized(); g_.compute(sk_,p,up_[s]);
  const Quat qb=(fromTo(g_.p[E]-g_.p[B],F-g_.p[B])*g_.q[B]).normalized(); p.local[B].r=(qa.conjugate()*qb).normalized(); p.local[E].r=(qb.conjugate()*qe).normalized(); g_.compute(sk_,p,lo_[s]); }
void Locomotion::post(Pose& p){
  if(!ok_||away_||p.size()!=sk_.boneCount()) return; const float dt=in_.dt; g_.compute(sk_,p);
  auto world=[&](int b,const Quat& r){ p.local[(size_t)b].r=(g_.parentQ(sk_,b).conjugate()*(r*g_.q[(size_t)b])).normalized(); };
  const Quat hipPar=g_.parentQ(sk_,hips_); const Vec3 par=sk_.parentOf(hips_)>=0?g_.p[(size_t)sk_.parentOf(hips_)]:Vec3{};
  auto setHips=[&](Vec3 m){ p.local[(size_t)hips_].t=hipPar.conjugate().rotate(m-par); };
  // ---- lean: the whole body tips about the ground under it
  if(std::fabs(leanP_)+std::fabs(leanR_)>1e-4f){ const Quat L=Quat::fromAxisAngle({0,0,1},-leanR_)*Quat::fromAxisAngle({1,0,0},leanP_); setHips(L.rotate(g_.p[(size_t)hips_])); world(hips_,L); g_.compute(sk_,p); }
  // ---- head towards the view, neck and chest take their share; most of the lean is taken back so the head stays level
  { const Vec3 f=(g_.q[(size_t)head_]*headBind_.conjugate()).rotate({0,0,1}); const float cy=std::atan2(f.x,f.z), cp=std::asin(clampf(f.y,-1.f,1.f)); const float dy=wrapPi(lookY_-cy)*lookW_, dp=(lookP_-cp)*lookW_;
    if(std::fabs(dy)+std::fabs(dp)>1e-4f){ const struct { int b; float y, p; } S[3]={{chest_,.16f,.0f},{neck_,.36f,.4f},{head_,.48f,.6f}};
      for(const auto& s:S){ const float ya=cy+dy*.5f; const Vec3 right{std::cos(ya),0,-std::sin(ya)}; world(s.b,Quat::fromAxisAngle({0,1,0},dy*s.y)*Quat::fromAxisAngle(right,-dp*s.p)); g_.compute(sk_,p,s.b); } } }
  // ---- legs
  Vec3 ank[2]={g_.p[(size_t)an_[0]],g_.p[(size_t)an_[1]]}; const Quat R=in_.root.r; const float S=in_.root.s.x;
  for(int i=0;i<2;i++){ const Vec3 w=in_.root.t+R.rotate(ank[i]*S); float want=0; if(haveFoot_&&dt>1e-4f&&in_.grounded&&(st_==Idle||st_==RunStop||st_==LandSoft)&&ank[i].y<.16f){ const Vec3 v=(w-footW_[i])*(1.f/dt); want=clampf((std::sqrt(v.x*v.x+v.z*v.z)-.25f)*.035f,0.f,.05f); }
    footW_[i]=w; lift_[i]+=(want-lift_[i])*expStep(dt,want>lift_[i]?.03f:.07f); foot_[i]=ank[i]; } haveFoot_=true;
  const float o0=off_[0]*ikW_, o1=off_[1]*ikW_, drop=std::min(0.f,std::min(o0,o1))+dip_;
  if(std::fabs(drop)+std::fabs(o0)+std::fabs(o1)+lift_[0]+lift_[1]<5e-4f) return;
  setHips(g_.p[(size_t)hips_]+Vec3{0,drop,0}); g_.compute(sk_,p,hips_); const float o[2]={o0,o1};
  if(in_.grounded||!in_.character) for(int i=0;i<2;i++) leg(p,i,ank[i]+Vec3{0,o[i]+lift_[i],0}); }
}
