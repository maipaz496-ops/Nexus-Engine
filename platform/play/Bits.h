#pragma once
// Cyberbits, the money of the city (sign: \u0243). A balance that is never negative and is kept on disk, chips lying in the streets, and what the shops sell at their counters.
#include "core/Math.h"
#include "scene/Scene.h"
#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <vector>
namespace nx::play {
class City2;
class Bits {
public:
  static constexpr int64_t kStart=1000, kMost=999999999;
  void create(City2& c,const std::string& layout,const std::string& save);      // layout: ciudad2.json; save: file of the balance, survives updates of the app
  void update(float dt,Vec3 at,bool driving);
  int64_t balance()const{ return have_; }
  void earn(int64_t n,const std::string& what=""); bool spend(int64_t n,const std::string& what);   // false (and nothing changes) when the balance does not cover it
  void dots(std::vector<float>& xz,Vec3 at)const{ for(const Chip& c:chips_) if(c.wait<=0.f&&std::fabs(c.at.x-at.x)<160.f&&std::fabs(c.at.z-at.z)<160.f){ xz.push_back(c.at.x); xz.push_back(c.at.z); xz.push_back(2.f); } }
  int offer(Vec3 at)const;                                  // kind of shop whose counter the player is at, -1 none
  bool buy(Vec3 at);
  const std::string& event()const{ return event_; }         // "<number>:<text>", a new number for every movement of money
  static std::string text(int64_t n);                       // 1.200 \u0243
  std::function<void(const char*,float)> sound;
private:
  struct Chip { Vec3 at; int64_t worth=100; float wait=0; Entity e{}; }; void say(const std::string& s); void store()const;
  City2* city_=nullptr; std::vector<Chip> chips_; int64_t have_=kStart; std::string save_, event_; int events_=0; float t_=0;
};
}
