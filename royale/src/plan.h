#pragma once
// The island on paper: 1024 x 1024 m, x to the east, z to the south, metres; the training yard of phase 1 is at the origin. Everything that has a place is here; how it looks is in land.*, kit.* and island.*.
#include <array>
#include <span>
namespace royale {
inline constexpr float kWorld=1024.f, kSea=-4.f, kBed=1.02f;            // kBed: the water of the shore, the lake and the river is never deeper: nobody swims yet
enum Region : int { kOpen, kBase, kNeon, kSunset, kIron, kPort, kForest, kFrost, kRegions };
struct RegionInfo { const char* name; float x, z; }; inline constexpr RegionInfo kRegion[kRegions]={{"",0,0},{"Black Sector",0,-10},{"Neon City",-298,-15},{"Sunset Town",-35,285},{"Iron District",298,-32},{"Ocean Port",350,255},{"Wild Forest",-205,-330},{"Frost Valley",235,-300}};
enum Ground : int { kKeep, kConcrete, kEarth, kLawn, kSnow };
struct Pad { float x0,z0,x1,z1,y,soft; Ground ground; Region region; };  // levelled ground
inline constexpr Pad kPads[]={
  {-122,-122,112,92,0,26,kEarth,kBase}, {-410,-132,-188,104,4,30,kConcrete,kNeon}, {-196,186,98,366,1.5f,28,kLawn,kSunset}, {188,-132,404,72,1,26,kEarth,kIron}, {258,178,444,334,-1.6f,5,kConcrete,kPort},
  {140,-262,214,-196,15,24,kSnow,kFrost}, {234,-366,266,-334,86,14,kConcrete,kFrost}, {-262,-378,-196,-322,2.5f,22,kEarth,kForest}, {-82,-412,-38,-372,3.5f,18,kEarth,kForest}, {-346,-352,-300,-308,4.5f,18,kLawn,kForest} };
inline constexpr Pad kYard{-24,-42,24,33,0,0,kConcrete,kBase};           // built in level.cpp
struct Spot2 { float x,z; }; enum RoadKind : int { kTrack, kCountry, kStreet };
struct Road { RoadKind kind; float half; std::span<const Spot2> at; };
inline constexpr Spot2 kR0[]={{-210,40},{-170,42},{-122,58},{-60,60},{0,60},{70,60},{112,54},{152,18},{188,-30},{212,-30}}, kR1[]={{0,34},{0,60},{0,118},{-38,160},{-68,190},{-70,220}}, kR2[]={{-150,220},{-205,196},{-248,150},{-270,112},{-270,96}}, kR3[]={{70,300},{120,292},{180,262},{240,250},{300,250}}, kR4[]={{300,64},{302,96},{316,130},{302,170},{300,196}},
  kR5[]={{300,-122},{298,-140},{282,-168},{240,-196},{206,-218},{176,-228}}, kR6[]={{146,-228},{108,-214},{40,-204},{-50,-222},{-124,-216},{-180,-200},{-232,-168},{-268,-140},{-270,-124}}, kR7[]={{0,-43},{0,-118},{10,-168},{40,-204}},
  kR8[]={{-184,-199},{-204,-228},{-211,-268},{-217,-304},{-228,-330}}, kR9[]={{-228,-350},{-180,-378},{-120,-398},{-60,-392}}, kR10[]={{-232,-352},{-280,-342},{-322,-330}},
  kR11[]={{196,-236},{176,-272},{160,-318},{168,-368},{206,-414},{258,-424},{310,-396},{322,-344},{300,-296},{258,-282},{222,-304},{206,-340},{216,-376},{244,-392},{272,-376},{276,-350},{262,-346}}, kR12[]={{0,60},{-92,60},{-92,-98},{0,-98},{88,-98},{88,60}};
inline constexpr Spot2 kN0[]={{-392,-100},{-206,-100}}, kN1[]={{-392,-30},{-206,-30}}, kN2[]={{-392,40},{-206,40}}, kN3[]={{-330,-122},{-330,96}}, kN4[]={{-270,-126},{-270,96}}, kN5[]={{-210,-104},{-210,90}}, kN6[]={{-388,-100},{-388,90}}, kN7[]={{-388,90},{-210,90}},
  kS0[]={{-176,220},{86,220}}, kS1[]={{-176,300},{86,300}}, kS2[]={{-150,220},{-150,350}}, kS3[]={{-70,220},{-70,350}}, kS4[]={{10,220},{10,350}}, kS5[]={{70,220},{70,300}}, kI0[]={{205,-30},{396,-30}}, kI1[]={{300,-124},{300,66}}, kI2[]={{212,-30},{212,-116},{300,-116}}, kP0[]={{300,190},{300,322}}, kP1[]={{300,250},{428,250}};
inline constexpr Road kRoads[]={ {kStreet,4,kN0},{kStreet,4,kN1},{kStreet,4,kN2},{kStreet,4,kN3},{kStreet,4,kN4},{kStreet,4,kN5},{kStreet,4,kN6},{kStreet,4,kN7}, {kStreet,3.4f,kS0},{kStreet,3.4f,kS1},{kStreet,3.4f,kS2},{kStreet,3.4f,kS3},{kStreet,3.4f,kS4},{kStreet,3.4f,kS5},
  {kCountry,4.2f,kI0},{kCountry,4.2f,kI1},{kCountry,3.6f,kI2},{kCountry,4.4f,kP0},{kCountry,4.4f,kP1}, {kCountry,3.6f,kR12}, {kCountry,3.8f,kR0},{kCountry,3.8f,kR1},{kCountry,3.8f,kR2},{kCountry,3.8f,kR3},{kCountry,3.8f,kR4},{kCountry,3.8f,kR5},{kCountry,3.8f,kR6},{kCountry,3.8f,kR7}, {kTrack,2.f,kR8},{kTrack,1.6f,kR9},{kTrack,1.5f,kR10},{kTrack,2.f,kR11} };
inline constexpr Spot2 kRiver[]={{-150,-296},{-172,-288},{-212,-268},{-252,-252},{-330,-218},{-400,-206},{-450,-190},{-530,-186}}; inline constexpr float kRiverHalf=9.f, kLake[4]={-128,-300,46,34};      // lake: centre, radii
inline constexpr float kPeak[4]={250,-350,178,88};                       // centre, radius, height
}
