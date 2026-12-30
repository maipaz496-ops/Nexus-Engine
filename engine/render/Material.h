#pragma once
// Material system (UE5-style): base Materials define blend mode, shading switches and default parameter values;
// Material Instances inherit from a Material or from another instance and override any subset of parameters
// and textures. Resolved parameters are packed into one GPU table (MaterialGPU[]) indexed per draw, with one
// copy per frame in flight; only dirty materials are re-uploaded.
#include "TextureManager.h"
#include <string>
#include <string_view>
#include <vector>
#include <unordered_map>
namespace nx {
enum class BlendMode:uint8_t { Opaque, Masked, Translucent };
enum class TextureSlot:uint8_t { BaseColor, Normal, Metallic, Roughness, AmbientOcclusion, Emissive, Count };  // == [[texture(n)]]
constexpr uint32_t kTextureSlotCount=(uint32_t)TextureSlot::Count;
TextureUsage usageFor(TextureSlot s);
const char* toString(TextureSlot s);
const char* toString(BlendMode b);

// Shading switches (static per material, like UE static switch parameters).
enum MaterialSwitch:uint32_t { kSwitchPackedORM=1u<<0,       // Metallic slot holds ORM (R=AO, G=Roughness, B=Metallic)
                               kSwitchNormalGreenDown=1u<<1, // DirectX-convention normal maps (UE); default is OpenGL (+Y up)
                               kSwitchUnlit=1u<<2,            // emissive + base colour only, no lighting
                               kSwitchMetalRoughGB=1u<<3,
                               kSwitchWater=1u<<4,
                               kSwitchSplat=1u<<5, kSwitchRooms=1u<<6 /* window panes that show rooms with depth (nx_rooms.glsl, Vulkan) */,
                               kSwitchCharacter=1u<<7, kSwitchSkin=1u<<8, kSwitchMirror=1u<<10 /* base colour = the picture of RenderSettings::mirror (car mirrors) */, kSwitchFacade=1u<<11 /* walls of the neon city: rooms, coated glass (nx_city.glsl; Metallic = share of flats, Specular = mirror coating, EmissiveIntensity = night) */, kSwitchStreet=1u<<12 /* ground and stone of the neon city: wet, lit by the shops */, kSwitchGround=1u<<13 /* open land: one colour picture of the whole map, painted grain and roads (fs_lite_ground); chooses the pipeline only */, kSwitchBaked=1u<<14 /* light worked out beforehand travels in UV set 1: x = open sky and corners, y = lamps (fs_lite_baked); chooses the pipeline only */, kSwitchHair=1u<<9 /* people in RenderSettings::lite: they choose the pipeline (Renderer::meshPipeline) and never reach the GPU flags; Skin and Hair imply Character */,
                               kSwitchCloth=1u<<15 /* fabrics and leather: grain, edge sheen, drawn-out highlight (fs_lite_cloth) */, kSwitchEye=1u<<16 /* eyeballs with a flat UV, iris in the middle (fs_lite_eye); both choose the pipeline only and imply Character */, kSwitchPaint=1u<<17 /* car paint: flakes under clear lacquer (fs_lite_paint); chooses the pipeline only */, kSwitchFolk=1u<<19 /* people of one picture, told apart by a second one (fs_lite_folk) */, kSwitchMeadow=1u<<21 /* open world as a painting: ground, grass, leaves, houses (fs_lite_meadow, nx_meadow.glsl); chooses the pipeline only */, kSwitchToon=1u<<20 /* drawn people: two tones (fs_lite_toon, nx_toon.glsl); chooses the pipeline only and implies Character */, kSwitchEffect=1u<<22 /* effects of RAGON (nx_efectos.glsl): detail = which one / 32, sheen speed, aniso size, soft strength, EmissiveColor the second colour */, kSwitchArm=1u<<18 /* weapons: packed ORM with occlusion, metal that mirrors a whole landscape (fs_lite_arm); chooses the pipeline only */ };          // Stage 9.5: terrain splat: Base = RGBA layer weights, Normal / Metallic / Roughness / AO slots = layer 0..3 albedo (tiled by world XZ x UVTiling)          // Stage 9.4: water surface shading (fine ripple normals, Fresnel opacity, low roughness)   // glTF metallicRoughnessTexture in the Metallic slot (G=Roughness,
                                                              // B=Metallic); AO stays in its own slot (R). PackedORM wins if both set.
constexpr uint32_t kAllMaterialSwitches=kSwitchPackedORM|kSwitchNormalGreenDown|kSwitchUnlit|kSwitchMetalRoughGB|kSwitchWater|kSwitchSplat|kSwitchRooms|kSwitchCharacter|kSwitchSkin|kSwitchHair|kSwitchMirror|kSwitchFacade|kSwitchStreet|kSwitchGround|kSwitchBaked|kSwitchCloth|kSwitchEye|kSwitchPaint|kSwitchArm|kSwitchFolk|kSwitchToon|kSwitchMeadow|kSwitchEffect;
// Flags written to MaterialGPU::flags (switches + derived bits). Must match Shaders.metal.
enum MaterialGpuFlags:uint32_t { kGpuPackedORM=1u<<0, kGpuNormalGreenDown=1u<<1, kGpuUnlit=1u<<2, kGpuHasNormalMap=1u<<3,
                                 kGpuMasked=1u<<4, kGpuTranslucent=1u<<5, kGpuTwoSided=1u<<6, kGpuMetalRoughGB=1u<<7, kGpuWater=1u<<8, kGpuSplat=1u<<9, kGpuRooms=1u<<10, kGpuFacade=1u<<11, kGpuStreet=1u<<12, kGpuEffect=1u<<13 };

// GPU layout, identical to `struct MaterialParams` in Shaders.metal (float4 rows, 96 bytes).
struct MaterialGPU {
  float baseColor[4];    // linear RGB, a = Opacity
  float emissive[4];     // linear RGB colour, a = EmissiveIntensity
  float metallic, roughness, specular, normalStrength;
  float aoStrength, alphaCutoff, detail, sheen;   // detail, sheen, aniso and soft are the knobs of skin, eyes, hair and cloth in the lite shaders: what each one means is in MaterialKinds.h; 0 = off
  float uvTransform[4];  // tiling.xy, offset.xy
  uint32_t flags;
  uint32_t uvSets;       // bit n set -> texture slot n samples UV set 1 (u1,v1) instead of set 0
  float aniso, soft;     // read with uintBitsToFloat(flags.zw)
};
static_assert(sizeof(MaterialGPU)==96,"must match MaterialParams in Shaders.metal");
constexpr uint32_t kMaterialValueCount=24;   // float slots; 20 and 21 are `flags` and `uvSets`, written after the values

enum class ParamType:uint8_t { Scalar, Vector };
struct MaterialParameterInfo { const char* name; ParamType type; uint8_t offset, components; float minValue, maxValue; float defaultValue[3]; };
const std::vector<MaterialParameterInfo>& materialParameters();         // the full, ordered parameter table
const MaterialParameterInfo* findMaterialParameter(std::string_view name);

struct MaterialHandle { uint32_t index=0xFFFFFFFFu, gen=0; bool valid()const{ return index!=0xFFFFFFFFu; }
  bool operator==(const MaterialHandle& o)const{ return index==o.index&&gen==o.gen; } bool operator!=(const MaterialHandle& o)const{ return !(*this==o); } };
struct MaterialStats { uint32_t materials=0, instances=0; uint32_t uploadsLastFrame=0; size_t bytesUploadedLastFrame=0; uint32_t resolvesLastFrame=0; uint32_t capacity=0; };

class MaterialLibrary {
public:
  MaterialLibrary(rhi::IRenderDevice& dev,TextureManager& textures,uint32_t initialCapacity=256);
  ~MaterialLibrary();
  MaterialLibrary(const MaterialLibrary&)=delete; MaterialLibrary& operator=(const MaterialLibrary&)=delete;

