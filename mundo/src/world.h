#pragma once
// The world, 43 x 63 km, as sums: how high the ground is at any place, how high the water, how far the road, which land. Read from mundo.bin (mundo/tools/atlas.py, exporta.py); everything finer than its 50 m is worked out here.
// Places are metres from the first city (x east, z south), so that numbers stay small where people walk.
#include "core/Math.h"
#include <cstdint>
#include <string>
#include <vector>
namespace mundo {
using namespace nx;
inline float smooth(float a,float b,float x){ const float t=std::clamp((x-a)/(b-a),0.f,1.f); return t*t*(3-2*t); }
float noise(float x,float z,int seed=0); float fbm(float x,float z,int octaves,int seed=0);      // -1..1
enum Land : uint8_t { kAlba, kSakurami, kSkaldheim, kKuntur, kQamar, kYaxkin, kNemora, kCorven, kBrasa, kBruma, kZuberi };
struct Place { int kind; /* 0 city, 1 village, 2 portal, 3 way down */ float x, z; std::string name; }; struct Pad { float x, z, r, soft, y; };
class World {
public:
  static constexpr float kNone=-9999.f;
  bool load(const std::string& file,std::string& err);
  struct Spot { float h=0, water=kNone, road=8, roadKind=0; }; Spot at(float x,float z)const; float height(float x,float z)const{ return at(x,z).h; } Vec3 normal(float x,float z,float e=1.f)const;
  Land land(float x,float z)const; float coarse(float x,float z)const;      // coarse: without the small shapes
  struct Uv { float x, y; }; Uv map(float x,float z)const{ return {(x+ox_)/((float)w_*c_),(z+oz_)/((float)hgt_*c_)}; }      // 0..1 over the picture of the world
  const std::vector<Place>& places()const{ return places_; } void level(Pad p){ pads_.push_back(p); } void lane(float ax,float az,float bx,float bz,float half){ lanes_.push_back({ax,az,bx,bz,half}); }      // a flat place for a town
  struct Field { float x0, z0, x1, z1; }; std::vector<Field> wheat; bool sown(float x,float z)const{ for(const Field& f:wheat) if(x>f.x0&&x<f.x1&&z>f.z0&&z<f.z1) return true; return false; }
  float half()const{ return 32768.f; } bool inside(float x,float z)const{ const Uv m=map(x,z); return m.x>0&&m.x<1&&m.y>0&&m.y<1; }
private:
  struct Line { float ax,az,ay,bx,bz,by,half,kind; };      // kind 0: river (y: its bed), 1 road, 2 path
  float cell(int i,int j)const{ return h_[(size_t)std::clamp(j,0,hgt_-1)*(size_t)w_+(size_t)std::clamp(i,0,w_-1)]; }
  int w_=0, hgt_=0; float c_=50, ox_=0, oz_=0; std::vector<float> h_, water_; std::vector<uint8_t> land_; std::vector<Line> lines_; std::vector<uint32_t> first_, list_; int gw_=0, gh_=0; std::vector<Place> places_; std::vector<Pad> pads_; struct Lane { float ax,az,bx,bz,half; }; std::vector<Lane> lanes_; static constexpr float kGrid=100.f, kReach=46.f;
};
}
