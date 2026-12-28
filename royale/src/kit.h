#pragma once
// A set of parts to put buildings together. One call gives the picture, the light picture for afar, the solid and the places where things can lie, so they cannot disagree.
// Local space: metres, y up from the ground, front to +z. What is inside goes to its own meshes, drawn only from near.
#include "assets/Mesh.h"
#include "core/Math.h"
#include <array>
#include <map>
#include <string>
#include <vector>
namespace royale {
using namespace nx;
void quad(MeshData& m,const Vec3 (&p)[4],Vec3 n,float size); void hull(MeshData& m,Vec3 c,Vec3 h,const Quat& r,float size,float bevel);      // six faces, with a chamfer when bevel > 0; pictures keep their scale in metres
inline constexpr const char* kLooks[]={"dark","wall","inner","trim","roof","floor","slab","ceil","wood","steel","glass","concrete","orange","teal","violet","white","cloth","brick","log","screen","green","red","rust","black","plank","sand","neon","pink","lamp","car","sign","tire","leaf","soot","iron","mark","bark","canvas","snow","sack","pool"}; int lookIndex(const std::string& n);
struct Hole { float a,b,sill,top; bool door=false; }; struct Room { float x0,z0,x1,z1,y; };      // of a wall: from a to b along it, heights over its foot
enum Tier : int { kPoor, kFair, kRich };
class Kit {
public:
  explicit Kit(uint32_t seed=1):seed_(seed*2654435761u|1u),tag_(seed){}
  struct Solid { Vec3 c,h; Quat r; bool unseen=false; }; struct Spot { Vec3 at; int tier; };
  struct Lamp { Vec3 at; float y; }; std::vector<Lamp> lamps; std::map<std::string,std::vector<Vec3>> mids[2];      // mids: centre of the face of every corner (out, in), only while the light is worked out
  std::map<std::string,MeshData> out, in; MeshData far; std::vector<Solid> solids; std::vector<Spot> spots; float reach=1, x0=1e9f, x1=-1e9f, z0=1e9f, z1=-1e9f, top=0;       // reach: radius; x0..z1: footprint
  const char *shutter=nullptr, *below=nullptr; bool leaves=true; float cooler=0, lamp=0;           // for the holes of outer walls: colour of the shutters, open doors, how often a cooler hangs under a window
  bool inside=false, light=false, soft=false;                            // inside: drawn from near only. light: not in the picture for afar. soft: not solid
  void box(const char* look,Vec3 lo,Vec3 hi,float bevel=0); void turned(const char* look,Vec3 c,Vec3 size,const Quat& r,float bevel=0); void tube(const char* look,Vec3 foot,float r,float h,int n=12,float r2=-1); void lying(const char* look,Vec3 a,Vec3 b,float r,int n=8); void gable(const char* look,float x0,float x1,float z0,float z1,float y,float h); void solid(Vec3 lo,Vec3 hi);
  void wall(char axis,float at,float t,float a0,float a1,float y0,float y1,std::vector<Hole> holes,int outer,const char* look="wall");     // axis x: runs along x at z = at .. at + t. outer: side that faces the street (-1, +1; 0: between rooms)
  void slab(float x0,float z0,float x1,float z1,float y,float t,const std::array<float,4>* hole=nullptr,const char* floor="floor"); void flight(float x0,float z0,float width,int dir,float y,float rise,const char* look="slab"); static constexpr int kSteps=16; static constexpr float kRun=.29f, kLane=1.2f, kFlight=kSteps*kRun;
  void spot(Vec3 p,int tier){ spots.push_back({p,tier}); }
  bool put(const std::string& what,const Room& r,int tier=kPoor); void furnish(const Room& r,const std::string& use,int tier); void loot(const Room& r,int n,int tier);      // furniture looks for a free piece of wall
  float rnd(float a=0,float b=1){ seed_^=seed_<<13; seed_^=seed_>>17; seed_^=seed_<<5; return a+(b-a)*(float)(seed_&0xFFFFFF)/16777216.f; } void core(Vec3 lo,Vec3 hi); void finish(); bool record=false; std::vector<uint8_t> bake(); bool light_(const uint8_t* p,size_t n);      // bake: light of every corner, two bytes (tools); light_: puts it in UV set 1 and drops the faces nobody can see
private:
  std::vector<std::pair<const char*,Solid>> shades_;     // soft pieces that still make shade
  MeshData& mesh(const char* look){ return (inside?in:out)[look]; } void afar(const char* look,Vec3 c,Vec3 h,const Quat& r); void note(Vec3 c,Vec3 h,const Quat& r); std::vector<std::array<float,5>> taken_; uint32_t seed_, tag_; void shards(char axis,float at,float y0,const Hole& h,int outer); void window(char axis,float at,float t,float y0,const Hole& h,int outer); void litter(const Room& r,const std::string& use); void faces(const char* look,Vec3 lo,Vec3 hi);       // taken_: rectangles on a floor (x0 z0 x1 z1 y)
};
float sizeOf(const std::string& look);                                    // metres that one picture of the look covers
}
