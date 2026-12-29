// Made by tools/shaders/build_metal.py from shaders/glsl/ssr.frag . Do not edit.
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

struct NxSSRParams
{
    float maxDistance;
    float thickness;
    float maxRoughness;
    float intensity;
    uint steps;
    uint pad0;
    uint pad1;
    uint pad2;
    float4 texel;
};

struct fs_ssr_out
{
    float4 outColor [[color(0)]];
};

struct fs_ssr_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 viewPosFromDepth(thread const float2& uv, thread const float& depth, constant NxFrameBlock& v_109)
{
    float4 v = v_109.f.invProj * float4((uv.x * 2.0) - 1.0, 1.0 - (uv.y * 2.0), depth, 1.0);
    return v.xyz / float3(v.w);
}

static inline __attribute__((always_inline))
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

static inline __attribute__((always_inline))
float3 octDecode(thread float2& e)
{
    e = (e * 2.0) - float2(1.0);
    float3 n = float3(e, (1.0 - abs(e.x)) - abs(e.y));
    float param = -n.z;
    float t = saturate0(param);
    float3 _79 = n;
    float3 _86 = n;
    float2 _88 = _86.xy + select(float2(t), float2(-t), _79.xy >= float2(0.0));
    n.x = _88.x;
    n.y = _88.y;
    return fast::normalize(n);
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

fragment fs_ssr_out fs_ssr(fs_ssr_in in [[stage_in]], constant NxSSRParams& p [[buffer(0)]], constant NxFrameBlock& v_109 [[buffer(1)]], texture2d<float> tColor [[texture(0)]], texture2d<float> tDepth [[texture(1)]], texture2d<float> tGBuffer [[texture(2)]], sampler smp [[sampler(0)]], float4 gl_FragCoord [[position]])
{
    fs_ssr_out out = {};
    float4 base = tColor.sample(smp, in.vUV);
    float4 gb = tGBuffer.sample(smp, in.vUV);
    float d = tDepth.sample(smp, in.vUV).x;
    bool _167 = d >= 1.0;
    bool _175;
    if (!_167)
    {
        _175 = gb.w <= 0.00999999977648258209228515625;
    }
    else
    {
        _175 = _167;
    }
    bool _189;
    if (!_175)
    {
        _189 = gb.z > p.maxRoughness;
    }
    else
    {
        _189 = _175;
    }
    if (_189)
    {
        out.outColor = base;
        return out;
    }
    float2 param = in.vUV;
    float param_1 = d;
    float3 P = viewPosFromDepth(param, param_1, v_109);
    float2 param_2 = gb.xy;
    float3 _206 = octDecode(param_2);
    float3 Nw = _206;
    float3 N = fast::normalize((v_109.f.view * float4(Nw, 0.0)).xyz);
    float3 R = reflect(fast::normalize(P), N);
    if (R.z > 0.60000002384185791015625)
    {
        out.outColor = base;
        return out;
    }
    float stepLen = p.maxDistance / float(p.steps);
    float3 pos = P;
    float2 hitUV = float2(0.0);
    bool hit = false;
    float tHit = 0.0;
    for (uint i = 1u; i <= p.steps; i++)
    {
        float2 param_3 = gl_FragCoord.xy;
        pos = P + (R * ((stepLen * float(i)) * (0.5 + (0.5 * ign(param_3)))));
        float4 c = v_109.f.proj * float4(pos, 1.0);
        float2 uv = float2(((c.x / c.w) * 0.5) + 0.5, 0.5 - ((c.y / c.w) * 0.5));
        bool _304 = any(uv < float2(0.0));
        bool _312;
        if (!_304)
        {
            _312 = any(uv > float2(1.0));
        }
        else
        {
            _312 = _304;
        }
        if (_312)
        {
            break;
        }
        float2 param_4 = uv;
        float param_5 = tDepth.sample(smp, uv).x;
        float sceneZ = viewPosFromDepth(param_4, param_5, v_109).z;
        float diff = sceneZ - pos.z;
        bool _334 = diff > 0.0;
        bool _341;
        if (_334)
        {
            _341 = diff < p.thickness;
        }
        else
        {
            _341 = _334;
        }
        if (_341)
        {
            float3 lo = pos - (R * stepLen);
            float3 hi = pos;
            for (int k = 0; k < 4; k++)
            {
                float3 mid = (lo + hi) * 0.5;
                float4 mc = v_109.f.proj * float4(mid, 1.0);
                float2 muv = float2(((mc.x / mc.w) * 0.5) + 0.5, 0.5 - ((mc.y / mc.w) * 0.5));
                float2 param_6 = muv;
                float param_7 = tDepth.sample(smp, muv).x;
                if (viewPosFromDepth(param_6, param_7, v_109).z > mid.z)
                {
                    hi = mid;
                }
                else
                {
                    lo = mid;
                }
                hitUV = muv;
            }
            hit = true;
            tHit = float(i) / float(p.steps);
            break;
        }
    }
    if (!hit)
    {
        out.outColor = base;
        return out;
    }
    float2 edge = smoothstep(float2(0.0), float2(0.100000001490116119384765625), hitUV) * (float2(1.0) - smoothstep(float2(0.89999997615814208984375), float2(1.0), hitUV));
    float param_8 = 1.0 - (R.z * 1.60000002384185791015625);
    float fade = (((edge.x * edge.y) * (1.0 - tHit)) * (1.0 - (gb.z / p.maxRoughness))) * saturate0(param_8);
    float3 refl = tColor.sample(smp, hitUV).xyz;
    float param_9 = (gb.w * fade) * p.intensity;
    out.outColor = float4(mix(base.xyz, refl, float3(saturate0(param_9))), base.w);
    return out;
}

