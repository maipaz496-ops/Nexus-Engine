// Made by tools/shaders/build_metal.py from shaders/glsl/mip.frag . Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct fs_mip_out
{
    float4 outColor [[color(0)]];
};

struct fs_mip_in
{
    float2 vUV [[user(locn0)]];
};

fragment fs_mip_out fs_mip(fs_mip_in in [[stage_in]], texture2d_array<float> tSrc [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_mip_out out = {};
    float3 _28 = float3(in.vUV, 0.0);
    out.outColor = tSrc.sample(smp, _28.xy, uint(round(_28.z)), level(0.0));
    return out;
}

