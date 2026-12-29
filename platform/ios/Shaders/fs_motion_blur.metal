// Made by tools/shaders/build_metal.py from shaders/glsl/motion_blur.frag . Do not edit.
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

struct NxMotionBlurParams
{
    float strength;
    uint samples;
    float2 pad;
    float4 texel;
};

struct fs_motion_blur_out
{
    float4 outColor [[color(0)]];
};

struct fs_motion_blur_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

fragment fs_motion_blur_out fs_motion_blur(fs_motion_blur_in in [[stage_in]], constant NxMotionBlurParams& p [[buffer(0)]], constant NxFrameBlock& _37 [[buffer(1)]], texture2d<float> tColor [[texture(0)]], texture2d<float> tDepth [[texture(1)]], sampler smp [[sampler(0)]], float4 gl_FragCoord [[position]])
{
    fs_motion_blur_out out = {};
    float4 w = _37.f.invViewProj * float4((in.vUV.x * 2.0) - 1.0, 1.0 - (in.vUV.y * 2.0), tDepth.sample(smp, in.vUV).x, 1.0);
    w /= float4(w.w);
    float4 prev = _37.f.prevViewProj * w;
    float2 puv = float2(((prev.x / prev.w) * 0.5) + 0.5, 0.5 - ((prev.y / prev.w) * 0.5));
    float2 vel = (in.vUV - puv) * p.strength;
    float len = length(vel);
    if (len < (0.5 * p.texel.x))
    {
        out.outColor = tColor.sample(smp, in.vUV);
        return out;
    }
    vel *= fast::min(1.0, 0.0500000007450580596923828125 / len);
    float3 sum = float3(0.0);
    for (uint i = 0u; i < p.samples; i++)
    {
        float2 param = gl_FragCoord.xy;
        float t = ((float(i) + ign(param)) / float(p.samples)) - 0.5;
        sum += tColor.sample(smp, (in.vUV + (vel * t))).xyz;
    }
    out.outColor = float4(sum / float3(float(p.samples)), 1.0);
    return out;
}

