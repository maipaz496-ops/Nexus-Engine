#pragma once
// Every sound of the game by name ("tiro_quebracho", "pie_vereda_3"), played by the engine's mixer. The platform brings the loudspeaker (IAudioBackend); without one nothing is heard and nothing breaks.
#include "audio/AudioBackend.h"
#include "audio/AudioMixer.h"
#include <map>
namespace royale {
using namespace nx;
class Sounds {
public:
  ~Sounds(){ if(out_) out_->stop(); }
  size_t load(const std::string& folder); bool attach(std::unique_ptr<audio::IAudioBackend> b); void listener(Vec3 at,Quat turn){ mix_.setListener(at,turn); }
  void play(const std::string& name,float volume=1,float pitch=1); void at(const std::string& name,Vec3 where,float volume=1,float pitch=1,float near=4,float far=160);      // at: in the world
  void loop(const std::string& key,float volume,float pitch=1,const std::string& clip={});      // goes on until the volume is 0; clip: the key when empty
  void pump(float* stereo,int frames){ mix_.render(stereo,frames); } float vary(){ seed_=seed_*1664525u+1013904223u; return .96f+.08f*(float)(seed_>>16)/65535.f; }
private:
  audio::AudioMixer mix_{48000,28}; std::map<std::string,std::shared_ptr<const audio::AudioClip>> clips_; std::unique_ptr<audio::IAudioBackend> out_; uint32_t seed_=1; struct Going { audio::VoiceId id=0; float v=0; }; std::map<std::string,Going> going_;
};
}