  // Names are unique across materials and instances; creating a duplicate name fails (use find()).
  MaterialHandle createMaterial(const std::string& name,BlendMode blend=BlendMode::Opaque,bool twoSided=false,uint32_t switches=0);
  MaterialHandle createInstance(const std::string& name,MaterialHandle parent);
  bool destroy(MaterialHandle h);                  // fails while instances still derive from it
  MaterialHandle find(const std::string& name)const;
  bool alive(MaterialHandle h)const;
  bool isInstance(MaterialHandle h)const;
  MaterialHandle parent(MaterialHandle h)const;
  const std::string& name(MaterialHandle h)const;
  MaterialHandle defaultMaterial()const{ return default_; }

  // ---- parameters (instances record overrides; base materials change their defaults) ----
  bool setScalar(MaterialHandle h,std::string_view param,float v);
  bool setVector(MaterialHandle h,std::string_view param,const float* v,uint32_t count);
  bool setColor(MaterialHandle h,std::string_view param,float r,float g,float b){ float c[3]={r,g,b}; return setVector(h,param,c,3); }
  bool setColorSRGB(MaterialHandle h,std::string_view param,float r,float g,float b);   // converts sRGB 0..1 to linear
  bool clearOverride(MaterialHandle h,std::string_view param);                          // instance falls back to parent
  bool getScalar(MaterialHandle h,std::string_view param,float& out);                   // resolved value
  bool getVector(MaterialHandle h,std::string_view param,float* out,uint32_t count);
  bool isOverridden(MaterialHandle h,std::string_view param)const;

