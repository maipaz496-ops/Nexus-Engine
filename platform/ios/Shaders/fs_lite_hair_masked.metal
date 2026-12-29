// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CHAR NX_HAIR NX_MASKED. Do not edit.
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
float sunFar(thread const float3& N, constant NxFrameBlock& v_77, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_77.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_77.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_77.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _154 = m;
    float3 _156 = _154.xyz * 40.0;
    m.x = _156.x;
    m.y = _156.y;
    m.z = _156.z;
    float _195 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _195;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_77, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_205, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_322, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_205.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_205.lights[li].shadow)[2u]);
    float _221;
    if (li == 0u)
    {
        float3 param = N;
        _221 = sunFar(param, v_77, vWorldPos, tSunMap, smp);
    }
    else
    {
        _221 = 1.0;
    }
    float wide = _221;
    bool _233 = (first < 0) || (count == 0u);
    bool _242;
    if (!_233)
    {
        _242 = v_77.f.counts.z == 0u;
    }
    else
    {
        _242 = _233;
    }
    if (_242)
    {
        return wide;
    }
    float param_1 = (v_77.f.shadowParams.w - vViewDepth) / (v_77.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _285 = count > 1u;
    bool _293;
    if (_285)
    {
        _293 = zd > v_77.f.cascadeSplits.x;
    }
    else
    {
        _293 = _285;
    }
    if (_293)
    {
        vi++;
    }
    bool _300 = count > 2u;
    bool _307;
    if (_300)
    {
        _307 = zd > v_77.f.cascadeSplits.y;
    }
    else
    {
        _307 = _300;
    }
    if (_307)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_205.lights[li].shadow)[0u] * ((device float*)&v_322.views[vi].params)[0u]) * 1.0));
    float4 c = v_322.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _355 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _362;
    if (!_355)
    {
        _362 = c.z > 1.0;
    }
    else
    {
        _362 = _355;
    }
    if (_362)
    {
        return wide;
    }
    float4 r = v_322.views[vi].atlasRect;
    float t = v_77.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_77.f.aoParams.y > 0.75)
    {
        float3 _419 = float3(uv, c.z);
        float _430 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _419.xy, _419.z), fade * ((device float*)&v_205.lights[li].spot)[3u]));
        return _430;
    }
    float s = 0.0;
    float3 _446 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _446.xy, _446.z);
    float3 _462 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _462.xy, _462.z);
    float3 _479 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _479.xy, _479.z);
    float3 _495 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _495.xy, _495.z);
    float _509 = mix(wide, s * 0.25, fade * ((device float*)&v_205.lights[li].spot)[3u]);
    return _509;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

