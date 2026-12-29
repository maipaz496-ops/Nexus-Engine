// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CHAR NX_SKIN. Do not edit.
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

struct fs_lite_skin_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_skin_in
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
float sunFar(thread const float3& N, constant NxFrameBlock& v_91, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_91.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_91.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_91.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _168 = m;
    float3 _170 = _168.xyz * 40.0;
    m.x = _170.x;
    m.y = _170.y;
    m.z = _170.z;
    float _209 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _209;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_91, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_219, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_336, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_219.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_219.lights[li].shadow)[2u]);
    float _235;
    if (li == 0u)
    {
        float3 param = N;
        _235 = sunFar(param, v_91, vWorldPos, tSunMap, smp);
    }
    else
    {
        _235 = 1.0;
    }
    float wide = _235;
    bool _247 = (first < 0) || (count == 0u);
    bool _256;
    if (!_247)
    {
        _256 = v_91.f.counts.z == 0u;
    }
    else
    {
        _256 = _247;
    }
    if (_256)
    {
        return wide;
    }
    float param_1 = (v_91.f.shadowParams.w - vViewDepth) / (v_91.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _299 = count > 1u;
    bool _307;
    if (_299)
    {
        _307 = zd > v_91.f.cascadeSplits.x;
    }
    else
    {
        _307 = _299;
    }
    if (_307)
    {
        vi++;
    }
    bool _314 = count > 2u;
    bool _321;
    if (_314)
    {
        _321 = zd > v_91.f.cascadeSplits.y;
    }
    else
    {
        _321 = _314;
    }
    if (_321)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_219.lights[li].shadow)[0u] * ((device float*)&v_336.views[vi].params)[0u]) * 2.400000095367431640625));
    float4 c = v_336.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _370 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _377;
    if (!_370)
    {
        _377 = c.z > 1.0;
    }
    else
    {
        _377 = _370;
    }
    if (_377)
    {
        return wide;
    }
    float4 r = v_336.views[vi].atlasRect;
    float t = v_91.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_91.f.aoParams.y > 0.75)
    {
        float3 _434 = float3(uv, c.z);
        float _445 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _434.xy, _434.z), fade * ((device float*)&v_219.lights[li].spot)[3u]));
        return _445;
    }
    float s = 0.0;
    float3 _462 = float3(uv + (float2(-1.10000002384185791015625) * t), c.z);
    s += tAtlas.sample_compare(cmp, _462.xy, _462.z);
    float3 _479 = float3(uv + (float2(1.10000002384185791015625, -1.10000002384185791015625) * t), c.z);
    s += tAtlas.sample_compare(cmp, _479.xy, _479.z);
    float3 _496 = float3(uv + (float2(-1.10000002384185791015625, 1.10000002384185791015625) * t), c.z);
    s += tAtlas.sample_compare(cmp, _496.xy, _496.z);
    float3 _513 = float3(uv + (float2(1.10000002384185791015625) * t), c.z);
    s += tAtlas.sample_compare(cmp, _513.xy, _513.z);
    float _527 = mix(wide, s * 0.25, fade * ((device float*)&v_219.lights[li].spot)[3u]);
    return _527;
}

