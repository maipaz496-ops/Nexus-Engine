// Secondary motion (engine/animation/SpringBones): strands, soft tissue and single joints on a synthetic humanoid with a waist-long curtain. No files, no GPU.
#include "animation/SpringBones.h"
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstring>
using namespace nx; using namespace nx::anim;
static int fails=0;
#define CHECK(x) do{ if(!(x)){ std::printf("FAIL %s:%d: %s\n",__FILE__,__LINE__,#x); fails++; } }while(0)
struct Rig { Skeleton sk; std::vector<Vec3> at; int hips, spine, chest, neck, head, armL, armR, foreL, foreR, legL, legR;
  // Bones carry an arbitrary rest rotation (like exported rigs do): `r` is the bone's orientation in skeleton space.
  std::vector<Quat> rot;
  int add(const std::string& n,int par,Vec3 p,Quat r={}){ BoneXform b; const Quat pr=par<0?Quat{}:rot[(size_t)par]; b.t=pr.conjugate().rotate(par<0?p:p-at[(size_t)par]); b.r=(pr.conjugate()*r).normalized(); const int i=sk.addBone(n,par,b); at.push_back(p); rot.push_back(r.normalized()); return i; }
  void strand(const std::string& n,const std::vector<Vec3>& P){ int par=head; for(size_t i=0;i+1<P.size();i++) par=add(n+"_"+std::to_string(i+1),par,P[i],fromTo({0,1,0},P[i+1]-P[i])); }
  Rig(){ const std::string M="mixamorig:"; const Quat odd=Quat::fromEulerDeg({12,5,-8});
    hips=add(M+"Hips",-1,{0,.946f,-.009f},odd); spine=add(M+"Spine",hips,{0,1.049f,-.009f}); const int s1=add(M+"Spine1",spine,{0,1.152f,-.019f},odd); chest=add(M+"Spine2",s1,{0,1.256f,-.003f}); neck=add(M+"Neck",chest,{0,1.379f,0}); head=add(M+"Head",neck,{0,1.49f,.007f},odd);
    for(int s=0;s<2;s++){ const float k=s?-1.f:1.f; const std::string S=M+(s?"Right":"Left"), e=s?"_R":"_L"; const int sh=add(S+"Shoulder",chest,{.014f*k,1.377f,.008f}); const int a=add(S+"Arm",sh,{.152f*k,1.347f,-.03f}); const int f=add(S+"ForeArm",a,{.229f*k,1.115f,-.05f}); add(S+"Hand",f,{.329f*k,.9f,-.041f}); (s?armR:armL)=a; (s?foreR:foreL)=f;
      const int l=add(S+"UpLeg",hips,{.097f*k,.852f,-.003f}); add(S+"Leg",l,{.096f*k,.51f,-.003f}); (s?legR:legL)=l;
      add("spring_soft_breast"+e,chest,{.058f*k,1.276f,.045f},fromTo({0,1,0},{0,-.01f,.075f})); add("spring_soft_glute"+e,hips,{.07f*k,.905f,-.035f},fromTo({0,1,0},{0,-.015f,-.077f})); add("spring_soft_thigh"+e,l,{.095f*k,.76f,-.005f},fromTo({0,1,0},{.055f*k,-.045f,-.025f}));
      strand("spring_hair_front"+e,{{.088f*k,1.57f,.045f},{.109f*k,1.465f,.041f},{.117f*k,1.37f,.099f},{.108f*k,1.275f,.137f},{.094f*k,1.173f,.136f}}); strand("spring_hair_fringe"+e,{{.05f*k,1.69f,.075f},{.05f*k,1.645f,.101f},{.056f*k,1.592f,.108f}}); }
    strand("spring_hair_fringe_C",{{0,1.69f,.09f},{0,1.645f,.119f},{0,1.593f,.121f}});
    const float X[6]={1.f,.6f,.2f,-.2f,-.6f,-1.f}; for(int c=0;c<6;c++){ const float x=X[c], q=x*x; strand(std::string("spring_hairlong_")+(char)('A'+c),{{.095f*x,1.56f,-.085f+.055f*q},{.119f*x,1.46f,-.118f+.058f*q},{.130f*x,1.355f,-.121f+.022f*q},{.137f*x,1.25f,-.116f+.014f*q},{.132f*x,1.15f,-.103f+.012f*q},{.117f*x,1.05f,-.105f+.011f*q}}); }
    int j=add("spring_jacket_bl_1",hips,{.08f,.95f,-.13f},fromTo({0,1,0},{0,-1,0})); add("spring_jacket_bl_2",j,{.08f,.86f,-.13f},fromTo({0,1,0},{0,-1,0})); add("spring_strap_1",chest,{.05f,1.2f,-.13f},fromTo({0,1,0},{0,-1,0})); }
  Pose bind()const{ Pose p; p.setBind(sk); return p; }
  // Rotation of a bone about a skeleton-space axis, on top of the bind pose.
  void turn(Pose& p,int b,Vec3 axis,float deg)const{ const Quat& r=rot[(size_t)b]; p.local[(size_t)b].r=(p.local[(size_t)b].r*Quat::fromAxisAngle(r.conjugate().rotate(axis),deg*kPi/180.f)).normalized(); }
  Pose gait(float t,float speed)const{ Pose p=bind(); const float a=std::min(1.f,speed/5.f), w=2.f*kPi*(speed<2?1.06f:1.45f)*t, s=std::sin(w), c2=std::cos(2.f*w); const float bob=speed<2?.018f:.035f;
    if(speed>0){ p.local[(size_t)hips].t.y+=bob*c2; p.local[(size_t)hips].t.x+=.015f*s; turn(p,spine,{1,0,0},4.f+12.f*a); turn(p,spine,{0,1,0},14.f*a*s); turn(p,chest,{0,1,0},-26.f*a*s); turn(p,head,{0,1,0},12.f*a*s); turn(p,head,{1,0,0},-8.f*a+4.f*a*c2); turn(p,armL,{1,0,0},(20+25*a)*s); turn(p,armR,{1,0,0},-(20+25*a)*s); turn(p,foreL,{1,0,0},-75.f*a); turn(p,foreR,{1,0,0},-75.f*a); turn(p,legL,{1,0,0},-(15+30*a)*s); turn(p,legR,{1,0,0},(15+30*a)*s); }
    return p; } };
