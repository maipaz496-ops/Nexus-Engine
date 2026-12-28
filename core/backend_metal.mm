#import <Metal/Metal.h>
#import <QuartzCore/CAMetalLayer.h>
#include <cstring>
#include "ixa.h"
#include "shader.h"
#include <map>
namespace ixa {
namespace {
constexpr const char* kLib=R"(#include <metal_stdlib>
using namespace metal;
typedef float2 vec2; typedef float4 vec4;
struct Quad { packed_float4 box, uv, p, clip; uchar4 c0, c1; packed_float4 m; };
struct V { float4 at [[position]]; float2 p, uv, pos; float2 h [[flat]]; float4 a [[flat]]; float4 clip [[flat]]; float4 c0 [[flat]]; float4 c1 [[flat]]; float4 m [[flat]]; };
vertex V vs(uint v [[vertex_id]], uint i [[instance_id]], const device Quad* q [[buffer(0)]], constant float2& size [[buffer(1)]]) {
  const device Quad& a = q[i]; float4 b = float4(a.box), P = float4(a.p), M = float4(a.m), U = float4(a.uv); V o; float2 k = float2(v & 1, v >> 1), h = b.zw * 0.5; float pad = 1.0 + P.w; float2 p = (k * 2.0 - 1.0) * (h + pad); o.p = p; o.h = h; float2 s = b.xy + h + p; s.x -= M.z * p.y; o.pos = s;
  o.uv = mix(U.xy, U.zw, (p + h) / max(b.zw, float2(1e-3))); o.a = P; o.clip = float4(a.clip); o.c0 = float4(a.c0) / 255.0; o.c1 = float4(a.c1) / 255.0; o.m = M; o.at = float4(s.x / size.x * 2.0 - 1.0, 1.0 - s.y / size.y * 2.0, 0.0, 1.0); return o; }
fragment float4 fs(V i [[stage_in]], texture2d<float> photo [[texture(0)]], texture2d<float> letters [[texture(1)]]) {
  constexpr sampler s0(filter::linear, mip_filter::linear, address::clamp_to_edge); constexpr sampler s1(filter::linear, address::clamp_to_edge); float2 cd = max(i.clip.xy - i.pos, i.pos - i.clip.zw); if (max(cd.x, cd.y) > 0.0) discard_fragment(); int m = int(i.m.x + 0.5); float2 vP = i.p, vH = i.h; float4 vA = i.a, vM = i.m;
  float t = vM.y < 0.5 ? (vP.y / vH.y) * 0.5 + 0.5 : vM.y < 1.5 ? (vP.x / vH.x) * 0.5 + 0.5 : ((vP.x / vH.x) + (vP.y / vH.y)) * 0.25 + 0.5; float4 c = mix(i.c0, i.c1, clamp(t, 0.0, 1.0)); float4 px = photo.sample(s0, i.uv); float d2 = letters.sample(s1, i.uv).r, w2 = max(fwidth(d2) * 0.75, 0.004);
  if (m == 2) { c.a *= smoothstep(0.5 - w2 - vM.w, 0.5 + w2 - vM.w, d2); if (vA.z > 0.0) c.a *= 1.0 - smoothstep(0.5 + vA.z - w2, 0.5 + vA.z + w2, d2); }
  else if (m == 4) { float r = length(vP), d = abs(r - vH.x + vA.z * 0.5) - vA.z * 0.5, a = atan2(vP.x, -vP.y) / 6.2831853; if (a < 0.0) a += 1.0; c = a <= vM.w ? i.c0 : i.c1; c.a *= clamp(0.5 - d, 0.0, 1.0); }
  else { float d = boxSd(vP, vH, vA.x, vA.y); if (vA.z > 0.0) d = abs(d + vA.z * 0.5) - vA.z * 0.5; c.a *= vA.w > 0.0 ? pow(1.0 - smoothstep(-vA.w, vA.w, d), 1.4) : clamp(0.5 - d, 0.0, 1.0);
    if (m == 1) c *= px; else if (m == 3) { float s = vM.w; float2 g = float2x2(0.7071, 0.7071, -0.7071, 0.7071) * vP / s; g = fract(g) - 0.5; float r = clamp(t, 0.0, 1.0) * 0.62; c.a = i.c0.a * clamp((r - length(g)) * s + 0.5, 0.0, 1.0) * clamp(0.5 - d, 0.0, 1.0); c.rgb = i.c0.rgb; } }
  return float4(c.rgb * c.a, c.a); })";
struct Metal final : Backend {
  CAMetalLayer* layer; id<MTLDevice> dev; id<MTLCommandQueue> queue; id<MTLRenderPipelineState> pipe; std::map<uint32_t,id<MTLTexture>> tex; uint32_t next=1; id<MTLBuffer> ring[3]; size_t used=0; int turn=0; dispatch_semaphore_t gate=dispatch_semaphore_create(3); id<MTLCommandBuffer> cmd; id<MTLRenderCommandEncoder> enc; id<CAMetalDrawable> show; float size[2]={1,1};
  explicit Metal(void* l):layer((__bridge CAMetalLayer*)l){ dev=layer.device; queue=[dev newCommandQueue]; NSError* e=nil; std::string src(kLib); const size_t at=src.find("struct Quad"); src.insert(at,IXA_SHADER_BODY); id<MTLLibrary> lib=[dev newLibraryWithSource:@(src.c_str()) options:nil error:&e]; if(!lib) NSLog(@"IXA shader %@",e);
    MTLRenderPipelineDescriptor* p=[MTLRenderPipelineDescriptor new]; p.vertexFunction=[lib newFunctionWithName:@"vs"]; p.fragmentFunction=[lib newFunctionWithName:@"fs"]; auto* c=p.colorAttachments[0]; c.pixelFormat=layer.pixelFormat; c.blendingEnabled=YES; c.sourceRGBBlendFactor=c.sourceAlphaBlendFactor=MTLBlendFactorOne; c.destinationRGBBlendFactor=c.destinationAlphaBlendFactor=MTLBlendFactorOneMinusSourceAlpha; pipe=[dev newRenderPipelineStateWithDescriptor:p error:&e]; if(!pipe) NSLog(@"IXA pipe %@",e); for(auto& b:ring) b=[dev newBufferWithLength:1<<20 options:MTLResourceStorageModeShared]; }
  uint32_t texture(int w,int h,int ch,const uint8_t* px) override { MTLTextureDescriptor* d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:ch==1?MTLPixelFormatR8Unorm:MTLPixelFormatRGBA8Unorm width:(NSUInteger)w height:(NSUInteger)h mipmapped:ch==4]; id<MTLTexture> t=[dev newTextureWithDescriptor:d]; [t replaceRegion:MTLRegionMake2D(0,0,(NSUInteger)w,(NSUInteger)h) mipmapLevel:0 withBytes:px bytesPerRow:(NSUInteger)(w*ch)]; if(ch==4&&t.mipmapLevelCount>1){ id<MTLCommandBuffer> b=[queue commandBuffer]; id<MTLBlitCommandEncoder> k=[b blitCommandEncoder]; [k generateMipmapsForTexture:t]; [k endEncoding]; [b commit]; } tex[next]=t; return next++; }
  void update(uint32_t t,int x,int y,int w,int h,const uint8_t* px) override { [tex[t] replaceRegion:MTLRegionMake2D((NSUInteger)x,(NSUInteger)y,(NSUInteger)w,(NSUInteger)h) mipmapLevel:0 withBytes:px bytesPerRow:(NSUInteger)w]; }
  void drop(uint32_t t) override { tex.erase(t); }
  void begin(int w,int h,const float c[4]) override { dispatch_semaphore_wait(gate,DISPATCH_TIME_FOREVER); turn=(turn+1)%3; used=0; size[0]=(float)w; size[1]=(float)h; show=[layer nextDrawable]; cmd=[queue commandBuffer]; dispatch_semaphore_t g=gate; [cmd addCompletedHandler:^(id<MTLCommandBuffer>){ dispatch_semaphore_signal(g); }]; enc=nil; if(!show) return;
    MTLRenderPassDescriptor* p=[MTLRenderPassDescriptor renderPassDescriptor]; p.colorAttachments[0].texture=show.texture; p.colorAttachments[0].loadAction=MTLLoadActionClear; p.colorAttachments[0].storeAction=MTLStoreActionStore; p.colorAttachments[0].clearColor=MTLClearColorMake(c[0]*c[3],c[1]*c[3],c[2]*c[3],c[3]); enc=[cmd renderCommandEncoderWithDescriptor:p]; [enc setRenderPipelineState:pipe]; }
  void draw(std::span<const Quad> q,uint32_t photo,uint32_t letters) override { if(q.empty()||!enc) return; const size_t n=q.size_bytes(); if(used+n>ring[turn].length){ ring[turn]=[dev newBufferWithLength:std::max<size_t>(ring[turn].length*2,n*2) options:MTLResourceStorageModeShared]; used=0; } std::memcpy((char*)ring[turn].contents+used,q.data(),n); [enc setVertexBuffer:ring[turn] offset:used atIndex:0]; [enc setVertexBytes:size length:8 atIndex:1]; [enc setFragmentTexture:tex[photo?photo:letters] atIndex:0]; [enc setFragmentTexture:tex[letters] atIndex:1]; [enc drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:4 instanceCount:q.size()]; used+=(n+255)&~(size_t)255; }
  void end() override { [enc endEncoding]; if(show) [cmd presentDrawable:show]; [cmd commit]; enc=nil; cmd=nil; show=nil; }
};
}
std::unique_ptr<Backend> makeMetal(void* layer){ return std::make_unique<Metal>(layer); }
}
