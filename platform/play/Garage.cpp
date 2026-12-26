#include "render/MaterialKinds.h"
#include "Garage.h"
#include "Car.h"
#include "City2.h"
#include "core/Json.h"
#include "render/Renderer.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iterator>
namespace nx::play {
void Garage::create(Renderer& r,Scene& s,City2& c,Car& car,const std::string& assets,const std::string& save){
  r_=&r; s_=&s; city_=&c; car_=&car; save_=save; std::ifstream in(assets+"/models/park/local_autos.json",std::ios::binary); const std::string t((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json J; std::string e; if(t.empty()||!Json::parse(t,J,&e)||!J["cars"].isArray()) return;
  for(const Json& q:J["cars"].items()){ Model m; m.id=q["id"].asString(); m.name=q["name"].asString(); m.price=(int64_t)q["price"].asNumber(); m.at={q["at"].at(0).asFloat(),0,q["at"].at(1).asFloat()}; m.yaw=q["at"].at(2).asFloat(); m.top=m.soon=q["kind"].asString()=="flecha"; if(q["color"].isArray()) m.color={q["color"].at(0).asFloat(),q["color"].at(1).asFloat(),q["color"].at(2).asFloat()}; cars_.push_back(m); }
  Model own; own.id="plata"; own.name="Nube Plata"; own.color={.58f,.62f,.68f}; own.first=true; first_=now_=(int)cars_.size(); cars_.push_back(own); mine_=1u<<first_; show_.resize(cars_.size()); bay_={J["bay"].at(0).asFloat(),0,J["bay"].at(1).asFloat()};
  { std::ifstream f(save_); std::string a, id; int v=0; if(f>>a>>v>>id&&a=="garage"&&v==1){ std::string k; while(f>>k) for(size_t i=0;i<cars_.size();i++) if(cars_[i].id==k&&!cars_[i].soon) mine_|=1u<<i; for(size_t i=0;i<cars_.size();i++) if(cars_[i].id==id&&owned((int)i)) now_=(int)i; } }        // by name, so that new models never mix up what she owns
  LightDesc l; l.type=LightType::Point; l.color={.96f,.98f,1.f}; l.intensity=46.f; l.range=9.f; l.castShadows=false; l.enabled=false; for(size_t i=0;i+1<cars_.size();i++) lamps_.push_back(r.addLight(l)); ok_=true; }
void Garage::store()const{ if(save_.empty()) return; const std::string t=save_+".tmp"; { std::ofstream o(t,std::ios::trunc); o<<"garage 1 "<<cars_[(size_t)now_].id; for(size_t i=0;i<cars_.size();i++) if(owned((int)i)) o<<" "<<cars_[i].id; o<<"\n"; if(!o.flush()) return; } std::rename(t.c_str(),save_.c_str()); }
void Garage::own(int i){ if(i<0||i>=(int)cars_.size()) return; mine_|=1u<<i; store(); }
bool Garage::use(int i){
  if(!ok_||!owned(i)||car_->busy()) return false; now_=i; painted_=-1; store(); const City2::Solo s=city_->solo("autos"); if(s.ok){ const Vec3 p=city_->from(s,bay_); car_->placeAt(p.x,p.z,90.f*(float)s.turn-90.f); } return true; }
void Garage::drop(size_t i){ Show& w=show_[i]; if(w.e.valid()) city_->drop(w.e); w.e={}; w.lod=-1; }
void Garage::put(size_t i,int lod){
  Show& w=show_[i]; if(w.lod==lod) return; const Entity e=city_->spawn(std::string("autos:")+(cars_[i].top?"FL":"NU")+std::to_string(lod)); if(!e.valid()) return; drop(i); w.e=e; w.lod=lod; if(cars_[i].top) return; MaterialLibrary& M=r_->materials();
  r_->forEachDrawable([&](Drawable& d){ if(d.entity.index!=e.index||!M.alive(d.material)) return; const std::string& n=M.name(d.material); if(n.size()<11||n.compare(n.size()-11,11,":ex_pintura")!=0) return; if(!w.paint.valid()){ w.paint=M.createInstance("expo_pintura_"+cars_[i].id,d.material); applyMaterialPreset(M,w.paint,"pintura_metalizada"); M.setColor(w.paint,"BaseColor",cars_[i].color.x,cars_[i].color.y,cars_[i].color.z); } d.material=w.paint; }); }
void Garage::update(float dt,Vec3 at){
  if(!ok_) return; MaterialLibrary& M=r_->materials();
  size_t n=0; r_->forEachDrawable([&](Drawable&){ n++; });
  if(painted_!=now_){ int done=0; const Vec3 c=cars_[(size_t)now_].color; r_->forEachDrawable([&](Drawable& d){ if(!M.alive(d.material)) return; const std::string& f=M.name(d.material); if(f.find("nube_")!=std::string::npos&&f.size()>13&&f.compare(f.size()-13,13,":auto_pintura")==0){ if(!(M.switches(d.material)&kSwitchPaint)) applyMaterialPreset(M,d.material,"pintura_metalizada"); M.setColor(d.material,"BaseColor",c.x,c.y,c.z); done|=f.find("nube_puerta")!=std::string::npos?2:1; } }); if(done==3) painted_=now_; }      // body and door are two files
  seen_=n; const City2::Solo s=city_->solo("autos"); const bool on=s.ok&&s.level>=2&&s.level<=3; turn_+=dt*.22f; if(turn_>2*kPi) turn_-=2*kPi; size_t best=0; float bd=1e9f; std::vector<float> D(cars_.size(),1e9f);
  for(size_t i=0;i+1<cars_.size();i++){ const Vec3 p=city_->from(s,cars_[i].at); D[i]=std::hypot(p.x-at.x,p.z-at.z)-(cars_[i].top?3.f:0.f); if(D[i]<bd){ bd=D[i]; best=i; } }
  for(size_t i=0;i+1<cars_.size();i++){ if(LightDesc* l=r_->light(lamps_[i])) l->enabled=on&&s.level==2; if(!on){ if(show_[i].e.valid()) drop(i); continue; }
    const float near_=cars_[i].top?11.f:6.5f; put(i,i==best&&D[i]<near_+(show_[i].lod==0?1.f:0.f)?0:1); if(!show_[i].e.valid()) continue; const Vec3 p=city_->from(s,cars_[i].at); const float yaw=(cars_[i].top?turn_:cars_[i].yaw)-kPi*.5f+kPi*.5f*(float)s.turn; city_->move(show_[i].e,p+Vec3{0,cars_[i].top?.10f:.05f,0},yaw);
    if(LightDesc* l=r_->light(lamps_[i])){ const Vec3 e{at.x-p.x,0,at.z-p.z}; const float k=std::max(.1f,length(e)); l->position=p+e*(std::min(2.4f,k)/k)+Vec3{0,3.6f,0}; } } }
}
