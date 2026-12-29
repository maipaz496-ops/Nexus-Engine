// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_TRANSLUCENT. Do not edit.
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

struct fs_lite_blend_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_blend_in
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
float3 nxInterior(thread const float3& albedo, thread const float3& tint, thread float2& light, thread const float& rough, thread const float3& P, thread const float3& V, thread const float3& sky)
{
    light *= 2.0;
    float3 lum = ((sky * light.x) * 1.7000000476837158203125) + (float3(1.0, 0.89999997615814208984375, 0.769999980926513671875) * light.y);
    if (rough >= 0.5)
    {
        return ((albedo * tint) * tint) * lum;
    }
    float3 R = float3(-V.x, V.y, -V.z);
    float up = fast::max(R.y, 0.0199999995529651641845703125);
    float t = abs(tint.x) / up;
    float fr = 1.0 - up;
    fr *= fr;
    fr *= fr;
    float2 h = P.xz + (R.xz * t);
    float2 g = float2(4.5, 3.599999904632568359375);
    float2 q = abs((fract((h / g) + float2(0.5)) - float2(0.5)) * g);
    float b = rough * (0.3499999940395355224609375 + (0.1599999964237213134765625 * t));
    float lamp = ((((1.0 - smoothstep(1.5 - b, 1.5 + b, q.x)) * (1.0 - smoothstep(0.0, 0.0500000007450580596923828125 + b, q.y))) * 0.100000001490116119384765625) / (0.0500000007450580596923828125 + b)) * fast::clamp(1.5 - (t * 0.0599999986588954925537109375), 0.0, 1.0);
    float k = (0.0500000007450580596923828125 + (0.75 * fr)) * (1.0 - (0.449999988079071044921875 * rough));
    float3 room = ((lum * 0.4199999868869781494140625) + ((float3(1.0, 0.920000016689300537109375, 0.800000011920928955078125) * lamp) * 2.599999904632568359375)) + (((sky * light.x) * smoothstep(0.4199999868869781494140625, 0.0599999986588954925537109375, up)) * 1.5);
    return ((albedo * lum) * (1.0 - k)) + (room * k);
}

static inline __attribute__((always_inline))
float roomHash(thread float2& p, thread const float& s)
{
    p = fract((p * float2(0.103100001811981201171875, 0.112999998033046722412109375)) + float2(s * 0.071000002324581146240234375));
    p += float2(dot(p, p.yx + float2(33.3300018310546875)));
    return fract(((p.x + p.y) * p.x) * 7.13000011444091796875);
}

