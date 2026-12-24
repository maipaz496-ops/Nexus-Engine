#include "CarSim.h"
#include <algorithm>
#include <cmath>
namespace nx::play {
namespace {
constexpr float kG=9.81f; float cl(float v,float a,float b){ return std::max(a,std::min(b,v)); }
float toward(float v,float to,float d){ return v<to?std::min(to,v+d):std::max(to,v-d); }
}
int CarSim::cell(float v)const{ return std::max(0,std::min(kN-1,(int)std::floor((v+10.f)*.1f))); }
void CarSim::addBox(float x0,float x1,float z0,float z1,float y0,float y1){ boxes_.push_back({x0,x1,z0,z1,y0,y1}); }
void CarSim::addPost(float x,float z,float r,float y1){ posts_.push_back({x,z,r,y1}); }
void CarSim::finish(){ for(auto& g:grid_) g.clear(); const float m=2.6f;
  for(size_t i=0;i<boxes_.size();i++){ const Box& b=boxes_[i]; for(int a=cell(b.x0-m);a<=cell(b.x1+m);a++) for(int c=cell(b.z0-m);c<=cell(b.z1+m);c++) grid_[a*kN+c].push_back((uint16_t)i); }
  for(size_t i=0;i<posts_.size();i++){ const Post& b=posts_[i]; for(int a=cell(b.x-m);a<=cell(b.x+m);a++) for(int c=cell(b.z-m);c<=cell(b.z+m);c++) grid_[a*kN+c].push_back((uint16_t)(0x8000u|i)); } }
void CarSim::place(Vec3 at,float yaw){ q_=Quat::fromAxisAngle({0,1,0},yaw); p_=at+Vec3{0,spec.com,0}; v_=w_={}; steer_=gas_=brk_=skid_=impact_=0; rev_=braking_=false; gear_=1; rpm_=900.f; cut_=held_=0; shifts_=0;
  for(int i=0;i<4;i++){ CarWheel& w=wheel[i]; w=CarWheel{}; w.at={i<2?spec.axleF:spec.axleR,spec.radius-spec.com,(i&1)?spec.track:-spec.track}; w.ground=at.y; w.load=spec.mass*kG*.25f; w.contact=true; } }
bool CarSim::clear(Vec3 at,float r)const{ for(const Box& b:nearBoxes) if(std::hypot(std::max(0.f,std::max(b.x0-at.x,at.x-b.x1)),std::max(0.f,std::max(b.z0-at.z,at.z-b.z1)))<r) return false;
  for(uint16_t id:grid_[cell(at.x)*kN+cell(at.z)]){
    if(id&0x8000u){ const Post& b=posts_[id&0x7fffu]; if(std::hypot(at.x-b.x,at.z-b.z)<b.r+r) return false; }
    else { const Box& b=boxes_[id]; if(b.y1<at.y+.35f||b.y0>at.y+1.6f) continue; const float dx=std::max(0.f,std::max(b.x0-at.x,at.x-b.x1)), dz=std::max(0.f,std::max(b.z0-at.z,at.z-b.z1)); if(std::hypot(dx,dz)<r) return false; } } return true; }
void CarSim::step(float dt,const CarInput& in){ if(!(dt>0.f)) return; dt=std::min(dt,.1f); const int n=std::max(1,(int)std::ceil(dt*120.f-1e-3f)); for(int i=0;i<n;i++) sub(dt/n,in); }
bool CarSim::shift(int d){ manual_=true; const int g=gear_+(d>0?1:-1); if(g<1||g>6||rev_||std::fabs(speed())*3.6f>spec.gearTop[g-1]*1.02f) return false; gear_=g; cut_=spec.shiftTime; held_=0; shifts_++; return true; }
void CarSim::gears(float dt,float v,float gas){
  const float kmh=std::fabs(v)*3.6f; auto at=[&](int g){ return kmh/spec.gearTop[g-1]*spec.redline; }; cut_=std::max(0.f,cut_-dt); held_+=dt;
  if(rev_){ gear_=1; rpm_+=(std::max(900.f,kmh/(spec.reverse*3.6f)*spec.redline*.7f)-rpm_)*std::min(1.f,dt*18.f); return; }
  if(cut_<=0.f&&held_>.35f){ int g=gear_; if(manual_){ if(kmh<4.f) g=1; }                                                        // standing still: ready to leave again
    else if(gear_<6&&at(gear_)>spec.redline*(.50f+.46f*gas)) g++; else if(gear_>1&&at(gear_-1)<spec.redline*(.38f+.44f*gas)) g--;
    if(g!=gear_){ gear_=g; cut_=spec.shiftTime; held_=0; shifts_++; } }
  rpm_+=(std::max(900.f,at(gear_))-rpm_)*std::min(1.f,dt*18.f); }
void CarSim::sub(float dt,const CarInput& in){
  const CarSpec& c=spec; const Vec3 up=q_.rotate({0,1,0}), fw=forward(); const float v=dot(v_,fw), av=std::fabs(v);
  // ---- pedals: the brake becomes reverse once the car has stopped and the pedal is pressed again or held for a moment
  gas_=toward(gas_,cl(in.gas,0,1),dt*(in.gas>gas_?5.f:9.f)); brk_=toward(brk_,cl(in.brake,0,1),dt*8.f);
  stopT_=av<.4f?stopT_+dt:0.f; if(!rev_&&in.brake>.1f&&in.gas<.1f&&stopT_>.18f) rev_=true; if(rev_&&in.gas>.1f&&v>-.5f) rev_=false;
  gears(dt,v,gas_); const float turns=av*3.6f/c.gearTop[gear_-1], pull=cl(.35f+2.6f*turns,0,1)*cl((1.02f-turns)*25.f,0,1);        // weak when it is too low in its range, cut at the red line
  float drive=0.f, brake=0.f; const float P=std::min(c.force*c.gearPush[gear_-1]*(gear_==1?1.f:pull)*(gear_==1?cl((1.02f-turns)*25.f,0,1):1.f),c.power/std::max(av,1.f))*(cut_>0.f?.25f:1.f);
  if(rev_){ drive=-brk_*.42f*c.force*cl((c.reverse+v)*1.2f,0,1); brake=gas_*c.brake; } else { drive=gas_*P*cl((c.topSpeed+.15f-v)*.9f,0,1); brake=brk_*c.brake; }
  braking_=brake>c.brake*.06f||in.hand; const bool idle=in.gas<.02f&&in.brake<.02f; if(idle) brake+=c.mass*(av>.6f?.55f+.9f*std::min(1.f,turns):2.5f);                // regeneration, then the parking hold
  // ---- steering: the lock leaves the tyres just under their limit at any speed
  { const float L=c.axleF-c.axleR, lim=std::min(.60f,std::atan(L*9.4f/std::max(v*v,1.f))+.050f), side=dot(v_,cross(fw,up)), beta=av>4.f&&v>0.f?std::atan2(side,av):0.f;
    const float want=cl(in.steer,-1,1)*lim+cl(beta*.55f,-.35f,.35f); steer_=toward(steer_,cl(want,-.62f,.62f),dt*(std::fabs(want)<std::fabs(steer_)?4.2f:2.6f)); }
  { const float L=c.axleF-c.axleR, k=std::tan(steer_); if(std::fabs(k)<1e-4f) wheel[0].steer=wheel[1].steer=steer_; else { const float R=L/k; wheel[0].steer=std::atan(L/(R+c.track)); wheel[1].steer=std::atan(L/(R-c.track)); } }
  // ---- wheels
  Vec3 F{0,-c.mass*kG,0}, T{}; const float k=47000.f, d=5200.f, s0=c.mass*kG*.25f/k; int touching=0; float worst=0.f;
  for(int i=0;i<4;i++){ CarWheel& w=wheel[i]; const Vec3 rest=p_+q_.rotate(w.at); float y=-1e3f; if(!ground||!ground(rest.x,rest.z,rest.y+.45f,y)) y=ground?-1e3f:0.f;
    w.ground+=y<w.ground-1.f?y-w.ground:cl(y-w.ground,-(av*.8f+1.5f)*dt,(av*.55f+.6f)*dt);                                                     // a kerb is a short ramp for a round tyre
    const float dl=(w.ground+c.radius-rest.y)/std::max(.3f,up.y), old=w.delta; w.delta=cl(dl,-.10f,.11f); w.rate+=((w.delta-old)/dt-w.rate)*.5f; w.contact=dl>-.10f; if(w.contact) touching++; }
  for(int i=0;i<4;i++){ CarWheel& w=wheel[i]; w.load=0.f; w.slip=0.f; const float share=i<2?.44f:.56f; const Vec3 arm=q_.rotate({w.at.x,-c.com+.02f,w.at.z}), hub=q_.rotate(w.at);
    const Vec3 dir=(fw*std::cos(w.steer)+cross(fw,up)*std::sin(w.steer)); const Vec3 pv=v_+cross(w_,q_.rotate({w.at.x,-c.com,w.at.z})); Vec3 lf=dir-up*dot(dir,up); lf=lf*(1.f/std::max(1e-4f,length(lf))); const Vec3 rt=cross(lf,up); const float vl=dot(pv,lf), vs=dot(pv,rt);
    if(w.contact){ const float bar=9000.f*(w.delta-wheel[i^1].delta), bump=w.delta>.075f?(w.delta-.075f)*260000.f:0.f; w.load=cl(k*(w.delta+s0)+d*w.rate+bar+bump,0.f,c.mass*kG*1.6f);
      const float mu=(i<2?1.16f:1.24f), grip=mu*w.load; float fx=drive*.5f*share; const float b=brake*(i<2?.62f:.38f)*.5f, hold=std::fabs(vl)*c.mass*.25f/dt*.6f; fx-=(vl>0?1.f:-1.f)*std::min(b,hold);
      bool lock=in.hand&&i>=2; if(lock) fx=-(vl>0?1.f:-1.f)*std::min(grip*.55f,hold);
      const float fxg=cl(fx,-grip*.98f,grip*.98f), a=std::atan2(vs,std::fabs(vl)+.6f), left=std::sqrt(std::max(.04f,1.f-(fxg/std::max(1.f,grip))*(fxg/std::max(1.f,grip)))); float fy=-grip*std::sin(1.42f*std::atan(11.f*a))*(lock?.52f:left); const float most=std::fabs(vs)*c.mass*.25f/dt*.55f; fy=cl(fy,-most,most);
      const Vec3 f=lf*fxg+rt*fy; F=F+f+up*w.load; T=T+cross(arm,f)+cross(hub,up*w.load);
      w.slip=std::max(std::fabs(vs)*(std::fabs(a)>.12f?1.f:0.f),lock?std::fabs(vl)*.6f:0.f)+(std::fabs(fx)>grip*1.02f?1.5f:0.f); worst=std::max(worst,w.slip);
      const float want=lock?0.f:vl/c.radius+(fx>grip*1.02f?6.f:0.f); w.spinV+=(want-w.spinV)*std::min(1.f,dt*30.f); }
    else w.spinV+=(gas_>.1f?25.f:0.f)*dt-w.spinV*.2f*dt;
    w.spin=std::fmod(w.spin+w.spinV*dt,2.f*kPi); }
  skid_+=(cl((worst-1.2f)*.35f,0,1)*(touching?1.f:0.f)-skid_)*std::min(1.f,dt*12.f);
  { const float s=length(v_); F=F-v_*(.36f*s+(touching?6.f:0.f)); F.y-=.9f*s*s*(touching?1.f:0.f); }                                              // air drag and a little downforce
  // ---- integration (box inertia, body axes)
  v_=v_+F*(dt/c.mass); { const Quat iq=q_.conjugate(); Vec3 tb=iq.rotate(T); tb={tb.x/620.f,tb.y/2350.f,tb.z/2500.f}; w_=w_+q_.rotate(tb)*dt; const float yd=touching?std::exp(-dt*.9f):1.f; const float wy=dot(w_,up); w_=(w_-up*wy)*std::exp(-dt*(touching?1.2f:.5f))+up*(wy*yd); }
  if(touching==4&&idle&&length(v_)<.12f&&std::fabs(w_.y)<.05f){ v_.x=v_.z=0; w_.y=0; }
  p_=p_+v_*dt; { const float a=length(w_)*dt; if(a>1e-7f) q_=(Quat::fromAxisAngle(w_*(dt/a),a)*q_).normalized(); }
  if(up.y<.45f||p_.y<-6.f){ const float y=yaw(); Vec3 at=p_, n{}; float d=0; for(int k=0;k<3&&land&&!land(at.x,at.z,n,d);k++) at=at+n*(d+3.f); place({at.x,std::max(0.f,wheel[0].ground),at.z},y); }        // upside down or fallen: back on its wheels
  collide(); }
void CarSim::hit(Vec3 pt,Vec3 n,float depth){
  p_=p_+n*depth; const Vec3 r{pt.x-p_.x,0,pt.z-p_.z}; auto cr=[&](Vec3 a){ return r.z*a.x-r.x*a.z; }; const float Iy=2350.f, m=spec.mass;
  const Vec3 pv{v_.x+w_.y*r.z,0,v_.z-w_.y*r.x}; const float vn=dot(pv,n); if(vn>=0.f) return; impact_=std::max(impact_,-vn);
  const float rn=cr(n), jn=-(1.f+(vn<-2.f?.18f:0.f))*vn/(1.f/m+rn*rn/Iy); const Vec3 t{-n.z,0,n.x}; const float rt=cr(t); const float jt=cl(-dot(pv,t)/(1.f/m+rt*rt/Iy),-.22f*jn,.22f*jn); const Vec3 J=n*jn+t*jt;
  v_.x+=J.x/m; v_.z+=J.z/m; w_.y+=cr(J)/Iy; }
void CarSim::collide(){
  const Vec3 f=forward(); const float fl=std::max(.2f,std::hypot(f.x,f.z)); const Vec3 a{f.x/fl,0,f.z/fl}, b{-a.z,0,a.x}; const float hl=spec.halfL, hw=spec.halfW, y=p_.y-spec.com;
  auto corner=[&](int i){ return p_+a*((i&1)?hl:-hl)+b*((i&2)?hw:-hw); };
  for(int i=0;i<4;i++){ const Vec3 c=corner(i); Vec3 n{}; float d=0; if(land&&!land(c.x,c.z,n,d)) hit(c,n,d); }
  auto post=[&](float ox,float oz,float r){ const Vec3 d{ox-p_.x,0,oz-p_.z}; const float u=dot(d,a), w=dot(d,b), cu=cl(u,-hl,hl), cw=cl(w,-hw,hw); const Vec3 e=a*(u-cu)+b*(w-cw); const float l=length(e); if(l>=r) return;
    if(l>1e-4f) hit(p_+a*cu+b*cw,e*(-1.f/l),r-l); else { const float pu=hl-std::fabs(u), pw=hw-std::fabs(w); const Vec3 n=pu<pw?a*(u>0?-1.f:1.f):b*(w>0?-1.f:1.f); hit({ox,p_.y,oz},n,std::min(pu,pw)+r); } };
  for(const Vec3& o:nearPosts) if(o.y>0.f&&std::fabs(o.x-p_.x)<4.f&&std::fabs(o.z-p_.z)<4.f) post(o.x,o.z,o.y);
  auto wall=[&](const Box& o){ if(o.y1<y+.32f||o.y0>y+1.2f) return; const float cx=(o.x0+o.x1)*.5f, cz=(o.z0+o.z1)*.5f, ex=(o.x1-o.x0)*.5f, ez=(o.z1-o.z0)*.5f; const Vec3 d{p_.x-cx,0,p_.z-cz};
    float best=1e9f; Vec3 n{}; bool apart=false; const Vec3 ax[4]={{1,0,0},{0,0,1},a,b};
    for(int i=0;i<4&&!apart;i++){ const Vec3 u=ax[i]; const float ra=hl*std::fabs(dot(a,u))+hw*std::fabs(dot(b,u)), rb=ex*std::fabs(u.x)+ez*std::fabs(u.z), s=dot(d,u), pen=ra+rb-std::fabs(s); if(pen<=0.f) apart=true; else if(pen<best){ best=pen; n=s<0?u*-1.f:u; } }
    if(apart) return;
    Vec3 pt{}; int cnt=0; for(int i=0;i<4;i++){ const Vec3 c=corner(i); if(c.x>o.x0-.02f&&c.x<o.x1+.02f&&c.z>o.z0-.02f&&c.z<o.z1+.02f){ pt=pt+c; cnt++; } }
    for(int i=0;i<4;i++){ const Vec3 c{(i&1)?o.x1:o.x0,p_.y,(i&2)?o.z1:o.z0}, r=c-p_; if(std::fabs(dot(r,a))<hl+.02f&&std::fabs(dot(r,b))<hw+.02f){ pt=pt+c; cnt++; } }
    hit(cnt?pt*(1.f/cnt):p_-n*hw,n,best); };
  for(const Box& o:nearBoxes) wall(o);
  for(uint16_t id:grid_[cell(p_.x)*kN+cell(p_.z)]){
    if(id&0x8000u){ const Post& o=posts_[id&0x7fffu]; if(o.y1>=y+.3f) post(o.x,o.z,o.r); continue; }
    wall(boxes_[id]); } }
}
