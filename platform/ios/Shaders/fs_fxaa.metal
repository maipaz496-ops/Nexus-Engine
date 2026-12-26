// Made by tools/shaders/build_metal.py from shaders/glsl/fxaa.frag . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"
#pragma clang diagnostic ignored "-Wmissing-braces"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

template<typename T, size_t Num>
struct spvUnsafeArray
{
    T elements[Num ? Num : 1];
    
    thread T& operator [] (size_t pos) thread
    {
        return elements[pos];
    }
    constexpr const thread T& operator [] (size_t pos) const thread
    {
        return elements[pos];
    }
    
    device T& operator [] (size_t pos) device
    {
        return elements[pos];
    }
    constexpr const device T& operator [] (size_t pos) const device
    {
        return elements[pos];
    }
    
    constexpr const constant T& operator [] (size_t pos) const constant
    {
        return elements[pos];
    }
    
    threadgroup T& operator [] (size_t pos) threadgroup
    {
        return elements[pos];
    }
    constexpr const threadgroup T& operator [] (size_t pos) const threadgroup
    {
        return elements[pos];
    }
};

struct NxFXAAParams
{
    float4 texel;
    float subpix;
    float edgeThreshold;
    float edgeThresholdMin;
    float pad;
};

constant spvUnsafeArray<float, 12> _556 = spvUnsafeArray<float, 12>({ 1.0, 1.0, 1.0, 1.0, 1.0, 1.5, 2.0, 2.0, 2.0, 2.0, 4.0, 8.0 });

struct fs_fxaa_out
{
    float4 outColor [[color(0)]];
};

struct fs_fxaa_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 saturate0(thread const float3& x)
{
    return fast::clamp(x, float3(0.0), float3(1.0));
}

static inline __attribute__((always_inline))
float3 sharpenCas(thread const float3& c, thread const float3& n, thread const float3& s, thread const float3& e, thread const float3& w, thread const float& a)
{
    float3 mn = fast::min(c, fast::min(fast::min(n, s), fast::min(e, w)));
    float3 mx = fast::max(c, fast::max(fast::max(n, s), fast::max(e, w)));
    float3 param = fast::min(mn, float3(1.0) - mx) / fast::max(mx, float3(0.001000000047497451305389404296875));
    float3 k = sqrt(saturate0(param)) * ((-a) * 0.20000000298023223876953125);
    float3 param_1 = (c + ((((n + s) + e) + w) * k)) / (float3(1.0) + (k * 4.0));
    return saturate0(param_1);
}

static inline __attribute__((always_inline))
float3 srgbToLinear(thread const float3& c)
{
    return select(pow((c + float3(0.054999999701976776123046875)) / float3(1.05499994754791259765625), float3(2.400000095367431640625)), c / float3(12.9200000762939453125), c <= float3(0.040449999272823333740234375));
}

static inline __attribute__((always_inline))
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

