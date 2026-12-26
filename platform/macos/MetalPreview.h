#pragma once
// The game drawn on a Mac by the Metal backend of the iPhone, without a window: what play_preview needs of a device (compare rhi/vulkan/VulkanDevice.h).
#include "rhi/RHI.h"
#include <memory>
#include <string>
#include <vector>
struct MetalPreview {
  std::unique_ptr<nx::rhi::IRenderDevice> dev; uint32_t w=0, h=0;
  static MetalPreview create(uint32_t w,uint32_t h,const std::string& metallib,std::string* error);
  explicit operator bool()const{ return dev!=nullptr; } nx::rhi::IRenderDevice& operator*(){ return *dev; } MetalPreview* operator->(){ return this; }
  bool readbackDrawable(std::vector<uint8_t>& bgra,uint32_t& w,uint32_t& h); std::vector<std::string> diagnostics()const; size_t validationErrorCount()const{ return diagnostics().size(); }
  struct PassTime { std::string name; float ms; }; std::vector<PassTime> passTimes()const{ return {{"gpu",dev->lastGpuFrameMs()}}; }
  void releaseSurface(){} bool restoreSurface(uint32_t,uint32_t){ return true; } };
