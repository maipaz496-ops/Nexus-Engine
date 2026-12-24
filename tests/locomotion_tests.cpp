// Clip packs, the locomotion driver (engine/animation/Locomotion) and spring bones. Host only, no GPU.
// NX_LOCO_MODEL=<glb> runs the movement part on another character (e.g. the rig the pack was made on) and NX_LOCO_TRACE=1 prints every state change.
#include "MockDevice.h"
#include "../editor/Editor.h"
#include <chrono>
#include <cstdlib>
#include <filesystem>
using namespace nx; using namespace nx::editor; using namespace nx::anim;
namespace fs=std::filesystem;
int fails=0;
#ifndef NX_TEST_TMP
#define NX_TEST_TMP "."
#endif
static std::string tmpDir(const char* name){ fs::path p=fs::path(NX_TEST_TMP)/name; std::error_code ec; fs::remove_all(p,ec); fs::create_directories(p,ec); return p.generic_string(); }
struct Env {
  MockDevice dev; Renderer renderer{dev}; AssetManagerDesc d{false,false,4,{}}; AssetManager am{renderer,d}; Scene scene; World world{scene,renderer,am}; Editor ed{world};
  explicit Env(const char* name){ Log::instance().clear(); std::string e; CHECK(ed.openProject(tmpDir(name),&e)); ed.resizeViewport(800,600); }
  void settle(){ ed.update(); am.waitIdle(); ed.update(); }
};
static float len(Vec3 v){ return std::sqrt(v.x*v.x+v.y*v.y+v.z*v.z); }

// ---------------------------------------------------------------------------------------------- spring bones
static Skeleton chain(){ Skeleton s; BoneXform h; h.t={0,1.5f,0}; int b=s.addBone("mixamorig:Head",-1,h); BoneXform r; r.t={0,.05f,-.14f}; r.r=Quat::fromAxisAngle({1,0,0},kPi);   // hangs down behind the head (+Y of the bone points to the floor)
  int a=s.addBone("spring_hair_back_1",b,r); BoneXform c; c.t={0,.1f,0}; a=s.addBone("spring_hair_back_2",a,c); s.addBone("spring_hair_back_3",a,c); return s; }
static void testSprings(){
  std::printf("spring bones\n"); Skeleton sk=chain(); Pose bind; bind.setBind(sk); BoneXform root;
  { SpringBones sb(sk); CHECK(sb.count()==3); SpringParams calm=SpringBones::defaults("spring_hair_x"); calm.wind=0; sb.setParams("spring_",calm);
    for(int i=0;i<120;i++){ Pose p=bind; sb.update(p,root,1.f/60); CHECK(poseIsFinite(p)); } CHECK(sb.maxAngleDeg()<.5f);                         // at rest it keeps the modelled shape
    float moving=0; for(int i=0;i<60;i++){ root.t.z+=5.f/60; Pose p=bind; sb.update(p,root,1.f/60); moving=std::max(moving,sb.maxAngleDeg()); } CHECK(moving>4.f&&moving<=33.f);   // trails when the head starts to run
    for(int i=0;i<180;i++){ Pose p=bind; sb.update(p,root,1.f/60); } CHECK(sb.maxAngleDeg()<1.f);                                                // and settles again
    root.t.x+=40.f; Pose p=bind; sb.update(p,root,1.f/60); CHECK(sb.maxAngleDeg()<1.f); }                                                          // a teleport does not whip the hair
  for(float dt:{1.f/144,1.f/60,1.f/30,1.f/12}){ SpringBones sb(sk); BoneXform r; float t=0, worst=0; for(int i=0;i<400;i++){ t+=dt; r.t={std::sin(t*9.f)*.3f,std::fabs(std::sin(t*13.f))*.1f,std::cos(t*7.f)*.3f}; r.r=Quat::fromAxisAngle({0,1,0},std::sin(t*8.f)*2.f);
      Pose p=bind; sb.update(p,r,i%50==49?dt*2.5f:dt); CHECK(poseIsFinite(p)); worst=std::max(worst,sb.maxAngleDeg());
      GlobalPose g; g.compute(sk,p); const Vec3 tip=g.p[3]; CHECK(len(tip-(g.p[0]+Vec3{0,.10f,.015f}))>.09f); }                                   // violent shaking: bounded, never inside the head
    CHECK(worst<=33.f); }
  { SpringBones sb(sk); std::vector<Pose> ps(1,bind); auto t0=std::chrono::steady_clock::now(); for(int i=0;i<2000;i++){ ps[0]=bind; root.t.z+=.05f; sb.update(ps[0],root,1.f/30); }
    std::printf("  3 joints: %.4f ms per frame\n",std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t0).count()/2000); }
  { Skeleton big; BoneXform h; h.t={0,1.4f,0}; int root0=big.addBone("mixamorig:Head",-1,h); for(int c=0;c<14;c++){ int par=root0; for(int k=1;k<=3;k++){ BoneXform x; x.t={k==1?.01f*(float)c:0.f,k==1?0.f:.09f,0}; const char* kind=c<6?"spring_hair_":c<11?"spring_jacket_":"spring_strap_"; par=big.addBone(kind+std::to_string(c)+"_"+std::to_string(k),par,x); } }
    Pose b; b.setBind(big); SpringBones sb(big); auto t0=std::chrono::steady_clock::now(); for(int i=0;i<2000;i++){ Pose p=b; root.t.z+=.05f; sb.update(p,root,1.f/30); } const double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t0).count()/2000;
    std::printf("  %zu joints: %.4f ms per frame\n",sb.count(),ms); CHECK(ms<2.0); } }

