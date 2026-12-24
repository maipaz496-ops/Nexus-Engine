// Blinks, glances and smile on the face_* bones (engine/animation/FaceLife). Host only, no GPU.
#include "MockDevice.h"
#include "../engine/animation/FaceLife.h"
#include <chrono>
using namespace nx; using namespace nx::anim;
int fails=0;
static Skeleton head(bool face){ Skeleton s; BoneXform h; h.t={0,1.5f,0}; const int b=s.addBone("mixamorig:Head",-1,h); if(!face) return s;
  for(int i=0;i<2;i++){ const float x=i?-1.f:1.f; const std::string n=i?"R":"L"; BoneXform e; e.t={.039f*x,.09f,.07f}; e.r=Quat::fromAxisAngle({0,1,0},.2f*x); s.addBone("face_lid_"+n,b,e); e.r={}; s.addBone("face_eye_"+n,b,e); e.t={.024f*x,.02f,.09f}; s.addBone("face_mouth_"+n,b,e); }
  return s; }
static float turn(const Quat& a,const Quat& b){ const Quat q=a.conjugate()*b; return 2.f*std::asin(std::min(1.f,std::sqrt(q.x*q.x+q.y*q.y+q.z*q.z))); }
int main(){
  const Skeleton sk=head(true), bare=head(false); Pose bind; bind.setBind(sk); BoneXform root;
  { FaceLife f(bare); CHECK(f.empty()); Pose p; p.setBind(bare); f.update(p,root,1.f/60); CHECK(p.local.size()==1); }
  for(float dt:{1.f/120,1.f/60,1.f/30,1.f/15}){ FaceLife f(sk,7); CHECK(!f.empty()); int blinks=0, doubles=0; float last=-9, t=0, shutT=0; bool shut=false; float maxYaw=0;
    for(int i=0;i<(int)(120.f/dt);i++){ t+=dt; Pose p=bind; f.update(p,root,dt); CHECK(poseIsFinite(p)); CHECK(f.lid()>=0&&f.lid()<=1); if(f.lid()>0) shutT+=dt; maxYaw=std::max(maxYaw,std::fabs(f.gazeYaw()));
      const float a=turn(sk.bone(1).bind.r,p.local[1].r); CHECK(a<=FaceLife::kLidClosed+1e-3f); CHECK(std::fabs(a-turn(sk.bone(4).bind.r,p.local[4].r))<1e-3f);   // both eyes together
      if(f.lid()>.999f&&!shut){ shut=true; blinks++; CHECK(std::fabs(a-FaceLife::kLidClosed)<2e-3f); if(t-last<.6f) doubles++; else if(last>0) CHECK(t-last>2.4f&&t-last<6.5f); last=t; } if(f.lid()<.5f) shut=false; }
    std::printf("  %.0f fps: %d blinks in 120 s (%d double), eyes moving shut or open %.1f s, widest glance %.1f deg\n",1.f/dt,blinks,doubles,shutT,maxYaw*180/kPi);
    CHECK(blinks>=20&&blinks<=55); CHECK(doubles>0&&doubles<blinks/3); CHECK(maxYaw>.02f&&maxYaw<.06f); }
  { FaceLife a(sk,3), b(sk,3), c(sk,4); bool same=true, differs=false; for(int i=0;i<1200;i++){ Pose p=bind,q=bind,r=bind; a.update(p,root,1.f/60); b.update(q,root,1.f/60); c.update(r,root,1.f/60); same&=a.lid()==b.lid()&&a.gazeYaw()==b.gazeYaw(); differs|=a.lid()!=c.lid(); } CHECK(same); CHECK(differs); }
  { FaceLife f(sk); Pose p; for(int i=0;i<300;i++){ p=bind; f.update(p,root,1.f/60); } CHECK(f.smile()>.2f); const float idle=f.smile(); CHECK(p.local[3].t.y>bind.local[3].t.y&&p.local[3].t.y-bind.local[3].t.y<.003f);   // smiles standing, less on the run
    for(int i=0;i<300;i++){ root.t.z+=4.f/60; p=bind; f.update(p,root,1.f/60); } CHECK(f.smile()<idle&&f.smile()<.2f);
    while(f.lid()>0) f.update(p,root,1.f/60);
    f.blink(); p=bind; const float y=f.gazeYaw(); f.update(p,root,0.f); CHECK(f.gazeYaw()==y&&poseIsFinite(p)); f.update(p,root,.07f); CHECK(f.lid()>.99f); f.update(p,root,5.f); CHECK(poseIsFinite(p)); }
  { FaceLife f(sk); Pose p=bind; auto t0=std::chrono::steady_clock::now(); for(int i=0;i<100000;i++) f.update(p,root,1.f/60); const double us=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t0).count()/100000; std::printf("  %.3f us per frame\n",us); CHECK(us<50); }
  std::printf(fails?"%d FAILED\n":"all face tests passed\n",fails); return fails?1:0; }
