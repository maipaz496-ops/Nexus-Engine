// Made by tools/shaders/build_metal.py from shaders/glsl/bloom.frag NX_UP. Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxBloomParams
{
    float threshold;
    float knee;
    float scatter;
    float intensity;
    float4 texel;
};

struct fs_bloom_up_out
{
    float4 outColor [[color(0)]];
};

struct fs_bloom_up_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 S(thread const float2& uv, texture2d<float> tSrc, sampler smp)
{
    return tSrc.sample(smp, uv).xyz;
}

fragment fs_bloom_up_out fs_bloom_up(fs_bloom_up_in in [[stage_in]], constant NxBloomParams& p [[buffer(0)]], texture2d<float> tSrc [[texture(0)]], texture2d<float> tCurrent [[texture(1)]], sampler smp [[sampler(0)]])
{
    fs_bloom_up_out out = {};
    float2 t = p.texel.xy;
    float2 param = in.vUV + float2(-t.x, -t.y);
    float2 param_1 = in.vUV + float2(t.x, -t.y);
    float2 param_2 = in.vUV + float2(-t.x, t.y);
    float2 param_3 = in.vUV + float2(t.x, t.y);
    float2 param_4 = in.vUV + float2(0.0, -t.y);
    float2 param_5 = in.vUV + float2(0.0, t.y);
    float2 param_6 = in.vUV + float2(-t.x, 0.0);
    float2 param_7 = in.vUV + float2(t.x, 0.0);
    float2 param_8 = in.vUV;
    float3 u = ((((S(param, tSrc, smp) + S(param_1, tSrc, smp)) + S(param_2, tSrc, smp)) + S(param_3, tSrc, smp)) + ((((S(param_4, tSrc, smp) + S(param_5, tSrc, smp)) + S(param_6, tSrc, smp)) + S(param_7, tSrc, smp)) * 2.0)) + (S(param_8, tSrc, smp) * 4.0);
    out.outColor = float4(mix(tCurrent.sample(smp, in.vUV).xyz, u / float3(16.0), float3(p.scatter)), 1.0);
    return out;
}

