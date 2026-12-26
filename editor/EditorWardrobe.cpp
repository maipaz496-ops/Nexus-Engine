// Vestidor: tap a garment and the selected character wears it. A character = a look file (engine/assets/Look.h) in Assets/Looks; what she wears is written there,
// so the same project opened by a game shows her dressed the same way. Every change is one undo step.
#include "Editor.h"
#include "../engine/assets/Look.h"
#include "../engine/core/Log.h"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iterator>
namespace fs=std::filesystem;
namespace nx::editor {
static const char* kWardrobe="Assets/Wardrobe";
static bool isLook(const std::string& p){ return fs::path(p).extension()==".nxlook"; }
// The garments of the app and those of the project; one of the project with the same file name wins.
std::vector<Garment> Editor::wardrobe()const{
  std::vector<Garment> v; if(!project_.root().empty()) v=wardrobeOf(project_.abs(kWardrobe));
  if(!bundledAssetsRoot.empty()) for(Garment& g:wardrobeOf(bundledAssetsRoot+"/wardrobe")) if(std::none_of(v.begin(),v.end(),[&](const Garment& k){ return k.id==g.id; })) v.push_back(std::move(g));
  std::stable_sort(v.begin(),v.end(),[](const Garment& a,const Garment& b){ return a.slot<b.slot; }); return v; }
ObjectId Editor::wardrobeTarget()const{ const Object* o=w_.find(primary()); if(o&&o->model&&o->animator) return primary(); for(ObjectId id:w_.allIds()){ const Object* x=w_.find(id); if(x&&x->player.has_value()&&x->model) return id; } return 0; }
static Look lookOf(const std::string& file){ Look l; if(isLook(file)){ std::string e; if(loadLook(file,l,&e)) return l; } l=Look{}; l.body=file; return l; }
bool Editor::wearGarment(ObjectId id,const std::string& garment,bool off,std::string* err){
  auto fail=[&](const std::string& m){ if(err)*err=m; return false; }; if(project_.root().empty()) return fail("abrí un proyecto primero"); if(playing_) return fail("pará el juego para cambiarle la ropa"); const Object* o=w_.find(id); if(!o||!o->model) return fail("elegí un personaje");
  std::vector<Garment> all=wardrobe(); auto it=std::find_if(all.begin(),all.end(),[&](const Garment& g){ return g.id==garment; }); if(it==all.end()) return fail("no está en el guardarropa: "+garment); std::error_code ec;
  // the project keeps its own copy: it can be sent, and opened by the game
  auto own=[&](Garment& g){ const fs::path dir=project_.abs(kWardrobe), dst=dir/fs::path(g.file).filename(); if(fs::path(g.file).lexically_normal().string().rfind(fs::path(project_.root()).lexically_normal().string()+"/",0)==0) return true; fs::create_directories(dir,ec);
    auto cp=[&](const fs::path& s){ if(fs::is_regular_file(s,ec)) fs::copy_file(s,dir/s.filename(),fs::copy_options::overwrite_existing,ec); return !ec; }; if(!cp(g.file)||!cp(fs::path(g.file).replace_extension(".json"))) return false; if(!g.icon.empty()&&cp(g.icon)) g.icon=(dir/fs::path(g.icon).filename()).string(); g.file=dst.string(); return true; };
  if(!own(*it)) return fail("no se pudo copiar la prenda al proyecto"); const std::string old=w_.resolve(o->model->path); Look l=lookOf(old);
  if(!off){ Garment& g=*it; ModelData b,m; std::string e; ModelImportOptions opt; opt.decodeImages=false; opt.generateTangents=false; if(!nx::importModel(l.body,b,&e,opt)||!nx::importModel(g.file,m,&e,opt)||!dress(b,m,g,&e)) return fail("no le queda a este personaje: "+e); }     // said before anything changes
  nx::wear(l,*it,all,off);
  // she never stays without clothes: places left empty get the plain clothes of the wardrobe
  bool worn[6]={}; for(const std::string& f:l.wear) for(const Garment& g:all) if(g.file==f){ worn[(int)g.slot]=true; if(g.slot==WearSlot::Whole) worn[(int)WearSlot::Top]=worn[(int)WearSlot::Bottom]=true; }
  for(WearSlot s:{WearSlot::Top,WearSlot::Bottom,WearSlot::Shoes}) if(!worn[(int)s]) for(Garment& g:all) if(g.basic&&g.slot==s){ if(own(g)) l.wear.push_back(g.file); break; }
  std::string text=l.body; for(const std::string& f:l.wear) text+="|"+f; uint64_t h=1469598103934665603ull; for(unsigned char c:text){ h^=c; h*=1099511628211ull; } char hx[20]; std::snprintf(hx,sizeof hx,"%010llx",(unsigned long long)(h&0xFFFFFFFFFFull));
  const std::string rel="Assets/Looks/"+fs::path(l.body).stem().string()+"-"+hx+".nxlook"; std::string e; if(!saveLook(project_.abs(rel),l,&e)) return fail(e);
  Json paint=Json::object(); if(!o->model->materialOverrides.empty()){ auto names=[&](const Look& k){ std::vector<std::string> n; std::vector<std::string> f{k.body}; f.insert(f.end(),k.wear.begin(),k.wear.end()); for(const std::string& q:f){ ModelData m; ModelImportOptions opt; opt.decodeImages=false; opt.generateTangents=false; if(!nx::importModel(q,m,nullptr,opt)) continue; for(size_t i=0;i<m.materials.size();i++) n.push_back(q+"#"+std::to_string(i)); } return n; };
    const auto before=names(lookOf(old)), after=names(l); for(auto& kv:o->model->materialOverrides) if(kv.first>=0&&kv.first<(int)before.size()) for(size_t i=0;i<after.size();i++) if(after[i]==before[(size_t)kv.first]) paint.set(std::to_string(i),Json(kv.second)); }
  beginGroup((off?"Sacar ":"Poner ")+it->name); const bool had=!o->model->materialOverrides.empty(), ok=setProperty(id,"Model","path",Json(rel),&e)&&(!had||setProperty(id,"Model","materialOverrides",paint,&e)); endGroup(); if(!ok) return fail(e); w_.touch(); return true; }
Json Editor::wardrobeJson()const{
  Json j=Json::object(); const ObjectId id=wardrobeTarget(); j.set("id",Json((uint64_t)id)); const Object* o=w_.find(id); Look l; if(o&&o->model){ j.set("name",Json(o->name)); l=lookOf(w_.resolve(o->model->path)); }
  static const std::pair<WearSlot,const char*> tabs[]={{WearSlot::Whole,"Enteros"},{WearSlot::Top,"Arriba"},{WearSlot::Bottom,"Abajo"},{WearSlot::Shoes,"Calzado"},{WearSlot::Head,"Cabeza"},{WearSlot::Accessory,"Accesorios"}};
  std::vector<Garment> all=wardrobe(); Json t=Json::array(); for(auto& tab:tabs){ Json gs=Json::array(); for(const Garment& g:all) if(g.slot==tab.first){ Json x=Json::object(); x.set("id",Json(g.id)); x.set("name",Json(g.name)); x.set("icon",Json(g.icon)); x.set("basic",Json(g.basic));
      x.set("on",Json(std::any_of(l.wear.begin(),l.wear.end(),[&](const std::string& f){ return fs::path(f).filename()==fs::path(g.file).filename(); }))); gs.push(x); }
    if(gs.size()){ Json q=Json::object(); q.set("slot",Json(nx::toString(tab.first))); q.set("title",Json(tab.second)); q.set("garments",gs); t.push(q); } }
  j.set("tabs",t); j.set("canUndo",Json(canUndo())); return j; }
}
