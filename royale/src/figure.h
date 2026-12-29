#pragma once
// The picture of a combatant: model, clips and procedural movement. Follows a Player; several share the same rig.
#include "animation/FaceLife.h"
#include "animation/Locomotion.h"
#include "animation/ModelRig.h"
#include "animation/SpringBones.h"
#include "arms.h"
#include "fly.h"
#include "ware.h"
#include "player.h"
namespace royale {
struct FigureKind { ModelHandle model; anim::ModelRig rig; std::shared_ptr<anim::AnimationController> controller; float lift=0; std::vector<float> padding;  // lift: the model's origin above its soles
  bool load(AssetManager& a,Renderer& r,const std::string& assets,std::string& err); };
class Figure {
public:
  bool create(const FigureKind& k,AssetManager& a,Renderer& r,Scene& s,uint32_t seed,std::string& err); void destroy();
  void update(float dt,const Player& p,float alpha,const Vec3& look,phys::PhysicsWorld& w,bool seen,bool alive,const ArmsIn& arms); void repaint(){ for(Carried* c:{&hand_,&back_,&back2_,&hip_,&mag_,&fallen_}) if(c->item>=0) c->item=-2; } void carry(const std::vector<Ware>& things,int hand,int one,int two,int hip,int pack,int magazine=-1); Vec3 muzzle()const{ return muzzle_; } Vec3 palm()const{ return palm_; } void show(bool on); std::string state()const;
  Vec3 shoulders()const{ return shoulders_; }      // in the world, between the shoulder blades: where the parachute hangs
private:
  const FigureKind* k_=nullptr; AssetManager* a_=nullptr; Renderer* r_=nullptr; Scene* s_=nullptr; ModelInstance inst_; std::unique_ptr<anim::Animator> an_; std::unique_ptr<anim::Locomotion> loco_; std::unique_ptr<anim::SpringBones> hair_; std::unique_ptr<anim::FaceLife> face_; anim::BoneXform root_; float dt_=0, low_=0; Stance shown_=Stance::Stand; bool down_=false, seen_=true, backwards_=false; Arms arms_; ArmsIn aim_; float yaw_=0; bool first_=true; Vec3 muzzle_{}, palm_{}; struct Carried { Entity e; int item=-1; }; Carried hand_, back_, back2_, hip_, pack_, mag_, fallen_; int magWas_=0; float fallFor_=9; Vec3 fall_{}, fallV_{}; Quat fallR_{}; Vec3 magLast_{}; Quat magTurn_{}; void hang(Carried& c,int item,const std::vector<Ware>& things); std::vector<Mat4> palette_; int pLow_=-1, pRate_=-1;
  struct Contact { Entity e[3]; } touch_; int armL_=-1, armR_=-1; float loose_=0, breeze_=0; void settle(anim::Pose& p); void ground(const Vec3& at,bool on,phys::PhysicsWorld& w); FlyPose air_; FlyIn airIn_; Vec3 shoulders_{}; float lean_=0;
};
}
