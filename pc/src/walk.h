#pragma once
// The one who walks: eyes at 1.68 m, 0.28 m wide, steps up to 40 cm; boxes of the scene stop her.
#include "renderer.h"
#include <algorithm>
#include <cmath>
namespace nx2 {
struct Walk {
  Eye eye; float feet=0, bob=0, vx=0, vz=0; bool fly=false;
  float floor(const std::vector<float>& B,float x,float z)const{ float y=.03f; for(size_t i=0;i+5<B.size();i+=6) if(x>B[i]&&x<B[i+1]&&z>B[i+4]&&z<B[i+5]&&B[i+3]<feet+.42f) y=std::max(y,B[i+3]); return y; }
  void step(const std::vector<float>& B,float dt,float right,float ahead,bool run){
    const float y=eye.yaw*.01745329f, l=std::max(1.f,std::hypot(right,ahead)), sp=(run?4.6f:1.75f)*(fly?2.5f:1.f), wx=(std::cos(y)*right+std::sin(y)*ahead)/l*sp, wz=(std::sin(y)*right-std::cos(y)*ahead)/l*sp, k=1-std::exp(-dt*9.f); vx+=(wx-vx)*k; vz+=(wz-vz)*k; eye.x+=vx*dt; eye.z+=vz*dt;
    if(fly){ eye.y+=std::sin(eye.pitch*.01745329f)*ahead/l*sp*dt; return; } const float r=.28f; for(int it=0;it<3;it++) for(size_t i=0;i+5<B.size();i+=6){ if(B[i+3]<feet+.42f||B[i+2]>feet+1.8f) continue; const float cx=std::max(B[i],std::min(B[i+1],eye.x)), cz=std::max(B[i+4],std::min(B[i+5],eye.z)); float dx=eye.x-cx, dz=eye.z-cz, d=std::hypot(dx,dz); if(d>=r) continue; if(d>1e-5f){ eye.x=cx+dx/d*r; eye.z=cz+dz/d*r; } else { const float e[4]={eye.x-B[i],B[i+1]-eye.x,eye.z-B[i+4],B[i+5]-eye.z}; const int m=(int)(std::min_element(e,e+4)-e); if(m==0) eye.x=B[i]-r; else if(m==1) eye.x=B[i+1]+r; else if(m==2) eye.z=B[i+4]-r; else eye.z=B[i+5]+r; } }
    const float f=floor(B,eye.x,eye.z), v=std::hypot(vx,vz); feet+=(f-feet)*(1-std::exp(-dt*12.f)); bob+=v*dt*(run?5.2f:6.6f)*.55f; eye.y=feet+1.68f+std::sin(bob*2)*.016f*std::min(1.f,v*.5f); }
};
}
