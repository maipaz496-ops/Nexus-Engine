#pragma once
// Bridge to the rules of the match, written in C# 14 (royale/rules) and compiled to a native library: librules.so on Android, rules.dll on Windows.
// The engine moves bodies and draws; the rules decide numbers (speeds, stamina, health) and what the player is told. Both sides mirror these structs: rules/Bridge.cs.
#include <cstdint>
#include <string>
namespace royale {
enum class Stance : int32_t { Stand, Crouch, Prone };
struct RulesIn {                       // what the body did since the last call
  float dt=0, x=0, y=0, z=0, speed=0;  // speed: horizontal, m/s
  float landed=0;                      // speed of the fall that just ended, m/s (0: no landing)
  int32_t grounded=1, wantsSprint=0; Stance stance=Stance::Stand; int32_t restart=0;
};
struct RulesOut {                      // what the body may do next
  float maxSpeed=0, jumpSpeed=0, health=100, stamina=1; int32_t canSprint=1, alive=1, respawn=0, checkpoint=0;
  float spawnX=0, spawnY=0, spawnZ=0, markX=0, markY=0, markZ=0; int32_t hasMark=0;
};
class Rules {
public:
  static constexpr int32_t kVersion=1; using Log=void(*)(const char*);
  ~Rules(){ close(); }
  bool open(const std::string& library,const std::string& saveDir,Log log,std::string& err); void close(); bool on()const{ return step_!=nullptr; }
  RulesOut step(const RulesIn& in,std::string& text);       // text: lines for the screen, see rules/Game.cs
private:
  int32_t (*step_)(const RulesIn*,RulesOut*,char*,int32_t)=nullptr; void (*end_)()=nullptr;
};
}