static void calm(SpringBones& sb){ for(const char* n:{"spring_hairlong_A","spring_hair_front_L","spring_hair_fringe_L"}){ HairParams p=SpringBones::hairDefaults(n); p.wind=0; std::string f=n; sb.setHair(f.substr(0,f.rfind('_')),p); } for(const char* n:{"spring_jacket","spring_strap"}){ SpringParams p=SpringBones::defaults(n); p.wind=0; sb.setParams(n,p); } }
static float softOf(const Rig& R,const Pose& p,const char* n){ const int b=R.sk.find(n); return length(p.local[(size_t)b].t-R.sk.bone(b).bind.t); }
static float swing(const Rig& R,const Pose& p){ float w=0; for(size_t i=0;i<R.sk.boneCount();i++) if(R.sk.bone((int)i).name.rfind("spring_",0)==0) w=std::max(w,2.f*std::acos(std::min(1.f,std::fabs(anim::dot(p.local[i].r,R.sk.bone((int)i).bind.r))))*180.f/kPi); return w; }

static void testRest(const Rig& R){ std::printf("rest\n");
  for(float s:{1.f,1.3f}) for(float dt:{1.f/120,1.f/60,1.f/20}){ SpringBones sb(R.sk); calm(sb); CHECK(sb.count()==53); BoneXform root; root.t={312.f,4.f,-187.f}; root.s={s,s,s}; root.r=yawQuat(2.1f); float ang=0, off=0, move=0, late=0; Pose last;
    for(int i=0;i<240;i++){ Pose p=R.bind(); sb.update(p,root,dt); CHECK(poseIsFinite(p)); ang=std::max(ang,swing(R,p)); off=std::max(off,sb.maxOffset()); if(i>200) late=std::max(late,swing(R,p)); if(i>200) for(size_t b=0;b<p.local.size();b++) move=std::max(move,2.f*length(Vec3{p.local[b].r.x-last.local[b].r.x,p.local[b].r.y-last.local[b].r.y,p.local[b].r.z-last.local[b].r.z})*57.3f); last=p; }
    std::printf("  scale %.1f %3.0f fps: swing %.2f deg (settled %.2f), soft offset %.3f mm, tremor %.4f deg\n",s,1/dt,ang,late,off*1000,move); CHECK(ang<4.f); CHECK(late<3.9f); CHECK(off<1e-4f); CHECK(move<.05f); } }
