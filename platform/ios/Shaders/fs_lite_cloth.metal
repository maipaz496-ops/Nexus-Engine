// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CHAR NX_CLOTH. Do not edit.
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

struct fs_lite_cloth_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_cloth_in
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

fragment fs_lite_cloth_out fs_lite_cloth(fs_lite_cloth_in in [[stage_in]], constant NxFrameBlock& v_84 [[buffer(1)]], const device NxInstances& _653 [[buffer(2)]], const device NxMaterials& _665 [[buffer(3)]], const device NxLights& v_212 [[buffer(5)]], const device NxShadowViews& v_329 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_cloth_out out = {};
    uint mi = ((device uint*)&_653.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_665.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_665.materials[mi].flags)[1u];
    uint2 flagsZW = _665.materials[mi].flags.zw;
    float4 xf = _665.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _665.materials[mi].baseColor;
    float4 mr = _665.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    float open1 = 1.0;
    if ((flags & 129u) != 0u)
    {
        float3 rgb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
        open1 = mix(1.0, rgb.x, ((device float*)&_665.materials[mi].aoClip)[0u]);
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
        float3 _875 = nt;
        float2 _877 = _875.xy * mr.w;
        nt.x = _877.x;
        nt.y = _877.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    float3 nx = dfdx(N);
    float3 ny = dfdy(N);
    float turn = fast::min(0.300000011920928955078125 * (dot(nx, nx) + dot(ny, ny)), 0.300000011920928955078125);
    float r4 = rough * rough;
    r4 = (r4 * r4) + turn;
    rough = sqrt(sqrt(fast::min(r4, 1.0)));
    float kDetail = ((device float*)&_665.materials[mi].aoClip)[2u];
    float kSheen = ((device float*)&_665.materials[mi].aoClip)[3u];
    float kAniso = as_type<float>(flagsZW.x);
    float grain = 1.0;
    float3 Tg = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
    if ((kDetail > 0.0) && (dist < 4.0))
    {
        float3 nd = (tEmissive.sample(smp, (in.vUV * (as_type<float>(flagsZW.y) * 256.0))).xyz * 2.0) - float3(1.0);
        float param = 1.60000002384185791015625 - (dist * 0.4000000059604644775390625);
        float3 _1000 = nd;
        float2 _1002 = _1000.xy * (kDetail * saturate0(param));
        nd.x = _1002.x;
        nd.y = _1002.y;
        float param_1 = dot(nd.xy, nd.xy);
        grain = 1.0 - (saturate0(param_1) * 0.5);
        N = fast::normalize((N + (Tg * nd.x)) - (cross(N, Tg) * (in.vTangent.w * nd.y)));
    }
    float alpha = 1.0;
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param_2 = metallic;
    metallic = saturate0(param_2);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_3 = dot(N, V);
    float NoV = saturate0(param_3);
    float fr = 1.0 - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    float3 across = float3(N.z, 0.0, -N.x) * rsqrt(fast::max((N.x * N.x) + (N.z * N.z), 0.00999999977648258209228515625));
    float edge = (kSheen * (1.0 - NoV)) * (1.0 - NoV);
    float param_4 = (kSheen * 2.0) - 1.2000000476837158203125;
    diffuse *= (1.0 - (((saturate0(param_4) * 0.75) * NoV) * NoV));
    uint dirs = min(v_84.f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -v_212.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        if (NoL <= (-0.25))
        {
            continue;
        }
        float param_5 = (NoL + 0.25) * 0.800000011920928955078125;
        float wrap = saturate0(param_5);
        uint param_6 = i;
        float3 param_7 = Ng;
        float sh = sunShadow(param_6, param_7, v_84, in.vWorldPos, tSunMap, smp, v_212, in.vViewDepth, gl_FragCoord, v_329, tAtlas, cmp);
        float3 rad = v_212.lights[i].color.xyz * sh;
        float param_8 = NoL;
        lit += (rad * ((mix(saturate0(param_8), wrap, 0.300000011920928955078125 + (0.5 * kSheen)) * grain) * 0.3183098733425140380859375));
        if (NoL <= 0.0)
        {
            continue;
        }
        rad *= NoL;
        spec += (rad * (((float3(0.100000001490116119384765625) + (base.xyz * 0.550000011920928955078125)) * edge) * 0.699999988079071044921875));
        float3 H = fast::normalize(V + L);
        float param_9 = dot(N, H);
        float NoH = saturate0(param_9);
        float param_10 = dot(V, H);
        float VoH = saturate0(param_10);
        float q = 1.0 - VoH;
        float q2 = q * q;
        float3 Fr = f0 + ((float3(1.0) - f0) * ((q2 * q2) * q));
        if (rough < 0.800000011920928955078125)
        {
            float a = fast::max(rough * rough, 0.01200000010430812835693359375);
            float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0;
            spec += (((Fr * fast::min((((a * a) / ((3.1415927410125732421875 * d) * d)) * 0.25) / mix(NoL * NoV, 1.0, 0.25 + (0.75 * rough)), 64.0)) * rad) * (1.0 - (0.60000002384185791015625 * kAniso)));
        }
        if (kAniso > 0.0)
        {
            float t = dot(across, H);
            float param_11 = 1.0 - ((t * t) * 1.60000002384185791015625);
            float s = saturate0(param_11);
            s *= s;
            s *= s;
            s *= s;
            s *= s;
            float param_12 = 1.0 - ((0.300000011920928955078125 * (1.0 - NoH)) * 8.0);
            float b = saturate0(param_12);
            spec += ((rad * ((kAniso * s) * (0.25 + (0.75 * b)))) * (float3(0.0350000001490116119384765625) + (base.xyz * 0.300000011920928955078125)));
        }
    }
    uint n = ((device uint*)&_653.inst[in.vInstance].meta)[2u] & 255u;
    float3 before = lit;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (((device uint*)&_653.inst[in.vInstance].lights)[k >> uint(2)] >> ((k & 3u) * 8u)) & 255u;
        float3 d_2 = v_212.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_2, d_2);
        float rg = ((device float*)&v_212.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_18 = dot(N, d_2) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_18);
        if (uint(((device float*)&v_212.lights[li].directionType)[3u]) == 2u)
        {
            float param_19 = dot((-d_2) * rsqrt(d2), v_212.lights[li].directionType.xyz);
            float param_20 = ((device float*)&v_212.lights[li].spot)[0u];
            float param_21 = ((device float*)&v_212.lights[li].spot)[1u];
            att *= spotAttenuation(param_19, param_20, param_21);
        }
        lit += (v_212.lights[li].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 q_1 = lit - before;
    lit = before + (q_1 / float3(1.0 + (0.89999997615814208984375 * fast::max(q_1.x, fast::max(q_1.y, q_1.z)))));
    float3 amb = mix(v_84.f.groundColor.xyz, v_84.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_84.f.skyZenith.w;
    float3 rim = ((amb * 0.3499999940395355224609375) + float3(v_84.f.aoParams.w * 1.5)) * (fr * (0.60000002384185791015625 + (0.4000000059604644775390625 * N.y)));
    if (dirs > 0u)
    {
        float param_22 = 0.3499999940395355224609375 - dot(v_212.lights[0].directionType.xyz, N);
        float param_23 = dot(V, v_212.lights[0].directionType.xyz) + 0.60000002384185791015625;
        rim += (v_212.lights[0].color.xyz * (((fr * saturate0(param_22)) * (0.3499999940395355224609375 + (0.64999997615814208984375 * saturate0(param_23)))) * 0.085000000894069671630859375));
    }
    float param_24 = 1.0 - (2.0 * lit.y);
    amb += float3((v_84.f.aoParams.w * (0.3499999940395355224609375 + (0.64999997615814208984375 * NoV))) * saturate0(param_24));
    amb *= mix(float3(0.800000011920928955078125, 0.86000001430511474609375, 0.959999978542327880859375) * open1, float3(1.0), float3(open1));
    lit *= (0.449999988079071044921875 + (0.550000011920928955078125 * open1));
    spec += (amb * ((float3(0.119999997317790985107421875) + (base.xyz * 0.75)) * edge));
    if (kAniso > 0.0)
    {
        float t_1 = dot(across, V);
        float param_25 = 1.0 - (t_1 * t_1);
        float s_1 = saturate0(param_25);
        s_1 *= s_1;
        spec += ((amb * (((kAniso * s_1) * s_1) * 0.2199999988079071044921875)) * (float3(0.100000001490116119384765625) + base.xyz));
    }
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    col += (rim * (float3(0.3499999940395355224609375) + (base.xyz * 0.64999997615814208984375)));
    if (rough >= 0.60000002384185791015625)
    {
        col += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _1781;
        if (false)
        {
            float3 param_26 = R;
            _1781 = glassSky(param_26, v_84);
        }
        else
        {
            float3 param_27 = R;
            _1781 = skyAt(param_27, v_84);
        }
        col += (_1781 * (f0 + (((float3(1.0) - f0) * fr) * (1.0 - rough))));
    }
    float dens = v_84.f.fogColor.w;
    float fd = dist - v_84.f.fogParams.z;
    if ((dens > 0.0) && (fd > 0.0))
    {
        float k_1 = fast::max(v_84.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_84.f.cameraPos.y - v_84.f.fogParams.y;
        float dh = k_1 * (in.vWorldPos.y - v_84.f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1852;
        if (abs(dh) > 0.001000000047497451305389404296875)
        {
            _1852 = (e0 * (1.0 - exp(-dh))) / dh;
        }
        else
        {
            _1852 = e0;
        }
        float fh = _1852;
        float amount = fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_84.f.fogParams.w);
        float param_28 = -dot(V, v_84.f.sunDir.xyz);
        float s_2 = saturate0(param_28);
        s_2 *= s_2;
        s_2 *= s_2;
        s_2 *= s_2;
        col = mix(col, (v_84.f.fogColor.xyz + ((v_84.f.sunColor.xyz * s_2) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col, alpha);
    return out;
}

