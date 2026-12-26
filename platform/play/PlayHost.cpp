#include "PlayHost.h"
#include "Car.h"
#include "Places.h"
#include "Zones.h"
#include "Bits.h"
#include "City2.h"
#include "Garage.h"
#include "People.h"
#include "Rain.h"
#include "assets/AssetManager.h"
#include "assets/Model.h"
#include "core/JobSystem.h"
#include "core/Log.h"
#include "editor/Editor.h"
#include "editor/ParkAudio.h"
#include "render/MaterialKinds.h"
#include "render/PerformanceGovernor.h"
#include "render/Renderer.h"
#include "core/Profiler.h"
#include "scene/Scene.h"
#include "world/World.h"
#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
namespace nx::play {
// Declaration order = reverse destruction order: editor, world, scene, assets, renderer, jobs. The device outlives the host.
struct PlayHost::Impl {
  rhi::IRenderDevice* device=nullptr; std::unique_ptr<JobSystem> jobs; std::unique_ptr<Renderer> renderer; std::unique_ptr<AssetManager> assets;
  std::unique_ptr<Scene> scene; std::unique_ptr<World> world; std::unique_ptr<editor::Editor> ed; RenderStats last; float fps=0.f, cpu=0.f, cpuSim=0.f; int lit=-1; size_t tuned=0; bool fixedRes=false; Car car; Places places; Zones zones; City2 city2; Bits bits; Garage garage; People people; Rain rain; bool soaked=false; float aspect=2.f, close=0.f; Camera shot, before;
  // while two people talk the camera comes over the player's shoulder, and goes back afterwards
  void conversation(float dt){ Vec3 f; const bool on=people.partner(f)&&ed->rig()&&!car.busy(); if(!on&&close<=0.f) return; if(on&&close<=0.f) before=ed->viewCamera(); if(on){ const Vec3 p=ed->rig()->feet(); Vec3 d{f.x-p.x,0,f.z-p.z}; const float l=std::max(.3f,length(d)); d=d*(1.f/l); { const float w=std::atan2(-d.x,-d.z), now=ed->rig()->heading(); ed->rig()->face(now+std::remainder(w-now,2*kPi)*(1.f-std::exp(-dt*8.f))); } const Vec3 r{-d.z,0,d.x}; Camera c=before; c.position=p+Vec3{0,1.60f,0}-d*.72f+r*.50f; const Vec3 t=f-Vec3{0,.05f+.10f*length(f-c.position),0}-r*.12f, v=t-c.position; c.yaw=std::atan2(-v.x,-v.z); c.pitch=std::atan2(v.y,std::hypot(v.x,v.z)); c.fovY=.62f; c.nearZ=.08f; const float k=close<=0.f?1.f:1.f-std::exp(-dt*7.f); shot.farZ=c.farZ; shot.position=shot.position+(c.position-shot.position)*k; shot.yaw+=std::remainder(c.yaw-shot.yaw,2*kPi)*k; shot.pitch+=(c.pitch-shot.pitch)*k; shot.fovY=c.fovY; shot.nearZ=c.nearZ; shot.aspect=c.aspect; }
    close=std::max(0.f,std::min(1.f,close+(on?dt/.45f:-dt/.35f))); if(close<=0.f){ ed->rig()->setCamera(nullptr); return; } const float e=close*close*(3-2*close); Camera c=shot; c.position=before.position+(shot.position-before.position)*e; c.yaw=before.yaw+std::remainder(shot.yaw-before.yaw,2*kPi)*e; c.pitch=before.pitch+(shot.pitch-before.pitch)*e; c.fovY=before.fovY+(shot.fovY-before.fovY)*e; c.nearZ=before.nearZ+(shot.nearZ-before.nearZ)*e; ed->rig()->setCamera(&c); }
  void lamps(){   // street lamps only at night: also saves the light cost during the day
    const bool on=ed->environmentSystem().daylight()<.35f; if(lit==(int)on) return; lit=on; tuned=0; for(ObjectId id:world->allIds()){ Object* o=world->find(id); if(o&&o->light&&o->name.rfind("Luz de calle",0)==0) o->visible=on; } world->touch(); }
  // The governor: what a phone cannot carry is taken away far from the player first (mirrors, puddles, corner details, passers-by, drops), and comes back when there is room for it.
  int eco=0; bool ecoHeld=false; float frameMs=33.3f, span=0.f, calm=0.f, patience=20.f, warm=6.f; int frames=0, late=0;
  void apply(){ static const float kShow[4]={150.f,100.f,65.f,45.f}; static const int kWalkers[4]={11,9,7,5}; static const float kDrops[4]={1.f,.8f,.6f,.45f}; RenderSettings& s=renderer->settings; s.economy=(float)eco/3.f; if(s.lite) s.maxLightsPerObject=eco<2?3:2; city2.show=kShow[eco]; people.walkers=kWalkers[eco]; rain.share=kDrops[eco]; }
  void govern(float dt){
    if(ecoHeld||dt<=0.f||dt>.25f) return; if(warm>0.f){ warm-=dt; return; } span+=dt; frames++; if(span<2.f) return; const float ms=span*1000.f/(float)frames, took=span, gpu=device->lastGpuFrameMs(); span=0; frames=0;
    if(ms>frameMs*1.16f){ calm=0; if(++late>=2&&eco<3){ eco++; late=0; patience=std::min(240.f,patience*2.f); apply(); } return; }
    late=0; const bool room=ms<frameMs*1.05f&&gpu>0.f&&gpu<frameMs*.60f&&cpu<frameMs*.70f; calm=room?calm+took:0.f; if(calm>patience&&eco>0){ eco--; calm=0; apply(); } }
  struct Room { float x0,x1,z0,z1,h; }; std::vector<Room> rooms; LightHandle glow, fill; float power=0.f, haze=0.f;
  // The furnished ground floors carry their own painted light. Two real lights (renderer only, no World object: moving them costs nothing) go along with the player:
  // glow = the shop window closest to her, on the pavement, or the room she is in; fill = a soft one on the camera's side, so she is never a black silhouette against a lit window.
  void shops(){
    LightDesc *g=renderer->light(glow), *f=renderer->light(fill); if(!g||!f||!ed->rig()) return; if(places.onRoof()){ g->enabled=f->enabled=false; return; } const Vec3 p=ed->rig()->feet(); constexpr float kReach=11.f; float best=kReach; Vec3 at{0,-99,0}; bool inside=false;
    std::vector<Room> all=rooms; { float q[5]; if(city2.room(p,q)) all.push_back({q[0],q[1],q[2],q[3],q[4]}); }
    for(const Room& r:all){ const float cx=std::max(r.x0,std::min(r.x1,p.x)), cz=std::max(r.z0,std::min(r.z1,p.z)), d=std::hypot(p.x-cx,p.z-cz); if(d<best){ best=d; inside=d<.01f; at={cx,p.y+std::min(r.h-.6f,inside?3.4f:2.8f),cz}; if(!inside){ const float o=std::min(1.3f,d*.5f)/d; at.x+=(p.x-cx)*o; at.z+=(p.z-cz)*o; } } }
    const bool on=best<kReach&&(inside||lit==1); g->enabled=on; f->enabled=on&&!inside; if(!on) return;
    const Camera c=ed->viewCamera(); Vec3 t{c.position.x-p.x,0,c.position.z-p.z}; t=t*(1.f/std::max(.01f,length(t)));
    if(inside) at=at+t*1.6f; g->intensity=power*(p.x>1200.f?.16f:1.f); g->position=at; f->position=p+t*1.5f+Vec3{0,2.6f,0}; f->intensity=power*.16f*std::min(1.f,(kReach-best)/6.f); }
  bool indoors(Vec3 p)const{ if(city2.floorAt(p)>=0) return true; if(p.y>3.f) return !places.onRoof()&&places.floorAt(p)>=0; for(const Room& r:rooms) if(p.x>r.x0&&p.x<r.x1&&p.z>r.z0&&p.z<r.z1&&p.y<r.h) return true; return places.floorAt(p)>=0&&!places.onRoof(); }
  std::vector<uint8_t> soil; uint32_t soilN=0, soilK=0, soilC=0;   // suelo.bin (tools/park_suelo.py)
  int underfoot(Vec3 p)const{                                        // for the footsteps: index of editor::ParkAudio::Ground
    using P=editor::ParkAudio; if(const int f=places.floorAt(p);f>=0) return f; if(const int f=city2.floorAt(p);f>=0) return f; if(p.x>400.f&&p.x<1200.f&&std::fabs(p.z-200.f)<14.7f&&p.y>-.3f) return std::fabs(p.z-200.f)<10.f?P::Asphalt:P::Paving;
    if(p.x>=0&&p.z>=0&&p.x<400.f&&p.z<400.f&&soilN){ const uint32_t i=(uint32_t)(p.x*2.f), j=(uint32_t)(p.z*2.f); return soil[std::min(j,soilN-1)*soilN+std::min(i,soilN-1)]; }
    float u=0,v=0; const int c=city2.cornerAt(p.x,p.z,u,v); if(c>=0&&(uint32_t)c<soilK){ const uint32_t i=std::min((uint32_t)(u*2.f),soilC-1), j=std::min((uint32_t)(v*2.f),soilC-1); return soil[(size_t)soilN*soilN+((size_t)c*soilC+j)*soilC+i]; }
    return P::SandG; }
  void scenery(const std::string& only=""){   // only: a zone that has just been loaded, the rest is done already
    // per-material touches the model file cannot carry: leaves sway, flat ground casts no shadow, windows and lamp heads glow at night
    size_t n=0; renderer->forEachDrawable([&](const Drawable&){ n++; }); if(n==tuned&&only.empty()) return; tuned=n; if(only.empty()) car.retune(); places.retune(); MaterialLibrary& M=renderer->materials();
    std::map<std::string,MaterialHandle> lender;            // the newer models come without the pictures that park_comun.glb already has
    renderer->forEachDrawable([&](Drawable& d){ if(!M.alive(d.material)) return; const std::string& f=M.name(d.material); const size_t k=f.rfind(':'); if(k!=std::string::npos&&f.find("park_comun")!=std::string::npos) lender.emplace(f.substr(k+1),d.material); });
    renderer->forEachDrawable([&](Drawable& d){ if(!M.alive(d.material)) return; const std::string& f=M.name(d.material); const size_t k=f.rfind(':'); if(!only.empty()&&f.find(only)==std::string::npos) return; if(k==std::string::npos||(f.find("zona_")==std::string::npos&&f.find("ciudad2")==std::string::npos&&f.find("local_")==std::string::npos&&f.find("park_arboles")==std::string::npos&&f.find("piso_")==std::string::npos&&f.find("puerta")==std::string::npos&&f.find("ascensor")==std::string::npos)) return; auto it=lender.find(f.substr(k+1)); if(it==lender.end()) return;
      for(TextureSlot s:{TextureSlot::BaseColor,TextureSlot::Normal,TextureSlot::Emissive}){ const TextureId t=M.texture(it->second,s); if(!(t==M.texture(d.material,s))) M.setTexture(d.material,s,t); } });
    renderer->forEachDrawable([&](Drawable& d){ if(!M.alive(d.material)) return; const std::string& full=M.name(d.material); if(!only.empty()&&full.find(only)==std::string::npos) return; const size_t k=full.rfind(':'); if(k==std::string::npos) return; const std::string m=full.substr(k+1);
      if(m.rfind("hojas_",0)==0&&full.find("_lejos")==std::string::npos) d.wind=.35f; if(full.find("park_comun")!=std::string::npos&&d.mesh.indexCount<=3) d.visible=false;   /* the samples that lend their pictures */ for(const char* g:{"neon","zocalo","losa","cesped","asphalt","paint","yellow","manhole","pavers","band","kerb","tactile","soil","gravel","solar","led","rail","interior","int_wood","int_stone","vidrio","auto_vidrio","auto_parabrisas","auto_sombra","auto_linea","auto_cielo","auto_tablero","auto_pantalla","cartel","pantalla","baliza","fuente","numeros","rail","fin","interior","int_wood"}) if(m==g) d.castShadows=false; if(m.rfind("auto_d_",0)==0||m.rfind("auto_arc_",0)==0||m.rfind("auto_led",0)==0) d.castShadows=false;
      if(m=="interior"||m=="int_wood"||m=="int_stone"){ const float v=lit==1?.80f:.62f; M.setColor(d.material,"BaseColor",v,v,v); }   // lit rooms: the same lamps look weaker next to daylight
      if(m=="auto_sombra") M.setScalar(d.material,"Specular",0.f);
      if(d.skin!=kNoSkin){   // the player: exporters write alpha modes as they please, so the name decides
        const bool hair=m.rfind("pelo",0)==0, cut=hair&&m!="pelo", skin=m=="calle_cabeza"||m.rfind("calle_piel",0)==0; applyCharacterMaterial(M,d.material,m);
        if(hair||skin) M.setBlendMode(d.material,cut?BlendMode::Masked:BlendMode::Opaque); if(cut){ M.setScalar(d.material,"OpacityMaskClip",.5f); M.setTwoSided(d.material,true); } }
      if(m=="windows"||m=="office") M.setSwitches(d.material,kSwitchRooms);
      if(m=="neon"||m=="oscuro") M.setScalar(d.material,"Specular",0.f);      // the cheap path of scene_lite.frag
      if(m.rfind("fach_",0)==0){ const bool curtain=m=="fach_vidrio"||m=="fach_banda"; M.setSwitches(d.material,kSwitchFacade); M.setScalar(d.material,"Metallic",m=="fach_celda"?.86f:m=="fach_panel"?.52f:.14f); M.setScalar(d.material,"Specular",curtain?.24f:.07f); }
      if(full.find("ciudad2")!=std::string::npos) for(const char* g:{"asphalt","paint","yellow","losa","pavers","kerb","hormigon","zocalo"}) if(m==g){ M.setSwitches(d.material,M.switches(d.material)|kSwitchStreet); if(m!="zocalo") M.setScalar(d.material,"EmissiveIntensity",lit==1?1.f:0.f); }
      if(full.find("zona_")!=std::string::npos||full.find("park_comun")!=std::string::npos) for(const char* g:{"asphalt","paint","yellow","pavers","kerb","band","tactile"}) if(m==g){ M.setSwitches(d.material,soaked?M.switches(d.material)|kSwitchStreet:M.switches(d.material)&~kSwitchStreet); if(soaked) M.setScalar(d.material,"EmissiveIntensity",lit==1?1.f:0.f); }      // wet streets of the first city
      if(m.rfind("fach_",0)==0||m=="zocalo") M.setScalar(d.material,"EmissiveIntensity",lit==1?(m=="zocalo"?1.05f:1.15f):(m=="zocalo"?.55f:0.f)); if(m=="neon") M.setScalar(d.material,"EmissiveIntensity",lit==1?2.6f:1.1f);      // second city: neon burns by day too
      if(m=="distrito"){ M.setScalar(d.material,"Specular",0.f); M.setScalar(d.material,"EmissiveIntensity",lit==1?.95f:.35f); d.castShadows=false; }
      const bool glass=m=="windows"||m=="office"||m=="lobby"; if(glass||m=="led") M.setScalar(d.material,"EmissiveIntensity",lit==1?(m=="led"?3.2f:m=="lobby"?.9f:1.f):0.f); }); }
};
PlayHost::PlayHost():i_(std::make_unique<Impl>()){}
PlayHost::~PlayHost(){ if(i_->ed&&i_->ed->isPlaying()) i_->ed->stop(); }
static RenderSettings phoneSettings(Quality q,bool fixedRes){
  RenderSettings s=RenderSettings::preset(q==Quality::Low?QualityLevel::Low:QualityLevel::Medium);
  const bool low=q==Quality::Low; s.lite=low;
  s.shadows.enabled=true; s.shadows.filter=ShadowFilter::PCF3x3; s.shadows.maxDistance=low?28.f:45.f; s.shadows.cascadeCount=2; s.shadows.cascadeResolution=low?512:1024; s.shadows.atlasSize=low?1024:2048;
  s.shadows.maxShadowedLocalLights=0; s.ssao.enabled=false;      // 30 street lamps: no point shadows on budget GPUs
  s.probes.enabled=!low; s.bloom.enabled=!low;                   // the moving sun would re-capture and re-filter the sky probe all the time
  s.probes.localResolution=64; s.probes.facesPerFrame=1; s.maxLightsPerObject=low?3:4;
  // Full resolution whenever the GPU can hold 30 fps, never below 70 %: lower looks smeared. FXAA stays light and the final pass sharpens.
  s.renderScale=1.f; s.aaQuality=AaQuality::Low; s.sharpness=.6f; s.color.contrast=1.07f; s.color.saturation=1.10f;   /* a grey day keeps its colours */ auto& d=s.dynamicResolution; d.enabled=!fixedRes; d.targetFrameMs=26.f;   /* leaves room for the final pass, which the timer does not see */ d.minScale=.7f; d.maxScale=1.f; d.step=.05f; d.settleFrames=20;
  return s; }
bool PlayHost::start(rhi::IRenderDevice& device,const HostDesc& d,std::string* error){
  Impl& m=*i_; m.fixedRes=d.fixedResolution; m.frameMs=d.frameMs; m.eco=std::max(0,std::min(3,d.economy)); m.device=&device; setModelTextureLimit(1024);
  m.renderer=std::make_unique<Renderer>(device); m.jobs=std::make_unique<JobSystem>(); m.renderer->setJobSystem(m.jobs.get());
  AssetManagerDesc ad; ad.backgroundThread=d.backgroundLoading; ad.autoLod.enabled=true; m.assets=std::make_unique<AssetManager>(*m.renderer,ad);
  m.renderer->settings=phoneSettings(d.quality,d.fixedResolution); m.renderer->settings.samples=std::max(1u,d.samples); if(d.deviceMemory) m.renderer->configureMemory(d.deviceMemory,d.deviceMemory/3); m.renderer->textures().setMaxDimension(2048);   // scenery stays at 1024 (setModelTextureLimit), the player's atlas may use 2048
  m.scene=std::make_unique<Scene>(); m.world=std::make_unique<World>(*m.scene,*m.renderer,*m.assets); m.ed=std::make_unique<editor::Editor>(*m.world);
  m.ed->showSkeletons=false; m.ed->bundledAssetsRoot=d.assetsRoot; m.ed->bundledAnimationLibrary=d.assetsRoot+"/animations";
  std::error_code ec; std::filesystem::remove_all(d.projectDir,ec); std::filesystem::create_directories(d.projectDir,ec);   // the park is generated by code on every start: an app update always shows the new version
  std::string e; if(!m.ed->openProject(d.projectDir,&e)){ if(error) *error="project: "+e; return false; }
  m.ed->resizeViewport(d.width,d.height); m.car.setAspect((float)d.width/(float)std::max(1u,d.height));
  if(!m.ed->buildNexusPark(&e)){ if(error) *error="Nexus Park: "+e; return false; }
  { std::ifstream in(d.assetsRoot+"/models/park/park_layout.json",std::ios::binary); const std::string text((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json L; std::string pe; if(Json::parse(text,L,&pe)) for(const Json& r:L["rooms"].items()) m.rooms.push_back({r.at(0).asFloat(),r.at(1).asFloat(),r.at(2).asFloat(),r.at(3).asFloat(),r.at(4).asFloat()});
    for(ObjectId id:m.world->allIds()){ const Object* o=m.world->find(id); if(o&&o->light&&o->name=="Luz de local"){ LightDesc l=o->light->desc; m.world->find(id)->visible=false; m.world->touch(); l.enabled=false; m.power=l.intensity; m.glow=m.renderer->addLight(l); l.range=6.f; m.fill=m.renderer->addLight(l); } }
    m.world->incrementalSync=true; }
  m.zones.create(*m.world,*m.renderer,*m.assets,*m.ed,d.assetsRoot); m.city2.create(*m.world,*m.renderer,*m.scene,d.assetsRoot); m.places.create(*m.world,*m.renderer,*m.ed,d.assetsRoot); m.bits.create(m.city2,d.assetsRoot+"/models/park/ciudad2.json",(std::filesystem::path(d.projectDir).parent_path()/"cyberbits.txt").string()); m.bits.sound=[&m](const char* n,float v){ m.places.shot(n,v); }; m.garage.create(*m.renderer,*m.scene,m.city2,m.car,d.assetsRoot,(std::filesystem::path(d.projectDir).parent_path()/"garage.txt").string()); m.people.garage=&m.garage; m.people.create(*m.renderer,*m.scene,m.city2,m.places,m.bits,d.assetsRoot); m.rain.create(*m.renderer,*m.ed,m.city2,d.assetsRoot); m.aspect=(float)d.width/(float)std::max(1u,d.height);
  { const auto down=[&m](Vec3 p,float far,float& y){ phys::ScenePhysics* s=m.ed->simulation(); if(!s) return false; Ray q; q.origin=p; q.dir={0,-1,0}; phys::SceneRayHit h; if(!s->raycast(q,far,h)) return false; y=h.point.y; return true; }; m.rain.ray=down; m.people.ground=[down](Vec3 p){ float y=p.y; return down(p+Vec3{0,1.6f,0},3.f,y)?y:p.y; }; } m.car.create(*m.world,*m.renderer,*m.ed,d.assetsRoot);
  { std::ifstream in(d.assetsRoot+"/models/park/suelo.bin",std::ios::binary); char h[4]{}; uint32_t n[3]{}; in.read(h,4); in.read((char*)n,12); const size_t size=(size_t)n[0]*n[0]+(size_t)n[1]*n[2]*n[2];
    if(in&&std::string(h,4)=="SUE1"&&n[0]==800&&n[2]==200&&size<(64u<<20)){ m.soil.resize(size); in.read((char*)m.soil.data(),(std::streamsize)size); if(in){ m.soilN=n[0]; m.soilK=n[1]; m.soilC=n[2]; } } m.ed->parkAudio().underfoot=[&m](Vec3 p){ return m.underfoot(p); }; }
  m.ed->update(); m.assets->waitIdle(std::chrono::milliseconds(20000)); m.ed->update();
  if(!m.ed->play(&e)||!m.ed->playerActive()){ if(error) *error="play: "+e; return false; }
  m.renderer->settings.dynamicResolution.targetFrameMs=m.frameMs*.78f; m.apply(); m.zones.settle(m.ed->rig()->feet()); m.tuned=0; m.scenery(); m.city2.update(m.ed->rig()->feet(),{},m.lit==1);
  return true; }
void PlayHost::resize(uint32_t w,uint32_t h){ if(i_->ed&&w&&h) { i_->ed->resizeViewport(w,h); i_->car.setAspect((float)w/(float)h); i_->aspect=(float)w/(float)h; } }
void PlayHost::frame(float dt){ Impl& m=*i_; if(!m.ed) return; const uint64_t t0=cpuClockNs(); if(dt>0.f) m.fps=m.fps>0.f?m.fps*.95f+.05f/dt:1.f/dt; m.govern(dt); { auto& q=m.renderer->settings.dynamicResolution; if(m.frameMs<20.f&&dt>0.f&&dt<.1f){ q.displayMs=m.frameMs; q.frameMs=q.frameMs>0.f?q.frameMs*.95f+dt*50.f:dt*1000.f; } } m.ed->setGpuMs(m.device->lastGpuFrameMs()); { NX_ZONE("host.scenery"); m.lamps(); m.scenery(); } { NX_ZONE("host.shops"); m.shops(); } { NX_ZONE("host.car"); m.car.update(std::min(dt,.1f),m.lit==1); } { NX_ZONE("host.zones"); if(m.ed->rig()){ const std::string fresh=m.zones.update(std::min(dt,.1f),m.car.busy()?m.car.at():m.ed->rig()->feet(),m.car.busy()?m.car.velocity():Vec3{}); if(!fresh.empty()) m.scenery(fresh); if(m.city2.update(m.car.busy()?m.car.at():m.ed->rig()->feet(),m.car.busy()?m.car.velocity():Vec3{},m.lit==1,std::min(dt,.1f))||true) { m.car.posts(m.city2.posts()); m.car.walls(m.city2.walls()); m.renderer->settings.visibility.occlusion=!m.renderer->occluderBoxes.empty(); } m.zones.away(m.city2.away()); m.tuned=0; size_t n=0; m.renderer->forEachDrawable([&](const Drawable&){ n++; }); m.tuned=n; } } { NX_ZONE("host.garage"); if(m.ed->rig()) m.garage.update(std::min(dt,.1f),m.car.busy()?m.car.at():m.ed->rig()->feet()); } { NX_ZONE("host.people"); if(m.ed->rig()){ People::Around a; const Camera c=m.ed->viewCamera(); a.at=m.ed->rig()->feet(); a.eye=c.position; a.look=c.forward(); a.driving=m.car.busy(); a.car=m.car.at(); a.carV=m.car.velocity(); if(a.driving) a.at=a.car; a.night=m.lit==1; a.rain=m.rain.amount(); a.cloud=m.rain.clouds(); a.hour=(float)m.ed->environmentSystem().timeOfDay(); m.people.update(std::min(dt,.1f),a); size_t n=0; m.renderer->forEachDrawable([&](const Drawable&){ n++; }); m.tuned=n; const bool in=!a.driving&&m.indoors(a.at); m.rain.update(std::min(dt,.1f),a.at,in,a.driving,a.night); const bool s=m.rain.wet()>.02f; if(s!=m.soaked){ m.soaked=s; m.tuned=0; } } }
  { NX_ZONE("host.bits"); if(m.ed->rig()) m.bits.update(std::min(dt,.1f),m.car.busy()?m.car.at():m.ed->rig()->feet(),m.car.busy()); } { NX_ZONE("host.places"); m.places.update(std::min(dt,.1f),m.lit==1,m.car.busy()); }
  { ShadowSettings& sh=m.renderer->settings.shadows; const bool ride=m.car.busy(), low=m.renderer->settings.lite; sh.maxDistance=ride?(low?64.f:90.f):(low?28.f:45.f); sh.cascadeCount=ride?3:2; }   // at speed the shadows have to be there long before the car is
  m.conversation(std::min(dt,.1f)); m.ed->simulate(std::min(dt,.1f)); m.rain.look(m.ed->viewCamera(),std::min(dt,.1f),m.lit==1);
  { FogSettings& fg=m.renderer->settings.fog; const float x=m.car.busy()?m.car.at().x:m.ed->rig()?m.ed->rig()->feet().x:0.f, k=m.lit==1?std::max(0.f,std::min(1.f,(x-900.f)/400.f)):0.f; m.haze+=(k-m.haze)*.05f; fg.tintFromSky=m.haze<.02f; if(!fg.tintFromSky){ const Vec3 h=m.renderer->skyState().horizon; fg.color=h*(1.f-m.haze)+Vec3{.075f,.030f,.120f}*m.haze; m.renderer->settings.sky.ambientIntensity*=1.f+1.7f*m.haze; }
    if(m.renderer->settings.lite){ BloomSettings& b=m.renderer->settings.bloom; b.enabled=m.lit==1; b.threshold=.75f; b.knee=.4f; b.intensity=1.7f; b.scatter=.66f; } }   // the neon city breathes violet at night
  const uint64_t t1=cpuClockNs(); m.last=m.renderer->render(*m.scene,m.ed->viewCamera()); const uint64_t t2=cpuClockNs(); const float a=(float)((t1-t0)*1e-6), b=(float)((t2-t0)*1e-6); m.cpuSim=m.cpu>0.f?m.cpuSim*.9f+a*.1f:a; m.cpu=m.cpu>0.f?m.cpu*.9f+b*.1f:b; }
void PlayHost::move(float x,float y){ if(i_->ed&&!i_->car.busy()) i_->ed->playerMove(x,y); }
void PlayHost::look(float dx,float dy){ if(i_->car.busy()) i_->car.look(dx,dy); else if(i_->ed) i_->ed->playerLook(dx,dy); }
void PlayHost::zoom(float f){ if(i_->car.busy()) i_->car.zoom(f); else if(i_->ed) i_->ed->playerZoom(f); }
void PlayHost::jump(){ if(i_->ed&&!i_->car.busy()) i_->ed->playerJump(); }
void PlayHost::cycleCamera(){ if(i_->car.busy()) i_->car.cycleCamera(); else if(i_->ed&&i_->ed->rig()) i_->ed->rig()->cycleMode(); }
void PlayHost::setTimeOfDay(float h){ if(!i_->ed) return; for(ObjectId id:i_->world->allIds()){ const Object* o=i_->world->find(id); if(o&&o->environment){ i_->world->setProperty(id,"Environment","timeOfDay",Json(h)); break; } } }
float PlayHost::timeOfDay()const{ return i_->ed?(float)i_->ed->environmentSystem().timeOfDay():0.f; }
void PlayHost::setGraphics(const GraphicsOptions& o){ Impl& m=*i_; if(!m.renderer) return;
  const RenderSettings n=phoneSettings(o.detail==Detail::Full?Quality::Medium:Quality::Low,m.fixedRes); RenderSettings& s=m.renderer->settings;   // the rest (sky, fog, wind, water, memory) is driven by the running systems
  s.quality=n.quality; s.lite=n.lite; s.depthPrepass=n.depthPrepass; s.maxLightsPerObject=n.maxLightsPerObject; s.antiAliasing=n.antiAliasing; s.aaQuality=n.aaQuality;
  s.shadows=n.shadows; s.shadows.enabled=o.shadows; s.ssao=n.ssao; s.bloom=n.bloom; s.probes=n.probes; s.dynamicResolution=n.dynamicResolution; s.renderScale=n.renderScale; s.dynamicResolution.targetFrameMs=m.frameMs*.78f; m.apply();
  s.sharpness=std::max(0.f,std::min(1.f,o.sharpness));
  if(o.detail==Detail::Smooth){ s.renderScale=.7f; s.dynamicResolution.minScale=.8f; } else if(o.detail==Detail::Sharp) s.dynamicResolution.enabled=false; }
void PlayHost::drive(float steer,float gas,float brake,bool hand){ i_->car.input({steer,gas,brake,hand}); }
void PlayHost::use(){ const int p=place().prompt; if(p==5||p==6){ if(i_->people.prompt()) i_->people.talk(); else i_->bits.buy(i_->ed->rig()->feet()); } else i_->places.use(); } void PlayHost::goToFloor(int l){ i_->places.go(l); } PlaceState PlayHost::place()const{ PlaceState s=i_->places.state(); if(i_->people.talking()){ s.prompt=0; return s; } if(!s.prompt&&!s.cabin) s.prompt=i_->people.prompt(); if(!s.prompt&&!s.cabin&&!i_->car.busy()&&i_->ed->rig()&&i_->bits.offer(i_->ed->rig()->feet())>=0) s.prompt=5; return s; }
int64_t PlayHost::money()const{ return i_->bits.balance(); } std::string PlayHost::moneyText()const{ return Bits::text(i_->bits.balance()); } std::string PlayHost::moneyEvent()const{ return i_->bits.event(); }
void PlayHost::answer(int o){ i_->people.answer(o); } std::string PlayHost::dialog()const{ return i_->people.dialog(); } std::string PlayHost::captions()const{ return i_->ed?i_->people.captions(i_->ed->viewCamera(),i_->aspect):""; }
void PlayHost::setWeather(int k){ i_->rain.choose((Sky)std::max(0,std::min(4,k))); } int PlayHost::weather()const{ return (int)i_->rain.chosen(); }
std::string PlayHost::people()const{ return i_->people.report(); } std::string PlayHost::weatherReport()const{ char b[96]; std::snprintf(b,sizeof b,"%s lluvia %.2f mojado %.2f nubes %.2f",i_->rain.name(),i_->rain.amount(),i_->rain.wet(),i_->rain.clouds()); return b; }
void PlayHost::where(float o[8],std::vector<float>& dots)const{ const Impl& m=*i_; for(int k=0;k<8;k++) o[k]=0; if(!m.ed||!m.ed->rig()) return; const bool ride=m.car.busy(); const Vec3 p=ride?m.car.at():m.ed->rig()->feet(), f=m.ed->viewCamera().forward(), c=m.car.at(); o[0]=p.x; o[1]=p.z; o[2]=std::atan2(f.x,-f.z); o[3]=ride; o[4]=c.x; o[5]=c.z; o[6]=m.lit==1; o[7]=!ride&&m.indoors(p); m.people.dots(dots); m.bits.dots(dots,p); }
void PlayHost::carAction(){ i_->car.action(); }
void PlayHost::carLights(){ i_->car.toggleLights(); } void PlayHost::carShift(int d){ i_->car.shift(d); } void PlayHost::carManual(){ i_->car.toggleManual(); }
CarState PlayHost::car()const{ return i_->car.state(); }
void PlayHost::film(bool on,float x,float y,float z,float yaw,float pitch,float fov){ if(!i_->ed||!i_->ed->rig()) return; if(!on){ i_->ed->rig()->setCamera(nullptr); return; } Camera c=i_->ed->rig()->ownCamera(); c.position={x,y,z}; c.yaw=yaw*kPi/180.f; c.pitch=pitch*kPi/180.f; c.fovY=fov*kPi/180.f; i_->ed->rig()->setCamera(&c); }
void PlayHost::placeCar(float x,float z,float yawDeg){ i_->car.placeAt(x,z,yawDeg); }
void PlayHost::teleport(float x,float y,float z){ if(i_->ed&&i_->ed->rig()) i_->ed->rig()->teleport({x,y,z}); }
bool PlayHost::swimming()const{ return i_->ed&&i_->ed->rig()&&i_->ed->rig()->swimming(); }
float PlayHost::feetX()const{ return i_->ed&&i_->ed->rig()?i_->ed->rig()->feet().x:0.f; }
float PlayHost::feetY()const{ return i_->ed&&i_->ed->rig()?i_->ed->rig()->feet().y:0.f; }
float PlayHost::feetZ()const{ return i_->ed&&i_->ed->rig()?i_->ed->rig()->feet().z:0.f; }
bool PlayHost::attachAudio(std::unique_ptr<audio::IAudioBackend> b){ setVolume(1.f); return i_->ed&&i_->ed->attachAudioBackend(std::move(b)); }
void PlayHost::setVolume(float v){ if(i_->ed) i_->ed->audioSystem().setMasterVolume(v*1.4f); }   // phone speakers are small; the mixer's limiter catches the peaks
void PlayHost::renderAudio(float* s,int n){ if(i_->ed) i_->ed->audioSystem().mixer().render(s,n); }
std::string PlayHost::zones()const{ return i_->city2.inside()?i_->city2.report():i_->zones.report(); }
std::string PlayHost::district()const{ return i_->city2.district(); }
std::string PlayHost::audioReport()const{ if(!i_->ed) return ""; const auto& c=i_->ed->parkAudio().count; const auto m=i_->ed->audioSystem().mixer().stats(); char b[320];
  std::snprintf(b,sizeof b,"cesped %d asfalto %d vereda %d tierra %d grava %d madera %d piso %d metal %d arena %d | steps %d water %d jumps %d landings %d splashes %d strokes %d birds %d gulls %d | voices %d peak %.2f limited %llu",c.ground[0],c.ground[1],c.ground[2],c.ground[3],c.ground[4],c.ground[5],c.ground[6],c.ground[7],c.ground[8],c.steps,c.waterSteps,c.jumps,c.landings,c.splashes,c.strokes,c.birds,c.gulls,m.active,m.peak,(unsigned long long)m.limited); return b; }
void PlayHost::setEconomy(int l){ i_->ecoHeld=l>=0; if(l>=0) i_->eco=std::min(3,l); if(i_->renderer) i_->apply(); } int PlayHost::economy()const{ return i_->eco; }
std::string PlayHost::stats()const{ const Impl& m=*i_; if(!m.renderer) return ""; char b[256];
  std::snprintf(b,sizeof b,"%.0f fps | GPU %.1f ms | CPU %.1f ms\nsim %.1f + draw %.1f | %ux%u | draws %u | %.0f MB | nivel %d | zona %s",m.fps,m.device->lastGpuFrameMs(),m.cpu,m.cpuSim,m.cpu-m.cpuSim,m.last.renderWidth,m.last.renderHeight,m.last.drawCalls,m.device->allocatedBytes()/1048576.0,m.eco,zones().c_str()); return b; }
}
