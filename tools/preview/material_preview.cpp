// The material panel of the editor without a phone: opens a new project, brings a model in, applies presets to its parts through the same commands as MaterialSheet.swift and saves pictures.
//   material_preview manifest.json model.glb project-folder out-prefix [WxH]     commands on stdin:  part <name> | preset <id> | knob <key> <0..1> | before 0/1 | cam yaw pitch distance height | shot <name> | chips <name>
#include "editor/Editor.h"
#include "assets/AssetManager.h"
#include "core/Json.h"
#include "render/MaterialKinds.h"
#include "render/Renderer.h"
#include "rhi/vulkan/VulkanDevice.h"
#include "scene/Scene.h"
#include "world/World.h"
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>
using namespace nx;
static void ppm(const std::string& f,const std::vector<uint8_t>& px,uint32_t w,uint32_t h,bool bgr){ std::ofstream o(f,std::ios::binary); o<<"P6\n"<<w<<" "<<h<<"\n255\n"; for(size_t i=0;i<(size_t)w*h;i++) for(int c=0;c<3;c++) o.put((char)px[i*4+(size_t)(bgr?2-c:c)]); }
int main(int c,char** v){
  if(c<5){ std::printf("usage: material_preview manifest model project out [WxH]\n"); return 2; } uint32_t W=1080,H=1300; if(c>5) std::sscanf(v[5],"%ux%u",&W,&H);
  rhi::VulkanDeviceDesc d; d.width=W; d.height=H; d.shaderManifest=v[1]; std::string e; auto dev=rhi::createVulkanDevice(d,&e); if(!dev){ std::printf("device: %s\n",e.c_str()); return 1; } int bad=0;
  { Renderer R(*dev); AssetManagerDesc ad; ad.backgroundThread=false; AssetManager A(R,ad); Scene S; World wo(S,R,A); editor::Editor ed(wo); ed.phoneLook=true; R.settings=RenderSettings::preset(QualityLevel::Medium); R.settings.samples=4;
    if(!ed.openProject(v[3],&e)){ std::printf("project: %s\n",e.c_str()); return 1; } ed.resizeViewport(W,H); ed.showGrid=false; ed.showAxes=false; ed.showIcons=false; ed.showSelectionBounds=false;
    const ObjectId sun=ed.createLight(LightType::Directional); (void)sun; const ObjectId o=ed.importModel(v[2],&e); if(!o){ std::printf("model: %s\n",e.c_str()); return 1; } ed.update(); A.waitIdle(); ed.update(); std::string path, line;
    const auto act=[&](const char* a,Json j){ Json r=ed.perform(a,j); if(!r["ok"].asBool()){ bad++; std::printf("BAD  %s: %s\n",a,r["error"].asString().c_str()); } return r; };
    while(std::getline(std::cin,line)){ std::istringstream in(line); std::string k, s; in>>k; Json j=Json::object();
      if(k=="part"){ in>>s; ed.select(o); Json p=ed.panel("materials"); int at=-1; for(size_t i=0;i<p["importedMaterials"].size();i++) if(p["importedMaterials"].at(i)["name"].asString()==s) at=p["importedMaterials"].at(i)["index"].asInt(); j.set("id",(uint64_t)o); j.set("index",at); path=act("material.edit",j)["path"].asString(); ed.select(0); }
      else if(k=="preset"){ in>>s; j.set("path",path); j.set("preset",s); act("material.preset",j); }
      else if(k=="knob"){ float x=0; in>>s>>x; j.set("path",path); j.set("key",s); j.set("value",x); act("material.setParam",j); }
      else if(k=="color"){ float r=1,g=1,b=1; in>>s>>r>>g>>b; Json a=Json::array(); a.push(r); a.push(g); a.push(b); j.set("path",path); j.set("key",s); j.set("value",a); act("material.setParam",j); }
      else if(k=="before"){ int on=0; in>>on; j.set("path",path); j.set("before",on!=0); act("material.compare",j); }
      else if(k=="undo") act("edit.undo",j);
      else if(k=="cam"){ float y=0,p=0,dist=2,h=1.4f; in>>y>>p>>dist>>h; ed.camera.yaw=y*kPi/180.f; ed.camera.pitch=p*kPi/180.f; ed.camera.distance=dist; ed.camera.target={0,h,0}; }
      else if(k=="shot"){ in>>s; for(int i=0;i<3;i++) ed.frame(1.f/60); std::vector<uint8_t> px; uint32_t w=0,h=0; if(dev->readbackDrawable(px,w,h)) ppm(std::string(v[4])+s+".ppm",px,w,h,true); }
      else if(k=="chips"){ in>>s; const auto& P=materialPresets(); const uint32_t n=128, cols=8, rows=((uint32_t)P.size()+cols-1)/cols; std::vector<uint8_t> px((size_t)n*cols*n*rows*4,38); for(size_t i=0;i<P.size();i++){ const Image im=materialChip(P[i],n); for(uint32_t y=0;y<n;y++) for(uint32_t x=0;x<n;x++) for(int q=0;q<3;q++){ uint8_t& t=px[((i/cols*n+y)*(size_t)n*cols+i%cols*n+x)*4+(size_t)q]; const uint8_t* f=&im.pixels[((size_t)y*n+x)*4]; t=(uint8_t)((f[q]*f[3]+t*(255-f[3]))/255); } } ppm(std::string(v[4])+s+".ppm",px,n*cols,n*rows,false); } } }
  std::printf("validation errors: %zu\n",dev->validationErrorCount()); return bad?1:0; }
