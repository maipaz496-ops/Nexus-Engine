// Made by tools/shaders/build_metal.py from shaders/glsl/dof.frag . Do not edit.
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

struct NxDofParams
{
    float focusDistance;
    float focusRange;
    float maxBlurPixels;
    float pad;
    float4 texel;
};

struct fs_dof_out
{
    float4 outColor [[color(0)]];
};

struct fs_dof_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float linearDepth(thread const float& depth, constant NxFrameBlock& v_40)
{
    float4 v = v_40.f.invProj * float4(0.0, 0.0, depth, 1.0);
    return (-v.z) / v.w;
}

static inline __attribute__((always_inline))
float cocAt(thread const float2& uv, constant NxFrameBlock& v_40, texture2d<float> tDepth, sampler smp, constant NxDofParams& p)
{
    float param = tDepth.sample(smp, uv).x;
    return fast::clamp((linearDepth(param, v_40) - p.focusDistance) / p.focusRange, -1.0, 1.0) * p.maxBlurPixels;
}

static inline __attribute__((always_inline))
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

fragment fs_dof_out fs_dof(fs_dof_in in [[stage_in]], constant NxDofParams& p [[buffer(0)]], constant NxFrameBlock& v_40 [[buffer(1)]], texture2d<float> tColor [[texture(0)]], texture2d<float> tDepth [[texture(1)]], sampler smp [[sampler(0)]])
{
    fs_dof_out out = {};
    float2 param = in.vUV;
    float c0 = abs(cocAt(param, v_40, tDepth, smp, p));
    float3 sum = tColor.sample(smp, in.vUV).xyz;
    float w = 1.0;
    for (uint i = 0u; i < 24u; i++)
    {
        float r = sqrt((float(i) + 0.5) / 24.0) * p.maxBlurPixels;
        float a = float(i) * 2.3999631404876708984375;
        float2 uv = in.vUV + ((float2(cos(a), sin(a)) * r) * p.texel.xy);
        float2 param_1 = uv;
        float cs = abs(cocAt(param_1, v_40, tDepth, smp, p));
        float param_2 = (fast::min(cs, fast::max(c0, cs * 0.5)) - r) + 1.0;
        float wt = saturate0(param_2);
        sum += (tColor.sample(smp, uv).xyz * wt);
        w += wt;
    }
    out.outColor = float4(sum / float3(w), 1.0);
    return out;
}