struct Stat { float hairMean=0, breast=0, breastR=0, pen=-1, lag=0; };
static Stat run(const Rig& R,float fps,float speed,float secs,bool print=true){
  SpringBones sb(R.sk); calm(sb); BoneXform root; Stat s; int n=0; const float dt=1.f/fps; const int tip=R.sk.find("spring_hairlong_C_5"), mid=R.sk.find("spring_hairlong_C_1"); GlobalPose g;
  for(int i=0;i<(int)(secs*fps);i++){ const float t=i*dt; root.t.z+=speed*dt; Pose p=R.gait(t,speed); sb.update(p,root,dt); CHECK(poseIsFinite(p)); s.pen=std::max(s.pen,sb.penetration());
    if(t>1.5f){ g.compute(R.sk,p); const Vec3 d=g.p[(size_t)tip]-g.p[(size_t)mid]; s.lag+=std::atan2(-d.z,-d.y)*57.3f; s.hairMean+=sb.maxAngleDeg(); n++; s.breast=std::max(s.breast,softOf(R,p,"spring_soft_breast_L")); s.breastR=std::max(s.breastR,softOf(R,p,"spring_soft_breast_R")); CHECK(softOf(R,p,"spring_soft_glute_L")<=.0125f&&softOf(R,p,"spring_soft_thigh_R")<=.0085f); }
    CHECK(sb.maxOffset()<=.0255f); CHECK(sb.maxAngleDeg()<70.f); }   // bend limits (28 - 36 deg) give way only to a contact
  s.lag/=(float)n; s.hairMean/=(float)n; if(print) std::printf("  %.1f m/s %3.0f fps: hair streams %.0f deg, breast %.1f / %.1f mm, deepest strand point %.1f mm\n",speed,fps,s.lag,s.breast*1000,s.breastR*1000,s.pen*1000); return s; }
static void testGait(const Rig& R){ std::printf("walk / run / sprint\n");
  for(float v:{1.45f,3.6f,5.4f}){ const Stat ref=run(R,60,v,5); for(float fps:{20.f,30.f,120.f}){ const Stat s=run(R,fps,v,5); CHECK(std::fabs(s.lag-ref.lag)<9.f); CHECK(std::fabs(s.breast-ref.breast)<.35f*ref.breast+.0015f); CHECK(s.pen<.012f); } CHECK(ref.pen<.008f);
    if(v<2) CHECK(ref.breast<.009f); else { CHECK(ref.breast>.009f&&ref.breast<.0255f); CHECK(std::fabs(ref.breast-ref.breastR)>1e-4f); } if(v>5) CHECK(ref.lag>18.f&&ref.lag<70.f); } }
static void testLanding(const Rig& R){ std::printf("jump and landing\n"); SpringBones sb(R.sk); calm(sb); BoneXform root; float vy=0, air=0, land=0, rest=0; const float dt=1.f/60;
  for(int i=0;i<300;i++){ Pose p=R.bind(); if(i==60) vy=4.7f; if(i>=60){ vy-=9.8f*dt; root.t.y+=vy*dt; if(root.t.y<0){ root.t.y=0; vy=0; } } sb.update(p,root,dt); const float o=softOf(R,p,"spring_soft_breast_L"); if(i<60) rest=std::max(rest,o); else if(root.t.y>0) air=std::max(air,o); else land=std::max(land,o); if(i==299) CHECK(o<.0005f); CHECK(sb.penetration()<.01f); }
  std::printf("  breast: standing %.2f mm, take-off / air %.1f mm, landing %.1f mm\n",rest*1000,air*1000,land*1000); CHECK(rest<1e-4f); CHECK(land>.008f&&land<=.0255f); }
