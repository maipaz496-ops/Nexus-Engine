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
  if(L["districts"].isArray()) for(const Json& n:L["districts"].items()) names_.push_back(n.asString());
  if(const Json& E=L["elev"];E.isObject()){
    for(const Json& u:E["units"].items()) units_.push_back({u.at(0).asString(),Vec3{u.at(1).asFloat(),0,u.at(2).asFloat()},(int)u.at(3).asNumber()&3,(int)u.at(4).asNumber()&3}); up_.resize(units_.size());
    for(const Json& q:E["feet"].items()) feet_.push_back({q.at(0).asFloat()-q.at(2).asFloat(),q.at(0).asFloat()+q.at(2).asFloat(),q.at(1).asFloat()-q.at(3).asFloat(),q.at(1).asFloat()+q.at(3).asFloat(),0.f,9.f});
    auto loop=[](const Json& j){ const Json& a=j["loop"]; return Loop{a.at(0).asFloat(),a.at(1).asFloat(),a.at(2).asFloat(),a.at(3).asFloat(),j["bend"].asFloat(),j["y"].asFloat()}; }; road_=loop(E["motorway"]); rail_=loop(E["railway"]); for(const Json& q:E["stops"].items()) stops_.push_back({q.at(0).asFloat(),0,q.at(1).asFloat()}); }
  if(L["locales"].isArray()&&L["kinds"].isArray()){
    for(const Json& n:L["locales"].items()){ Room q; q.name=n.asString(); std::ifstream f(assets+"/models/park/local_"+q.name+".json",std::ios::binary); const std::string t((std::istreambuf_iterator<char>(f)),std::istreambuf_iterator<char>()); Json J; if(Json::parse(t,J,&pe)){ q.floor=(int)J["floor"].asNumber(); if(J["half"].isNumber()){ q.solo=true; q.w=J["half"].asFloat()+.2f; q.d=J["depth"].asFloat()+.2f; q.h=J["height"].asFloat(); q.door=J["door"].asFloat(); q.slide=q.door-.08f; q.near=42.f; } for(const Json& b:J["solids"].items()) q.solid.push_back({b.at(0).asFloat(),b.at(1).asFloat(),b.at(2).asFloat(),b.at(3).asFloat(),b.at(4).asFloat(),b.at(5).asFloat()}); } rooms_.push_back(std::move(q)); }
    for(size_t i=0;i<lots_.size();i++) for(const Json& q:L["kinds"].items()[(size_t)lots_[i].kind]["loc"].items()){ Shop s; s.at=turned(Vec3{q.at(0).asFloat(),0,q.at(1).asFloat()},lots_[i].turn)+lots_[i].at; s.at.y=.165f; s.turn=(lots_[i].turn+(int)q.at(2).asNumber())&3; s.kind=(int)q.at(3).asNumber(); s.lot=(int)i; if(s.kind>=0&&s.kind<(int)rooms_.size()) shops_.push_back(std::move(s)); }
    if(L["solo"].isArray()) for(const Json& q:L["solo"].items()){ Shop s; s.kind=(int)q.at(0).asNumber(); s.at={q.at(1).asFloat(),.165f,q.at(2).asFloat()}; s.turn=(int)q.at(3).asNumber()&3; s.lot=-1; if(s.kind>=0&&s.kind<(int)rooms_.size()) shops_.push_back(std::move(s)); } }
  for(ObjectId id:w.allIds()){ const Object* o=w.find(id); if(!o) continue; if(o->name.rfind("Local solido ",0)==0){ for(Room& q:rooms_) if(o->name.compare(13,q.name.size()+1,q.name+" ")==0) q.boxes.push_back(id); } if(o->name=="Kit ciudad") kitId_=id; else if(o->name=="Arboleda y faroles") treesId_=id; else if(o->name.rfind("Ciudad poste",0)==0) solids_.push_back(id); }
  LightDesc l; l.type=LightType::Point; l.color={1.f,.82f,.55f}; l.intensity=185.f; l.range=27.f; l.castShadows=false; l.enabled=false; for(int i=0;i<kLights;i++) lights_.push_back(r.addLight(l));
  cells_.resize(kind_.size()); blocks_.resize(12); spans_.resize(8); ok_=kitId_&&treesId_; }
