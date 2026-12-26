// Made by tools/shaders/build_metal.py from shaders/glsl/depth_masked.frag NX_SHADOW. Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct MaterialParams
{
    float4 baseColor;
    float4 emissive;
    float4 mrsn;
    float4 aoClip;
    float4 uvTransform;
    uint4 flags;
};

struct MaterialParams_1
{
    float4 baseColor;
    float4 emissive;
    float4 mrsn;
    float4 aoClip;
    float4 uvTransform;
    uint4 flags;
};

struct NxMaterials
{
    MaterialParams_1 materials[1];
};

struct InstanceGPU
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct NxInstances
{
    InstanceGPU inst[1];
};

struct fs_shadow_masked_in
{
    float2 vUV [[user(locn0)]];
    uint vInstance [[user(locn1)]];
};

fragment void fs_shadow_masked(fs_shadow_masked_in in [[stage_in]], const device NxInstances& _25 [[buffer(2)]], const device NxMaterials& _17 [[buffer(3)]], texture2d<float> tBase [[texture(0)]], sampler smp [[sampler(0)]])
{
    MaterialParams m;
    m.baseColor = _17.materials[((device uint*)&_25.inst[in.vInstance].meta)[0u]].baseColor;
    m.emissive = _17.materials[((device uint*)&_25.inst[in.vInstance].meta)[0u]].emissive;
    m.mrsn = _17.materials[((device uint*)&_25.inst[in.vInstance].meta)[0u]].mrsn;
    m.aoClip = _17.materials[((device uint*)&_25.inst[in.vInstance].meta)[0u]].aoClip;
    m.uvTransform = _17.materials[((device uint*)&_25.inst[in.vInstance].meta)[0u]].uvTransform;
    m.flags = _17.materials[((device uint*)&_25.inst[in.vInstance].meta)[0u]].flags;
    float a = tBase.sample(smp, ((in.vUV * m.uvTransform.xy) + m.uvTransform.zw)).w * m.baseColor.w;
    float2 _99 = (in.vUV * m.uvTransform.xy) + m.uvTransform.zw;
    float2 _100;
    _100.x = tBase.calculate_clamped_lod(smp, _99);
    _100.y = tBase.calculate_unclamped_lod(smp, _99);
    a *= (1.0 + (0.449999988079071044921875 * fast::max(0.0, _100.x)));
    if (a < m.aoClip.y)
    {
        discard_fragment();
    }
}

