// Made by tools/shaders/build_metal.py from shaders/glsl/ssao.frag . Do not edit.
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

struct fs_ssao_out
{
    float4 outColor [[color(0)]];
};

struct fs_ssao_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 viewPosFromDepth(thread const float2& uv, thread const float& depth, constant NxFrameBlock& v_54)
{
    float4 v = v_54.f.invProj * float4((uv.x * 2.0) - 1.0, 1.0 - (uv.y * 2.0), depth, 1.0);
    return v.xyz / float3(v.w);
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

fragment fs_ssao_out fs_ssao(fs_ssao_in in [[stage_in]], constant NxSSAOParams& p [[buffer(0)]], constant NxFrameBlock& v_54 [[buffer(1)]], texture2d<float> tDepth [[texture(0)]], sampler smp [[sampler(0)]], float4 gl_FragCoord [[position]])
{
    fs_ssao_out out = {};
    float2 uv = in.vUV;
    float d = tDepth.sample(smp, uv).x;
    if (d >= 1.0)
    {
        out.outColor = float4(1.0);
        return out;
    }
    float2 param = uv;
    float param_1 = d;
    float3 P = viewPosFromDepth(param, param_1, v_54);
    float2 t = p.texel.xy;
    float2 param_2 = uv + float2(t.x, 0.0);
    float param_3 = tDepth.sample(smp, (uv + float2(t.x, 0.0))).x;
    float3 Pr = viewPosFromDepth(param_2, param_3, v_54) - P;
    float2 param_4 = uv - float2(t.x, 0.0);
    float param_5 = tDepth.sample(smp, (uv - float2(t.x, 0.0))).x;
    float3 Pl = P - viewPosFromDepth(param_4, param_5, v_54);
    float2 param_6 = uv + float2(0.0, t.y);
    float param_7 = tDepth.sample(smp, (uv + float2(0.0, t.y))).x;
    float3 Pd = viewPosFromDepth(param_6, param_7, v_54) - P;
    float2 param_8 = uv - float2(0.0, t.y);
    float param_9 = tDepth.sample(smp, (uv - float2(0.0, t.y))).x;
    float3 Pu = P - viewPosFromDepth(param_8, param_9, v_54);
    float3 dx = select(Pl, Pr, bool3(abs(Pr.z) < abs(Pl.z)));
    float3 dy = select(Pu, Pd, bool3(abs(Pd.z) < abs(Pu.z)));
    float3 N = fast::normalize(cross(dy, dx));
    float2 param_10 = gl_FragCoord.xy;
    float ang = (ign(param_10) * 2.0) * 3.1415927410125732421875;
    float3 rnd = float3(cos(ang), sin(ang), 0.0);
    float3 T = fast::normalize(rnd - (N * dot(rnd, N)));
    float3 B = cross(N, T);
    float occ = 0.0;
    for (uint i = 0u; i < p.samples; i++)
    {
        float3 S = P + ((((T * p.kern[i].x) + (B * p.kern[i].y)) + (N * p.kern[i].z)) * p.radius);
        float4 c = v_54.f.proj * float4(S, 1.0);
        float2 suv = float2(((c.x / c.w) * 0.5) + 0.5, 0.5 - ((c.y / c.w) * 0.5));
        bool _343 = any(suv < float2(0.0));
        bool _351;
        if (!_343)
        {
            _351 = any(suv > float2(1.0));
        }
        else
        {
            _351 = _343;
        }
        if (_351)
        {
            continue;
        }
        float2 param_11 = suv;
        float param_12 = tDepth.sample(smp, suv).x;
        float sceneZ = viewPosFromDepth(param_11, param_12, v_54).z;
        float range = smoothstep(0.0, 1.0, p.radius / fast::max(abs(P.z - sceneZ), 9.9999997473787516355514526367188e-05));
        occ += (float(sceneZ >= (S.z + p.bias0)) * range);
    }
    float ao = 1.0 - ((occ / float(max(p.samples, 1u))) * p.intensity);
    float param_13 = ao;
    out.outColor = float4(pow(saturate0(param_13), p.power));
    return out;
}

