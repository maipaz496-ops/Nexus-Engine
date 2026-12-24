// Nube's driving model (platform/play/CarSim): acceleration, top speed, braking, cornering, stability, kerbs, walls, frame-rate independence.
#include "platform/play/CarSim.h"
#include "platform/play/Hinge.h"
#include <cstdio>
using namespace nx; using namespace nx::play;
static int fails=0;
#define CHECK(x) do{ if(!(x)){ std::printf("FAIL %s:%d: %s\n",__FILE__,__LINE__,#x); fails++; } }while(0)
static CarSim make(float x=0,float z=0){ CarSim c; c.low=-1e5f; c.high=1e5f; c.ground=[](float,float,float,float& y){ y=0; return true; }; c.finish(); c.place({x,0,z},0); return c; }
int main(){
  for(float fps:{20.f,30.f,60.f,120.f}){ const float dt=1/fps; CarSim c=make(); for(int i=0;i<(int)(2*fps);i++) c.step(dt,{}); CHECK(std::fabs(c.origin().y)<.02f); CHECK(length(c.velocity())<.01f);
    float t=0,t100=0,t150=0,dip=0; while(t<30&&!t150){ c.step(dt,{0,1,0,false}); t+=dt; if(!t100&&c.kmh()>=100) t100=t; if(c.kmh()>=149) t150=t; dip=std::max(dip,std::fabs(c.forward().y)); } const float run=c.position().x; for(int i=0;i<(int)(5*fps);i++) c.step(dt,{0,1,0,false}); const float top=c.kmh();
    const float x0=c.position().x; t=0; while(c.speed()>.3f&&t<20){ c.step(dt,{0,0,1,false}); t+=dt; } const float stop=c.position().x-x0;
    std::printf("%3.0f fps: 0-100 %.1f s, 0-150 %.1f s (%.0f m), top %.1f km/h, 150-0 in %.0f m, pitch %.1f deg, drift %.3f m\n",fps,t100,t150,run,top,stop,std::asin(dip)*57.3f,c.position().z);
    CHECK(t100>2.5f&&t100<5.f); CHECK(t150>5.f&&t150<9.f); CHECK(top>149.f&&top<151.f); CHECK(stop<110.f); CHECK(std::fabs(c.position().z)<.1f);
    for(int i=0;i<(int)(4*fps);i++) c.step(dt,{0,0,1,false}); CHECK(c.speed()<-4.f); CHECK(c.reversing()); for(int i=0;i<(int)(3*fps);i++) c.step(dt,{0,1,0,false}); CHECK(c.speed()>1.f);
    for(float kmh:{25.f,60.f,100.f,145.f}){ CarSim s=make(); while(s.kmh()<kmh) s.step(dt,{0,1,0,false}); float roll=0,lat=0,beta=0; const float y0=s.yaw(); float turned=0,last=y0; for(int i=0;i<(int)(4*fps);i++){ const float g=s.kmh()<kmh?.6f:0.f; s.step(dt,{1,g,0,false}); float d=s.yaw()-last; if(d>kPi) d-=2*kPi; if(d<-kPi) d+=2*kPi; turned+=d; last=s.yaw(); const Vec3 r=s.rotation().rotate({0,0,1}); roll=std::max(roll,std::fabs(r.y)); const float sp=length(s.velocity()); lat=std::max(lat,std::fabs(s.spin().y)*sp); beta=std::max(beta,std::fabs(std::atan2(dot(s.velocity(),r),std::max(1.f,s.speed())))); }
      const float R=length(s.velocity())/std::max(.01f,std::fabs(s.spin().y)); if(fps==60.f||fps==20.f) std::printf("   full lock at %3.0f km/h: turned %4.0f deg in 4 s (right), radius %.1f m, %.2f g, roll %.1f deg, slide %.0f deg, now %.0f km/h\n",kmh,-turned*57.3f,R,lat/9.81f,std::asin(roll)*57.3f,beta*57.3f,s.kmh());
      CHECK(turned<-.3f); CHECK(roll<.12f); CHECK(beta<.45f); if(kmh<30) CHECK(R<9.f); }
    { CarSim s=make(); while(s.kmh()<140) s.step(dt,{0,1,0,false}); float t2=0,b=0; for(int i=0;i<(int)(6*fps);i++){ t2+=dt; s.step(dt,{std::fmod(t2,1.6f)<.8f?1.f:-1.f,.3f,0,false}); b=std::max(b,std::fabs(std::atan2(dot(s.velocity(),s.rotation().rotate({0,0,1})),std::max(1.f,s.speed())))); } CHECK(b<.5f); CHECK(s.rotation().rotate({0,1,0}).y>.97f); }   // slalom at speed never spins or tips
    { CarSim s=make(); while(s.kmh()<70) s.step(dt,{0,1,0,false}); float b=0; for(int i=0;i<(int)(1.2f*fps);i++){ s.step(dt,{1,.2f,0,true}); b=std::max(b,std::fabs(std::atan2(dot(s.velocity(),s.rotation().rotate({0,0,1})),std::max(1.f,s.speed())))); } if(fps==60.f) std::printf("   handbrake turn: slide %.0f deg, skid %.2f\n",b*57.3f,s.skid()); CHECK(b>.25f); }
    { CarSim s=make(); s.addBox(60,62,-20,20,0,5); s.finish(); s.place({0,0,0},0); float hit=0; for(int i=0;i<(int)(8*fps);i++){ s.step(dt,{0,1,0,false}); hit=std::max(hit,s.takeImpact()); } CHECK(s.position().x<60.1f-2.3f); CHECK(hit>15.f); CHECK(length(s.velocity())<1.f); }
    { CarSim s=make(); s.addPost(50,.7f,.2f); s.finish(); s.place({0,0,0},0); for(int i=0;i<(int)(5*fps);i++) s.step(dt,{0,1,0,false}); CHECK(std::fabs(s.position().z)<60.f&&std::isfinite(s.position().x)); }
    { CarSim s=make(); s.ground=[](float x,float,float,float& y){ y=x>30&&x<60?.12f:0.f; return true; }; float hi=0,p=0; for(int i=0;i<(int)(7*fps);i++){ s.step(dt,{0,s.kmh()<60?1.f:0.f,0,false}); hi=std::max(hi,s.origin().y); p=std::max(p,std::fabs(s.forward().y)); } if(fps>=60.f) std::printf("   kerb at 60: origin up %.2f m, pitch %.1f deg\n",hi,std::asin(p)*57.3f); CHECK(hi>.08f&&hi<.30f); CHECK(p<.12f); } }
  for(float fps:{20.f,30.f,60.f}){ const float dt=1/fps;                                                   // doors
    Hinge h; CHECK(stepHinge(h,.92f,.45f,.1f,.3f,dt)==0&&h.latched);                                       // latched: nobody walks through it
    pushHinge(h,.45f,.8f); CHECK(!h.latched&&h.speed>0); for(int i=0;i<(int)(2*fps);i++) stepHinge(h,.92f,.45f,.8f,.3f,dt); CHECK(h.angle>1.2f&&h.angle<=kHingeStop); const float open=h.angle;   // swings away from the player and comes to rest
    pushHinge(h,.45f,1.2f); int hit=0; for(int i=0;i<(int)(4*fps);i++) hit|=stepHinge(h,.92f,.45f,1.2f,.3f,dt); CHECK(hit==1&&h.latched&&h.angle==0);                                       // and shuts
    Hinge g; g.latched=false; g.angle=.5f; float z=1.2f; for(int i=0;i<(int)(1.6f*fps);i++){ z-=1.45f*dt; stepHinge(g,.92f,.5f,z,.3f,dt); const float v=.5f*std::sin(g.angle)+z*std::cos(g.angle), u=.5f*std::cos(g.angle)-z*std::sin(g.angle); CHECK(!(u>.05f&&u<.9f&&std::fabs(v)<.16f)); } CHECK(g.angle>.9f);   // walking into a half open leaf pushes it aside
    Hinge s; s.latched=false; s.speed=9.f; bool stop=false; for(int i=0;i<(int)(3*fps);i++) stop|=stepHinge(s,.92f,-3,3,.3f,dt)==2; CHECK(stop&&std::fabs(s.angle)<=kHingeStop+1e-4f); std::printf("%.0f fps: door opens to %.0f deg, pushed to %.0f deg\n",fps,open*57.3f,g.angle*57.3f); }
  std::printf(fails?"%d FAILED\n":"ok\n",fails); return fails?1:0; }
