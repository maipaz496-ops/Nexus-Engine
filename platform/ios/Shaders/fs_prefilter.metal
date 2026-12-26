// Made by tools/shaders/build_metal.py from shaders/glsl/prefilter.frag . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxPrefilterParams
{
    uint face;
    float roughness;
    float sourceResolution;
    uint samples;
};

struct fs_prefilter_out
{
    float4 outColor [[color(0)]];
};

struct fs_prefilter_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 cubeDir(thread const uint& face, thread const float2& uv)
{
    float2 st = (uv * 2.0) - float2(1.0);
    float3 fw;
    float3 r;
    float3 u;
    switch (face)
    {
        case 0u:
        {
            fw = float3(1.0, 0.0, 0.0);
            r = float3(0.0, 0.0, -1.0);
            u = float3(0.0, 1.0, 0.0);
            break;
        }
        case 1u:
        {
            fw = float3(-1.0, 0.0, 0.0);
            r = float3(0.0, 0.0, 1.0);
            u = float3(0.0, 1.0, 0.0);
            break;
        }
        case 2u:
        {
            fw = float3(0.0, 1.0, 0.0);
            r = float3(1.0, 0.0, 0.0);
            u = float3(0.0, 0.0, -1.0);
            break;
        }
        case 3u:
        {
            fw = float3(0.0, -1.0, 0.0);
            r = float3(1.0, 0.0, 0.0);
            u = float3(0.0, 0.0, 1.0);
            break;
        }
        case 4u:
        {
            fw = float3(0.0, 0.0, 1.0);
            r = float3(1.0, 0.0, 0.0);
            u = float3(0.0, 1.0, 0.0);
            break;
        }
        default:
        {
            fw = float3(0.0, 0.0, -1.0);
            r = float3(-1.0, 0.0, 0.0);
            u = float3(0.0, 1.0, 0.0);
            break;
        }
    }
    return fast::normalize((fw + (r * st.x)) - (u * st.y));
}

static inline __attribute__((always_inline))
float radicalInverse(thread uint& b)
{
    b = (b << 16u) | (b >> 16u);
    b = ((b & 1431655765u) << 1u) | ((b & 2863311530u) >> 1u);
    b = ((b & 858993459u) << 2u) | ((b & 3435973836u) >> 2u);
    b = ((b & 252645135u) << 4u) | ((b & 4042322160u) >> 4u);
    b = ((b & 16711935u) << 8u) | ((b & 4278255360u) >> 8u);
    return float(b) * 2.3283064365386962890625e-10;
}

static inline __attribute__((always_inline))
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

static inline __attribute__((always_inline))
float D_GGX(thread const float& NoH, thread const float& a)
{
    float a2 = a * a;
    float d = (((NoH * a2) - NoH) * NoH) + 1.0;
    return a2 / ((3.1415927410125732421875 * d) * d);
}

fragment fs_prefilter_out fs_prefilter(fs_prefilter_in in [[stage_in]], constant NxPrefilterParams& p [[buffer(0)]], texturecube<float> src [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_prefilter_out out = {};
    uint param = p.face;
    float2 param_1 = in.vUV;
    float3 N = cubeDir(param, param_1);
    bool _178 = p.roughness <= 0.0;
    bool _186;
    if (!_178)
    {
        _186 = p.samples <= 1u;
    }
    else
    {
        _186 = _178;
    }
    if (_186)
    {
        out.outColor = float4(src.sample(smp, N, level(0.0)).xyz, 1.0);
        return out;
    }
    float a = fast::max(p.roughness * p.roughness, 0.001000000047497451305389404296875);
    float3 up = select(float3(1.0, 0.0, 0.0), float3(0.0, 0.0, 1.0), bool3(abs(N.z) < 0.999000012874603271484375));
    float3 T = fast::normalize(cross(up, N));
    float3 B = cross(N, T);
    float saTexel = 12.56637096405029296875 / ((6.0 * p.sourceResolution) * p.sourceResolution);
    float3 sum = float3(0.0);
    float w = 0.0;
    for (uint i = 0u; i < p.samples; i++)
    {
        float u1 = (float(i) + 0.5) / float(p.samples);
        uint param_2 = i;
        float _272 = radicalInverse(param_2);
        float u2 = _272;
        float phi = 6.283185482025146484375 * u2;
        float cosT = sqrt((1.0 - u1) / (1.0 + (((a * a) - 1.0) * u1)));
        float sinT = sqrt(1.0 - (cosT * cosT));
        float3 H = ((T * (sinT * cos(phi))) + (B * (sinT * sin(phi)))) + (N * cosT);
        float3 L = (H * (2.0 * dot(N, H))) - N;
        float NoL = dot(N, L);
        if (NoL <= 0.0)
        {
            continue;
        }
        float param_3 = dot(N, H);
        float NoH = saturate0(param_3);
        float param_4 = NoH;
        float param_5 = a;
        float pdf = D_GGX(param_4, param_5) * 0.25;
        float saSample = 1.0 / ((float(p.samples) * pdf) + 9.9999997473787516355514526367188e-05);
        float lod = fast::max((0.5 * log2(saSample / saTexel)) + 1.0, 0.0);
        sum += (src.sample(smp, L, level(lod)).xyz * NoL);
        w += NoL;
    }
    out.outColor = float4(sum / float3(fast::max(w, 9.9999997473787516355514526367188e-05)), 1.0);
    return out;
}