static void testRobust(const Rig& R){ std::printf("spikes, spins, teleports\n"); SpringBones a(R.sk), b(R.sk); BoneXform root; uint32_t rng=7; auto rnd=[&]{ rng=rng*1664525u+1013904223u; return (float)(rng>>8)/(float)(1u<<24); }; float t=0, pen=-1, yaw=0;
  for(int i=0;i<4000;i++){ const float dt=i%97==0?.2f:i%31==0?.09f:.004f+.03f*rnd(); t+=dt; const float v=2.7f+2.7f*std::sin(t*.9f); yaw+=dt*6.f*std::sin(t*1.3f); root.r=yawQuat(yaw); root.t=root.t+root.r.rotate({0,0,v*dt}); if(i%700==699) root.t.x+=60.f; if(i%500==250) yaw+=3.f;
    Pose p=R.gait(t,v), q=p; a.update(p,root,dt); b.update(q,root,dt); CHECK(poseIsFinite(p)); CHECK(std::memcmp(p.local.data(),q.local.data(),p.local.size()*sizeof(BoneXform))==0); pen=std::max(pen,a.penetration()); CHECK(a.maxOffset()<=.0255f); if(fails>20) return;
    if(i%700==350){ Pose z=R.gait(t,v); a.update(z,root,0.f); Pose z2=R.gait(t,v); b.update(z2,root,0.f); float d=0; for(size_t k=0;k<z.local.size();k++) d=std::max(d,length(z.local[k].t-p.local[k].t)); CHECK(d<1e-4f); } }
  std::printf("  deterministic, deepest strand point %.1f mm\n",pen*1000); CHECK(pen<.03f);
  { SpringBones sb(R.sk); calm(sb); BoneXform r; for(int i=0;i<60;i++){ Pose p=R.gait(i/60.f,5.4f); r.t.z+=.09f; sb.update(p,r,1.f/60); } r.t.x+=50; Pose p=R.bind(); sb.update(p,r,1.f/60); CHECK(swing(R,p)<4.f); CHECK(sb.maxOffset()<1e-5f); } }
static void testLean(const Rig& R){ std::printf("gravity\n"); SpringBones sb(R.sk); calm(sb); BoneXform root; GlobalPose g; const int f3=R.sk.find("spring_hair_front_L_3"), f4=R.sk.find("spring_hair_front_L_4"), c5=R.sk.find("spring_hairlong_C_5"), c1=R.sk.find("spring_hairlong_C_1"); Pose p;
  for(int i=0;i<240;i++){ p=R.bind(); const float k=std::min(1.f,i/60.f); R.turn(p,R.spine,{1,0,0},55.f*k); sb.update(p,root,1.f/60); } g.compute(R.sk,p); Vec3 d=normalize(g.p[(size_t)f4]-g.p[(size_t)f3]); std::printf("  bent forward 55 deg: front strand %.0f deg from vertical, deepest point %.1f mm\n",std::acos(-d.y)*57.3f,sb.penetration()*1000); CHECK(d.y<-.8f); CHECK(sb.penetration()<.008f);
  for(int i=0;i<240;i++){ p=R.bind(); R.turn(p,R.head,{1,0,0},-30.f); sb.update(p,root,1.f/60); } g.compute(R.sk,p); d=normalize(g.p[(size_t)c5]-g.p[(size_t)c1]); std::printf("  looking up 30 deg: curtain %.0f deg from vertical\n",std::acos(-d.y)*57.3f); CHECK(d.y<-.9f); CHECK(sb.penetration()<.008f); }
