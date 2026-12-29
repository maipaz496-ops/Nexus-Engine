// Made by tools/shaders/build_metal.py from shaders/glsl/post_lite.frag NX_TONE. Do not edit.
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

struct fs_tonemap_lite_out
{
    float4 outColor [[color(0)]];
};

struct fs_tonemap_lite_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 saturate0(thread const float3& x)
{
    return fast::clamp(x, float3(0.0), float3(1.0));
}

static inline __attribute__((always_inline))
float3 toSrgb(thread const float3& c)
{
    float3 a = sqrt(c);
    float3 b = sqrt(a);
    float3 d = sqrt(b);
    float3 param = (((a * 0.66200268268585205078125) + (b * 0.6841220855712890625)) - (d * 0.3235836029052734375)) - (c * 0.0225411467254161834716796875);
    float3 _53 = saturate0(param);
    return _53;
}

static inline __attribute__((always_inline))
float3 toLinear(thread const float3& c)
{
    return c * ((c * ((c * 0.305306017398834228515625) + float3(0.6821711063385009765625))) + float3(0.01252287812530994415283203125));
}

fragment fs_tonemap_lite_out fs_tonemap_lite(fs_tonemap_lite_in in [[stage_in]], constant NxToneMapParams& p [[buffer(0)]], texture2d<float> tHdr [[texture(0)]], texture2d<float> tBloom [[texture(1)]], sampler smp [[sampler(0)]], float4 gl_FragCoord [[position]])
{
    fs_tonemap_lite_out out = {};
    float3 x = tHdr.sample(smp, in.vUV).xyz;
    if (p.bloomIntensity > 0.0)
    {
        x += (tBloom.sample(smp, in.vUV).xyz * p.bloomIntensity);
    }
    if (p.texel.z > 0.0)
    {
        float2 way = p.texel.xy - in.vUV;
        float far = length(way * float2(p.texel.w, 1.0));
        float reach = fast::min(far, 0.75);
        float2 st = (way * (reach / fast::max(far, 0.001000000047497451305389404296875))) * 0.100000001490116119384765625;
        float j = fract(52.98291778564453125 * fract(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
        float3 r = float3(0.0);
        float w = 1.0;
        float2 q = in.vUV + (st * j);
        for (int i = 0; i < 10; i++)
        {
            r += (fast::min(tBloom.sample(smp, fast::clamp(q, float2(0.0), float2(1.0))).xyz, float3(3.0)) * w);
            w *= 0.930000007152557373046875;
            q += st;
        }
        x += (((r * (p.texel.z * 0.07500000298023223876953125)) * smoothstep(1.5, 0.100000001490116119384765625, far)) * smoothstep(0.0199999995529651641845703125, 0.300000011920928955078125, far));
    }
    x *= ((p.whiteBalance.xyz * p.exposure) * p.colorFilter.xyz);
    x = fast::max(x, float3(0.0));
    float3 param = (x * ((x * 2.5099999904632568359375) + float3(0.02999999932944774627685546875))) / ((x * ((x * 2.4300000667572021484375) + float3(0.589999973773956298828125))) + float3(0.14000000059604644775390625));
    float3 c = saturate0(param) * p.brightness;
    float3 param_1 = c;
    float3 param_2 = saturate0(param_1);
    float3 e = toSrgb(param_2);
    float3 param_3 = ((e - float3(0.5)) * p.contrast) + float3(0.5);
    e = saturate0(param_3);
    float l = dot(e, float3(0.2125999927520751953125, 0.715200006961822509765625, 0.072200000286102294921875));
    float3 param_4 = mix(float3(l), e, float3(p.saturation));
    e = saturate0(param_4);
    float2 v = in.vUV - float2(0.5);
    e *= (1.0 - ((p.vignette * dot(v, v)) * 1.60000002384185791015625));
    float3 _328;
    if (p.outputLinear != 0u)
    {
        float3 param_5 = e;
        _328 = toLinear(param_5);
    }
    else
    {
        _328 = e;
    }
    out.outColor = float4(_328, dot(e, float3(0.2989999949932098388671875, 0.58700001239776611328125, 0.114000000059604644775390625)));
    return out;
}

