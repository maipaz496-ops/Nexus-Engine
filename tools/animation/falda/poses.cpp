// poses model pack Clip|CAR speed frames out.bin [steer brake]
#include "animation/AnimationClip.h"
#include "animation/Animator.h"
#include "animation/AnimationSystem.h"
#include "animation/ModelRig.h"
#include "animation/SpringBones.h"
#include "assets/Model.h"
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <memory>
#include <map>
#include <set>
#include <string>
#include <array>
#define private public
#include "platform/play/CarSim.h"
#include "platform/play/Car.h"
#undef private
using namespace nx; using namespace nx::anim;
int main(int n,char** a){
  ModelData md; std::string err; ModelRig rig; if(!importModel(a[1],md,&err)||!buildModelRig(md,rig,&err)){ std::printf("%s\n",err.c_str()); return 1; }
  addClipPack(rig,a[2]); const Skeleton& sk=*rig.skeleton; const bool car=std::string(a[3])=="CAR"; const auto clip=rig.clips->find(car?"CJ_Stand":a[3]); if(!clip){ std::printf("no clip %s\n",a[3]); return 1; }
  const BoundClip bc=bindClip(clip,sk); const float fps=30, v=(float)std::atof(a[4]); const int N=std::atoi(a[5]); FILE* f=std::fopen(a[6],"wb"); static play::Car c; const float kHipUp=.95f;
  SpringBones hair(sk); if(car) hair.setBackrest(true,{0,kHipUp+.225f,-.175f},{0,.36f,.93f},.13f,.055f,kHipUp+.44f);
  BoneXform root; const int B=(int)sk.boneCount(); std::fwrite(&B,4,1,f); std::fwrite(&N,4,1,f); for(int b=0;b<B;b++){ char s[64]={}; std::snprintf(s,64,"%s",sk.bone(b).name.c_str()); std::fwrite(s,64,1,f); }
  std::vector<Mat4> g; for(int i=-60;i<N;i++){ const float t=(float)(i+60)/fps; Pose p; p.setBind(sk); sampleClip(bc,std::fmod(t,clip->duration),p); if(car){ const float w=std::sin(t*1.6f); c.handA_=w*1.4f; c.sim_.steer_=w*.5f; c.sim_.gas_=i%60<30?1.f:0.f; c.sim_.braking_=i%60>=30; c.pose(p,sk,1.f/fps); } else root.t.z=v*t; hair.update(p,root,1.f/fps); if(i<0) continue;
    computeGlobals(sk,p,g); for(const Mat4& m:g) std::fwrite(&m,64,1,f); }
  std::fclose(f); }
