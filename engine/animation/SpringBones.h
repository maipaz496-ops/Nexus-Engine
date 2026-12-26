#pragma once
// Secondary motion, driven by the bone name. Runs after the clips and the locomotion layer, writes only spring_ bones.
//   spring_soft_*   soft tissue (breast / glute / thigh): a mass on a 3-axis damped spring driven by the world acceleration of its parent bone. Writes a small offset, tilt and
//                   volume preserving stretch. Exact integration (any frame rate), stiffening + saturating limits, a "support" dead zone (walking hardly shows), sides slightly detuned.
//   spring_hair*    position based strands (chains …_1 -> …_2 …): inextensible, bending stiffness falling to the tip, real gravity, quadratic air drag, gusts, contact with friction
//                   against head, neck, torso, shoulders, arms, breast and glutes. Chains "<prefix>_A_1", "<prefix>_B_1" … with a one-letter tag are neighbours of one curtain and are coupled.
//   other spring_*  (jacket, strap, …) one damped spring per joint around the animated pose.
// The modelled shape is the rest state of all three: in the bind pose, without wind, nothing moves (strands: the part of the weight that the modelled shape does not carry
// by hanging is supported in the head's frame). A bone modelled inside a collision volume keeps its own distance. A teleport or a long pause resets everything.
#include "PoseTools.h"
#include "Skirt.h"
namespace nx::anim {
struct SpringParams { float stiffness=220.f, damping=14.f, gravity=5.f, drag=.12f, wind=.6f, limitDeg=35.f; };   // stiffness 1/s², damping 1/s, gravity / wind m/s², drag: share of the travel speed felt as air
struct SoftParams {                                              // axes: x = lateral, y = vertical, z = front (body axes carried by the parent bone)
  Vec3 hz{3.f,2.5f,3.4f}; float damping=.3f, gain=.4f, gravity=.25f; // eigenfrequencies, damping ratio, share of the parent's acceleration that reaches the tissue (support), share of gravity when leaning
  Vec3 limit{.012f,.025f,.010f}; float dead=.008f;                 // largest offset (m), size of the soft dead zone (m)
  float lever=.075f, rotate=.5f, stretch=.5f; };                   // depth of the tissue (m), tilt and stretch per relative offset
struct HairParams {
  float rootHz=5.f, tipHz=2.5f, damping=3.f, inertiaLoss=1.5f;      // bending eigenfrequency of the first / last joint, internal damping 1/s, damping of the swing relative to the head 1/s
  float gravity=9.8f, drag=.24f, dragLin=.35f, shield=.15f, wind=1.f;    // drag 1/m (quadratic) + 1/s (linear), share of the travel speed at which the air moves along, mean gust speed m/s
  float limitRoot=32.f, limitTip=32.f, couple=2.f, friction=.6f, thickness=.008f; // largest bend per joint (degrees), curtain coupling Hz, contact friction, half thickness of the strand (m)
  float spread=0.f; };   // how much wider than its bone the lock is, towards the arms (m): keeps the edge of the hair, not only its middle, out of them
class SpringBones {
public:
  explicit SpringBones(const Skeleton& sk);
  bool empty()const{ return j_.empty()&&soft_.empty()&&seg_.empty(); } size_t count()const{ return j_.size()+soft_.size()+seg_.size()-chain_.size(); }
  static SpringParams defaults(const std::string& boneName); static SoftParams softDefaults(const std::string& boneName); static HairParams hairDefaults(const std::string& boneName);
  void setParams(const std::string& prefix,const SpringParams& p);       // each: every bone of that kind whose name starts with `prefix`
  void setSoft(const std::string& prefix,const SoftParams& p); void setHair(const std::string& prefix,const HairParams& p);
  void setWind(Vec3 worldVelocity){ wind_=worldVelocity; }                // weather, on top of the idle gusts
  // A backrest behind a seated body (skeleton space): hair stays on the side `n` points to; beyond `half` metres sideways and below `top` it stays `wing` further away (the side bolsters). `on` false: standing again
  void setBackrest(bool on,Vec3 p={},Vec3 n={0,0,1},float half=.14f,float wing=0.f,float top=9.f){ rest_={on,p,normalize(n),half,wing,top}; }
  void reset(){ fresh_=true; }
  // Simulates `dt` seconds and writes the local transforms of the spring bones. `root` = skeleton space -> world. dt=0 re-poses the current state.
  void update(Pose& pose,const BoneXform& root,float dt);
  float maxAngleDeg()const{ return maxAngle_; }                           // largest swing of a strand / spring joint in the last update
  float maxOffset()const{ return maxOffset_; }                            // largest soft tissue offset of the last update (m)
  float penetration()const;                                                // deepest point of a strand inside the body volumes after the last update (m, <= 0: none), for tests and debug views
  static int substeps(float dt);                                          // strand sub-steps for a frame of `dt` seconds: 1/120 s each, coarser when the frame is long, never more than 4
  int maxSubsteps=4;                                                      // quality cap (level of detail)
private:
  struct Joint { int bone, parent; int par; /* index in j_ of the parent joint, -1 = driven by the animation */ Vec3 axis; float len; SpringParams p; Vec3 bindDown; Vec3 x{}, v{}, hp{}; Vec3 h0{}; Quat q0{}; float r[8]; float seed; };
  struct Col { int a, b; Vec3 oa, ob; float r; Vec3 wa{}, wb{}; };        // capsule between two bones (a==b: sphere)
  struct Soft { int bone, parent; SoftParams p; Quat toBody; Vec3 dir, bindUp; float side, tune; Vec3 o{}, v{}, a0{}, vf{}; };
  struct Seg { int bone=-1; Vec3 axis{0,1,0}; float bindLen=0, len=0, w2=0, cosLim=-1, sinLim=0, front=0; uint32_t mask=0; Vec3 support{}, support0{}; Quat q{}, rest{}; };   // segment that ends in this particle (first particle of a chain: none)
  struct Chain { int first, n, parent; HairParams p; std::string name; int next=-1; float seed=0; Vec3 r0{}, r1{}; Quat q0{}, q1{}; Vec3 rv{}, lat{1,0,0}; float sideN=1; bool behind=false; };
  struct Vol { int a, b; Vec3 oa, ob, la, lb; float ra, rb, wa, wb; bool torso, breast, shoulder, arm=false; Vec3 A0{}, B0{}, E0{}, A1{}, B1{}, E1{}, lo{}, hi{}; };  // rounded trapezoid: axis a-b, half widths wa/wb along la/lb, radius ra/rb
  struct VolS { Vec3 a, ab, e, de, da, dab, n; float inv, ra, dr, wa, dw; bool torso, top, nape; };
  struct Touch { Vec3 n{}, surf{}; bool on=false; };
  void buildVolumes(); void applyHair(Chain& c); void margins(Chain& c);
  void softStep(Pose& pose,const BoneXform& root,float dt,bool fresh); void jointStep(Pose& pose,const BoneXform& root,float dt,bool fresh); void hairStep(Pose& pose,const BoneXform& root,float dt,bool fresh);
  void hairSub(float h,float f,bool settle); void finish(Chain& c); void tension(const Chain& c); bool contact(Vec3& x,const Vec3& x0,const float* margin,float mu,uint32_t mask,float& side,bool track,Touch* touch,const Vec3* back)const;
  const Skeleton& sk_; Skirt skirt_; std::vector<Joint> j_; std::vector<Col> c_; std::vector<Soft> soft_; GlobalPose g_; struct Out { Quat q; Vec3 head; }; std::vector<Out> out_;
  std::vector<Chain> chain_; std::vector<Seg> seg_; std::vector<Vec3> x_, x0_, v_, gapDir_; std::vector<Touch> touch_; std::vector<float> side_, bindD_, bindM_, gap_; std::vector<Vol> vol_; std::vector<VolS> vs_; int topTorso_=-1; float unit_=1.f, S_=1.f;
  struct Rest { bool on=false; Vec3 p{}, n{0,0,1}; float half=0, wing=0, top=0; } rest_; void backrest(Chain& c);
  Quat rotNow_{}; Vec3 lastRoot_{}, wind_{}; Quat lastRot_{}; float time_=0, maxAngle_=0, maxOffset_=0, dt0_=1.f/60; int age_=0; bool fresh_=true;
};
}
