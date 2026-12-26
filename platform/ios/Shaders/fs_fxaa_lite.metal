// Made by tools/shaders/build_metal.py from shaders/glsl/post_lite.frag . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxFXAAParams
{
    float4 texel;
    float subpix;
    float edgeThreshold;
    float edgeThresholdMin;
    float sharp;
};

struct fs_fxaa_lite_out
{
    float4 outColor [[color(0)]];
};

struct fs_fxaa_lite_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float lh(thread const float2& q)
{
    float3 a = fract(q.xyx * 0.103100001811981201171875);
    a += float3(dot(a, a.yzx + float3(33.3300018310546875)));
    return fract((a.x + a.y) * a.z);
}

static inline __attribute__((always_inline))
float3 lens(thread const float2& uv, thread const float& tm, thread const float& amount, constant NxFXAAParams& p)
{
    float3 o = float3(0.0);
    float2 q = uv * float2(p.edgeThresholdMin, 1.0);
    float2 g = q * float2(7.0, 2.599999904632568359375);
    float col = floor(g.x);
    float2 param = float2(col, 3.0);
    float hc = lh(param);
    g.y -= ((tm * (0.0500000007450580596923828125 + (0.100000001490116119384765625 * hc))) + (hc * 7.0));
    float2 i = floor(g);
    float2 v = g - i;
    float2 param_1 = i + float2(11.0);
    float h = lh(param_1);
    if (h < (0.1599999964237213134765625 * amount))
    {
        float w = fract((tm * 0.10999999940395355224609375) + (h * 9.0));
        float y = 0.5 + (0.3400000035762786865234375 * sin((w * 6.28299999237060546875) + (sin(w * 6.28299999237060546875) * 0.699999988079071044921875)));
        float x = (0.5 + ((hc - 0.5) * 0.4000000059604644775390625)) + (0.0599999986588954925537109375 * sin((v.y * 11.0) + (h * 40.0)));
        float2 e = (v - float2(x, y)) / float2(7.0, 2.599999904632568359375);
        float r = 0.01400000043213367462158203125 + (0.01200000010430812835693359375 * fract(h * 57.0));
        float k = 1.0 - (length(e) / r);
        if (k > 0.0)
        {
            o = float3((-e) * 1.7000000476837158203125, smoothstep(0.0, 0.25, k));
        }
    }
    if (o.z <= 0.0)
    {
        float2 g_1 = q * 15.0;
        float2 i_1 = floor(g_1);
        float2 v_1 = g_1 - i_1;
        float2 param_2 = i_1;
        float h_1 = lh(param_2);
        float s = (tm * 0.100000001490116119384765625) + (h_1 * 13.0);
        float n = floor(s);
        float a = s - n;
        float2 param_3 = (i_1 + float2(n * 1.7000000476837158203125)) + float2(5.0);
        float h2 = lh(param_3);
        if (h2 < (0.100000001490116119384765625 * amount))
        {
            float2 param_4 = i_1 + float2(n);
            float2 param_5 = (i_1 - float2(n)) + float2(9.0);
            float2 e_1 = ((v_1 - float2(0.300000011920928955078125)) - (float2(lh(param_4), lh(param_5)) * 0.4000000059604644775390625)) / float2(15.0);
            float r_1 = ((0.0030000000260770320892333984375 + (0.007000000216066837310791015625 * fract(h2 * 91.0))) * smoothstep(0.0, 0.0599999986588954925537109375, a)) * (1.0 - smoothstep(0.699999988079071044921875, 1.0, a));
            float k_1 = 1.0 - (length(e_1) / fast::max(r_1, 9.9999997473787516355514526367188e-05));
            if (k_1 > 0.0)
            {
                o = float3((-e_1) * 1.89999997615814208984375, smoothstep(0.0, 0.300000011920928955078125, k_1));
            }
        }
    }
    o.x /= p.edgeThresholdMin;
    return o;
}

static inline __attribute__((always_inline))
float3 saturate0(thread const float3& x)
{
    return fast::clamp(x, float3(0.0), float3(1.0));
}

