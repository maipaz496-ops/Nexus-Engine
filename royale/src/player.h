#pragma once
// The body of a combatant: capsule, stance, momentum. It obeys the numbers of the rules (RulesOut) and knows nothing about who drives it: a person or, later, a bot.
#include "input.h"
#include "level.h"
#include "physics/CharacterController.h"
#include <memory>
namespace royale {
class Player {
public:
  bool create(phys::PhysicsWorld& w,Vec3 feet,uint64_t id,std::string& err);
  void step(float dt,const Input& in,float viewYaw,const RulesOut& can,bool facing=false);     // facing: chest to the view (aiming, shooting), legs any way
   // one physics step
  void teleport(Vec3 feet,float heading);
  Vec3 feet()const{ return cc_->position(); } Vec3 feet(float alpha)const{ return before_+(cc_->position()-before_)*alpha; }     // alpha: between the last two steps
  float heading()const{ return heading_; } Stance stance()const{ return stance_; } bool grounded()const{ return cc_->grounded(); } float speed()const{ return speed_; } Vec3 velocity()const{ return {moved_.x,cc_->state().velocity.y,moved_.z}; }
  float height()const{ return cc_->desc().height; } phys::BodyHandle body()const{ return cc_->body(); } float landed(){ const float v=landed_; landed_=0; return v; } bool sprinting()const{ return sprinting_; } bool facing()const{ return facing_; }
  static float heightOf(Stance s){ return s==Stance::Stand?1.72f:s==Stance::Crouch?1.18f:.62f; }
private:
  std::unique_ptr<phys::CharacterController> cc_; Stance stance_=Stance::Stand; Vec3 before_{}, moved_{}, run_{}; bool facing_=false; float heading_=0, turn_=0, pace_=0, speed_=0, fall_=0, landed_=0, air_=0; bool sprinting_=false;
};
}
