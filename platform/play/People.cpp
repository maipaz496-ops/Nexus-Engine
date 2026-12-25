#include "People.h"
#include "Bits.h"
#include "City2.h"
#include "Garage.h"
#include "Places.h"
#include "core/Json.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iterator>
namespace nx::play {
namespace {
enum { Head=13, Neck=12, EyeL=22, EyeR=23, LidL=24, FoldL=26 };                                   // order of the joints in gente.bin
float wrap(float a){ while(a>kPi) a-=2*kPi; while(a<-kPi) a+=2*kPi; return a; }
float ease(float t){ t=std::max(0.f,std::min(1.f,t)); return t*t*(3-2*t); }
float toward(float a,float b,float dt,float tau){ return a+(b-a)*(1.f-std::exp(-dt/tau)); }
uint32_t mix(uint64_t k){ k^=k>>31; k*=0x7fb5d329728ea185ull; k^=k>>27; k*=0x81dadef4bc2dd44dull; return (uint32_t)(k^(k>>33)); }
std::shared_ptr<Json> read(const std::string& f){ std::ifstream in(f,std::ios::binary); const std::string t((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); auto j=std::make_shared<Json>(); std::string e; if(t.empty()||!Json::parse(t,*j,&e)) j.reset(); return j; }
struct M34 { float m[12]; };                                                                       // rows
void about(M34& o,const M34& p,Vec3 pivot,const float R[9]){                                       // p = where the joint has gone; R turns (model axes) about that place: o = T(c) R T(-c) o
  const Vec3 c{p.m[0]*pivot.x+p.m[1]*pivot.y+p.m[2]*pivot.z+p.m[3],p.m[4]*pivot.x+p.m[5]*pivot.y+p.m[6]*pivot.z+p.m[7],p.m[8]*pivot.x+p.m[9]*pivot.y+p.m[10]*pivot.z+p.m[11]}; const float cc[3]={c.x,c.y,c.z}; M34 q=o;
  for(int r=0;r<3;r++) for(int k=0;k<4;k++){ float v=0; for(int j=0;j<3;j++) v+=R[r*3+j]*(q.m[j*4+k]-(k==3?cc[j]:0.f)); o.m[r*4+k]=v+(k==3?cc[r]:0.f); } }
void axisR(Vec3 a,float w,float R[9]){ const float c=std::cos(w), s=std::sin(w), t=1-c; const float v[9]={t*a.x*a.x+c,t*a.x*a.y-s*a.z,t*a.x*a.z+s*a.y,t*a.x*a.y+s*a.z,t*a.y*a.y+c,t*a.y*a.z-s*a.x,t*a.x*a.z-s*a.y,t*a.y*a.z+s*a.x,t*a.z*a.z+c}; std::memcpy(R,v,sizeof v); }
void yawPitch(float y,float p,float R[9]){ float A[9],B[9]; axisR({0,1,0},y,A); axisR({1,0,0},p,B); for(int r=0;r<3;r++) for(int c=0;c<3;c++) R[r*3+c]=A[r*3]*B[c]+A[r*3+1]*B[3+c]+A[r*3+2]*B[6+c]; }
}
float People::rnd(float a,float b){ seed_^=seed_<<13; seed_^=seed_>>17; seed_^=seed_<<5; return a+(b-a)*(float)(seed_&0xFFFFFF)/16777216.f; }
const std::string& People::pick(const Json& l){ static const std::string none; return l.size()?l.at((size_t)rnd(0.f,(float)l.size()-.001f)).asString():none; }
int People::clip(const char* n)const{ for(size_t i=0;i<clips_.size();i++) if(clips_[i].name==n) return (int)i; return 0; }
void People::create(Renderer& r,Scene& s,City2& c,Places& p,Bits& b,const std::string& assets){
  r_=&r; s_=&s; city_=&c; places_=&p; bits_=&b; if(!r.gpuSkinningAvailable()) return; const std::string dir=assets+"/models/park/"; plan_=read(dir+"gente.json"); words_=read(dir+"dialogos.json"); if(!plan_||!words_) return;
  { std::ifstream in(dir+"gente.bin",std::ios::binary); blob_.assign((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); } if(blob_.size()<16||std::memcmp(blob_.data(),"GEN2",4)) return;
  const char *q=blob_.data()+4, *end=blob_.data()+blob_.size(); bool bad=false; auto take=[&](void* to,size_t n){ if(bad||(size_t)(end-q)<n){ bad=true; std::memset(to,0,n); return; } std::memcpy(to,q,n); q+=n; };
  uint32_t n[3]; take(n,12); joints_=(int)n[0]; if(joints_!=28||n[1]>64||n[2]>256) return; pivot_.resize(28); axis_.resize(28); for(Vec3& v:pivot_) take(&v.x,12); for(Vec3& v:axis_) take(&v.x,12);
  for(uint32_t i=0;i<n[1]&&!bad;i++){ char nm[17]{}; Clip k; uint32_t f=0; take(nm,16); take(&f,4); take(&k.len,4); take(&k.speed,4); k.name=nm; k.frames=(int)f; const size_t bytes=(size_t)f*28*48; if(!f||(size_t)(end-q)<bytes){ bad=true; break; } k.data=(const float*)q; q+=bytes; clips_.push_back(k); }
  MaterialLibrary& M=r.materials(); auto material=[&](const std::string& name,const std::string& file,float rough){ const MaterialHandle h=M.createMaterial("gente_"+name,BlendMode::Opaque,true,kSwitchCharacter); const TextureId t=r.textures().load(dir+file,TextureUsage::BaseColor); M.setTexture(h,TextureSlot::BaseColor,t); M.setScalar(h,"Roughness",rough); M.setScalar(h,"Specular",.35f); return h; };
#pragma pack(push,1)
  struct V { float p[3],n[3],u[2]; uint8_t j[4],w[4]; };
#pragma pack(pop)
  for(uint32_t i=0;i<n[2]&&!bad;i++){ char nm[17]{}; uint32_t h[2], c2[2]; take(nm,16); take(h,8); take(c2,8); if(bad||(size_t)(end-q)<(size_t)c2[0]*sizeof(V)+(size_t)c2[1]*2) break; MeshData d; d.vertices.resize(c2[0]); d.skin.resize(c2[0]); d.indices.resize(c2[1]); bool sane=true;
    for(uint32_t k=0;k<c2[0];k++){ V v; std::memcpy(&v,q+k*sizeof(V),sizeof(V)); Vertex& o=d.vertices[k]; o.px=v.p[0]; o.py=v.p[1]; o.pz=v.p[2]; o.nx=v.n[0]; o.ny=v.n[1]; o.nz=v.n[2]; o.u=v.u[0]; o.v=v.u[1]; for(int a=0;a<4;a++){ sane=sane&&v.j[a]<28; d.skin[k].joints[a]=v.j[a]; d.skin[k].weights[a]=v.w[a]/255.f; } } q+=(size_t)c2[0]*sizeof(V);
    for(uint32_t k=0;k<c2[1];k++){ uint16_t v; std::memcpy(&v,q+k*2,2); sane=sane&&v<c2[0]; d.indices[k]=v; } q+=(size_t)c2[1]*2; if(!sane) return; d.computeBounds(); const std::string id=nm;
    if(h[0]==1){ objects_.push_back(r.uploadMesh(d)); continue; } if(h[1]==0){ Body o; o.id=id; o.mat=material(id,"gente_"+id+".jpg",.86f); o.man=id=="bruno"||id=="teo"||id=="kenji"||id=="don"||id=="lio"; bodies_.push_back(o); } if(!bodies_.empty()&&h[1]<3){ bodies_.back().lod[h[1]]=r.uploadMesh(d); if(h[1]==2) bodies_.back().shadow=r.createShadowProxy(d); } }
  if(bad||bodies_.size()<10||objects_.size()<5||clips_.size()<14) return; objMat_=material("objetos","gente_objetos.png",.5f);
  for(const Json& v:(*plan_)["nodes"].items()) nodes_.push_back({v.at(0).asFloat(),v.at(2).asFloat(),v.at(1).asFloat()}); edges_.resize(nodes_.size()); for(const Json& e:(*plan_)["edges"].items()){ const int a=e.at(0).asInt(), b2=e.at(1).asInt(); const bool x=e.at(2).asInt()!=0; if(a<0||b2<0||a>=(int)nodes_.size()||b2>=(int)nodes_.size()) return; edges_[(size_t)a].push_back({b2,x}); edges_[(size_t)b2].push_back({a,x}); }
  for(uint32_t& k:skin_){ k=r.createSkin(28); if(k==kNoSkin) return; r.setSkinBounds(k,AABB{Vec3{-.9f,-.1f,-.9f},Vec3{.9f,2.3f,.9f}}); } ok_=true; }
People::Actor* People::find(uint64_t k){ if(k) for(Actor& a:pool_) if(a.on&&a.w.key==k) return &a; return nullptr; }
void People::play(Actor& a,int c){ if(a.clip==c) return; a.from=a.clip; a.t1=a.t; a.clip=c; a.mix=0; const Clip &o=clips_[(size_t)a.from], &n=clips_[(size_t)c]; a.t=o.speed>0&&n.speed>0?a.t/o.len*n.len:rnd(0,n.len); if(n.name=="saluda") a.t=0; }
void People::hold(Actor& a,int obj){ if(a.held==obj) return; const uint32_t k=skin_[(size_t)(&a-pool_.data())]; r_->removeDrawablesFor(a.e); a.held=obj; const Body& b=bodies_[(size_t)a.body]; Drawable d; d.mesh=b.lod[2]; d.entity=a.e; d.material=b.mat; d.skin=k; d.shadowProxy=b.shadow; r_->add(d); if(obj>=0){ d.mesh=objects_[(size_t)obj]; d.material=objMat_; d.castShadows=obj<4; d.shadowProxy=kNoSkin; r_->add(d); } }
void People::spawn(const Want& w){
  Actor* f=nullptr; for(Actor& a:pool_) if(!a.on){ f=&a; break; } if(!f) return; Actor& a=*f; const uint32_t h=mix(w.key); a=Actor{}; a.on=true; a.w=w; int body=w.body;
  if(body<0){ static const char* none[2]={"kenji","irina"}; int best=-1, bestN=99; for(int k=0;k<10;k++){ const int c=(int)((h+(uint32_t)k*7u)%10u); if(bodies_[(size_t)c].id==none[0]||bodies_[(size_t)c].id==none[1]) continue; int used=0; for(const Actor& o:pool_) if(o.on&&&o!=&a&&o.body==c) used++; if(used<bestN){ bestN=used; best=c; } } body=std::max(0,best); }
  a.body=body; a.scale=(bodies_[(size_t)body].man?1.055f:.985f)+.04f*(float)((h>>9)&255)/255.f; a.at=w.at; a.yaw=w.yaw; a.clip=a.from=w.clip; a.t=rnd(0,clips_[(size_t)w.clip].len); a.pace=.86f+.26f*(float)((h>>17)&255)/255.f; a.gaze=(int)((h>>5)%10u); a.gaze=a.gaze<4?0:a.gaze<8?1:2; a.wait=rnd(.5f,4.f); a.wet=rnd(.5f,5.f);
  a.e=s_->create("persona"); Node& n=s_->get(a.e); n.position=a.at; n.scale={a.scale,a.scale,a.scale}; a.held=-2; hold(a,w.role==0&&clips_[(size_t)w.clip].name=="celular"?4:-1); pose(a,0); }
void People::leave(Actor& a){ if(!a.on) return; if(talk_.on&&talk_.key==a.w.key) talk_=Talk{}; s_->destroy(a.e); r_->removeDeadDrawables(*s_); a.on=false; }
// Everybody who has a place near the player and belongs there: staff, customers, neighbours.
void People::residents(std::vector<Want>& out,const Around& q){
  auto body=[&](const std::string& n){ for(size_t i=0;i<bodies_.size();i++) if(bodies_[i].id==n) return (int)i; return -1; }; const int idle=clip("quieto"), work=clip("trabaja"), phone=clip("celular"), arms=clip("cruzado");
  auto add=[&](uint64_t box,int i,Vec3 at,float yaw,int role,int bd,int cl,uint64_t mate){ Want w; w.key=(box<<8)|(uint64_t)(i+1); w.at=at; w.yaw=yaw; w.role=role; w.body=bd; w.clip=cl; w.mate=mate?(box<<8)|mate:0; w.d=length(at-q.at); if(std::fabs(at.y-q.at.y)<3.2f) out.push_back(w); };
  auto group=[&](uint64_t box,const Json& list,float chance,auto place){ for(size_t i=0;i<list.size();i++){ const Json& s=list.at(i); const bool two=s.at(3).asInt()==1&&i+1<list.size(); const uint32_t h=mix(box*31u+i); if((h&1023)<(uint32_t)(chance*1024)){ for(int k=0;k<(two?2:1);k++){ const Json& v=list.at(i+(size_t)k); Vec3 at; float yaw; place(v.at(0).asFloat(),v.at(1).asFloat(),v.at(2).asFloat(),at,yaw); add(box,(int)i+k+1,at,yaw,two?3:0,-1,two?idle:(h>>12)%3==0?arms:(h>>12)%3==1?phone:idle,two?(uint64_t)(i+(size_t)(k?0:1)+2):0); } } if(two) i++; } };
  std::vector<City2::Open> shops; city_->open(shops); for(const auto& s:shops){ const std::string& n=city_->shopName(s.kind); const Json& J=(*plan_)["shops"][n]; if(!J.isObject()) continue; const uint64_t box=(1ull<<40)|(uint64_t)s.id; const float ty=kPi*.5f*(float)s.turn; auto place=[&](float x,float z,float yaw,Vec3& at,float& w){ const Vec3 v=Quat::fromAxisAngle({0,1,0},ty).rotate({x,0,z}); at=s.at+v; w=yaw+ty; };
    Vec3 at; float yaw; const Json& e=J["e"]; place(e.at(0).asFloat(),e.at(1).asFloat(),e.at(2).asFloat(),at,yaw); add(box,0,at,yaw,1,body(e.at(3).asString()),e.at(4).asString()=="trabaja"?work:idle,0); if(!out.empty()&&out.back().key==((box<<8)|1)) out.back().shop=s.kind; group(box,J["c"].at(mix(box)&3),q.rain>.3f?.95f:.75f,place); }
  Places::Hall hall; if(places_->hall(hall)){ const Json& J=(*plan_)["storeys"][std::string(1,hall.kind)]; if(J.isArray()&&J.size()){ const uint64_t box=(2ull<<40)|(uint64_t)(hall.place*64+hall.level); const Quat r=Quat::fromAxisAngle({0,1,0},hall.yaw); group(box,J.at(mix(box)%J.size()),.72f,[&](float x,float z,float yaw,Vec3& at,float& w){ const Vec3 v=r.rotate({x,0,z}); at=hall.at+v; w=yaw+hall.yaw; }); } }
  if(q.at.x<420.f&&q.at.y<3.5f){ int n=0; for(const Json& R:(*plan_)["rooms"].items()){ const uint64_t box=(3ull<<40)|(uint64_t)n++; const Json& b=R["r"]; const float dx=std::max(0.f,std::max(b.at(0).asFloat()-q.at.x,q.at.x-b.at(1).asFloat())), dz=std::max(0.f,std::max(b.at(2).asFloat()-q.at.z,q.at.z-b.at(3).asFloat())); if(std::hypot(dx,dz)>28.f) continue; auto place=[&](float x,float z,float yaw,Vec3& at,float& w){ at={x,.2f,z}; if(ground) at.y=ground(at); w=yaw; };
      int k=60; for(const Json& e:R["e"].items()){ Vec3 at; float yaw; place(e.at(0).asFloat(),e.at(1).asFloat(),e.at(2).asFloat(),at,yaw); add(box,k++,at,yaw,1,-1,idle,0); } group(box,R["c"],.8f,place); } } }
// Passers-by come and go where the player does not look: 28 to 62 m away.
void People::crowd(const Around& q){
  int n=0; for(Actor& a:pool_) if(a.on&&a.w.role==2){ const float d=std::hypot(a.at.x-q.at.x,a.at.z-q.at.z); if(d>78.f||std::fabs(q.at.y-a.at.y)>9.f) leave(a); else n++; }
  int free=0; for(Actor& a:pool_) free+=!a.on; const int want=q.at.y>6.f?0:std::min(walkers,q.rain>.4f?8:q.night?10:11); if(n>=want||free<=2) return;
  const float f=std::hypot(q.look.x,q.look.z)+1e-4f; std::vector<std::pair<int,int>> pick; for(size_t i=0;i<nodes_.size();i++){ const float dx=nodes_[i].x-q.at.x, dz=nodes_[i].z-q.at.z; if(std::fabs(dx)>125.f||std::fabs(dz)>125.f) continue; for(const Edge& e:edges_[i]) if(!e.cross) pick.push_back({(int)i,e.to}); } if(pick.empty()) return;
  for(int t=0;t<14;t++){ const auto [i,j]=pick[(size_t)rnd(0,(float)pick.size()-.01f)]; const Vec3 A=nodes_[(size_t)i], B=nodes_[(size_t)j]; const float u=rnd(.08f,.9f); Vec3 p=A+(B-A)*u; const float dx=p.x-q.at.x, dz=p.z-q.at.z, d=std::hypot(dx,dz); const float front=(dx*q.look.x+dz*q.look.z)/(f*d+1e-4f); if(d>62.f||d<(front>.35f?40.f:20.f)) continue; bool near=false; for(const Actor& o:pool_) if(o.on&&length(o.at-p)<5.f) near=true; if(near) continue;
    Want w; w.key=(4ull<<40)|++born_; w.at=p; w.yaw=std::atan2(B.x-A.x,B.z-A.z); w.role=2; w.clip=clip("camina"); w.d=d; spawn(w); if(Actor* a=find(w.key)){ a->a=i; a->b=j; a->lane=rnd(.1f,1.0f); const Vec3 r=normalize(Vec3{-(B.z-A.z),0,B.x-A.x}); a->at=p+r*a->lane; if(a->gaze==2&&rnd()<.6f){ hold(*a,4); } play(*a,clip(a->held==4?"camina_cel":bodies_[(size_t)a->body].man?"camina_h":"camina")); a->mix=1; a->wet=q.rain>.2f?0.f:a->wet; } break; } }
void People::walk(Actor& a,float dt,const Around& q0){
  Around q=q0; if(q.rain>0.f&&city_->sheltered(a.at)) q.rain=0.f;                  // nobody keeps the umbrella up in the showroom
  const bool man=bodies_[(size_t)a.body].man, talking=talk_.on&&talk_.key==a.w.key; const float inPlay=std::hypot(q.at.x-a.at.x,q.at.z-a.at.z);
  if(q.rain>.25f){ a.wet-=dt; if(a.wet<0&&a.held!=0&&a.held!=1&&a.held!=2&&a.held!=3){ const uint32_t h=mix(a.w.key*77u); if((h%10u)<7u){ hold(a,(int)(h>>8)%4); a.wet=1e6f; } else if(a.held==4) hold(a,-1); } } else if(a.held>=0&&a.held<4){ a.stuck+=0; a.wet=std::min(a.wet,6.f)-dt; if(a.wet<0){ hold(a,-1); a.wet=rnd(1.f,5.f); } }
  const bool umbrella=a.held>=0&&a.held<4, soaked=q.rain>.25f&&!umbrella&&a.wet<0; if(talking) return;
  Vec3 A=nodes_[(size_t)a.a], B=nodes_[(size_t)a.b]; Vec3 dir=B-A; dir.y=0; const float len=std::max(.1f,length(dir)); dir=dir*(1.f/len); const Vec3 right{-dir.z,0,dir.x}; float along=(a.at.x-A.x)*dir.x+(a.at.z-A.z)*dir.z; bool cross=false; for(const Edge& e:edges_[(size_t)a.a]) if(e.to==a.b) cross=e.cross;
  if(along>len-1.1f){ int back=a.a; a.a=a.b; const auto& E=edges_[(size_t)a.a]; std::vector<int> o; for(const Edge& e:E) if(e.to!=back) o.push_back(e.to); a.b=o.empty()?back:o[(size_t)rnd(0,(float)o.size()-.01f)]; A=nodes_[(size_t)a.a]; B=nodes_[(size_t)a.b]; dir=B-A; dir.y=0; dir=dir*(1.f/std::max(.1f,length(dir))); }
  // others on the way: pass on the free side; the player: slow down, look, go round
  float side=0, slow=1; auto avoid=[&](Vec3 p,float r){ const Vec3 d{p.x-a.at.x,0,p.z-a.at.z}; const float f=d.x*std::sin(a.yaw)+d.z*std::cos(a.yaw), s=-d.x*std::cos(a.yaw)+d.z*std::sin(a.yaw); if(f>-.2f&&f<r&&std::fabs(s)<.75f){ side+=(s>0?-1.f:1.f)*(1.f-std::fabs(s)/.75f)*(r-f)/r*1.6f; if(f<.75f) slow=std::min(slow,.25f); } };
  for(const Actor& o:pool_) if(o.on&&&o!=&a) avoid(o.at,1.8f); if(!q.driving) avoid(q.at,2.2f);
  if(q.driving){ const Vec3 d{a.at.x-q.car.x,0,a.at.z-q.car.z}; const float v=std::hypot(q.carV.x,q.carV.z), dist=std::hypot(d.x,d.z); if(v>2.f&&dist<4.f+v*.9f){ const Vec3 u=q.carV*(1.f/v); const float ahead=d.x*u.x+d.z*u.z, off=d.x*-u.z+d.z*u.x; if(ahead>-1.f&&std::fabs(off)<2.6f){ a.scare=1.1f; a.side=off>=0?1.f:-1.f; a.at=a.at+Vec3{-u.z,0,u.x}*(a.side*dt*3.4f); } } if(dist<1.7f&&dist>.01f) a.at=a.at+d*((1.7f-dist)/dist); }
  a.scare=std::max(0.f,a.scare-dt); const bool run=a.scare>0||soaked;
  const Vec3 r2{-dir.z,0,dir.x}; const Vec3 aim=nodes_[(size_t)a.b]+r2*a.lane; along=(a.at.x-A.x)*dir.x+(a.at.z-A.z)*dir.z; const Vec3 line=A+dir*along+r2*a.lane; Vec3 to=dir*2.2f+(line-a.at)*.8f; (void)aim; to.y=0; const float want=std::atan2(to.x,to.z)-side*.55f; float dy=wrap(want-a.yaw); a.yaw=wrap(a.yaw+std::max(-3.2f*dt,std::min(3.2f*dt,dy)));
  const bool stop=!q.driving&&inPlay<.8f&&slow<1.f; if(stop) a.stuck+=dt; else a.stuck=std::max(0.f,a.stuck-dt*.5f); const float base=run?3.1f:1.42f*a.pace*(q.rain>.4f?1.12f:1.f), v=(stop&&a.stuck<1.4f?0.f:base*std::max(slow,a.stuck>1.4f?.6f:0.f)*(std::fabs(dy)>1.2f?.4f:1.f)); a.mood=toward(a.mood,v,dt,.18f);
  a.at.x+=std::sin(a.yaw)*a.mood*dt; a.at.z+=std::cos(a.yaw)*a.mood*dt; { float y=A.y; if(cross){ const float e=std::min(along,len-along); y*=1.f-ease((e-2.6f)/.5f); } a.at.y=toward(a.at.y,y,dt,.06f); }
  const int c=a.mood<.25f?clip(umbrella?"quieto_par":"quieto"):run?clip(soaked?"corre_lluvia":"corre"):clip(umbrella?"camina_par":a.held==4?"camina_cel":man?"camina_h":"camina"); play(a,c); const float cs=clips_[(size_t)a.clip].speed; a.rate=cs>0?std::max(.35f,a.mood/(cs*a.scale)):1.f; }
// Who looks at the player, and how: 0 openly, 1 with quick glances that break off when she looks back, 2 not at all.
void People::gaze(Actor& a,float dt,const Around& q){
  const Vec3 eye=a.at+Vec3{0,1.58f*a.scale,0}, d=(q.at+Vec3{0,1.5f,0})-eye; const float dist=std::hypot(d.x,d.z), yaw=wrap(std::atan2(d.x,d.z)-a.yaw), pitch=-std::atan2(d.y,std::max(.3f,dist)); const bool talking=talk_.on&&talk_.key==a.w.key; bool look=talking; float ty=0, tp=0, ey=0, ep=0;
  if(!talking&&!q.driving&&dist<8.f&&std::fabs(yaw)<1.9f){ const float seen=dist>.1f?-(d.x*q.look.x+d.z*q.look.z)/(dist*(std::hypot(q.look.x,q.look.z)+1e-4f)):0.f; const bool watched=seen>.955f;
    a.hold-=dt; if(a.gaze==0||a.w.role==1) look=dist<5.5f; else if(a.gaze==1){ if(a.looking&&watched&&a.glance>.35f){ a.looking=false; a.hold=rnd(1.8f,4.f); a.side=rnd()<.5f?-1.f:1.f; } else if(!a.looking&&a.hold<=0&&!watched){ a.looking=true; a.hold=rnd(.8f,2.f); a.glance=0; } else if(a.looking&&a.hold<=0){ a.looking=false; a.hold=rnd(1.5f,4.5f); a.side=rnd()<.5f?-1.f:1.f; } a.glance+=dt; look=a.looking; if(!look&&a.hold>0&&dist<5.f&&a.w.role!=2){ ty=a.side*.45f; tp=.10f; } } }
  if(!look&&a.w.mate){ if(const Actor* m=find(a.w.mate)){ const Vec3 v=m->at-a.at; ty=std::max(-.8f,std::min(.8f,wrap(std::atan2(v.x,v.z)-a.yaw))); } }
  if(look){ ty=std::max(-1.15f,std::min(1.15f,yaw)); tp=std::max(-.35f,std::min(.45f,pitch)); ey=std::max(-.42f,std::min(.42f,yaw-a.headYaw)); ep=std::max(-.25f,std::min(.25f,pitch-a.headPitch)); }
  const bool phone=a.held==4; if(phone&&!look){ ty=tp=0; ep=.18f; } a.headYaw=toward(a.headYaw,ty,dt,look?.16f:.28f); a.headPitch=toward(a.headPitch,look&&phone?tp-.30f:tp,dt,.2f); a.eyeYaw=toward(a.eyeYaw,ey,dt,.04f); a.eyePitch=toward(a.eyePitch,ep,dt,.04f);
  if(a.blink<0){ a.wait-=dt; if(a.wait<0) a.blink=0; } else { a.blink+=dt; if(a.blink>.20f){ a.blink=-1; a.wait=rnd(1.8f,5.5f); } } }
void People::pose(Actor& a,float dt){
  const Clip& c=clips_[(size_t)a.clip]; a.t+=dt*a.rate; a.t-=c.len*std::floor(a.t/c.len); const float f=a.t/c.len*(float)c.frames; const int i=std::min(c.frames-1,(int)f), j=(i+1)%c.frames; const float u=f-(float)i; std::array<M34,28> P; const float *A=c.data+(size_t)i*336, *B=c.data+(size_t)j*336; float* o=P[0].m; for(int k=0;k<336;k++) o[k]=A[k]+(B[k]-A[k])*u;
  if(a.mix<1.f){ a.mix=std::min(1.f,a.mix+dt/.28f); const Clip& p=clips_[(size_t)a.from]; a.t1+=dt; a.t1-=p.len*std::floor(a.t1/p.len); const float g=a.t1/p.len*(float)p.frames; const float* C=p.data+(size_t)std::min(p.frames-1,(int)g)*336; const float w=ease(a.mix); for(int k=0;k<336;k++) o[k]=C[k]+(o[k]-C[k])*w; }
  float R[9]; const auto below=[&](int j0,const float* r){ const M34 at=P[(size_t)j0]; const auto turn=[&](int k){ about(P[(size_t)k],at,pivot_[(size_t)j0],r); }; if(j0==Neck) turn(Neck); turn(Head); for(int k=EyeL;k<28;k++) turn(k); };
  // turns are given in the body's own axes; the pose hardly tilts them
  yawPitch(a.headYaw*.42f,a.headPitch*.35f,R); below(Neck,R); yawPitch(a.headYaw*.58f,a.headPitch*.65f,R); below(Head,R);
  const float shut=a.blink<0?0.f:a.blink<.07f?ease(a.blink/.07f):1.f-ease((a.blink-.07f)/.13f), down=std::max(0.f,a.eyePitch)*.8f*(1-shut), lid=std::min(1.f,shut+down);
  for(int k=0;k<2;k++){ yawPitch(a.eyeYaw+a.headYaw*0.f,a.eyePitch,R); const M34 e=P[(size_t)(EyeL+k)]; about(P[(size_t)(EyeL+k)],e,pivot_[(size_t)(EyeL+k)],R); if(lid>.01f){ const Vec3 x=axis_[(size_t)(LidL+k)]; const M34 l=P[(size_t)(LidL+k)]; const Vec3 w{l.m[0]*x.x+l.m[1]*x.y+l.m[2]*x.z,l.m[4]*x.x+l.m[5]*x.y+l.m[6]*x.z,l.m[8]*x.x+l.m[9]*x.y+l.m[10]*x.z}; axisR(normalize(w),lid*46.f*kPi/180.f,R); about(P[(size_t)(LidL+k)],l,pivot_[(size_t)(LidL+k)],R); const M34 g=P[(size_t)(FoldL+k)]; about(P[(size_t)(FoldL+k)],g,pivot_[(size_t)(FoldL+k)],R); } }
  std::array<Mat4,28> out; for(size_t k=0;k<28;k++) for(int r=0;r<3;r++) for(int q=0;q<4;q++) out[k].at(r,q)=P[k].m[r*4+q]; r_->setSkinPalette(skin_[(size_t)(&a-pool_.data())],out.data(),28); }
// ---- talking ----
const People::Actor* People::nearest()const{ if(!ok_||q_.driving) return nullptr; const Actor* best=nullptr; float bd=1e9f; for(const Actor& a:pool_) if(a.on){ const Vec3 d=a.at-q_.at; const float h=std::hypot(d.x,d.z); if(std::fabs(d.y)>1.3f||h>(a.w.role==1?2.75f:2.0f)||a.scare>0) continue; const float front=(d.x*q_.look.x+d.z*q_.look.z)/(h*(std::hypot(q_.look.x,q_.look.z)+1e-4f)+1e-4f), k=h-(a.w.role==1?.9f:0.f)-front*.7f; if(k<bd){ bd=k; best=&a; } } return best; }
int People::prompt()const{ if(talk_.on) return 0; const Actor* a=nearest(); if(!a) return 0; const std::string s=sale(*a); return a->w.role==1&&s!="lobby"?5:6; }
std::string People::sale(const Actor& a)const{ return a.w.role!=1?"":a.w.shop>=0?city_->shopName(a.w.shop):"bar"; }
void People::speak(Actor& a,const std::string& s){ talk_.line=s; talk_.t=0; a.say=std::min(6.f,1.2f+(float)s.size()*.045f); }
void People::menu(Actor& a,const std::string& line){
  speak(a,line); talk_.opt.clear(); talk_.act.clear(); auto add=[&](const std::string& s,int n){ talk_.opt.push_back(s); talk_.act.push_back(n); }; const std::string s=sale(a);
  if(s=="autos"&&garage){ const auto& L=garage->list(); if(ask_>=0&&ask_<(int)L.size()){ add("Comprar · "+Bits::text(L[(size_t)ask_].price),300+ask_); add("Ver otro",5); } else { for(size_t i=0;i<L.size();i++) if(!L[i].first) add(L[i].name+" · "+(garage->owned((int)i)?garage->current()==(int)i?"la que usás":"tuya":Bits::text(L[i].price)),200+(int)i); if(garage->current()!=garage->first()) add("Volver a la Nube Plata",200+garage->first()); } add("Chau",0); }
  else if(a.w.role==1){ int k=0; for(const Json& i:(*words_)["venta"][s]["items"].items()) add(i.at(0).asString()+" · "+Bits::text((int64_t)i.at(1).asNumber()),100+k++); add("Charlar",1); add("Chau",0); }
  else { add("¿Quién sos?",2); add("¿Qué hay por acá?",3); add("¿Qué tal el clima?",4); add("Chau",0); } }
void People::talk(){
  const Actor* n=nearest(); if(!n||talk_.on) return; Actor& a=pool_[(size_t)(n-pool_.data())]; ask_=-1; talk_=Talk{}; talk_.on=true; talk_.key=a.w.key; talk_.who=(*words_)["nombres"][bodies_[(size_t)a.body].id].asString(); const Json& W=*words_; const std::string s=sale(a);
  menu(a,a.w.role==1?pick(W["venta"][s]["hola"]):q_.rain>.3f&&a.w.role==2?pick(W["hola_lluvia"]):q_.night?pick(W["hola_noche"]):pick(W["hola"])); if(a.held<0&&a.w.role!=1) play(a,clip("saluda")); }
void People::answer(int o){
  Actor* a=find(talk_.key); if(!talk_.on||!a){ talk_=Talk{}; return; } if(o<0){ bye(); return; } if(o>=(int)talk_.act.size()) return; const Json& W=*words_; const int k=talk_.act[(size_t)o]; const std::string s=sale(*a);
  if(k==0) bye(); else if(s=="autos"&&garage&&(k>=200||k==5)){ const Json& T=W["venta"][s]; ask_=-1; const int i=k>=300?k-300:k-200;
    if(k==5){ menu(*a,pick(T["otro"])); return; } const Garage::Model& m=garage->list()[(size_t)i];
    if(k<300){ if(m.soon) menu(*a,T["autos"][m.id].asString()); else if(garage->owned(i)){ menu(*a,pick(T[garage->current()==i?"misma":garage->use(i)?"lista":"ocupada"])); } else { ask_=i; menu(*a,T["autos"][m.id].asString()); } return; }
    if(garage->owned(i)){ menu(*a,pick(T["misma"])); return; } const bool ok=bits_->spend(m.price,m.name); if(bits_->sound) bits_->sound(ok?"compra":"sin_bits",.6f); if(ok){ garage->own(i); garage->use(i); } menu(*a,pick(T[ok?"vendida":"falta"])); }
  else if(k>=100){ const Json& i=W["venta"][s]["items"].at((size_t)(k-100)); const bool ok=bits_->spend((int64_t)i.at(1).asNumber(),i.at(0).asString()); if(bits_->sound) bits_->sound(ok?"compra":"sin_bits",.6f); menu(*a,pick(W[ok?"gracias":"falta"])); }
  else if(k==1) menu(*a,pick(W["venta"][s]["charla"])); else if(k==2) menu(*a,W["quien"][bodies_[(size_t)a->body].id].asString()); else if(k==3) menu(*a,rnd()<.6f&&W["zona"].has(city_->district())?pick(W["zona"][city_->district()]):pick(W["dato"])); else menu(*a,pick(W["clima"][q_.rain>.2f?"lluvia":q_.cloud>.45f?"nublado":"despejado"])); }
bool People::partner(Vec3& f)const{ if(talk_.on) for(const Actor& a:pool_) if(a.on&&a.w.key==talk_.key){ f=a.at+Vec3{0,1.56f*a.scale,0}; return true; } return false; }
void People::bye(){ if(Actor* a=find(talk_.key)){ a->line=pick((*words_)["chau"]); a->say=1.9f; if(a->held<0&&a->w.role!=1) play(*a,clip("saluda")); a->hold=2.f; } talk_=Talk{}; }
std::string People::dialog()const{ if(!talk_.on) return ""; std::string s=talk_.who+"\t"+talk_.line; for(const auto& o:talk_.opt) s+="\t"+o; return s; }
// Couples: a few short conversations, one line at a time, with the gestures of whoever speaks.
void People::chatter(float dt,const Around& q){
  const int idle=clip("quieto"), arms=clip("cruzado"); const Json& S=(*words_)["charlas"];
  for(Actor& a:pool_) if(a.on&&a.w.role==3&&a.w.mate&&a.w.key<a.w.mate){ Actor* b=find(a.w.mate); if(!b) continue; Couple& c=couples_[a.w.key]; if(!c.a){ c.a=a.w.key; c.b=b->w.key; c.script=(int)(mix(a.w.key)%S.size()); c.t=rnd(.5f,3.f); } if(talk_.on&&(talk_.key==c.a||talk_.key==c.b)){ c.t=2.f; continue; }
    c.t-=dt; if(c.t>0) continue; const Json& L=S.at((size_t)c.script); if(++c.line>=(int)L.size()){ c.line=-1; c.script=(c.script+1+(int)rnd(0,3))%(int)S.size(); c.t=rnd(2.5f,6.f); play(a,idle); play(*b,arms); continue; }
    Actor &x=c.line&1?*b:a, &y=c.line&1?a:*b; x.line=L.at((size_t)c.line).asString(); x.say=1.5f+(float)x.line.size()*.05f; c.t=x.say+.35f; play(x,clip(rnd()<.55f?"charla_a":"charla_b")); play(y,rnd()<.4f?arms:idle); y.say=0; }
  if(couples_.size()>64) couples_.clear(); (void)q; }
std::string People::captions(const Camera& c,float aspect)const{
  std::string s; if(!ok_||q_.driving) return s; const Mat4 m=c.proj(aspect)*c.view(); int n=0; for(const Actor& a:pool_) if(a.on&&a.say>.2f&&!a.line.empty()&&!(talk_.on&&talk_.key==a.w.key)){ const float d=length(a.at-q_.at); if(d>8.5f||std::fabs(a.at.y-q_.at.y)>1.5f) continue; const Vec3 p=a.at+Vec3{0,1.98f*a.scale,0}; const float w=m.at(3,0)*p.x+m.at(3,1)*p.y+m.at(3,2)*p.z+m.at(3,3); if(w<.3f) continue; const Vec3 v=m.transformPoint(p); const float x=v.x/w*.5f+.5f, y=.5f-v.y/w*.5f; if(x<.04f||x>.96f||y<.03f||y>.95f) continue; char b[64]; std::snprintf(b,sizeof b,"%.4f|%.4f|%.2f|",x,y,std::max(.72f,std::min(1.f,1.25f-d*.07f))); s+=b+a.line+"\n"; if(++n==3) break; } return s; }
void People::dots(std::vector<float>& o)const{ for(const Actor& a:pool_) if(a.on&&std::fabs(a.at.y-q_.at.y)<2.5f){ o.push_back(a.at.x); o.push_back(a.at.z); o.push_back(a.w.role==1?1.f:0.f); } }
std::string People::report()const{ int n=0,w=0; for(const Actor& a:pool_){ n+=a.on; w+=a.on&&a.w.role==2; } std::string s="gente "+std::to_string(n)+" (caminan "+std::to_string(w)+")"; for(const Actor& a:pool_) if(a.on){ char b[120]; std::snprintf(b,sizeof b," | %s r%d %s o%d %.1f,%.2f,%.1f",bodies_[(size_t)a.body].id.c_str(),a.w.role,clips_[(size_t)a.clip].name.c_str(),a.held,a.at.x,a.at.y,a.at.z); s+=b; } return s; }
void People::update(float dt,const Around& q){
  if(!ok_) return; q_=q; clock_+=dt; think_-=dt;
  if(think_<=0){ think_=.25f; std::vector<Want> W; if(!q.driving||length(q.carV)<8.f) residents(W,q); std::sort(W.begin(),W.end(),[](const Want& a,const Want& b){ return a.d<b.d; }); if(W.size()>9) W.resize(9); for(size_t i=0;i<W.size();) { bool half=W[i].mate!=0; if(half){ half=false; for(const Want& o:W) half=half||o.key==W[i].mate; if(!half){ W.erase(W.begin()+(long)i); continue; } } i++; }     // never half a couple
    for(Actor& a:pool_) if(a.on&&a.w.role!=2){ bool stay=false; for(const Want& w:W) stay=stay||w.key==a.w.key; if(!stay) leave(a); }
    int need=0, free=0; for(const Want& w:W) need+=!find(w.key); for(Actor& a:pool_) free+=!a.on; while(need>free){ Actor* f=nullptr; for(Actor& a:pool_) if(a.on&&a.w.role==2&&!(talk_.on&&talk_.key==a.w.key)&&(!f||length(a.at-q.at)>length(f->at-q.at))) f=&a; if(!f) break; leave(*f); free++; }
    for(const Want& w:W) if(!find(w.key)) spawn(w); crowd(q); }
  chatter(dt,q); bool moved=false;
  for(Actor& a:pool_) if(a.on){ const bool talking=talk_.on&&talk_.key==a.w.key; a.say=std::max(0.f,a.say-dt); if(a.say<=0) a.line.clear(); const float d=std::hypot(a.at.x-q.at.x,a.at.z-q.at.z); a.rate=1.f;
    if(a.w.role==2) walk(a,dt,q);
    if(talking){ const float want=std::atan2(q.at.x-a.at.x,q.at.z-a.at.z), dy=wrap(want-a.yaw); if(a.w.role!=1||std::fabs(dy)>.5f) a.yaw=wrap(a.yaw+std::max(-3.f*dt,std::min(3.f*dt,dy))); a.mood=0; talk_.t+=dt; const std::string& now=clips_[(size_t)a.clip].name; const bool um=a.held>=0&&a.held<4; if(!(now=="saluda"&&talk_.t<1.3f)) play(a,clip(um?"quieto_par":a.held==4?"celular":a.say>0?(talk_.opt.size()&1?"charla_a":"charla_b"):"quieto")); if(d>(a.w.role==1?4.2f:3.4f)||q.driving) bye(); }
    else if(a.w.role!=2){ const float dy=wrap(a.w.yaw-a.yaw); a.yaw=wrap(a.yaw+std::max(-2.f*dt,std::min(2.f*dt,dy))); if(a.w.role!=3&&(clips_[(size_t)a.clip].name!="saluda"||a.hold<.6f)) play(a,a.w.clip); if(a.clip==clip("saluda")) a.hold-=dt;
      Vec3 home=a.w.at; if(d<.55f&&d>.02f&&a.w.role!=1){ const Vec3 v{(a.at.x-q.at.x)/d,0,(a.at.z-q.at.z)/d}; home=home+v*.35f; } a.at.x=toward(a.at.x,home.x,dt,.25f); a.at.z=toward(a.at.z,home.z,dt,.25f); }
    gaze(a,dt,q); if(d<26.f||(((int)(clock_*30.f)+(int)(&a-pool_.data()))&1)) pose(a,dt); else { a.t+=dt*a.rate; }
    Node& n=s_->get(a.e); n.position=a.at; n.rotation=Quat::fromAxisAngle({0,1,0},a.yaw); moved=true; }
  if(moved){ s_->updateTransforms(); const Vec3 eye=q.eye; r_->forEachDrawable([&](Drawable& d){ if(d.skin==kNoSkin) return; for(int k=0;k<kPool;k++) if(d.skin==skin_[(size_t)k]&&pool_[(size_t)k].on){ const Actor& a=pool_[(size_t)k]; if(d.material==objMat_) return; const Vec3 v=a.at+Vec3{0,1.2f,0}-eye; const float s=length(v); d.mesh=bodies_[(size_t)a.body].lod[s<4.6f?0:s<17.f?1:2]; d.castShadows=s<22.f; return; } }); } }
}
