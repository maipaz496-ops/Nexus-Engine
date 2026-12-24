#pragma once
// Skeleton-space rotation / position of every bone of a pose, for the procedural passes that run after the clips (lean, look, leg IK, spring bones).
// Scale is assumed uniform per bone (true for every character rig: 1).
#include "Pose.h"
namespace nx::anim {
struct GlobalPose {
  std::vector<Quat> q; std::vector<Vec3> p; std::vector<float> s;
  void compute(const Skeleton& sk,const Pose& pose,int from=0){
    const size_t n=std::min(sk.boneCount(),pose.size()); q.resize(n); p.resize(n); s.resize(n);
    for(size_t i=(size_t)from;i<n;i++) one(sk,pose,(int)i); }
  void one(const Skeleton& sk,const Pose& pose,int i){
    const BoneXform& l=pose.local[(size_t)i]; const int a=sk.parentOf(i);
    if(a<0){ q[(size_t)i]=l.r; p[(size_t)i]=l.t; s[(size_t)i]=l.s.x; }
    else { q[(size_t)i]=(q[(size_t)a]*l.r).normalized(); p[(size_t)i]=p[(size_t)a]+q[(size_t)a].rotate(l.t*s[(size_t)a]); s[(size_t)i]=s[(size_t)a]*l.s.x; } }
  Quat parentQ(const Skeleton& sk,int i)const{ const int a=sk.parentOf(i); return a<0?Quat{}:q[(size_t)a]; }
};
// Shortest rotation taking direction a to direction b (any length).
inline Quat fromTo(Vec3 a,Vec3 b){ const float l=std::sqrt(nx::dot(a,a)*nx::dot(b,b)); if(l<1e-12f) return {}; const Vec3 c=cross(a,b); const Quat r{c.x,c.y,c.z,l+nx::dot(a,b)}; const float n=r.x*r.x+r.y*r.y+r.z*r.z+r.w*r.w; return n<1e-12f*l*l?Quat{}:r.normalized(); }
inline float expStep(float dt,float tau){ return tau<=0.f?1.f:1.f-std::exp(-dt/tau); }   // frame-rate independent smoothing factor
// Bone by its Mixamo name with or without the "mixamorig:" prefix (-1: none).
inline int humanBone(const Skeleton& sk,const std::string& n){ int b=sk.find("mixamorig:"+n); return b>=0?b:sk.find(n); }
}
