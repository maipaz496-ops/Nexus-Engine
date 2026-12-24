#include "City2.h"
#include "core/Json.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <unordered_map>
namespace nx::play {
namespace { constexpr int kLights=56, kSolids=36; const char* kSpecies[3]={"Platano","Fresno","Jacaranda"}; const float kTrunk[3]={.34f,.16f,.22f}; const Vec3 kGlow[4]={{.25f,.85f,1.f},{1.f,.22f,.62f},{1.f,.62f,.22f},{.55f,.35f,1.f}}, kLamp{1.f,.82f,.55f}, kLamp2{.80f,.88f,1.f};   // cyan, magenta, amber, violet; street lamps of the bridge and of the city
Vec3 turned(Vec3 v,int q){ for(;q>0;q--) v={v.z,v.y,-v.x}; return v; }
AABB turned(const AABB& b,int q,Vec3 at){ const Vec3 u=turned(b.min,q), v=turned(b.max,q); return {Vec3{std::min(u.x,v.x),b.min.y,std::min(u.z,v.z)}+at,Vec3{std::max(u.x,v.x),b.max.y,std::max(u.z,v.z)}+at}; }
float rnd(float a,float b){ const float v=std::sin(a*12.9898f+b*78.233f)*43758.547f; return v-std::floor(v); } }
bool City2::land(float x,float z,float in,Vec3& push,float& depth){
  static const float R[3][4]={{1.5f,398.5f,1.5f,398.5f},{390.f,1210.f,190.5f,209.5f},{1201.5f,3198.5f,-548.5f,948.5f}}; depth=1e9f;   // first city, bridge, second city
  for(int k=0;k<3;k++){ const float g=k==1?0.f:in, ax=R[k][0]+g-x, bx=x-R[k][1]+g, az=R[k][2]+g-z, bz=z-R[k][3]+g, m=std::max(std::max(ax,bx),std::max(az,bz)); if(m<=0.f) return true;
    if(m<depth){ depth=m; push=m==ax?Vec3{1,0,0}:m==bx?Vec3{-1,0,0}:m==az?Vec3{0,0,1}:Vec3{0,0,-1}; } }
  return false; }
float City2::gap(Vec3 p,float x0,float x1,float z0,float z1){ return std::hypot(std::max(0.f,std::max(x0-p.x,p.x-x1)),std::max(0.f,std::max(z0-p.z,p.z-z1))); }
void City2::create(World& w,Renderer& r,Scene& s,const std::string& assets){
  w_=&w; r_=&r; s_=&s; std::ifstream in(assets+"/models/park/ciudad2.json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json L; std::string pe; if(text.empty()||!Json::parse(text,L,&pe)||!L["cells"].isArray()) return;
  x0_=L["x0"].asFloat(); z0_=L["z0"].asFloat(); size_=L["cell"].asFloat(); ni_=(int)L["ni"].asNumber(); nj_=(int)L["nj"].asNumber(); for(const Json& c:L["cells"].items()) kind_.push_back((int)c.asNumber()); if((int)kind_.size()!=ni_*nj_) return;
  auto lamp=[](const Json& l){ return Lamp{l.at(0).asFloat(),l.at(1).asFloat(),l.at(2).asFloat(),l.at(3).asFloat(),l.at(4).asFloat(),l.items().size()>5?l.at(5).asFloat():0.f}; };
  for(const Json& c:L["corners"].items()){ Corner k; for(const Json& t:c["trees"].items()) k.trees.push_back({(int)t.at(0).asNumber(),t.at(1).asFloat(),t.at(2).asFloat()}); for(const Json& l:c["lamps"].items()) k.lamps.push_back(lamp(l)); corner_.push_back(std::move(k)); }
  for(const Json& l:L["bridge"]["lamps"].items()) bridgeLamps_.push_back(lamp(l)); for(int k:kind_) if(k<0||k>=(int)corner_.size()) return;
  if(L["kinds"].isArray()&&L["lots"].isArray()){
    for(const Json& k:L["kinds"].items()){ Kind n; n.top=k["top"].asFloat(); for(const Json& q:k["solids"].items()) n.solid.push_back({q.at(0).asFloat(),q.at(1).asFloat(),q.at(2).asFloat(),q.at(3).asFloat(),0.f,n.top});
      for(const Json& q:k["occ"].items()) n.hides.push_back({Vec3{q.at(0).asFloat(),q.at(2).asFloat(),q.at(4).asFloat()},Vec3{q.at(1).asFloat(),q.at(3).asFloat(),q.at(5).asFloat()}}); for(const Json& q:k["luz"].items()) n.glow.push_back({q.at(0).asFloat(),q.at(2).asFloat(),q.at(1).asFloat()}); kinds_.push_back(std::move(n)); }
    for(const Json& q:L["lots"].items()){ Lot l; l.kind=(int)q.at(0).asNumber(); l.at={q.at(1).asFloat(),.12f,q.at(2).asFloat()}; l.turn=(int)q.at(3).asNumber()&3; if(l.kind>=0&&l.kind<(int)kinds_.size()) lots_.push_back(l); } built_.resize(lots_.size()); }
  if(const Json& E=L["elev"];E.isObject()){
    for(const Json& u:E["units"].items()) units_.push_back({u.at(0).asString(),Vec3{u.at(1).asFloat(),0,u.at(2).asFloat()},(int)u.at(3).asNumber()&3,(int)u.at(4).asNumber()&3}); up_.resize(units_.size());
    for(const Json& q:E["feet"].items()) feet_.push_back({q.at(0).asFloat()-q.at(2).asFloat(),q.at(0).asFloat()+q.at(2).asFloat(),q.at(1).asFloat()-q.at(3).asFloat(),q.at(1).asFloat()+q.at(3).asFloat(),0.f,9.f});
    auto loop=[](const Json& j){ const Json& a=j["loop"]; return Loop{a.at(0).asFloat(),a.at(1).asFloat(),a.at(2).asFloat(),a.at(3).asFloat(),j["bend"].asFloat(),j["y"].asFloat()}; }; road_=loop(E["motorway"]); rail_=loop(E["railway"]); for(const Json& q:E["stops"].items()) stops_.push_back({q.at(0).asFloat(),0,q.at(1).asFloat()}); }
  for(ObjectId id:w.allIds()){ const Object* o=w.find(id); if(!o) continue; if(o->name=="Kit ciudad") kitId_=id; else if(o->name=="Arboleda y faroles") treesId_=id; else if(o->name.rfind("Ciudad poste",0)==0) solids_.push_back(id); }
  LightDesc l; l.type=LightType::Point; l.color={1.f,.82f,.55f}; l.intensity=185.f; l.range=27.f; l.castShadows=false; l.enabled=false; for(int i=0;i<kLights;i++) lights_.push_back(r.addLight(l));
  cells_.resize(kind_.size()); blocks_.resize(12); spans_.resize(8); ok_=kitId_&&treesId_; }
// Copies of everything the pieces are made of, taken once the models are loaded and tuned; the originals stay out of sight.
bool City2::collect(){
  const ModelInstance *k=w_->modelInstance(kitId_), *t=w_->modelInstance(treesId_); if(!k||!t) return false; std::unordered_map<uint32_t,std::string> name;
  const Scene& s=*s_; for(Entity e:k->nodes) if(e.valid()) name[e.index]=s.get(e).name; std::map<std::string,bool> seen;
  for(Entity e:t->nodes) if(e.valid()){ std::string n=s.get(e).name; while(!n.empty()&&n.back()>='0'&&n.back()<='9') n.pop_back(); if(!n.empty()&&!seen[n]){ seen[n]=true; name[e.index]=n; } }
  r_->forEachDrawable([&](Drawable& d){ auto it=name.find(d.entity.index); if(it==name.end()) return; Drawable c=d; c.visible=true; kit_[it->second].push_back(c); }); if(kit_.size()<20){ kit_.clear(); return false; }
  std::unordered_map<uint32_t,bool> own; for(Entity e:k->nodes) if(e.valid()) own[e.index]=true; r_->forEachDrawable([&](Drawable& d){ if(own.count(d.entity.index)) d.visible=false; }); return true; }
void City2::put(Piece& p,const Kit& k,Vec3 at,float yaw,float scale,bool light){
  if(k.empty()) return; const Entity e=s_->create("ciudad"); { Node& n=s_->get(e); n.position=at; n.rotation=Quat::fromAxisAngle({0,1,0},yaw); n.scale={scale,scale,scale}; } p.parts.push_back(e); dirty_=true;
  for(Drawable d:k){ d.entity=e; d.visible=true; if(d.lodGroup!=0xFFFFFFFFu){ d.lodLevel=0xFF; d.lodFade=1.f; } if(light){ d.castShadows=false; d.wind=0.f; } r_->add(d); } }
void City2::clear(Piece& p){ for(Entity e:p.parts) s_->destroy(e); if(!p.parts.empty()) dirty_=dead_=true; p.parts.clear(); p.level=0; }
void City2::cell(int c,int level){
  Piece& p=cells_[(size_t)c]; if(p.level==level) return; clear(p); p.level=(uint8_t)level; if(!level) return; const int k=kind_[(size_t)c]; const Vec3 o{x0_+size_*((float)(c%ni_)+.5f),0,z0_+size_*((float)(c/ni_)+.5f)}; const std::string n=std::to_string(k);
  if(level==1){ put(p,kit_["F"+n],o,0,1,true); return; }
  for(int q=0;q<4;q++) put(p,kit_["N"+n+"_"+std::to_string(q)],o);
  for(const Tree& t:corner_[(size_t)k].trees){ const float a=rnd(o.x+t.x,o.z+t.z); put(p,kit_[kSpecies[t.kind]],o+Vec3{t.x,.10f,t.z},a*6.283f,.88f+.20f*rnd(t.z+o.z,t.x+o.x)); }
  for(const Lamp& l:corner_[(size_t)k].lamps) put(p,kit_["Farol"],o+Vec3{l.x,.12f,l.z},l.yaw); }
void City2::stretch(int k,int level){
  Piece& p=spans_[(size_t)k]; if(p.level==level) return; clear(p); p.level=(uint8_t)level; if(!level) return; if(level==1){ put(p,kit_["PF"+std::to_string(k)],{},0,1,true); return; }
  for(int q=0;q<2;q++) put(p,kit_["PN"+std::to_string(k*2+q)],{}); for(const Lamp& l:bridgeLamps_) if((int)((l.x-x0_+800.f)/100.f)==k) put(p,kit_["Farol"],{l.x,l.y,l.z},l.yaw); }
// Along the loop, clockwise seen from above, from its north-west corner; `side` metres to the right of the direction of travel.
void City2::Loop::at(float s,float side,Vec3& p,float& yaw)const{
  const float L=length(), a[4]={x1-x0-2*r,z1-z0-2*r,x1-x0-2*r,z1-z0-2*r}, b=kPi*.5f*r; const Vec3 from[4]={{x0+r,0,z0},{x1,0,z0+r},{x1-r,0,z1},{x0,0,z1-r}}, d[4]={{1,0,0},{0,0,1},{-1,0,0},{0,0,-1}}; s-=L*std::floor(s/L);
  for(int k=0;k<4;k++){ Vec3 dir=d[k], right{-dir.z,0,dir.x}; float q=0; Vec3 c;
    if(s<a[k]) c=from[k]+dir*s; else if((s-=a[k])<b||k==3){ q=s/r; const Vec3 o=from[k]+dir*a[k]+right*r; c=o-right*(r*std::cos(q))+dir*(r*std::sin(q)); const Vec3 e=dir; dir=e*std::cos(q)+right*std::sin(q); right={-dir.z,0,dir.x}; } else { s-=b; continue; }
    p=c+right*side; p.y=y; yaw=std::atan2(-dir.z,dir.x); return; } }
float City2::Loop::nearest(Vec3 q)const{ float best=1e9f, at_s=0; const float L=length(); for(float s=0;s<L;s+=40.f){ Vec3 p; float w; at(s,0,p,w); const float d=std::hypot(p.x-q.x,p.z-q.z); if(d<best){ best=d; at_s=s; } } return at_s; }
// Two trains on opposite tracks, five cars each, that stop at the stations; the cars of the motorway are a few that change places: only those within 480 m exist. No physics.
void City2::traffic(float dt){
  if(units_.empty()) return; if(clock_==0) if(const char* c=std::getenv("NX_CLOCK")) clock_=std::atof(c); clock_+=dt; const auto place=[&](Entity e,Vec3 p,float yaw){ Node& n=s_->get(e); n.position=p; n.rotation=Quat::fromAxisAngle({0,1,0},yaw); };
  if(at_.x<x0_-1500.f) return;
  if(train_.empty()&&kit_.count("TRA")){
    for(int k=0;k<10;k++){ Piece q; put(q,kit_[k%5==0||k%5==4?"TRA":"TRM"],{0,-60.f,0},0,1,true); train_.push_back({q.parts.empty()?Entity{}:q.parts[0],k}); }
    for(int k=0;k<44;k++){ Piece q; put(q,kit_["AU"+std::to_string(k%3)],{0,-60.f,0},0,1,true); cars_.push_back({q.parts.empty()?Entity{}:q.parts[0],k}); } }
  const float L=rail_.length();                                                 // 24 m/s with a stop of 9 s: distance as a function of time, eased around the stations
  static std::vector<float> stop; if(stop.empty()){ for(Vec3 q:stops_) stop.push_back(rail_.nearest(q)); std::sort(stop.begin(),stop.end()); }
  const auto run=[&](double t,bool back){ const size_t n=stop.size(); if(!n) return (float)std::fmod(t*24.0,(double)L); double lap=0; for(size_t i=0;i<n;i++){ const float g=stop[(i+1)%n]-stop[i]+(i+1==n?L:0.f); lap+=g/24.0+15.0; } t=std::fmod(t,lap); if(back) t=lap-t;
    for(size_t i=0;i<n;i++){ const float g=stop[(i+1)%n]-stop[i]+(i+1==n?L:0.f), T=g/24.f+6.f; if(t<T){ const float u=(float)t, ac=4.f, vA=ac*.5f*6.f*2.f; (void)vA; const float e=u<6.f?2.f*u*u:u>T-6.f?g-2.f*(T-u)*(T-u):72.f+(u-6.f)*(g-144.f)/(T-12.f); return stop[i]+e; } t-=T; if(t<9.0) return stop[(i+1)%n]; t-=9.0; } return stop[0]; };
  for(Mover& m:train_){ if(!m.e.valid()) continue; const bool back=m.kind>=5; const int k=m.kind%5; const float s=run(clock_+(back?95.0:0.0),back)+(36.f-18.4f*(float)k)*(back?-1.f:1.f); Vec3 p; float yaw; rail_.at(s,back?-2.05f:2.05f,p,yaw); place(m.e,p,yaw+((back?1:0)^(k==4?1:0)?kPi:0.f)); }
  const float R=road_.length(), mid=road_.nearest(at_), gapm=88.f; const bool near_=gap(at_,road_.x0,road_.x1,road_.z0,road_.z1)<700.f; const int each=(int)cars_.size()/4;
  for(Mover& m:cars_){ if(!m.e.valid()) continue; const int lane=m.kind%4, i=m.kind/4; const bool back=lane>1; const float speed=(lane&1)?23.f:29.f, off=(lane&1)?4.45f:1.85f; const double shift=clock_*speed;   // a car is number k of its lane for ever; the pool only decides who draws it
    const double base=back?(double)(R-mid):(double)mid; int64_t k=(int64_t)std::floor((base-480.0-shift)/gapm); k+=((int64_t)i-k%each+each)%each; const float jitter=rnd((float)(k%997),(float)lane)*50.f; double s=shift+(double)k*gapm+jitter; Vec3 p; float yaw; road_.at((float)std::fmod(back?R*8.0-std::fmod(s,(double)R):s+R*8.0,(double)R),back?-off:off,p,yaw); if(!near_) p.y=-60.f; place(m.e,p,back?yaw+kPi:yaw); }
  s_->updateTransforms(); }
bool City2::update(Vec3 at,Vec3 v,bool night,float dt){
  if(!ok_) return false; const bool jump=!ready_||length(at-at_)>30.f; int light=jump?999:5, corners=jump?999:1; at_=at;   // a few pieces per frame, so that no frame has to wait; all of them after a jump
  if(!ready_){ if(!collect()) return false; ready_=true; put(towers_,kit_["PT"],{}); }
  dirty_=dead_=false; const Vec3 ahead=at+v*.8f; const float bx=x0_-800.f;
  for(int b=0;b<12;b++){ const int bi=b%4, bj=b/4; const float X=x0_+500.f*(float)bi, Z=z0_+500.f*(float)bj, d=std::min(gap(at,X,X+500.f,Z,Z+500.f),gap(ahead,X,X+500.f,Z,Z+500.f)); Piece& p=blocks_[(size_t)b];
    const bool split=d<(p.level==2?mid+40.f:mid); const int lv=split?2:d<(p.level==1?far+60.f:far)?1:0;                      // 2: its corners are drawn one by one
    if(lv!=2&&(p.level==2||lv!=p.level)){ clear(p); p.level=(uint8_t)lv; if(lv==1) put(p,kit_["S"+std::to_string(b)],{X+250.f,0,Z+250.f},0,1,true); }
    bool all=true; for(int j=bj*5;j<bj*5+5;j++) for(int i=bi*5;i<bi*5+5;i++){ const int c=j*ni_+i, now=cells_[(size_t)c].level; if(!split){ if(now&&--light>=0) cell(c,0); continue; }
      const float cx=x0_+size_*(float)i, cz=z0_+size_*(float)j, q=std::min(gap(at,cx,cx+size_,cz,cz+size_),gap(ahead,cx,cx+size_,cz,cz+size_)); int want=q<(now==2?show+10.f:show)?2:1;
      if(want==now) continue; if(!now&&want==1&&--light<0){ all=false; continue; } if(now&&q>8.f&&--corners<0) continue; cell(c,want); }
    if(split&&all&&p.level!=2){ clear(p); p.level=2; } }                                                                    // the coarse block goes once all its corners are there
  { const float d=gap(at,bx,x0_,185.f,215.f); const bool split=d<(deck_.level==2?mid+40.f:mid); const int lv=split?2:d<far?1:0; if(lv!=deck_.level){ clear(deck_); deck_.level=(uint8_t)lv; if(lv==1) put(deck_,kit_["PS"],{},0,1,true); }
    for(int k=0;k<8;k++){ const float a=bx+100.f*(float)k, q=std::min(gap(at,a,a+100.f,185.f,215.f),gap(ahead,a,a+100.f,185.f,215.f)); stretch(k,!split?0:q<(spans_[(size_t)k].level==2?show+10.f:show)?2:1); } }
  { int whole=jump?999:1; for(size_t i=0;i<lots_.size();i++){ const Lot& l=lots_[i]; Piece& p=built_[i]; const float q=std::min(gap(at,l.at.x-36.f,l.at.x+36.f,l.at.z-36.f,l.at.z+36.f),gap(ahead,l.at.x-36.f,l.at.x+36.f,l.at.z-36.f,l.at.z+36.f)); const int lv=q<(p.level==2?tall+12.f:tall)?2:q<(p.level==1?1680.f:1620.f)?1:0;   // beyond that the far plane would cut it in two
      if(lv==p.level||(p.level&&--whole<0)) continue; clear(p); p.level=(uint8_t)lv; if(lv) put(p,kit_[(lv==2?"EN":"EF")+std::to_string(l.kind)],l.at,kPi*.5f*(float)l.turn,1.f,lv==1); } }
  { int some=jump?999:2; for(size_t i=0;i<units_.size();i++){ const Unit& u=units_[i]; Piece& p=up_[i]; const float q=std::min(gap(at,u.at.x-50.f,u.at.x+50.f,u.at.z-50.f,u.at.z+50.f),gap(ahead,u.at.x-50.f,u.at.x+50.f,u.at.z-50.f,u.at.z+50.f)); const int lv=q<(p.level==2?72.f:60.f)?2:q<(p.level==1?1680.f:1620.f)?1:0;
      if(lv==p.level||(p.level&&--some<0)) continue; clear(p); p.level=(uint8_t)lv; if(!lv) continue; const float yaw=kPi*.5f*(float)u.turn; put(p,kit_[u.kind+(lv==2?"N":"F")],u.at,yaw,1.f,lv==1); const bool bend=u.kind.size()>1&&u.kind[1]=='C'; put(p,kit_[std::string(u.kind[0]=='H'?"L":"M")+(bend?"C":"")+std::to_string(u.col)],u.at,yaw,1.f,true); } }
  { const float d=at.x-(x0_-800.f); const int lv=d>=far?2:d>(first_.level?260.f:300.f)?1:0; if(lv!=first_.level){ clear(first_); first_.level=(uint8_t)lv; if(lv==1) put(first_,kit_["C1"],{},0,1,true); } }      // 2: too far to be seen at all
  traffic(dt); if(dead_) r_->removeDeadDrawables(*s_); if(dirty_) s_->updateTransforms();
  if(night!=night_||std::hypot(at.x-pool_.x,at.z-pool_.z)>6.f||std::fabs(at.y-pool_.y)>4.f) pools(night);
  return dirty_; }
void City2::pools(bool night){
  pool_=at_; night_=night; struct Near { float d; Vec3 p, c{}; }; std::vector<Near> L, P; const float R=170.f;
  auto lamp=[&](const Lamp& l,float ox,float oz){ const float d=std::hypot(ox+l.hx-at_.x,oz+l.hz-at_.z); if(d<R) L.push_back({d,{ox+l.hx,l.y+6.7f,oz+l.hz},ox>0.f?kLamp2:kLamp}); const float q=std::hypot(ox+l.x-at_.x,oz+l.z-at_.z); if(q<45.f) P.push_back({q,{ox+l.x,.11f,oz+l.z}}); };
  if(at_.x>x0_-800.f-R){ for(const Lamp& l:bridgeLamps_) lamp(l,0,0);
    for(int c=0;c<(int)kind_.size();c++){ const float ox=x0_+size_*((float)(c%ni_)+.5f), oz=z0_+size_*((float)(c/ni_)+.5f); if(std::fabs(ox-at_.x)>R+50.f||std::fabs(oz-at_.z)>R+50.f) continue; const Corner& k=corner_[(size_t)kind_[(size_t)c]];
      for(const Lamp& l:k.lamps) lamp(l,ox,oz); for(const Tree& t:k.trees){ const float q=std::hypot(ox+t.x-at_.x,oz+t.z-at_.z); if(q<45.f) P.push_back({q,{ox+t.x,kTrunk[t.kind],oz+t.z}}); } } }
  walls_.clear(); r_->occluderBoxes.clear(); std::vector<std::pair<float,const Lot*>> by; for(const Lot& l:lots_){ const float d=std::hypot(l.at.x-at_.x,l.at.z-at_.z); if(d<480.f) by.push_back({d,&l}); if(d>R+40.f) continue; const Kind& k=kinds_[(size_t)l.kind];
    for(const Vec3& g:k.glow){ const Vec3 v=turned(Vec3{g.x,0,g.z},l.turn)+l.at; const float q=std::hypot(v.x-at_.x,v.z-at_.z); if(q<R) L.push_back({q*.7f,{v.x,9.5f,v.z},kGlow[(int)g.y&3]}); }
    if(d<130.f) for(const CarSim::Box& b:k.solid){ const AABB t=turned(AABB{Vec3{b.x0,0,b.z0},Vec3{b.x1,b.y1,b.z1}},l.turn,l.at); if(gap(at_,t.min.x,t.max.x,t.min.z,t.max.z)<30.f) walls_.push_back({t.min.x,t.max.x,t.min.z,t.max.z,0.f,b.y1}); } }
  for(const CarSim::Box& b:feet_) if(gap(at_,b.x0,b.x1,b.z0,b.z1)<30.f) walls_.push_back(b);
  std::sort(by.begin(),by.end(),[](const auto& a,const auto& b){ return a.first<b.first; }); for(size_t i=0;i<by.size()&&r_->occluderBoxes.size()<60;i++) for(const AABB& b:kinds_[(size_t)by[i].second->kind].hides) r_->occluderBoxes.push_back(turned(b,by[i].second->turn,by[i].second->at));   // what stands behind them is not drawn
  auto closer=[](const Near& a,const Near& b){ return a.d<b.d; }; std::sort(L.begin(),L.end(),closer); std::sort(P.begin(),P.end(),closer);
  for(size_t i=0;i<lights_.size();i++) if(LightDesc* l=r_->light(lights_[i])){ l->enabled=night&&i<L.size(); if(l->enabled){ l->position=L[i].p; l->color=L[i].c; const bool neon=L[i].p.y>9.f&&L[i].p.x>x0_; l->intensity=neon?640.f:185.f; l->range=neon?36.f:25.f; } }
  posts_.clear(); for(const Near& n:P) posts_.push_back(n.p);
  for(size_t i=0;i<solids_.size();i++){ Transform t=w_->worldTransform(solids_[i]); const Vec3 to=i<P.size()&&P[i].p.y>0.f?Vec3{P[i].p.x,1.5f+(P[i].p.x<x0_?15.f:0.f),P[i].p.z}:Vec3{0,-90.f,0}; if(length(t.position-to)>.01f){ t.position=to; w_->setWorldTransform(solids_[i],t); } } }
int City2::cornerAt(float x,float z,float& u,float& v)const{ if(!ok_) return -1; const int i=(int)std::floor((x-x0_)/size_), j=(int)std::floor((z-z0_)/size_); if(i<0||j<0||i>=ni_||j>=nj_) return -1; u=x-x0_-size_*(float)i; v=z-z0_-size_*(float)j; return kind_[(size_t)(j*ni_+i)]; }
std::string City2::report()const{ if(at_.x<x0_) return "puente"; const int i=std::max(0,std::min(ni_-1,(int)((at_.x-x0_)/size_))), j=std::max(0,std::min(nj_-1,(int)((at_.z-z0_)/size_))); return std::string("2-")+(char)('A'+j)+std::to_string(i+1); }
}
