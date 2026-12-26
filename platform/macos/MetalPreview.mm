#include "MetalPreview.h"
#import "MetalDevice.h"
MetalPreview MetalPreview::create(uint32_t w,uint32_t h,const std::string& lib,std::string* e){ MetalPreview p; p.w=w; p.h=h; p.dev=nx::rhi::createMetalDeviceHeadless(nil,w,h,lib); if(!p.dev&&e) *e="no Metal device, or "+lib+" does not open"; if(p.dev) printf("device: %s (Metal)\n",nx::rhi::metalDeviceName(*p.dev).c_str()); return p; }
bool MetalPreview::readbackDrawable(std::vector<uint8_t>& o,uint32_t& a,uint32_t& b){ return nx::rhi::metalReadback(*dev,o,a,b); }
std::vector<std::string> MetalPreview::diagnostics()const{ return nx::rhi::metalDiagnostics(*dev).messages; }
