#pragma once
// DirectX 12 backend of nx::rhi::IRenderDevice for Windows 10 / 11: native, no translation layer. The shaders are platform/windows/Shaders (tools/shaders/build_hlsl.py), compiled to DXIL by dxc.
// Slots: register space 0 = buffers of the vertex stage, 1 = buffers of the pixel stage, 2 = pictures, 3 = samplers; the register is the slot number of engine/render/GpuTypes.h.
#include "../RHI.h"
#include <memory>
#include <string>
#include <vector>
namespace nx::rhi {
struct D3D12DeviceDesc {
  uint32_t width=256,height=256;
  void* window=nullptr;             // HWND; nullptr: headless, the picture can be read back
  std::string shaders;              // folder with shaders.txt and <function>.dxil
  bool debug=false;                 // the debug layer of Windows, when it is installed
  bool software=false;              // WARP, the software GPU of Windows (tests)
  bool vsync=true;
};
class ID3D12RenderDevice:public IRenderDevice {
public:
  virtual std::string deviceName()const=0;
  virtual bool isSoftwareDevice()const=0;
  virtual size_t videoMemory()const=0;                                                                      // bytes of its own
  virtual void setVsync(bool on)=0;
  virtual bool lost()const=0;                                                                               // the GPU was reset or taken away
  virtual bool readbackDrawable(std::vector<uint8_t>& bgra,uint32_t& w,uint32_t& h)=0;                      // what was drawn last; also with a window (screenshots), outside a frame
  virtual std::vector<std::string> diagnostics()const=0;
  virtual size_t validationErrorCount()const=0;
};
std::unique_ptr<ID3D12RenderDevice> createD3D12Device(const D3D12DeviceDesc&,std::string* error=nullptr);
}
