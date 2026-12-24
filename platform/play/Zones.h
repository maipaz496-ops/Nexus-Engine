#pragma once
// Loading zones: the map is a grid of 100 m squares, A..P (tools/park_zonas.py). Near the player a zone is there in full: its file is read and prepared on the loader thread, then swapped in.
// Everywhere else one coarse mesh stands in for it, and the memory of the detailed one is given back.
#include "core/Math.h"
#include "scene/Scene.h"
#include "assets/AssetManager.h"
#include "world/World.h"
#include <string>
#include <vector>
namespace nx { class Renderer; namespace editor { class Editor; } }
namespace nx::play {
class Zones {
public:
  void create(World& w,Renderer& r,AssetManager& a,editor::Editor& e,const std::string& assets);
  std::string update(float dt,Vec3 at,Vec3 velocity);     // returns the material prefix of a zone that appeared in this frame (its materials need the game's touches), or ""
  void away(bool on);                                     // the player is far out on the bridge or in the other city: the whole of this one is hidden (one mesh stands in for it, City2)
  void settle(Vec3 at);                                   // blocking, before the first frame: whatever is near
  std::string report()const;                              // "F BEFJ": the zone the player is in, then the detailed ones
  float show=45.f, load=95.f, drop=130.f;                 // metres to the edge of a zone
private:
  struct Zone { std::string id, file; float x0=0,x1=0,z0=0,z1=0; ObjectId near=0, far=0; ModelHandle handle{}; bool wanted=false, in=false, shown=false, known=false; std::vector<uint32_t> trees; };
  float distance(const Zone& z,Vec3 p)const; void visible(Zone& z,bool detail); void collect(ObjectId id,std::vector<uint32_t>& out)const; std::string take(Zone& z); void drop_(Zone& z);
  World* w_=nullptr; Renderer* r_=nullptr; AssetManager* a_=nullptr; editor::Editor* e_=nullptr; std::vector<Zone> z_; ObjectId trees_=0, city_=0; Vec3 at_{}; bool sorted_=false, away_=false; std::vector<uint32_t> land_; float wait_=0;
};
}
