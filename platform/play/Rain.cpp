#include "Rain.h"
#include "City2.h"
#include "assets/Image.h"
#include "audio/AudioClip.h"
#include "audio/AudioMixer.h"
#include "editor/Editor.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iterator>
namespace nx::play {
std::shared_ptr<const audio::AudioClip> loadClip(const std::string& f);       // Places.cpp
namespace { float h1(uint32_t n){ n=(n<<13)^n; n=n*(n*n*15731u+789221u)+1376312589u; return (float)(n&0xFFFFFFu)/16777216.f; } float fr(float a){ return a-std::floor(a); } float cl(float v){ return std::max(0.f,std::min(1.f,v)); } float to(float a,float b,float dt,float tau){ return a+(b-a)*(1.f-std::exp(-dt/tau)); }
Image blank(uint32_t w,uint32_t h){ Image i; i.width=w; i.height=h; i.pixels.assign((size_t)w*h*4,255); for(size_t k=3;k<i.pixels.size();k+=4) i.pixels[k]=0; return i; } }
void Rain::create(Renderer& r,editor::Editor& e,City2& c,const std::string& assets){
  r_=&r; ed_=&e; city_=&c; const TextureId n=r.textures().load(assets+"/models/park/nubes.png",TextureUsage::Data); r.setCloudTexture(n); r.textures().release(n);
  { Image i=blank(8,64); for(int y=0;y<64;y++) for(int x=0;x<8;x++){ const float u=std::fabs(((float)x+.5f)/8*2-1), v=((float)y+.5f)/64; i.pixels[(size_t)(y*8+x)*4+3]=(uint8_t)(255*std::pow(1-u,1.4f)*std::pow(std::sin(kPi*v),.7f)*(.45f+.55f*v)); } streak_=r.textures().create("lluvia/gota",i,TextureUsage::BaseColor); }
  { Image i=blank(256,64);                                                                          // a drop that bursts: four pictures side by side
    for(int f=0;f<4;f++){ const float a=((float)f+.6f)/4.6f; for(int y=0;y<64;y++) for(int x=0;x<64;x++){ const float u=((float)x+.5f)/32-1, v=1-((float)y+.5f)/32; float o=0; { const float q=std::hypot(u,(v+.72f)*2.6f), w=(q-(.18f+.62f*a))/.075f; o=std::max(o,std::exp(-w*w)*(1-a)*.8f); } for(int k=0;k<9;k++){ const float g=.35f+2.44f*(float)k/8, sp=.75f+.5f*h1((uint32_t)k*31u+7u), px=std::cos(g)*sp*a*1.05f, py=-.72f+std::sin(g)*sp*a*2.1f-2.0f*a*a, d=std::hypot(u-px,v-py)/(.062f*(1-.5f*a)); o=std::max(o,std::exp(-d*d)*(1-a*a)); } i.pixels[(size_t)(y*256+f*64+x)*4+3]=(uint8_t)(255*cl(o)); } } splash_=r.textures().create("lluvia/salpicadura",i,TextureUsage::BaseColor); }
  { Image i=blank(128,256); std::vector<float> A(128*256,0.f); for(uint32_t k=0;k<150;k++){ const float x=h1(k*5u+1u)*128, y=h1(k*5u+2u)*256, len=22+38*h1(k*5u+3u), a=.25f+.6f*h1(k*5u+4u); for(int j=0;j<(int)len;j++){ const int Y=((int)y+j)&255; for(int d=0;d<2;d++) A[(size_t)Y*128+(size_t)(((int)x+d)&127)]+=a*std::sin(kPi*(float)j/len)*(d?.4f:1.f); } } for(int y=0;y<256;y++) for(int x=0;x<128;x++){ const float u=std::fabs(((float)x+.5f)/64-1), v=std::fabs(((float)y+.5f)/128-1); i.pixels[(size_t)(y*128+x)*4+3]=(uint8_t)(255*cl(A[(size_t)y*128+(size_t)x])*cl((1-u)*3)*cl((1-v)*3)); } sheet_=r.textures().create("lluvia/cortina",i,TextureUsage::BaseColor); }
  clip_[0]=loadClip(assets+"/audio/park/lluvia.wav"); clip_[1]=loadClip(assets+"/audio/park/lluvia_techo.wav"); next(Sky::Clear,0.f); left_=75.f; }
void Rain::next(Sky k,float blend){ now_=k; auto& E=ed_->environmentSystem(); E.setWeather(k==Sky::Clear?WeatherKind::Clear:k==Sky::Cloudy?WeatherKind::Cloudy:k==Sky::Rain?WeatherKind::Rain:WeatherKind::Storm,blend); }
void Rain::choose(Sky k){ want_=k; if(k==Sky::Auto) left_=std::min(left_,40.f); else if(k!=now_) next(k,7.f); }
const char* Rain::name()const{ static const char* n[]={"auto","despejado","nublado","lluvia","tormenta"}; return n[(int)now_]; }
// What is above a square metre, and the ground below: looked up once, the city does not move.
const Rain::Cell& Rain::cell(float x,float z){
  const int i=(int)std::floor(x), j=(int)std::floor(z); const uint64_t k=((uint64_t)(uint32_t)i<<32)|(uint32_t)j; auto it=cells_.find(k); if(it!=cells_.end()) return it->second; static const Cell open; if(budget_<=0){ static Cell unknown{1e9f,0}; (void)open; return unknown; } budget_--; if(cells_.size()>60000) cells_.clear();
  Cell c; const float X=(float)i+.5f, Z=(float)j+.5f; float y=0; c.roof=city_->roof(X,Z); if(c.roof<0){ if(ray&&ray({X,90.f,Z},95.f,y)){ if(y>2.3f&&x<1200.f){ c.roof=y; c.floor=y; } else c.floor=y; } } else c.floor=x>1200.f?.14f:0.f; return cells_[k]=c; }
void Rain::update(float dt,Vec3 at,bool indoors,bool driving,bool night){
  if(!r_) return; t_+=dt; at_=at; indoors_=indoors; driving_=driving; (void)night; auto rnd=[&](float a,float b){ seed_^=seed_<<13; seed_^=seed_>>17; seed_^=seed_<<5; return a+(b-a)*(float)(seed_&0xFFFF)/65536.f; };
  if(want_==Sky::Auto&&(left_-=dt)<=0){ const Sky was=now_; const float q=rnd(0,1); const Sky k=was==Sky::Clear?Sky::Cloudy:was==Sky::Cloudy?(q<.62f?Sky::Rain:q<.74f?Sky::Storm:Sky::Clear):q<.45f?Sky::Cloudy:Sky::Clear; next(k,k==Sky::Clear?26.f:16.f); left_=k==Sky::Clear?rnd(150,280):k==Sky::Cloudy?rnd(50,110):rnd(80,170); }
  const auto& W=ed_->environmentSystem().current(); rain_=to(rain_,cl((W.rain-.12f)/1.1f),dt,1.2f); cloud_=W.cloud; wet_=rain_>.05f?std::min(1.f,wet_+dt*(.03f+.09f*rain_)):std::max(0.f,wet_-dt*.013f); budget_=220; const bool roof=indoors||(rain_>.02f&&roofed(at+Vec3{0,1.f,0})); cover_=to(cover_,roof?1.f:0.f,dt,.35f); sound(dt,indoors); }
void Rain::sound(float dt,bool indoors){
  audio::AudioMixer& M=ed_->audioSystem().mixer(); const float a=std::sqrt(rain_), want[2]={a*.34f*(1.f-.80f*cover_*(indoors?1.f:.45f)),a*.30f*cover_*(indoors?1.f:.5f)+(driving_?a*.20f:0.f)};
  for(int k=0;k<2;k++){ if(!clip_[k]) continue; vol_[k]=to(vol_[k],want[k],dt,.5f); if(vol_[k]<.004f){ if(voice_[k]){ M.stop(voice_[k]); voice_[k]=0; } continue; } audio::VoiceParams p; p.spatial=false; p.loop=true; p.volume=vol_[k]; p.priority=6; if(!voice_[k]||!M.isActive(voice_[k])) voice_[k]=M.play(clip_[k],p); else M.setParams(voice_[k],p); } }
void Rain::look(const Camera& c,float dt,bool night){
  if(!r_) return; const auto& env0=ed_->environmentSystem().current(); RenderSettings& s=r_->settings; s.sky.cloudCoverage=std::max(.36f,s.sky.cloudCoverage); s.weather.wet=wet_; s.weather.rain=rain_; const bool out=!indoors_&&cover_<.5f; lens_=to(lens_,out&&rain_>.1f?rain_:0.f,dt,out?2.5f:.8f); s.weather.lens=lens_<.02f?0.f:lens_*(driving_?.6f:1.f);
  s.fog.density*=1.f-.35f*rain_; s.sky.cloudDarkness*=1.f-.35f*rain_; s.sky.ambientIntensity*=1.f+(night?.30f:.55f)*rain_*(.5f+.5f*env0.dark); if(rain_<.03f||indoors_) return; const Vec3 E=c.position, f=c.forward(); const auto& env=ed_->environmentSystem(); const float wd=env.windDirection()*kPi/180.f, ws=std::min(3.f,env.windStrength())*.9f; const Vec3 w{std::cos(wd)*ws,0,std::sin(wd)*ws}; const Vec3 sky=(r_->skyState().horizon*.55f+r_->skyState().zenith*.45f); const float flash=env.flash();
  const Vec3 base=night?(at_.x>1000.f?Vec3{.60f,.58f,.86f}:Vec3{.30f,.33f,.42f}):sky*.75f+Vec3{.22f,.24f,.27f}; const Vec3 col=base+Vec3{1,1,1.1f}*(flash*1.2f); auto emit=[&](Vec3 p,float size,float a,float rot,float frame,float len,float p1){ ParticleInstanceGPU g{}; g.pos[0]=p.x; g.pos[1]=p.y; g.pos[2]=p.z; g.size=size; g.color[0]=col.x; g.color[1]=col.y; g.color[2]=col.z; g.color[3]=a; g.rotation=rot; g.frame=frame; g.pad0=len; g.pad1=p1; v_.push_back(g); };
  const Vec3 mid=E+Vec3{f.x,0,f.z}*6.f; const float R=11.f, H=11.f; auto wrap=[](float v,float c2,float r){ return c2-r+(v-c2+r)-2*r*std::floor((v-c2+r)/(2*r)); };
  // far away: a few veils of rain
  v_.clear(); { const int n=(int)(10+20*rain_); for(int i=0;i<n;i++){ const uint32_t k=(uint32_t)i*13u+900u; const float a=((float)i+h1(k))/(float)n*2*kPi, d=15.f+22.f*h1(k+1); Vec3 p=E+Vec3{std::sin(a)*d,0,std::cos(a)*d}; if((p.x-E.x)*f.x+(p.z-E.z)*f.z<d*.2f) continue; p.y=E.y-1.f+9.f*(1.f-2.f*fr(t_*.95f*(.8f+.4f*h1(k+2))+h1(k+3)))*.5f+1.5f; const float e=fr(t_*.95f*(.8f+.4f*h1(k+2))+h1(k+3)); if(roofed(p+Vec3{0,-1.f,0})) continue; emit(p,6.5f,.20f*rain_*std::sin(kPi*e),w.x*.09f,0,9.f,w.z*.09f); } r_->submitParticles(v_.data(),(uint32_t)v_.size(),sheet_,false,1,1); }
  // the drops one can follow
  v_.clear(); { const int n=(int)((420+1250*rain_)*share); for(int i=0;i<n;i++){ const uint32_t k=(uint32_t)i*7u; const float sp=10.5f+4.5f*h1(k+1); Vec3 p; p.y=wrap(h1(k+2)*2*H-t_*sp,E.y+2.5f,H*.62f); p.x=wrap(h1(k+3)*2*R+w.x*(t_+p.y*-.09f),mid.x,R); p.z=wrap(h1(k+4)*2*R+w.z*(t_+p.y*-.09f),mid.z,R); const Vec3 d=p-E; const float q=length(d); if(q<.55f||d.x*f.x+d.y*f.y+d.z*f.z<0) continue; if(p.y<0||roofed(p)) continue; const float edge=cl((R+5.f-q)/5.f); emit(p,std::max(.0055f+.0045f*h1(k+5),q*.0013f),(.16f+.34f*h1(k+6))*edge*cl((q-.5f)*1.6f),w.x/sp,0,.34f+.42f*h1(k+5),w.z/sp); } r_->submitParticles(v_.data(),(uint32_t)v_.size(),streak_,false,1,1); }
  // where they land
  v_.clear(); { const int n=(int)(60+240*rain_); for(int i=0;i<n;i++){ const uint32_t k=(uint32_t)i*11u+5000u; const float T=.34f+.10f*h1(k), u=t_/T+h1(k+1), a=fr(u); const uint32_t g=(uint32_t)((int64_t)std::floor(u)&0xFFFFF); const Vec3 m=at_+Vec3{f.x,0,f.z}*4.f; const float r=9.5f; Vec3 p{m.x+(h1(k*3u+g*17u)*2-1)*r,0,m.z+(h1(k*5u+g*29u)*2-1)*r}; const Cell& q=cell(p.x,p.z); if(q.roof>at_.y+1.f) continue; p.y=q.floor; if(std::fabs(p.y-at_.y)>2.5f) continue; const float size=.13f+.12f*h1(k+g); emit(p+Vec3{0,size*.36f,0},size,(night?.40f:.50f)*(.5f+.5f*rain_),0,std::min(3.f,std::floor(a*4)),0,0); } r_->submitParticles(v_.data(),(uint32_t)v_.size(),splash_,false,4,1); } }
}