static inline __attribute__((always_inline))
float3 nxRoom(texture2d<float> atlas, sampler smp, thread const float2& uv, thread const float3& N, thread const float3& T, thread const float3& V, thread const float& night, thread const float3& sky, thread const float3& tint, thread float2& tilt)
{
    float lod = log2(fast::max(fast::max(length(dfdx(uv)), length(dfdy(uv))) * 1024.0, 1.0));
    float2 g = uv * 4.0;
    float2 cell = floor(g);
    float2 p = g - cell;
    float2 key = cell + (floor((N.xz * 7.0) + float2(0.5)) * 17.0);
    float2 pane = floor(uv * float2(8.0, 4.0));
    float2 param = pane;
    float param_1 = 1.0;
    float _352 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0;
    float _356 = roomHash(param_2, param_3);
    tilt = (float2(_352, _356) - float2(0.5)) * 0.02199999988079071044921875;
    float2 param_4 = key;
    float param_5 = 3.0;
    float _367 = roomHash(param_4, param_5);
    float r1 = _367;
    float2 param_6 = key;
    float param_7 = 4.0;
    float _372 = roomHash(param_6, param_7);
    float r2 = _372;
    float2 param_8 = key;
    float param_9 = 5.0;
    float _378 = roomHash(param_8, param_9);
    float r3 = _378;
    float2 param_10 = key;
    float param_11 = 6.0;
    float _384 = roomHash(param_10, param_11);
    float r4 = _384;
    float3 d = float3((-dot(V, T)) / 3.0, V.y / 3.400000095367431640625, fast::max(dot(V, N), 0.02999999932944774627685546875) / 4.5);
    if (r3 > 0.5)
    {
        p.x = 1.0 - p.x;
        d.x = -d.x;
    }
    float3 _414 = d;
    float3 _418 = d;
    float2 _423 = select(_414.xy, float2(9.9999997473787516355514526367188e-06), abs(_418.xy) < float2(9.9999997473787516355514526367188e-06));
    d.x = _423.x;
    d.y = _423.y;
    float2 t = (step(float2(0.0), d.xy) - p) / d.xy;
    float k = fast::min(fast::min(t.x, t.y), 1.0 / d.z);
    float3 hit = float3(p, 0.0) + (d * k);
    float2 q = fast::clamp(float2(0.5) + ((hit.xy - float2(0.5)) / float2(1.0 + hit.z)), float2(0.008000000379979610443115234375), float2(0.99199998378753662109375));
    float3 c = atlas.sample(smp, ((floor(float2(r1, r2) * 3.999000072479248046875) + q) * 0.25), level(fast::min(lod, 5.0))).xyz;
    float lamp = float(r4 < 0.4600000083446502685546875);
    float3 warm = mix(float3(1.0, 0.7200000286102294921875, 0.4199999868869781494140625), float3(0.949999988079071044921875, 0.980000019073486328125, 1.0), float3(r1 * r1));
    float3 light = ((sky * mix(0.949999988079071044921875, 0.3400000035762786865234375, hit.z)) + ((warm * lamp) * mix(0.300000011920928955078125, 1.0, night))) + (float3(0.014999999664723873138427734375, 0.0199999995529651641845703125, 0.0350000001490116119384765625) * night);
    c *= light;
    if (r2 < 0.4199999868869781494140625)
    {
        float w = 0.100000001490116119384765625 + (0.3400000035762786865234375 * r1);
        float e = fast::min(p.x, 1.0 - p.x);
        if (e < w)
        {
            c = (mix(float3(0.62000000476837158203125, 0.60000002384185791015625, 0.560000002384185791015625), float3(0.449999988079071044921875, 0.5, 0.540000021457672119140625), float3(r3)) * (0.7799999713897705078125 + (0.2199999988079071044921875 * sin(e * 95.0)))) * ((sky * 0.75) + ((warm * lamp) * mix(0.119999997317790985107421875, 0.4199999868869781494140625, night)));
        }
    }
    float2 f = fract(uv * float2(8.0, 4.0));
    float2 aa = fast::max(fwidth(uv * float2(8.0, 4.0)), float2(9.9999997473787516355514526367188e-05));
    float2 m = fast::min(f, float2(1.0) - f) * float2(1.5, 3.400000095367431640625);
    float2 a2 = aa * float2(1.5, 3.400000095367431640625);
    float fr = fast::min(smoothstep(0.0350000001490116119384765625 - a2.x, 0.0350000001490116119384765625 + a2.x, m.x), smoothstep(0.0599999986588954925537109375 - a2.y, 0.0599999986588954925537109375 + a2.y, m.y));
    return mix(sky * 0.0350000001490116119384765625, (c * tint) * 0.86000001430511474609375, float3(fr));
}