  bool setTexture(MaterialHandle h,TextureSlot slot,TextureId tex,uint32_t uvSet=0);   // library holds its own reference; uvSet 0 or 1
  bool loadTexture(MaterialHandle h,TextureSlot slot,const std::string& path,std::string* err=nullptr);
  bool clearTexture(MaterialHandle h,TextureSlot slot);
  TextureId texture(MaterialHandle h,TextureSlot slot);                 // resolved (falls back to default textures)
  uint32_t textureUVSet(MaterialHandle h,TextureSlot slot);             // resolved UV set (0/1) the slot samples

  bool setBlendMode(MaterialHandle h,BlendMode b);       // instances may override base properties (UE "base property overrides")
  bool setTwoSided(MaterialHandle h,bool twoSided);
  bool setSwitches(MaterialHandle h,uint32_t switches);
  BlendMode blendMode(MaterialHandle h);
  bool twoSided(MaterialHandle h);
  uint32_t switches(MaterialHandle h);

  const MaterialGPU& gpuData(MaterialHandle h);          // resolved, packed
  uint32_t gpuIndex(MaterialHandle h)const{ return h.index; }

  // ---- GPU table ----
  // Call once per frame after IRenderDevice::beginFrame(): resolves dirty materials and writes them into this
  // frame's copy of the table. Returns the buffer to bind for this frame.
  rhi::BufferHandle prepareFrame(uint64_t frameNumber);
  const MaterialStats& stats()const{ return stats_; }
  TextureManager& textures(){ return tex_; }
private:
  struct Entry {
    std::string name; uint32_t gen=0; bool used=false; MaterialHandle parent; std::vector<uint32_t> children;
    float values[kMaterialValueCount]={}; uint32_t valueOverride=0;          // bit per parameter-table index
    TextureId textures[kTextureSlotCount]; uint32_t textureOverride=0, textureUV1=0;   // textureUV1: bit per slot
    BlendMode blend=BlendMode::Opaque; bool twoSided=false; uint32_t switches=0; uint8_t propOverride=0;   // 1 blend, 2 twoSided, 4 switches
    // resolved state
    MaterialGPU gpu{}; TextureId rawTex[kTextureSlotCount], resolvedTex[kTextureSlotCount];   // raw: explicit textures up the chain
    uint32_t rawUV1=0;                                                                         // UV set bits matching rawTex
    BlendMode rBlend=BlendMode::Opaque; bool rTwoSided=false; uint32_t rSwitches=0;
    bool dirty=true; uint8_t pendingUploads=0;
  };
  Entry* get(MaterialHandle h); const Entry* get(MaterialHandle h)const;
  uint32_t allocate(const std::string& name);
  void markDirty(uint32_t index);
  void resolve(uint32_t index);
  void ensureCapacity(uint32_t index);
  rhi::IRenderDevice& dev_; TextureManager& tex_;
  std::vector<Entry> entries_; std::vector<uint32_t> free_; std::unordered_map<std::string,uint32_t> byName_;
  std::vector<uint32_t> dirty_, pending_;
  std::vector<rhi::BufferHandle> buffers_; uint32_t capacity_=0, frames_=1; MaterialHandle default_; MaterialStats stats_;
};
// What an asset that names a kind (MaterialKinds.h) needs without knowing the table: its shading switches (0 = none) and its grain, bound to the emissive slot (false = that kind has none).
uint32_t materialKindSwitches(std::string_view kind);
bool bindKindGrain(MaterialLibrary& library,MaterialHandle material,std::string_view kind,std::string_view preset);
}