// Copies of everything the pieces are made of, taken once the models are loaded and tuned; the originals stay out of sight.
bool City2::collect(){
  const ModelInstance *k=w_->modelInstance(kitId_), *t=w_->modelInstance(treesId_); if(!k||!t) return false; std::unordered_map<uint32_t,std::string> name;
  const Scene& s=*s_; for(Entity e:k->nodes) if(e.valid()) name[e.index]=s.get(e).name; std::map<std::string,bool> seen;
  for(Entity e:t->nodes) if(e.valid()){ std::string n=s.get(e).name; while(!n.empty()&&n.back()>='0'&&n.back()<='9') n.pop_back(); if(!n.empty()&&!seen[n]){ seen[n]=true; name[e.index]=n; } }
  r_->forEachDrawable([&](Drawable& d){ auto it=name.find(d.entity.index); if(it==name.end()) return; Drawable c=d; c.visible=true; kit_[it->second].push_back(c); }); if(kit_.size()<20){ kit_.clear(); return false; }
  for(Room& q:rooms_){ ObjectId id=0; for(ObjectId o:w_->allIds()){ const Object* b=w_->find(o); if(b&&b->name=="Local "+q.name) id=o; } const ModelInstance* m=id?w_->modelInstance(id):nullptr; if(!m) continue; std::unordered_map<uint32_t,std::string> nm; for(Entity e:m->nodes) if(e.valid()) nm[e.index]=q.name+":"+s.get(e).name;
    r_->forEachDrawable([&](Drawable& d){ auto it=nm.find(d.entity.index); if(it==nm.end()) return; Drawable c=d; c.visible=true; c.castShadows=false; kit_[it->second].push_back(c); d.visible=false; }); }
  std::unordered_map<uint32_t,bool> own; for(Entity e:k->nodes) if(e.valid()) own[e.index]=true; r_->forEachDrawable([&](Drawable& d){ if(own.count(d.entity.index)) d.visible=false; }); return true; }
Entity City2::spawn(const std::string& n){ auto it=kit_.find(n); if(!ready_||it==kit_.end()) return {}; Piece q; put(q,it->second,{0,-60.f,0},0,1,true); return q.parts.empty()?Entity{}:q.parts[0]; }
void City2::move(Entity e,Vec3 at,float yaw){ Node& n=s_->get(e); n.position=at; n.rotation=Quat::fromAxisAngle({0,1,0},yaw); }
void City2::drop(Entity e){ s_->destroy(e); r_->removeDeadDrawables(*s_); }
City2::Solo City2::solo(const std::string& n)const{ for(const Shop& s:shops_) if(s.lot<0&&rooms_[(size_t)s.kind].name==n) return {true,s.at,s.turn,s.p.level}; return {}; }
Vec3 City2::from(const Solo& s,Vec3 p)const{ return s.at+turned(p,s.turn); }
bool City2::sheltered(Vec3 p)const{ for(const Shop& s:shops_) if(s.lot<0){ const Room& R=rooms_[(size_t)s.kind]; const Vec3 q=within(s,p); if(std::fabs(q.x)<R.w+1.6f&&q.z<3.4f&&q.z>-R.d-1.6f) return true; } return false; }
float City2::roof(float x,float z)const{
  if(!ok_||x<x0_) return -1.f; float top=sheltered({x,0,z})?7.4f:-1.f; for(const Lot& l:lots_){ if(std::fabs(x-l.at.x)>45.f||std::fabs(z-l.at.z)>45.f) continue; const Kind& k=kinds_[(size_t)l.kind]; for(const CarSim::Box& b:k.solid){ const AABB t=turned(AABB{Vec3{b.x0,0,b.z0},Vec3{b.x1,b.y1,b.z1}},l.turn,l.at); if(x>t.min.x-.6f&&x<t.max.x+.6f&&z>t.min.z-.6f&&z<t.max.z+.6f) top=std::max(top,b.y1); } }
  const auto over=[&](const Loop& q,float h){ if(q.x1<=q.x0) return; const bool in=x>q.x0-h&&x<q.x1+h&&z>q.z0-h&&z<q.z1+h; if(in&&(std::min(std::fabs(x-q.x0),std::fabs(x-q.x1))<h||std::min(std::fabs(z-q.z0),std::fabs(z-q.z1))<h)) top=std::max(top,q.y-.9f); }; over(road_,6.6f); over(rail_,4.4f); return top; }
