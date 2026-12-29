#pragma once
// Draws the panels of the studio with the RHI of the engine, so the same code runs on DirectX 12, Metal and Vulkan.
#include "rhi/RHI.h"
#include <vector>
struct ImDrawData;
namespace ragon {
class Pincel {
public:
  explicit Pincel(nx::rhi::IRenderDevice& d):d_(d){} ~Pincel(); bool font(); void draw(const ImDrawData* data,float scale);      // font: after the letters were chosen; scale: pixels in a unit
private:
  void room(std::vector<nx::rhi::BufferHandle>& v,size_t& have,size_t need); nx::rhi::IRenderDevice& d_; nx::rhi::PipelineHandle pipe_; nx::rhi::SamplerHandle smp_; nx::rhi::TextureHandle font_; std::vector<nx::rhi::BufferHandle> corners_, order_; size_t haveC_=0, haveO_=0; uint32_t frame_=0; std::vector<uint8_t> tmpC_; std::vector<uint32_t> tmpO_;
};
}
