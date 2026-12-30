#pragma once
// Kinds of material a person can choose by name (skin, eyes, hair, cotton, silk, velvet, wool, leather, metal), their presets and the few knobs each one shows.
// A kind picks the shading switches (the lite shader that draws it) and a small tiling grain picture made by the engine; a preset fills in the numbers. The editor, the phone panel and the games all read this table.
//   knob      Material parameter   skin                 eye                hair     cloth and leather
//   detail    "Detail"             pores                depth of the iris  strand by strand  depth of the weave / grain
//   sheen     "Sheen"              oil                  moisture           shine    light on the edges (over 0.6 the front darkens: velvet)
//   aniso     "Aniso"              light through ears   pupil (0.5 = own)  sun through the tips    drawn-out highlight of silk
//   soft      "Soft"               repeats / 256        shade of the lid   shade between strands    repeats of the weave / 256
#include "Material.h"
namespace nx {
enum class Grain:uint8_t { None, Pores, Weave, Twill, Knit, Leather };
struct MaterialKnob { const char* key; const char* label; bool main; };          // key of a MaterialAsset parameter; main = one of the first few sliders
struct MaterialKind { const char* id; const char* label; uint32_t switches; Grain grain; std::vector<MaterialKnob> knobs; };
struct MaterialPreset { const char* id; const char* label; const char* kind; float roughness, metallic, specular, detail, sheen, aniso, soft; bool tint; float color[3]; Grain grain; float chip[3]; };   // colours in sRGB; tint = the preset has a colour of its own; chip = colour of its picture
constexpr uint32_t kPersonSwitches=kSwitchCharacter|kSwitchSkin|kSwitchHair|kSwitchCloth|kSwitchEye|kSwitchPaint|kSwitchEffect;
const std::vector<MaterialKind>& materialKinds();
const std::vector<MaterialPreset>& materialPresets();
const MaterialKind* findMaterialKind(std::string_view id);
const MaterialPreset* findMaterialPreset(std::string_view id);
Image grainImage(Grain g,uint32_t size=128);                                      // tiling normal map
bool bindGrain(MaterialLibrary& L,MaterialHandle h,Grain g);                      // into the emissive slot, which these kinds do not use otherwise
bool applyMaterialPreset(MaterialLibrary& L,MaterialHandle h,std::string_view preset);        // live material: switches, numbers, grain; keeps its textures and, unless the preset is tinted, its colour
const char* characterPreset(std::string_view name);                                // the preset our characters use for a part of that name, nullptr = none
bool applyCharacterMaterial(MaterialLibrary& L,MaterialHandle h,std::string_view name);      // by the names our characters use: calle_cabeza, calle_piel*, calle_ojos, calle_vestido, calle_ropa, pelo*; false = plain clothes
Image materialChip(const MaterialPreset& p,uint32_t size=96);                     // a small ball of the material on a transparent ground, for menus
}