static inline __attribute__((always_inline))
float3 saturate0(thread const float3& x)
{
    return fast::clamp(x, float3(0.0), float3(1.0));
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_91)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _560 = mix(v_91.f.groundColor.xyz, mix(v_91.f.skyHorizon.xyz, v_91.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_91.f.skyZenith.w;
    return _560;
}

static inline __attribute__((always_inline))
float3 glassSky(thread const float3& R, constant NxFrameBlock& v_91)
{
    float h = ((0.0900000035762786865234375 + (0.017999999225139617919921875 * sin((R.x * 9.0) + 1.2999999523162841796875))) + (0.01200000010430812835693359375 * sin(R.z * 14.0))) + (0.006000000052154064178466796875 * sin((R.x - R.z) * 41.0));
    float param = R.y;
    float3 s = mix(v_91.f.skyHorizon.xyz, v_91.f.skyZenith.xyz, float3(saturate0(param))) * v_91.f.skyZenith.w;
    float param_1 = dot(R, v_91.f.sunDir.xyz);
    float g = saturate0(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (v_91.f.sunColor.xyz * ((0.100000001490116119384765625 * g) + (0.449999988079071044921875 * pow(g, 24.0))));
    return mix(s * 0.2199999988079071044921875, s, float3(smoothstep(h - 0.0500000007450580596923828125, h + 0.0500000007450580596923828125, R.y)));
}

fragment fs_lite_skin_out fs_lite_skin(fs_lite_skin_in in [[stage_in]], constant NxFrameBlock& v_91 [[buffer(1)]], const device NxInstances& _664 [[buffer(2)]], const device NxMaterials& _676 [[buffer(3)]], const device NxLights& v_219 [[buffer(5)]], const device NxShadowViews& v_336 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_skin_out out = {};
    uint mi = ((device uint*)&_664.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_676.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_676.materials[mi].flags)[1u];
    uint2 flagsZW = _676.materials[mi].flags.zw;
    float4 xf = _676.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _676.materials[mi].baseColor;
    float4 mr = _676.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    float thin = 0.0;
    float shut = 0.0;
    if ((flags & 129u) != 0u)
    {
        float3 rgb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
        rough *= rgb.y;
        shut = rgb.z * ((device float*)&_676.materials[mi].aoClip)[0u];
        metallic = 0.0;
        thin = (1.0 - rgb.x) * as_type<float>(flagsZW.x);
    }
    float3 emissive = float3(0.0);
    float4 em = _676.materials[mi].emissive;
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
    float3 toEye = v_91.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    if (((flags & 8u) != 0u) && true)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _889 = nt;
        float2 _891 = _889.xy * mr.w;
        nt.x = _891.x;
        nt.y = _891.y;
        float2 _906 = select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u));
        float2 _907;
        _907.x = tNormal.calculate_clamped_lod(smp, _906);
        _907.y = tNormal.calculate_unclamped_lod(smp, _906);
        float param = (_907.x * 0.4000000059604644775390625) - 0.20000000298023223876953125;
        float3 _917 = nt;
        float2 _919 = _917.xy * (1.0 - (0.75 * saturate0(param)));
        nt.x = _919.x;
        nt.y = _919.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    float3 nx = dfdx(N);
    float3 ny = dfdy(N);
    float turn = fast::min(0.300000011920928955078125 * (dot(nx, nx) + dot(ny, ny)), 0.300000011920928955078125);
    float r4 = rough * rough;
    r4 = (r4 * r4) + turn;
    rough = sqrt(sqrt(fast::min(r4, 1.0)));
    float kDetail = ((device float*)&_676.materials[mi].aoClip)[2u];
    float kSheen = ((device float*)&_676.materials[mi].aoClip)[3u];
    float kAniso = as_type<float>(flagsZW.x);
    float grain = 1.0;
    float3 Tg = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
    if ((kDetail > 0.0) && (dist < 4.0))
    {
        float3 nd = (tEmissive.sample(smp, (in.vUV * (as_type<float>(flagsZW.y) * 256.0))).xyz * 2.0) - float3(1.0);
        float param_1 = 1.60000002384185791015625 - (dist * 0.4000000059604644775390625);
        float3 _1041 = nd;
        float2 _1043 = _1041.xy * (kDetail * saturate0(param_1));
        nd.x = _1043.x;
        nd.y = _1043.y;
        float param_2 = dot(nd.xy, nd.xy);
        grain = 1.0 - (saturate0(param_2) * 0.5);
        N = fast::normalize((N + (Tg * nd.x)) - (cross(N, Tg) * (in.vTangent.w * nd.y)));
    }
    float alpha = 1.0;
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param_3 = metallic;
    metallic = saturate0(param_3);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_4 = dot(N, V);
    float NoV = saturate0(param_4);
    float fr = 1.0 - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    float param_5 = 1.4500000476837158203125 - (1.75 * rough);
    float param_6 = 1.0 - (3.0 * turn);
    float oil = ((kSheen * saturate0(param_5)) * (1.0 - (0.60000002384185791015625 * smoothstep(1.5, 4.5, dist)))) * saturate0(param_6);
    uint dirs = min(v_91.f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -v_219.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        bool _1163 = thin > 0.0199999995529651641845703125;
        bool _1170;
        if (_1163)
        {
            _1170 = dot(Ng, L) < 0.100000001490116119384765625;
        }
        else
        {
            _1170 = _1163;
        }
        if (_1170)
        {
            float param_7 = 0.3499999940395355224609375 - dot(V, L);
            uint param_8 = i;
            float3 param_9 = L * 7.0;
            float through = (saturate0(param_7) * thin) * sunShadow(param_8, param_9, v_91, in.vWorldPos, tSunMap, smp, v_219, in.vViewDepth, gl_FragCoord, v_336, tAtlas, cmp);
            lit += ((v_219.lights[i].color.xyz * float3(0.949999988079071044921875, 0.1599999964237213134765625, 0.0599999986588954925537109375)) * (through * 0.550000011920928955078125));
        }
        if (NoL <= (-0.3400000035762786865234375))
        {
            continue;
        }
        uint param_10 = i;
        float3 param_11 = Ng;
        float sh = sunShadow(param_10, param_11, v_91, in.vWorldPos, tSunMap, smp, v_219, in.vViewDepth, gl_FragCoord, v_336, tAtlas, cmp) * smoothstep(-0.119999997317790985107421875, 0.300000011920928955078125, dot(Ng, L));
        float3 param_12 = (float3(NoL) + float3(0.23999999463558197021484375, 0.100000001490116119384765625, 0.0599999986588954925537109375)) / float3(1.2400000095367431640625, 1.10000002384185791015625, 1.059999942779541015625);
        lit += ((((v_219.lights[i].color.xyz * saturate0(param_12)) * float3(mix(sh, sqrt(sh), 0.5), sh, sh)) * (1.0 - (0.449999988079071044921875 * shut))) * 0.3183098733425140380859375);
        if (NoL <= 0.0)
        {
            continue;
        }
        float3 rad = v_219.lights[i].color.xyz * (NoL * sh);
        float param_13 = -dot(V, L);
        spec += (rad * ((fr * saturate0(param_13)) * 0.3499999940395355224609375));
        float3 H = fast::normalize(V + L);
        float param_14 = dot(N, H);
        float NoH = saturate0(param_14);
        float param_15 = dot(V, H);
        float VoH = saturate0(param_15);
        float a = fast::max(rough * rough, 0.01200000010430812835693359375);
        float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0;
        float q = 1.0 - VoH;
        float q2 = q * q;
        spec += (((f0 + ((float3(1.0) - f0) * ((q2 * q2) * q))) * fast::min((((a * a) / ((3.1415927410125732421875 * d) * d)) * 0.25) / mix(NoL * NoV, 1.0, 0.25 + (0.75 * rough)), 64.0)) * rad);
        if (oil > 0.0)
        {
            a = (0.054999999701976776123046875 + ((0.1599999964237213134765625 * rough) * rough)) + turn;
            d = ((((NoH * a) * a) - NoH) * NoH) + 1.0;
            spec += (rad * (((oil * 0.0350000001490116119384765625) * grain) * fast::min((a * a) / ((3.1415927410125732421875 * d) * d), 12.0)));
        }
    }
    uint n = ((device uint*)&_664.inst[in.vInstance].meta)[2u] & 255u;
    float3 before = lit;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (((device uint*)&_664.inst[in.vInstance].lights)[k >> uint(2)] >> ((k & 3u) * 8u)) & 255u;
        float3 d_2 = v_219.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_2, d_2);
        float rg = ((device float*)&v_219.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_21 = 0.20000000298023223876953125 + ((0.800000011920928955078125 * dot(N, d_2)) * rsqrt(d2));
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_21);
        if (uint(((device float*)&v_219.lights[li].directionType)[3u]) == 2u)
        {
            float param_22 = dot((-d_2) * rsqrt(d2), v_219.lights[li].directionType.xyz);
            float param_23 = ((device float*)&v_219.lights[li].spot)[0u];
            float param_24 = ((device float*)&v_219.lights[li].spot)[1u];
            att *= spotAttenuation(param_22, param_23, param_24);
        }
        lit += (v_219.lights[li].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 q_1 = lit - before;
    lit = before + (q_1 / float3(1.0 + (0.89999997615814208984375 * fast::max(q_1.x, fast::max(q_1.y, q_1.z)))));
    float3 amb = mix(v_91.f.groundColor.xyz, v_91.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_91.f.skyZenith.w;
    float3 open_ = float3(1.0) - (float3(0.519999980926513671875, 0.699999988079071044921875, 0.7599999904632568359375) * shut);
    amb *= (open_ * float3(1.14999997615814208984375, 1.0499999523162841796875, 1.0499999523162841796875));
    lit *= float3(0.839999973773956298828125, 0.920000016689300537109375, 1.0499999523162841796875);
    float fz = 1.0 - NoV;
    amb += (amb * (((fz * fz) * 0.2199999988079071044921875) * step(0.001000000047497451305389404296875, kSheen)));
    float3 rim = ((amb * 0.3499999940395355224609375) + float3(v_91.f.aoParams.w * 1.5)) * (fr * (0.60000002384185791015625 + (0.4000000059604644775390625 * N.y)));
    if (dirs > 0u)
    {
        float param_25 = 0.3499999940395355224609375 - dot(v_219.lights[0].directionType.xyz, N);
        float param_26 = dot(V, v_219.lights[0].directionType.xyz) + 0.60000002384185791015625;
        rim += (v_219.lights[0].color.xyz * (((fr * saturate0(param_25)) * (0.3499999940395355224609375 + (0.64999997615814208984375 * saturate0(param_26)))) * 0.085000000894069671630859375));
    }
    float param_27 = 1.0 - (2.0 * lit.y);
    amb += float3(((v_91.f.aoParams.w * (0.3499999940395355224609375 + (0.64999997615814208984375 * NoV))) * saturate0(param_27)) * (1.0 - (0.60000002384185791015625 * shut)));
    spec *= (1.0 - ((0.89999997615814208984375 * shut) * shut));
    float3 R = reflect(-V, N);
    float3 param_28 = R;
    spec += ((skyAt(param_28, v_91) * (1.0 - shut)) * ((oil * grain) * (0.0350000001490116119384765625 + (0.3499999940395355224609375 * fr))));
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    col += (rim * (float3(0.3499999940395355224609375) + (base.xyz * 0.64999997615814208984375)));
    if (rough >= 0.60000002384185791015625)
    {
        col += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R_1 = reflect(-V, N);
        float3 _1843;
        if (false)
        {
            float3 param_29 = R_1;
            _1843 = glassSky(param_29, v_91);
        }
        else
        {
            float3 param_30 = R_1;
            _1843 = skyAt(param_30, v_91);
        }
        col += (_1843 * (f0 + (((float3(1.0) - f0) * fr) * (1.0 - rough))));
    }
    float dens = v_91.f.fogColor.w;
    float fd = dist - v_91.f.fogParams.z;
    if ((dens > 0.0) && (fd > 0.0))
    {
        float k_1 = fast::max(v_91.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_91.f.cameraPos.y - v_91.f.fogParams.y;
        float dh = k_1 * (in.vWorldPos.y - v_91.f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1913;
        if (abs(dh) > 0.001000000047497451305389404296875)
        {
            _1913 = (e0 * (1.0 - exp(-dh))) / dh;
        }
        else
        {
            _1913 = e0;
        }
        float fh = _1913;
        float amount = fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_91.f.fogParams.w);
        float param_31 = -dot(V, v_91.f.sunDir.xyz);
        float s = saturate0(param_31);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_91.f.fogColor.xyz + ((v_91.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col, alpha);
    return out;
}

