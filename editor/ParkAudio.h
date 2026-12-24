#pragma once
// Sound of Nexus Park: footsteps by surface, water, jumps, wind, waves, birds by day and crickets by night. Play mode only; inert in any other scene.
// Needs <bundledAssetsRoot>/audio/{madero,park}; a missing file is simply silent.
#include "../engine/audio/AudioMixer.h"
#include "../engine/core/Math.h"
#include <map>
#include <memory>
#include <string>
namespace nx::editor {
class Editor;
class ParkAudio {
public:
  explicit ParkAudio(Editor& e):ed_(e){}
  void tick(float dt); void shutdown();
  enum class Surface { Hard, Grass, Sand };
  static Surface surfaceAt(float x,float z);           // from the layout of EditorNexusPark.cpp
  static float seaDistance(float x,float z);           // metres to the shoreline, 0 on the beach / in the sea
  struct Counters { int steps=0, waterSteps=0, jumps=0, landings=0, splashes=0, strokes=0, birds=0, gulls=0; } count;
private:
  using Clip=std::shared_ptr<const audio::AudioClip>;
  Clip clip(const std::string& file); audio::VoiceId play(const std::string& file,float volume,float pitch=1.f,const Vec3* at=nullptr);
  void loop(audio::VoiceId& v,const std::string& file,float volume); float rnd(); void step(const Vec3& feet,float speed,bool wading);
  Editor& ed_; int park_=-1; std::map<std::string,Clip> clips_; audio::VoiceId wind_=0, sea_=0, night_=0; float vWind_=0, vSea_=0, vNight_=0;
  float stepT_=0, strokeT_=0, birdT_=2.f, gullT_=6.f, airT_=0, fall_=0, t_=0, lastY_=0; bool ground_=true, swim_=false; int variant_=0; uint32_t seed_=2463534242u;
};
}
