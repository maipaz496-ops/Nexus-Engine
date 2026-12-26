// Made by tools/shaders/build_metal.py from shaders/glsl/tonemap.frag . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxToneMapParams
{
    float exposure;
    float brightness;
    float contrast;
    float saturation;
    float gamma;
    float vignette;
    float bloomIntensity;
    uint toneMapper;
    float4 whiteBalance;
    float4 colorFilter;
    float4 texel;
    uint outputLinear;
    uint writeLuma;
    uint2 pad;
};

struct fs_tonemap_out
{
    float4 outColor [[color(0)]];
};

struct fs_tonemap_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 saturate0(thread const float3& x)
{
    return fast::clamp(x, float3(0.0), float3(1.0));
}

static inline __attribute__((always_inline))
float3 aces(thread const float3& x)
{
    float3 param = (x * ((x * 2.5099999904632568359375) + float3(0.02999999932944774627685546875))) / ((x * ((x * 2.4300000667572021484375) + float3(0.589999973773956298828125))) + float3(0.14000000059604644775390625));
    return saturate0(param);
}

static inline __attribute__((always_inline))
float luminance(thread const float3& c)
{
    return dot(c, float3(0.2125999927520751953125, 0.715200006961822509765625, 0.072200000286102294921875));
}

static inline __attribute__((always_inline))
float3 linearToSRGB(thread const float3& c)
{
    return select((pow(fast::max(c, float3(0.0)), float3(0.4166666567325592041015625)) * 1.05499994754791259765625) - float3(0.054999999701976776123046875), c * 12.9200000762939453125, c <= float3(0.003130800090730190277099609375));
}

static inline __attribute__((always_inline))
float3 srgbToLinear(thread const float3& c)
{
    return select(pow((c + float3(0.054999999701976776123046875)) / float3(1.05499994754791259765625), float3(2.400000095367431640625)), c / float3(12.9200000762939453125), c <= float3(0.040449999272823333740234375));
}

fragment fs_tonemap_out fs_tonemap(fs_tonemap_in in [[stage_in]], constant NxToneMapParams& p [[buffer(0)]], texture2d<float> tHdr [[texture(0)]], texture2d<float> tBloom [[texture(1)]], sampler smp [[sampler(0)]])
{
    fs_tonemap_out out = {};
    float3 c = tHdr.sample(smp, in.vUV).xyz + (tBloom.sample(smp, in.vUV).xyz * p.bloomIntensity);
    c = (fast::max(c * p.exposure, float3(0.0)) * p.whiteBalance.xyz) * p.colorFilter.xyz;
    if (p.toneMapper == 0u)
    {
        float3 param = c;
        c = aces(param);
    }
    else
    {
        if (p.toneMapper == 1u)
        {
            float3 param_1 = c;
            c /= float3(1.0 + luminance(param_1));
        }
        else
        {
            float3 param_2 = c;
            c = saturate0(param_2);
        }
    }
    c *= p.brightness;
    float3 param_3 = c;
    float3 param_4 = saturate0(param_3);
    float3 e = linearToSRGB(param_4);
    float3 param_5 = ((e - float3(0.5)) * p.contrast) + float3(0.5);
    e = saturate0(param_5);
    float3 param_6 = e;
    float3 param_7 = mix(float3(luminance(param_6)), e, float3(p.saturation));
    e = saturate0(param_7);
    float2 v = in.vUV - float2(0.5);
    e *= (1.0 - ((p.vignette * dot(v, v)) * 1.60000002384185791015625));
    e = pow(e, float3(1.0 / p.gamma));
    float _254;
    if (p.writeLuma != 0u)
    {
        _254 = dot(e, float3(0.2989999949932098388671875, 0.58700001239776611328125, 0.114000000059604644775390625));
    }
    else
    {
        _254 = 1.0;
    }
    float luma = _254;
    float3 _271;
    if (p.outputLinear != 0u)
    {
        float3 param_8 = e;
        _271 = srgbToLinear(param_8);
    }
    else
    {
        _271 = e;
    }
    out.outColor = float4(_271, luma);
    return out;
}

