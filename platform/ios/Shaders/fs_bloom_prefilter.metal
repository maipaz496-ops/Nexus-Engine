// Made by tools/shaders/build_metal.py from shaders/glsl/bloom.frag NX_PREFILTER. Do not edit.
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

struct fs_bloom_prefilter_out
{
    float4 outColor [[color(0)]];
};

struct fs_bloom_prefilter_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 S(thread const float2& uv, texture2d<float> tSrc, sampler smp)
{
    return tSrc.sample(smp, uv).xyz;
}

static inline __attribute__((always_inline))
float luminance(thread const float3& c)
{
    return dot(c, float3(0.2125999927520751953125, 0.715200006961822509765625, 0.072200000286102294921875));
}

static inline __attribute__((always_inline))
float3 down13(thread const float2& uv, thread const float2& tx, thread const bool& karis, texture2d<float> tSrc, sampler smp)
{
    float2 param = uv + (tx * float2(-2.0));
    float3 a = S(param, tSrc, smp);
    float2 param_1 = uv + (tx * float2(0.0, -2.0));
    float3 b = S(param_1, tSrc, smp);
    float2 param_2 = uv + (tx * float2(2.0, -2.0));
    float3 c = S(param_2, tSrc, smp);
    float2 param_3 = uv + (tx * float2(-1.0));
    float3 d = S(param_3, tSrc, smp);
    float2 param_4 = uv + (tx * float2(1.0, -1.0));
    float3 e = S(param_4, tSrc, smp);
    float2 param_5 = uv + (tx * float2(-2.0, 0.0));
    float3 g = S(param_5, tSrc, smp);
    float2 param_6 = uv;
    float3 h = S(param_6, tSrc, smp);
    float2 param_7 = uv + (tx * float2(2.0, 0.0));
    float3 i = S(param_7, tSrc, smp);
    float2 param_8 = uv + (tx * float2(-1.0, 1.0));
    float3 j = S(param_8, tSrc, smp);
    float2 param_9 = uv + (tx * float2(1.0));
    float3 k = S(param_9, tSrc, smp);
    float2 param_10 = uv + (tx * float2(-2.0, 2.0));
    float3 l = S(param_10, tSrc, smp);
    float2 param_11 = uv + (tx * float2(0.0, 2.0));
    float3 m = S(param_11, tSrc, smp);
    float2 param_12 = uv + (tx * float2(2.0));
    float3 n = S(param_12, tSrc, smp);
    if (!karis)
    {
        return (((((((d + e) + j) + k) * 0.125) + ((((a + b) + g) + h) * 0.03125)) + ((((b + c) + h) + i) * 0.03125)) + ((((g + h) + l) + m) * 0.03125)) + ((((h + i) + m) + n) * 0.03125);
    }
    float3 g0 = (((d + e) + j) + k) * 0.25;
    float3 g1 = (((a + b) + g) + h) * 0.25;
    float3 g2 = (((b + c) + h) + i) * 0.25;
    float3 g3 = (((g + h) + l) + m) * 0.25;
    float3 g4 = (((h + i) + m) + n) * 0.25;
    float3 param_13 = g0;
    float w0 = 0.5 / (1.0 + luminance(param_13));
    float3 param_14 = g1;
    float w1 = 0.125 / (1.0 + luminance(param_14));
    float3 param_15 = g2;
    float w2 = 0.125 / (1.0 + luminance(param_15));
    float3 param_16 = g3;
    float w3 = 0.125 / (1.0 + luminance(param_16));
    float3 param_17 = g4;
    float w4 = 0.125 / (1.0 + luminance(param_17));
    return (((((g0 * w0) + (g1 * w1)) + (g2 * w2)) + (g3 * w3)) + (g4 * w4)) / float3((((w0 + w1) + w2) + w3) + w4);
}

fragment fs_bloom_prefilter_out fs_bloom_prefilter(fs_bloom_prefilter_in in [[stage_in]], constant NxBloomParams& p [[buffer(0)]], texture2d<float> tSrc [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_bloom_prefilter_out out = {};
    float2 param = in.vUV;
    float2 param_1 = p.texel.xy;
    bool param_2 = true;
    float _340;
    if (p.scatter < 0.0)
    {
        _340 = -p.scatter;
    }
    else
    {
        _340 = 60000.0;
    }
    float3 c = fast::min(down13(param, param_1, param_2, tSrc, smp), float3(_340));
    float br = fast::max(c.x, fast::max(c.y, c.z));
    float rq = fast::clamp((br - p.threshold) + p.knee, 0.0, 2.0 * p.knee);
    rq = (rq * rq) / ((4.0 * p.knee) + 9.9999997473787516355514526367188e-06);
    out.outColor = float4((c * fast::max(rq, br - p.threshold)) / float3(fast::max(br, 9.9999997473787516355514526367188e-06)), 1.0);
    return out;
}

