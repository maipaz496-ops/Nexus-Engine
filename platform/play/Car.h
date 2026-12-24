#pragma once
// Nube, the park's drivable car: getting in and out, driving (CarSim), its parts, lamps, dashboard, cameras, sounds and the driver's pose.
#include "CarSim.h"
#include "PlayHost.h"
#include "audio/AudioMixer.h"
#include "render/Camera.h"
#include "render/Lighting.h"
#include "render/Material.h"
#include "world/World.h"
#include <map>
#include <string>
namespace nx { class Renderer; namespace editor { class Editor; } namespace anim { struct Pose; class Skeleton; } }
namespace nx::play {
class Car {
public:
  void create(World& w,Renderer& r,editor::Editor& e,const std::string& assets);   // after the park was built; does nothing when the build has no car
  void retune(){ mats_=false; }                                                    // the set of drawables changed: look the lamp and digit materials up again
  void update(float dt,bool night); void setAspect(float a){ aspect_=a; }                                                // before Editor::simulate
  Vec3 at()const{ return sim_.origin(); } Vec3 velocity()const{ return sim_.velocity(); } void posts(const std::vector<Vec3>& p){ sim_.nearPosts=p; } void walls(const std::vector<CarSim::Box>& b){ sim_.nearBoxes=b; }
  bool busy()const{ return st_!=Out; }                                             // the player is in the car, getting in or getting out
  void input(const CarInput& i){ in_=i; } void action(); void shift(int d){ if(st_==Drive) sim_.shift(d); } void toggleManual(){ sim_.setManual(!sim_.manual()); } void toggleLights(){ lightsAuto_=false; lights_=!lights_; }
  void look(float dx,float dy); void zoom(float f); void cycleCamera(){ cam_=(cam_+1)%3; lookY_=lookP_=0; }
  CarState state()const; void placeAt(float x,float z,float yawDeg);
private:
  enum St { Out, In, Drive, Leave }; enum Part { Body, Door, Wheel, W0, B0=W0+4, kParts=B0+4 };
  void parts(); void dash(bool night); void lamps(bool night,float dt); void sounds(float dt); void pose(anim::Pose& p,const anim::Skeleton& sk,float dt); Camera camera(float dt); bool doorway(Vec3& at,int side)const; void solid(bool on);
  std::shared_ptr<const audio::AudioClip> clip(const std::string& n); void loop(audio::VoiceId& v,const std::string& n,float vol,float pitch); void shot(const std::string& n,float vol,float pitch=1.f);
  World* w_=nullptr; Renderer* r_=nullptr; editor::Editor* ed_=nullptr; std::string assets_; ObjectId id_[kParts]{}, box_=0, roof_=0, hero_=0; bool ok_=false;
  CarSim sim_; CarInput in_; St st_=Out; float t_=0, door_=0, doorWant_=0, blend_=0; bool seated_=false, near_=false, moved_=true; float rest_=0;
  int cam_=0; float aspect_=.45f, lookY_=0, lookP_=0, lookT_=0, dist_=1.f, camYaw_=0, camPitch_=0, fov_=0, sway_=0; Camera from_{}, last_{};
  bool lights_=false, lightsAuto_=true, mats_=false; float brakeGlow_=0; LightHandle head_[2], tail_, cabin_;
  struct Lamp { MaterialHandle m; int what=0; int index=0; }; std::vector<Lamp> lamp_; int shown_=-1, arc_=-1, gearShown_=-9; bool manShown_=false; float handA_=0; bool out_=false, hide_=false; size_t hideN_=0; int mirror_=-1; void mirrors();
  std::map<std::string,std::shared_ptr<const audio::AudioClip>> clips_; audio::VoiceId vMotor_=0, vRoll_=0, vSkid_=0; float hitT_=0;
};
}