static void testCost(const Rig& R){ CHECK(SpringBones::substeps(1.f/120)==1&&SpringBones::substeps(1.f/60)==2&&SpringBones::substeps(1.f/30)==3&&SpringBones::substeps(1.f/20)==3&&SpringBones::substeps(.2f)==4);
  for(float fps:{60.f,30.f,20.f}){ SpringBones sb(R.sk); BoneXform root; std::vector<double> us; std::vector<Pose> P; for(int i=0;i<64;i++) P.push_back(R.gait(i/fps,5.4f)); Pose p; for(int i=0;i<3000;i++){ p=P[(size_t)i%64]; root.t.z+=5.4f/fps; auto t0=std::chrono::steady_clock::now(); sb.update(p,root,1.f/fps); us.push_back(std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t0).count()); }
    std::sort(us.begin(),us.end()); std::printf("cost at %.0f fps, %zu bones: median %.0f us (best %.0f)\n",fps,sb.count(),us[us.size()/2],us[0]); CHECK(us[us.size()/10]<250.0); } }
// The cage of the skirt (engine/animation/Skirt): still when the legs are, out of the way of a thigh that comes forward, together with the hips wherever they turn.
static void testSkirt(){ std::printf("skirt\n"); Skeleton sk; auto bone=[&](const char* n,int parent,Vec3 t){ BoneXform b; b.t=t; return sk.addBone(n,parent,b); }; const int hips=bone("mixamorig:Hips",-1,{0,.95f,0}), L=bone("mixamorig:LeftUpLeg",hips,{.09f,-.09f,0}), R=bone("mixamorig:RightUpLeg",hips,{-.09f,-.09f,0});
  bone("mixamorig:LeftLeg",L,{0,-.34f,0}); bone("mixamorig:RightLeg",R,{0,-.34f,0}); { Skirt none(sk); CHECK(none.empty()); } std::vector<int> cage; for(int r=0;r<4;r++) for(int c=0;c<8;c++){ char n[16]; std::snprintf(n,16,"skirt_%02d",r*8+c); const float a=2*kPi*(float)c/8; cage.push_back(bone(n,hips,{.17f*std::sin(a),-.01f-.09f*(float)r,.12f*std::cos(a)})); }
  Skirt s(sk); CHECK(!s.empty()); auto pose=[&](float left,float right,Quat turn){ Pose p; p.setBind(sk); p.local[(size_t)hips].r=turn; p.local[(size_t)L].r=Quat::fromAxisAngle({1,0,0},-left*kPi/180); p.local[(size_t)R].r=Quat::fromAxisAngle({1,0,0},-right*kPi/180); GlobalPose g; g.compute(sk,p); s.update(sk,p,g); return p; };
  const Pose rest=pose(0,0,{}); float most=0; for(int b:cage) most=std::max(most,length(rest.local[(size_t)b].t-sk.bone(b).bind.t)); std::printf("  standing: %.0f mm from the modelled skirt\n",most*1000); CHECK(most<.045f);
  const int front=cage[24]; const Pose step=pose(45,0,{}), sit=pose(85,85,{}); const Vec3 a=step.local[(size_t)front].t-rest.local[(size_t)front].t, b=sit.local[(size_t)front].t-rest.local[(size_t)front].t; std::printf("  front hem: a step %.0f mm forward, sitting %.0f mm forward and %.0f mm up\n",a.z*1000,b.z*1000,b.y*1000); CHECK(a.z>.03f); CHECK(b.z>.06f&&b.y>.03f);
  const Pose turned=pose(45,0,Quat::fromAxisAngle({0,1,0},1.2f)); for(int k:cage) CHECK(length(turned.local[(size_t)k].t-step.local[(size_t)k].t)<1e-4f); for(float x=-90;x<=180;x+=15) for(int k:cage) CHECK(length(pose(x,-x,{}).local[(size_t)k].t-sk.bone(k).bind.t)<=.551f); }
int main(){ testSkirt(); Rig R; testRest(R); testGait(R); testLanding(R); testRobust(R); testLean(R); testCost(R); std::printf(fails?"%d FAILED\n":"all spring tests passed\n",fails); return fails?1:0; }
