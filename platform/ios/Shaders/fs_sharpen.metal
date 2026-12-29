// Made by tools/shaders/build_metal.py from shaders/glsl/sharpen.frag . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct FrameUniforms
{
    float4x4 viewProj;
    float4x4 view;
    float4x4 proj;
    float4x4 invViewProj;
    float4x4 prevViewProj;
    float4x4 invProj;
    float4 cameraPos;
    float4 cameraParams;
    float4 sunDir;
    float4 sunColor;
    float4 skyZenith;
    float4 skyHorizon;
    float4 groundColor;
    float4 fogColor;
    float4 fogParams;
    uint4 counts;
    float4 cascadeSplits;
    float4 shadowParams;
    float4 aoParams;
    float4 renderParams;
    float4 cloudParams;
    float4 moonDir;
    float4 windParams;
    float4 waterParams;
    float4 waterRipples[8];
    float4 waterCaustics;
    float4 worldOrigin;
    float4 walkers[4];
};

struct NxFrameBlock
{
    FrameUniforms f;
};

struct fs_sharpen_out
{
    float4 outColor [[color(0)]];
};

struct fs_sharpen_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 saturate0(thread const float3& x)
{
    return fast::clamp(x, float3(0.0), float3(1.0));
}

fragment fs_sharpen_out fs_sharpen(fs_sharpen_in in [[stage_in]], constant NxFrameBlock& _35 [[buffer(1)]], texture2d<float> tTex [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_sharpen_out out = {};
    float2 t = _35.f.renderParams.xy;
    float4 c = tTex.sample(smp, in.vUV);
    float3 n = ((tTex.sample(smp, (in.vUV + float2(0.0, -t.y))).xyz + tTex.sample(smp, (in.vUV + float2(0.0, t.y))).xyz) + tTex.sample(smp, (in.vUV + float2(-t.x, 0.0))).xyz) + tTex.sample(smp, (in.vUV + float2(t.x, 0.0))).xyz;
    float3 param = c.xyz + (((c.xyz * 4.0) - n) * 0.1500000059604644775390625);
    float3 s = saturate0(param);
    out.outColor = float4(s, dot(s, float3(0.2989999949932098388671875, 0.58700001239776611328125, 0.114000000059604644775390625)));
    return out;
}

