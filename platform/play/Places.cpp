#include "Places.h"
#include "audio/AudioClip.h"
#include "audio/AudioMixer.h"
#include "core/Json.h"
#include "editor/Editor.h"
#include "render/Renderer.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iterator>
namespace nx::play {
namespace { float cl(float v,float a,float b){ return std::max(a,std::min(b,v)); } float ease(float t){ t=cl(t,0,1); return t*t*(3-2*t); } Quat ry(float a){ return Quat::fromAxisAngle({0,1,0},a); } }
// ---- set-up ----
std::shared_ptr<const audio::AudioClip> loadClip(const std::string& f){ std::shared_ptr<audio::AudioClip> c; std::ifstream in(f,std::ios::binary); if(!in) return c; std::vector<char> b((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); c=std::make_shared<audio::AudioClip>(); if(!audio::loadWav((const uint8_t*)b.data(),b.size(),*c)) c.reset(); return c; }
void Places::shot(const std::string& n,float vol,float pitch){ auto it=clips_.find(n); if(it==clips_.end()) it=clips_.emplace(n,loadClip(assets_+"/audio/park/"+n+".wav")).first; if(!it->second) return; audio::VoiceParams p; p.volume=vol; p.pitch=pitch; p.spatial=false; p.priority=7; ed_->audioSystem().mixer().play(it->second,p); }
void Places::create(World& w,Renderer& r,editor::Editor& e,const std::string& assets){
  w_=&w; r_=&r; ed_=&e; assets_=assets; std::ifstream in(assets+"/models/park/park_layout.json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json L; std::string pe; if(!Json::parse(text,L,&pe)||!L["places"].isArray()||!L["storeys"].isObject()) return;
  for(char k:{'A','B','C','H'}){ const Json& s=L["storeys"][std::string(1,k)]; if(!s.isObject()) return; Storey& o=kinds_[k]; o.w=s["w"].asFloat(); o.d=s["d"].asFloat(); o.h=s["h"].asFloat(); if(s["floors"].isArray()) for(const Json& q:s["floors"].items()) o.floors.push_back({q.at(0).asFloat(),q.at(1).asFloat(),q.at(2).asFloat(),q.at(3).asFloat(),q.at(4).asFloat()});
    for(const Json& b:s["solids"].items()){ std::array<float,6> v; for(size_t i=0;i<6;i++) v[i]=b.at(i).asFloat(); o.solids.push_back(v); } for(const Json& b:s["doors"].items()){ std::array<float,4> v; for(size_t i=0;i<4;i++) v[i]=b.at(i).asFloat(); o.doors.push_back(v); } }
  half_=L["lift"]["half"].asFloat(); depth_=L["lift"]["depth"].asFloat(); liftZ_=L["lift"]["z"].asFloat(); width_=L["lift"]["door"].asFloat(); std::map<std::string,ObjectId> id;
  for(ObjectId i:w.allIds()){ const Object* o=w.find(i); if(o&&o->name.rfind("Lugar ",0)==0) id[o->name.substr(6)]=i; }
  auto get=[&](const std::string& n){ auto it=id.find(n); return it==id.end()?(ObjectId)0:it->second; }; char b[40];
  for(auto& [k,s]:kinds_){ s.model=get(std::string("piso ")+(char)k); for(size_t i=0;i<s.solids.size();i++){ std::snprintf(b,sizeof b,"solido %c%03d",(char)k,(int)i); const ObjectId o=get(b); if(!o||!s.model) return; s.boxes.push_back(o); } }
  for(int t=0;t<2;t++) for(int i=0;;i++){ std::snprintf(b,sizeof b,"puerta %d%02d",t,i); const ObjectId o=get(b); if(!o) break; leaves_[t].push_back(o); } for(int i=0;;i++){ std::snprintf(b,sizeof b,"traba %02d",i); const ObjectId o=get(b); if(!o) break; stops_.push_back(o); }
  cabin_=get("cabina"); slide_[0]=get("hoja 0"); slide_[1]=get("hoja 1"); gate_=get("porton"); num_[0]=get("numero 0"); num_[1]=get("numero 1"); if(!cabin_||!slide_[0]||!slide_[1]||!gate_||!num_[0]||!num_[1]||leaves_[0].empty()||leaves_[1].empty()) return;
  for(const Json& p:L["places"].items()){ Place q; q.kind=p["kind"].asString()[0]; q.name=p["name"].asString(); q.at={p["x"].asFloat(),p["y"].asFloat(),p["z"].asFloat()}; q.yaw=p["yaw"].asFloat(); q.floors=(int)p["floors"].asFloat(); q.first=p["first"].asFloat(); q.fh=p["fh"].asFloat(); q.roof=p["roof"].asFloat(); places_.push_back(q); }
  for(auto& [k,s]:kinds_){ hide(s.model); for(ObjectId o:s.boxes) hide(o); } for(auto& v:leaves_) for(ObjectId o:v) hide(o); for(ObjectId o:stops_) hide(o); for(ObjectId o:{cabin_,slide_[0],slide_[1],gate_,num_[0],num_[1]}) hide(o); }
bool Places::hall(Hall& h)const{ if(laid_<0) return false; const Place& p=places_[(size_t)laid_]; h.place=laid_; h.level=laidLevel_; h.kind=(char)p.kind; h.at={p.at.x,levelY(p,laidLevel_),p.at.z}; h.yaw=p.yaw; return true; }
Vec3 Places::out(const Place& p,Vec3 l,float y)const{ const Vec3 q=ry(p.yaw).rotate(l); return {p.at.x+q.x,y+q.y,p.at.z+q.z}; }
Vec3 Places::in(const Place& p,Vec3 v)const{ return ry(-p.yaw).rotate({v.x-p.at.x,0,v.z-p.at.z}); }
void Places::put(ObjectId id,Vec3 at,float yaw){ Transform t=w_->worldTransform(id); const Quat r=ry(yaw); if(length(t.position-at)<1e-4f&&std::fabs(t.rotation.x*r.x+t.rotation.y*r.y+t.rotation.z*r.z+t.rotation.w*r.w)>.9999995f) return; t.position=at; t.rotation=r;   // nothing moved: no work for the world, the physics or the renderer
  w_->setWorldTransform(id,t); }
void Places::hide(ObjectId id){ if(id) put(id,{0,-90.f,0},0); }
// Puts the furnished storey (and its walls and doors) of a place on one of its floors; level 0 of a tower and its roof have none.
void Places::lay(int place,int level){
  const bool has=place>=0&&(places_[(size_t)place].floors==0||(level>=1&&level<=places_[(size_t)place].floors)); if(!has) place=level=-1; if(place==laid_&&level==laidLevel_) return;
  if(laid_>=0){ memory_[laid_*64+laidLevel_]=doors_; Storey& s=kinds_[places_[(size_t)laid_].kind]; if(place<0||places_[(size_t)place].kind!=places_[(size_t)laid_].kind){ hide(s.model); for(ObjectId o:s.boxes) hide(o); } }
  for(auto& v:leaves_) for(ObjectId o:v) hide(o); for(ObjectId o:stops_) hide(o); laid_=place; laidLevel_=level; doors_.clear(); if(place<0) return;
  const Place& p=places_[(size_t)place]; Storey& s=kinds_[p.kind]; const float y=levelY(p,level); put(s.model,out(p,{},y),p.yaw);
  for(size_t i=0;i<s.boxes.size();i++){ const auto& b=s.solids[i]; put(s.boxes[i],out(p,{(b[0]+b[1])*.5f,(b[2]+b[3])*.5f,(b[4]+b[5])*.5f},y),p.yaw); }
  auto it=memory_.find(place*64+level); if(it!=memory_.end()&&it->second.size()==s.doors.size()) doors_=it->second; else doors_.assign(s.doors.size(),Hinge{}); for(Hinge& h:doors_){ h.speed=0; h.closing=false; } }
void Places::number(int n){ if(n==shownNum_) return; shownNum_=n; for(MaterialHandle m:numbers_){ const float v[2]={(float)(n%8)*.125f,(float)(n/8)*.25f}; r_->materials().setVector(m,"UVOffset",v,2); } }
void Places::liftParts(){
  if(cabPlace_<0){ for(ObjectId o:{cabin_,slide_[0],slide_[1],gate_,num_[0],num_[1]}) hide(o); return; }
  const Place& p=places_[(size_t)cabPlace_]; const float y=levelY(p,cabLevel_), k=ease(open_)*.74f; put(cabin_,out(p,{0,0,liftZ_},y),p.yaw); put(slide_[0],out(p,{k,0,liftZ_-.13f},y),p.yaw); put(slide_[1],out(p,{-k,0,liftZ_-.13f},y),p.yaw+kPi);
  { Transform t=w_->worldTransform(num_[1]); if(t.scale.x>.7f){ t.scale=t.scale*.55f; w_->setWorldTransform(num_[1],t); } }
  if(open_<.7f) put(gate_,out(p,{0,1.2f,liftZ_-.08f},y),p.yaw); else hide(gate_); put(num_[0],out(p,{0,2.56f,liftZ_+.02f},y),p.yaw); put(num_[1],out(p,{half_-.14f,1.98f,liftZ_-.95f},y),p.yaw-kPi*.5f); }
int Places::nearDoor()const{
  if(laid_<0) return -1; const Place& p=places_[(size_t)laid_]; const auto it=kinds_.find(p.kind); const Vec3 l=in(p,feet_); if(std::fabs(feet_.y-levelY(p,laidLevel_))>1.f) return -1; int best=-1; float bd=1.35f;
  for(size_t i=0;i<doors_.size();i++){ const auto& d=it->second.doors[i]; const float a=d[2]+doors_[i].angle; const float mx=d[0]+std::cos(a)*width_*.6f, mz=d[1]-std::sin(a)*width_*.6f, cx=d[0]+std::cos(d[2])*width_*.5f, cz=d[1]-std::sin(d[2])*width_*.5f, q=std::min(std::hypot(l.x-mx,l.z-mz),std::hypot(l.x-cx,l.z-cz)); if(q<bd){ bd=q; best=(int)i; } }
  return best; }
// ---- every frame, before Editor::simulate ----
void Places::update(float dt,bool night,bool away){
  if(places_.empty()||!ed_->rig()||!ed_->rig()->active()) return; editor::PlayerRig& rig=*ed_->rig(); feet_=rig.feet(); away_=away; t_+=dt; slam_-=dt;
  if(lift_!=Moving&&lift_!=Closing){                                                                                    // which building, which floor
    int best=-1; float bd=26.f; for(size_t i=0;i<places_.size();i++){ const Place& p=places_[i]; const Storey& s=kinds_[p.kind]; const Vec3 l=in(p,feet_); const float d=std::hypot(std::max(0.f,std::fabs(l.x)-s.w),std::max(0.f,std::fabs(l.z)-s.d)); if(d<bd){ bd=d; best=(int)i; } }
    cur_=best; level_=0; onRoof_=false; if(best>=0){ const Place& p=places_[(size_t)best]; float e=1e9f; for(int l=0;l<=(p.floors?p.floors+1:0);l++){ const float d=std::fabs(feet_.y-levelY(p,l)); if(d<e){ e=d; level_=l; } } onRoof_=p.floors&&level_>p.floors; }
    lay(best,level_); }
  if(lift_==Closed&&(cabPlace_!=cur_||cabLevel_!=level_)&&(cur_<0||places_[(size_t)cur_].floors)){ cabPlace_=cur_; cabLevel_=level_; number(cur_<0?0:level_>places_[(size_t)cur_].floors?30:level_); }
  inCab_=atLift_=false;
  if(cur_>=0&&cabPlace_==cur_&&places_[(size_t)cur_].floors){ const Place& p=places_[(size_t)cur_]; const Vec3 l=in(p,feet_); inCab_=std::fabs(l.x)<half_&&l.z<liftZ_-.12f&&l.z>liftZ_-depth_-.1f&&(lift_==Moving||std::fabs(feet_.y-levelY(p,cabLevel_))<1.2f); atLift_=!inCab_&&std::fabs(l.x)<1.7f&&l.z>=liftZ_-.12f&&l.z<liftZ_+2.2f&&std::fabs(feet_.y-levelY(p,level_))<1.f; }
  switch(lift_){
    case Closed: if(inCab_&&t_>.5f){ lift_=Opening; t_=0; } break;                                                      // nobody stays locked in
    case Called: if(t_>.9f){ lift_=Opening; t_=0; shot("ascensor_llega",.5f); shot("ascensor_puerta",.35f); } break;
    case Opening: open_=std::min(1.f,open_+dt*1.25f); if(open_>=1.f){ lift_=Open; t_=idle_=0; } break;
    case Open: idle_=inCab_||atLift_?0.f:idle_+dt; if(idle_>2.5f){ lift_=Closing; target_=cabLevel_; t_=0; shot("ascensor_puerta",.3f,.95f); } break;
    case Closing: if(target_==cabLevel_&&(atLift_||inCab_)){ lift_=Opening; break; } open_=std::max(0.f,open_-dt*1.35f); if(open_<=0.f){ t_=0; if(inCab_&&target_!=cabLevel_){ lift_=Moving; from_=cabLevel_; jumped_=false; shot("ascensor_viaje",.45f); } else lift_=Closed; } break;
    case Moving: { Place& p=places_[(size_t)cabPlace_]; const float len=1.6f+.32f*std::min(12.f,std::fabs((float)(target_-from_))), k=cl(t_/len,0,1); const int at=from_+(int)std::lround((target_-from_)*ease(k)); number(at>p.floors?30:at);
      if(!jumped_&&k>.5f){ jumped_=true; const float dy=levelY(p,target_)-levelY(p,cabLevel_); cabLevel_=target_; level_=target_; lay(cur_,target_); liftParts(); (void)dy; }
      { Vec3 l=in(p,feet_); const float y=levelY(p,cabLevel_); l={cl(l.x,-.75f,.75f),0,cl(l.z,liftZ_-depth_+.75f,liftZ_-.65f)}; const Vec3 q=out(p,l,y); if(std::hypot(q.x-feet_.x,q.z-feet_.z)>.01f||std::fabs(feet_.y-y)>.05f){ rig.teleport({q.x,y+.01f,q.z}); feet_={q.x,y,q.z}; } }     // held inside the cabin: walls and floor arrive one physics step later than she does
      if(k>=1.f){ lift_=Opening; t_=0; shot("ascensor_llega",.55f); shot("ascensor_puerta",.35f); } break; } }
  if(inCab_&&!away){                                                                                                    // the cabin is too small for the usual camera: up in the corner behind her, same heading, so the stick keeps its meaning
    const Place& p=places_[(size_t)cabPlace_]; const float y=levelY(p,cabLevel_), yaw=rig.cameraYaw(), q=lift_==Moving?std::sin(clock_*31.f)*.0016f:0.f; const Vec3 back{std::sin(yaw),0,std::cos(yaw)}; Vec3 l=in(p,feet_+back*2.f); l={cl(l.x,-half_+.28f,half_-.28f),0,cl(l.z,liftZ_-depth_+.26f,liftZ_-.32f)};
    Vec3 eye=out(p,l,y+2.20f+q); const float d=std::hypot(eye.x-feet_.x,eye.z-feet_.z); Camera c; c.position=eye; c.yaw=yaw; c.pitch=-std::atan2(2.20f-1.25f,std::max(.7f,d)); c.fovY=1.45f; c.nearZ=.05f; c.farZ=lift_==Moving?6.f:1200.f; rig.setCamera(&c); hum_=1; }
  else if(hum_){ hum_=0; if(!away) rig.setCamera(nullptr); }
  liftParts();
  if(laid_>=0){ const Place& p=places_[(size_t)laid_]; const Storey& s=kinds_[p.kind]; const Vec3 l=in(p,feet_); const float y=levelY(p,laidLevel_); const bool here=std::fabs(feet_.y-y)<1.2f&&!away; size_t used[2]={0,0};
    for(size_t i=0;i<doors_.size();i++){ const auto& d=s.doors[i]; Hinge& h=doors_[i]; const float c=std::cos(d[2]), q=std::sin(d[2]), dx=l.x-d[0], dz=l.z-d[1]; const int ev=stepHinge(h,width_,here?dx*c-dz*q:-9.f,here?dx*q+dz*c:-9.f,.30f,dt); if(ev==1) shot("puerta_cierra",.5f); else if(ev==2&&slam_<=0){ slam_=.4f; shot("puerta_tope",.3f); }
      const int t=d[3]>.5f?1:0; if(used[t]<leaves_[t].size()) put(leaves_[t][used[t]++],out(p,{d[0],0,d[1]},y),p.yaw+d[2]+h.angle); if(i<stops_.size()){ if(h.latched) put(stops_[i],out(p,{d[0]+c*width_*.5f,1.05f,d[1]-q*width_*.5f},y),p.yaw+d[2]); else hide(stops_[i]); } } }
  clock_+=dt; screens(dt,night); }
void Places::use(){
  if(away_) return; const int d=nearDoor(); if(atLift_&&lift_==Closed){ lift_=Called; t_=0; shot("ascensor_boton",.4f); return; }
  if(d<0) return; const Place& p=places_[(size_t)laid_]; const auto& q=kinds_[p.kind].doors[(size_t)d]; const Vec3 l=in(p,feet_); const float c=std::cos(q[2]), s=std::sin(q[2]), dx=l.x-q[0], dz=l.z-q[1]; const bool was=doors_[(size_t)d].latched; pushHinge(doors_[(size_t)d],dx*c-dz*s,dx*s+dz*c); if(was) shot("puerta_abre",.5f); }
void Places::go(int level){ if(cabPlace_<0||!inCab_||(lift_!=Open&&lift_!=Opening)) return; const Place& p=places_[(size_t)cabPlace_]; if(level<0||level>p.floors+1||level==cabLevel_) return; target_=level; lift_=Closing; t_=0; shot("ascensor_boton",.4f); shot("ascensor_puerta",.3f,.95f); }
PlaceState Places::state()const{ PlaceState s; if(cur_<0||away_) return s; const Place& p=places_[(size_t)cur_]; s.floors=p.floors; s.level=lift_==Moving?std::max(0,shownNum_==30?p.floors+1:shownNum_):level_; s.cabin=inCab_; s.moving=lift_==Moving||(lift_==Closing&&target_!=cabLevel_); s.target=target_;
  if(!inCab_){ const int d=nearDoor(); if(atLift_&&lift_==Closed) s.prompt=3; else if(atLift_&&lift_==Called) s.prompt=4; else if(d>=0) s.prompt=doors_[(size_t)d].latched?1:2; } return s; }
// ---- LED screens that change picture, signs, beacons on the masts, floor numbers ----
void Places::screens(float,bool night){
  MaterialLibrary& M=r_->materials(); if(!mats_){ mats_=true; numbers_.clear(); screens_.clear(); signs_.clear(); beacons_.clear(); shownNum_=-9; auto add=[](std::vector<MaterialHandle>& v,MaterialHandle m){ for(auto& q:v) if(q.index==m.index) return; v.push_back(m); };
    r_->forEachDrawable([&](Drawable& d){ if(!M.alive(d.material)) return; const std::string& n=M.name(d.material); const size_t k=n.rfind(':'); if(k==std::string::npos) return; const std::string m=n.substr(k+1); if(m=="numeros") add(numbers_,d.material); else if(m=="pantalla") add(screens_,d.material); else if(m=="cartel") add(signs_,d.material); else if(m=="baliza") add(beacons_,d.material); });
    if(cabPlace_>=0) number(cabLevel_>places_[(size_t)cabPlace_].floors?30:cabLevel_); else number(0); }
  const int pic=(int)(clock_/7.f)%4; const float in=std::fmod(clock_,7.f), v[2]={(pic%2)*.5f,(pic/2)*.25f}, fade=std::min(1.f,std::min(in,7.f-in)*4.f); for(auto m:screens_){ M.setVector(m,"UVOffset",v,2); M.setScalar(m,"EmissiveIntensity",(night?.95f:1.9f)*(.15f+.85f*fade)); }
  for(auto m:signs_) M.setScalar(m,"EmissiveIntensity",night?.85f:.80f); for(auto m:numbers_) M.setScalar(m,"EmissiveIntensity",night?1.1f:1.7f); const float b=std::fmod(clock_,1.6f)<.35f?1.f:0.f; for(auto m:beacons_) M.setScalar(m,"EmissiveIntensity",(night?6.f:2.5f)*b+.05f); }
int Places::floorAt(Vec3 q)const{
  if(cur_<0||away_) return -1; if(inCab_) return 7; const Place& p=places_[(size_t)cur_]; auto it=kinds_.find(p.kind); if(it==kinds_.end()) return -1; const Storey& s=it->second; const Vec3 l=in(p,q);
  if(onRoof_&&q.y>levelY(p,level_)-1.f) return l.z<-5.4f?4:2; if((p.floors&&level_<1)||std::fabs(l.x)>s.w||std::fabs(l.z)>s.d||std::fabs(q.y-levelY(p,level_))>1.2f) return -1;
  int g=6; for(const auto& f:s.floors) if(l.x>=f[1]&&l.x<=f[2]&&l.z>=f[3]&&l.z<=f[4]) g=(int)f[0]; return g; }
}
