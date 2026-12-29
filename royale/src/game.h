#pragma once
// One match on one device. Platforms call: start, touch / input, frame, resize. Order of a frame: controls -> rules (C#) -> physics steps -> figures -> camera -> interface -> picture.
#include "bots.h"
#include "camera.h"
#include "combat.h"
#include "core/JobSystem.h"
#include "figure.h"
#include "island.h"
#include "kit.h"
#include "level.h"
#include "rules.h"
#include "sky.h"
#include "ui.h"
namespace royale {
struct GameDesc { std::string gpu;      /* the name of the GPU: where the quality starts */ std::string assets, save, rules; uint32_t width=1600, height=720; uint64_t deviceMemory=0; bool lite=true, pc=false;      /* pc: keyboard, mouse and a card of its own: one more level of quality */ bool fixedResolution=false; int seed=0; bool lobby=false; int hold=-1; float holdScale=1;      /* tools: this level and this size of the picture, whatever happens */ Rules::Log log=nullptr; void (*progress)(int percent)=nullptr; };
class Game {
public:
  ~Game(); bool start(rhi::IRenderDevice& d,const GameDesc& g,std::string& err); void resize(uint32_t w,uint32_t h,float inset=0); void frame(float dt,const Input& extra={});
  bool attachAudio(std::unique_ptr<audio::IAudioBackend> b){ return sounds_.attach(std::move(b)); } int buzz(){ const int b=buzz_; buzz_=0; return b; } Sounds& sounds(){ return sounds_; } const Combat& combat()const{ return combat_; }
  Ui& ui(){ return ui_; } const Player& player()const{ return player_; } Player& player(){ return player_; } FollowCamera& camera(){ return camera_; } const RulesOut& rules()const{ return can_; } const std::string& text()const{ return hud_.text; } const RenderStats& stats()const{ return stats_; } std::string figure()const{ return figure_.state(); } float cpuMs()const{ return cpu_; } bool showStats=true, showUi=true; const Camera* film=nullptr;      // film: pictures from another place (tools)
  Renderer& renderer(){ return *renderer_; } const Land& land()const{ return land_; } phys::PhysicsWorld& world(){ return world_; } size_t solids()const{ return island_.solids(); } const Island& island()const{ return island_; }
  bool asksName(){ const bool a=asksName_; asksName_=false; return a; } void rename(const std::string& s){ rules_.name(s.c_str()); }
  bool inLobby()const{ return lobby_; } void enterLobby(); void leaveLobby(); int& shownArm(){ return showArm_; }
  void skip(float seconds,bool safe=false); Bots& bots(){ return bots_; } int rivals=0;      // rivals: 0 everybody, -1 nobody (tests)
private:
  float below(); void match(float dt,Air was); float below_=0;
  rhi::IRenderDevice* dev_=nullptr; std::unique_ptr<JobSystem> jobs_; std::unique_ptr<Renderer> renderer_; std::unique_ptr<AssetManager> assets_; std::unique_ptr<Scene> scene_; phys::PhysicsWorld world_; Land land_; Island island_; Level level_; FigureKind kind_; Player player_; Figure figure_; FollowCamera camera_; Rules rules_; RulesOut can_; Sounds sounds_; Combat combat_; Ui ui_; float ready_for_=0, kick_=0, swing_=0, stride_=0; void hear(int what); void steps(float dt); Vec3 toScreen(Vec3 p)const; Hud hud_; RenderStats stats_; int level_of_=-1, buzz_=0; float behind_=0, crawl_=0; float wet_=0; float acc_=0, w_=1, h_=1, fps_=0, slow_=0, cpu_=0; bool ready_=false; int asked_=-1; bool jump_=false;
  void keepSettings(); int quality_=-1, guess_=2, top_=3, hold_=-1; bool lobby_=false, asksName_=false; std::vector<Ware> hers_; int worn_[7]={}; void coats(); void stage(bool on); GpuMesh board_, trim_, moon_, halo_, path_; Entity pathE_; MaterialHandle pathM_; Entity boardE_, trimE_, moonE_, haloE_; Entity rack_[3]; MaterialHandle boardM_, trimM_, moonM_, haloM_; LightHandle key_, rim_, show_; Vec3 right_{}; float page_=0, close_=0; int showArm_=2; float spin_=0, spinV_=0, lobbyAge_=0; Camera lobbyCam_; void lobby(float dt,Input& in); void mood(bool evening); Bots bots_; void others(float dt,bool draw); Sky sky_; Stage stage_=Stage::Training; int ring_=0; bool closing_=false, doors_=false, jumped_=false; float vigil_=0;      // vigil: seconds of the storm's red still on the screen
  Combat::Prey prey_; float lift_=0, firing_=0; std::string keep_; int inHand_=7, before_=7, inSlot_=3, slotBefore_=3; bool picked_=false; float draw_=0; bool help(float dt,Input& in);
};
}