fragment fs_fxaa_out fs_fxaa(fs_fxaa_in in [[stage_in]], constant NxFXAAParams& p [[buffer(0)]], texture2d<float> tTex [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_fxaa_out out = {};
    float2 uv = in.vUV;
    float2 t = p.texel.xy;
    float4 cM = tTex.sample(smp, uv);
    float4 cN = tTex.sample(smp, (uv + float2(0.0, -t.y)));
    float4 cS = tTex.sample(smp, (uv + float2(0.0, t.y)));
    float4 cE = tTex.sample(smp, (uv + float2(t.x, 0.0)));
    float4 cW = tTex.sample(smp, (uv + float2(-t.x, 0.0)));
    float lM = cM.w;
    float lN = cN.w;
    float lS = cS.w;
    float lE = cE.w;
    float lW = cW.w;
    float lMax = fast::max(lM, fast::max(fast::max(lN, lS), fast::max(lE, lW)));
    float lMin = fast::min(lM, fast::min(fast::min(lN, lS), fast::min(lE, lW)));
    float range = lMax - lMin;
    float3 _247;
    if (p.pad > 0.0)
    {
        float3 param = cM.xyz;
        float3 param_1 = cN.xyz;
        float3 param_2 = cS.xyz;
        float3 param_3 = cE.xyz;
        float3 param_4 = cW.xyz;
        float param_5 = p.pad;
        _247 = sharpenCas(param, param_1, param_2, param_3, param_4, param_5);
    }
    else
    {
        _247 = cM.xyz;
    }
    float3 rgbM = _247;
    if (range < fast::max(p.edgeThresholdMin, lMax * p.edgeThreshold))
    {
        float3 param_6 = rgbM;
        out.outColor = float4(srgbToLinear(param_6), 1.0);
        return out;
    }
    float lNW = tTex.sample(smp, (uv + float2(-t.x, -t.y))).w;
    float lNE = tTex.sample(smp, (uv + float2(t.x, -t.y))).w;
    float lSW = tTex.sample(smp, (uv + float2(-t.x, t.y))).w;
    float lSE = tTex.sample(smp, (uv + float2(t.x, t.y))).w;
    float edgeH = (abs((lNW + lNE) - (2.0 * lN)) + (2.0 * abs((lW + lE) - (2.0 * lM)))) + abs((lSW + lSE) - (2.0 * lS));
    float edgeV = (abs((lNW + lSW) - (2.0 * lW)) + (2.0 * abs((lN + lS) - (2.0 * lM)))) + abs((lNE + lSE) - (2.0 * lE));
    bool horizontal = edgeH >= edgeV;
    float l1 = horizontal ? lN : lW;
    float l2 = horizontal ? lS : lE;
    float g1 = abs(l1 - lM);
    float g2 = abs(l2 - lM);
    float _430;
    if (horizontal)
    {
        _430 = t.y;
    }
    else
    {
        _430 = t.x;
    }
    float stepLen = _430;
    float lLocal;
    if (g1 >= g2)
    {
        stepLen = -stepLen;
        lLocal = 0.5 * (l1 + lM);
    }
    else
    {
        lLocal = 0.5 * (l2 + lM);
    }
    float gScaled = 0.25 * fast::max(g1, g2);
    float2 cuv = uv;
    if (horizontal)
    {
        cuv.y += (stepLen * 0.5);
    }
    else
    {
        cuv.x += (stepLen * 0.5);
    }
    float2 _483;
    if (horizontal)
    {
        _483 = float2(t.x, 0.0);
    }
    else
    {
        _483 = float2(0.0, t.y);
    }
    float2 off = _483;
    float2 uv1 = cuv - off;
    float2 uv2 = cuv + off;
    float e1 = tTex.sample(smp, uv1).w - lLocal;
    float e2 = tTex.sample(smp, uv2).w - lLocal;
    bool d1 = abs(e1) >= gScaled;
    bool d2 = abs(e2) >= gScaled;
    int i = 0;
    for (;;)
    {
        bool _539 = i < 12;
        bool _546;
        if (_539)
        {
            _546 = !(d1 && d2);
        }
        else
        {
            _546 = _539;
        }
        if (_546)
        {
            if (!d1)
            {
                uv1 -= (off * _556[i]);
                e1 = tTex.sample(smp, uv1).w - lLocal;
                d1 = abs(e1) >= gScaled;
            }
            if (!d2)
            {
                uv2 += (off * _556[i]);
                e2 = tTex.sample(smp, uv2).w - lLocal;
                d2 = abs(e2) >= gScaled;
            }
            i++;
            continue;
        }
        else
        {
            break;
        }
    }
    float _606;
    if (horizontal)
    {
        _606 = uv.x - uv1.x;
    }
    else
    {
        _606 = uv.y - uv1.y;
    }
    float dist1 = _606;
    float _623;
    if (horizontal)
    {
        _623 = uv2.x - uv.x;
    }
    else
    {
        _623 = uv2.y - uv.y;
    }
    float dist2 = _623;
    bool closer1 = dist1 < dist2;
    float dist = fast::min(dist1, dist2);
    float span = dist1 + dist2;
    bool correct = ((closer1 ? e1 : e2) < 0.0) != (lM < lLocal);
    float _662;
    if (correct)
    {
        _662 = ((-dist) / span) + 0.5;
    }
    else
    {
        _662 = 0.0;
    }
    float pixelOffset = _662;
    float avg = (((((2.0 * (((lN + lS) + lE) + lW)) + lNW) + lNE) + lSW) + lSE) / 12.0;
    float param_7 = abs(avg - lM) / range;
    float sub = saturate0(param_7);
    sub = ((((-2.0) * sub) + 3.0) * sub) * sub;
    float subOffset = (sub * sub) * p.subpix;
    float o = fast::max(pixelOffset, subOffset);
    float2 fuv = uv;
    if (horizontal)
    {
        fuv.y += (o * stepLen);
    }
    else
    {
        fuv.x += (o * stepLen);
    }
    float3 res = tTex.sample(smp, fuv).xyz;
    if (p.pad > 0.0)
    {
        float3 param_8 = res;
        float3 param_9 = cN.xyz;
        float3 param_10 = cS.xyz;
        float3 param_11 = cE.xyz;
        float3 param_12 = cW.xyz;
        float param_13 = p.pad * 0.5;
        res = sharpenCas(param_8, param_9, param_10, param_11, param_12, param_13);
    }
    float3 param_14 = res;
    out.outColor = float4(srgbToLinear(param_14), 1.0);
    return out;
}

