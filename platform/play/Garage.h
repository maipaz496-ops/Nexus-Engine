#pragma once
// The car dealership's cars: the ones on show (tools/locales/autos.py: places, names, prices, colours), the ones the player owns and the one she drives.
// On show only while she is near; the closest one in full, the rest light; the stage in the middle turns. Buying changes the paint of the Nube and leaves it in the delivery bay.
#include "core/Math.h"
#include "render/Lighting.h"
#include "render/Material.h"
#include "scene/Scene.h"
#include <cstdint>
#include <string>
#include <vector>
namespace nx { class Renderer; namespace play {
class City2; class Car;
class Garage {
public:
  struct Model { std::string id, name; int64_t price=0; Vec3 color{}, at{}; float yaw=0; bool top=false, soon=false, first=false; };   // soon: on show, not for sale yet; first: the one everybody starts with
  void create(Renderer& r,Scene& s,City2& c,Car& car,const std::string& assets,const std::string& save);
  void update(float dt,Vec3 at);
  const std::vector<Model>& list()const{ return cars_; }
  int first()const{ return first_; } int current()const{ return now_; } bool owned(int i)const{ return i>=0&&i<(int)cars_.size()&&(mine_>>i&1u); }
  void own(int i); bool use(int i);                       // use: false while she sits in the car
private:
  struct Show { Entity e{}; int lod=-1; MaterialHandle paint{}; }; void put(size_t i,int lod); void drop(size_t i); void store()const;
  Renderer* r_=nullptr; Scene* s_=nullptr; City2* city_=nullptr; Car* car_=nullptr; std::vector<Model> cars_; std::vector<Show> show_; std::vector<LightHandle> lamps_; uint32_t mine_=0; int first_=0, now_=0; Vec3 bay_{}; float turn_=0; std::string save_; int painted_=-1; size_t seen_=0; bool ok_=false;
};
} }
