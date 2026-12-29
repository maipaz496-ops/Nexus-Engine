// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CHAR NX_TOON. Do not edit.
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

struct fs_lite_toon_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_toon_in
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

fragment fs_lite_toon_out fs_lite_toon(fs_lite_toon_in in [[stage_in]], constant NxFrameBlock& v_77 [[buffer(1)]], const device NxInstances& _518 [[buffer(2)]], const device NxMaterials& _530 [[buffer(3)]], const device NxLights& v_205 [[buffer(5)]], const device NxShadowViews& v_322 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_toon_out out = {};
    uint mi = ((device uint*)&_518.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_530.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_530.materials[mi].flags)[1u];
    float4 xf = _530.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _530.materials[mi].baseColor;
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
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _696 = nt;
        float2 _698 = _696.xy * mr.w;
        nt.x = _698.x;
        nt.y = _698.y;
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
    float3 mk = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
    float param = dot(N, V);
    float NoV = saturate0(param);
    float fr = 1.0 - NoV;
    float plain = mk.y;
    float top = fast::max(fast::max(base.x, base.y), fast::max(base.z, 0.0199999995529651641845703125));
    float3 deep = base.xyz * mix(float3(0.800000011920928955078125, 0.670000016689300537109375, 0.7200000286102294921875), base.xyz / float3(top), float3(0.3499999940395355224609375));
    float3 sum = float3(0.0);
    float3 shine = float3(0.0);
    float3 S = fast::normalize(cross(N, in.vTangent.xyz)) * in.vTangent.w;
    float day = 0.0;
    float _884;
    for (uint i = 0u; i < min(v_77.f.counts.x, 2u); i++)
    {
        float3 L = -v_205.lights[i].directionType.xyz;
        float3 c = v_205.lights[i].color.xyz * 0.3183098733425140380859375;
        c = mix(c, float3(dot(c, float3(0.300000011920928955078125, 0.519999980926513671875, 0.180000007152557373046875))), float3(0.550000011920928955078125));
        float NoL = dot(N, L);
        uint param_1 = i;
        float3 param_2 = L * (6.0 + (12.0 * plain));
        float place = sunShadow(param_1, param_2, v_77, in.vWorldPos, tSunMap, smp, v_205, in.vViewDepth, gl_FragCoord, v_322, tAtlas, cmp);
        if (plain > 0.5)
        {
            _884 = 1.0;
        }
        else
        {
            uint param_3 = i;
            float3 param_4 = Ng;
            _884 = sunShadow(param_3, param_4, v_77, in.vWorldPos, tSunMap, smp, v_205, in.vViewDepth, gl_FragCoord, v_322, tAtlas, cmp);
        }
        float near = _884;
        float aa = 0.0350000001490116119384765625 + (0.100000001490116119384765625 * plain);
        float t = (smoothstep(-aa, aa, (NoL + (0.1599999964237213134765625 * plain)) - 0.0500000007450580596923828125) * smoothstep(0.119999997317790985107421875, 0.87999999523162841796875, near)) * (1.0 - mk.z);
        day = fast::max(day, place);
        sum += ((c * place) * mix(deep * 0.20000000298023223876953125, base.xyz * 0.4000000059604644775390625, float3(t)));
        if (mk.x > 0.0199999995529651641845703125)
        {
            float3 H = fast::normalize(V + L);
            float x = (dot(S, H) + 0.100000001490116119384765625) + ((mk.x - 0.62000000476837158203125) * 0.300000011920928955078125);
            float band = smoothstep(0.10999999940395355224609375, 0.07999999821186065673828125, abs(x));
            shine += (c * ((((place * t) * band) * smoothstep(0.0199999995529651641845703125, 0.300000011920928955078125, mk.x)) * 0.1500000059604644775390625));
        }
        float param_5 = NoL + 0.3499999940395355224609375;
        shine += (c * (((place * smoothstep(0.62000000476837158203125, 0.7799999713897705078125, fr)) * saturate0(param_5)) * 0.070000000298023223876953125));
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
        float x_1 = d2 / (rg * rg);
        float w2 = 1.0 - (x_1 * x_1);
        float near_1 = (w2 * w2) / (d2 + 1.0);
        if (uint(((device float*)&v_205.lights[li].directionType)[3u]) == 2u)
        {
            float param_6 = dot((-d) * rsqrt(d2), v_205.lights[li].directionType.xyz);
            float param_7 = ((device float*)&v_205.lights[li].spot)[0u];
            float param_8 = ((device float*)&v_205.lights[li].spot)[1u];
            near_1 *= spotAttenuation(param_6, param_7, param_8);
        }
        sum += ((v_205.lights[li].color.xyz * (near_1 * 0.3183098733425140380859375)) * mix(deep * 0.5, base.xyz, float3(smoothstep(-0.100000001490116119384765625, 0.119999997317790985107421875, (dot(N, d) * rsqrt(d2)) + (0.20000000298023223876953125 * plain)))));
    }
    float3 amb = mix(v_77.f.groundColor.xyz, v_77.f.skyHorizon.xyz, float3(0.62000000476837158203125 + (0.25 * N.y))) * v_77.f.skyZenith.w;
    amb += float3((v_77.f.aoParams.w * 0.699999988079071044921875) * (1.0 - day));
    float3 col = (sum + ((amb * 0.660000026226043701171875) * mix(base.xyz, deep, float3(0.3499999940395355224609375 + (0.5 * mk.z))))) + (shine * mix(float3(1.0), base.xyz / float3(top), float3(0.449999988079071044921875)));
    float dens = v_77.f.fogColor.w;
    float fd = dist - v_77.f.fogParams.z;
    if ((dens > 0.0) && (fd > 0.0))
    {
        float k_1 = fast::max(v_77.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_77.f.cameraPos.y - v_77.f.fogParams.y;
        float dh = k_1 * (in.vWorldPos.y - v_77.f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1228;
        if (abs(dh) > 0.001000000047497451305389404296875)
        {
            _1228 = (e0 * (1.0 - exp(-dh))) / dh;
        }
        else
        {
            _1228 = e0;
        }
        float fh = _1228;
        float amount = fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_77.f.fogParams.w);
        float param_9 = -dot(V, v_77.f.sunDir.xyz);
        float s = saturate0(param_9);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_77.f.fogColor.xyz + ((v_77.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col, alpha);
    return out;
}

