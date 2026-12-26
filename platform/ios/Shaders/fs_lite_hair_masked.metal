// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CHAR NX_HAIR NX_MASKED. Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct LightGPU
{
    float4 positionRange;
    float4 directionType;
    float4 color;
    float4 spot;
    float4 shadow;
};

struct NxLights
{
    LightGPU lights[1];
};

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
};

struct NxFrameBlock
{
    FrameUniforms f;
};

struct ShadowViewGPU
{
    float4x4 viewProj;
    float4 atlasRect;
    float4 params;
};

struct NxShadowViews
{
    ShadowViewGPU views[1];
};

struct InstanceGPU
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct NxInstances
{
    InstanceGPU inst[1];
};

struct MaterialParams
{
    float4 baseColor;
    float4 emissive;
    float4 mrsn;
    float4 aoClip;
    float4 uvTransform;
    uint4 flags;
};

struct NxMaterials
{
    MaterialParams materials[1];
};

struct fs_lite_hair_masked_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_hair_masked_in
{
    float3 vWorldPos [[user(locn0)]];
    float3 vNormal [[user(locn1)]];
    float4 vTangent [[user(locn2)]];
    float2 vUV [[user(locn3)]];
    float2 vUV1 [[user(locn4)]];
    float vViewDepth [[user(locn5)]];
    uint vInstance [[user(locn6)]];
};

static inline __attribute__((always_inline))
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, const device NxLights& v_71, constant NxFrameBlock& v_104, thread float& vViewDepth, thread float4& gl_FragCoord, thread float3& vWorldPos, const device NxShadowViews& v_192, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_71.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_71.lights[li].shadow)[2u]);
    bool _93 = (first < 0) || (count == 0u);
    bool _110;
    if (!_93)
    {
        _110 = v_104.f.counts.z == 0u;
    }
    else
    {
        _110 = _93;
    }
    if (_110)
    {
        return 1.0;
    }
    float param = (v_104.f.shadowParams.w - vViewDepth) / (v_104.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param);
    if (fade <= 0.0)
    {
        return 1.0;
    }
    float2 param_1 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_1)));
    uint vi = uint(first);
    bool _153 = count > 1u;
    bool _161;
    if (_153)
    {
        _161 = zd > v_104.f.cascadeSplits.x;
    }
    else
    {
        _161 = _153;
    }
    if (_161)
    {
        vi++;
    }
    bool _168 = count > 2u;
    bool _175;
    if (_168)
    {
        _175 = zd > v_104.f.cascadeSplits.y;
    }
    else
    {
        _175 = _168;
    }
    if (_175)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * (((device float*)&v_71.lights[li].shadow)[0u] * ((device float*)&v_192.views[vi].params)[0u]));
    float4 c = v_192.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _227 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _234;
    if (!_227)
    {
        _234 = c.z > 1.0;
    }
    else
    {
        _234 = _227;
    }
    if (_234)
    {
        return 1.0;
    }
    float4 r = v_192.views[vi].atlasRect;
    float t = v_104.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    float s = 0.0;
    float3 _290 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _290.xy, _290.z);
    float3 _306 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _306.xy, _306.z);
    float3 _323 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _323.xy, _323.z);
    float3 _339 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _339.xy, _339.z);
    float _354 = mix(1.0, s * 0.25, fade * ((device float*)&v_71.lights[li].spot)[3u]);
    return _354;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

