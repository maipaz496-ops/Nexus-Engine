// Nexus Park: a small original 400 x 400 m neighbourhood to walk around (park/plaza/street block), see docs/NEXUS_PARK.md.
// No real place, no real brands. Flat ground (no Terrain tile, no Water): a park quadrant (grass, trees), a plaza quadrant
// (paved, benches), two building quadrants (box buildings, box colliders) and a street cross (asphalt + sidewalks + lamps).
// Pattern copied from editor/EditorMadero.cpp (box/collider/light/environment/player helpers), simplified: flat ground,
// no water, no terrain tile, no NPC routes. Nothing here was seen on a device: geometry only, UNVERIFIED visuals.
#include "Editor.h"
#include "../engine/core/Json.h"
#include "../engine/core/Log.h"
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>
namespace nx::editor {
namespace {
constexpr float kMapSize=400.f;   // metres, 0..400 on both x and z
constexpr float kRoadA=190.f, kRoadB=210.f;         // the street cross: asphalt band [190,210] both axes
constexpr float kWalkA=185.f, kWalkB=215.f;         // sidewalk bands flank the road: [185,190] and [210,215]
Json v3(float x,float y,float z){ Json a=Json::array(); a.push(Json(x)); a.push(Json(y)); a.push(Json(z)); return a; }
struct Mt { const char* key; float r,g,b,rough,metal; };
const Mt kMats[]={
  {"grass",.27f,.42f,.24f,.95f,0}, {"asphalt",.10f,.10f,.11f,.92f,0}, {"sidewalk",.68f,.68f,.66f,.9f,0},
  {"plaza",.72f,.68f,.60f,.85f,0}, {"yellow",.85f,.72f,.18f,.7f,0}, {"building",.52f,.47f,.42f,.85f,0},
  {"building2",.45f,.42f,.46f,.85f,0}, {"roof",.32f,.26f,.22f,.9f,0}, {"trunk",.30f,.20f,.12f,.9f,0},
  {"leaf",.20f,.46f,.20f,.9f,0}, {"glass",.10f,.16f,.22f,.18f,.1f}, {"door",.16f,.12f,.10f,.6f,0}, {"bulb",1.f,.86f,.62f,.5f,0}, {"pole",.35f,.35f,.37f,.6f,.3f}, {"bench",.42f,.28f,.16f,.8f,0}};

struct Builder {
  Editor& ed; World& w; std::map<std::string,std::string> mats; int objects=0;
  Builder(Editor& e):ed(e),w(e.world()){}
  std::string mat(const std::string& key){ auto it=mats.find(key); if(it!=mats.end()) return it->second;
    std::string p=ed.createMaterial("M_park_"+key); for(const Mt& m:kMats) if(key==m.key&&!p.empty()){ std::string e; Json c=v3(m.r,m.g,m.b);
      ed.setMaterialParam(p,"baseColor",c,&e); ed.setMaterialParam(p,"roughness",Json(m.rough),&e); ed.setMaterialParam(p,"metallic",Json(m.metal),&e); if(key=="bulb"){ ed.setMaterialParam(p,"emissiveColor",c,&e); ed.setMaterialParam(p,"emissiveIntensity",Json(2.5f),&e); } }
    mats[key]=p; return p; }
  void collider(ObjectId o,Vec3 size,Vec3 center={0,0,0}){ if(!w.addComponent(o,"Collider")) return; w.setProperty(o,"Collider","shape",Json("box")); w.setProperty(o,"Collider","size",v3(size.x,size.y,size.z)); if(center.x!=0||center.y!=0||center.z!=0) w.setProperty(o,"Collider","center",v3(center.x,center.y,center.z)); }
  ObjectId box(const std::string& name,Vec3 c,Vec3 size,const char* m,bool solid=false,float yawDeg=0.f,bool sphere=false){
    ObjectId o=w.create(name); if(!o) return 0; Transform t; t.position=c; t.scale=size; t.rotation=Quat::fromAxisAngle({0,1,0},yawDeg*kPi/180.f); w.setLocal(o,t); objects++;
    w.addComponent(o,"MeshRenderer"); w.setProperty(o,"MeshRenderer","primitive",Json(sphere?"sphere":"cube")); w.setProperty(o,"MeshRenderer","castShadows",Json(sphere? true : (size.y>1.5f)));
    const std::string mp=mat(m); if(!mp.empty()) w.setProperty(o,"MeshRenderer","material",Json(mp));
    if(solid) collider(o,{1,1,1}); return o; }
  ObjectId blocker(const std::string& name,Vec3 c,Vec3 size){   // collider only, nothing rendered: used for the swim limit out in the ocean
    ObjectId o=w.create(name); if(!o) return 0; Transform t; t.position=c; w.setLocal(o,t); objects++; collider(o,size); return o; }
  // Flat ground with a tiling photo-like texture: `metres` per repeat, so pieces of any size keep the same scale.
  ObjectId ground(const std::string& name,Vec3 c,Vec3 size,const std::string& tex,float metres,Vec3 tint,bool solid){
    ObjectId o=box(name,c,size,"grass",solid); if(!o) return 0; char tag[64]; std::snprintf(tag,sizeof tag,"%s_%dx%d",tex.c_str(),(int)std::lround(size.x),(int)std::lround(size.z)); std::string& p=mats[tag];
    if(p.empty()){ p=ed.createMaterial(std::string("M_park_")+tag); std::string e; const std::string rel=texture(tex); Json t=Json::array(); t.push(Json(size.x/metres)); t.push(Json(size.z/metres));
      ed.setMaterialParam(p,"baseColor",v3(tint.x,tint.y,tint.z),&e); ed.setMaterialParam(p,"roughness",Json(.95f),&e); ed.setMaterialParam(p,"metallic",Json(0.f),&e); if(!rel.empty()){ ed.setMaterialParam(p,"texture.baseColor",Json(rel),&e); ed.setMaterialParam(p,"uvTiling",t,&e); } }
    w.setProperty(o,"MeshRenderer","material",Json(p)); return o; }
  std::string texture(const std::string& tex){   // bundled terrain texture -> project copy; "" when this build does not ship it (the tint alone is used)
    namespace fs=std::filesystem; const bool tiles=tex=="tiles"; const std::string file=tiles?"tiles_albedo.jpg":"proc_"+tex+"_1k.jpg", rel="Assets/Textures/"+file; std::error_code ec; if(fs::is_regular_file(ed.project().abs(rel),ec)) return rel;
    if(ed.bundledAssetsRoot.empty()) return ""; fs::create_directories(ed.project().abs("Assets/Textures"),ec); fs::copy_file(ed.bundledAssetsRoot+(tiles?"/textures/":"/textures/terrain/")+file,ed.project().abs(rel),fs::copy_options::overwrite_existing,ec); return ec?"":rel; }
  ObjectId water(const std::string& name,Vec3 c,float sx,float sz,int grid,bool animate,std::string* err){
    ObjectId o=w.create(name); if(!o) return 0; Transform t; t.position=c; w.setLocal(o,t); objects++;
    if(!ed.waterPreset(o,"sea",err)||!ed.setProperty(o,"Water","sizeX",Json(sx),err)||!ed.setProperty(o,"Water","sizeZ",Json(sz),err)||!ed.setProperty(o,"Water","gridCells",Json(grid),err)) return 0;
    // calm bay: the "sea" preset has waves of about 1 m, which would wash over the city
    ed.setProperty(o,"Water","wave1Amplitude",Json(.12f),err); ed.setProperty(o,"Water","wave2Amplitude",Json(.06f),err); ed.setProperty(o,"Water","wave3Amplitude",Json(.03f),err);
    if(!animate) ed.setProperty(o,"Water","animate",Json(false),err); return o; }
  // Bundled scenery model (assets/models/park): "" / 0 when this build does not ship it.
  ObjectId scenery(const std::string& name,const std::string& file,float lod1,float lod2){
    namespace fs=std::filesystem; const std::string src=ed.bundledAssetsRoot+"/models/park/"+file, rel="Assets/Models/Park/"+file; std::error_code ec; if(ed.bundledAssetsRoot.empty()||!fs::is_regular_file(src,ec)) return 0;
    fs::create_directories(ed.project().abs("Assets/Models/Park"),ec); fs::copy_file(src,ed.project().abs(rel),fs::copy_options::overwrite_existing,ec); if(ec) return 0;
    ObjectId o=w.create(name); if(!o) return 0; objects++; w.addComponent(o,"Model"); w.setProperty(o,"Model","path",Json(rel));
    collider(o,{.1f,.1f,.1f},{0,-3.f,0});          // buried crumb: without a Collider, Play mode would wrap the whole map in one automatic box
    if(w.addComponent(o,"LodGroup")){ w.setProperty(o,"LodGroup","customThresholds",Json(true)); w.setProperty(o,"LodGroup","screen1",Json(lod1)); w.setProperty(o,"LodGroup","screen2",Json(lod2)); w.setProperty(o,"LodGroup","screen3",Json(lod2*.3f)); } return o; }
  ObjectId tree(const std::string& name,float x,float z){
    box(name+" - tronco",{x,.9f,z},{.5f,1.8f,.5f},"trunk");
    return box(name,{x,2.6f,z},{3.2f,3.2f,3.2f},"leaf",false,0.f,true); }
  ObjectId lamp(const std::string& name,float x,float z){
    box(name+" - poste",{x,2.2f,z},{.16f,4.4f,.16f},"pole"); box(name+" - foco",{x,4.5f,z},{.5f,.4f,.5f},"bulb",false,0.f,true); return lampLight(name,x,z); }
  float lampY=4.1f, lampPower=70.f, lampRange=22.f;
  ObjectId lampLight(const std::string& name,float x,float z){
    ObjectId l=ed.createLight(LightType::Point); if(l){ Transform t; t.position={x,lampY,z}; w.setLocal(l,t); ed.rename(l,name); w.setProperty(l,"Light","intensity",Json(lampPower)); w.setProperty(l,"Light","range",Json(lampRange)); w.setProperty(l,"Light","castShadows",Json(false)); w.setProperty(l,"Light","color",v3(1.f,.82f,.55f)); objects++; }
    return l; }
};
}

bool Editor::buildNexusPark(std::string* err){
  auto fail=[&](const std::string& m){ if(err)*err=m; return false; };
  if(project_.root().empty()) return fail("open a project first");
  newScene(); beginGroup("Nexus Park starter"); Builder B(*this); World& w=w_; std::string e;
  auto done=[&](const std::string& m){ endGroup(); return fail(m); };

  // ---------------------------------------------------------------- ground. No two visible surfaces share a plane: each piece (grass, asphalt, plaza)
  // has its own area, because layers stacked 1-2 cm apart flicker from a distance. One invisible slab carries the player.
  B.blocker("Suelo (colision)",{kMapSize*.5f,-2.f,kMapSize*.5f},{kMapSize,4.f,kMapSize});
  Json L2; { std::ifstream in(bundledAssetsRoot+"/models/park/ciudad2.json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); std::string pe; if(!bundledAssetsRoot.empty()&&!text.empty()) Json::parse(text,L2,&pe); }
  const bool second=L2.isObject()&&L2["solids"].isArray()&&L2["bridge"].isObject()&&B.scenery("Kit ciudad","ciudad2.glb",.0f,.0f)!=0;   // second city and the bridge to it (tools/park_ciudad2.py): the game layer (platform/play/City2) draws it, here are its solid parts
  constexpr float kX0=1200.f, kX1=3200.f, kZ0=-550.f, kZ1=950.f;
  const Vec3 green{.62f,.62f,.52f};
  auto grass=[&](const char* n,float x0,float x1,float z0,float z1,float top=0.f){
    if(x1-x0>100.f&&z1-z0>100.f){ for(int i=0;i<25;i++){ const float s=(x1-x0)/5.f, r=(z1-z0)/5.f; B.ground(n,{x0+s*(.5f+i%5),-.5f,z0+r*(.5f+i/5)},{s,1.f,r},"grass",s/6.f,green,false); } return; }   // 37 m pieces: each one can be lit by the lamps next to it
    B.ground(n,{(x0+x1)*.5f,top-.5f,(z0+z1)*.5f},{x1-x0,1.f,z1-z0},"grass",6.f,green,false); };
  Json L; { std::ifstream in(bundledAssetsRoot+"/models/park/park_layout.json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); std::string pe; if(!bundledAssetsRoot.empty()&&!text.empty()) Json::parse(text,L,&pe); }
  const bool centre=L.isObject()&&L["grass"].isArray()&&L["storeys"].isObject();                     // city centre and neighbourhood (tools/park_centro.py) take the place of the plain park and plaza
  if(centre) for(const Json& g:L["grass"].items()) grass("Pasto",g.at(0).asFloat(),g.at(1).asFloat(),g.at(2).asFloat(),g.at(3).asFloat(),g.items().size()>4?g.at(4).asFloat():0.f); else grass("Pasto parque",0,kWalkA,0,kWalkA); grass("Pasto noreste",kWalkB,kMapSize,0,kWalkA); grass("Pasto sureste",kWalkB,kMapSize,kWalkB,kMapSize);
  if(!centre){ grass("Pasto plaza oeste",0,10,kWalkB,kMapSize); grass("Pasto plaza este",180,kWalkA,kWalkB,kMapSize); grass("Pasto plaza norte",10,180,kWalkB,225); grass("Pasto plaza sur",10,180,390,kMapSize); }
  // ---------------------------------------------------------------- beach on all four sides: a walkable slope into the sea (and back out of it)
  { const float run=16.f, drop=2.6f, a=std::atan2(drop,run), len=std::sqrt(run*run+drop*drop), m=kMapSize*.5f, th=1.f;
    struct Side{ const char* n; Vec3 out; }; const Side sd[4]={{"Playa oeste",{-1,0,0}},{"Playa este",{1,0,0}},{"Playa norte",{0,0,-1}},{"Playa sur",{0,0,1}}};
    for(const Side& q:sd){ const bool alongX=q.out.x!=0.f; const Vec3 mid=Vec3{m,0,m}+q.out*(m+run*.5f)+Vec3{0,-drop*.5f,0}; const Vec3 size=alongX?Vec3{len,th,kMapSize}:Vec3{kMapSize,th,len};
      const Vec3 axis=alongX?Vec3{0,0,1}:Vec3{1,0,0}; const float ang=alongX?-q.out.x*a:q.out.z*a; const Quat rot=Quat::fromAxisAngle(axis,ang); const Vec3 up=rot.rotate({0,1,0});
      ObjectId o=B.ground(q.n,mid-up*(th*.5f),size,"sand",5.f,{.95f,.90f,.78f},true); if(!o) continue; Transform t; t.position=mid-up*(th*.5f); t.scale=size; t.rotation=rot; w.setLocal(o,t); } }
  // ---------------------------------------------------------------- ocean around the city: swim out ~150m, then an
  // invisible limit (not a visible wall: you see water, not a dead end); a static far sea outside that ring keeps the horizon open.
  constexpr float kSwim=150.f;                 // metres of swimmable ocean beyond the city edge, each side
  constexpr float kOceanY=-.45f;               // crests reach about -.24: below the grass, so the city never floods
  const float oceanCx=kMapSize*.5f, oceanCz=kMapSize*.5f;
  if(!B.water("Oceano",{oceanCx,kOceanY,oceanCz},kMapSize+kSwim*2.f,kMapSize+kSwim*2.f,56,true,&e)) return done("oceano: "+e);
  if(second){   // the sea around both cities, never under the second one, so nothing is drawn twice
    const float a=-kSwim, b=kMapSize+kSwim, W0=-1300.f, W1=4400.f, N0=-1800.f, N1=2200.f, cw=kX0+14.f, ce=kX1-14.f, cn=kZ0+14.f, cs=kZ1-14.f; int k=0; bool ok=true;
    auto sea=[&](float x0,float x1,float z0,float z1,int grid,bool live){ char nm[24]; std::snprintf(nm,sizeof nm,"Mar %02d",++k); ok=ok&&B.water(nm,{(x0+x1)*.5f,kOceanY,(z0+z1)*.5f},x1-x0,z1-z0,grid,live,&e); };
    sea(b,cw,a,b,48,true); sea(W0,a,N0,N1,8,false); sea(a,cw,N0,a,8,false); sea(a,cw,b,N1,8,false); sea(cw,W1,N0,cn,8,false); sea(cw,W1,cs,N1,8,false); sea(ce,W1,cn,cs,8,false); if(!ok) return done("mar: "+e); }
  else
  { const float in=kMapSize*.5f+kSwim, out=1500.f, mid=(in+out)*.5f, w0=out-in;   // four strips around the near sea (they never overlap it: two see-through surfaces at one height flicker)
    if(!B.water("Horizonte oeste",{oceanCx-mid,kOceanY,oceanCz},w0,out*2.f,8,false,&e)||!B.water("Horizonte este",{oceanCx+mid,kOceanY,oceanCz},w0,out*2.f,8,false,&e)||
       !B.water("Horizonte norte",{oceanCx,kOceanY,oceanCz-mid},in*2.f,w0,8,false,&e)||!B.water("Horizonte sur",{oceanCx,kOceanY,oceanCz+mid},in*2.f,w0,8,false,&e)) return done("oceano horizonte: "+e); }
  // invisible swim-limit walls, out in the water past the swimmable band (not flush with the shore like before)
  if(second){ const float a=-kSwim-1.f, b=kX1+kSwim+1.f, c=kZ0-kSwim-1.f, d=kZ1+kSwim+1.f; B.blocker("Limite oeste",{a,20.f,(c+d)*.5f},{2.f,60.f,d-c}); B.blocker("Limite este",{b,20.f,(c+d)*.5f},{2.f,60.f,d-c}); B.blocker("Limite norte",{(a+b)*.5f,20.f,c},{b-a,60.f,2.f}); B.blocker("Limite sur",{(a+b)*.5f,20.f,d},{b-a,60.f,2.f});
    for(int i=0;i<12;i++) B.blocker("Suelo (colision) 2",{kX0+250.f+500.f*(float)(i%4),-2.f,kZ0+250.f+500.f*(float)(i/4)},{500.f,4.f,500.f}); const float top=L2["top"].asFloat();
    for(const Json& q:L2["solids"].items()){ const float x0=q.at(0).asFloat(), x1=q.at(1).asFloat(), z0=q.at(2).asFloat(), z1=q.at(3).asFloat(); B.blocker("Manzana",{(x0+x1)*.5f,top*.5f-.1f,(z0+z1)*.5f},{x1-x0,top+.2f,z1-z0}); }
    if(L2["elev"].isObject()) for(const Json& q:L2["elev"]["feet"].items()) B.blocker("Columna",{q.at(0).asFloat(),4.6f,q.at(1).asFloat()},{q.at(2).asFloat()*2.f,9.2f,q.at(3).asFloat()*2.f});
    if(L2["lots"].isArray()&&L2["kinds"].isArray()) for(const Json& q:L2["lots"].items()){ const int kind=(int)q.at(0).asNumber(), turn=(int)q.at(3).asNumber(); if(kind<0||kind>=(int)L2["kinds"].size()) continue; const Json& k=L2["kinds"].items()[(size_t)kind]; const float h=k["top"].asFloat();
      for(const Json& b:(k["muros"].isArray()?k["muros"]:k["solids"]).items()){ float x=(b.at(0).asFloat()+b.at(1).asFloat())*.5f, z=(b.at(2).asFloat()+b.at(3).asFloat())*.5f, sx=b.at(1).asFloat()-b.at(0).asFloat(), sz=b.at(3).asFloat()-b.at(2).asFloat(); for(int i=0;i<turn;i++){ const float t=x; x=z; z=-t; std::swap(sx,sz); }
        B.blocker("Edificio 2",{q.at(1).asFloat()+x,h*.5f,q.at(2).asFloat()+z},{sx,h,sz}); } }
    if(L2["locales"].isArray()) for(const Json& n:L2["locales"].items()){ const std::string f="local_"+n.asString(); if(!B.scenery("Local "+n.asString(),f+".glb",.0f,.0f)) continue;   // premises to walk into (tools/locales): one set of solid parts per kind, moved by platform/play/City2
      std::ifstream in(bundledAssetsRoot+"/models/park/"+f+".json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json J; std::string pe; if(!Json::parse(text,J,&pe)) continue; int i=0; char nm[64];
      for(const Json& b:J["solids"].items()){ std::snprintf(nm,sizeof nm,"Local solido %s %03d",n.asString().c_str(),i++); B.blocker(nm,{0,-90.f,0},{b.at(1).asFloat()-b.at(0).asFloat(),b.at(3).asFloat()-b.at(2).asFloat(),b.at(5).asFloat()-b.at(4).asFloat()}); } }
    { const float run=16.f, drop=2.6f, g=std::atan2(drop,run), len=std::sqrt(run*run+drop*drop), mx=(kX0+kX1)*.5f, mz=(kZ0+kZ1)*.5f, hx=(kX1-kX0)*.5f, hz=(kZ1-kZ0)*.5f;      // beaches
      struct Side{ const char* n; Vec3 out; }; const Side sd[4]={{"Playa 2 oeste",{-1,0,0}},{"Playa 2 este",{1,0,0}},{"Playa 2 norte",{0,0,-1}},{"Playa 2 sur",{0,0,1}}};
      for(const Side& q:sd){ const bool ax=q.out.x!=0.f; const Vec3 mid=Vec3{mx,0,mz}+q.out*((ax?hx:hz)+run*.5f)+Vec3{0,-drop*.5f,0}, size=ax?Vec3{len,1.f,hz*2.f}:Vec3{hx*2.f,1.f,len}; const Quat rot=Quat::fromAxisAngle(ax?Vec3{0,0,1}:Vec3{1,0,0},ax?-q.out.x*g:q.out.z*g); const Vec3 up=rot.rotate({0,1,0});
        ObjectId o=B.ground(q.n,mid-up*.5f,size,"sand",5.f,{.95f,.90f,.78f},true); if(!o) continue; Transform t; t.position=mid-up*.5f; t.scale=size; t.rotation=rot; w.setLocal(o,t); } }
    const float step=L2["bridge"]["step"].asFloat();                                             // the deck: straight stretches of 20 m, each with its walkways, barriers and handrails
    for(const Json& q:L2["bridge"]["spans"].items()){ const float x=q.at(0).asFloat(), ya=q.at(1).asFloat(), yb=q.at(2).asFloat(), g=std::atan2(yb-ya,step), len=std::hypot(step,yb-ya)+.02f; const Quat rot=Quat::fromAxisAngle({0,0,1},g); const Vec3 mid{x+step*.5f,(ya+yb)*.5f,200.f};
      auto part=[&](const char* n,float z,float w0,float y0,float y1){ const Vec3 c=mid+rot.rotate({0,(y0+y1)*.5f,z}); ObjectId o=B.blocker(n,c,{len,y1-y0,w0}); if(!o) return; Transform t; t.position=c; t.rotation=rot; w.setLocal(o,t); };
      part("Puente",0,29.2f,-1.7f,0.f); for(float s:{-1.f,1.f}){ part("Puente vereda",s*12.4f,3.9f,-.2f,top); part("Puente guarda",s*10.22f,.45f,0.f,.82f); part("Puente baranda",s*14.4f,.2f,0.f,1.32f); } }
    for(int i=0;i<36;i++){ char nm[32]; std::snprintf(nm,sizeof nm,"Ciudad poste %02d",i); B.blocker(nm,{0,-90.f,0},{.42f,3.f,.42f}); } }
  else { const float a=-kSwim-1.f, b=kMapSize+kSwim+1.f, span=b-a;
    B.blocker("Limite oeste",{a,10.f,oceanCz},{2.f,20.f,span});
    B.blocker("Limite este",{b,10.f,oceanCz},{2.f,20.f,span});
    B.blocker("Limite norte",{oceanCx,10.f,a},{span,20.f,2.f});
    B.blocker("Limite sur",{oceanCx,10.f,b},{span,20.f,2.f}); }

  // ---------------------------------------------------------------- modern scenery: streets, buildings, trees and lamps come from two models built by tools/gen_park_models.py;
  // park_layout.json has their solid parts. The plain boxes below are the fallback for builds without those files.
  bool modern=false;
  {
    if(L.isObject()&&L["solids"].isArray()&&L["trunks"].isArray()&&L["lamps"].isArray()&&L["zones"].isArray()&&B.scenery("Ciudad","park_comun.glb",.0f,.0f)&&B.scenery("Arboleda y faroles","park_arboles.glb",.42f,.17f)){ modern=true; const float hy=0.f, ht=.24f, lo=kRoadA*.5f, hi=(kRoadB+kMapSize)*.5f, ww=kRoadA-kWalkA;
      if(L["walks"].isArray()) for(const Json& q:L["walks"].items()){ const float a=q.at(0).asFloat(), b=q.at(1).asFloat(), c=q.at(2).asFloat(), d=q.at(3).asFloat(); B.blocker("Vereda",{(a+b)*.5f,hy,(c+d)*.5f},{b-a,ht,d-c}); }
      else for(float z:{(kWalkA+kRoadA)*.5f,(kRoadB+kWalkB)*.5f}){ B.blocker("Vereda",{lo,hy,z},{kRoadA,ht,ww}); B.blocker("Vereda",{hi,hy,z},{kRoadA,ht,ww}); }
      if(!L["walks"].isArray()) for(float x:{(kWalkA+kRoadA)*.5f,(kRoadB+kWalkB)*.5f}){ B.blocker("Vereda",{x,hy,kWalkA*.5f},{ww,ht,kWalkA}); B.blocker("Vereda",{x,hy,(kWalkB+kMapSize)*.5f},{ww,ht,kWalkA}); }
      for(size_t i=0;i<L["solids"].size();i++){ const Json& s=L["solids"].items()[i]; float v[6]; for(int k=0;k<6;k++) v[k]=(float)s.items()[k].asNumber(); B.blocker("Edificio",{(v[0]+v[1])*.5f,(v[2]+v[3])*.5f,(v[4]+v[5])*.5f},{v[1]-v[0],v[3]-v[2],v[5]-v[4]}); }
      for(size_t i=0;i<L["trunks"].size();i++){ const Json& s=L["trunks"].items()[i]; const float q=(float)s.items()[2].asNumber()*1.6f; char nm[24]; std::snprintf(nm,sizeof nm,"Arbol %02d",(int)i+1); B.blocker(nm,{(float)s.items()[0].asNumber(),1.5f,(float)s.items()[1].asNumber()},{q,3.f,q}); }
      { ObjectId l=B.lampLight("Luz de local",0,0); if(l){ w.setProperty(l,"Light","intensity",Json(50.f)); w.setProperty(l,"Light","range",Json(17.f)); } }   // one light that PlayHost keeps at the shop window or room nearest to the player
      B.lampY=6.7f; B.lampPower=165.f; B.lampRange=21.f; for(size_t i=0;i<L["lamps"].size();i++){ const Json& s=L["lamps"].items()[i]; char nm[24]; std::snprintf(nm,sizeof nm,"Luz de calle %02d",(int)i+1); B.lampLight(nm,(float)s.items()[2].asNumber(),(float)s.items()[3].asNumber()); B.blocker("Poste",{(float)s.items()[0].asNumber(),1.5f,(float)s.items()[1].asNumber()},{.22f,3.f,.22f}); } } }
  // ---------------------------------------------------------------- Nube, the park's own electric coupe (assets/models/park/nube.glb: x forward, wheels as separate nodes), parked by the kerb
  // The game layer (platform/play/Car) places and drives the parts. The two boxes are what the player bumps into while the car is parked.
  if(modern){ const Vec3 at{207.9f,0.f,252.f}; for(const char* n:{"cuerpo","puerta","volante","rueda_i","rueda_i","rueda_d","rueda_d","freno_i","freno_i","freno_d","freno_d"}){
      const ObjectId o=B.scenery(std::string("Nube ")+n,std::string("nube_")+n+".glb",.13f,.0f); if(!o) break; Transform t; t.position=at; w.setLocal(o,t); }
    B.blocker("Nube solido",at+Vec3{0,.50f,0},{4.6f,1.0f,1.92f}); B.blocker("Nube techo",at+Vec3{0,1.05f,0},{2.3f,.38f,1.25f}); }

  // ---------------------------------------------------------------- city centre: towers, bank, restaurants, homes. The pieces called "Lugar ..." are laid out by the game (platform/play/Places) and wait under the ground
  // ---------------------------------------------------------------- loading zones A..P: the coarse version is always there, the detailed one is brought in and out by the game (platform/play/Zones)
  if(modern) for(const Json& z:L["zones"].items()){ const std::string n=z["id"].asString(); B.scenery("Zona "+n+" lejos",z["far"].asString(),.0f,.0f); if(!z["file"].asString().empty()) if(const ObjectId o=B.scenery("Zona "+n,z["file"].asString(),z["lod"].asFloat(),.05f)) w.setProperty(o,"Model","path",Json("")); }
  if(modern&&centre){ char nm[48]; const Vec3 off{0,-90.f,0}; auto part=[&](const std::string& n,const char* file){ const ObjectId o=B.scenery("Lugar "+n,file,.0f,.0f); if(o){ Transform t; t.position=off; w.setLocal(o,t); } return o; };
    for(const char* k:{"A","B","C","H"}){ const Json& s=L["storeys"][k]; if(!s.isObject()) continue; std::string f=std::string("piso_")+(char)std::tolower(k[0])+".glb"; if(!part(std::string("piso ")+k,f.c_str())) break; int i=0;
      for(const Json& b:s["solids"].items()){ std::snprintf(nm,sizeof nm,"Lugar solido %s%03d",k,i++); B.blocker(nm,off,{b.at(1).asFloat()-b.at(0).asFloat(),b.at(3).asFloat()-b.at(2).asFloat(),b.at(5).asFloat()-b.at(4).asFloat()}); } }
    for(int t=0;t<2;t++) for(int i=0;i<(t?5:9);i++){ std::snprintf(nm,sizeof nm,"puerta %d%02d",t,i); part(nm,t?"puerta_casa.glb":"puerta.glb"); }
    for(int i=0;i<13;i++){ std::snprintf(nm,sizeof nm,"Lugar traba %02d",i); B.blocker(nm,off,{.90f,2.1f,.08f}); }
    part("cabina","ascensor.glb"); part("hoja 0","ascensor_hoja.glb"); part("hoja 1","ascensor_hoja.glb"); part("numero 0","piso_numero.glb"); part("numero 1","piso_numero.glb"); B.blocker("Lugar porton",off,{1.6f,2.4f,.10f}); }

  if(!modern){
  // ---------------------------------------------------------------- street cross: asphalt (top at y=0), raised sidewalks with a curb, dashed centre line
  const float c=kMapSize*.5f, rw=kRoadB-kRoadA, ww=kRoadA-kWalkA;
  B.box("Calle horizontal",{c,-.5f,c},{kMapSize,1.f,rw},"asphalt");
  B.box("Calle vertical norte",{c,-.5f,kRoadA*.5f},{rw,1.f,kRoadA},"asphalt"); B.box("Calle vertical sur",{c,-.5f,(kRoadB+kMapSize)*.5f},{rw,1.f,kMapSize-kRoadB},"asphalt");
  for(float d=4.f;d<kMapSize;d+=12.f){ if(d>kRoadA-8.f&&d<kRoadB+2.f) continue; B.box("Linea",{d+3.f,.01f,c},{6.f,.02f,.25f},"yellow"); B.box("Linea",{c,.01f,d+3.f},{.25f,.02f,6.f},"yellow"); }
  { const float hy=0.f, ht=.24f, lo=kRoadA*.5f, hi=(kRoadB+kMapSize)*.5f, ln=kRoadA, wa=(kWalkA+kRoadA)*.5f, wb=(kRoadB+kWalkB)*.5f, vlo=kWalkA*.5f, vhi=(kWalkB+kMapSize)*.5f, vl=kWalkA;   // curb: 12 cm above the road
    for(float z:{wa,wb}){ B.box("Vereda",{lo,hy,z},{ln,ht,ww},"sidewalk",true); B.box("Vereda",{hi,hy,z},{ln,ht,ww},"sidewalk",true); }
    for(float x:{wa,wb}){ B.box("Vereda",{x,hy,vlo},{ww,ht,vl},"sidewalk",true); B.box("Vereda",{x,hy,vhi},{ww,ht,vl},"sidewalk",true); } }

  }
  // ---------------------------------------------------------------- plaza (paved, south-west quadrant)
  if(!centre) B.ground("Plaza",{95.f,-.5f,307.5f},{170.f,1.f,165.f},"tiles",4.f,{.86f,.80f,.70f},false);
  if(!centre){ static const float bx[6][2]={{40,250},{150,250},{40,365},{150,365},{95,230},{95,385}};
    for(int i=0;i<6;i++){ char nm[32]; std::snprintf(nm,sizeof nm,"Banco %02d",i+1); B.box(nm,{bx[i][0],.3f,bx[i][1]},{1.8f,.5f,.6f},"bench"); } }

  if(!modern){
  // ---------------------------------------------------------------- buildings (north-east and south-east quadrants, solid)
  { struct Bd{ float x,z,sx,sz,h; const char* m; }; static const Bd bd[]={
      {270,45,60,50,22,"building"}, {350,45,55,70,30,"building2"}, {275,135,70,55,16,"building"},
      {272,260,65,60,20,"building2"}, {357,340,55,80,26,"building"}, {282,362,55,45,14,"building2"} };
    for(const Bd& b:bd){ B.box("Edificio",{b.x,b.h*.5f,b.z},{b.sx,b.h,b.sz},b.m,true); B.box("Edificio - techo",{b.x,b.h+.25f,b.z},{b.sx+.8f,.5f,b.sz+.8f},"roof");
      for(float y=5.2f;y+1.2f<b.h;y+=3.4f) B.box("Edificio - vidrios",{b.x,y,b.z},{b.sx+.16f,1.6f,b.sz+.16f},"glass");               // one glass band per floor (a single box: cheap on phones)
      B.box("Edificio - vidriera",{b.x,1.5f,b.z},{b.sx*.7f,2.6f,b.sz+.16f},"glass"); B.box("Edificio - puerta",{b.x,1.25f,b.z},{2.4f,2.5f,b.sz+.3f},"door"); } }

  // ---------------------------------------------------------------- trees (park quadrant, north-west) + a few around the plaza
  { static const float tp[][2]={{30,30},{60,50},{100,25},{140,60},{40,100},{90,110},{150,140},{60,150},{20,160},{130,30},{170,90},{100,160},
      {15,220},{15,300},{15,380},{10,250},{185,300},{90,395},{160,230},{170,390}};
    int i=0; for(const auto& p:tp){ char nm[16]; std::snprintf(nm,sizeof nm,"Arbol %02d",++i); B.tree(nm,p[0],p[1]); } }

  // ---------------------------------------------------------------- street lamps along the road, both sides, every 40 m
  // Not called "Farola": that name (like "Ventanas") switches on the Madero ambient rules, which take over the clock and the weather.
  { int i=0; for(float d=20.f;d<kMapSize;d+=40.f){ char nm[24];
      std::snprintf(nm,sizeof nm,"Luz de calle %02d",++i); B.lamp(nm,d,182.f);
      std::snprintf(nm,sizeof nm,"Luz de calle %02d",++i); B.lamp(nm,d,218.f);
      std::snprintf(nm,sizeof nm,"Luz de calle %02d",++i); B.lamp(nm,182.f,d);
      std::snprintf(nm,sizeof nm,"Luz de calle %02d",++i); B.lamp(nm,218.f,d); } }

  }
  // ---------------------------------------------------------------- weather + day/night
  w.settings.sky.sunDiskSize=6.f;            // the real angular size looks like a dot on a phone screen
  { ObjectId env=w.create("Ambiente (clima y hora)"); B.objects++;
    if(!addEnvironment(env,&e)) return done("environment: "+e);
    setProperty(env,"Environment","timeOfDay",Json(10.f),&e);
    setProperty(env,"Environment","dayLengthMinutes",Json(20.f),&e);   // 20 real min = 24 in-game hours, so night comes within one play session
    setProperty(env,"Environment","latitude",Json(-34.6f),&e); setProperty(env,"Environment","dayOfYear",Json(350.f),&e);   // December: southern summer
    setProperty(env,"Environment","fogScale",Json(.35f),&e); setProperty(env,"Environment","nightAmbient",Json(2.2f),&e);   // see across the park; nights you can still walk in
    setProperty(env,"Environment","weather",Json("clear"),&e);
    setProperty(env,"Environment","lightning",Json(false),&e); }

  // ---------------------------------------------------------------- player, spawns in the plaza
  ObjectId hero=0;
  if(bundledCharacter("callejera.glb")){ hero=importBundledCharacter("callejera.glb",&e);                       // the park's own character, with her clip pack and movement with momentum
    if(hero&&heroUsesPack(hero)) for(auto& p:{std::pair<const char*,float>{"walkSpeed",1.45f},{"runSpeed",3.6f},{"sprintSpeed",5.4f},{"sprintDelay",1.3f},{"acceleration",9.f},{"deceleration",12.f},{"jumpSpeed",4.7f},{"turnSpeedDeg",560.f},{"cameraDistance",3.6f}}) setProperty(hero,"Player",p.first,Json(p.second),&e); }
  if(!hero) hero=importBundledCharacter("personaje.glb",&e); if(!hero) hero=importBundledCharacter("Body_Base_Rigged.glb",&e);   // the plain body has arm vertices weighted to the hip (spikes when it moves)
  if(!hero) return done("hero: "+e);
  { Transform th; th.position=centre?Vec3{58.f,.18f,316.f}:Vec3{95.f,.06f,300.f}; w_.setLocal(hero,th); rename(hero,"Jugador"); }

  // Not a Ghoul Ward game: skip the hunger/stamina/combat ruleset and replace the Play-mode HUD
  // (which otherwise always defaults to the Ghoul combat layout, see editor/EditorHud.cpp) with a
  // plain, nearly-empty overlay — just a name tag. Walking, the camera and the joystick are drawn
  // by Play mode itself and are unaffected by this.
  hud_.faction="explorer";
  hudScreens_=Json::array();
  { Json main=Json::object(); main.set("id","main"); main.set("name","Nexus Park"); main.set("visible",true);
    Json mw=Json::array();
    { Json t=Json::object(); t.set("id","nametag"); t.set("type","text"); t.set("text","{name}"); t.set("color","#e9d5ff");
      t.set("anchor","topLeft"); t.set("x",12); t.set("y",34); t.set("w",200); t.set("h",18); t.set("visible",true); mw.push(t); }
    main.set("widgets",mw); hudScreens_.push(main); }
  hudLoaded_=true; hudSaveLayout(&e);   // non-fatal if it fails to write; the scene itself still saves below

  endGroup();
  logInfo("editor","Nexus Park: "+std::to_string(w.objectCount())+" objects");
  return saveScene("Scenes/NexusPark.nxscene",err); }
}
