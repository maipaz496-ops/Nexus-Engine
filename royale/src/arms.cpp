#include "arms.h"
namespace royale {
using namespace nx::anim;
namespace {
Quat basis(Vec3 x,Vec3 y,Vec3 z){                                            // the rotation that takes the axes to x, y, z
  const float m[3][3]={{x.x,y.x,z.x},{x.y,y.y,z.y},{x.z,y.z,z.z}}, t=m[0][0]+m[1][1]+m[2][2]; Quat q;
  if(t>0){ const float s=std::sqrt(t+1)*2; q={(m[2][1]-m[1][2])/s,(m[0][2]-m[2][0])/s,(m[1][0]-m[0][1])/s,.25f*s}; } else if(m[0][0]>m[1][1]&&m[0][0]>m[2][2]){ const float s=std::sqrt(1+m[0][0]-m[1][1]-m[2][2])*2; q={.25f*s,(m[0][1]+m[1][0])/s,(m[0][2]+m[2][0])/s,(m[2][1]-m[1][2])/s}; }
  else if(m[1][1]>m[2][2]){ const float s=std::sqrt(1+m[1][1]-m[0][0]-m[2][2])*2; q={(m[0][1]+m[1][0])/s,.25f*s,(m[1][2]+m[2][1])/s,(m[0][2]-m[2][0])/s}; } else { const float s=std::sqrt(1+m[2][2]-m[0][0]-m[1][1])*2; q={(m[0][2]+m[2][0])/s,(m[1][2]+m[2][1])/s,.25f*s,(m[1][0]-m[0][1])/s}; } return q.normalized(); }
Quat frame(Vec3 f,Vec3 n){ f=normalize(f); n=normalize(n-f*dot(n,f)); return basis(n,f,cross(n,f)); }      // hand: x out of the palm, y along the fingers
Quat mix(const Quat& a,Quat b,float t){ if(a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w<0) b={-b.x,-b.y,-b.z,-b.w}; return Quat{a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t,a.w+(b.w-a.w)*t}.normalized(); }
Vec3 mix(Vec3 a,Vec3 b,float t){ return a+(b-a)*t; } float ease(float t){ t=std::clamp(t,0.f,1.f); return t*t*(3-2*t); }
Quat yawPitch(float y,float p){ return Quat::fromAxisAngle({0,1,0},y)*Quat::fromAxisAngle({1,0,0},-p); }           // +z to a direction; p up
}
void Arms::setup(const Skeleton& sk){
  sk_=&sk; Pose b; b.setBind(sk); g_.compute(sk,b); const char* S[2]={"Right","Left"}; Side* s[2]={&r_,&l_}; ok_=true;
  for(int i=0;i<2;i++){ const std::string n=S[i]; Side& q=*s[i]; q.shoulder=humanBone(sk,n+"Shoulder"); q.arm=humanBone(sk,n+"Arm"); q.fore=humanBone(sk,n+"ForeArm"); q.hand=humanBone(sk,n+"Hand"); const int mid=humanBone(sk,n+"HandMiddle1"), ix=humanBone(sk,n+"HandIndex1"), pk=humanBone(sk,n+"HandPinky1"); if(q.arm<0||q.fore<0||q.hand<0||mid<0||ix<0||pk<0){ ok_=false; return; }
    const auto P=[&](int k){ return g_.p[(size_t)k]; }; q.handBind=g_.q[(size_t)q.hand]; q.fingers=normalize(P(mid)-P(q.hand)); const Vec3 side=normalize(P(ix)-P(pk)); q.palm=normalize(i==0?cross(side,q.fingers):cross(q.fingers,side)); q.thumb=side;
    const Vec3 axis=normalize(cross(q.fingers,q.palm)); for(const char* f:{"Index","Middle","Ring","Pinky","Thumb"}){ float a=0; const bool th=f[0]=='T'; Quat up=q.handBind; for(int j=1;j<=3;j++){ const int k=humanBone(sk,n+"Hand"+f+std::to_string(j)); if(k<0) continue; const float trigger=i==0&&f[0]=='I'?.62f:1.f; a+=th?(j==1?.15f:.42f):(j==1?.95f:1.15f)*trigger; const Quat now=(Quat::fromAxisAngle(th?normalize(cross(q.fingers,q.palm*.5f-side)):axis,a)*g_.q[(size_t)k]).normalized(); q.closed.push_back({k,(up.conjugate()*now).normalized()}); up=now; } } }
  const char* sp[3]={"Spine","Spine1","Spine2"}; for(int i=0;i<3;i++){ spine_[i]=humanBone(sk,sp[i]); ok_=ok_&&spine_[i]>=0; } neck_=humanBone(sk,"Neck"); head_=humanBone(sk,"Head"); ok_=ok_&&neck_>=0&&head_>=0; if(ok_){ headBind_=g_.q[(size_t)head_]; chestBind_=g_.q[(size_t)spine_[2]]; } }
void Arms::reach(Pose& p,const Side& s,Vec3 T,const Quat& hand,Vec3 pole,float w){
  if(w<=0) return; const size_t A=(size_t)s.arm, B=(size_t)s.fore, E=(size_t)s.hand; const Quat keep[3]={p.local[A].r,p.local[B].r,p.local[E].r}; const Vec3 a=g_.p[A], b=g_.p[B], e=g_.p[E]; const float l1=length(b-a), l2=length(e-b); Vec3 d=T-a; float L=std::max(1e-3f,length(d)); const Vec3 u=d*(1.f/L); L=std::clamp(L,std::fabs(l1-l2)+.03f,(l1+l2)*.995f);
  Vec3 k=pole-u*dot(pole,u); k=k*(1.f/std::max(1e-4f,length(k))); const float x=(l1*l1-l2*l2+L*L)/(2*L), h=std::sqrt(std::max(0.f,l1*l1-x*x)); const Vec3 K=a+u*x+k*h, F=a+u*L;
  const Quat qa=(fromTo(b-a,K-a)*g_.q[A]).normalized(); p.local[A].r=(g_.parentQ(*sk_,s.arm).conjugate()*qa).normalized(); g_.compute(*sk_,p,s.arm); const Quat qb=(fromTo(g_.p[E]-g_.p[B],F-g_.p[B])*g_.q[B]).normalized(); p.local[B].r=(qa.conjugate()*qb).normalized(); p.local[E].r=(qb.conjugate()*hand).normalized();
  if(w<1){ p.local[A].r=mix(keep[0],p.local[A].r,w); p.local[B].r=mix(keep[1],p.local[B].r,w); p.local[E].r=mix(keep[2],p.local[E].r,w); } for(const auto& f:s.closed) p.local[(size_t)f.first].r=mix(p.local[(size_t)f.first].r,f.second,w); g_.compute(*sk_,p,s.arm); }
void Arms::pose(Pose& p,const ArmsIn& in){
  if(!ok_) return; const float dt=in.dt; ready_+=((in.ready?1.f:0.f)-ready_)*expStep(dt,in.ready?.035f:.16f); item_=in.item; const int hold=in.item>=0?kArms[in.item].hold:0; held_+=((hold?1.f:0.f)-held_)*expStep(dt,.08f); kick_=std::max(in.kick,kick_*std::exp(-dt/.05f)); g_.compute(*sk_,p);
  const auto world=[&](int b,const Quat& q){ p.local[(size_t)b].r=(g_.parentQ(*sk_,b).conjugate()*(q*g_.q[(size_t)b])).normalized(); g_.compute(*sk_,p,b); };
  const float w=ready_*held_, aimYaw=std::atan2(in.aim.x,in.aim.z), aimPitch=std::asin(std::clamp(in.aim.y/std::max(1e-3f,length(in.aim)),-1.f,1.f)), blade=hold==1?-.50f:hold==3?.0f:-.12f;
  // ---- the trunk: where the chest looks now, and how far it has to go
  { const Vec3 f=(g_.q[(size_t)spine_[2]]*chestBind_.conjugate()).rotate({0,0,1}); const float now=std::atan2(f.x,f.z), rest=in.turn, want=rest+(std::remainder(aimYaw+blade-now,2*kPi)-rest)*w; const Vec3 side{std::cos(aimYaw),0,-std::sin(aimYaw)}; const float share[3]={.40f,.32f,.28f}; for(int i=0;i<3;i++) world(spine_[i],Quat::fromAxisAngle({0,1,0},want*share[i])*Quat::fromAxisAngle({1,0,0},in.lean*(1-w)*share[i])*Quat::fromAxisAngle(side,-aimPitch*w*.62f*share[i])); }
  back_.t=g_.p[(size_t)spine_[2]]; back_.r=(g_.q[(size_t)spine_[2]]*chestBind_.conjugate()).normalized(); if(in.lean>0&&w<.99f) for(int b:{neck_,head_}) world(b,Quat::fromAxisAngle({1,0,0},-in.lean*.40f*(1-w))); if(!hold) return;
  { const Quat look=yawPitch(aimYaw,aimPitch*.92f)*Quat::fromAxisAngle({0,0,1},hold==1?.16f:.0f); for(const auto& [b,k]:{std::pair{neck_,.42f},std::pair{head_,1.f}}){ const Quat to=(look*headBind_).normalized(), d=(to*g_.q[(size_t)head_].conjugate()).normalized(); world(b,mix(Quat{},d,k*w)); } }
  // ---- the weapon
  const ArmInfo& W=kArms[in.item]; const Vec3 S=g_.p[(size_t)r_.arm], C=(S+g_.p[(size_t)l_.arm])*.5f; const Quat A=yawPitch(aimYaw,aimPitch+kick_*.055f); const Vec3 cf=back_.r.rotate({0,0,1}); const float body=std::atan2(cf.x,cf.z);
  Quat R1=A, R0; Vec3 G1, G0; const float roll=hold==1&&in.reload>0?std::sin(std::min(1.f,in.reload)*kPi):0.f;
  if(hold==1){ G1=S+A.rotate({.050f,.085f,.330f-.045f*kick_}); const Quat B=Quat::fromAxisAngle({0,1,0},body); R0=B*yawPitch(.95f,-.55f)*Quat::fromAxisAngle({0,0,1},-.25f); G0=S+B.rotate({.035f,-.335f,.185f}); }
  else if(hold==2){ G1=C+A.rotate({-.02f,.115f,.43f-.04f*kick_}); const Quat B=Quat::fromAxisAngle({0,1,0},body); R0=B*yawPitch(.10f,-1.15f); G0=S+B.rotate({-.03f,-.47f,.17f}); }
  else { const Quat B=Quat::fromAxisAngle({0,1,0},body); const float s=in.swing; R0=B*yawPitch(.35f,-.45f); G0=S+B.rotate({-.03f,-.40f,.24f}); const float out=s<.35f?ease(s/.35f):ease((1-s)/.65f); R1=yawPitch(aimYaw,aimPitch); G1=S+R1.rotate({.02f+.13f*out,-.16f+.14f*out,.20f+.36f*out}); }      // a straight punch
  const float t=hold==3?1.f:std::max(ready_,in.reload>0?.55f*ease(std::min(1.f,in.reload*6.f)):0.f); Quat R=mix(R0,R1,t); Vec3 G=mix(G0,G1,t); if(roll>0){ R=R*Quat::fromAxisAngle({0,0,1},-.42f*roll)*Quat::fromAxisAngle({1,0,0},-.20f*roll); G.y-=.05f*roll; }
  // ---- changing arms: the hand goes over the shoulder to the back (the pistol: to the hip) and comes with the other one
  const float away=in.draw>0&&hold!=3?ease(1.f-std::fabs(in.draw*2.f-1.f)*1.06f+.06f):0.f; if(away>0){ const Quat B=Quat::fromAxisAngle({0,1,0},body); const Vec3 out=hold==2?S+B.rotate({-.06f,-.50f,-.10f}):S+B.rotate({.03f,.20f,-.17f}); const Quat Ro=hold==2?B*yawPitch(0,-1.35f):B*yawPitch(.25f,-1.15f)*Quat::fromAxisAngle({0,0,1},.5f); const Vec3 mid=hold==2?S+B.rotate({-.10f,-.38f,.12f}):S+B.rotate({-.20f,.10f,.16f}); const float a=away, b=1-a; G=G*(b*b)+mid*(2*a*b)+out*(a*a); R=mix(R,Ro,a); }
  G.y=std::max(G.y,.10f); gun_.r=R; gun_.t=G; gun_.s={1,1,1};
  // ---- right hand on the grip, left hand under the barrel (or on the magazine, or on its way to the pouch)
  const auto grab=[&](const Side& s,Vec3 at,Vec3 fingers,Vec3 palm,Vec3 pole,float k){ const Vec3 f=normalize(R.rotate(fingers)), n=normalize(R.rotate(palm)), n1=normalize(n-f*dot(n,f)); const Quat q=(frame(f,n1)*frame(s.fingers,s.palm).conjugate()*s.handBind).normalized(); reach(p,s,at-f*.072f-n1*.028f,q,pole,k); };
  const Vec3 r{-std::cos(body),0,std::sin(body)}; const bool blade3=hold==3; grab(r_,G+(blade3?R.rotate({0,0,-.005f}):Vec3{}),blade3?Vec3{.05f,0,1}:Vec3{.12f,-.38f,1.f},blade3?Vec3{0,-1,0}:Vec3{1,0,0},r*.55f+Vec3{0,-1,0}-cf*.25f,held_);
  if(hold==1||hold==2){ const Vec3 fore=G+R.rotate({W.left[0],W.left[1],W.left[2]}), mag=G+R.rotate({W.mag[0],W.mag[1]-.03f,W.mag[2]}), pouch=g_.p[(size_t)l_.arm]+Vec3{0,-.50f,0}+cf*.12f-r*.02f; Vec3 to=fore; const float q=in.reload; if(q>0) to=q<.18f?mix(fore,mag,ease(q/.18f)):q<.42f?mix(mag,pouch,ease((q-.18f)/.24f)):q<.70f?mix(pouch,mag,ease((q-.42f)/.28f)):q<.80f?mag:mix(mag,fore,ease((q-.80f)/.20f));
    const float k=(1.f-std::min(1.f,away*2.2f))*(hold==1?held_:held_*std::max(ease((ready_-.35f)/.5f),q>0?1.f:0.f)); if(hold==1) grab(l_,to+R.rotate({0,.006f,0}),{-.50f,.22f,.84f},{-.30f,.95f,.05f},r*-.45f+Vec3{0,-1,0},k); else grab(l_,to,{-.35f,-.25f,.90f},{-.95f,.1f,-.2f},r*-.6f+Vec3{0,-1,0},k); } }
}
