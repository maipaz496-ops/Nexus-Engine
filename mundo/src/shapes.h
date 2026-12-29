#pragma once
// Shapes of the open world, all in the one painted material (nx_meadow.glsl): the corner of a shape carries its paint and how much light it keeps.
#include "assets/Mesh.h"
#include "core/Math.h"
#include <cstdint>
namespace mundo {
using namespace nx;
enum Paint : int { kBark, kBarkDark, kLeaf, kLeafLight, kLeafDeep, kLeafGold, kLeafPink, kWheat, kFlowerWhite, kFlowerYellow, kFlowerPurple, kFlowerRed, kPlaster, kPlasterWarm, kTimber, kRoofBlue, kRoofRed, kRoofGreen, kStone, kStoneDark, kGlow, kDoor, kCloth, kGold, kCrystal, kRock, kMoss, kHay, kPaints };
extern const uint8_t kPaintColours[kPaints][3];
inline float paintU(int p){ return ((float)p+.5f)/64.f; }
struct Dice { uint32_t s; explicit Dice(uint32_t seed):s(seed*2654435761u|1u){ (*this)(); (*this)(); } float operator()(float a=0,float b=1){ s^=s<<13; s^=s>>17; s^=s<<5; return a+(b-a)*(float)(s&0xFFFFFF)/16777216.f; } };
void box(MeshData& m,Vec3 c,Vec3 half,const Quat& r,int paint,float low=1,float high=1);      // low, high: light at its foot and at its top
void tube(MeshData& m,Vec3 a,Vec3 b,float ra,float rb,int n,int paint,float low=1,float high=1); void cone(MeshData& m,Vec3 foot,float r,float h,int n,int paint);
void quad(MeshData& m,Vec3 a,Vec3 b,Vec3 c,Vec3 d,int paint,float light=1); void roof(MeshData& m,Vec3 c,float hx,float hz,float h,float out,int paint,const Quat& r={});      // roof: ridge along x
MeshData tree(int kind,uint32_t seed,int lod);      // kind 0 oak, 1 poplar, 2 blossom, 3 bush; lod 0 leaves one by one, 1 fewer and larger, 2 round heaps
MeshData cottage(uint32_t seed,int roofPaint,bool tall); MeshData mill(); MeshData sails(); MeshData fence(float length); MeshData rock(uint32_t seed); MeshData gate(); MeshData crystal(); MeshData well(); MeshData lamp(); MeshData stall(int cloth); MeshData barrels(uint32_t seed); MeshData bales(); MeshData sign();
void finish(MeshData& m);
}
