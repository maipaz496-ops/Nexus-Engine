#include "sound.h"
#include <filesystem>
#include <fstream>
#include <iterator>
namespace royale {
size_t Sounds::load(const std::string& folder){
  std::error_code e; for(const auto& f:std::filesystem::directory_iterator(folder,e)) if(f.path().extension()==".wav"){ std::ifstream in(f.path(),std::ios::binary); const std::vector<char> b((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); auto c=std::make_shared<audio::AudioClip>(); if(audio::loadWav((const uint8_t*)b.data(),b.size(),*c)) clips_[f.path().stem().string()]=c; } mix_.setLimiter(true); return clips_.size(); }
bool Sounds::attach(std::unique_ptr<audio::IAudioBackend> b){ out_=std::move(b); return out_&&out_->start(mix_.sampleRate(),[this](float* o,int n){ mix_.render(o,n); }); }
void Sounds::play(const std::string& n,float v,float p){ const auto i=clips_.find(n); if(i==clips_.end()) return; audio::VoiceParams q; q.volume=v; q.pitch=p; q.spatial=false; q.priority=2; mix_.play(i->second,q); }
void Sounds::loop(const std::string& key,float v,float p,const std::string& clip){
  Going& g=going_[key]; g.v+=(v-g.v)*.12f; if(v<=0&&g.v<.004f){ if(g.id){ mix_.stop(g.id); g.id=0; } g.v=0; return; } audio::VoiceParams q; q.loop=true; q.spatial=false; q.priority=3; q.volume=g.v; q.pitch=p;
  if(g.id&&mix_.isActive(g.id)){ mix_.setParams(g.id,q); return; } const auto i=clips_.find(clip.empty()?key:clip); if(i!=clips_.end()) g.id=mix_.play(i->second,q); }
void Sounds::at(const std::string& n,Vec3 w,float v,float p,float near,float far){ const auto i=clips_.find(n); if(i==clips_.end()) return; audio::VoiceParams q; q.volume=v; q.pitch=p; q.position=w; q.minDistance=near; q.maxDistance=far; mix_.play(i->second,q); }
}
