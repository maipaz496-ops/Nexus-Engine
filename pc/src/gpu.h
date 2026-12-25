#pragma once
// Nexus Engine 2 (PC): thin Vulkan layer. The loader is opened at run time, so the program needs no SDK and can say what is missing in plain words.
#define VK_NO_PROTOTYPES
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#define VK_USE_PLATFORM_WIN32_KHR
#endif
#include <vulkan/vulkan.h>
#include <cstdint>
#include <functional>
#include <string>
#include <vector>
#define NX_VK_GLOBAL(X) X(vkCreateInstance) X(vkEnumerateInstanceExtensionProperties) X(vkEnumerateInstanceLayerProperties)
#define NX_VK_INSTANCE(X) X(vkDestroyInstance) X(vkEnumeratePhysicalDevices) X(vkGetPhysicalDeviceProperties) X(vkGetPhysicalDeviceProperties2) X(vkGetPhysicalDeviceFeatures2) X(vkGetPhysicalDeviceMemoryProperties) X(vkGetPhysicalDeviceQueueFamilyProperties) X(vkEnumerateDeviceExtensionProperties) X(vkCreateDevice) X(vkGetDeviceProcAddr) X(vkGetPhysicalDeviceFormatProperties)
#define NX_VK_SURFACE(X) X(vkDestroySurfaceKHR) X(vkGetPhysicalDeviceSurfaceSupportKHR) X(vkGetPhysicalDeviceSurfaceCapabilitiesKHR) X(vkGetPhysicalDeviceSurfaceFormatsKHR) X(vkGetPhysicalDeviceSurfacePresentModesKHR)
#define NX_VK_DEVICE(X) X(vkDestroyDevice) X(vkGetDeviceQueue) X(vkQueueSubmit) X(vkQueueWaitIdle) X(vkDeviceWaitIdle) X(vkCreateFence) X(vkDestroyFence) X(vkWaitForFences) X(vkResetFences) X(vkCreateSemaphore) X(vkDestroySemaphore) X(vkCreateCommandPool) X(vkDestroyCommandPool) X(vkResetCommandPool) X(vkAllocateCommandBuffers) X(vkBeginCommandBuffer) X(vkEndCommandBuffer) \
 X(vkCreateBuffer) X(vkDestroyBuffer) X(vkGetBufferMemoryRequirements) X(vkBindBufferMemory) X(vkGetBufferDeviceAddress) X(vkCreateImage) X(vkDestroyImage) X(vkGetImageMemoryRequirements) X(vkBindImageMemory) X(vkCreateImageView) X(vkDestroyImageView) X(vkAllocateMemory) X(vkFreeMemory) X(vkMapMemory) X(vkCreateSampler) X(vkDestroySampler) \
 X(vkCreateDescriptorSetLayout) X(vkDestroyDescriptorSetLayout) X(vkCreateDescriptorPool) X(vkDestroyDescriptorPool) X(vkAllocateDescriptorSets) X(vkUpdateDescriptorSets) X(vkCreatePipelineLayout) X(vkDestroyPipelineLayout) X(vkCreateShaderModule) X(vkDestroyShaderModule) X(vkCreateComputePipelines) X(vkDestroyPipeline) X(vkCreateQueryPool) X(vkDestroyQueryPool) X(vkGetQueryPoolResults) \
 X(vkCmdPipelineBarrier) X(vkCmdCopyBuffer) X(vkCmdCopyBufferToImage) X(vkCmdCopyImageToBuffer) X(vkCmdBlitImage) X(vkCmdBindPipeline) X(vkCmdBindDescriptorSets) X(vkCmdPushConstants) X(vkCmdDispatch) X(vkCmdClearColorImage) X(vkCmdResetQueryPool) X(vkCmdWriteTimestamp) \
 X(vkCreateAccelerationStructureKHR) X(vkDestroyAccelerationStructureKHR) X(vkGetAccelerationStructureBuildSizesKHR) X(vkCmdBuildAccelerationStructuresKHR) X(vkGetAccelerationStructureDeviceAddressKHR)
#define NX_VK_SWAP(X) X(vkCreateSwapchainKHR) X(vkDestroySwapchainKHR) X(vkGetSwapchainImagesKHR) X(vkAcquireNextImageKHR) X(vkQueuePresentKHR)
#define X(f) extern PFN_##f f;
NX_VK_GLOBAL(X) NX_VK_INSTANCE(X) NX_VK_SURFACE(X) NX_VK_DEVICE(X) NX_VK_SWAP(X)
#undef X
namespace nx2 {
struct Buffer { VkBuffer b=VK_NULL_HANDLE; VkDeviceMemory m=VK_NULL_HANDLE; VkDeviceAddress at=0; VkDeviceSize size=0; void* map=nullptr; };
struct Image { VkImage i=VK_NULL_HANDLE; VkDeviceMemory m=VK_NULL_HANDLE; VkImageView v=VK_NULL_HANDLE; uint32_t w=0,h=0,mips=1; VkFormat f=VK_FORMAT_UNDEFINED; };
struct Gpu {
  VkInstance inst=VK_NULL_HANDLE; VkPhysicalDevice phys=VK_NULL_HANDLE; VkDevice dev=VK_NULL_HANDLE; VkQueue queue=VK_NULL_HANDLE; uint32_t family=0; VkPhysicalDeviceProperties props{}; std::string name, driver; float nsPerTick=1; uint32_t scratchAlign=128; uint64_t used=0; bool validation=false;
  using MakeSurface=std::function<VkResult(VkInstance,VkSurfaceKHR*)>;
  bool start(const std::vector<const char*>& surfaceExt,const MakeSurface& make,VkSurfaceKHR* surface,std::string& err); void stop();
  Buffer buffer(VkDeviceSize n,VkBufferUsageFlags u,bool cpu); void drop(Buffer& b); Buffer upload(const void* p,VkDeviceSize n,VkBufferUsageFlags u);
  Image image(uint32_t w,uint32_t h,VkFormat f,VkImageUsageFlags u,uint32_t mips=1); void drop(Image& i);
  void once(const std::function<void(VkCommandBuffer)>& f);       // records, submits and waits
  VkPipeline compute(VkPipelineLayout l,const uint32_t* code,size_t bytes,std::string& err);
private: uint32_t type(uint32_t bits,VkMemoryPropertyFlags want); VkPhysicalDeviceMemoryProperties mem_{}; VkCommandPool pool_=VK_NULL_HANDLE; VkCommandBuffer cb_=VK_NULL_HANDLE; };
std::string words(VkResult r);
void check(VkResult r,const char* what);                            // throws std::runtime_error
}
