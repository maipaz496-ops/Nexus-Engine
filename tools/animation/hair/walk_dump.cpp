// Runs a clip of the character with the strands of the engine and writes the skin matrices of every frame (to look at them, or to measure hair against arms, outside the game).
// walk_dump model.glb pack.glb Clip speed fps frames out.bin
#include "animation/AnimationClip.h"
#include "animation/Animator.h"
#include "animation/AnimationSystem.h"
#include "animation/ModelRig.h"
#include "animation/SpringBones.h"
#include "assets/Model.h"
#include <cstdio>
#include <cstdlib>
using namespace nx; using namespace nx::anim;
int main(int n,char** a){
  if(n<8){ std::printf("walk_dump model.glb pack.glb Clip speed fps frames out.bin\n"); return 1; }
  ModelData md; std::string err; ModelRig rig; if(!importModel(a[1],md,&err)||!buildModelRig(md,rig,&err)){ std::printf("%s\n",err.c_str()); return 1; }
  addClipPack(rig,a[2]); const Skeleton& sk=*rig.skeleton; const auto clip=rig.clips->find(a[3]); if(!clip){ std::printf("no clip %s\n",a[3]); return 1; }
  const BoundClip bc=bindClip(clip,sk); const float fps=(float)std::atof(a[5]), v=(float)std::atof(a[4]); const int N=std::atoi(a[6]); FILE* f=std::fopen(a[7],"wb");
  SpringBones hair(sk); BoneXform root; const int B=(int)sk.boneCount(); std::fwrite(&B,4,1,f); std::fwrite(&N,4,1,f); for(int b=0;b<B;b++){ char s[64]={}; std::snprintf(s,64,"%s",sk.bone(b).name.c_str()); std::fwrite(s,64,1,f); }
  std::vector<Mat4> g; float worst=-1; for(int i=-(int)(fps*2);i<N;i++){ const float t=(float)(i+(int)(fps*2))/fps; Pose p; p.setBind(sk); sampleClip(bc,std::fmod(t,clip->duration),p); root.t.z=v*t; hair.update(p,root,1.f/fps); if(i<0) continue; worst=std::max(worst,hair.penetration());
    computeGlobals(sk,p,g); for(const Mat4& m:g) std::fwrite(&m,64,1,f); }
  std::fclose(f); std::printf("deepest strand %.1f mm\n",worst*1000); }
