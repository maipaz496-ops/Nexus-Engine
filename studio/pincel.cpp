#include "pincel.h"
#include "imgui.h"
#include <algorithm>
#include <cstring>
namespace ragon {
using namespace nx;
static_assert(sizeof(ImDrawVert)==20&&sizeof(ImDrawIdx)==4,"studio.vert reads this layout");
Pincel::~Pincel(){ for(auto b:corners_) d_.destroy(b); for(auto b:order_) d_.destroy(b); if(font_.valid()) d_.destroy(font_); }
bool Pincel::font(){ unsigned char* px=nullptr; int w=0,h=0; ImGui::GetIO().Fonts->GetTexDataAsRGBA32(&px,&w,&h); if(!px) return false; rhi::TextureDesc t; t.width=(uint32_t)w; t.height=(uint32_t)h; t.format=rhi::PixelFormat::RGBA8Unorm; t.initialData=px; t.debugName="StudioFont"; font_=d_.createTexture(t); ImGui::GetIO().Fonts->SetTexID((ImTextureID)font_.id);
  rhi::SamplerDesc s; s.addressU=s.addressV=rhi::AddressMode::ClampToEdge; smp_=d_.createSampler(s); rhi::PipelineDesc p; p.vertexFunction="vs_studio"; p.fragmentFunction="fs_studio"; p.depthTest=p.depthWrite=p.cullBack=false; p.blend=rhi::BlendMode::PremultipliedAlpha; p.vertexLayout=rhi::VertexLayout::None; p.colorCount=1; p.colorFormats[0]=rhi::PixelFormat::Drawable; p.depthFormat=rhi::PixelFormat::Invalid; p.debugName="Studio"; pipe_=d_.createPipeline(p); return font_.valid()&&pipe_.valid(); }
void Pincel::room(std::vector<rhi::BufferHandle>& v,size_t& have,size_t need){ if(need<=have&&!v.empty()) return; size_t n=std::max<size_t>(have,1u<<18); while(n<need) n*=2; for(auto b:v) d_.destroy(b); v.clear(); for(uint32_t i=0;i<std::max(1u,d_.caps().framesInFlight);i++){ rhi::BufferDesc b; b.size=n; b.usage=rhi::BufferUsage::Storage; b.debugName="Studio"; v.push_back(d_.createBuffer(b)); } have=n; }
void Pincel::draw(const ImDrawData* data,float scale){
  if(!data||data->TotalIdxCount<=0||!pipe_.valid()) return; tmpC_.resize((size_t)data->TotalVtxCount*20); tmpO_.resize((size_t)data->TotalIdxCount); size_t c=0, o=0; for(const ImDrawList* l:data->CmdLists){ std::memcpy(tmpC_.data()+c,l->VtxBuffer.Data,(size_t)l->VtxBuffer.Size*20); c+=(size_t)l->VtxBuffer.Size*20; std::memcpy(tmpO_.data()+o,l->IdxBuffer.Data,(size_t)l->IdxBuffer.Size*4); o+=(size_t)l->IdxBuffer.Size; }
  room(corners_,haveC_,c); room(order_,haveO_,o*4); const size_t k=frame_++%corners_.size(); d_.updateBuffer(corners_[k],0,tmpC_.data(),c); d_.updateBuffer(order_[k],0,tmpO_.data(),o*4);
  rhi::RenderPassDesc pd; pd.toDrawable=true; pd.drawableDepth=false; pd.loadDrawable=true; pd.debugName="Studio"; d_.beginRenderPass(pd); d_.setPipeline(pipe_); d_.setVertexBuffer(corners_[k],0); d_.setVertexBuffer(order_[k],1); d_.setFragmentSampler(smp_,0); uint32_t firstO=0, firstC=0; ImTextureID was=0;
  struct { float place[4]; uint32_t first[4]; } P{{data->DisplaySize.x,data->DisplaySize.y,data->DisplayPos.x,data->DisplayPos.y},{}};
  for(const ImDrawList* l:data->CmdLists){ for(const ImDrawCmd& q:l->CmdBuffer){ if(q.UserCallback||!q.ElemCount) continue; const float clip[4]={(q.ClipRect.x-data->DisplayPos.x)*scale,(q.ClipRect.y-data->DisplayPos.y)*scale,(q.ClipRect.z-data->DisplayPos.x)*scale,(q.ClipRect.w-data->DisplayPos.y)*scale}; if(clip[2]<=clip[0]||clip[3]<=clip[1]) continue;
      if(q.GetTexID()!=was){ was=q.GetTexID(); rhi::TextureHandle t; t.id=(uint32_t)was; d_.setFragmentTexture(t,0); } P.first[0]=firstO+q.IdxOffset; P.first[1]=firstC+q.VtxOffset; d_.setVertexBytes(&P,sizeof P,2); d_.setFragmentBytes(clip,sizeof clip,0); d_.draw(q.ElemCount); } firstO+=(uint32_t)l->IdxBuffer.Size; firstC+=(uint32_t)l->VtxBuffer.Size; }
  d_.endRenderPass(); }
}
