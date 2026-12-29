// NEXUS ENGINE - character for iPhone (A14, 60 fps): the block of numbers that C++ writes and Metal reads. One header for both sides, 16-byte aligned.
#pragma once
#ifdef __METAL_VERSION__
#include <metal_stdlib>
typedef metal::float4x4 nx_mat4; typedef metal::float4 nx_vec4;
#define NX_ALIGN
#else
#include <cstdint>
struct alignas(16) nx_vec4 { float x = 0, y = 0, z = 0, w = 0; };
struct alignas(16) nx_mat4 { float m[16] = {}; };      // column major, like Metal
#endif

// Slots
#define NX_BUF_VERTEX    0      // NXVertex
#define NX_BUF_FRAME     1      // NXFrame
#define NX_BUF_MATERIAL  2      // NXMaterial
#define NX_BUF_BONES     3      // nx_mat4 per joint: joint * inverse bind
#define NX_TEX_BASE      0      // sRGB, alpha = cut-out of the hair
#define NX_TEX_NORMAL    1      // +Y up
#define NX_TEX_ORM       2      // see NXMaterial
#define NX_TEX_GRAIN     3      // small tiling normal: pores or weave
#define NX_TEX_SHADOW    4      // depth of the sun, 1024 x 1024 is enough for one person

struct NXVertex {      // 72 bytes
#ifdef __METAL_VERSION__
  metal::packed_float3 position, normal; metal::packed_float4 tangent; metal::packed_float2 uv, uv1; metal::uchar4 joints; metal::uchar4 weights; metal::packed_float2 spare;
#else
  float position[3], normal[3], tangent[4], uv[2], uv1[2]; uint8_t joints[4], weights[4]; float spare[2];      // uv1 (hair): x = root to tip 0..1, y = depth of the layer; tangent runs along +u
#endif
};

struct NXFrame {
  nx_mat4 viewProj, sunViewProj;      // sunViewProj: world -> 0..1 of the shadow map, depth in z
  nx_vec4 eye;                        // xyz, w = seconds
  nx_vec4 toSun;                      // xyz towards the sun, w = depth bias
  nx_vec4 sun;                        // rgb, linear, before exposure
  nx_vec4 sky;                        // rgb light of the horizon, already times its strength
  nx_vec4 zenith;                     // rgb colour overhead, for reflections
  nx_vec4 ground;                     // rgb light that comes back from the floor
};

// roughness multiplies green of the ORM picture. Red / blue of that picture by kind:
//   skin   R = 1 thick .. 0 lets light through (ears, nostrils), B = 0 open .. 1 shut in (under the fringe, the chin, the collar, beside the strap)
//   cloth  R = 1 open .. 0 deep in a fold                      hair  R = one number per strand, B = 0 .. 1 depth between strands
struct NXMaterial {
  nx_mat4 model;
  nx_vec4 tint;        // rgb multiplies the picture (hair: the tips), w = alpha threshold (hair)
  nx_vec4 tint2;       // hair: rgb of the roots.  skin: colour of the light under the skin.  w = strength of the thin line of sun on the outline
  nx_vec4 surface;     // x roughness, y metallic, z specular (0.5 = 4 %), w strength of the normal picture
  nx_vec4 detail;      // x strength of the grain, y repeats per unit of uv, z strength of the shade in the ORM picture, w sheen (cloth) / oil (skin) / shine (hair) / moisture (eye)
};

struct NXToneParams {
  nx_vec4 grade;       // x exposure, y contrast, z saturation, w vignette
  nx_vec4 filter;      // rgb white balance, w bloom
  nx_vec4 clarity;     // x micro contrast 0..1, yz = 1 / size of the picture
};
