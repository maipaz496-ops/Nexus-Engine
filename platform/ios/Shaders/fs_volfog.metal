// Made by tools/shaders/build_metal.py from shaders/glsl/volfog.frag . Do not edit.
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

struct NxVolFogParams
{
    float density;
    float anisotropy;
    float maxDistance;
    float heightFalloff;
    float heightOffset;
    float intensity;
    float noiseAmount;
    float noiseScale;
    float4 tint;
    uint steps;
    uint pad0;
    uint pad1;
    uint pad2;
    float4 texel;
};

struct fs_volfog_out
{
    float4 outColor [[color(0)]];
};

struct fs_volfog_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float vfHash(thread float3& q)
{
    q = fract((q * 0.31830990314483642578125) + float3(0.100000001490116119384765625));
    q *= 17.0;
    return fract(((q.x * q.y) * q.z) * ((q.x + q.y) + q.z));
}

static inline __attribute__((always_inline))
float vfNoise(thread const float3& x)
{
    float3 i = floor(x);
    float3 fr = fract(x);
    fr = (fr * fr) * (float3(3.0) - (fr * 2.0));
    float3 param = i;
    float _86 = vfHash(param);
    float3 param_1 = i + float3(1.0, 0.0, 0.0);
    float _93 = vfHash(param_1);
    float3 param_2 = i + float3(0.0, 1.0, 0.0);
    float _101 = vfHash(param_2);
    float3 param_3 = i + float3(1.0, 1.0, 0.0);
    float _106 = vfHash(param_3);
    float3 param_4 = i + float3(0.0, 0.0, 1.0);
    float _117 = vfHash(param_4);
    float3 param_5 = i + float3(1.0, 0.0, 1.0);
    float _122 = vfHash(param_5);
    float3 param_6 = i + float3(0.0, 1.0, 1.0);
    float _130 = vfHash(param_6);
    float3 param_7 = i + float3(1.0);
    float _135 = vfHash(param_7);
    return mix(mix(mix(_86, _93, fr.x), mix(_101, _106, fr.x), fr.y), mix(mix(_117, _122, fr.x), mix(_130, _135, fr.x), fr.y), fr.z);
}

fragment fs_volfog_out fs_volfog(fs_volfog_in in [[stage_in]], constant NxVolFogParams& p [[buffer(0)]], constant NxFrameBlock& _183 [[buffer(1)]], texture2d<float> tColor [[texture(0)]], texture2d<float> tDepth [[texture(1)]], sampler smp [[sampler(0)]], float4 gl_FragCoord [[position]])
{
    fs_volfog_out out = {};
    float3 scene = tColor.sample(smp, in.vUV).xyz;
    float d = tDepth.sample(smp, in.vUV).x;
    float4 w = _183.f.invViewProj * float4((in.vUV.x * 2.0) - 1.0, 1.0 - (in.vUV.y * 2.0), d, 1.0);
    float3 P = w.xyz / float3(w.w);
    float3 ro = _183.f.cameraPos.xyz;
    float3 rd = P - ro;
    float len = length(rd);
    if (len < 9.9999997473787516355514526367188e-05)
    {
        out.outColor = float4(scene, 1.0);
        return out;
    }
    rd /= float3(len);
    len = fast::min(len, p.maxDistance);
    uint n = max(p.steps, 4u);
    float dt = len / float(n);
    float2 param = gl_FragCoord.xy + float2(float(_183.f.counts.w & 63u) * 5.587999820709228515625);
    float jitter = ign(param);
    float cosT = dot(rd, _183.f.sunDir.xyz);
    float g = p.anisotropy;
    float phase = (1.0 - (g * g)) / (12.56637096405029296875 * pow(fast::max((1.0 + (g * g)) - ((2.0 * g) * cosT), 0.001000000047497451305389404296875), 1.5));
    float3 scatter = float3(0.0);
    float trans = 1.0;
    float k = fast::max(p.heightFalloff, 9.9999997473787516355514526367188e-05);
    for (uint i = 0u; i < n; i++)
    {
        float t = (float(i) + jitter) * dt;
        float3 q = ro + (rd * t);
        float dens = p.density * exp((-k) * fast::max(q.y - p.heightOffset, 0.0));
        if (p.noiseAmount > 0.0)
        {
            float3 param_1 = (q * p.noiseScale) + float3(_183.f.cameraParams.y * 0.0199999995529651641845703125, 0.0, 0.0);
            dens *= mix(1.0, vfNoise(param_1) * 2.0, p.noiseAmount);
        }
        float ext = fast::max(dens, 0.0) * dt;
        float stepT = exp(-ext);
        float3 inscatter = ((((((_183.f.sunColor.xyz * phase) * 4.0) * 3.1415927410125732421875) * 0.25) + ((_183.f.skyZenith.xyz * _183.f.skyZenith.w) * 0.25)) * p.tint.xyz) * p.intensity;
        scatter += (inscatter * (trans * (1.0 - stepT)));
        trans *= stepT;
    }
    out.outColor = float4((scene * trans) + scatter, 1.0);
    return out;
}

