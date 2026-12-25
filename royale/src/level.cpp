#include "level.h"
#include "core/Log.h"
#include <algorithm>
#include <array>
#include <cmath>
namespace royale {
namespace {
constexpr float kChunk=32.f;                                              // drawn in squares of this size, so what is behind the camera costs nothing
void quad(MeshData& m,const Vec3 (&p)[4],Vec3 n,float size){              // counter-clockwise seen from outside; the picture keeps its scale in metres
  const Vec3 up=std::fabs(n.y)>.9f?Vec3{0,0,-1}:Vec3{0,1,0}, u=normalize(cross(up,n)), v=cross(n,u); const uint32_t b=(uint32_t)m.vertices.size();
  for(const Vec3& q:p){ Vertex k; k.px=q.x; k.py=q.y; k.pz=q.z; k.nx=n.x; k.ny=n.y; k.nz=n.z; k.u=dot(q,u)/size; k.v=-dot(q,v)/size; k.tx=u.x; k.ty=u.y; k.tz=u.z; k.tw=-1; m.vertices.push_back(k); }
  for(uint32_t i:{0u,1u,2u,0u,2u,3u}) m.indices.push_back(b+i); }
void hull(MeshData& m,Vec3 c,Vec3 h,const Quat& r,float size,float bevel){ // six faces, plus a chamfer round them that catches the light
  bevel=std::min({bevel,h.x*.4f,h.y*.4f,h.z*.4f}); const auto P=[&](float x,float y,float z){ return c+r.rotate({x,y,z}); }; const float H[3]={h.x,h.y,h.z};
  for(int a=0;a<3;a++) for(int s=-1;s<=1;s+=2){ const int b=(a+1)%3, d=(a+2)%3; Vec3 p[4]; const float S[4][2]={{-1,-1},{1,-1},{1,1},{-1,1}}; float n[3]={}; n[a]=(float)s;
    for(int i=0;i<4;i++){ float q[3]; q[a]=(float)s*H[a]; q[b]=S[s>0?i:3-i][0]*(H[b]-bevel); q[d]=S[s>0?i:3-i][1]*(H[d]-bevel); p[i]=P(q[0],q[1],q[2]); } quad(m,p,r.rotate({n[0],n[1],n[2]}),size); }
  if(bevel<=0) return;
  for(int a=0;a<3;a++){ const int b=(a+1)%3, d=(a+2)%3; for(int s=-1;s<=1;s+=2) for(int t=-1;t<=1;t+=2){ Vec3 p[4]; float n[3]={}; n[b]=(float)s*.7071f; n[d]=(float)t*.7071f; const float A=H[a]-bevel;
      const float e[4][3]={{-A,(float)s*H[b],(float)t*(H[d]-bevel)},{A,(float)s*H[b],(float)t*(H[d]-bevel)},{A,(float)s*(H[b]-bevel),(float)t*H[d]},{-A,(float)s*(H[b]-bevel),(float)t*H[d]}};
      for(int i=0;i<4;i++){ const float* k=e[s*t>0?i:3-i]; float q[3]; q[a]=k[0]; q[b]=k[1]; q[d]=k[2]; p[i]=P(q[0],q[1],q[2]); } quad(m,p,r.rotate({n[0],n[1],n[2]}),size); } } }
}
Level::~Level(){ if(!r_) return; if(s_->alive(root_)) s_->destroy(root_); for(auto& p:props_) if(s_->alive(p.e)) s_->destroy(p.e); r_->removeDeadDrawables(*s_); for(GpuMesh& m:gpu_) r_->releaseMesh(m); if(crateMesh_.indexCount) r_->releaseMesh(crateMesh_); if(trees_.valid()) a_->release(trees_); }
void Level::look(const std::string& name,const Look& l){
  looks_[name]=l; MaterialLibrary& M=r_->materials(); const MaterialHandle h=M.createMaterial("royale_"+name); std::string e; const std::string f=dir_+"/royale/textures/"+l.picture;
  M.loadTexture(h,TextureSlot::BaseColor,l.picture.find('.')==l.picture.npos?f+".jpg":dir_+"/"+l.picture,&e); if(l.picture.find('.')==l.picture.npos) M.loadTexture(h,TextureSlot::Normal,f+"_n.png",&e); if(!e.empty()) logWarn("royale",e);
  M.setColor(h,"BaseColor",l.tint.x,l.tint.y,l.tint.z); M.setScalar(h,"Roughness",l.rough); M.setScalar(h,"Metallic",l.metal); mats_[name]=h; }
MeshData& Level::mesh(const std::string& look,Vec3 at){ return parts_[look+"|"+std::to_string((int)std::floor(at.x/kChunk))+"|"+std::to_string((int)std::floor(at.z/kChunk))]; }
void Level::box(const std::string& look,Vec3 lo,Vec3 hi,bool solid,float bevel){
  if(look=="plaster") bevel=0;                                             // walls are made of pieces side by side: no groove between them
  const Vec3 c=(lo+hi)*.5f, h=(hi-lo)*.5f; hull(mesh(look,c),c,h,{},looks_[look].size,bevel); if(!solid) return; phys::BodyDesc b; b.type=phys::BodyType::Static; b.shape.type=phys::ShapeType::Box; b.shape.halfExtents=h; b.position=c; b.layer=kSolid; if(w_->create(b).valid()) solids_++; }
void Level::slab(const std::string& look,Vec3 c,Vec3 size,float yaw,float pitch,bool solid){
  const Quat r=Quat::fromAxisAngle({0,1,0},yaw)*Quat::fromAxisAngle({1,0,0},pitch); hull(mesh(look,c),c,size*.5f,r,looks_[look].size,.02f); if(!solid) return; phys::BodyDesc b; b.type=phys::BodyType::Static; b.shape.type=phys::ShapeType::Box; b.shape.halfExtents=size*.5f; b.position=c; b.rotation=r; b.layer=kSolid; if(w_->create(b).valid()) solids_++; }
void Level::crate(Vec3 at,float size,float yaw){
  phys::BodyDesc b; b.shape.type=phys::ShapeType::Box; b.shape.halfExtents={size*.5f,size*.5f,size*.5f}; b.position=at+Vec3{0,size*.5f,0}; b.rotation=Quat::fromAxisAngle({0,1,0},yaw); b.mass=26.f*size*size*size/.216f; b.material={.6f,.05f}; b.layer=kProps; b.linearDamping=.2f; b.angularDamping=.4f; Prop p; p.body=w_->create(b); if(!p.body.valid()) return;
  p.e=s_->create("crate"); Node& n=s_->get(p.e); n.position=b.position; n.rotation=b.rotation; n.scale={size,size,size}; Drawable d; d.mesh=crateMesh_; d.entity=p.e; d.material=mats_["crate"]; r_->add(d); props_.push_back(p); }
void Level::house(){                                                       // two rooms, a stair to a roof with a parapet: x 13..21, z -14..-4
  constexpr float x0=13,x1=21,z0=-14,z1=-4,t=.22f,h=3.06f,roof=3.3f; const auto wallX=[&](float z,std::initializer_list<std::array<float,4>> holes){ float x=x0; for(const auto& o:holes){ box("plaster",{x,0,z},{o[0],h,z+t}); if(o[2]>0) box("plaster",{o[0],0,z},{o[1],o[2],z+t}); box("plaster",{o[0],o[3],z},{o[1],h,z+t}); box("steel",{o[0]-.04f,o[2]-.05f*(o[2]>0),z-.03f},{o[0],o[3],z+t+.03f},false); box("steel",{o[1],o[2]-.05f*(o[2]>0),z-.03f},{o[1]+.04f,o[3],z+t+.03f},false); box("steel",{o[0]-.04f,o[3],z-.03f},{o[1]+.04f,o[3]+.06f,z+t+.03f},false); x=o[1]; } box("plaster",{x,0,z},{x1,h,z+t}); };
  const auto wallZ=[&](float x,std::initializer_list<std::array<float,4>> holes){ float z=z0+t; for(const auto& o:holes){ box("plaster",{x,0,z},{x+t,h,o[0]}); if(o[2]>0) box("plaster",{x,0,o[0]},{x+t,o[2],o[1]}); box("plaster",{x,o[3],o[0]},{x+t,h,o[1]}); box("steel",{x-.03f,o[3],o[0]-.04f},{x+t+.03f,o[3]+.06f,o[1]+.04f},false); z=o[1]; } box("plaster",{x,0,z},{x+t,h,z1-t}); };
  box("concrete",{x0-.25f,-.2f,z0-.25f},{x1+.25f,.06f,z1+.25f}); wallX(z0,{{15.2f,16.4f,0,2.15f},{17.6f,18.9f,.95f,2.15f}}); wallX(z1-t,{{14.4f,16.2f,.95f,2.15f},{17.4f,18.6f,0,2.15f}}); wallZ(x0,{{-12.6f,-11.f,.95f,2.15f},{-8.f,-6.4f,.95f,2.15f}}); wallZ(x1-t,{});
  box("plaster",{x0+t,0,-8.6f},{15.4f,h,-8.42f}); box("plaster",{16.6f,0,-8.6f},{19.3f,h,-8.42f}); box("plaster",{15.4f,2.15f,-8.6f},{16.6f,h,-8.42f});
  const int n=16; const float sx0=19.5f, sx1=x1-t, rise=(roof-.06f)/(float)n, run=.29f, s0=-12.9f; for(int i=0;i<n;i++) box("concrete",{sx0,.06f+(float)std::max(0,i-1)*rise*.0f,s0+(float)i*run},{sx1,.06f+(float)(i+1)*rise,s0+(float)(i+1)*run},true,.012f);
  const float hz0=-12.6f, hz1=s0+(float)n*run; box("concrete",{x0-.15f,h,z0-.15f},{sx0-.1f,roof,z1+.15f}); box("concrete",{sx0-.1f,h,z0-.15f},{x1+.15f,roof,hz0}); box("concrete",{sx0-.1f,h,hz1},{x1+.15f,roof,z1+.15f}); box("concrete",{x1-t,h,hz0},{x1+.15f,roof,hz1});
  for(const auto& p:{std::array<float,4>{x0-.15f,x1+.15f,z0-.15f,z0+.03f},{x0-.15f,x1+.15f,z1-.03f,z1+.15f},{x0-.15f,x0+.03f,z0+.03f,z1-.03f},{x1-.03f,x1+.15f,z0+.03f,z1-.03f}}) box("concrete",{p[0],roof,p[2]},{p[1],roof+.75f,p[3]});
  box("wood",{13.4f,.06f,-7.6f},{14.2f,.82f,-5.6f}); box("wood",{16.9f,.06f,-13.4f},{18.6f,.5f,-12.8f}); }
bool Level::trees(std::string& err){
  trees_=a_->loadModel(dir_+"/models/park/park_arboles.glb",&err); const ModelAsset* m=a_->get(trees_); if(!m) return false; std::map<std::string,int> at; for(size_t i=0;i<m->data.meshes.size();i++) at[m->data.meshes[i].name]=(int)i;
  MaterialLibrary& M=r_->materials(); for(MaterialHandle h:m->materials){ const std::string& f=M.name(h); const std::string n=f.substr(f.rfind(':')+1); std::string e; if(n=="bark") M.loadTexture(h,TextureSlot::BaseColor,dir_+"/royale/textures/corteza.jpg",&e); else if(n.rfind("hojas_",0)==0) M.loadTexture(h,TextureSlot::BaseColor,dir_+"/royale/textures/"+n+".png",&e); if(!e.empty()) logWarn("royale",e); }      // the model travels without its pictures
  uint32_t seed=7; const auto rnd=[&]{ seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return (float)(seed&0xFFFF)/65536.f; }; static const char* kind[3]={"Platano","Fresno","Jacaranda"};
  for(int i=0;i<64;i++){ const float w=(float)i/64.f*2*kPi+rnd()*.06f, d=1.f+rnd()*.55f, c=std::cos(w), s=std::sin(w), k=1.f/std::max(std::fabs(c)/40.f,std::fabs(s)/46.f); const Vec3 p{c*k*d,-.05f,s*k*d-6.f}; const std::string n=kind[i%3]; const auto g=at.find(n); if(g==at.end()) continue;
    const Entity e=s_->create("tree",root_); Node& q=s_->get(e); q.position=p; q.rotation=Quat::fromAxisAngle({0,1,0},rnd()*2*kPi); const float z=.85f+rnd()*.5f; q.scale={z,z,z};
    for(const GpuPrimitive& pr:m->meshes[(size_t)g->second]){ Drawable dr; dr.mesh=pr.mesh; dr.lodGroup=pr.lodGroup; dr.entity=e; dr.material=pr.material; if(M.name(pr.material).find("hojas_")!=std::string::npos) dr.wind=.35f; r_->add(dr); } }
  return true; }
void Level::upload(){ for(auto& [key,m]:parts_){ m.computeBounds(); gpu_.push_back(r_->uploadMesh(m)); Drawable d; d.mesh=gpu_.back(); d.entity=root_; const std::string look=key.substr(0,key.find('|')); d.material=mats_[look]; d.castShadows=look!="grass"&&look!="yard"&&look!="paint"; r_->add(d); } parts_.clear(); }
void Level::syncProps(){ for(const Prop& p:props_){ if(w_->isSleeping(p.body)) continue; Vec3 q; Quat r; if(!w_->interpolatedPose(p.body,1.f,q,r)) continue; Node& n=s_->get(p.e); n.position=q; n.rotation=r; } }
bool Level::buildTraining(Renderer& r,Scene& s,AssetManager& a,phys::PhysicsWorld& w,const std::string& assets,std::string& err){
  r_=&r; s_=&s; a_=&a; w_=&w; dir_=assets; root_=s.create("training");
  look("grass",{"textures/terrain/proc_grass_1k.jpg",5,{.80f,.86f,.72f},.95f}); look("yard",{"hormigon",7,{.50f,.49f,.465f},.92f}); look("path",{"vereda",2.6f,{1.05f,1.02f,.96f},.88f}); look("paint",{"chapa",6,{.95f,.95f,.92f},.7f}); look("concrete",{"hormigon",4,{.80f,.79f,.76f},.86f}); look("plaster",{"revoque",3,{.92f,.86f,.76f},.9f}); look("wood",{"madera",1.2f,{1.5f,1.4f,1.3f},.8f}); look("crate",{"madera",1.2f,{1.55f,1.35f,1.1f},.8f}); look("steel",{"acero",1.5f,{.42f,.44f,.47f},.5f,.6f}); look("orange",{"chapa",2,{.92f,.34f,.05f},.55f}); look("teal",{"chapa",2,{.05f,.42f,.46f},.55f}); look("violet",{"chapa",2,{.30f,.12f,.55f},.55f});
  // ---- ground
  box("grass",{-95,-1,-110},{95,-.02f,95},true,0); for(int i=0;i<4;i++) for(int j=0;j<5;j++) box("yard",{-24.f+12.f*(float)i,-.5f,-42.f+15.f*(float)j},{-12.f+12.f*(float)i,0,-27.f+15.f*(float)j},false,0); { phys::BodyDesc b; b.type=phys::BodyType::Static; b.shape.type=phys::ShapeType::Box; b.shape.halfExtents={24,.25f,37.5f}; b.position={0,-.25f,-4.5f}; b.layer=kSolid; w.create(b); solids_++; }
  box("path",{-2.2f,-.1f,-24},{2.2f,.012f,33},false,.0f); for(int i=0;i<12;i++) box("paint",{-.07f,0,29.f-4.4f*(float)i},{.07f,.016f,31.f-4.4f*(float)i},false,0); for(float x:{-2.3f,2.2f}) box("paint",{x,0,-24},{x+.1f,.017f,33},false,0);
  // ---- wall round the yard, a gap at the back for the view
  for(int k=0;k<2;k++){ const float x=k?24.f:-24.3f; for(int i=0;i<15;i++){ const float z=-42.f+5.f*(float)i; box("concrete",{x,0,z},{x+.3f,2.4f,z+5}); box(i%5==2?"orange":"steel",{x-.04f,2.4f,z+.02f},{x+.34f,2.5f,z+4.98f},false); } } for(int k=0;k<2;k++) for(int i=0;i<9;i++){ const float x=-24.f+5.334f*(float)i, z=k?33.f:-42.3f; box("concrete",{x,0,z},{x+5.334f,2.4f,z+.3f}); box("steel",{x+.02f,2.4f,z-.04f},{x+5.31f,2.5f,z+.34f},false); }
  // ---- 3: ramp to a platform, with a second, steeper way up and one nobody can climb
  box("concrete",{-18,0,-14},{-10,1.2f,-7}); slab("concrete",{-14,.6f-.12f,-4.62f},{3.2f,.24f,4.95f},0,.2447f); slab("steel",{-8.35f,.48f,-10.5f},{1.8f,.24f,3.6f},kPi*.5f,.3398f); slab("orange",{-19.05f,1.0f,-10.5f},{3.f,.2f,3.2f},-kPi*.5f,1.0f); for(float x:{-17.9f,-10.1f}){ box("steel",{x-.04f,1.2f,-13.9f},{x+.04f,2.15f,-13.82f}); } box("steel",{-17.9f,2.1f,-13.9f},{-10.1f,2.17f,-13.82f}); box("steel",{-17.9f,1.6f,-13.88f},{-10.1f,1.65f,-13.84f});
  // ---- 4: crates to jump over
  for(int i=0;i<3;i++) for(int j=0;j<4;j++) box(j%2?"wood":"teal",{-17.9f+2.f*(float)j,0,-17.4f-1.9f*(float)i},{-16.1f+2.f*(float)j,.45f+.2f*(float)i,-16.6f-1.9f*(float)i});
  // ---- 5: tunnel, 1.3 m high
  box("concrete",{-9,0,-28.9f},{-2,1.6f,-28.4f}); box("concrete",{-9,0,-31.6f},{-2,1.6f,-31.1f}); box("concrete",{-9,1.32f,-31.1f},{-2,1.6f,-28.9f}); box("orange",{-9.06f,1.32f,-31.62f},{-8.99f,1.62f,-28.38f},false); box("orange",{-2.01f,1.32f,-31.62f},{-1.94f,1.62f,-28.38f},false);
  // ---- 6: beams, 0.8 m
  for(int i=0;i<4;i++){ const float x=4.5f+1.6f*(float)i; box("orange",{x,.8f,-32.4f},{x+.22f,1.05f,-27.6f}); box("steel",{x,0,-32.62f},{x+.22f,1.5f,-32.4f}); box("steel",{x,0,-27.6f},{x+.22f,1.5f,-27.38f}); } for(float z:{-32.8f,-27.3f}) box("concrete",{4.2f,0,z-.15f},{10,1.9f,z+.15f});
  house();
  // ---- containers, a tower to look from and to fall from, loose crates
  { const char* c[4]={"teal","violet","orange","teal"}; const float at[4][3]={{-21,0,8},{-21,0,14.5f},{-21,2.6f,10.5f},{20.6f,0,8}}; for(int i=0;i<4;i++){ const float x=at[i][0], y=at[i][1], z=at[i][2]; box(c[i],{x-1.2f,y+.1f,z-3},{x+1.2f,y+2.55f,z+3}); for(int k=0;k<13;k++) for(float s:{-1.f,1.f}) box(c[i],{x+s*1.23f-.035f,y+.24f,z-2.76f+.44f*(float)k},{x+s*1.23f+.035f,y+2.42f,z-2.54f+.44f*(float)k},false,.03f); for(float ex:{-1.18f,1.1f}) for(float ez:{-3.02f,2.94f}) box("steel",{x+ex,y,z+ez},{x+ex+.1f,y+2.6f,z+ez+.1f},false,.01f); } }
  for(int i=0;i<4;i++) box("steel",{9.f+(i&1?2.7f:0.f),0,14.f+(i&2?2.7f:0.f)},{9.3f+(i&1?2.7f:0.f),5.5f,14.3f+(i&2?2.7f:0.f)}); box("wood",{8.8f,5.5f,13.8f},{12.2f,5.7f,17.2f}); { const int n=22; for(int i=0;i<n;i++) box("steel",{12.2f,(float)i*.259f+.18f,8.2f+.36f*(float)i},{13.4f,(float)i*.259f+.259f,8.6f+.36f*(float)i},true,.01f); box("steel",{12.2f,5.6f,16.1f},{13.4f,5.7f,17.2f}); } for(float z:{13.85f,17.1f}) box("steel",{8.85f,6.6f,z},{12.15f,6.68f,z+.06f}); box("steel",{8.85f,6.6f,13.9f},{8.92f,6.68f,17.1f});
  { MeshData m; hull(m,{},{.5f,.5f,.5f},{},looks_["crate"].size/.7f,.03f); for(int a2=0;a2<3;a2++) for(int s2=-1;s2<=1;s2+=2) for(int t=-1;t<=1;t+=2){ float c[3]={}, h[3]={}; c[a2]=(float)s2*.505f; h[a2]=.02f; c[(a2+1)%3]=(float)t*.43f; h[(a2+1)%3]=.07f; h[(a2+2)%3]=.5f; hull(m,{c[0],c[1],c[2]},{h[0],h[1],h[2]},{},looks_["crate"].size/.7f,.01f); } m.computeBounds(); crateMesh_=r.uploadMesh(m); }
  for(int i=0;i<3;i++) crate({6.f+.78f*(float)i,.01f,4.f},.7f,.05f*(float)i); for(int i=0;i<2;i++) crate({6.4f+.78f*(float)i,.72f,4.f},.7f,.04f); crate({6.8f,1.43f,4.f},.7f,.02f); crate({-17.f,.01f,20.f},.6f,.4f); crate({-17.9f,.01f,19.f},.8f,-.3f);
  // ---- shooting range: tables with the arms, a line, distances
  for(const auto& t:{std::array<float,4>{-20.9f,-8.2f,30.2f,30.95f},std::array<float,4>{-20.9f,-7.2f,27.7f,28.4f}}){ box("wood",{t[0],.76f,t[2]},{t[1],.82f,t[3]},true,.008f); for(float x=t[0]+.15f;x<t[1];x+=(t[1]-t[0]-.36f)/4.f) for(float z:{t[2]+.06f,t[3]-.12f}) box("steel",{x,0,z},{x+.06f,.76f,z+.06f},false,.004f); { phys::BodyDesc b; b.type=phys::BodyType::Static; b.layer=kSolid; b.shape.type=phys::ShapeType::Box; b.shape.halfExtents={(t[1]-t[0])*.5f,.38f,(t[3]-t[2])*.5f}; b.position={(t[0]+t[1])*.5f,.38f,(t[2]+t[3])*.5f}; if(w.create(b).valid()) solids_++; } }
  box("orange",{-14.f,0,24.4f},{-2.6f,.018f,24.55f},false,0); for(float z:{14.4f,4.4f}) for(int i=0;i<8;i++) box("paint",{-13.8f+1.5f*(float)i,0,z},{-13.1f+1.5f*(float)i,.016f,z+.08f},false,0); box("concrete",{-10.9f,0,17.6f},{-9.3f,1.05f,17.95f}); box("concrete",{-5.6f,0,22.6f},{-3.9f,1.05f,22.95f});
  upload(); return trees(err); }
}