fragment fs_lite_hair_masked_out fs_lite_hair_masked(fs_lite_hair_masked_in in [[stage_in]], constant NxFrameBlock& v_104 [[buffer(1)]], const device NxInstances& _363 [[buffer(2)]], const device NxMaterials& _375 [[buffer(3)]], const device NxLights& v_71 [[buffer(5)]], const device NxShadowViews& v_192 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_hair_masked_out out = {};
    uint mi = ((device uint*)&_363.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_375.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_375.materials[mi].flags)[1u];
    float4 xf = _375.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _375.materials[mi].baseColor;
    float2 _433;
    _433.x = tBase.calculate_clamped_lod(smp, uv0);
    _433.y = tBase.calculate_unclamped_lod(smp, uv0);
    base.w *= (1.0 + (0.300000011920928955078125 * fast::max(0.0, _433.x)));
    float param = ((base.w - ((device float*)&_375.materials[mi].aoClip)[1u]) / fast::max(fwidth(base.w), 9.9999997473787516355514526367188e-05)) + 0.5;
    float cover = saturate0(param);
    if (cover < 0.0199999995529651641845703125)
    {
        discard_fragment();
    }
    float4 mr = _375.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        float2 gb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).yz;
        rough *= gb.x;
        metallic *= gb.y;
    }
    float3 emissive = float3(0.0);
    float4 em = _375.materials[mi].emissive;
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0)
    {
        emissive = (tEmissive.sample(smp, select(uv0, uv1, bool2(((uvSets >> 5u) & 1u) != 0u))).xyz * em.xyz) * em.w;
    }
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 Ng = N;
    float3 toEye = v_104.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    if ((flags & 8u) != 0u)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _608 = nt;
        float2 _610 = _608.xy * mr.w;
        nt.x = _610.x;
        nt.y = _610.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param_1 = metallic;
    metallic = saturate0(param_1);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_2 = dot(N, V);
    float NoV = saturate0(param_2);
    float fr = 1.0 - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    float3 S = fast::normalize(cross(N, in.vTangent.xyz)) * in.vTangent.w;
    float SoV = dot(S, V);
    float jit = (base.y - 0.300000011920928955078125) * 0.300000011920928955078125;
    uint dirs = min(v_104.f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -v_71.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        uint param_3 = i;
        float3 param_4 = Ng;
        float sh = sunShadow(param_3, param_4, v_71, v_104, in.vViewDepth, gl_FragCoord, in.vWorldPos, v_192, tAtlas, cmp);
        float VoL = dot(V, L);
        float il = rsqrt(fast::max(2.0 + (2.0 * VoL), 0.0199999995529651641845703125));
        float SoH = (dot(S, L) + SoV) * il;
        float NoH = (NoL + dot(N, V)) * il;
        float a = SoH - (NoH * (0.100000001490116119384765625 + jit));
        float b = SoH + (NoH * (0.14000000059604644775390625 - jit));
        float param_5 = -VoL;
        float back = saturate0(param_5);
        float param_6 = (NoL * 0.64999997615814208984375) + 0.3499999940395355224609375;
        float wrap = saturate0(param_6);
        float param_7 = 1.0 - (a * a);
        a = saturate0(param_7);
        float param_8 = 1.0 - (b * b);
        b = saturate0(param_8);
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        b *= b;
        b *= b;
        b *= b;
        float3 rad = v_71.lights[i].color.xyz * sh;
        lit += (rad * ((wrap + ((back * back) * (0.25 + (0.75 * fr)))) * 0.3183098733425140380859375));
        spec += ((rad * wrap) * (float3(a * 0.0500000007450580596923828125) + (base.xyz * (b * 0.10999999940395355224609375))));
    }
    uint n = ((device uint*)&_363.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (((device uint*)&_363.inst[in.vInstance].lights)[k >> uint(2)] >> ((k & 3u) * 8u)) & 255u;
        float3 d_1 = v_71.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_71.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_14 = 0.20000000298023223876953125 + ((0.800000011920928955078125 * dot(N, d_1)) * rsqrt(d2));
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_14);
        if (uint(((device float*)&v_71.lights[li].directionType)[3u]) == 2u)
        {
            float param_15 = dot((-d_1) * rsqrt(d2), v_71.lights[li].directionType.xyz);
            float param_16 = ((device float*)&v_71.lights[li].spot)[0u];
            float param_17 = ((device float*)&v_71.lights[li].spot)[1u];
            att *= spotAttenuation(param_15, param_16, param_17);
        }
        lit += (v_71.lights[li].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 amb = mix(v_104.f.groundColor.xyz, v_104.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_104.f.skyZenith.w;
    if (!gl_FrontFacing)
    {
        float param_18 = ((-1.39999997615814208984375) * N.y) - 0.100000001490116119384765625;
        amb = mix(amb, v_104.f.skyHorizon.xyz * (1.7999999523162841796875 * v_104.f.skyZenith.w), float3(saturate0(param_18)));
    }
    float3 rim = ((amb * 0.3499999940395355224609375) + float3(v_104.f.aoParams.w * 1.5)) * (fr * (0.60000002384185791015625 + (0.4000000059604644775390625 * N.y)));
    float param_19 = 1.0 - (2.0 * lit.y);
    amb += float3((v_104.f.aoParams.w * (0.3499999940395355224609375 + (0.64999997615814208984375 * NoV))) * saturate0(param_19));
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    float alpha = 1.0;
    float il_1 = rsqrt(2.0 + (2.0 * abs(V.y)));
    float b_1 = ((S.y + SoV) * il_1) + (((N.y + NoV) * il_1) * (0.100000001490116119384765625 - jit));
    float param_20 = 1.0 - (b_1 * b_1);
    b_1 = saturate0(param_20);
    b_1 *= b_1;
    b_1 *= b_1;
    b_1 *= b_1;
    col += ((((amb * b_1) * 0.2800000011920928955078125) + rim) * base.xyz);
    float dens = v_104.f.fogColor.w;
    float fd = dist - v_104.f.fogParams.z;
    if ((dens > 0.0) && (fd > 0.0))
    {
        float k_1 = fast::max(v_104.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_104.f.cameraPos.y - v_104.f.fogParams.y;
        float dh = k_1 * (in.vWorldPos.y - v_104.f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1278;
        if (abs(dh) > 0.001000000047497451305389404296875)
        {
            _1278 = (e0 * (1.0 - exp(-dh))) / dh;
        }
        else
        {
            _1278 = e0;
        }
        float fh = _1278;
        float amount = fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_104.f.fogParams.w);
        float param_21 = -dot(V, v_104.f.sunDir.xyz);
        float s = saturate0(param_21);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_104.f.fogColor.xyz + ((v_104.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    alpha = cover;
    out.outColor = float4(col, alpha);
    return out;
}