fragment fs_lite_hair_masked_out fs_lite_hair_masked(fs_lite_hair_masked_in in [[stage_in]], constant NxFrameBlock& v_77 [[buffer(1)]], const device NxInstances& _518 [[buffer(2)]], const device NxMaterials& _530 [[buffer(3)]], const device NxLights& v_205 [[buffer(5)]], const device NxShadowViews& v_322 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_hair_masked_out out = {};
    uint mi = ((device uint*)&_518.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_530.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_530.materials[mi].flags)[1u];
    uint2 flagsZW = _530.materials[mi].flags.zw;
    float4 xf = _530.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _530.materials[mi].baseColor;
    float2 _593;
    _593.x = tBase.calculate_clamped_lod(smp, uv0);
    _593.y = tBase.calculate_unclamped_lod(smp, uv0);
    base.w *= (1.0 + (0.0599999986588954925537109375 * fast::max(0.0, _593.x)));
    float2 _617;
    _617.x = tBase.calculate_clamped_lod(smp, uv0);
    _617.y = tBase.calculate_unclamped_lod(smp, uv0);
    float param = _617.x * 0.5;
    float param_1 = ((base.w - ((device float*)&_530.materials[mi].aoClip)[1u]) / fast::max(fwidth(base.w), 0.300000011920928955078125 + (0.550000011920928955078125 * saturate0(param)))) + 0.5;
    float cover = saturate0(param_1);
    if (cover < 0.0199999995529651641845703125)
    {
        discard_fragment();
    }
    float4 mr = _530.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    float3 emissive = float3(0.0);
    float4 em = _530.materials[mi].emissive;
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
    float3 toEye = v_77.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    if (((flags & 8u) != 0u) && true)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u)), bias(0.89999997615814208984375)).xyz * 2.0) - float3(1.0);
        float2 _752 = select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u));
        float2 _753;
        _753.x = tNormal.calculate_clamped_lod(smp, _752);
        _753.y = tNormal.calculate_unclamped_lod(smp, _752);
        float param_2 = 1.5 - _753.x;
        float3 _759 = nt;
        float2 _761 = _759.xy * (0.75 * saturate0(param_2));
        nt.x = _761.x;
        nt.y = _761.y;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _777 = nt;
        float2 _779 = _777.xy * mr.w;
        nt.x = _779.x;
        nt.y = _779.y;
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
    float kVar = ((device float*)&_530.materials[mi].aoClip)[2u];
    float kShine = ((device float*)&_530.materials[mi].aoClip)[3u];
    float kTips = as_type<float>(flagsZW.x);
    float kDeep = as_type<float>(flagsZW.y);
    float id = 0.5;
    float gap = 0.0;
    float r = mr.y;
    bool close_ = dist < 5.0;
    bool _879;
    if (close_)
    {
        _879 = (flags & 129u) != 0u;
    }
    else
    {
        _879 = close_;
    }
    if (_879)
    {
        float3 q = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u)), bias(0.699999988079071044921875)).xyz;
        id = q.x;
        r *= q.y;
        gap = q.z;
    }
    bool known = (in.vUV1.x + in.vUV1.y) > 0.001000000047497451305389404296875;
    float _916;
    if (known)
    {
        _916 = in.vUV1.x;
    }
    else
    {
        _916 = 0.5;
    }
    float along = _916;
    float _925;
    if (known)
    {
        _925 = in.vUV1.y;
    }
    else
    {
        _925 = 0.0;
    }
    float deep = _925;
    float rnd = (id - 0.5) * kVar;
    float3 _941;
    if (known)
    {
        float param_3 = along + (rnd * 0.119999997317790985107421875);
        _941 = mix(em.xyz / fast::max(_530.materials[mi].baseColor.xyz, float3(0.0500000007450580596923828125)), float3(1.85000002384185791015625, 1.940000057220458984375, 2.019999980926513671875), float3(saturate0(param_3)));
    }
    else
    {
        _941 = float3(1.0);
    }
    float3 hair = base.xyz * _941;
    hair *= (mix(float3(1.0), float3(1.07000005245208740234375, 0.949999988079071044921875, 0.959999978542327880859375), float3(rnd)) * (1.0 + (0.550000011920928955078125 * rnd)));
    float _993;
    if (known)
    {
        _993 = 0.180000007152557373046875 * (1.0 - smoothstep(0.0199999995529651641845703125, 0.2199999988079071044921875, along));
    }
    else
    {
        _993 = 0.0;
    }
    float shade = 1.0 - (kDeep * fast::max(fast::max(gap * 0.85000002384185791015625, deep * 0.300000011920928955078125), _993));
    float3 S = fast::normalize(cross(N, in.vTangent.xyz)) * in.vTangent.w;
    float SoV = dot(S, V);
    float param_4 = dot(N, V);
    float NoV = saturate0(param_4);
    float fr = 1.0 - NoV;
    float jit = (rnd * 0.300000011920928955078125) + (((base.y - 0.300000011920928955078125) * 0.180000007152557373046875) * (1.0 - kVar));
    fr *= fr;
    fr *= fr;
    r = fast::clamp(r, 0.1500000059604644775390625, 1.0);
    float w1 = 0.04500000178813934326171875 + (0.100000001490116119384765625 * r);
    float w2 = 0.10999999940395355224609375 + (0.23999999463558197021484375 * r);
    float k1 = 1.0 / (w1 * w1);
    float k2 = 1.0 / (w2 * w2);
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    float3 tint1 = mix(float3(1.0), hair * (1.0 / fast::max(fast::max(hair.x, hair.y), fast::max(hair.z, 0.0500000007450580596923828125))), float3(0.62000000476837158203125));
    float3 tint2 = hair * (float3(0.75) + (hair * 0.89999997615814208984375));
    float _1102;
    if (known)
    {
        _1102 = smoothstep(0.039999999105930328369140625, 0.2599999904632568359375, along);
    }
    else
    {
        _1102 = 1.0;
    }
    float g1 = (0.02999999932944774627685546875 + (0.0949999988079071044921875 * kShine)) * _1102;
    float g2 = 0.0599999986588954925537109375 + (0.119999997317790985107421875 * kShine);
    for (uint i = 0u; i < min(v_77.f.counts.x, 2u); i++)
    {
        float3 L = -v_205.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        float VoL = dot(V, L);
        float SoL = dot(S, L);
        uint param_5 = i;
        float3 param_6 = Ng;
        float sh = sunShadow(param_5, param_6, v_77, in.vWorldPos, tSunMap, smp, v_205, in.vViewDepth, gl_FragCoord, v_322, tAtlas, cmp);
        float param_7 = (NoL * 0.64999997615814208984375) + 0.3499999940395355224609375;
        float param_8 = 1.0 - (SoL * SoL);
        float wrap = saturate0(param_7) * (0.550000011920928955078125 + (0.449999988079071044921875 * sqrt(saturate0(param_8))));
        float param_9 = -VoL;
        float back = saturate0(param_9);
        back *= back;
        float il = rsqrt(fast::max(2.0 + (2.0 * VoL), 0.0199999995529651641845703125));
        float SoH = (SoL + SoV) * il;
        float NoH = (NoL + dot(N, V)) * il;
        float a = SoH - (NoH * (0.100000001490116119384765625 + jit));
        a = exp2(((-a) * a) * k1);
        float3 rad = v_205.lights[i].color.xyz * sh;
        float b = 0.0;
        if (close_)
        {
            b = SoH + (NoH * (0.1500000059604644775390625 - jit));
            b = exp2(((-b) * b) * k2) * (0.699999988079071044921875 + (0.60000002384185791015625 * id));
        }
        spec += ((rad * (wrap * shade)) * ((tint1 * (a * g1)) + (tint2 * (b * g2))));
        lit += (rad * (((wrap * mix(1.0, shade, 0.64999997615814208984375)) + (back * (0.100000001490116119384765625 + (0.5 * fr)))) * 0.3183098733425140380859375));
        if ((close_ && (kTips > 0.0)) && (back > 0.0199999995529651641845703125))
        {
            float thin_ = (kTips * smoothstep(0.3499999940395355224609375, 1.0, along)) * (1.0 - (0.800000011920928955078125 * fast::max(deep, gap)));
            if (thin_ > 0.00999999977648258209228515625)
            {
                uint param_10 = i;
                float3 param_11 = L * 5.0;
                lit += ((v_205.lights[i].color.xyz * (float3(0.4000000059604644775390625) + (hair * 0.89999997615814208984375))) * (((sunShadow(param_10, param_11, v_77, in.vWorldPos, tSunMap, smp, v_205, in.vViewDepth, gl_FragCoord, v_322, tAtlas, cmp) * back) * thin_) * 0.75));
            }
        }
    }
    uint n = ((device uint*)&_518.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (((device uint*)&_518.inst[in.vInstance].lights)[k >> uint(2)] >> ((k & 3u) * 8u)) & 255u;
        float3 d = v_205.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d, d);
        float rg = ((device float*)&v_205.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        d *= rsqrt(d2);
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float att = (w * w) / (d2 + 1.0);
        if (uint(((device float*)&v_205.lights[li].directionType)[3u]) == 2u)
        {
            float param_12 = dot(-d, v_205.lights[li].directionType.xyz);
            float param_13 = ((device float*)&v_205.lights[li].spot)[0u];
            float param_14 = ((device float*)&v_205.lights[li].spot)[1u];
            att *= spotAttenuation(param_12, param_13, param_14);
        }
        float3 c = v_205.lights[li].color.xyz * att;
        float param_15 = dot(N, d);
        lit += (c * (((0.25 + (0.75 * saturate0(param_15))) * mix(1.0, shade, 0.64999997615814208984375)) * 0.3183098733425140380859375));
        if (close_)
        {
            float il_1 = rsqrt(fast::max(2.0 + (2.0 * dot(V, d)), 0.0199999995529651641845703125));
            float a_1 = (((dot(S, d) + SoV) * il_1) - 0.100000001490116119384765625) - jit;
            float param_16 = dot(N, d) + 0.300000011920928955078125;
            spec += (c * (((tint1 * g1) + (tint2 * g2)) * ((exp2(((-a_1) * a_1) * k1) * saturate0(param_16)) * shade)));
        }
    }
    float3 amb = mix(v_77.f.groundColor.xyz, v_77.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_77.f.skyZenith.w;
    if (!gl_FrontFacing)
    {
        float param_17 = ((-1.39999997615814208984375) * N.y) - 0.100000001490116119384765625;
        amb = mix(amb, v_77.f.skyHorizon.xyz * (1.7999999523162841796875 * v_77.f.skyZenith.w), float3(saturate0(param_17)));
    }
    float3 rim = ((amb * 0.3499999940395355224609375) + float3(v_77.f.aoParams.w * 1.5)) * ((fr * (0.60000002384185791015625 + (0.4000000059604644775390625 * N.y))) * shade);
    if (v_77.f.counts.x > 0u)
    {
        float3 toSun = -v_205.lights[0].directionType.xyz;
        float param_18 = 0.449999988079071044921875 + dot(N, toSun);
        float param_19 = 0.60000002384185791015625 - dot(V, toSun);
        rim += (v_205.lights[0].color.xyz * (((fr * saturate0(param_18)) * (0.4000000059604644775390625 + (0.60000002384185791015625 * saturate0(param_19)))) * 0.300000011920928955078125));
    }
    float il_2 = rsqrt(2.0 + (2.0 * abs(V.y)));
    float ring = ((S.y + SoV) * il_2) + (((N.y + NoV) * il_2) * (0.100000001490116119384765625 - jit));
    ring = exp2((((-ring) * ring) * k2) * 0.699999988079071044921875);
    float3 col = ((hair * (lit + (amb * (0.300000011920928955078125 + (0.699999988079071044921875 * shade))))) + spec) + (((amb * ((ring * shade) * (0.1599999964237213134765625 + (0.3400000035762786865234375 * kShine)))) + rim) * hair);
    float dens = v_77.f.fogColor.w;
    float fd = dist - v_77.f.fogParams.z;
    if ((dens > 0.0) && (fd > 0.0))
    {
        float k_1 = fast::max(v_77.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_77.f.cameraPos.y - v_77.f.fogParams.y;
        float dh = k_1 * (in.vWorldPos.y - v_77.f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1696;
        if (abs(dh) > 0.001000000047497451305389404296875)
        {
            _1696 = (e0 * (1.0 - exp(-dh))) / dh;
        }
        else
        {
            _1696 = e0;
        }
        float fh = _1696;
        float amount = fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_77.f.fogParams.w);
        float param_20 = -dot(V, v_77.f.sunDir.xyz);
        float s = saturate0(param_20);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_77.f.fogColor.xyz + ((v_77.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    alpha = cover;
    out.outColor = float4(col, alpha);
    return out;
}

