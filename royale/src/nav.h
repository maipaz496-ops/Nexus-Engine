#pragma once
// Where the other people of the match can walk: the ground floor of the whole island in squares of half a metre, made once from what is solid. Straight ways are tried first; paths are searched a little every step.
#include "land.h"
#include "physics/PhysicsWorld.h"
namespace royale {
class Nav {
public:
  static constexpr int kN=2048; static constexpr float kCell=.5f, kHalf=kWorld*.5f;
  void build(const phys::PhysicsWorld& w,const Land& land); size_t closed()const{ return closed_; }
  bool open(float x,float z)const{ const int i=cell(x), j=cell(z); return inside(i,j)&&!get(shut_,i,j); } bool roofed(float x,float z)const{ const int i=cell(x), j=cell(z); return inside(i,j)&&get(roof_,i,j); }
  bool straight(Vec3 a,Vec3 b)const;                                     // nothing in the way between two points
  bool nearest(Vec3& p,float reach,bool sky=false)const;                 // moves p to the nearest free square; sky: with nothing over it
  // One search at a time: ask, then call search() until it is not 0. 1: `path` holds the corners up to the goal, or to the nearest point it could find; -1: no way
  void ask(Vec3 from,Vec3 to); int search(int steps,std::vector<Vec3>& path);
private:
  static int cell(float v){ return (int)std::floor((v+kHalf)/kCell); } static bool inside(int i,int j){ return i>=0&&j>=0&&i<kN&&j<kN; } static float mid(int i){ return ((float)i+.5f)*kCell-kHalf; }
  static bool get(const std::vector<uint64_t>& m,int i,int j){ return m[(size_t)j*(kN/64)+(size_t)(i>>6)]>>(i&63)&1; } static void set(std::vector<uint64_t>& m,int i,int j){ m[(size_t)j*(kN/64)+(size_t)(i>>6)]|=1ull<<(i&63); }
  std::vector<uint64_t> shut_, roof_; size_t closed_=0;
  static constexpr int kWin=384; struct Step { float g=0; uint16_t stamp=0; uint8_t from=0; bool done=false; }; std::vector<Step> win_; std::vector<std::pair<float,int>> heap_; int wi_=0, wj_=0, goal_=0, start_=0, best_=0; float bestH_=0; uint16_t stamp_=0; int spent_=0;
};
}
