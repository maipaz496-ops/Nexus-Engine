#pragma once
// The weather one sees and hears: clouds come and go by themselves (or as the player sets them), rain falls as thin streaks that stop at roofs, bridges and floors, splashes where it lands,
// soaks the streets, rings the puddles and leaves drops on the lens. Nothing is simulated: every drop is a function of the time, so it costs one instance each.
#include "core/Math.h"
#include "render/Camera.h"
#include "render/Renderer.h"
#include <cstdint>
#include <functional>
#include <string>
#include <unordered_map>
#include <vector>
namespace nx { namespace editor { class Editor; } namespace audio { struct AudioClip; } namespace play {
class City2;
enum class Sky:uint8_t { Auto, Clear, Cloudy, Rain, Storm };
class Rain {
public:
  float share=1.f;                                        // of the drops, for weak phones

  void create(Renderer& r,editor::Editor& e,City2& c,const std::string& assets); void choose(Sky k); Sky chosen()const{ return want_; }
  void update(float dt,Vec3 at,bool indoors,bool driving,bool night);      // before Editor::simulate
  void look(const Camera& c,float dt,bool night);                          // after it, before Renderer::render
  float amount()const{ return rain_; } float wet()const{ return wet_; } float clouds()const{ return cloud_; } const char* name()const;
  std::function<bool(Vec3 from,float down,float& y)> ray;                 // straight down: height of what is hit
private:
  struct Cell { float roof=-1, floor=0; }; const Cell& cell(float x,float z); void next(Sky k,float blend); bool roofed(Vec3 p){ return cell(p.x,p.z).roof>p.y; } void sound(float dt,bool indoors);
  Renderer* r_=nullptr; editor::Editor* ed_=nullptr; City2* city_=nullptr; TextureId streak_, splash_, sheet_; Sky want_=Sky::Auto, now_=Sky::Clear; float left_=0, rain_=0, wet_=0, cloud_=.3f, lens_=0, t_=0, cover_=0; Vec3 at_{}; bool indoors_=false, driving_=false; std::unordered_map<uint64_t,Cell> cells_; int budget_=0; std::vector<ParticleInstanceGPU> v_;
  std::shared_ptr<const audio::AudioClip> clip_[2]; uint32_t voice_[2]={0,0}; float vol_[2]={0,0}; uint32_t seed_=88172645u;
};
} }
