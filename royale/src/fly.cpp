#include "fly.h"
namespace royale {
using namespace nx::anim;
namespace { Quat mixQ(const Quat& a,Quat b,float t){ if(a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w<0) b={-b.x,-b.y,-b.z,-b.w}; return Quat{a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t,a.w+(b.w-a.w)*t}.normalized(); } Vec3 lerp3(Vec3 a,Vec3 b,float t){ return a+(b-a)*t; } }
void FlyPose::setup(const Skeleton& sk){
  sk_=&sk; Pose b; b.setBind(sk); g_.compute(sk,b); const char* T[6]={"Hips","Spine","Spine1","Spine2","Neck","Head"}; ok_=true; for(size_t i=0;i<6;i++){ trunk_[i]=humanBone(sk,T[i]); ok_=ok_&&trunk_[i]>=0; if(ok_) bindQ_[i]=g_.q[(size_t)trunk_[i]]; }
  const char* S[2]={"Right","Left"}; const char* L[4][2]={{"Arm","ForeArm"},{"ForeArm","Hand"},{"UpLeg","Leg"},{"Leg","Foot"}}; for(size_t i=0;i<2;i++) for(size_t k=0;k<4;k++){ Limb& l=limb_[i][k]; l.b=humanBone(sk,std::string(S[i])+L[k][0]); const int to=humanBone(sk,std::string(S[i])+L[k][1]); if(l.b<0||to<0){ ok_=false; return; } l.bind=normalize(g_.p[(size_t)to]-g_.p[(size_t)l.b]); l.q=g_.q[(size_t)l.b]; } if(!ok_) trunk_[3]=-1; }
void FlyPose::pose(Pose& p,const FlyIn& in){
  if(!ok_) return; const bool on=in.fall||in.chute; const float dt=in.dt; w_+=((on?1.f:0.f)-w_)*expStep(dt,on?.10f:.09f); if(!on&&w_<.02f){ w_=0; return; } if(on&&w_<.12f) fall_=in.fall?1.f:0.f; if(on) fall_+=((in.fall?1.f:0.f)-fall_)*expStep(dt,.22f); dive_+=(in.dive-dive_)*expStep(dt,.15f); time_+=dt; const float t=time_, f=fall_, d=dive_;
  const Quat body=Quat::fromAxisAngle({0,0,1},in.bank*(f>.5f?1.1f:.8f))*Quat::fromAxisAngle({1,0,0},(1.42f+.62f*d)*f+(.06f+in.pitch*.6f)*(1-f)+.02f*std::sin(t*2.3f));
  const auto set=[&](int b,const Quat& q){ p.local[(size_t)b].r=mixQ(p.local[(size_t)b].r,(g_.parentQ(*sk_,b).conjugate()*q).normalized(),w_); g_.compute(*sk_,p,b); }; g_.compute(*sk_,p);
  // the back arches in the fall and the head looks ahead
  const float arch[6]={0,-.05f,-.12f,-.18f,-.50f,-.92f}, hang[6]={0,.03f,.05f,.04f,.10f,.20f}; for(size_t i=0;i<6;i++){ const float a=arch[i]*(1-.45f*d)*f+hang[i]*(1-f); set(trunk_[i],body*Quat::fromAxisAngle({1,0,0},a)*bindQ_[i]); }
  for(size_t i=0;i<2;i++){ const float s=i?1.f:-1.f, n=.045f*std::sin(t*11.f+(float)i*2.1f)*f, m=.05f*std::sin(t*1.7f+(float)i*3.f)*(1-f); const Vec3 open[4]={{s*.88f,.22f+n,-.34f},{s*.42f,.80f,-.34f+n},{s*.12f,-.96f,.10f+n},{s*.16f,-.60f,-.76f+n}}, dart[4]={{s*.46f,-.80f,-.36f+n},{s*.24f,-.94f,-.18f},{s*.09f,-.99f,.05f},{s*.05f,-.97f,-.22f+n}}, held[4]={{s*.62f,.66f,.36f},{s*-.16f,.96f,.10f},{s*.13f,-.95f,.24f+m},{s*.05f,-.95f,-.30f+m}};
    for(size_t k=0;k<4;k++){ const Limb& l=limb_[i][k]; const Vec3 to=normalize(lerp3(held[k],lerp3(open[k],dart[k],d),f)); set(l.b,(body*fromTo(l.bind,to)*l.q).normalized()); } } }
}
