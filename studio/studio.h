#pragma once
// RAGON Studio: the engine and its editor in one window, the same on Windows, Mac and Linux. The platform brings a device, the events and a few questions to the system (Host).
#include "pincel.h"
#include "exportar.h"
#include "Editor.h"
#include "core/JobSystem.h"
#include <functional>
#include <string>
#include <thread>
#include <vector>
struct ImVec2; struct ImFont;
namespace ragon {
struct Host { std::function<std::string(const char* title,const char* kinds)> openFile; std::function<std::string(const char* title)> openFolder; std::function<void(const std::string& path)> show; std::function<void(bool)> holdMouse; std::function<void(const std::string&)> title; std::function<void()> close; std::function<void(bool)> keyboard; /* phones: letters are wanted */ std::function<void(const std::string& path)> share; std::function<void()> import; /* phones: the system asks for a file and drop() brings it */ };      // kinds: "glb;gltf;obj"
struct StudioDesc { std::string assets, home; /* where projects and settings live */ std::string gpu; uint32_t width=1600, height=900; float scale=1; uint64_t memory=0; bool phone=false; float left=0, right=0; /* pixels a camera or a round corner covers */ Host host; };
class Studio {
public:
  void arrive(); int arriving_=0;      // a game: the picture while its models come in
  void hides(); int hideTick_=0, crowded_=0;
  bool bare=false;      // pictures without the interface
  explicit Studio(nx::rhi::IRenderDevice& d):dev_(d){} ~Studio(); bool start(const StudioDesc& d,std::string& err); void resize(uint32_t w,uint32_t h,float scale); void frame(float dt);
  void mouse(float x,float y); void button(int b,bool down); void wheel(float x,float y); void key(int imguiKey,bool down); void text(const char* utf8); void focus(bool on); void look(float dx,float dy){ lookX_+=dx; lookY_+=dy; } /* a held mouse: how much it moved */ bool isGame()const{ return game_; } bool dress(const std::string& id); bool makeGame(bool phone,std::string& file,std::string& err); void drop(const std::string& path); void finger(int id,int phase,float x,float y); void edges(float l,float r){ d_.left=l; d_.right=r; }      // pixels; finger: 0 down, 1 moves, 2 up
  bool attachAudio(std::unique_ptr<nx::audio::IAudioBackend> b); nx::editor::Editor& editor(){ return *ed_; } bool open(const std::string& folder); bool quit=false; void tab(const std::string& name){ wantTab_=name; } bool create(const std::string& name,int sample); bool keep(bool aloud=false);      // keep: ground, materials and scene go to their files
private:
  void style(); void fonts(); void layout(unsigned id); void home(); void menus(); void tools(); void scene(); void view(float dt); void details(); void files(); void console(); void world(); void ground(); void shelf(); void readSkins(); void wear(size_t i); void code(); void speed(); void about(); void ask(); void game(float dt); void exports(); void runExport(bool phone); void phone(float dt); void bar(); void create(); void swipe(); void gestures(float dt);
  void row(const nx::Json& r); bool prop(const nx::Json& p,nx::Json& out,bool& began,bool& ended); void material(const nx::Json& m); nx::Json run(const char* action,nx::Json a=nx::Json::object()); void tell(std::string s,bool bad=false); const nx::Json& panel(const char* id,float every=.25f); void remember(const std::string& folder); void loadRecent(); void saveRecent(); void importFile(); void newObject(const char* action,const nx::Json& a=nx::Json::object()); void starter(int sample); void land(const char* preset,float size,int seed); bool hit(float x,float y,nx::Vec3& at); void brush(float dt); const char* t(const char* es,const char* en)const{ return english_?en:es; } const char* word(const std::string& s)const; void icon(const char* i,const nx::Vec3& c);
  nx::rhi::IRenderDevice& dev_; std::unique_ptr<nx::JobSystem> jobs_; std::unique_ptr<nx::Renderer> r_; std::unique_ptr<nx::AssetManager> am_; std::unique_ptr<nx::Scene> scene_; std::unique_ptr<nx::World> world_; std::unique_ptr<nx::editor::Editor> ed_; std::unique_ptr<Pincel> pen_;
  StudioDesc d_; ImFont *body_=nullptr, *bold_=nullptr, *big_=nullptr; uint32_t w_=1600, h_=900; float vx_=0, vy_=0, vw_=1, vh_=1; bool over_=false, home_=true, english_=false, laid_=false, grip_=false, orbit_=false, pan_=false, fly_=false, playHeld_=false, about_=false, stroke_=false; float lastX_=0, lastY_=0, clickX_=0, clickY_=0, moved_=0, flySpeed_=8, now_=0, fps_=0, note_=9; unsigned desk_=0; struct Skin { std::string id, es, en, kind; float metres=1, bump=1; std::string color, normal, orm, mini, blend; int fx=0; bool over=false; float c1[3]={1,1,1}, c2[3]={1,1,1}, speed=.5f, size=.5f, force=.5f; nx::TextureId small; }; std::vector<Skin> skins_; bool skinsRead_=false; std::string skinKind_; std::string say_; bool sayBad_=false; std::string wantTab_, filter_, assetFilter_, conFilter_, newName_, renameText_; nx::ObjectId renaming_=0; int brush_=-1, layer_=0, land_=1, sample_=0; float radius_=20, strength_=.5f, landSize_=256, flat_=0; uint64_t strokeFrom_=0, kept2_=~0ull; bool conInfo_=true, askNew_=false, askName_=false, askScript_=false; std::vector<std::string> recent_; std::string kindFilter_; std::vector<float> times_;
  struct Kept { nx::Json j; float at=-9; uint64_t rev=0; }; std::map<std::string,Kept> kept_; struct Finger { int id=-1; float x=0,y=0; } f_[2]; int page_=-1; GameInfo inside_; int way_=0; /* where the finger goes: 1 sideways, 2 up or down */ bool game_=false, menu_=false, exports_=false; float lookX_=0, lookY_=0; ExportJob job_; std::thread maker_; std::atomic<int> made_{0}; std::atomic<int> making_{0}; /* 1 works, 2 done, 3 failed */ std::string madeFile_, madeError_; bool touch_=false, lift_=false, slider_=false, scrolls_=false, moreUi_=false, writes_=false, touchOver_=false; float downX_=0, downY_=0, span_=0, midX_=0, midY_=0;
};
}
