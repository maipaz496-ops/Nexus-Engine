// Pictures without a window: shot <scene.nxs> <out.ppm> WxH frames x y z yaw pitch fov [paths|plain|real] [hour] [move per frame]
#include "juego.h"
#include "renderer.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <chrono>
using namespace nx2;
int main(int c,char** v){
  if(c<11) return 2; Gpu g; std::string e; if(!g.start({},nullptr,nullptr,e)){ std::printf("%s\n",e.c_str()); return 1; } Renderer r; if(!r.create(g,v[1],e)){ std::printf("%s\n",e.c_str()); return 1; } std::printf("%s | %s | %s\n",g.name.c_str(),g.driver.c_str(),r.report().c_str());
  uint32_t w=1280,h=720; std::sscanf(v[3],"%ux%u",&w,&h); const int n=std::atoi(v[4]); Eye y{(float)atof(v[5]),(float)atof(v[6]),(float)atof(v[7]),(float)atof(v[8]),(float)atof(v[9]),(float)atof(v[10])}; Options o; o.text=std::getenv("NX_TEXT")!=nullptr; if(c>11){ o.paths=!std::strcmp(v[11],"paths"); o.plain=!std::strcmp(v[11],"plain"); } if(c>12) o.hour=(float)atof(v[12]); const float mv=c>13?(float)atof(v[13]):0; if(o.plain){ o.fog=0; } r.size(w,h,std::getenv("NX_SCALE")?(float)atof(std::getenv("NX_SCALE")):1.f);
  Juego rules; Hud hud; if(const char* l=std::getenv("NX_JUEGO")){ if(!rules.open(l,"/tmp",{Juego::kVersion,sizeof(Funciones),[](const char* s){ std::printf("%s\n",s); },[](float){},[](float){}},e)) std::printf("%s\n",e.c_str()); hud.set(rules.step({.dt=1.f/60,.x=y.x,.y=y.y,.z=y.z,.yaw=y.yaw})); }
  const auto t0=std::chrono::steady_clock::now(); for(int k=0;k<n;k++){ y.x+=mv; g.once([&](VkCommandBuffer cb){ r.record(cb,k&1,y,o,1.f/60.f,"NEXUS ENGINE 2\n"+g.name,rules.on()?&hud:nullptr); }); }
  const double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t0).count()/n; std::printf("%.0f ms por cuadro | %s\n",ms,r.timing((n-1)&1).c_str());
  Buffer b=g.buffer((VkDeviceSize)w*h*4,VK_BUFFER_USAGE_TRANSFER_DST_BIT,true); g.once([&](VkCommandBuffer cb){ VkBufferImageCopy q{}; q.imageSubresource={VK_IMAGE_ASPECT_COLOR_BIT,0,0,1}; q.imageExtent={w,h,1}; vkCmdCopyImageToBuffer(cb,r.out().i,VK_IMAGE_LAYOUT_GENERAL,b.b,1,&q); }); FILE* f=std::fopen(v[2],"wb"); std::fprintf(f,"P6\n%u %u\n255\n",w,h); const uint8_t* p=(const uint8_t*)b.map; for(size_t i=0;i<(size_t)w*h;i++) std::fwrite(p+i*4,1,3,f); std::fclose(f); g.drop(b); r.destroy(); g.stop(); return 0; }
