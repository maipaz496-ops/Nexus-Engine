#include "Car.h"
#include "City2.h"
#include "animation/AnimationSystem.h"
#include "animation/PoseTools.h"
#include "audio/AudioClip.h"
#include "core/Json.h"
#include "editor/Editor.h"
#include "physics/ScenePhysics.h"
#include "render/Renderer.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iterator>
namespace nx::play {
namespace {   // measured on the model (tools/car): x forward, y up, z right
const Vec3 kHinge{.86f,0.f,-.90f}, kWheelAt{.055f,.700f,-.37f}, kHip{-.34f,.385f,-.37f}, kEye{-.30f,1.000f,-.37f}; constexpr int kBoxLayer=9; constexpr uint32_t kNotSelf=~(1u<<kBoxLayer);   // the parked car's own boxes stop the player, never its wheels or its camera
constexpr float kColumn=22.f*kPi/180.f, kHipUp=.95f, kRim=.172f;
float cl(float v,float a,float b){ return std::max(a,std::min(b,v)); } float ease(float t){ t=cl(t,0,1); return t*t*(3-2*t); } float wrap(float a){ while(a>kPi) a-=2*kPi; while(a<-kPi) a+=2*kPi; return a; }
Quat ax(Vec3 a,float r){ return Quat::fromAxisAngle(a,r); }
}
std::shared_ptr<const audio::AudioClip> Car::clip(const std::string& n){ auto it=clips_.find(n); if(it!=clips_.end()) return it->second; std::shared_ptr<audio::AudioClip> c; std::ifstream in(assets_+"/audio/park/"+n+".wav",std::ios::binary);
  if(in){ std::vector<char> b((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); c=std::make_shared<audio::AudioClip>(); if(!audio::loadWav((const uint8_t*)b.data(),b.size(),*c)) c.reset(); } return clips_[n]=c; }
void Car::shot(const std::string& n,float vol,float pitch){ if(auto c=clip(n)){ audio::VoiceParams p; p.volume=vol; p.pitch=pitch; p.spatial=false; p.priority=8; ed_->audioSystem().mixer().play(c,p); } }
void Car::loop(audio::VoiceId& v,const std::string& n,float vol,float pitch){ audio::AudioMixer& m=ed_->audioSystem().mixer(); if(vol<.004f){ if(v){ m.stop(v); v=0; } return; } auto c=clip(n); if(!c) return;
  audio::VoiceParams p; p.volume=vol; p.pitch=pitch; p.loop=true; p.spatial=false; p.priority=9; if(!v||!m.isActive(v)) v=m.play(c,p); else m.setParams(v,p); }
void Car::create(World& w,Renderer& r,editor::Editor& e,const std::string& assets){
  w_=&w; r_=&r; ed_=&e; assets_=assets; int wi=0,wd=0,bi=0,bd=0;
  for(ObjectId id:w.allIds()){ const Object* o=w.find(id); if(!o) continue; const std::string& n=o->name; if(n.rfind("Nube ",0)!=0) continue;
    if(n=="Nube cuerpo") id_[Body]=id; else if(n=="Nube puerta") id_[Door]=id; else if(n=="Nube volante") id_[Wheel]=id; else if(n.rfind("Nube rueda_i",0)==0) id_[W0+2*wi++]=id; else if(n.rfind("Nube rueda_d",0)==0) id_[W0+1+2*wd++]=id;
    else if(n.rfind("Nube freno_i",0)==0) id_[B0+2*bi++]=id; else if(n.rfind("Nube freno_d",0)==0) id_[B0+1+2*bd++]=id; else if(n=="Nube solido") box_=id; else if(n=="Nube techo") roof_=id; }
  for(ObjectId i:id_) if(!i) return;
  for(ObjectId b:{box_,roof_}) if(b) w.setProperty(b,"Collider","layer",Json(kBoxLayer));
  { std::ifstream in(assets+"/models/park/park_layout.json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json L; std::string pe; if(!Json::parse(text,L,&pe)) return;
    for(const Json& s:L["solids"].items()) sim_.addBox(s.at(0).asFloat(),s.at(1).asFloat(),s.at(4).asFloat(),s.at(5).asFloat(),s.at(2).asFloat(),s.at(3).asFloat());
    for(const Json& s:L["trunks"].items()) sim_.addPost(s.at(0).asFloat(),s.at(1).asFloat(),s.at(2).asFloat()*1.15f); for(const Json& s:L["lamps"].items()) sim_.addPost(s.at(0).asFloat(),s.at(1).asFloat(),.12f);
    for(ObjectId id:w.allIds()){ const Object* o=w.find(id); if(o&&o->name.rfind("Banco ",0)==0){ const Vec3 p=w.worldTransform(id).position; sim_.addBox(p.x-.9f,p.x+.9f,p.z-.3f,p.z+.3f,0,.6f); } } sim_.finish(); }
  sim_.ground=[this](float x,float z,float from,float& y){ phys::ScenePhysics* sp=ed_->simulation(); if(!sp) return false; phys::SceneRayHit h; if(!sp->raycast(Ray{{x,from,z},{0,-1,0}},3.f,h,kNotSelf,hero_)) return false; y=from-h.distance; return true; };
  sim_.land=[](float x,float z,Vec3& n,float& d){ return City2::land(x,z,0.f,n,d); };
  sim_.place({207.9f,0,252.f},kPi*.5f); camYaw_=sim_.yaw();
  { LightDesc l; l.type=LightType::Spot; l.color={.93f,.97f,1.f}; l.intensity=0; l.range=46.f; l.innerConeDeg=13.f; l.outerConeDeg=34.f; l.enabled=false; for(auto& h:head_) h=r.addLight(l); l=LightDesc{}; l.color={1.f,.05f,.04f}; l.range=6.f; l.enabled=false; tail_=r.addLight(l); l.color={.55f,.95f,.90f}; l.range=1.9f; cabin_=r.addLight(l); }
  ok_=true; parts(); solid(true); }
void Car::placeAt(float x,float z,float yawDeg){ if(!ok_) return; float y=0; for(float f=20.f;f>1.f;f-=(x>400.f&&x<1200.f?2.5f:18.f)) if((f<3.f||(x>400.f&&x<1200.f))&&sim_.ground(x,z,f,y)) break; sim_.place({x,y+.12f,z},yawDeg*kPi/180.f); camYaw_=sim_.yaw(); moved_=true; if(st_==Out) solid(true); }
void Car::solid(bool on){ const Vec3 o=sim_.origin(); const Quat q=sim_.rotation(); const struct { ObjectId id; Vec3 c; } B[2]={{box_,{0,.50f,0}},{roof_,{-.35f,1.02f,0}}};
  for(const auto& b:B){ if(!b.id) continue; Transform t=w_->worldTransform(b.id); t.position=on?o+q.rotate(b.c):Vec3{o.x,-70.f,o.z}; t.rotation=on?q:Quat{}; w_->setWorldTransform(b.id,t); } }
// Everything that moves, from the state of the simulation.
void Car::parts(){
  const Vec3 o=sim_.origin(); const Quat q=sim_.rotation(); auto put=[&](int i,Vec3 at,Quat r){ Transform t; t.position=o+q.rotate(at); t.rotation=(q*r).normalized(); w_->setWorldTransform(id_[i],t); };
  put(Body,{},{}); put(Door,kHinge,ax({0,1,0},-ease(door_)*1.10f)); put(Wheel,kWheelAt,ax({0,0,1},-kColumn)*ax({1,0,0},handA_));
  for(int i=0;i<4;i++){ const CarWheel& w=sim_.wheel[i]; const Vec3 at{w.at.x,sim_.spec.radius+w.delta,w.at.z}; const Quat s=ax({0,1,0},-w.steer); put(W0+i,at,s*ax({0,0,1},-w.spin)); put(B0+i,at,s); } }
bool Car::doorway(Vec3& at,int side)const{ at=sim_.origin()+sim_.rotation().rotate({.10f,0,side?1.55f:-1.55f}); float y=0; if(!sim_.ground(at.x,at.z,sim_.origin().y+1.2f,y)) return false; at.y=y; Vec3 n{}; float d=0; if(!City2::land(at.x,at.z,0.f,n,d)) return false; for(const Vec3& p:sim_.nearPosts) if(p.y>0.f&&std::hypot(p.x-at.x,p.z-at.z)<p.y+.35f) return false; return sim_.clear(at,.35f); }
void Car::action(){ if(!ok_||!ed_->rig()) return;
  if(st_==Out&&near_){ st_=In; t_=0; doorWant_=1; seated_=false; lookY_=lookP_=0; cam_=0; from_=ed_->rig()->ownCamera(); blend_=0; camYaw_=sim_.yaw(); hero_=ed_->rig()->object(); ed_->rig()->setMove(0,0); shot("auto_puerta",.35f,1.25f); in_={}; }
  else if(st_==Drive) out_=!out_; }                                                            // asked while moving: it brakes to a stop first, the accelerator cancels
void Car::look(float dx,float dy){ lookY_=wrap(lookY_-dx*.0045f); lookP_=cl(lookP_-dy*.0045f,-.7f,.6f); if(cam_==1) lookY_=cl(lookY_,-1.35f,1.35f); lookT_=1.4f; }
void Car::zoom(float f){ if(f>0&&std::isfinite(f)) dist_=cl(dist_/f,.65f,2.f); }
CarState Car::state()const{ CarState s; if(!ok_) return s; s.near=near_&&st_==Out; s.driving=st_==Drive||st_==In; s.inside=st_!=Out&&cam_==1; s.lights=lights_; s.kmh=sim_.kmh(); s.height=sim_.origin().y; s.braking=sim_.braking(); s.gear=st_!=Drive?'P':sim_.reversing()?'R':'D'; s.number=sim_.gear(); s.manual=sim_.manual(); return s; }
void Car::update(float dt,bool night){
  if(!ok_||!ed_->rig()||!ed_->rig()->active()) return; editor::PlayerRig& rig=*ed_->rig(); hero_=rig.object();
  if(st_==Out){ const Vec3 f=rig.feet(), d=f-sim_.origin(); const Vec3 l=sim_.rotation().conjugate().rotate(d); near_=std::fabs(d.y)<1.5f&&!rig.swimming()&&std::hypot(std::max(0.f,std::fabs(l.x)-1.4f),std::max(0.f,std::fabs(l.z)-.95f))<1.5f; }
  t_+=dt; const float was=door_; door_=doorWant_>door_?std::min(doorWant_,door_+dt*2.6f):std::max(doorWant_,door_-dt*2.8f); if(was>0&&door_<=0) shot("auto_puerta",.75f,.95f);
  if(st_==In){ if(!seated_&&t_>.42f){ seated_=true; doorWant_=0; solid(false); anim::AnimationSystem& a=ed_->animationSystem(); a.poseFor=hero_; a.poseOverride=[this](anim::Pose& p,const anim::Skeleton& s,float d){ pose(p,s,d); };
      if(anim::SpringBones* sb=a.springs(hero_)) sb->setBackrest(true,{0,kHipUp+.225f,-.175f},{0,.36f,.93f},.13f,.055f,kHipUp+.44f); }                                  // hair hangs between her and the seat (tools/car/interior.py)
    if(t_>1.0f){ st_=Drive; shot("auto_inicio",.4f); } }
  else if(st_==Leave){ if(seated_&&t_>.45f){ Vec3 at; int side=0; if(!doorway(at,0)){ side=1; if(!doorway(at,1)) at=sim_.origin()+Vec3{0,1.35f,0}; } seated_=false; doorWant_=0; ed_->animationSystem().poseFor=0; if(anim::SpringBones* sb=ed_->animationSystem().springs(hero_)) sb->setBackrest(false); const float h=sim_.yaw()-kPi*.5f; last_=camera(0); rig.rideEnd(at,wrap(h+(side?-.9f:.9f))); rig.setCameraYaw(wrap(last_.yaw),-.22f); solid(true); from_=last_; blend_=0; }
    if(!seated_&&t_>1.05f){ st_=Out; rig.setCamera(nullptr); lookY_=lookP_=0; } }
  if(st_==Drive&&out_){ if(in_.gas>.3f) out_=false; else if(sim_.kmh()<2.5f){ out_=false; st_=Leave; t_=0; doorWant_=1; in_={}; shot("auto_puerta",.35f,1.25f); } }
  const bool driving=st_==Drive; CarInput in=driving?in_:CarInput{}; if(driving&&out_){ in.gas=0; in.brake=sim_.speed()>1.f?.8f:0.f; in.hand=sim_.speed()<=1.f; } if(st_==Leave||st_==In){ in.brake=0; in.hand=sim_.kmh()>.5f; }
  const bool still=length(sim_.velocity())<.02f&&std::fabs(sim_.spin().y)<.01f; if(!rig.held()&&(st_!=Out||!still||moved_)){ sim_.step(dt,in); if(st_==Out){ rest_=still&&length(sim_.velocity())<.02f?rest_+dt:0.f; moved_=rest_<.5f; solid(true); } }   // parked: settles on its springs, then sleeps
  if(st_!=Out){ moved_=true; rest_=0; }
  { const float want=cl(sim_.steerAngle()*2.9f,-1.6f,1.6f); handA_+=(want-handA_)*std::min(1.f,dt*14.f); }
  parts();
  if(seated_){ Transform s; const Quat q=sim_.rotation(); s.rotation=(q*ax({0,1,0},kPi*.5f)).normalized(); s.position=sim_.origin()+q.rotate(kHip-Vec3{0,kHipUp,0}); rig.ride(s,true); }
  if(st_!=Out){ blend_=std::min(1.f,blend_+dt/(st_==In?.95f:.55f)); Camera to=seated_||st_==In?camera(dt):rig.ownCamera(); if(blend_<1.f){ const float k=ease(blend_); Camera c=to; c.position=from_.position+(to.position-from_.position)*k; c.yaw=from_.yaw+wrap(to.yaw-from_.yaw)*k; c.pitch=from_.pitch+(to.pitch-from_.pitch)*k; c.fovY=from_.fovY+(to.fovY-from_.fovY)*k; to=c; } rig.setCamera(&to); last_=to; }
  lamps(night,dt); dash(night); mirrors(); sounds(dt); }
Camera Car::camera(float dt){
  Camera c; c.farZ=1200.f; const Quat q=sim_.rotation(); const Vec3 o=sim_.origin(), f=sim_.forward(); const float heading=std::atan2(-f.x,-f.z), v=sim_.speed(), k=cl(std::fabs(v)/41.7f,0,1);
  lookT_=std::max(0.f,lookT_-dt); if(lookT_<=0&&std::fabs(v)>2.f){ const float g=std::exp(-dt*2.2f); lookY_*=g; lookP_*=g; }
  if(cam_==1){ c.position=o+q.rotate(kEye); c.yaw=heading+lookY_-sim_.steerAngle()*.35f; c.pitch=std::asin(cl(f.y,-1,1))-.17f+lookP_; c.fovY=1.30f+.24f*std::max(0.f,1.f-aspect_)+.10f*k; c.nearZ=.04f; camYaw_=heading; return c; }
  const Vec3 vel=sim_.velocity(); float want=heading; if(v>4.f) want=heading+wrap(std::atan2(-vel.x,-vel.z)-heading)*.45f; camYaw_=dt>0?wrap(camYaw_+wrap(want-camYaw_)*(1.f-std::exp(-dt*(2.6f+3.2f*k)))):camYaw_;
  sway_+=((sim_.throttle()*.35f-(sim_.braking()?.45f:0.f))*std::min(1.f,std::fabs(v)*.2f)-sway_)*(1.f-std::exp(-dt*3.f));
  const bool rear=sim_.reversing()&&v<-1.f; (void)rear; const float far=(cam_==2?8.6f:6.3f)*dist_+1.1f*k+sway_, pitch=(cam_==2?-.27f:-.17f)+lookP_*.8f; c.yaw=camYaw_+lookY_; c.pitch=cl(pitch,-1.1f,.12f); c.fovY=(58.f+13.f*k*k)*kPi/180.f; c.nearZ=.1f;
  const Vec3 pivot=o+Vec3{0,cam_==2?1.35f:1.15f,0}, back=c.forward()*-1.f; float d=far; if(phys::ScenePhysics* sp=ed_->simulation()){ phys::SceneRayHit h; if(sp->raycast(Ray{pivot,back},far+.3f,h,kNotSelf,hero_)) d=std::max(1.2f,std::min(far,h.distance-.3f)); }
  c.position=pivot+back*d; return c; }
// ---- lamps, brake lights, dashboard ----
void Car::lamps(bool night,float dt){
  MaterialLibrary& M=r_->materials(); const bool on=st_!=Out||lights_; if(lightsAuto_) lights_=night&&st_!=Out; const bool full=lights_, brake=sim_.braking()&&st_!=Out&&(in_.brake>.05f||in_.hand||sim_.kmh()>1.f)&&!(sim_.reversing()&&in_.gas<.05f);
  brakeGlow_+=((brake?1.f:0.f)-brakeGlow_)*std::min(1.f,dt*18.f);
  if(!mats_){ mats_=true; lamp_.clear(); shown_=arc_=mirror_=-1; r_->forEachDrawable([&](Drawable& d){ if(!M.alive(d.material)) return; const std::string& n=M.name(d.material); const size_t k=n.rfind(':'); if(k==std::string::npos) return; const std::string m=n.substr(k+1); if(m.rfind("auto_",0)!=0) return; int what=0,idx=0;
      if(m=="auto_espejo") what=10; else if(m=="auto_led") what=1; else if(m=="auto_led_rojo") what=2; else if(m=="auto_freno") what=3; else if(m=="auto_retro") what=4; else if(m=="auto_led_teal") what=5; else if(m=="auto_ambiente") what=6; else if(m=="auto_tablero"||m=="auto_pantalla") what=7; else if(m.rfind("auto_d_",0)==0&&m.size()>=9){ what=8; idx=(m[7]-'0')*7+(m[8]-'a'); } else if(m.rfind("auto_arc_",0)==0){ what=9; idx=std::atoi(m.c_str()+9); }
      if(m=="auto_sombra") M.setScalar(d.material,"Specular",0.f); if(!what) return; for(const Lamp& l:lamp_) if(l.m.index==d.material.index) return; lamp_.push_back({d.material,what,idx}); }); }
  const float ni=night?1.f:0.f; for(const Lamp& l:lamp_){ float e=-1.f; switch(l.what){ case 1: e=full?(night?7.f:4.f):on?1.6f:.35f; break; case 2: e=(full?1.7f:on?.9f:.12f)+brakeGlow_*(night?5.f:3.4f); break; case 3: e=.03f+brakeGlow_*(night?7.f:5.f); break; case 4: e=st_==Drive&&sim_.reversing()?(night?4.f:2.5f):0.f; break;
      case 5: e=on?1.2f+1.1f*ni:.35f; break; case 6: e=st_!=Out?(night?.75f:1.1f):.15f; break; case 7: e=st_!=Out?(night?.55f:1.25f):0.f; break; default: break; } if(e>=0.f) M.setScalar(l.m,"EmissiveIntensity",e); }
  const Vec3 o=sim_.origin(); const Quat q=sim_.rotation(); for(int i=0;i<2;i++) if(LightDesc* h=r_->light(head_[i])){ h->enabled=full&&night; if(!h->enabled) continue; h->position=o+q.rotate(i?Vec3{9.5f,2.6f,0}:Vec3{2.2f,.80f,0}); const Vec3 d=q.rotate(i?Vec3{1.f,-.16f,0}:Vec3{1.f,-.10f,0}); h->direction=d*(1.f/length(d)); h->innerConeDeg=i?10.f:20.f; h->outerConeDeg=i?30.f:46.f; h->range=i?48.f:26.f; h->intensity=i?620.f:260.f; }   // low lamps graze the road: the far beam starts higher and further ahead, so it reaches
  if(LightDesc* t=r_->light(tail_)){ t->enabled=night&&(full||brakeGlow_>.05f); t->position=o+q.rotate({-3.4f,.42f,0}); t->intensity=(full?.9f:0.f)+brakeGlow_*5.f; }
  if(LightDesc* c=r_->light(cabin_)){ c->enabled=night&&st_!=Out&&cam_==1; c->position=o+q.rotate({-.05f,1.02f,0}); c->intensity=.85f; } }
void Car::dash(bool night){
  if(st_==Out){ if(shown_!=-9){ shown_=-9; arc_=-1; for(const Lamp& l:lamp_) if(l.what>=8) r_->materials().setScalar(l.m,"EmissiveIntensity",.02f); } }
  const bool unread=st_==Out||cam_!=1; if(hide_!=unread||hideN_!=lamp_.size()){ hide_=unread; hideN_=lamp_.size(); r_->forEachDrawable([&](Drawable& d){ for(const Lamp& l:lamp_) if(l.what>=8&&l.m.index==d.material.index) d.visible=!hide_; }); }   // 45 tiny draws, only while someone reads them
  if(st_==Out) return;
  const bool on=st_==In||st_==Drive; const int kmh=on?(int)(sim_.kmh()+.5f):-2, arc=on?std::max(1,(int)std::ceil(sim_.rpm()/sim_.spec.redline*15.f-.3f)):0, gear=!on?-1:st_!=Drive?0:sim_.reversing()?7:sim_.gear(); const bool man=sim_.manual(); if(kmh==shown_&&arc==arc_&&gear==gearShown_&&man==manShown_) return; shown_=kmh; arc_=arc; gearShown_=gear; manShown_=man; MaterialLibrary& M=r_->materials();
  static const uint8_t seg[10]={0b0111111,0b0000110,0b1011011,0b1001111,0b1100110,0b1101101,0b1111101,0b0000111,0b1111111,0b1101111}; const int n=std::max(0,std::min(999,kmh)), dg[3]={n/100,n/10%10,n%10};
  for(const Lamp& l:lamp_){ if(l.what==8){ const int c=l.index/7, s=l.index%7; if(c==3){ const int bits=gear<0?0:gear==0?0b1110011:gear==7?0b1010000:seg[gear]; M.setScalar(l.m,"EmissiveIntensity",bits>>s&1?(night?1.f:1.9f):.02f); continue; } if(c==4){ M.setScalar(l.m,"EmissiveIntensity",gear>=0&&(s==1)==man?(night?1.f:1.9f):.04f); continue; } const bool blank=kmh<0||(c==0&&n<100)||(c==1&&n<10); M.setScalar(l.m,"EmissiveIntensity",!blank&&(seg[dg[c]]>>s&1)?(night?1.f:1.9f):.02f); }
    else if(l.what==9) M.setScalar(l.m,"EmissiveIntensity",l.index<arc?(l.index>=12?(night?1.6f:2.8f):night?1.1f:2.f):.04f); } }
// The three mirrors share one picture taken from the tail (Renderer::renderMirror): sharp and frequent from the driver's seat, small and slower while they are a few pixels wide.
void Car::mirrors(){
  MirrorSettings& m=r_->settings.mirror; const bool on=st_!=Out, in=cam_==1; m.enabled=on; if(on){ const Quat q=sim_.rotation(); m.position=sim_.origin()+q.rotate({-2.30f,1.12f,0}); m.forward=q.rotate({-1.f,-.035f,0}); m.up=q.rotate({0,1,0}); m.width=in?480:256; m.height=in?110:60; m.everyFrames=in?2:3; m.maxDistance=in?110.f:60.f; m.minSize=in?.07f:.12f; }
  if((int)on==mirror_) return; mirror_=on; MaterialLibrary& M=r_->materials();
  for(const Lamp& l:lamp_) if(l.what==10){ const float c=on?.92f:.03f; M.setColor(l.m,"BaseColor",c,c,c*1.02f); M.setSwitches(l.m,on?kSwitchUnlit|kSwitchMirror:0u); } }                // parked: dark glass with the sky in it
void Car::sounds(float dt){
  const bool on=st_==Drive||st_==In||st_==Leave; const float v=std::fabs(sim_.speed()), k=cl(v/41.7f,0,1), in=cam_==1?.75f:1.f, load=sim_.throttle(), rev=sim_.rpm()/sim_.spec.redline;
  loop(vMotor_,"auto_motor",on&&v>.15f?in*(.05f+.17f*load+.05f*k+.09f*rev)*std::min(1.f,v*.5f):0.f,.46f+1.55f*rev+.25f*k); if(sim_.takeShifts()&&on) shot("auto_inicio",in*.10f,2.1f); loop(vRoll_,"auto_rodar",on||v>.5f?in*cl(v*.013f,0,.5f):0.f,.75f+.55f*k); loop(vSkid_,"auto_derrape",sim_.skid()>.06f&&v>2.f?in*.42f*sim_.skid():0.f,.86f+.25f*k);
  hitT_-=dt; const float hit=sim_.takeImpact(); if(hit>1.2f&&hitT_<=0.f){ hitT_=.25f; shot("auto_golpe",cl(hit*.09f,.15f,1.f),1.15f-.02f*std::min(12.f,hit)); } }
// ---- the driver: hips in the seat, back against it, hands on the rim, feet on the pedals (skeleton space: x left, y up, z forward, origin kHipUp under the hips) ----
void Car::pose(anim::Pose& p,const anim::Skeleton& sk,float dt){
  using namespace anim; (void)dt; static thread_local GlobalPose g; g.compute(sk,p); auto B=[&](const char* n){ return humanBone(sk,n); };
  auto M=[&](Vec3 c){ const Vec3 d=c-kHip; return Vec3{-d.z,d.y+kHipUp,d.x}; };            // car -> skeleton
  auto setQ=[&](int b,Quat q){ if(b<0) return; p.local[(size_t)b].r=(g.parentQ(sk,b).conjugate()*q).normalized(); g.compute(sk,p,b); };
  auto turn=[&](int b,Quat r){ if(b>=0) setQ(b,(r*g.q[(size_t)b]).normalized()); };
  auto lookAlong=[&](int b,Vec3 d0,Vec3 u0,Vec3 d1,Vec3 u1){ auto basis=[](Vec3 d,Vec3 u){ d=normalize(d); Vec3 s=normalize(cross(u,d)); u=cross(d,s); const Quat a=fromTo({0,0,1},d); const Vec3 y=a.rotate({0,1,0}); const float an=std::atan2(dot(cross(y,u),d),dot(y,u)); return (Quat::fromAxisAngle(d,an)*a).normalized(); }; turn(b,(basis(d1,u1)*basis(d0,u0).conjugate()).normalized()); };
  const int hips=B("Hips"); if(hips<0) return; const Vec3 par=sk.parentOf(hips)>=0?g.p[(size_t)sk.parentOf(hips)]:Vec3{}; p.local[(size_t)hips].t=g.parentQ(sk,hips).conjugate().rotate(Vec3{0,kHipUp,0}-par); g.compute(sk,p);
  { const Vec3 l=g.p[(size_t)B("LeftUpLeg")], r=g.p[(size_t)B("RightUpLeg")]; Vec3 s=l-r; s.y=0; turn(hips,fromTo(s,{1,0,0})); }                                  // square to the seat, whatever the idle clip was doing
  { const Vec3 up=g.p[(size_t)B("Spine2")]-g.p[(size_t)hips]; const float a=21.f*kPi/180.f; turn(hips,fromTo(up,{0,std::cos(a),-std::sin(a)})); }
  turn(B("Spine1"),ax({1,0,0},.05f)); turn(B("Spine2"),ax({1,0,0},.07f)); const float st=cl(sim_.steerAngle(),-.6f,.6f);
  { const int nk=B("Neck"), hd=B("Head"); if(nk>=0&&hd>=0){ turn(nk,ax({0,1,0},-st*.35f)*ax({1,0,0},.10f)); static thread_local const Skeleton* seen=nullptr; static thread_local Quat hb; if(seen!=&sk){ std::vector<Mat4> bg; sk.bindGlobals(bg); hb=BoneXform::fromMatrix(bg[(size_t)hd]).r.conjugate(); seen=&sk; }
    const Vec3 up=g.q[(size_t)hd].rotate(hb.rotate({0,1,0})), fw=g.q[(size_t)hd].rotate(hb.rotate({0,0,1})); lookAlong(hd,fw,up,{std::sin(-st*.7f),-.07f,std::cos(st*.7f)},{0,1,0}); } }
  auto limb=[&](int A,int K,int E,Vec3 to,Vec3 pole){ if(A<0||K<0||E<0) return; const Vec3 a=g.p[(size_t)A]; const float l1=length(g.p[(size_t)K]-a), l2=length(g.p[(size_t)E]-g.p[(size_t)K]); Vec3 d=to-a; float D=length(d); const float mx=(l1+l2)*.995f; if(D>mx){ d=d*(mx/D); D=mx; to=a+d; } const Vec3 u=d*(1.f/std::max(1e-4f,D)); const float x=(l1*l1-l2*l2+D*D)/(2*D), h=std::sqrt(std::max(0.f,l1*l1-x*x)); Vec3 n=pole-u*dot(pole,u); n=n*(1.f/std::max(1e-4f,length(n)));
    const Vec3 kn=a+u*x+n*h; turn(A,fromTo(g.p[(size_t)K]-a,kn-a)); turn(K,fromTo(g.p[(size_t)E]-g.p[(size_t)K],to-g.p[(size_t)K])); };
  // hands: the rim turns with the wheel, past half a turn of the wrist they stay and let it slide
  const float al=cl(handA_,-.85f,.85f); const Vec3 c=M(kWheelAt), rimUp{0,std::cos(kColumn),std::sin(kColumn)}, axis{0,-std::sin(kColumn),std::cos(kColumn)};
  for(int s=0;s<2;s++){ const float sg=s?-1.f:1.f, a0=.16f; const Vec3 rad=Vec3{1,0,0}*(sg*std::cos(al*sg+a0))+rimUp*std::sin(al*sg+a0), tan=(rimUp*std::cos(al*sg+a0)-Vec3{1,0,0}*(sg*std::sin(al*sg+a0))), grip=c+rad*(kRim+.004f);
    const std::string S=s?"Right":"Left"; auto N=[&](const char* n){ return B((S+n).c_str()); }; const Vec3 d=normalize(axis*.92f-rad*.38f); const Vec3 wrist=grip-d*.090f+rad*.016f;
    turn(N("Shoulder"),ax({0,1,0},-sg*.10f)); limb(N("Arm"),N("ForeArm"),N("Hand"),wrist,{sg*.75f,-1.f,-.25f});
    const int h=N("Hand"), m1=N("HandMiddle1"), i1=N("HandIndex1"), r1=N("HandPinky1"); if(h<0||m1<0||i1<0||r1<0) continue; lookAlong(h,g.p[(size_t)m1]-g.p[(size_t)h],g.p[(size_t)i1]-g.p[(size_t)r1],d,tan);
    const Vec3 curl=normalize(cross(d,rad*-1.f)); for(const char* f:{"Index","Middle","Ring","Pinky"}){ const float k[3]={.85f,1.25f,.80f}; for(int j=0;j<3;j++){ const int b=N((std::string("Hand")+f+char('1'+j)).c_str()); if(b<0) continue; turn(b,ax(curl,k[j])); } } }
  // feet
  const float gas=sim_.throttle(), brk=sim_.braking()?1.f:0.f; for(int s=0;s<2;s++){ const std::string S=s?"Right":"Left"; auto N=[&](const char* n){ return B((S+n).c_str()); }; const float press=s?std::max(gas,brk)*.03f:0.f; const Vec3 ank=M(s?Vec3{.33f+press,.300f,-.37f+(brk>.5f?.02f:.085f)}:Vec3{.31f,.300f,-.37f-.13f});
    limb(N("UpLeg"),N("Leg"),N("Foot"),ank,{s?-.16f:.22f,1.f,.25f}); const int f=N("Foot"), t=N("ToeBase"); if(f>=0&&t>=0){ const Vec3 d0=g.p[(size_t)t]-g.p[(size_t)f]; const float a=.42f-press*6.f; lookAlong(f,d0,g.p[(size_t)N("Leg")]-g.p[(size_t)f],{s?-.06f:.08f,std::sin(a)-.35f,std::cos(a)},{0,1,.4f}); } } }
}
