#include "Zones.h"
#include "core/Json.h"
#include "editor/Editor.h"
#include "render/Renderer.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iterator>
#include <unordered_set>
namespace nx::play {
void Zones::create(World& w,Renderer& r,AssetManager& a,editor::Editor& e,const std::string& assets){
  w_=&w; r_=&r; a_=&a; e_=&e; std::ifstream in(assets+"/models/park/park_layout.json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json L; std::string pe; if(!Json::parse(text,L,&pe)||!L["zones"].isArray()) return;
  for(const Json& q:L["zones"].items()){ Zone z; z.id=q["id"].asString(); z.file=q["file"].asString(); const Json& b=q["rect"]; z.x0=b.at(0).asFloat(); z.x1=b.at(1).asFloat(); z.z0=b.at(2).asFloat(); z.z1=b.at(3).asFloat(); z_.push_back(z); }
  for(ObjectId id:w.allIds()){ const Object* o=w.find(id); if(!o) continue; if(o->name=="Arboleda y faroles") trees_=id; if(o->name=="Ciudad") city_=id; if(o->name.rfind("Zona ",0)!=0) continue; for(Zone& z:z_){ if(o->name=="Zona "+z.id) z.near=id; else if(o->name=="Zona "+z.id+" lejos") z.far=id; } } }
float Zones::distance(const Zone& z,Vec3 p)const{ return std::hypot(std::max(0.f,std::max(z.x0-p.x,p.x-z.x1)),std::max(0.f,std::max(z.z0-p.z,p.z-z.z1))); }
void Zones::collect(ObjectId id,std::vector<uint32_t>& out)const{ const ModelInstance* m=id?w_->modelInstance(id):nullptr; if(!m) return; for(Entity e:m->nodes) if(e.valid()) out.push_back(e.index); }
void Zones::visible(Zone& z,bool detail){
  if(away_||(z.known&&z.shown==detail)) return; z.known=true; z.shown=detail; std::vector<uint32_t> n, f; collect(z.near,n); collect(z.far,f); n.insert(n.end(),z.trees.begin(),z.trees.end()); const std::unordered_set<uint32_t> near(n.begin(),n.end()), far(f.begin(),f.end());
  r_->forEachDrawable([&](Drawable& d){ if(near.count(d.entity.index)) d.visible=detail; else if(far.count(d.entity.index)) d.visible=!detail; }); }
void Zones::away(bool on){
  if(on==away_||z_.empty()) return; away_=on;
  if(land_.empty()) for(ObjectId id:w_->allIds()){ const Object* o=w_->find(id); if(o&&o->mesh&&o->name.rfind("Pasto",0)==0&&o->entity.valid()) land_.push_back(o->entity.index); }
  std::vector<uint32_t> n=land_; collect(city_,n); if(on) for(Zone& z:z_){ collect(z.far,n); collect(z.near,n); n.insert(n.end(),z.trees.begin(),z.trees.end()); }
  const std::unordered_set<uint32_t> all(n.begin(),n.end()); r_->forEachDrawable([&](Drawable& d){ if(all.count(d.entity.index)) d.visible=!on&&d.mesh.indexCount>3; }); for(Zone& z:z_) z.known=false; }
std::string Zones::take(Zone& z){ if(z.near) w_->setProperty(z.near,"Model","path",Json("Assets/Models/Park/"+z.file)); w_->sync(); if(z.handle.valid()){ a_->release(z.handle); z.handle={}; } z.in=true; z.known=false; return z.file.substr(0,z.file.rfind('.'))+":"; }   // the model is ready: this only puts it in the scene
void Zones::drop_(Zone& z){ visible(z,false); if(z.near){ w_->setProperty(z.near,"Model","path",Json("")); w_->sync(); } if(z.handle.valid()){ a_->release(z.handle); z.handle={}; } a_->collectGarbage(); z.in=z.wanted=false; }
void Zones::settle(Vec3 at){ for(Zone& z:z_) if(!z.in&&distance(z,at)<load){ if(z.near&&!z.file.empty()){ z.handle=a_->loadModel(e_->project().abs("Assets/Models/Park/"+z.file)); if(a_->state(z.handle)!=AssetState::Ready) continue; } take(z); } update(0,at,{}); }
std::string Zones::update(float dt,Vec3 at,Vec3 v){
  if(z_.empty()) return ""; at_=at; wait_-=dt;
  if(!sorted_){ const ModelInstance* m=trees_?w_->modelInstance(trees_):nullptr; const ModelInstance* c0=city_?w_->modelInstance(city_):nullptr; if(m&&c0){ sorted_=true;
      for(Entity e:c0->nodes) if(e.valid()){ const std::string& n=w_->scene().get(e).name; if(n.size()>4&&n.rfind("Det",0)==0&&n[4]=='_') for(Zone& z:z_) if(z.id[0]==n[3]) z.trees.push_back(e.index); }      // lines, kerbs and planters of the streets
      for(Entity e:m->nodes) if(e.valid()){ const Vec3 p=w_->scene().get(e).position; Zone* best=nullptr; for(Zone& z:z_){ const int c=(int)std::floor(p.x/100.f), r=(int)std::floor(p.z/100.f); if(z.id[0]=='A'+std::max(0,std::min(3,r))*4+std::max(0,std::min(3,c))) best=&z; } if(best) best->trees.push_back(e.index); } for(Zone& z:z_) z.known=false; } }
  const Vec3 ahead=at+v*1.4f; std::string fresh; Zone* next=nullptr; float nd=1e9f; bool busy=false;
  for(Zone& z:z_){ const float d=distance(z,at), l=std::min(d,distance(z,ahead)); const bool file=z.near&&!z.file.empty();
    if(z.wanted&&!z.in){ const AssetState s=a_->state(z.handle); if(s==AssetState::Ready){ if(fresh.empty()) fresh=take(z); } else if(s==AssetState::Failed){ a_->release(z.handle); z.handle={}; z.in=true; } else busy=true; }
    if(!z.in&&!z.wanted){ if(!file) z.in=true; else if(l<load&&l<nd){ nd=l; next=&z; } }
    if(z.in&&file&&l>drop&&wait_<=0){ wait_=1.f; drop_(z); }                                                              // one at a time: giving memory back costs a little too
    visible(z,z.in&&d<(z.shown?show+8.f:show)); }
  if(next&&!busy&&fresh.empty()){ next->handle=a_->loadModelAsync(e_->project().abs("Assets/Models/Park/"+next->file)); next->wanted=true; }   // nearest first, one after the other
  return fresh; }
std::string Zones::report()const{ std::string s, in="-"; for(const Zone& z:z_){ if(z.shown) s+=z.id; if(z.id[0]=='A'+std::max(0,std::min(3,(int)std::floor(at_.z/100.f)))*4+std::max(0,std::min(3,(int)std::floor(at_.x/100.f)))) in=z.id; } return in+" ("+s+")"; }
}
