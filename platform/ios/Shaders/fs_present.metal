// Made by tools/shaders/build_metal.py from shaders/glsl/present.frag . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct fs_present_out
{
    float4 outColor [[color(0)]];
};

struct fs_present_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 srgbToLinear(thread const float3& c)
{
    return select(pow((c + float3(0.054999999701976776123046875)) / float3(1.05499994754791259765625), float3(2.400000095367431640625)), c / float3(12.9200000762939453125), c <= float3(0.040449999272823333740234375));
}

fragment fs_present_out fs_present(fs_present_in in [[stage_in]], texture2d<float> tTex [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_present_out out = {};
    float3 param = tTex.sample(smp, in.vUV).xyz;
    out.outColor = float4(srgbToLinear(param), 1.0);
    return out;
}

