#pragma once
// Nexus Engine 2: draws a scene by following rays. What a frame does:
//   trace      what the eye sees, the lamps on it (one shadow ray), light that bounces, what the surface mirrors, the glow of the air
//   temporal   joins it with the frames before    atrous x5  smooths the noise that is left    compose  taa  bloom  exposure  final
#include "gpu.h"
#include "hud.h"
#include <array>
#include <memory>
namespace nx2 {
struct Options { float hour=22.f; int bounces=2; bool paths=false, plain=false; float wet=1, rain=1, fog=1; float scale=1.f; bool text=true; };   // paths: slow and exact; plain: what an ordinary engine would show; scale: size of the picture that is worked out
struct Eye { float x=0,y=1.65f,z=0,yaw=0,pitch=0,fov=62; };      // yaw 0 looks along -z, to the right positive; degrees
struct Scene { std::vector<float> boxes; Eye start; size_t triangles=0; };
class Renderer {
public:
  bool create(Gpu& g,const std::string& scene,std::string& err); void destroy();
  void size(uint32_t w,uint32_t h,float scale);
  void record(VkCommandBuffer c,int slot,const Eye& e,const Options& o,float dt,const std::string& text,const Hud* hud=nullptr);   // the picture ends in out(), layout GENERAL
  const Image& out()const{ return out_; } const Scene& scene()const{ return scene_; } uint32_t innerW()const{ return w_; } uint32_t innerH()const{ return h_; }
  std::string timing(int slot); std::string report()const;
private:
  void images(); void lampGrid(const float* lamps); void build(const std::vector<struct GeoIn>& geo,const std::vector<uint32_t>& meshes,const std::vector<struct InstIn>& inst); void pass(VkCommandBuffer c,int p,int a,int b,uint32_t x,uint32_t y,uint64_t frame); void mark(VkCommandBuffer c,int slot,const char* n);
  Gpu* g_=nullptr; Scene scene_; Buffer vtx_,idx_,geo_,mat_,light_,grid_,expo_,font_,frame_[2],words_[2],tlasB_,blasB_; std::vector<VkAccelerationStructureKHR> blas_; VkAccelerationStructureKHR tlas_=VK_NULL_HANDLE; std::vector<Image> tex_; std::array<Image,40> im_{}; Image out_; VkSampler samp_=VK_NULL_HANDLE; VkDescriptorSetLayout sl_=VK_NULL_HANDLE; VkDescriptorPool dp_=VK_NULL_HANDLE; VkDescriptorSet set_=VK_NULL_HANDLE; VkPipelineLayout pl_=VK_NULL_HANDLE; std::array<VkPipeline,12> pipe_{}; VkQueryPool q_[2]{}; std::vector<const char*> names_[2]; uint32_t hudSeen_[2]{};
  float gridMin_[4]{}; uint32_t gridN_[4]{}; uint32_t lights_=0; std::vector<float> steam_; uint32_t w_=0,h_=0,ow_=0,oh_=0, n_=0, still_=0; float time_=0; float last_[16]{}, lastEye_[4]{}, lastJ_[2]{}; Eye e0_{}; Options o0_{}; bool fresh_=true;
};
}