// ---------------------------------------------------------------------------------------------- movement on the real player rig
struct Walker { Env E; ObjectId hero=0; Animator* an=nullptr; Locomotion* lo=nullptr; int foot[2]={-1,-1}, toe[2]={-1,-1}; bool trace=std::getenv("NX_LOCO_TRACE")!=nullptr; int last=-1; float t=0; std::string seen;
  Walker(const char* tmp,const std::string& model,const std::string& as):E(tmp){
    Editor& ed=E.ed; World& w=E.world; ObjectId f=w.create("Floor"); { Object* o=w.find(f); o->mesh=MeshRendererC{}; o->collider=ColliderC{}; o->collider->shape=ColliderShape::Box; o->collider->size={400,1,400}; } w.setLocal(f,Transform{{0,-.5f,0},Quat{},{1,1,1}});
    ObjectId k=w.create("Kerb"); { Object* o=w.find(k); o->mesh=MeshRendererC{}; o->collider=ColliderC{}; o->collider->shape=ColliderShape::Box; o->collider->size={4,.15f,4}; } w.setLocal(k,Transform{{-30,.075f,2.f},Quat{},{1,1,1}});
    const std::string dir=tmpDir((std::string(tmp)+"_m").c_str()), src=dir+"/"+as; std::error_code ec; fs::copy_file(model,src,ec); std::string err; ed.bundledAnimationLibrary=std::string(NX_SOURCE_DIR)+"/assets/animations";
    hero=ed.importCharacter(src,&err); CHECK(hero!=0); if(!hero){ std::printf("  %s\n",err.c_str()); return; } E.settle(); w.setLocal(hero,Transform{{0,.02f,0},Quat{},{1,1,1}}); }
  bool play(){ if(!hero||!E.ed.play()||!E.ed.playerActive()) return false; for(int i=0;i<3;i++) step(); an=E.ed.animationSystem().animator(hero); lo=E.ed.animationSystem().locomotion(hero); if(!an) return false; const char* S[2]={"Left","Right"};
    for(int i=0;i<2;i++){ foot[i]=humanBone(an->skeleton(),std::string(S[i])+"Foot"); toe[i]=humanBone(an->skeleton(),std::string(S[i])+"ToeBase"); } return foot[0]>=0; }
  void step(){ E.ed.simulate(1.f/30); t+=1.f/30; if(lo&&(int)lo->state()!=last){ last=(int)lo->state(); seen+=std::string(Locomotion::name(lo->state()))+" "; if(trace) std::printf("  %.2f s  %-9s %.2f m/s\n",t,Locomotion::name(lo->state()),lo->speed()); } }
  void run(float s){ for(int i=0;i<(int)(s*30+.5f);i++) step(); }
  Vec3 feet(){ return E.world.worldTransform(hero).position; }
  // horizontal travel (cm) of the ball of the foot while it is on the ground, per step
  struct Slip { float perStep=0, worst=0, speed=0, share=0; int steps=0; };
  Slip slip(float secs){ Slip r; float low[2]={9,9}; std::vector<Vec3> P[2]; const int n=(int)(secs*30); Vec3 a=feet(); 
    for(int i=0;i<n;i++){ step(); Mat4 m; for(int s=0;s<2;s++){ CHECK(E.ed.animationSystem().boneWorld(hero,an->skeleton().bone(toe[s]).name,m)); Vec3 p{m.m[12],m.m[13],m.m[14]}; P[s].push_back(p); low[s]=std::min(low[s],p.y); } }
    Vec3 b=feet(); r.speed=std::sqrt((b.x-a.x)*(b.x-a.x)+(b.z-a.z)*(b.z-a.z))/secs; float tot=0; int down=0;
    for(int s=0;s<2;s++){ float cur=0; bool on=false; for(int i=1;i<n;i++){ const bool c=P[s][(size_t)i].y<low[s]+.012f&&P[s][(size_t)i-1].y<low[s]+.012f; if(c){ const Vec3 q=P[s][(size_t)i]-P[s][(size_t)i-1]; cur+=std::sqrt(q.x*q.x+q.z*q.z); down++; on=true; } if(on&&(!c||i==n-1)){ tot+=cur; r.worst=std::max(r.worst,cur*100); r.steps++; cur=0; on=false; } } }
    r.perStep=r.steps?tot*100/(float)r.steps:0; r.share=(float)down/(float)(2*n); return r; } };
