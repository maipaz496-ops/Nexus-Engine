#pragma once
// The ground of the island: heights every 2 m made from plan.h (hills, mountain, levelled sites, roads, river), its picture, its solid pieces near the player.
#include "assets/Image.h"
#include "physics/PhysicsWorld.h"
#include "plan.h"
#include "render/Renderer.h"
#include "scene/Scene.h"
#include <string>
#include <vector>
namespace royale {
using namespace nx;
class Land {
public:
  static constexpr int kN=513, kMap=1024, kChunks=16; static constexpr float kCell=2.f, kChunk=64.f, kPiece=128.f, kHalf=kWorld*.5f;
  struct Bridge { Vec3 a, b; float half; RoadKind kind; };               // decks, from bank to bank
  ~Land(); void shape(); bool show(Renderer& r,Scene& s,const std::string& assets,std::string& err,bool fine=false);      // shape: pure sums, no device
  float height(float x,float z)const; Vec3 normal(float x,float z)const; bool ray(Vec3 from,Vec3 dir,float reach,float& t)const;
  void solid(phys::PhysicsWorld& w,Vec3 at,bool all=false);              // ground under the feet: pieces within reach, one new per call unless `all`
  void deep(float eye){ if(!s_) return; s_->get(bed_).position.y=kSea-kBed-.05f-std::clamp((eye-25.f)*.12f,0.f,30.f); s_->get(sea_).position.y=kSea+std::clamp((eye-60.f)*.008f,0.f,1.6f); }      // seen from high up the bed sinks, or it would fight with the water far away
  const char* footing(float x,float z)const; Region region(float x,float z)const; float toRoad(float x,float z)const;      // metres to the edge of the nearest road (negative: on it; 8 at most)
  const std::vector<Bridge>& bridges()const{ return bridges_; } Image& chart(){ return chart_; } void shade(float x,float z,float c,float s,float x0,float x1,float z0,float z1,float deep,float soft); void apron(float x,float z,float c,float s,float x0,float x1,float z0,float z1,float out); void path(float x,float z,float c,float s,float u,float v0,float v1,float half); void shadow(Vec3 c,Vec3 h,const Quat& r,bool aloft=false); void crown(Vec3 c,Vec3 r); void sunlight(Vec3 sun);      /* what stands on the land, for the light of the sun over the whole of it: solid pieces, crowns; sunlight() works it out */ void wear();      /* shade: the ground darkens round what stands on it. wear: hands the finished picture to the GPU, after everything stands */      // chart: the map as a picture, one pixel a metre
private:
  float& at(int i,int j){ return h_[(size_t)j*kN+(size_t)i]; } float at(int i,int j)const{ return h_[(size_t)std::clamp(j,0,kN-1)*kN+(size_t)std::clamp(i,0,kN-1)]; }
  void roads(); void paint(); MeshData piece(int cx,int cz,int step)const;
  std::vector<float> h_; std::vector<Bridge> bridges_; Image look_, road_, chart_; std::vector<GpuMesh> gpu_; std::vector<uint32_t> groups_; Entity root_, bed_, sea_; MaterialHandle mat_; Renderer* r_=nullptr; Scene* s_=nullptr; struct Body { int c; phys::BodyHandle b; }; std::vector<Body> bodies_; struct Block { Vec3 c,h; Quat r; }; std::vector<Block> blocks_; std::vector<std::pair<Vec3,Vec3>> crowns_;
};
std::string finest(const std::string& file);      // file_2k.ktx where the phone can take it and it is there, else file.ktx (in the pack for Apple that one is 2048 already: tools/pack2k.py)
bool grains(Renderer& r,MaterialHandle m,const std::string& assets,std::string& err);      // suelo: the four grains of the land, also the grain of water and of what is far
void picture(Renderer& r,MaterialHandle m,TextureSlot slot,const std::string& file);                // file.ktx, made by tools/assets.py
float noise(float x,float z,int seed=0); float fbm(float x,float z,int octaves,int seed=0);      // -1..1, smooth
inline float smooth(float a,float b,float x){ const float t=std::clamp((x-a)/(b-a),0.f,1.f); return t*t*(3-2*t); }
}
