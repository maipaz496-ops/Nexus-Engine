#include "game.h"
#include "core/Profiler.h"
namespace royale {
namespace {
RenderSettings settingsFor(bool lite,bool fixedRes){
  RenderSettings s=RenderSettings::preset(lite?QualityLevel::Low:QualityLevel::High); s.lite=lite; s.shadows.enabled=true; s.shadows.filter=ShadowFilter::PCF3x3; s.shadows.cascadeCount=2; s.shadows.maxDistance=lite?32.f:70.f; s.shadows.cascadeResolution=lite?1024:2048; s.shadows.atlasSize=lite?2048:4096; s.shadows.maxShadowedLocalLights=0;
  s.renderScale=1; s.aaQuality=lite?AaQuality::Low:AaQuality::High; s.sharpness=.6f; if(lite){ s.ssao.enabled=false; s.probes.enabled=false; s.bloom.enabled=false; s.maxLightsPerObject=2; } auto& d=s.dynamicResolution; d.enabled=!fixedRes; d.targetFrameMs=22; d.minScale=.65f; d.maxScale=1; d.step=.05f; d.settleFrames=20;
  s.sky.timeOfDay=17.1f; s.sky.dayOfYear=355; s.sky.sunDiskSize=5; s.sky.cloudCoverage=.30f; s.sky.sunIntensity=7.5f; s.sky.ambientIntensity=.85f; s.color.exposureCompensation=-.35f; s.color.saturation=1.08f; s.color.contrast=1.05f; s.fog.density=.0035f; s.fog.startDistance=30; s.lod.cullScreenSize=.004f; return s; }
}
Game::~Game(){ rules_.close(); figure_.destroy(); }
bool Game::start(rhi::IRenderDevice& d,const GameDesc& g,std::string& err){
  dev_=&d; if(!rules_.open(g.rules,g.save,g.log,err)) return false; setModelTextureLimit(2048); renderer_=std::make_unique<Renderer>(d); jobs_=std::make_unique<JobSystem>(); renderer_->setJobSystem(jobs_.get()); world_.setJobSystem(jobs_.get()); AssetManagerDesc ad; ad.keepCpuGeometry=false; assets_=std::make_unique<AssetManager>(*renderer_,ad); renderer_->settings=settingsFor(g.lite,g.fixedResolution); if(g.deviceMemory) renderer_->configureMemory(g.deviceMemory,g.deviceMemory/3); scene_=std::make_unique<Scene>();
  if(!level_.buildTraining(*renderer_,*scene_,*assets_,world_,g.assets,err)||!kind_.load(*assets_,*renderer_,g.assets,err)||!player_.create(world_,{0,.05f,26},1,err)||!figure_.create(kind_,*assets_,*renderer_,*scene_,1,err)||!ui_.create(*renderer_,g.assets,err)) return false;
  if(const TextureId clouds=renderer_->textures().load(g.assets+"/models/park/nubes.png",TextureUsage::Data);clouds.valid()) renderer_->setCloudTexture(clouds);
  camera_.set(0,-.14f); can_=rules_.step({.z=26.f},hud_.text); renderer_->setUi(&ui_.layer()); resize(g.width,g.height); world_.step(); level_.syncProps(); ready_=true; return true; }
void Game::resize(uint32_t w,uint32_t h){ if(!w||!h) return; w_=(float)w; h_=(float)h; renderer_->resize(w,h); ui_.resize(w_,h_); }
void Game::frame(float real,const Input& extra){
  if(!ready_) return; const uint64_t t0=cpuClockNs(); const float dt=std::clamp(real,1e-4f,.1f); slow_+=(std::clamp(real,.001f,1.f)-slow_)*(slow_>0?.05f:1.f); fps_=1.f/slow_; Input in=extra; ui_.take(in); camera_.turn(in.lookX,in.lookY);
  // ---- what the fingers ask for stays asked until a physics step has seen it
  jump_|=in.jump; if(in.stance>=0) asked_=(int)player_.stance()==in.stance?0:in.stance;
  can_=rules_.step({.dt=dt,.x=player_.feet().x,.y=player_.feet().y,.z=player_.feet().z,.speed=player_.speed(),.landed=player_.landed(),.grounded=player_.grounded(),.wantsSprint=in.sprint&&std::hypot(in.moveX,in.moveY)>.3f,.stance=player_.stance(),.restart=in.restart},hud_.text);
  if(can_.respawn){ player_.teleport({can_.spawnX,can_.spawnY,can_.spawnZ},in.restart?0.f:player_.heading()); if(in.restart) camera_.set(0,-.14f); }
  const float step=world_.settings.fixedDt; acc_=std::min(acc_+dt,step*6); while(acc_>=step){ acc_-=step; Input s=in; s.jump=jump_; s.stance=asked_; jump_=false; asked_=-1; player_.step(step,s,camera_.yaw(),can_); world_.step(); }
  level_.syncProps(); const float a=acc_/step; camera_.update(dt,player_,a,world_,!can_.alive); figure_.update(dt,player_,a,camera_.get().forward(),world_,true,can_.alive!=0); scene_->updateTransforms();
  hud_.health=can_.health; hud_.stamina=can_.stamina; hud_.stance=player_.stance(); hud_.sprinting=player_.sprinting(); hud_.mark=can_.hasMark!=0; if(hud_.mark){ const Camera& c=camera_.get(); const Vec3 m{can_.markX,can_.markY+1.1f,can_.markZ}, d=m-c.position; const float z=dot(d,c.forward()), x=dot(d,c.right()), y=dot(d,cross(c.right(),c.forward())), k=1.f/std::tan(c.fovY*.5f); hud_.markDist=length(Vec3{can_.markX,can_.markY,can_.markZ}-player_.feet()); if(z>.2f){ hud_.markX=w_*.5f+x/z*k*h_*.5f; hud_.markY=h_*.5f-y/z*k*h_*.5f; } else { hud_.markX=x>0?w_:0; hud_.markY=h_*.5f; } }
  if(showStats){ char s[96]; std::snprintf(s,sizeof s,"%.0f fps  GPU %.1f  CPU %.1f ms  %.0f%%",fps_,dev_->lastGpuFrameMs(),cpu_,stats_.renderScale*100.f); hud_.stats=s; } else hud_.stats.clear();
  ui_.draw(hud_); stats_=renderer_->render(*scene_,camera_.get()); cpu_+=((float)((double)(cpuClockNs()-t0)*1e-6)-cpu_)*.08f; }
}