static inline __attribute__((always_inline))
float3 toLinear(thread const float3& c)
{
    return c * ((c * ((c * 0.305306017398834228515625) + float3(0.6821711063385009765625))) + float3(0.01252287812530994415283203125));
}

fragment fs_fxaa_lite_out fs_fxaa_lite(fs_fxaa_lite_in in [[stage_in]], constant NxFXAAParams& p [[buffer(0)]], texture2d<float> tTex [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_fxaa_lite_out out = {};
    if (p.subpix > 0.0)
    {
        float2 param = in.vUV;
        float param_1 = p.edgeThreshold;
        float param_2 = p.subpix;
        float3 d = lens(param, param_1, param_2, p);
        if (d.z > 0.0199999995529651641845703125)
        {
            float3 a = tTex.sample(smp, fast::clamp(in.vUV + (d.xy * 2.0), float2(0.00200000009499490261077880859375), float2(0.99800002574920654296875))).xyz;
            float3 b = tTex.sample(smp, in.vUV).xyz;
            float rim = 1.0 - d.z;
            float3 param_3 = mix(b, (a * (1.03999996185302734375 - (0.300000011920928955078125 * rim))) + float3(0.0199999995529651641845703125 * d.z), float3(d.z));
            float3 param_4 = saturate0(param_3);
            out.outColor = float4(toLinear(param_4), 1.0);
            return out;
        }
    }
    float2 t = p.texel.xy;
    float4 M = tTex.sample(smp, in.vUV);
    float4 N = tTex.sample(smp, (in.vUV + float2(0.0, -t.y)));
    float4 S = tTex.sample(smp, (in.vUV + float2(0.0, t.y)));
    float4 E = tTex.sample(smp, (in.vUV + float2(t.x, 0.0)));
    float4 W = tTex.sample(smp, (in.vUV + float2(-t.x, 0.0)));
    float hi = fast::max(M.w, fast::max(fast::max(N.w, S.w), fast::max(E.w, W.w)));
    float lo = fast::min(M.w, fast::min(fast::min(N.w, S.w), fast::min(E.w, W.w)));
    float3 c = M.xyz;
    if ((hi - lo) > fast::max(0.0900000035762786865234375, hi * 0.20000000298023223876953125))
    {
        float2 g = float2(S.w - N.w, W.w - E.w);
        float m = fast::max(abs(g.x), abs(g.y));
        if (m > 0.0199999995529651641845703125)
        {
            float2 d_1 = (g / float2(m)) * t;
            float4 a_1 = tTex.sample(smp, (in.vUV + (d_1 * 0.3300000131130218505859375)));
            float4 b_1 = tTex.sample(smp, (in.vUV - (d_1 * 0.3300000131130218505859375)));
            float4 e = tTex.sample(smp, (in.vUV + d_1));
            float4 h = tTex.sample(smp, (in.vUV - d_1));
            float4 near = (a_1 + b_1) * 0.5;
            float4 wide = (near * 0.5) + ((e + h) * 0.25);
            bool _616 = wide.w < lo;
            bool _624;
            if (!_616)
            {
                _624 = wide.w > hi;
            }
            else
            {
                _624 = _616;
            }
            float3 _625;
            if (_624)
            {
                _625 = near.xyz;
            }
            else
            {
                _625 = wide.xyz;
            }
            c = _625;
        }
    }
    else
    {
        float3 mn = fast::min(M.xyz, fast::min(fast::min(N.xyz, S.xyz), fast::min(E.xyz, W.xyz)));
        float3 mx = fast::max(M.xyz, fast::max(fast::max(N.xyz, S.xyz), fast::max(E.xyz, W.xyz)));
        float3 param_5 = fast::min(mn, float3(1.0) - mx) / fast::max(mx, float3(0.0040000001899898052215576171875));
        float3 k = sqrt(saturate0(param_5)) * ((-0.20000000298023223876953125) * p.sharp);
        float3 param_6 = (c + ((((N.xyz + S.xyz) + E.xyz) + W.xyz) * k)) / (float3(1.0) + (k * 4.0));
        c = saturate0(param_6);
    }
    float3 param_7 = c;
    out.outColor = float4(toLinear(param_7), 1.0);
    return out;
}