static inline __attribute__((always_inline))
float sunFar(thread const float3& N, constant NxFrameBlock& v_646, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_646.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_646.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_646.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _712 = m;
    float3 _714 = _712.xyz * 40.0;
    m.x = _714.x;
    m.y = _714.y;
    m.z = _714.z;
    float _750 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _750;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_646, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_760, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_876, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_760.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_760.lights[li].shadow)[2u]);
    float _776;
    if (li == 0u)
    {
        float3 param = N;
        _776 = sunFar(param, v_646, vWorldPos, tSunMap, smp);
    }
    else
    {
        _776 = 1.0;
    }
    float wide = _776;
    bool _788 = (first < 0) || (count == 0u);
    bool _797;
    if (!_788)
    {
        _797 = v_646.f.counts.z == 0u;
    }
    else
    {
        _797 = _788;
    }
    if (_797)
    {
        return wide;
    }
    float param_1 = (v_646.f.shadowParams.w - vViewDepth) / (v_646.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _839 = count > 1u;
    bool _847;
    if (_839)
    {
        _847 = zd > v_646.f.cascadeSplits.x;
    }
    else
    {
        _847 = _839;
    }
    if (_847)
    {
        vi++;
    }
    bool _854 = count > 2u;
    bool _861;
    if (_854)
    {
        _861 = zd > v_646.f.cascadeSplits.y;
    }
    else
    {
        _861 = _854;
    }
    if (_861)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_760.lights[li].shadow)[0u] * ((device float*)&v_876.views[vi].params)[0u]) * 1.0));
    float4 c = v_876.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _909 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _916;
    if (!_909)
    {
        _916 = c.z > 1.0;
    }
    else
    {
        _916 = _909;
    }
    if (_916)
    {
        return wide;
    }
    float4 r = v_876.views[vi].atlasRect;
    float t = v_646.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_646.f.aoParams.y > 0.75)
    {
        float3 _971 = float3(uv, c.z);
        float _982 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _971.xy, _971.z), fade * ((device float*)&v_760.lights[li].spot)[3u]));
        return _982;
    }
    float s = 0.0;
    float3 _998 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _998.xy, _998.z);
    float3 _1014 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1014.xy, _1014.z);
    float3 _1031 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1031.xy, _1031.z);
    float3 _1047 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1047.xy, _1047.z);
    float _1061 = mix(wide, s * 0.25, fade * ((device float*)&v_760.lights[li].spot)[3u]);
    return _1061;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 glassSky(thread const float3& R, constant NxFrameBlock& v_646)
{
    float h = ((0.0900000035762786865234375 + (0.017999999225139617919921875 * sin((R.x * 9.0) + 1.2999999523162841796875))) + (0.01200000010430812835693359375 * sin(R.z * 14.0))) + (0.006000000052154064178466796875 * sin((R.x - R.z) * 41.0));
    float param = R.y;
    float3 s = mix(v_646.f.skyHorizon.xyz, v_646.f.skyZenith.xyz, float3(saturate0(param))) * v_646.f.skyZenith.w;
    float param_1 = dot(R, v_646.f.sunDir.xyz);
    float g = saturate0(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (v_646.f.sunColor.xyz * ((0.100000001490116119384765625 * g) + (0.449999988079071044921875 * pow(g, 24.0))));
    return mix(s * 0.2199999988079071044921875, s, float3(smoothstep(h - 0.0500000007450580596923828125, h + 0.0500000007450580596923828125, R.y)));
}

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_646)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _1094 = mix(v_646.f.groundColor.xyz, mix(v_646.f.skyHorizon.xyz, v_646.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_646.f.skyZenith.w;
    return _1094;
}

fragment fs_lite_blend_out fs_lite_blend(fs_lite_blend_in in [[stage_in]], constant NxFrameBlock& v_646 [[buffer(1)]], const device NxInstances& _1195 [[buffer(2)]], const device NxMaterials& _1207 [[buffer(3)]], const device NxLights& v_760 [[buffer(5)]], const device NxShadowViews& v_876 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_blend_out out = {};
    uint mi = ((device uint*)&_1195.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_1207.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_1207.materials[mi].flags)[1u];
    float4 xf = _1207.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _1207.materials[mi].baseColor;
    float4 mr = _1207.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        float3 rgb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
    }
    float3 emissive = float3(0.0);
    float4 em = _1207.materials[mi].emissive;
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0)
    {
        emissive = (tEmissive.sample(smp, select(uv0, uv1, bool2(((uvSets >> 5u) & 1u) != 0u))).xyz * em.xyz) * em.w;
    }
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = v_646.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    bool _1368 = ((flags & 8u) != 0u) && true;
    bool _1375;
    if (_1368)
    {
        _1375 = !(v_646.f.aoParams.y > 0.75);
    }
    else
    {
        _1375 = _1368;
    }
    if (_1375)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1407 = nt;
        float2 _1409 = _1407.xy * mr.w;
        nt.x = _1409.x;
        nt.y = _1409.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    bool water = (flags & 256u) != 0u;
    float nearF = 1.0;
    if (water)
    {
        float param = (dist - 8.0) / 80.0;
        nearF = 1.0 - saturate0(param);
        float tm = v_646.f.cameraParams.y;
        float2 wq = in.vWorldPos.xz + v_646.f.worldOrigin.xz;
        float2 w1 = (wq * 0.89999997615814208984375) + (float2(0.699999988079071044921875, 0.4000000059604644775390625) * tm);
        float2 w2 = (wq * 2.099999904632568359375) - (float2(0.5, -0.800000011920928955078125) * tm);
        float2 rip = float2((cos(w1.x + (w1.y * 0.60000002384185791015625)) * 0.60000002384185791015625) + (cos((w2.x * 1.2999999523162841796875) - w2.y) * 0.3499999940395355224609375), (cos(w1.y - (w1.x * 0.5)) * 0.60000002384185791015625) + (cos((w2.y * 1.10000002384185791015625) + (w2.x * 0.699999988079071044921875)) * 0.3499999940395355224609375));
        float _1542;
        if (uv1.x > 0.0)
        {
            _1542 = smoothstep(420.0, 90.0, dist);
        }
        else
        {
            _1542 = 1.0;
        }
        N = fast::normalize(N + (float3(rip.x, 0.0, rip.y) * ((0.02999999932944774627685546875 + (0.0599999986588954925537109375 * nearF)) * _1542)));
        rough = 0.119999997317790985107421875;
        metallic = 0.0;
        if (uv1.x > 0.0)
        {
            float _1564;
            if (in.vUV.y > 0.5)
            {
                _1564 = in.vUV.x;
            }
            else
            {
                _1564 = (tMetal.sample(smp, uv1).x * 8.0) - 1.0;
            }
            float deep = _1564;
            float2 q = wq;
            float param_1 = 0.5 + (3.0 * (tEmissive.sample(smp, ((q * 0.0309999994933605194091796875) + (float2(0.006000000052154064178466796875, 0.0040000001899898052215576171875) * tm)), bias(3.0)).x - 0.5));
            float n1 = saturate0(param_1);
            float param_2 = 0.5 + (3.0 * (tEmissive.sample(smp, ((q * 0.0670000016689300537109375) - (float2(0.007000000216066837310791015625, -0.0089999996125698089599609375) * tm)), bias(2.5)).z - 0.5));
            float n2 = saturate0(param_2);
            float clear = exp((-fast::max(deep, 0.0)) * 0.85000002384185791015625);
            float3 _1650 = mix(float3(0.00999999977648258209228515625, 0.07500000298023223876953125, 0.104999996721744537353515625), float3(0.07500000298023223876953125, 0.300000011920928955078125, 0.2750000059604644775390625), float3(clear)) * (0.800000011920928955078125 + (0.4000000059604644775390625 * tEmissive.sample(smp, ((q * 0.00449999980628490447998046875) + float2(0.20000000298023223876953125))).x));
            base.x = _1650.x;
            base.y = _1650.y;
            base.z = _1650.z;
            base.w = mix(1.0, 0.300000011920928955078125, clear);
            float web = smoothstep(0.100000001490116119384765625, 0.0199999995529651641845703125, abs((n1 + n2) - 1.0));
            float line = smoothstep(0.800000011920928955078125, 1.0, sin(((deep * 6.5) + (tm * 0.89999997615814208984375)) + ((n1 - 0.5) * 2.400000095367431640625)));
            float foam = (smoothstep(0.20000000298023223876953125, 0.02999999932944774627685546875, deep + ((n2 - 0.5) * 0.3400000035762786865234375)) * (0.300000011920928955078125 + (0.699999988079071044921875 * smoothstep(0.300000011920928955078125, 0.62000000476837158203125, n1)))) + (((line * smoothstep(1.2999999523162841796875, 0.300000011920928955078125, deep)) * smoothstep(0.300000011920928955078125, 0.64999997615814208984375, n2)) * 0.75);
            float param_3 = foam;
            foam = saturate0(param_3) * step(-0.949999988079071044921875, deep);
            float4 _1710 = base;
            float3 _1715 = mix(_1710.xyz, float3(0.7799999713897705078125, 0.819999992847442626953125, 0.819999992847442626953125), float3(foam));
            base.x = _1715.x;
            base.y = _1715.y;
            base.z = _1715.z;
            base.w = fast::max(base.w, 0.949999988079071044921875 * foam);
            rough = mix(mix(0.119999997317790985107421875, 0.3400000035762786865234375, smoothstep(80.0, 420.0, dist)), 0.699999988079071044921875, foam);
            float3 vNormal = fast::normalize(float3((rip.x * 0.0500000007450580596923828125) + ((n1 - 0.5) * 0.1599999964237213134765625), 1.0, (rip.y * 0.0500000007450580596923828125) + ((n2 - 0.5) * 0.1599999964237213134765625)));
            float param_4 = dot(reflect(-V, vNormal), v_646.f.sunDir.xyz);
            float s = saturate0(param_4);
            float s2 = s * s;
            s2 *= s2;
            s2 *= s2;
            s2 *= s2;
            s2 *= s2;
            s2 *= s2;
            float param_5 = v_646.f.sunDir.y * 12.0;
            emissive += (v_646.f.sunColor.xyz * ((((0.2199999988079071044921875 * s2) + ((((1.60000002384185791015625 * s2) * s2) * s2) * s2)) * (1.0 - foam)) * saturate0(param_5)));
        }
        else
        {
            float2 q_1 = wq;
            float n1_1 = tEmissive.sample(smp, ((q_1 * 0.10999999940395355224609375) + (float2(0.0130000002682209014892578125, 0.0089999996125698089599609375) * tm)), bias(1.0)).x;
            float n2_1 = tEmissive.sample(smp, ((q_1 * 0.12999999523162841796875) - (float2(0.010999999940395355224609375, -0.01400000043213367462158203125) * tm)), bias(1.0)).z;
            float web_1 = smoothstep(0.07500000298023223876953125, 0.0, abs((n1_1 + n2_1) - 1.0));
            float4 _1848 = base;
            float3 _1855 = mix(_1848.xyz, float3(0.550000011920928955078125, 0.85000002384185791015625, 0.85000002384185791015625), float3(0.60000002384185791015625 * web_1));
            base.x = _1855.x;
            base.y = _1855.y;
            base.z = _1855.z;
            base.w = mix(base.w, 0.62000000476837158203125, web_1);
        }
    }
    if ((flags & 4u) != 0u)
    {
        out.outColor = float4(base.xyz + emissive, 1.0);
        if (in.vUV1.y > 0.0)
        {
            float3 sky0 = mix(v_646.f.groundColor.xyz, v_646.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_646.f.skyZenith.w;
            float3 param_6 = base.xyz;
            float3 param_7 = in.vTangent.xyz;
            float2 param_8 = in.vUV1;
            float param_9 = rough;
            float3 param_10 = in.vWorldPos;
            float3 param_11 = toEye / float3(dist);
            float3 param_12 = sky0;
            float3 _1918 = nxInterior(param_6, param_7, param_8, param_9, param_10, param_11, param_12);
            float3 _1930 = _1918 + ((((base.xyz * 0.300000011920928955078125) + float3(0.0199999995529651641845703125)) * sky0) * smoothstep(10.0, 40.0, dist));
            out.outColor.x = _1930.x;
            out.outColor.y = _1930.y;
            out.outColor.z = _1930.z;
            float dens = v_646.f.fogColor.w;
            float fd = dist - v_646.f.fogParams.z;
            if ((dens > 0.0) && (fd > 0.0))
            {
                float k = fast::max(v_646.f.fogParams.x, 9.9999997473787516355514526367188e-05);
                float dh = k * (in.vWorldPos.y - v_646.f.cameraPos.y);
                float e0 = exp((-k) * (v_646.f.cameraPos.y - v_646.f.fogParams.y));
                float _1982;
                if (abs(dh) > 0.001000000047497451305389404296875)
                {
                    _1982 = (e0 * (1.0 - exp(-dh))) / dh;
                }
                else
                {
                    _1982 = e0;
                }
                float fh = _1982;
                float4 _1996 = out.outColor;
                float3 _2014 = mix(_1996.xyz, v_646.f.fogColor.xyz, float3(fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_646.f.fogParams.w)));
                out.outColor.x = _2014.x;
                out.outColor.y = _2014.y;
                out.outColor.z = _2014.z;
            }
        }
        return out;
    }
    bool glass = rough < 0.100000001490116119384765625;
    if ((flags & 1024u) != 0u)
    {
        float3 T_1 = fast::normalize(in.vTangent.xyz);
        float3 W = fast::normalize(in.vNormal);
        float2 param_13 = uv0;
        float3 param_14 = W;
        float3 param_15 = T_1;
        float3 param_16 = toEye / float3(dist);
        float param_17 = em.w;
        float3 param_18 = mix(v_646.f.groundColor.xyz, v_646.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_646.f.skyZenith.w;
        float3 param_19 = _1207.materials[mi].baseColor.xyz;
        float2 param_20;
        float3 _2071 = nxRoom(tBase, smp, param_13, param_14, param_15, param_16, param_17, param_18, param_19, param_20);
        float2 tilt = param_20;
        emissive = _2071;
        base.x = 0.0;
        base.y = 0.0;
        base.z = 0.0;
        N = fast::normalize((W + (T_1 * tilt.x)) + float3(0.0, tilt.y, 0.0));
    }
    float alpha = 1.0;
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param_21 = metallic;
    metallic = saturate0(param_21);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_22 = dot(N, V);
    float NoV = saturate0(param_22);
    float fr = 1.0 - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    uint dirs = min(v_646.f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -v_760.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0)
        {
            continue;
        }
        uint param_23 = i;
        float3 param_24 = in.vNormal;
        float3 rad = v_760.lights[i].color.xyz * (NoL * sunShadow(param_23, param_24, v_646, in.vWorldPos, tSunMap, smp, v_760, in.vViewDepth, gl_FragCoord, v_876, tAtlas, cmp));
        lit += (rad * 0.3183098733425140380859375);
        bool _2177 = rough < 0.800000011920928955078125;
        bool _2189;
        if (_2177)
        {
            bool _2188;
            if (!water)
            {
                _2188 = !(v_646.f.aoParams.y > 0.75);
            }
            else
            {
                _2188 = water;
            }
            _2189 = _2188;
        }
        else
        {
            _2189 = _2177;
        }
        if (_2189)
        {
            float3 H = fast::normalize(V + L);
            float param_25 = dot(N, H);
            float NoH = saturate0(param_25);
            float param_26 = dot(V, H);
            float VoH = saturate0(param_26);
            float a = fast::max(rough * rough, 0.01200000010430812835693359375);
            float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0;
            spec += (((f0 + ((float3(1.0) - f0) * pow(1.0 - VoH, 5.0))) * fast::min((((a * a) / ((3.1415927410125732421875 * d) * d)) * 0.25) / mix(NoL * NoV, 1.0, 0.25 + (0.75 * rough)), 64.0)) * rad);
        }
    }
    uint n = ((device uint*)&_1195.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k_1 = 0u; k_1 < n; k_1++)
    {
        uint li = (((device uint*)&_1195.inst[in.vInstance].lights)[k_1 >> uint(2)] >> ((k_1 & 3u) * 8u)) & 255u;
        float3 d_1 = v_760.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_760.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_27 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_27);
        if (uint(((device float*)&v_760.lights[li].directionType)[3u]) == 2u)
        {
            float param_28 = dot((-d_1) * rsqrt(d2), v_760.lights[li].directionType.xyz);
            float param_29 = ((device float*)&v_760.lights[li].spot)[0u];
            float param_30 = ((device float*)&v_760.lights[li].spot)[1u];
            att *= spotAttenuation(param_28, param_29, param_30);
        }
        if (glass && (rg > 20.0))
        {
            float a_1 = fast::max(dot(reflect(-V, N), d_1) * rsqrt(d2), 0.0);
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            spec += (v_760.lights[li].color.xyz * ((((((0.0500000007450580596923828125 * w) * w) / ((d2 * 0.0500000007450580596923828125) + 1.0)) * a_1) * a_1) * a_1));
        }
        lit += (v_760.lights[li].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 amb = mix(v_646.f.groundColor.xyz, v_646.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_646.f.skyZenith.w;
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    if (rough >= 0.60000002384185791015625)
    {
        col += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _2484;
        if (glass)
        {
            float3 param_31 = R;
            _2484 = glassSky(param_31, v_646);
        }
        else
        {
            float3 param_32 = R;
            _2484 = skyAt(param_32, v_646);
        }
        col += (_2484 * (f0 + (((float3(1.0) - f0) * fr) * (1.0 - rough))));
    }
    alpha = base.w;
    if (water)
    {
        alpha = mix(alpha, 1.0, fr);
        float3 R_1 = reflect(-V, N);
        R_1.y = abs(R_1.y);
        float3 param_33 = R_1;
        col = ((((diffuse * (lit + amb)) * alpha) * (1.0 - (0.85000002384185791015625 * fr))) + (spec * mix(1.0, 0.2199999988079071044921875, smoothstep(80.0, 420.0, dist)))) + (skyAt(param_33, v_646) * mix(0.0199999995529651641845703125, 0.85000002384185791015625, fr));
    }
    else
    {
        col = ((diffuse * (lit + amb)) * alpha) + (col - (diffuse * (lit + amb)));
    }
    float dens_1 = v_646.f.fogColor.w;
    float fd_1 = dist - v_646.f.fogParams.z;
    if ((dens_1 > 0.0) && (fd_1 > 0.0))
    {
        float k_2 = fast::max(v_646.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_646.f.cameraPos.y - v_646.f.fogParams.y;
        float dh_1 = k_2 * (in.vWorldPos.y - v_646.f.cameraPos.y);
        float e0_1 = exp((-k_2) * h0);
        float _2608;
        if (abs(dh_1) > 0.001000000047497451305389404296875)
        {
            _2608 = (e0_1 * (1.0 - exp(-dh_1))) / dh_1;
        }
        else
        {
            _2608 = e0_1;
        }
        float fh_1 = _2608;
        float amount = fast::min(1.0 - exp(((-dens_1) * fd_1) * fast::max(fh_1, 0.0)), v_646.f.fogParams.w);
        float param_34 = -dot(V, v_646.f.sunDir.xyz);
        float s_1 = saturate0(param_34);
        s_1 *= s_1;
        s_1 *= s_1;
        s_1 *= s_1;
        col = mix(col, (v_646.f.fogColor.xyz + ((v_646.f.sunColor.xyz * s_1) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col, alpha);
    return out;
}

