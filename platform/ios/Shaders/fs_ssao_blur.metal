// Made by tools/shaders/build_metal.py from shaders/glsl/ssao_blur.frag . Do not edit.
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

struct NxSSAOParams
{
    float radius;
    float intensity;
    float power;
    float bias0;
    uint samples;
    uint pad0;
    uint pad1;
    uint pad2;
    float4 texel;
    float4 kern[16];
};

struct fs_ssao_blur_out
{
    float4 outColor [[color(0)]];
};

struct fs_ssao_blur_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float linearDepth(thread const float& depth, constant NxFrameBlock& v_25)
{
    float4 v = v_25.f.invProj * float4(0.0, 0.0, depth, 1.0);
    return (-v.z) / v.w;
}

fragment fs_ssao_blur_out fs_ssao_blur(fs_ssao_blur_in in [[stage_in]], constant NxSSAOParams& p [[buffer(0)]], constant NxFrameBlock& v_25 [[buffer(1)]], texture2d<float> tAO [[texture(0)]], texture2d<float> tDepth [[texture(1)]], sampler smp [[sampler(0)]])
{
    fs_ssao_blur_out out = {};
    float param = tDepth.sample(smp, in.vUV).x;
    float zc = linearDepth(param, v_25);
    float sum = 0.0;
    float w = 0.0;
    for (int y = -2; y < 2; y++)
    {
        for (int x = -2; x < 2; x++)
        {
            float2 uv = in.vUV + ((float2(float(x), float(y)) + float2(0.5)) * p.texel.zw);
            float param_1 = tDepth.sample(smp, uv).x;
            float z = linearDepth(param_1, v_25);
            float wt = 1.0 / (0.001000000047497451305389404296875 + ((abs(z - zc) / fast::max(zc, 0.001000000047497451305389404296875)) * 50.0));
            sum += (tAO.sample(smp, uv).x * wt);
            w += wt;
        }
    }
    out.outColor = float4(sum / fast::max(w, 9.9999997473787516355514526367188e-05));
    return out;
}

