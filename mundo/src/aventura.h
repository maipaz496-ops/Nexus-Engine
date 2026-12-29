#pragma once
// The open world on one device: she walks it. Order of a picture: controls -> physics steps -> her figure -> camera -> the squares of the world -> picture.
#include "core/JobSystem.h"
#include "figure.h"
#include "ground.h"
#include "pantalla.h"
#include "sound.h"
#include "taller.h"
#include <functional>
#include <memory>
namespace mundo {
struct Start { std::string gpu, assets, save; uint32_t width=1600, height=720; uint64_t memory=0; int level=-1; /* 0..3 for tools */ bool fixed=false; };
class Aventura {
public:
  bool start(rhi::IRenderDevice& d,const Start& s,std::string& err); void resize(uint32_t w,uint32_t h,float inset=0); bool attachAudio(std::unique_ptr<audio::IAudioBackend> b){ return sounds_.attach(std::move(b)); } Pantalla& screen(){ return screen_; } Taller& workshop(){ return shop_; } void touch(int finger,int phase,float x,float y); bool fps=true, ui=true, still=false; /* still: the sun waits (tools) */ float cpuMs()const{ return cpu_; } void frame(float dt,const royale::Input& in);
  void go(float x,float z,float yaw=0); Renderer& renderer(){ return *r_; } World& world(){ return world_; } Ground& ground(){ return *ground_; } const royale::Player& her()const{ return player_; } void look(float yaw,float pitch){ yaw_=yaw; pitch_=pitch; } const Camera& camera()const{ return cam_; } const RenderStats& stats()const{ return stats_; }
  std::function<Camera(const Camera&)> film; size_t trianglesNear()const{ return stats_.triangles; } void sky(float hour){ shop_.sky.hour=shop_.hourNow=hour; }
private:
  void town(); void shelves(); void follow(float dt,float alpha);
  rhi::IRenderDevice* dev_=nullptr; std::unique_ptr<JobSystem> jobs_; std::unique_ptr<Renderer> r_; std::unique_ptr<AssetManager> assets_; std::unique_ptr<Scene> scene_; phys::PhysicsWorld solid_; World world_; std::unique_ptr<Ground> ground_; royale::FigureKind kind_; royale::Player player_; royale::Figure figure_; Camera cam_; RenderStats stats_;
  float yaw_=0, pitch_=-.12f, dist_=4.4f, acc_=0, turn_=0, age_=0; Vec3 at_{}; bool fresh_=true, jump_=false; std::vector<std::pair<Entity,float>> spin_; std::vector<Entity> float_; std::vector<float> floatY_; royale::Sounds sounds_; Pantalla screen_; Taller shop_; float bird_=2, music_=-3; float cpu_=0, slow_=0, stride_=0, landAge_=0, dark_=0, kept_=0; int trip_=-1; Land in_=kAlba; std::string save_; void steps(float dt);
};
}
