#pragma once
// The buildings the player can go into (tools/park_centro.py): lifts with a button per floor, typical storeys that exist only where the player is, and hinged doors with weight.
//   storeys  one furnished model + its solid boxes per kind of building (piso_a, _b, _c, _h); it stands on the floor the player is on, everything else is facade
//   lift     one cabin and one pair of sliding leaves for the whole city, kept at the building and floor closest to the player; a ride is a closed cabin that changes floor half way
//   doors    a pool of leaves hung on the hinges of the current storey: angle, speed, friction, stops, a latch; walking into a leaf pushes it
#include "Hinge.h"
#include "PlayHost.h"
#include "core/Math.h"
#include "render/Camera.h"
#include "render/Material.h"
#include "world/World.h"
#include <array>
#include <map>
#include <memory>
#include <string>
#include <vector>
namespace nx { class Renderer; namespace editor { class Editor; } namespace audio { struct AudioClip; } }
namespace nx::play {
class Places {
public:
  void create(World& w,Renderer& r,editor::Editor& e,const std::string& assets); bool ok()const{ return !places_.empty(); }
  void update(float dt,bool night,bool away); void retune(){ mats_=false; }          // away: in the car, nothing to use
  void use(); void go(int level); PlaceState state()const; void screens(float dt,bool night);
  void shot(const std::string& n,float vol,float pitch=1.f);   // a sound of assets/audio/park, not placed in space
  struct Hall { int place=0, level=0; char kind='A'; Vec3 at{}; float yaw=0; }; bool hall(Hall& h)const;      // the furnished storey that is laid out now
  bool onRoof()const{ return onRoof_; }
  int floorAt(Vec3 p)const;                                                                                          // 5 wood, 6 stone, 7 the plate of the lift, 2/4 roof; -1: on the ground, or outside
private:
  struct Storey { float w=0,d=0,h=0; std::vector<std::array<float,6>> solids; std::vector<std::array<float,4>> doors; std::vector<std::array<float,5>> floors; ObjectId model=0; std::vector<ObjectId> boxes; };
  struct Place { int kind=0; std::string name; Vec3 at{}; float yaw=0,first=0,fh=0,roof=0; int floors=0; };
  enum Lift { Closed, Called, Opening, Open, Closing, Moving };
  float levelY(const Place& p,int l)const{ return l<=0?p.at.y:l>p.floors?p.roof:p.first+(float)(l-1)*p.fh; }
  Vec3 out(const Place& p,Vec3 l,float y)const; Vec3 in(const Place& p,Vec3 w)const; void put(ObjectId id,Vec3 at,float yaw); void hide(ObjectId id); void lay(int place,int level); void number(int n); int nearDoor()const; void liftParts();
  World* w_=nullptr; Renderer* r_=nullptr; editor::Editor* ed_=nullptr; std::string assets_; std::map<int,Storey> kinds_; std::vector<Place> places_; std::vector<ObjectId> leaves_[2], stops_; ObjectId cabin_=0, slide_[2]{}, gate_=0, num_[2]{};
  float half_=1.35f, depth_=2.7f, liftZ_=-1.5f, width_=.92f; int cur_=-1, level_=0, laid_=-1, laidLevel_=-1, cabPlace_=-1, cabLevel_=0, target_=0, from_=0, shownNum_=-9; Lift lift_=Closed; float t_=0, open_=0, idle_=0, clock_=0; bool inCab_=false, atLift_=false, onRoof_=false, mats_=false, jumped_=false, away_=false; Vec3 feet_{};
  std::vector<Hinge> doors_; std::map<int,std::vector<Hinge>> memory_; std::vector<MaterialHandle> numbers_, screens_, signs_, beacons_; std::map<std::string,std::shared_ptr<const audio::AudioClip>> clips_; uint32_t hum_=0; float slam_=0;
};
}
