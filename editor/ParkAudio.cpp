#include "ParkAudio.h"
#include "Editor.h"
#include "animation/AnimationSystem.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iterator>
namespace nx::editor {
float ParkAudio::rnd(){ seed_^=seed_<<13; seed_^=seed_>>17; seed_^=seed_<<5; return (float)(seed_&0xFFFFFF)/16777216.f; }
ParkAudio::Surface ParkAudio::surfaceAt(float x,float z){
  if(x>=400&&x<=1200&&std::fabs(z-200.f)<15.f) return Surface::Hard;     // bridge
  if(x>1200&&x<3200&&z>-550&&z<950){ const float u=std::fabs(std::fmod(x-1200.f,100.f)-50.f), v=std::fabs(std::fmod(z+550.f,100.f)-50.f); return u<11.f||v<11.f?Surface::Hard:Surface::Grass; }   // second city: streets every 100 m
  if(x<0||z<0||x>400||z>400) return Surface::Sand;
  if((x>185&&x<215)||(z>185&&z<215)) return Surface::Hard;             // streets and sidewalks
  if(x>10&&x<180&&z>225&&z<390) return Surface::Hard;                  // plaza
  return Surface::Grass; }
float ParkAudio::seaDistance(float x,float z){ auto in=[&](float a,float b,float c,float d){ return std::max(0.f,std::min(std::min(x-a,b-x),std::min(z-c,d-z))); }; return std::max(in(0,400,0,400),in(1200,3200,-550,950)); }
ParkAudio::Clip ParkAudio::clip(const std::string& file){
  auto it=clips_.find(file); if(it!=clips_.end()) return it->second; Clip out;
  std::ifstream in(ed_.bundledAssetsRoot+"/audio/"+file+".wav",std::ios::binary);
  if(in){ std::vector<char> b((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); auto c=std::make_shared<audio::AudioClip>(); if(audio::loadWav((const uint8_t*)b.data(),b.size(),*c)) out=c; }
  return clips_[file]=out; }
audio::VoiceId ParkAudio::play(const std::string& file,float volume,float pitch,const Vec3* at){
  Clip c=clip(file); if(!c) return 0; audio::VoiceParams p; p.volume=volume; p.pitch=pitch; p.spatial=at!=nullptr; if(at){ p.position=*at; p.minDistance=8.f; p.maxDistance=110.f; p.rolloff=Rolloff::Linear; } return ed_.audioSystem().mixer().play(c,p); }
void ParkAudio::loop(audio::VoiceId& v,const std::string& file,float volume){
  audio::AudioMixer& m=ed_.audioSystem().mixer(); if(volume<.004f){ if(v){ m.stop(v); v=0; } return; }
  Clip c=clip(file); if(!c) return; audio::VoiceParams p; p.volume=volume; p.loop=true; p.spatial=false; p.priority=10; if(!v||!m.isActive(v)) v=m.play(c,p); else m.setParams(v,p); }
// The moment a foot comes down, read from the pose that was drawn, so the sound lands with the shoe at any speed. False when the pose gives nothing (then a clock keeps the pace).
bool ParkAudio::planted(float dt,int& side){
  anim::Locomotion* l=ed_.animationSystem().locomotion(ed_.rig()->object()); if(!l||(l->state()!=anim::Locomotion::Loco&&l->state()!=anim::Locomotion::RunStop&&l->state()!=anim::Locomotion::LandRun)){ feet_=false; return false; }
  bool hit=false; for(int k=0;k<2;k++){ const float y=l->footModel(k).y; if(!feet_){ footY_[k]=lo_[k]=hi_[k]=y; up_[k]=false; continue; }
    lo_[k]=std::min(y,lo_[k]+(hi_[k]-lo_[k])*dt*.5f); hi_[k]=std::max(y,hi_[k]-(hi_[k]-lo_[k])*dt*.5f); const float span=hi_[k]-lo_[k], u=span>1e-6f?(y-lo_[k])/span:0.f;      // height of the foot between its lowest and highest of the last strides
    if(u>.55f) up_[k]=true; else if(up_[k]&&u<.22f&&y<=footY_[k]){ up_[k]=false; hit=true; side=k; } footY_[k]=y; }
  feet_=true; return hit; }
void ParkAudio::step(const Vec3& f,float speed,bool wading,int side){
  static const char* kName[kGrounds]={"cesped","asfalto","vereda","tierra","grava","madera","piso","metal","arena"};
  const bool run=speed>2.6f; const float vol=(.60f+.34f*std::min(1.f,speed/4.5f))*(.86f+.28f*rnd()), pitch=(side?1.02f:.985f)*(.955f+.09f*rnd());
  auto pick=[&](int memo,int n){ int v=(int)(rnd()*(float)n); if(v>=n) v=n-1; if(v==last_[memo]) v=(v+1)%n; last_[memo]=v; return std::to_string(v+1); };        // never the same recording twice in a row
  if(wading){ play("park/step_water_"+pick(0,3),vol*.9f,pitch); count.waterSteps++; return; }
  int g=-1; if(underfoot) g=underfoot(f); if(g<0||g>=kGrounds){ const Surface s=surfaceAt(f.x,f.z); g=s==Surface::Hard?Paving:s==Surface::Grass?GrassG:SandG; }
  count.steps++; count.ground[g]++; play(std::string("park/pie_")+kName[g]+(run?"_c":"_")+pick(run?1:2,run?5:6),vol,pitch); play("park/ropa_"+pick(3,4),vol*(run?.34f:.22f),pitch); }
void ParkAudio::shutdown(){ audio::AudioMixer& m=ed_.audioSystem().mixer(); for(audio::VoiceId* v:{&wind_,&sea_,&night_}){ if(*v) m.stop(*v); *v=0; } park_=-1; vWind_=vSea_=vNight_=0; t_=0; ground_=true; swim_=false; airT_=0; }
void ParkAudio::tick(float dt){
  if(park_<0){ park_=0; for(ObjectId id:ed_.world().allIds()){ const Object* o=ed_.world().find(id); if(o&&(o->name=="Pasto parque"||o->name=="Pasto noreste")){ park_=1; break; } } if(park_){ ed_.audioSystem().mixer().setLimiter(true); lastY_=ed_.playerFeet().y; } }
  if(!park_||!ed_.rig()) return; dt=std::max(1e-4f,std::min(.1f,dt)); t_+=dt; PlayerRig& r=*ed_.rig(); const Vec3 f=r.feet(); const bool ride=r.riding(); const float speed=ride?0.f:r.speedNow(), day=ed_.environmentSystem().daylight();
  float surf=-1e9f; const bool water=ed_.waterSystem().surfaceAny(f.x,f.z,surf); const bool wading=water&&surf-f.y>.06f&&seaDistance(f.x,f.z)<=0.f, swim=r.swimming(), ground=r.grounded(); const float vy=(f.y-lastY_)/dt; lastY_=f.y;
  // ---- player ----
  if(ride){ stepT_=.3f; airT_=0; fall_=0; }
  else if(swim&&!swim_&&t_>1.f){ play("park/splash",.75f,.95f+.1f*rnd()); count.splashes++; strokeT_=.5f; }
  if(ride){} else if(swim){ strokeT_-=dt; if(strokeT_<=0.f&&speed>.4f){ play(rnd()<.5f?"park/swim_1":"park/swim_2",.55f,.9f+.2f*rnd()); count.strokes++; strokeT_=1.05f; } stepT_=.2f; airT_=0; }
  else {
    if(!ground){ if(airT_<=0.f&&vy>1.5f&&t_>1.f){ step(f,1.2f,wading); count.steps--; count.jumps++; } airT_+=dt; fall_=std::min(fall_,vy); }
    else { if(airT_>.18f&&t_>1.f){ const float hit=std::min(1.f,.45f-fall_*.09f); step(f,4.f*hit+1.f,wading); if(!wading) play(rnd()<.5f?"park/caida_1":"park/caida_2",std::min(1.f,.45f+.6f*hit),.94f+.10f*rnd()); count.landings++; stepT_=.28f; } airT_=0; fall_=0; }
    int side=0; const bool hit=planted(dt,side); quiet_+=dt; stepT_-=dt;
    if(ground&&speed>.35f){ if(hit&&quiet_>.13f){ step(f,speed,wading,side); quiet_=0; stepT_=1.6f*std::max(.27f,.62f-.085f*speed); }
      else if(stepT_<=0.f){ step(f,speed,wading,variant_^=1); quiet_=0; stepT_=std::max(.27f,.62f-.085f*speed); } } else stepT_=std::min(std::max(stepT_,.12f),.25f); }
  ground_=ground; swim_=swim;
  // ---- surroundings (volumes glide, so crossing the park has no jumps) ----
  const float sd=seaDistance(f.x,f.z), near=std::max(0.f,1.f-sd/130.f), gust=.75f+.25f*std::sin(t_*.23f)*std::sin(t_*.071f+1.f), k=1.f-std::exp(-dt*1.2f);
  vSea_+=(.05f+.75f*near*near-vSea_)*k; vWind_+=((.28f+.16f*near)*gust-vWind_)*k; const float dark=std::max(0.f,std::min(1.f,(.45f-day)/.35f)); vNight_+=(.30f*dark*(1.f-.8f*near*near)-vNight_)*k;
  loop(sea_,"madero/amb_lapping",vSea_); loop(wind_,"madero/amb_wind",vWind_); loop(night_,"park/crickets",vNight_);
  if(day>.5f){
    birdT_-=dt; if(birdT_<=0.f){ birdT_=2.5f+7.f*rnd(); const float a=rnd()*6.283f, d=12.f+30.f*rnd(); const Vec3 at=f+Vec3{std::cos(a)*d,5.f,std::sin(a)*d};
      if(surfaceAt(at.x,at.z)!=Surface::Sand){ play("park/bird_"+std::to_string(1+(int)(rnd()*2.999f)),.55f,.92f+.16f*rnd(),&at); count.birds++; } }
    if(near>.35f){ gullT_-=dt; if(gullT_<=0.f){ gullT_=7.f+12.f*rnd(); static const char* g[3]={"madero/gull_a","madero/gull_b","madero/gull_c"}; const float a=rnd()*6.283f; const Vec3 at=f+Vec3{std::cos(a)*35.f,14.f,std::sin(a)*35.f}; play(g[(int)(rnd()*2.999f)],.4f,.92f+.16f*rnd(),&at); count.gulls++; } } }
}
}
