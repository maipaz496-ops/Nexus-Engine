#include "gpu.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <stdexcept>
#ifndef _WIN32
#include <dlfcn.h>
#endif
#define X(f) PFN_##f f=nullptr;
NX_VK_GLOBAL(X) NX_VK_INSTANCE(X) NX_VK_SURFACE(X) NX_VK_DEVICE(X) NX_VK_SWAP(X)
#undef X
namespace nx2 {
std::string words(VkResult r){ switch(r){ case VK_SUCCESS: return "ok"; case VK_ERROR_DEVICE_LOST: return "la placa de video dejo de responder"; case VK_ERROR_OUT_OF_DEVICE_MEMORY: return "falta memoria de video"; case VK_ERROR_OUT_OF_HOST_MEMORY: return "falta memoria"; case VK_ERROR_EXTENSION_NOT_PRESENT: return "falta una extension"; case VK_ERROR_FEATURE_NOT_PRESENT: return "falta una funcion de la placa"; default: return "codigo "+std::to_string((int)r); } }
void check(VkResult r,const char* what){ if(r<0) throw std::runtime_error(std::string(what)+": "+words(r)); }
bool Gpu::start(const std::vector<const char*>& sx,const MakeSurface& make,VkSurfaceKHR* surface,std::string& err){
  PFN_vkGetInstanceProcAddr get=nullptr;
#ifdef _WIN32
  HMODULE lib=LoadLibraryA("vulkan-1.dll"); if(lib) get=(PFN_vkGetInstanceProcAddr)(void*)GetProcAddress(lib,"vkGetInstanceProcAddr");
#else
  void* lib=dlopen("libvulkan.so.1",RTLD_NOW); if(lib) get=(PFN_vkGetInstanceProcAddr)dlsym(lib,"vkGetInstanceProcAddr");
#endif
  if(!get){ err="No encontre Vulkan en esta PC. Actualiza el driver de la placa de video."; return false; }
#define X(f) f=(PFN_##f)get(VK_NULL_HANDLE,#f);
  NX_VK_GLOBAL(X)
#undef X
  VkApplicationInfo ai{VK_STRUCTURE_TYPE_APPLICATION_INFO}; ai.pApplicationName="BLOODLINE 2099"; ai.pEngineName="Nexus Engine"; ai.engineVersion=2; ai.apiVersion=VK_API_VERSION_1_2;
  VkInstanceCreateInfo ci{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO}; ci.pApplicationInfo=&ai; ci.enabledExtensionCount=(uint32_t)sx.size(); ci.ppEnabledExtensionNames=sx.data(); const char* layer="VK_LAYER_KHRONOS_validation"; if(std::getenv("NX_VALID")){ ci.enabledLayerCount=1; ci.ppEnabledLayerNames=&layer; validation=true; }
  if(VkResult r=vkCreateInstance(&ci,nullptr,&inst);r){ err="Vulkan no arranca: "+words(r)+". Actualiza el driver de la placa de video."; return false; }
#define X(f) f=(PFN_##f)get(inst,#f);
  NX_VK_INSTANCE(X) NX_VK_SURFACE(X)
#undef X
  if(make){ if(VkResult r=make(inst,surface);r){ err="No pude preparar la ventana: "+words(r); return false; } }
  uint32_t n=0; vkEnumeratePhysicalDevices(inst,&n,nullptr); std::vector<VkPhysicalDevice> all(n); vkEnumeratePhysicalDevices(inst,&n,all.data()); const char* need[]={VK_KHR_ACCELERATION_STRUCTURE_EXTENSION_NAME,VK_KHR_RAY_QUERY_EXTENSION_NAME,VK_KHR_DEFERRED_HOST_OPERATIONS_EXTENSION_NAME}; int best=-1; std::string seen;
  for(VkPhysicalDevice p:all){ VkPhysicalDeviceProperties q; vkGetPhysicalDeviceProperties(p,&q); uint32_t m=0; vkEnumerateDeviceExtensionProperties(p,nullptr,&m,nullptr); std::vector<VkExtensionProperties> e(m); vkEnumerateDeviceExtensionProperties(p,nullptr,&m,e.data()); int have=0; for(const char* k:need) for(auto& x:e) have+=!std::strcmp(k,x.extensionName);
    seen+=(seen.empty()?"":", ")+std::string(q.deviceName); if(have<3) continue; uint32_t fc=0; vkGetPhysicalDeviceQueueFamilyProperties(p,&fc,nullptr); std::vector<VkQueueFamilyProperties> f(fc); vkGetPhysicalDeviceQueueFamilyProperties(p,&fc,f.data());
    for(uint32_t i=0;i<fc;i++){ if(!(f[i].queueFlags&VK_QUEUE_COMPUTE_BIT)||!(f[i].queueFlags&VK_QUEUE_GRAPHICS_BIT)) continue; VkBool32 can=VK_TRUE; if(surface&&*surface) vkGetPhysicalDeviceSurfaceSupportKHR(p,i,*surface,&can); if(!can) continue; const int score=q.deviceType==VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU?3:q.deviceType==VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU?2:1; if(score>best){ best=score; phys=p; family=i; props=q; } break; } }
  if(best<0){ err="Esta version necesita una placa con ray tracing (NVIDIA RTX, AMD RX 6000 o mas nueva, Intel Arc).\nPlacas encontradas: "+(seen.empty()?"ninguna":seen); return false; }
  name=props.deviceName; vkGetPhysicalDeviceMemoryProperties(phys,&mem_); nsPerTick=props.limits.timestampPeriod;
  VkPhysicalDeviceDriverProperties dp{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRIVER_PROPERTIES}; VkPhysicalDeviceAccelerationStructurePropertiesKHR ap{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ACCELERATION_STRUCTURE_PROPERTIES_KHR}; ap.pNext=&dp; VkPhysicalDeviceProperties2 p2{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2}; p2.pNext=&ap; vkGetPhysicalDeviceProperties2(phys,&p2); driver=std::string(dp.driverName)+" "+dp.driverInfo; scratchAlign=std::max(64u,ap.minAccelerationStructureScratchOffsetAlignment);
  VkPhysicalDeviceRayQueryFeaturesKHR rq{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_QUERY_FEATURES_KHR}; rq.rayQuery=VK_TRUE; VkPhysicalDeviceAccelerationStructureFeaturesKHR as{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ACCELERATION_STRUCTURE_FEATURES_KHR}; as.accelerationStructure=VK_TRUE; as.pNext=&rq;
  VkPhysicalDeviceVulkan12Features v12{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES}; v12.pNext=&as; v12.bufferDeviceAddress=v12.descriptorIndexing=v12.runtimeDescriptorArray=v12.shaderSampledImageArrayNonUniformIndexing=v12.descriptorBindingPartiallyBound=v12.scalarBlockLayout=VK_TRUE;
  VkPhysicalDeviceFeatures2 f2{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2}; f2.pNext=&v12; f2.features.samplerAnisotropy=f2.features.textureCompressionBC=f2.features.shaderInt64=f2.features.shaderStorageImageWriteWithoutFormat=VK_TRUE;
  std::vector<const char*> dx(need,need+3); if(surface&&*surface) dx.push_back(VK_KHR_SWAPCHAIN_EXTENSION_NAME); const float one=1; VkDeviceQueueCreateInfo qi{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO}; qi.queueFamilyIndex=family; qi.queueCount=1; qi.pQueuePriorities=&one;
  VkDeviceCreateInfo di{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO}; di.pNext=&f2; di.queueCreateInfoCount=1; di.pQueueCreateInfos=&qi; di.enabledExtensionCount=(uint32_t)dx.size(); di.ppEnabledExtensionNames=dx.data(); if(VkResult r=vkCreateDevice(phys,&di,nullptr,&dev);r){ err=name+": "+words(r)+". Actualiza el driver."; return false; }
#define X(f) f=(PFN_##f)vkGetDeviceProcAddr(dev,#f);
  NX_VK_DEVICE(X) NX_VK_SWAP(X)
#undef X
  vkGetDeviceQueue(dev,family,0,&queue); VkCommandPoolCreateInfo pi{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO}; pi.queueFamilyIndex=family; check(vkCreateCommandPool(dev,&pi,nullptr,&pool_),"comandos"); VkCommandBufferAllocateInfo ca{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO}; ca.commandPool=pool_; ca.commandBufferCount=1; check(vkAllocateCommandBuffers(dev,&ca,&cb_),"comandos"); return true; }
void Gpu::stop(){ if(dev){ vkDeviceWaitIdle(dev); vkDestroyCommandPool(dev,pool_,nullptr); vkDestroyDevice(dev,nullptr); dev=VK_NULL_HANDLE; } }
uint32_t Gpu::type(uint32_t bits,VkMemoryPropertyFlags want){ for(uint32_t i=0;i<mem_.memoryTypeCount;i++) if((bits>>i&1)&&(mem_.memoryTypes[i].propertyFlags&want)==want) return i; throw std::runtime_error("memoria: no hay del tipo pedido"); }
Buffer Gpu::buffer(VkDeviceSize n,VkBufferUsageFlags u,bool cpu){
  Buffer b; b.size=std::max<VkDeviceSize>(n,16); VkBufferCreateInfo i{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO}; i.size=b.size; i.usage=u|VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT; check(vkCreateBuffer(dev,&i,nullptr,&b.b),"buffer"); VkMemoryRequirements r; vkGetBufferMemoryRequirements(dev,b.b,&r); VkMemoryAllocateFlagsInfo f{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_FLAGS_INFO}; f.flags=VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_BIT;
  VkMemoryAllocateInfo a{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO}; a.pNext=&f; a.allocationSize=r.size; a.memoryTypeIndex=type(r.memoryTypeBits,cpu?VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT:VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT); check(vkAllocateMemory(dev,&a,nullptr,&b.m),"memoria"); check(vkBindBufferMemory(dev,b.b,b.m,0),"memoria"); if(!cpu) used+=r.size; if(cpu) check(vkMapMemory(dev,b.m,0,VK_WHOLE_SIZE,0,&b.map),"memoria");
  VkBufferDeviceAddressInfo q{VK_STRUCTURE_TYPE_BUFFER_DEVICE_ADDRESS_INFO}; q.buffer=b.b; b.at=vkGetBufferDeviceAddress(dev,&q); return b; }
void Gpu::drop(Buffer& b){ if(b.b) vkDestroyBuffer(dev,b.b,nullptr); if(b.m) vkFreeMemory(dev,b.m,nullptr); b=Buffer{}; }
Buffer Gpu::upload(const void* p,VkDeviceSize n,VkBufferUsageFlags u){ Buffer s=buffer(n,VK_BUFFER_USAGE_TRANSFER_SRC_BIT,true); if(n) std::memcpy(s.map,p,n); Buffer d=buffer(n,u|VK_BUFFER_USAGE_TRANSFER_DST_BIT,false); once([&](VkCommandBuffer c){ VkBufferCopy r{0,0,s.size}; vkCmdCopyBuffer(c,s.b,d.b,1,&r); }); drop(s); return d; }
Image Gpu::image(uint32_t w,uint32_t h,VkFormat f,VkImageUsageFlags u,uint32_t mips){
  Image o; o.w=w; o.h=h; o.f=f; o.mips=mips; VkImageCreateInfo i{VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO}; i.imageType=VK_IMAGE_TYPE_2D; i.format=f; i.extent={w,h,1}; i.mipLevels=mips; i.arrayLayers=1; i.samples=VK_SAMPLE_COUNT_1_BIT; i.usage=u; check(vkCreateImage(dev,&i,nullptr,&o.i),"imagen"); VkMemoryRequirements r; vkGetImageMemoryRequirements(dev,o.i,&r);
  VkMemoryAllocateInfo a{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO}; a.allocationSize=r.size; a.memoryTypeIndex=type(r.memoryTypeBits,VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT); check(vkAllocateMemory(dev,&a,nullptr,&o.m),"memoria de video"); check(vkBindImageMemory(dev,o.i,o.m,0),"imagen"); used+=r.size;
  VkImageViewCreateInfo v{VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO}; v.image=o.i; v.viewType=VK_IMAGE_VIEW_TYPE_2D; v.format=f; v.subresourceRange={VK_IMAGE_ASPECT_COLOR_BIT,0,mips,0,1}; check(vkCreateImageView(dev,&v,nullptr,&o.v),"imagen"); return o; }
void Gpu::drop(Image& i){ if(i.v) vkDestroyImageView(dev,i.v,nullptr); if(i.i) vkDestroyImage(dev,i.i,nullptr); if(i.m) vkFreeMemory(dev,i.m,nullptr); i=Image{}; }
void Gpu::once(const std::function<void(VkCommandBuffer)>& f){ check(vkResetCommandPool(dev,pool_,0),"comandos"); VkCommandBufferBeginInfo b{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO}; b.flags=VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT; check(vkBeginCommandBuffer(cb_,&b),"comandos"); f(cb_); check(vkEndCommandBuffer(cb_),"comandos"); VkSubmitInfo s{VK_STRUCTURE_TYPE_SUBMIT_INFO}; s.commandBufferCount=1; s.pCommandBuffers=&cb_; check(vkQueueSubmit(queue,1,&s,VK_NULL_HANDLE),"envio"); check(vkQueueWaitIdle(queue),"envio"); }
VkPipeline Gpu::compute(VkPipelineLayout l,const uint32_t* code,size_t bytes,std::string& err){ VkShaderModuleCreateInfo m{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO}; m.codeSize=bytes; m.pCode=code; VkShaderModule sm; if(vkCreateShaderModule(dev,&m,nullptr,&sm)){ err="shader"; return VK_NULL_HANDLE; } VkComputePipelineCreateInfo c{VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO}; c.stage={VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO}; c.stage.stage=VK_SHADER_STAGE_COMPUTE_BIT; c.stage.module=sm; c.stage.pName="main"; c.layout=l; VkPipeline p=VK_NULL_HANDLE; if(VkResult r=vkCreateComputePipelines(dev,VK_NULL_HANDLE,1,&c,nullptr,&p);r) err="programa de la placa: "+words(r); vkDestroyShaderModule(dev,sm,nullptr); return p; }
}
