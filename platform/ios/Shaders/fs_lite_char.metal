// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CHAR. Do not edit.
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

struct fs_lite_char_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_char_in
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
float sunFar(thread const float3& N, constant NxFrameBlock& v_84, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_84.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_84.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_84.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _161 = m;
    float3 _163 = _161.xyz * 40.0;
    m.x = _163.x;
    m.y = _163.y;
    m.z = _163.z;
    float _202 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _202;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_84, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_212, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_329, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_212.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_212.lights[li].shadow)[2u]);
    float _228;
    if (li == 0u)
    {
        float3 param = N;
        _228 = sunFar(param, v_84, vWorldPos, tSunMap, smp);
    }
    else
    {
        _228 = 1.0;
    }
    float wide = _228;
    bool _240 = (first < 0) || (count == 0u);
    bool _249;
    if (!_240)
    {
        _249 = v_84.f.counts.z == 0u;
    }
    else
    {
        _249 = _240;
    }
    if (_249)
    {
        return wide;
    }
    float param_1 = (v_84.f.shadowParams.w - vViewDepth) / (v_84.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _292 = count > 1u;
    bool _300;
    if (_292)
    {
        _300 = zd > v_84.f.cascadeSplits.x;
    }
    else
    {
        _300 = _292;
    }
    if (_300)
    {
        vi++;
    }
    bool _307 = count > 2u;
    bool _314;
    if (_307)
    {
        _314 = zd > v_84.f.cascadeSplits.y;
    }
    else
    {
        _314 = _307;
    }
    if (_314)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_212.lights[li].shadow)[0u] * ((device float*)&v_329.views[vi].params)[0u]) * 1.0));
    float4 c = v_329.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _362 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _369;
    if (!_362)
    {
        _369 = c.z > 1.0;
    }
    else
    {
        _369 = _362;
    }
    if (_369)
    {
        return wide;
    }
    float4 r = v_329.views[vi].atlasRect;
    float t = v_84.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_84.f.aoParams.y > 0.75)
    {
        float3 _426 = float3(uv, c.z);
        float _437 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _426.xy, _426.z), fade * ((device float*)&v_212.lights[li].spot)[3u]));
        return _437;
    }
    float s = 0.0;
    float3 _453 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _453.xy, _453.z);
    float3 _469 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _469.xy, _469.z);
    float3 _486 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _486.xy, _486.z);
    float3 _502 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _502.xy, _502.z);
    float _516 = mix(wide, s * 0.25, fade * ((device float*)&v_212.lights[li].spot)[3u]);
    return _516;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 glassSky(thread const float3& R, constant NxFrameBlock& v_84)
{
    float h = ((0.0900000035762786865234375 + (0.017999999225139617919921875 * sin((R.x * 9.0) + 1.2999999523162841796875))) + (0.01200000010430812835693359375 * sin(R.z * 14.0))) + (0.006000000052154064178466796875 * sin((R.x - R.z) * 41.0));
    float param = R.y;
    float3 s = mix(v_84.f.skyHorizon.xyz, v_84.f.skyZenith.xyz, float3(saturate0(param))) * v_84.f.skyZenith.w;
    float param_1 = dot(R, v_84.f.sunDir.xyz);
    float g = saturate0(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (v_84.f.sunColor.xyz * ((0.100000001490116119384765625 * g) + (0.449999988079071044921875 * pow(g, 24.0))));
    return mix(s * 0.2199999988079071044921875, s, float3(smoothstep(h - 0.0500000007450580596923828125, h + 0.0500000007450580596923828125, R.y)));
}

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_84)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _549 = mix(v_84.f.groundColor.xyz, mix(v_84.f.skyHorizon.xyz, v_84.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_84.f.skyZenith.w;
    return _549;
}

fragment fs_lite_char_out fs_lite_char(fs_lite_char_in in [[stage_in]], constant NxFrameBlock& v_84 [[buffer(1)]], const device NxInstances& _653 [[buffer(2)]], const device NxMaterials& _665 [[buffer(3)]], const device NxLights& v_212 [[buffer(5)]], const device NxShadowViews& v_329 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_char_out out = {};
    uint mi = ((device uint*)&_653.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_665.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_665.materials[mi].flags)[1u];
    float4 xf = _665.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _665.materials[mi].baseColor;
    float4 mr = _665.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        float3 rgb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
    }
    float3 emissive = float3(0.0);
    float4 em = _665.materials[mi].emissive;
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
    float3 toEye = v_84.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    if (((flags & 8u) != 0u) && true)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _860 = nt;
        float2 _862 = _860.xy * mr.w;
        nt.x = _862.x;
        nt.y = _862.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    float3 nx = dfdx(N);
    float3 ny = dfdy(N);
    float turn = fast::min(0.300000011920928955078125 * (dot(nx, nx) + dot(ny, ny)), 0.300000011920928955078125);
    float r4 = rough * rough;
    r4 = (r4 * r4) + turn;
    rough = sqrt(sqrt(fast::min(r4, 1.0)));
    float alpha = 1.0;
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param = metallic;
    metallic = saturate0(param);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_1 = dot(N, V);
    float NoV = saturate0(param_1);
    float fr = 1.0 - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    uint dirs = min(v_84.f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -v_212.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0)
        {
            continue;
        }
        uint param_2 = i;
        float3 param_3 = Ng;
        float3 rad = v_212.lights[i].color.xyz * (NoL * sunShadow(param_2, param_3, v_84, in.vWorldPos, tSunMap, smp, v_212, in.vViewDepth, gl_FragCoord, v_329, tAtlas, cmp));
        lit += (rad * 0.3183098733425140380859375);
        float param_4 = -dot(V, L);
        spec += (rad * ((fr * saturate0(param_4)) * 0.3499999940395355224609375));
        if (rough < 0.800000011920928955078125)
        {
            float3 H = fast::normalize(V + L);
            float param_5 = dot(N, H);
            float NoH = saturate0(param_5);
            float param_6 = dot(V, H);
            float VoH = saturate0(param_6);
            float a = fast::max(rough * rough, 0.01200000010430812835693359375);
            float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0;
            spec += (((f0 + ((float3(1.0) - f0) * pow(1.0 - VoH, 5.0))) * fast::min((((a * a) / ((3.1415927410125732421875 * d) * d)) * 0.25) / mix(NoL * NoV, 1.0, 0.25 + (0.75 * rough)), 64.0)) * rad);
        }
    }
    uint n = ((device uint*)&_653.inst[in.vInstance].meta)[2u] & 255u;
    float3 before = lit;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (((device uint*)&_653.inst[in.vInstance].lights)[k >> uint(2)] >> ((k & 3u) * 8u)) & 255u;
        float3 d_1 = v_212.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_212.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_7 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_7);
        if (uint(((device float*)&v_212.lights[li].directionType)[3u]) == 2u)
        {
            float param_8 = dot((-d_1) * rsqrt(d2), v_212.lights[li].directionType.xyz);
            float param_9 = ((device float*)&v_212.lights[li].spot)[0u];
            float param_10 = ((device float*)&v_212.lights[li].spot)[1u];
            att *= spotAttenuation(param_8, param_9, param_10);
        }
        lit += (v_212.lights[li].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 q = lit - before;
    lit = before + (q / float3(1.0 + (0.89999997615814208984375 * fast::max(q.x, fast::max(q.y, q.z)))));
    float3 amb = mix(v_84.f.groundColor.xyz, v_84.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_84.f.skyZenith.w;
    float3 rim = ((amb * 0.3499999940395355224609375) + float3(v_84.f.aoParams.w * 1.5)) * (fr * (0.60000002384185791015625 + (0.4000000059604644775390625 * N.y)));
    float param_11 = 1.0 - (2.0 * lit.y);
    amb += float3((v_84.f.aoParams.w * (0.3499999940395355224609375 + (0.64999997615814208984375 * NoV))) * saturate0(param_11));
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    col += (rim * (float3(0.3499999940395355224609375) + (base.xyz * 0.64999997615814208984375)));
    if (rough >= 0.60000002384185791015625)
    {
        col += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _1337;
        if (false)
        {
            float3 param_12 = R;
            _1337 = glassSky(param_12, v_84);
        }
        else
        {
            float3 param_13 = R;
            _1337 = skyAt(param_13, v_84);
        }
        col += (_1337 * (f0 + (((float3(1.0) - f0) * fr) * (1.0 - rough))));
    }
    float dens = v_84.f.fogColor.w;
    float fd = dist - v_84.f.fogParams.z;
    if ((dens > 0.0) && (fd > 0.0))
    {
        float k_1 = fast::max(v_84.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_84.f.cameraPos.y - v_84.f.fogParams.y;
        float dh = k_1 * (in.vWorldPos.y - v_84.f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1408;
        if (abs(dh) > 0.001000000047497451305389404296875)
        {
            _1408 = (e0 * (1.0 - exp(-dh))) / dh;
        }
        else
        {
            _1408 = e0;
        }
        float fh = _1408;
        float amount = fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_84.f.fogParams.w);
        float param_14 = -dot(V, v_84.f.sunDir.xyz);
        float s = saturate0(param_14);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_84.f.fogColor.xyz + ((v_84.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col, alpha);
    return out;
}

