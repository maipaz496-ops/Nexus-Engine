#pragma once
// Bridge to the rules of the match, written in C# 14 (royale/rules) and compiled to a native library: librules.so on Android, rules.dll on Windows.
// The engine moves bodies and draws; the rules decide numbers (speeds, stamina, health) and what the player is told. Both sides mirror these structs: rules/Bridge.cs.
#include <cstdint>
#include <string>
namespace royale {
enum class Stance : int32_t { Stand, Crouch, Prone }; enum class Air : int32_t { Ground, Plane, Fall, Chute }; enum class Stage : int32_t { Training, Playing, Won, Lost };
struct RulesIn {                       // what the body did since the last call
  float dt=0, x=0, y=0, z=0, speed=0;  // speed: horizontal, m/s
  float landed=0;                      // speed of the fall that just ended, m/s (0: no landing)
  int32_t grounded=1, wantsSprint=0; Stance stance=Stance::Stand; int32_t restart=0;
  float yaw=0; int32_t fire=0, aim=0, reload=0, slot=-1, heal=0, throwIt=0, action=0, arg=0; float wet=0, below=0; int32_t jump=0;       // action: 1 take from the ground, 2 use, 3 drop from the bag, 4 drop from a hand, 7 play a match, 8 back to the training ground; below: metres to whatever is under her
};
struct RulesOut {                      // what the body may do next
  float maxSpeed=0, jumpSpeed=0, health=100, stamina=1; int32_t canSprint=1, alive=1, respawn=0, checkpoint=0;
  float spawnX=0, spawnY=0, spawnZ=0, markX=0, markY=0, markZ=0; int32_t hasMark=0;
  int32_t weapon=7, mag=0, reserve=0, slot=3, rays=0, thrown=0, busy=0, heard=0, vestLevel=0, helmetLevel=0, packLevel=0, grenades=0, heals=0, thingsRevision=0; float busyT=0, spread=0, kickUp=0, kickSide=0, fov=60, reach=0, vest=0, helmet=0;
  Air air=Air::Ground; Stage stage=Stage::Training; int32_t left=1, ringStep=0, closing=0, doors=0, planeThere=0; float planeX=0, planeY=0, planeZ=0, planeYaw=0, pathX0=0, pathZ0=0, pathX1=0, pathZ1=0, zoneX=0, zoneZ=0, zoneR=0, nextX=0, nextZ=0, nextR=0, ringLeft=0, outside=0, hurtX=0, hurtZ=0, hurtAge=9;      // the match: rules/Match.cs. left: alive; ringLeft: seconds to its next change; outside: metres      // rays: shots to trace now; busy: 1 reloading 2 healing 3 drawing
};
enum Heard : int32_t { kEmpty=1, kMagOut=2, kMagIn=4, kRack=8, kPick=16, kHealed=32, kSwitch=64, kShell=128, kPlate=256, kHurt=512, kSwing=1024, kBandage=2048, kShot=4096 };      // rules/Fighter.cs
// The other people of the match: rules/Bots.cs decides, bots.cpp walks them
struct BotIn { float x=0, y=0, z=0, speed=0; int32_t clear=0, landed=0, stuck=0; }; struct BotOut { int32_t alive=0, stance=0, weapon=7, vest=0, helmet=0, pack=0, look=-1, target=-1, rays=0, busy=0; Air air=Air::Plane; float busyT=0, goalX=0, goalZ=0, pace=0, offYaw=0, offPitch=0, spread=0, dead=0; }; inline constexpr int kHer=100, kMost=49;
struct Place { float x, y, z; int32_t tier; }; struct Thing { int32_t uid, item, count; float x, y, z; }; struct TargetState { float x, z, health; int32_t plates, down; }; struct HitResult { float damage=0; int32_t head=0, fell=0, plate=0; };
class Rules {
public:
  static constexpr int32_t kVersion=5; using Log=void(*)(const char*);
  ~Rules(){ close(); }
  bool open(const std::string& library,const std::string& saveDir,Log log,std::string& err); void close(); bool on()const{ return step_!=nullptr; }
  RulesOut step(const RulesIn& in,std::string& text);       // text: lines for the screen, see rules/Game.cs
  HitResult hit(int target,int zone,float distance); HitResult blast(int target,float distance); int places(const Place* p,int n,int seed){ return places_?places_(p,n,seed):0; } int things(float x,float z,float reach,Thing* o,int room)const{ return things_?things_(x,z,reach,o,room):0; } int others(float dt,const BotIn* in,BotOut* out,int room){ return others_?others_(dt,in,out,room):0; } void name(const char* s){ if(name_) name_(s); } HitResult botHit(int by,int who,int zone,float d){ HitResult h; if(botHit_) botHit_(by,who,zone,d,&h); return h; } int targets(TargetState* o,int room)const{ return targets_?targets_(o,room):0; }
private:
  void (*name_)(const char*)=nullptr;
  int32_t (*others_)(float,const BotIn*,BotOut*,int32_t)=nullptr; int32_t (*botHit_)(int32_t,int32_t,int32_t,float,HitResult*)=nullptr;
  int32_t (*hit_)(int32_t,int32_t,float,HitResult*)=nullptr; int32_t (*blast_)(int32_t,float,HitResult*)=nullptr; int32_t (*things_)(float,float,float,Thing*,int32_t)=nullptr; int32_t (*places_)(const Place*,int32_t,int32_t)=nullptr; int32_t (*targets_)(TargetState*,int32_t)=nullptr;
  int32_t (*step_)(const RulesIn*,RulesOut*,char*,int32_t)=nullptr; void (*end_)()=nullptr;
};
}
