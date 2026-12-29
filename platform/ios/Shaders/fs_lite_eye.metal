// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CHAR NX_EYE. Do not edit.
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

struct fs_lite_eye_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_eye_in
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
float sunFar(thread const float3& N, constant NxFrameBlock& v_81, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_81.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_81.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_81.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _158 = m;
    float3 _160 = _158.xyz * 40.0;
    m.x = _160.x;
    m.y = _160.y;
    m.z = _160.z;
    float _199 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _199;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_81, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_209, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_326, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_209.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_209.lights[li].shadow)[2u]);
    float _225;
    if (li == 0u)
    {
        float3 param = N;
        _225 = sunFar(param, v_81, vWorldPos, tSunMap, smp);
    }
    else
    {
        _225 = 1.0;
    }
    float wide = _225;
    bool _237 = (first < 0) || (count == 0u);
    bool _246;
    if (!_237)
    {
        _246 = v_81.f.counts.z == 0u;
    }
    else
    {
        _246 = _237;
    }
    if (_246)
    {
        return wide;
    }
    float param_1 = (v_81.f.shadowParams.w - vViewDepth) / (v_81.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _289 = count > 1u;
    bool _297;
    if (_289)
    {
        _297 = zd > v_81.f.cascadeSplits.x;
    }
    else
    {
        _297 = _289;
    }
    if (_297)
    {
        vi++;
    }
    bool _304 = count > 2u;
    bool _311;
    if (_304)
    {
        _311 = zd > v_81.f.cascadeSplits.y;
    }
    else
    {
        _311 = _304;
    }
    if (_311)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_209.lights[li].shadow)[0u] * ((device float*)&v_326.views[vi].params)[0u]) * 1.0));
    float4 c = v_326.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _359 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _366;
    if (!_359)
    {
        _366 = c.z > 1.0;
    }
    else
    {
        _366 = _359;
    }
    if (_366)
    {
        return wide;
    }
    float4 r = v_326.views[vi].atlasRect;
    float t = v_81.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_81.f.aoParams.y > 0.75)
    {
        float3 _423 = float3(uv, c.z);
        float _434 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _423.xy, _423.z), fade * ((device float*)&v_209.lights[li].spot)[3u]));
        return _434;
    }
    float s = 0.0;
    float3 _450 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _450.xy, _450.z);
    float3 _466 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _466.xy, _466.z);
    float3 _483 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _483.xy, _483.z);
    float3 _499 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _499.xy, _499.z);
    float _513 = mix(wide, s * 0.25, fade * ((device float*)&v_209.lights[li].spot)[3u]);
    return _513;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_81)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _546 = mix(v_81.f.groundColor.xyz, mix(v_81.f.skyHorizon.xyz, v_81.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_81.f.skyZenith.w;
    return _546;
}

fragment fs_lite_eye_out fs_lite_eye(fs_lite_eye_in in [[stage_in]], constant NxFrameBlock& v_81 [[buffer(1)]], const device NxInstances& _555 [[buffer(2)]], const device NxMaterials& _567 [[buffer(3)]], const device NxLights& v_209 [[buffer(5)]], const device NxShadowViews& v_326 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_eye_out out = {};
    uint mi = ((device uint*)&_555.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_567.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_567.materials[mi].flags)[1u];
    uint2 flagsZW = _567.materials[mi].flags.zw;
    float4 xf = _567.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _567.materials[mi].baseColor;
    float4 mr = _567.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    float3 emissive = float3(0.0);
    float4 em = _567.materials[mi].emissive;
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
    float3 toEye = v_81.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    if (((flags & 8u) != 0u) && true)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _741 = nt;
        float2 _743 = _741.xy * mr.w;
        nt.x = _743.x;
        nt.y = _743.y;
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
    float kDepth = ((device float*)&_567.materials[mi].aoClip)[2u];
    float kWet = ((device float*)&_567.materials[mi].aoClip)[3u];
    float kPupil = as_type<float>(flagsZW.x);
    float kLid = as_type<float>(flagsZW.y);
    float2 q = uv0 - float2(0.5);
    float r2 = dot(q, q) / 0.041616000235080718994140625;
    float param = 1.0 - r2;
    float flat_ = saturate0(param);
    float3 T_1 = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
    float3 B = cross(N, T_1) * in.vTangent.w;
    float3 amb = mix(v_81.f.groundColor.xyz, v_81.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_81.f.skyZenith.w;
    float around = dot(amb, float3(0.300000011920928955078125, 0.5, 0.20000000298023223876953125));
    float seen = around * 3.0;
    float iris = smoothstep(1.059999942779541015625, 0.939999997615814208984375, r2);
    float bulge = 1.14999997615814208984375 * smoothstep(1.35000002384185791015625, 0.75, r2);
    float3 Nc = fast::normalize(N + (((T_1 * q.x) + (B * q.y)) * bulge));
    float3 R = reflect(-V, Nc);
    float param_1 = dot(Nc, V);
    float NoV = saturate0(param_1);
    float rough2 = mix(0.04500000178813934326171875, 0.01200000010430812835693359375, kWet);
    float lid = 1.0 - (kLid * (1.14999997615814208984375 * smoothstep(0.119999997317790985107421875, -0.12999999523162841796875, q.y)));
    float corner = 1.0 - ((0.449999988079071044921875 * kLid) * smoothstep(0.23999999463558197021484375, 0.4199999868869781494140625, abs(q.x)));
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    float2 slope = q * 7.352941036224365234375;
    for (uint i = 0u; i < min(v_81.f.counts.x, 2u); i++)
    {
        float3 L = -v_209.lights[i].directionType.xyz;
        float3 c = v_209.lights[i].color.xyz;
        float NoL = dot(N, L);
        float sh = 0.0;
        if (NoL > (-0.300000011920928955078125))
        {
            uint param_2 = i;
            float3 param_3 = Ng;
            uint param_4 = i;
            float3 param_5 = Ng + (T_1 * 3.0);
            uint param_6 = i;
            float3 param_7 = Ng - (T_1 * 3.0);
            sh = (0.4000000059604644775390625 * sunShadow(param_2, param_3, v_81, in.vWorldPos, tSunMap, smp, v_209, in.vViewDepth, gl_FragCoord, v_326, tAtlas, cmp)) + (0.300000011920928955078125 * (sunShadow(param_4, param_5, v_81, in.vWorldPos, tSunMap, smp, v_209, in.vViewDepth, gl_FragCoord, v_326, tAtlas, cmp) + sunShadow(param_6, param_7, v_81, in.vWorldPos, tSunMap, smp, v_209, in.vViewDepth, gl_FragCoord, v_326, tAtlas, cmp)));
            sh = mix(sh, 0.180000007152557373046875 + (0.63999998569488525390625 * sh), iris);
        }
        seen += (dot(c, float3(0.100000001490116119384765625, 0.1599999964237213134765625, 0.0599999986588954925537109375)) * (0.3499999940395355224609375 + (0.64999997615814208984375 * sh)));
        float param_8 = ((0.75 * NoL) + 0.25) - (0.550000011920928955078125 * dot(slope, float2(dot(L, T_1), dot(L, B))));
        float side = saturate0(param_8);
        float param_9 = (NoL + 0.300000011920928955078125) / 1.2999999523162841796875;
        lit += ((c * (mix(saturate0(param_9), side, iris) * 0.3183098733425140380859375)) * float3(sqrt(sh), sh, sh));
        float3 H = fast::normalize(V + L);
        float param_10 = dot(Nc, H);
        float NoH = saturate0(param_10);
        float d = ((((NoH * rough2) * rough2) - NoH) * NoH) + 1.0;
        float param_11 = dot(Nc, L) * 4.0;
        spec += (c * (((saturate0(param_11) * sh) * (0.0199999995529651641845703125 + (0.02999999932944774627685546875 * kWet))) * fast::min(((rough2 * rough2) / ((3.1415927410125732421875 * d) * d)) * 0.25, 90.0)));
    }
    uint n = ((device uint*)&_555.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (((device uint*)&_555.inst[in.vInstance].lights)[k >> uint(2)] >> ((k & 3u) * 8u)) & 255u;
        float3 d_1 = v_209.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_209.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        d_1 *= rsqrt(d2);
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float att = (w * w) / (d2 + 1.0);
        if (uint(((device float*)&v_209.lights[li].directionType)[3u]) == 2u)
        {
            float param_12 = dot(-d_1, v_209.lights[li].directionType.xyz);
            float param_13 = ((device float*)&v_209.lights[li].spot)[0u];
            float param_14 = ((device float*)&v_209.lights[li].spot)[1u];
            att *= spotAttenuation(param_12, param_13, param_14);
        }
        float3 c_1 = v_209.lights[li].color.xyz * att;
        seen += dot(c_1, float3(0.100000001490116119384765625, 0.1599999964237213134765625, 0.0599999986588954925537109375));
        float param_15 = dot(N, d_1) - ((0.4000000059604644775390625 * iris) * dot(slope, float2(dot(d_1, T_1), dot(d_1, B))));
        lit += (c_1 * ((0.20000000298023223876953125 + (0.800000011920928955078125 * saturate0(param_15))) * 0.3183098733425140380859375));
        float a = fast::max(dot(R, d_1), 0.0);
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        spec += (v_209.lights[li].color.xyz * ((((((w * w) / ((d2 * 0.1500000059604644775390625) + 1.0)) * a) * a) * 0.0500000007450580596923828125) * (0.4000000059604644775390625 + (0.60000002384185791015625 * kWet))));
    }
    float param_16 = 1.0 - (2.0 * lit.y);
    float3 fill = amb + float3((v_81.f.aoParams.w * (0.3499999940395355224609375 + (0.64999997615814208984375 * NoV))) * saturate0(param_16));
    float3 Vt = float3(dot(V, T_1), dot(V, B), fast::max(dot(V, N), 0.25));
    float2 p = q - (Vt.xy * (((kDepth * 0.07500000298023223876953125) * flat_) / Vt.z));
    float pr = length(p) / 0.203999996185302734375;
    float open_ = mix(0.60000002384185791015625, 0.3400000035762786865234375, seen / (seen + 0.550000011920928955078125)) * (0.4000000059604644775390625 + (1.2000000476837158203125 * kPupil));
    if (pr < 1.0)
    {
        float _1379;
        if (pr < open_)
        {
            _1379 = (pr / open_) * 0.37999999523162841796875;
        }
        else
        {
            _1379 = 0.37999999523162841796875 + (((pr - open_) / (1.0 - open_)) * 0.62000000476837158203125);
        }
        float t = _1379;
        p *= (t / fast::max(pr, 0.001000000047497451305389404296875));
    }
    float3 eye = tBase.sample(smp, (p + float2(0.5))).xyz * _567.materials[mi].baseColor.xyz;
    eye *= (1.0 - (((0.62000000476837158203125 * iris) * kDepth) * smoothstep(0.5, 1.0, r2)));
    float strong = dot(lit, float3(0.300000011920928955078125, 0.5, 0.20000000298023223876953125));
    lit /= float3(1.0 + ((0.75 * iris) * strong));
    float3 col = (eye * ((lit * mix(1.0, 1.25, iris)) + fill)) * (lid * corner);
    float fr = 1.0 - NoV;
    fr *= fr;
    fr *= fr;
    float F = (0.02999999932944774627685546875 + (0.02999999932944774627685546875 * kWet)) + (0.800000011920928955078125 * fr);
    float3 H_1 = fast::normalize(((V * 2.0) + float3(0.0, 0.62000000476837158203125, 0.0)) + (cross(float3(0.0, 1.0, 0.0), V) * 0.4000000059604644775390625));
    float2 at = fast::clamp(q + (float2(dot(H_1 - Nc, T_1), dot(H_1 - Nc, B)) * 0.319999992847442626953125), float2(-0.085000000894069671630859375, -0.104999996721744537353515625), float2(0.085000000894069671630859375, -0.064999997615814208984375));
    float window = smoothstep(0.0309999994933605194091796875, 0.02500000037252902984619140625, length((q - at) * float2(1.0, 0.819999992847442626953125)));
    float3 param_17 = R;
    col += ((((skyAt(param_17, v_81) * (F * 1.60000002384185791015625)) + ((fast::max(amb, float3(0.100000001490116119384765625)) + float3(v_81.f.aoParams.w)) * ((window * 4.19999980926513671875) * kWet))) * mix(1.0, lid, 0.4000000059604644775390625)) + (spec * mix(1.0, lid, 0.5)));
    float tear = ((q.y - 0.18600000441074371337890625) + ((0.550000011920928955078125 * q.x) * q.x)) * 70.0;
    col += (((amb * 0.550000011920928955078125) + (lit * 0.5)) * ((kWet * 0.5) * exp((-tear) * tear)));
    float dens = v_81.f.fogColor.w;
    float fd = dist - v_81.f.fogParams.z;
    if ((dens > 0.0) && (fd > 0.0))
    {
        float k_1 = fast::max(v_81.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_81.f.cameraPos.y - v_81.f.fogParams.y;
        float dh = k_1 * (in.vWorldPos.y - v_81.f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1621;
        if (abs(dh) > 0.001000000047497451305389404296875)
        {
            _1621 = (e0 * (1.0 - exp(-dh))) / dh;
        }
        else
        {
            _1621 = e0;
        }
        float fh = _1621;
        float amount = fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_81.f.fogParams.w);
        float param_18 = -dot(V, v_81.f.sunDir.xyz);
        float s = saturate0(param_18);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_81.f.fogColor.xyz + ((v_81.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col, alpha);
    return out;
}

