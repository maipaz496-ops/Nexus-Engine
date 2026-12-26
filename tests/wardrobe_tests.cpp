// The Vestidor of the editor: tap a garment, it goes on; one undo step; plain clothes where nothing is worn; files stay inside the project.
// Uses the character and garments of assets/ (or NX_VESTIDOR=folder with cuerpo.glb and ropa/); without them only the rules are checked (look_tests).
#include "MockDevice.h"
#include "../editor/Editor.h"
#include "../engine/animation/AnimationSystem.h"
#include <cstdio>
#include <cstdlib>
#include <filesystem>
using namespace nx; using namespace nx::editor; namespace fs=std::filesystem;
int fails=0;
#undef CHECK
#define CHECK(x) do{ if(!(x)){ std::printf("FAIL %d: %s\n",__LINE__,#x); fails++; } }while(0)
int main(){
  std::string A=std::string(NX_SOURCE_DIR)+"/assets", body=A+"/models/callejera_cuerpo.glb"; if(const char* v=std::getenv("NX_VESTIDOR")){ const std::string s=std::string(NX_TEST_TMP)+"/vestidor_app"; fs::remove_all(s); fs::create_directories(s); fs::copy(std::string(v)+"/ropa",s+"/wardrobe",fs::copy_options::recursive); A=s; body=std::string(v)+"/cuerpo.glb"; }
  if(!fs::is_regular_file(body)||!fs::is_directory(A+"/wardrobe")){ std::printf("wardrobe_tests: skipped (no body or wardrobe)\n"); return 0; }
  MockDevice dev; Renderer r{dev}; AssetManagerDesc d{false,false,4,{}}; AssetManager am{r,d}; Scene sc; World w{sc,r,am}; Editor ed{w}; const std::string P=std::string(NX_TEST_TMP)+"/vestidor"; fs::remove_all(P); std::string e; CHECK(ed.openProject(P,&e)); ed.bundledAssetsRoot=A; ed.bundledAnimationLibrary=std::string(NX_SOURCE_DIR)+"/assets/animations";
  auto settle=[&]{ ed.update(); am.waitIdle(); ed.update(); };
  const ObjectId her=ed.importCharacter(body,&e); CHECK(her!=0); if(!her){ std::printf("%s\n",e.c_str()); return 1; } settle(); const std::string bare=w.getProperty(her,"Model","path").asString();
  auto on=[&]{ std::string s; const Json j=ed.panel("wardrobe"); for(const Json& t:j["tabs"].items()) for(const Json& g:t["garments"].items()) if(g["on"].asBool()) s+=g["id"].asString()+" "; return s; };
  auto tris=[&]{ const ModelAsset* a=am.get(w.modelHandleOf(her)); return a?a->meshes[0].size():0; };
  CHECK(on().empty()); Json j=ed.perform("wardrobe.wear",[]{ Json a=Json::object(); a.set("garment",Json("musculosa_blanca")); return a; }()); CHECK(j["ok"].asBool()); settle();
  CHECK(on().find("musculosa_blanca")!=std::string::npos&&on().find("pantalon_calle")!=std::string::npos&&on().find("zapatillas_calle")!=std::string::npos); CHECK(tris()>8);      // she is never left half dressed
  const std::string dressed=w.getProperty(her,"Model","path").asString(); CHECK(dressed.rfind("Assets/Looks/",0)==0); CHECK(ed.wearGarment(her,"vestido_blanco",false,&e)); settle(); CHECK(on().find("vestido_blanco")!=std::string::npos&&on().find("musculosa")==std::string::npos&&on().find("pantalon")==std::string::npos);
  { ed.animationSystem().update(0.f); const auto* rig=ed.animationSystem().rig(her); CHECK(rig&&rig->skeleton->find("skirt_00")>=0); }
  CHECK(ed.undo()); settle(); CHECK(w.getProperty(her,"Model","path").asString()==dressed); CHECK(ed.redo()); settle(); CHECK(ed.wearGarment(her,"vestido_blanco",true,&e)); settle(); CHECK(on().find("musculosa_blanca")!=std::string::npos&&on().find("vestido")==std::string::npos);
  CHECK(ed.undo()&&ed.undo()&&ed.undo()); settle(); CHECK(w.getProperty(her,"Model","path").asString()==bare); CHECK(!ed.wearGarment(her,"nada",false,&e)); CHECK(!ed.wearGarment(0,"vestido_blanco",false,&e)); CHECK(ed.redo()); settle();
  { // a painted garment keeps its colour when another one changes, and does not hand it to its neighbour
    CHECK(ed.wearGarment(her,"accesorios_calle",false,&e)); settle(); const ModelAsset* a=am.get(w.modelHandleOf(her)); int acc=(int)a->data.materials.size()-1; const std::string mt=ed.createMaterial("Dorado"); CHECK(ed.assignMaterial(her,mt,acc)); const std::string body0=ed.createMaterial("Piel"); CHECK(ed.assignMaterial(her,body0,1)); settle(); CHECK(ed.wearGarment(her,"vestido_blanco",false,&e)); settle(); a=am.get(w.modelHandleOf(her)); const auto& mo=w.find(her)->model->materialOverrides; int hits=0; for(auto& kv:mo) if(kv.second==mt){ hits++; CHECK(a->data.materials[(size_t)kv.first].name=="calle_ropa_1"); } CHECK(hits==1&&mo.count(1)&&mo.at(1)==body0); CHECK(ed.undo()&&ed.undo()&&ed.undo()&&ed.undo()); settle(); }
  { Json q=Json::object(); q.set("garment",Json("vestido_blanco")); const Json p=ed.perform("wardrobe.picture",q); CHECK(p["ok"].asBool()&&p["width"].asInt()==176&&p["rgba"].asString().size()>100000); if(const char* out=std::getenv("NX_ICONS")) for(const Garment& g:ed.wardrobe()){ ModelData m; if(!importModel(g.file,m)) continue; const Image im=garmentPicture(m,176); FILE* f=std::fopen((std::string(out)+"/"+g.id+".rgba").c_str(),"wb"); std::fwrite(im.pixels.data(),1,im.pixels.size(),f); std::fclose(f); } }
  // saved, and read again without the app's own files: the project has all it needs
  CHECK(ed.saveScene("Scenes/ella.nxscene",&e)); ed.bundledAssetsRoot.clear(); CHECK(ed.loadScene("Scenes/ella.nxscene").ok); settle(); CHECK(on().find("musculosa_blanca")!=std::string::npos); const ModelAsset* a=nullptr; for(ObjectId id:w.allIds()) if(w.find(id)->model) a=am.get(w.modelHandleOf(id)); CHECK(a&&a->data.warnings.empty()); if(a) for(auto& s:a->data.warnings) std::printf("  %s\n",s.c_str());
  std::printf(fails?"wardrobe_tests: %d FAILED\n":"wardrobe_tests: ok\n",fails); return fails?1:0; }