void City2::open(std::vector<Open>& o)const{ for(size_t i=0;i<shops_.size();i++) if(shops_[i].p.level==2) o.push_back({(int)i,shops_[i].kind,shops_[i].turn,shops_[i].at}); }
int City2::counterAt(Vec3 p)const{ if(near_<0) return -1; const Shop& s=shops_[(size_t)near_]; const Vec3 q=within(s,p); return s.p.level==2&&s.lot>=0&&std::fabs(q.x)<2.9f&&q.z<-6.3f&&q.z>-9.2f&&q.y>-.4f&&q.y<2.f?s.kind:-1; }
Vec3 City2::within(const Shop& s,Vec3 p)const{ return turned(p-s.at,(4-s.turn)&3); }
int City2::floorAt(Vec3 p)const{ if(near_<0) return -1; const Shop& s=shops_[(size_t)near_]; const Vec3 q=within(s,p); const Room& R=rooms_[(size_t)s.kind]; return std::fabs(q.x)<R.w&&q.z<.05f&&q.z>-R.d&&q.y>-.4f&&q.y<R.h-.2f?R.floor:-1; }
bool City2::room(Vec3 p,float r[5])const{ if(near_<0) return false; const Shop& s=shops_[(size_t)near_]; if(s.p.level!=2) return false; (void)p; const Room& R=rooms_[(size_t)s.kind]; const AABB b=turned(AABB{Vec3{.2f-R.w,0,.2f-R.d},Vec3{R.w-.2f,R.h,0.f}},s.turn,s.at); r[0]=b.min.x; r[1]=b.max.x; r[2]=b.min.z; r[3]=b.max.z; r[4]=R.h; return true; }
// Shops one can walk into: the furnished room exists within 26 m, its closed front as far as the detailed building does. Glass doors slide open for whoever comes near; the solid parts of each kind stand at the closest shop of that kind.
void City2::premises(float dt){
  if(shops_.empty()) return; near_=-1; float best=50.f; std::vector<std::pair<float,int>> by(rooms_.size(),{60.f,-1}); int fresh=length(at_-pool_)>30.f?99:1;
  int far=length(at_-pool_)>30.f?999:6; const float seen=std::max(reach,60.f)*1.15f;
  for(size_t i=0;i<shops_.size();i++){ Shop& s=shops_[i]; const Room& R=rooms_[(size_t)s.kind]; const bool whole=s.lot<0?gap(at_,s.at.x,s.at.x,s.at.z,s.at.z)<1500.f:built_[(size_t)s.lot].level>=2&&std::fabs(s.at.x-at_.x)<seen+40.f&&std::fabs(s.at.z-at_.z)<seen+40.f; float d=1e9f; if(whole){ const Vec3 q=within(s,at_); d=std::hypot(std::max(0.f,std::fabs(q.x)-R.w),std::max(0.f,std::max(q.z,-R.d-q.z))); } const std::string k=R.name+":";
    int lv=!whole?0:d<R.near+(s.p.level==2?4.f:0.f)&&kit_.count(k+"IN0")?2:d<(s.p.level==3?86.f:78.f)?3:d<seen?4:s.lot<0?5:0; if(lv==2&&s.p.level!=2&&--fresh<0) lv=s.p.level?s.p.level:3; if(lv!=s.p.level&&lv!=2&&--far<0) continue;
    if(lv!=s.p.level){ clear(s.p); s.p.level=(uint8_t)lv; s.open=0; const float yaw=kPi*.5f*(float)s.turn; if(s.lot<0&&lv){ put(s.p,kit_[k+"CA"],s.at,yaw,1.f,lv!=2); if(lv==5) put(s.p,kit_[k+"CF"],s.at,yaw,1.f,true); } if(lv==5) continue; if(lv>=3){ const std::string q=k+(lv==3?"IL":"IK")+((s.turn&1)?"1":"0"); put(s.p,kit_[kit_.count(q)?q:"TAPA"+std::to_string(s.kind)],s.at,yaw,1.f,true); } else if(lv==2){ put(s.p,kit_[k+((s.turn&1)?"IN1":"IN0")],s.at,yaw,1.f,true); put(s.p,kit_[k+"PU"],s.at,yaw,1.f,true); put(s.p,kit_[k+"PU"],s.at,yaw,1.f,true); put(s.p,kit_[k+"VD"],s.at,yaw,1.f,true); s.open=-1.f; } }
    if(lv==2){ if(d<best){ best=d; near_=(int)i; } if(d<by[(size_t)s.kind].first) by[(size_t)s.kind]={d,(int)i}; const Vec3 q=within(s,at_); const float want=std::fabs(q.x)<R.door+2.15f&&q.z<3.4f&&q.z>-4.f?1.f:0.f, was=s.open; s.open=was<0.f?0.f:was+(want-was)*std::min(1.f,dt*5.f);
      const size_t first=s.lot<0?2:1; if(std::fabs(s.open-was)>1e-4f&&s.p.parts.size()>=first+2) for(int h=0;h<2;h++){ Node& n=s_->get(s.p.parts[first+(size_t)h]); const float x=(h?1.f:-1.f)*(R.door+s.open*R.slide); n.position=s.at+turned(Vec3{x,.0f,-.18f-.05f},s.turn); n.rotation=Quat::fromAxisAngle({0,1,0},kPi*.5f*(float)s.turn+(h?kPi:0.f)); dirty_=true; } } }
  for(size_t k=0;k<rooms_.size();k++){ Room& R=rooms_[k]; const int to=by[k].second; if(to<0||to==R.laid) continue; R.laid=to; const Shop& s=shops_[(size_t)to]; const Quat rot=Quat::fromAxisAngle({0,1,0},kPi*.5f*(float)s.turn);
    for(size_t i=0;i<R.boxes.size()&&i<R.solid.size();i++){ const auto& b=R.solid[i]; Transform t=w_->worldTransform(R.boxes[i]); t.position=s.at+turned(Vec3{(b[0]+b[1])*.5f,(b[2]+b[3])*.5f,(b[4]+b[5])*.5f},s.turn); t.rotation=rot; w_->setWorldTransform(R.boxes[i],t); } } }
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
int City2::district(float x,float z){ return x<1950.f?(z<200.f?3:4):x<2750.f?(z<-200.f?0:z<200.f?1:5):z<200.f?2:6; }   // as barrio() in tools/park_elevados.py
bool City2::update(Vec3 at,Vec3 v,bool night,float dt){
  if(!ok_) return false; if(!names_.empty()){ if(at.x<x0_) here_.clear(); else { const int k=district(at.x,at.z); bool stay=false; for(int i=0;i<4;i++){ const int n=district(at.x+(i==0?15.f:i==1?-15.f:0.f),at.z+(i==2?15.f:i==3?-15.f:0.f)); stay=stay||(n<(int)names_.size()&&names_[(size_t)n]==here_); } if(!stay&&k<(int)names_.size()) here_=names_[(size_t)k]; } } const bool jump=!ready_||length(at-at_)>30.f; int light=jump?999:5, corners=jump?999:1; at_=at;   // a few pieces per frame, so that no frame has to wait; all of them after a jump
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
  { int whole=jump?999:2; for(size_t i=0;i<lots_.size();i++){ const Lot& l=lots_[i]; Piece& p=built_[i]; const float q=std::min(gap(at,l.at.x-36.f,l.at.x+36.f,l.at.z-36.f,l.at.z+36.f),gap(ahead,l.at.x-36.f,l.at.x+36.f,l.at.z-36.f,l.at.z+36.f)); int lv=q<(p.level==2?tall+12.f:tall)?2:q<(p.level==1?1680.f:1620.f)?1:0;   // beyond that the far plane would cut it in two
      if(lv==1&&q<std::max(reach,60.f)*(p.level==3?1.25f:1.15f)&&kit_.count("EH"+std::to_string(l.kind))) lv=3;      // the light one with open shops
      if(lv==p.level||(p.level&&--whole<0)) continue; clear(p); p.level=(uint8_t)lv; if(lv) put(p,kit_[(lv==2?"EN":lv==3?"EH":"EF")+std::to_string(l.kind)],l.at,kPi*.5f*(float)l.turn,1.f,lv!=2); } }
  { int some=jump?999:2; for(size_t i=0;i<units_.size();i++){ const Unit& u=units_[i]; Piece& p=up_[i]; const float q=std::min(gap(at,u.at.x-50.f,u.at.x+50.f,u.at.z-50.f,u.at.z+50.f),gap(ahead,u.at.x-50.f,u.at.x+50.f,u.at.z-50.f,u.at.z+50.f)); const int lv=q<(p.level==2?72.f:60.f)?2:q<(p.level==1?1680.f:1620.f)?1:0;
      if(lv==p.level||(p.level&&--some<0)) continue; clear(p); p.level=(uint8_t)lv; if(!lv) continue; const float yaw=kPi*.5f*(float)u.turn; put(p,kit_[u.kind+(lv==2?"N":"F")],u.at,yaw,1.f,lv==1); if(u.kind[0]!='H'&&u.kind[0]!='T') continue; const bool bend=u.kind.size()>1&&u.kind[1]=='C'; put(p,kit_[std::string(u.kind[0]=='H'?"L":"M")+(bend?"C":"")+std::to_string(u.col)],u.at,yaw,1.f,true); } }
  { const float d=at.x-(x0_-800.f); const int lv=d>=far?2:d>(first_.level?260.f:300.f)?1:0; if(lv!=first_.level){ clear(first_); first_.level=(uint8_t)lv; if(lv==1) put(first_,kit_["C1"],{},0,1,true); } }      // 2: too far to be seen at all
  premises(dt); traffic(dt); if(dead_) r_->removeDeadDrawables(*s_); if(dirty_) s_->updateTransforms();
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
  for(const Shop& s:shops_) if(s.lot<0&&std::hypot(s.at.x-at_.x,s.at.z-at_.z)<90.f) for(const auto& q:rooms_[(size_t)s.kind].solid) if(q[3]>.5f){ const AABB t=turned(AABB{Vec3{q[0],q[2],q[4]},Vec3{q[1],q[3],q[5]}},s.turn,s.at); walls_.push_back({t.min.x,t.max.x,t.min.z,t.max.z,0.f,t.max.y}); }
  for(const CarSim::Box& b:feet_) if(gap(at_,b.x0,b.x1,b.z0,b.z1)<30.f) walls_.push_back(b);
  std::sort(by.begin(),by.end(),[](const auto& a,const auto& b){ return a.first<b.first; }); for(size_t i=0;i<by.size()&&r_->occluderBoxes.size()<60;i++) for(const AABB& b:kinds_[(size_t)by[i].second->kind].hides) r_->occluderBoxes.push_back(turned(b,by[i].second->turn,by[i].second->at));   // what stands behind them is not drawn
  auto closer=[](const Near& a,const Near& b){ return a.d<b.d; }; std::sort(L.begin(),L.end(),closer); std::sort(P.begin(),P.end(),closer);
  for(size_t i=0;i<lights_.size();i++) if(LightDesc* l=r_->light(lights_[i])){ l->enabled=night&&i<L.size(); if(l->enabled){ l->position=L[i].p; l->color=L[i].c; const bool neon=L[i].p.y>9.f&&L[i].p.x>x0_; l->intensity=neon?400.f:185.f; l->range=neon?36.f:25.f; } }
  posts_.clear(); for(const Near& n:P) posts_.push_back(n.p);
  for(size_t i=0;i<solids_.size();i++){ Transform t=w_->worldTransform(solids_[i]); const Vec3 to=i<P.size()&&P[i].p.y>0.f?Vec3{P[i].p.x,1.5f+(P[i].p.x<x0_?15.f:0.f),P[i].p.z}:Vec3{0,-90.f,0}; if(length(t.position-to)>.01f){ t.position=to; w_->setWorldTransform(solids_[i],t); } } }
int City2::cornerAt(float x,float z,float& u,float& v)const{ if(!ok_) return -1; const int i=(int)std::floor((x-x0_)/size_), j=(int)std::floor((z-z0_)/size_); if(i<0||j<0||i>=ni_||j>=nj_) return -1; u=x-x0_-size_*(float)i; v=z-z0_-size_*(float)j; return kind_[(size_t)(j*ni_+i)]; }
std::string City2::report()const{ if(at_.x<x0_) return "puente"; const int i=std::max(0,std::min(ni_-1,(int)((at_.x-x0_)/size_))), j=std::max(0,std::min(nj_-1,(int)((at_.z-z0_)/size_))); return std::string("2-")+(char)('A'+j)+std::to_string(i+1); }
}