static void slipRow(const char* what,Walker& W,float mx,float my,float warm,float maxCm){ W.E.ed.playerMove(mx,my); W.run(warm); Walker::Slip s=W.slip(4.f); std::printf("  %-22s %.2f m/s: foot slip %.1f cm per step (worst %.1f), %d steps, %2.0f %% on the ground\n",what,s.speed,s.perStep,s.worst,s.steps,s.share*100); CHECK(s.steps>4); if(maxCm>0) CHECK(s.perStep<maxCm); }
static void testMovement(){
  const std::string A=std::string(NX_SOURCE_DIR)+"/assets/"; const char* env=std::getenv("NX_LOCO_MODEL"); const std::string model=env?env:fs::exists(A+"models/callejera.glb")?A+"models/callejera.glb":A+"models/personaje.glb";
  std::printf("shared library character (unchanged)\n");
  { Walker W("loco_old",A+"models/personaje.glb","personaje.glb"); CHECK(W.play()); CHECK(W.lo==nullptr); for(auto& n:W.an->controller()->trees[0].children) CHECK(n.motion.clip.rfind("CJ_",0)!=0);
    slipRow("walk",W,0,.6f,1.f,0); slipRow("run",W,0,1.f,1.f,0); W.E.ed.stop(); }
  std::printf("clip pack character: %s\n",fs::path(model).filename().string().c_str());
  { Walker W("loco_new",model,"callejera.glb"); World& w=W.E.world; for(auto& p:{std::pair<const char*,float>{"walkSpeed",1.45f},{"runSpeed",3.6f},{"sprintSpeed",5.4f},{"acceleration",9.f},{"deceleration",12.f},{"jumpSpeed",4.7f}}) CHECK(w.setProperty(W.hero,"Player",p.first,Json(p.second)));
    CHECK(W.play()); CHECK(W.lo!=nullptr); if(!W.lo) return; CHECK(W.an->warnings().empty()); for(auto& s:W.an->warnings()) std::printf("  %s\n",s.c_str());
    W.run(.5f); CHECK(W.lo->state()==Locomotion::Idle); slipRow("walk",W,0,.6f,1.f,5.f); slipRow("slow walk",W,0,.35f,1.f,0); slipRow("walk -> run blend",W,0,.72f,1.f,0); 
    W.E.ed.playerMove(0,.93f); slipRow("run",W,0,.94f,1.f,6.f); slipRow("sprint",W,0,1.f,3.f,8.f); CHECK(W.lo->speed()>5.f);
    W.seen.clear(); W.E.ed.playerMove(0,0); W.run(1.6f); CHECK(W.seen.find("RunStop")!=std::string::npos&&W.lo->state()==Locomotion::Idle);
    W.seen.clear(); W.E.ed.playerJump(); float top=0; for(int i=0;i<60;i++){ W.step(); top=std::max(top,W.feet().y); } std::printf("  jump %.2f m: %s\n",top,W.seen.c_str()); CHECK(W.seen.find("JumpUp")==0&&W.seen.find("Fall LandSoft Idle")!=std::string::npos);
    W.E.ed.playerMove(0,.94f); W.run(1.5f); W.seen.clear(); W.E.ed.playerJump(); W.run(2.f); std::printf("  running jump: %s\n",W.seen.c_str()); CHECK(W.seen.find("LandRun Loco")!=std::string::npos);
    W.E.ed.playerMove(0,0); W.run(2.f); W.E.ed.rig()->teleport({0,8.f,0}); W.seen.clear(); W.run(3.f); std::printf("  fall from 8 m: %s\n",W.seen.c_str()); CHECK(W.seen.find("LandHard")!=std::string::npos);
    W.seen.clear(); W.run(16.f); CHECK(W.seen.find("IdleB")!=std::string::npos);
    // no pops: the pose never jumps between two frames, whatever the stick does
    { float worst=0; Vec3 prev[2]{}, head{}; bool have=false; const float mv[][2]={{0,1},{0,0},{1,0},{-1,0},{0,.6f},{0,-1},{0,0},{.7f,.7f},{0,0}}; const int h=humanBone(W.an->skeleton(),"Head");
      for(auto& m:mv){ W.E.ed.playerMove(m[0],m[1]); for(int i=0;i<14;i++){ W.step(); const auto& G=W.an->globals(); const Vec3 q{G[(size_t)h].m[12],G[(size_t)h].m[13],G[(size_t)h].m[14]}; if(have){ const float d=len(q-head); if(W.trace&&d>.06f) std::printf("    head %.1f cm in %s\n",d*100,Locomotion::name(W.lo->state())); worst=std::max(worst,d); } head=q; for(int s=0;s<2;s++) prev[s]={G[(size_t)W.foot[s]].m[12],G[(size_t)W.foot[s]].m[13],G[(size_t)W.foot[s]].m[14]}; have=true; } }
      std::printf("  largest head movement between frames %.1f cm\n",worst*100); CHECK(worst<.13f); (void)prev; }
    W.E.ed.stop(); } }
static void testController(){
  std::printf("pack controller\n"); AnimationController c, d; std::string e; const std::string f=std::string(NX_SOURCE_DIR)+"/assets/animations/NX_Callejera.glb"; CHECK(makePackController(f,c,&e)); CHECK(c.loco.enabled&&c.clipPack=="NX_Callejera.glb"&&c.loco.sprint>c.loco.run);
  CHECK(AnimationController::fromJson(c.toJson(),d,&e)); CHECK(d.loco.enabled&&d.clipPack==c.clipPack&&d.loco.runT==c.loco.runT&&d.layers[0].states.size()==(size_t)Locomotion::kCount); for(int i=0;i<Locomotion::kCount;i++) CHECK(d.layers[0].findState(Locomotion::name((Locomotion::St)i))>=0);
  for(const std::string& n:libraryClipNames({std::string(NX_SOURCE_DIR)+"/assets/animations"})) CHECK(n.rfind("CJ_",0)!=0); CHECK(!makePackController(std::string(NX_SOURCE_DIR)+"/assets/animations/NX_Pack1.glb",c,&e)); }
int main(){ testSprings(); testController(); testMovement(); std::printf(fails?"%d FAILED\n":"all locomotion tests passed\n",fails); return fails?1:0; }
