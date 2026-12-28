// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_GROUND. Do not edit.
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

struct fs_lite_ground_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_ground_in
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
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_644)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _1091 = mix(v_644.f.groundColor.xyz, mix(v_644.f.skyHorizon.xyz, v_644.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_644.f.skyZenith.w;
    return _1091;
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
float sunFar(thread const float3& N, constant NxFrameBlock& v_644, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_644.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_644.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_644.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _710 = m;
    float3 _712 = _710.xyz * 40.0;
    m.x = _712.x;
    m.y = _712.y;
    m.z = _712.z;
    float _748 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _748;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_644, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_758, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_874, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_758.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_758.lights[li].shadow)[2u]);
    float _774;
    if (li == 0u)
    {
        float3 param = N;
        _774 = sunFar(param, v_644, vWorldPos, tSunMap, smp);
    }
    else
    {
        _774 = 1.0;
    }
    float wide = _774;
    bool _786 = (first < 0) || (count == 0u);
    bool _795;
    if (!_786)
    {
        _795 = v_644.f.counts.z == 0u;
    }
    else
    {
        _795 = _786;
    }
    if (_795)
    {
        return wide;
    }
    float param_1 = (v_644.f.shadowParams.w - vViewDepth) / (v_644.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _837 = count > 1u;
    bool _845;
    if (_837)
    {
        _845 = zd > v_644.f.cascadeSplits.x;
    }
    else
    {
        _845 = _837;
    }
    if (_845)
    {
        vi++;
    }
    bool _852 = count > 2u;
    bool _859;
    if (_852)
    {
        _859 = zd > v_644.f.cascadeSplits.y;
    }
    else
    {
        _859 = _852;
    }
    if (_859)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * (((device float*)&v_758.lights[li].shadow)[0u] * ((device float*)&v_874.views[vi].params)[0u]));
    float4 c = v_874.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _906 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _913;
    if (!_906)
    {
        _913 = c.z > 1.0;
    }
    else
    {
        _913 = _906;
    }
    if (_913)
    {
        return wide;
    }
    float4 r = v_874.views[vi].atlasRect;
    float t = v_644.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_644.f.aoParams.y > 0.75)
    {
        float3 _968 = float3(uv, c.z);
        float _979 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _968.xy, _968.z), fade * ((device float*)&v_758.lights[li].spot)[3u]));
        return _979;
    }
    float s = 0.0;
    float3 _995 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _995.xy, _995.z);
    float3 _1011 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1011.xy, _1011.z);
    float3 _1028 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1028.xy, _1028.z);
    float3 _1044 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1044.xy, _1044.z);
    float _1058 = mix(wide, s * 0.25, fade * ((device float*)&v_758.lights[li].spot)[3u]);
    return _1058;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 glassSky(thread const float3& R, constant NxFrameBlock& v_644)
{
    float h = ((0.0900000035762786865234375 + (0.017999999225139617919921875 * sin((R.x * 9.0) + 1.2999999523162841796875))) + (0.01200000010430812835693359375 * sin(R.z * 14.0))) + (0.006000000052154064178466796875 * sin((R.x - R.z) * 41.0));
    float param = R.y;
    float3 s = mix(v_644.f.skyHorizon.xyz, v_644.f.skyZenith.xyz, float3(saturate0(param))) * v_644.f.skyZenith.w;
    float param_1 = dot(R, v_644.f.sunDir.xyz);
    float g = saturate0(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (v_644.f.sunColor.xyz * ((0.100000001490116119384765625 * g) + (0.449999988079071044921875 * pow(g, 24.0))));
    return mix(s * 0.2199999988079071044921875, s, float3(smoothstep(h - 0.0500000007450580596923828125, h + 0.0500000007450580596923828125, R.y)));
}

fragment fs_lite_ground_out fs_lite_ground(fs_lite_ground_in in [[stage_in]], constant NxFrameBlock& v_644 [[buffer(1)]], const device NxInstances& _1192 [[buffer(2)]], const device NxMaterials& _1204 [[buffer(3)]], const device NxLights& v_758 [[buffer(5)]], const device NxShadowViews& v_874 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tRough [[texture(3)]], texture2d<float> tAO [[texture(4)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_ground_out out = {};
    uint mi = ((device uint*)&_1192.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_1204.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_1204.materials[mi].flags)[1u];
    float4 xf = _1204.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, uv1);
    float4 road = tMetal.sample(smp, uv1);
    float2 gq = in.vWorldPos.xz;
    float bump = 0.0;
    float4 g1 = tEmissive.sample(smp, (gq * 0.20999999344348907470703125));
    float4 g2 = tEmissive.sample(smp, ((gq * 0.0309999994933605194091796875) + float2(0.37000000476837158203125)));
    float steep = smoothstep(0.949999988079071044921875, 0.839999973773956298828125, in.vNormal.y);
    float3 gx = dfdx(in.vWorldPos) * 0.12999999523162841796875;
    float3 gy = dfdy(in.vWorldPos) * 0.12999999523162841796875;
    float3 gp = in.vWorldPos * 0.12999999523162841796875;
    if (steep > 0.0)
    {
        float e = smoothstep(0.3499999940395355224609375, 0.64999997615814208984375, abs(in.vNormal.x) / ((abs(in.vNormal.x) + abs(in.vNormal.z)) + 9.9999997473787516355514526367188e-05));
        g1 = mix(g1, mix(tEmissive.sample(smp, gp.xy, gradient2d(gx.xy, gy.xy)), tEmissive.sample(smp, gp.zy, gradient2d(gx.zy, gy.zy)), float4(e)), float4(steep));
    }
    float4 w = fast::max(float4(0.0), float4(1.0) - abs(float4(base.w * 3.0) - float4(0.0, 1.0, 2.0, 3.0)));
    float away = smoothstep(25.0, 110.0, length(v_644.f.cameraPos.xyz - in.vWorldPos));
    float param = (base.y - 0.2199999988079071044921875) * 1.7000000476837158203125;
    float t = saturate0(param);
    bool _1369 = t > 0.0;
    bool _1375;
    if (_1369)
    {
        _1375 = base.w < 0.800000011920928955078125;
    }
    else
    {
        _1375 = _1369;
    }
    bool _1384;
    if (_1375)
    {
        _1384 = base.z > (base.x * 0.86000001430511474609375);
    }
    else
    {
        _1384 = _1375;
    }
    if (_1384)
    {
        t = smoothstep(0.23999999463558197021484375, 0.439999997615814208984375, ((t + (0.550000011920928955078125 * smoothstep(0.930000007152557373046875, 0.98500001430511474609375, in.vNormal.y))) + ((g2.z - 0.5) * 1.5)) + ((g1.z - 0.5) * 0.60000002384185791015625));
        float4 _1408 = base;
        float _1420 = base.z;
        float _1422 = base.x;
        float3 _1426 = mix(_1408.xyz, mix(float3(0.20000000298023223876953125, 0.185000002384185791015625, 0.16500000655651092529296875), float3(0.800000011920928955078125, 0.85000002384185791015625, 0.920000016689300537109375), float3(t)), float3(smoothstep(0.86000001430511474609375, 0.949999988079071044921875, _1420 / _1422)));
        base.x = _1426.x;
        base.y = _1426.y;
        base.z = _1426.z;
        if (t < 0.5)
        {
            w = float4(0.0, 0.0, 1.0, 0.0);
        }
    }
    float white = smoothstep(0.5, 0.7200000286102294921875, base.y);
    float2 dx = dfdx(gq) * 0.37999999523162841796875;
    float2 dy = dfdy(gq) * 0.37999999523162841796875;
    float2 sq = gq * 0.37999999523162841796875;
    bool _1458 = road.z < 0.25;
    bool _1464;
    if (_1458)
    {
        _1464 = road.x < 0.89999997615814208984375;
    }
    else
    {
        _1464 = _1458;
    }
    bool dirt = _1464;
    float4 lawn = float4(0.25);
    float4 soil = float4(0.25, 0.25, 0.25, 0.4000000059604644775390625);
    float3 street = float3(0.25);
    if (w.x > 0.0)
    {
        lawn = tNormal.sample(smp, sq, gradient2d(dx, dy));
    }
    if ((w.y > 0.0) || dirt)
    {
        soil = tRough.sample(smp, ((sq * 0.920000016689300537109375) + float2(0.300000011920928955078125)), gradient2d(dx * 0.920000016689300537109375, dy * 0.920000016689300537109375));
    }
    bool _1507 = w.w > 0.0;
    bool _1514;
    if (!_1507)
    {
        _1514 = road.x < 0.89999997615814208984375;
    }
    else
    {
        _1514 = _1507;
    }
    bool _1521;
    if (!_1514)
    {
        _1521 = base.x > 0.449999988079071044921875;
    }
    else
    {
        _1521 = _1514;
    }
    if (_1521)
    {
        street = tAO.sample(smp, sq, gradient2d(dx, dy)).xyz;
    }
    bool _1535 = w.x > 0.0;
    bool _1541;
    if (_1535)
    {
        _1541 = w.y > 0.0;
    }
    else
    {
        _1541 = _1535;
    }
    if (_1541)
    {
        float t_1 = smoothstep(0.300000011920928955078125, 0.699999988079071044921875, (w.x + (((lawn.w - soil.w) * 0.89999997615814208984375) * (1.0 - (0.699999988079071044921875 * away)))) + ((g2.x - 0.5) * 0.800000011920928955078125));
        float d = (4.0 * w.x) * w.y;
        float4 _1584 = base;
        float3 _1586 = _1584.xyz * mix(float3(1.0), mix(float3(1.2200000286102294921875, 0.959999978542327880859375, 0.920000016689300537109375), float3(0.800000011920928955078125, 1.0499999523162841796875, 0.7200000286102294921875), float3(t_1)), float3(d));
        base.x = _1586.x;
        base.y = _1586.y;
        base.z = _1586.z;
        w.x = t_1;
        w.y = 1.0 - t_1;
    }
    float dune = (smoothstep(0.37999999523162841796875, 0.550000011920928955078125, base.x) * w.y) * (1.0 - smoothstep(0.800000011920928955078125, 0.949999988079071044921875, base.z / fast::max(base.x, 0.00999999977648258209228515625)));
    float3 near = (((lawn.xyz * float3(3.349999904632568359375, 3.5499999523162841796875, 3.7000000476837158203125)) * w.x) + (mix(soil.xyz * 4.0, float3(street.z * 4.0), float3(0.800000011920928955078125 * dune)) * w.y)) + float3((mix(2.0 * g1.z, 1.0, 0.60000002384185791015625 * away) * w.z) + ((4.0 * street.y) * w.w));
    float large = mix(1.0, 2.0 * dot(g2, w), 0.3400000035762786865234375 + (0.20000000298023223876953125 * w.x));
    float param_1 = large * 0.5;
    float4 _1691 = base;
    float3 _1693 = _1691.xyz * mix(float3(1.0), mix(float3(0.839999973773956298828125, 0.959999978542327880859375, 1.10000002384185791015625), float3(1.13999998569488525390625, 1.03999996185302734375, 0.839999973773956298828125), float3(saturate0(param_1))), float3((0.800000011920928955078125 * (1.0 - white)) * (w.x + (0.5 * w.y))));
    base.x = _1693.x;
    base.y = _1693.y;
    base.z = _1693.z;
    bump = ((((g1.z * 0.5) * w.z) + (((soil.w * 0.04500000178813934326171875) * w.y) * (1.0 - dune))) * (1.0 - away)) * (1.0 - (0.800000011920928955078125 * white));
    float4 _1731 = base;
    float3 _1733 = _1731.xyz * mix(near * large, float3(1.0), float3(0.86000001430511474609375 * white));
    base.x = _1733.x;
    base.y = _1733.y;
    base.z = _1733.z;
    float4 _1740 = base;
    float4 _1742 = base;
    float3 _1750 = mix(_1740.xyz, _1742.xyz * float3(0.939999997615814208984375, 0.980000019073486328125, 1.059999942779541015625), float3(white));
    base.x = _1750.x;
    base.y = _1750.y;
    base.z = _1750.z;
    if (w.w > 0.800000011920928955078125)
    {
        float2 t_2 = abs(fract(gq * 0.5) - float2(0.5));
        float a2 = fast::max(fwidth(gq.x) + fwidth(gq.y), 0.01200000010430812835693359375);
        float4 _1807 = base;
        float3 _1809 = _1807.xyz * ((1.0 - (((0.3400000035762786865234375 * smoothstep(0.4939999878406524658203125 - a2, 0.495999991893768310546875, fast::max(t_2.x, t_2.y))) * (1.0 - away)) * smoothstep(0.800000011920928955078125, 0.949999988079071044921875, w.w))) * (0.939999997615814208984375 + (0.119999997317790985107421875 * fract(dot(floor(gq * 0.5), float2(0.37000000476837158203125, 0.61000001430511474609375))))));
        base.x = _1809.x;
        base.y = _1809.y;
        base.z = _1809.z;
    }
    if (road.x < 0.560000002384185791015625)
    {
        bump *= 0.3499999940395355224609375;
    }
    if (road.x < 0.89999997615814208984375)
    {
        float e_1 = (road.x - 0.5) * 16.0;
        float x = (road.y - 0.5) * 16.0;
        float aa = fast::max(fwidth(e_1), 0.0500000007450580596923828125);
        float h = soil.w - 0.5;
        if (road.z < 0.25)
        {
            float k = smoothstep(0.699999988079071044921875, -0.5, e_1 + (h * 2.2000000476837158203125));
            float4 _1858 = base;
            float3 _1883 = mix(_1858.xyz, ((float3(0.2150000035762786865234375, 0.1500000059604644775390625, 0.092000000178813934326171875) * (soil.xyz * 4.0)) * (0.75 + (0.5 * g2.y))) * (1.0 - (0.2199999988079071044921875 * smoothstep(0.3499999940395355224609375, 0.0, abs(abs(x) - 0.75)))), float3(k));
            base.x = _1883.x;
            base.y = _1883.y;
            base.z = _1883.z;
        }
        else
        {
            float3 stone = (float3(0.36000001430511474609375, 0.3499999940395355224609375, 0.324999988079071044921875) * (4.0 * street.y)) * (0.85000002384185791015625 + (0.300000011920928955078125 * g2.w));
            if (road.z > 0.75)
            {
                float4 _1909 = base;
                float3 _1925 = mix(_1909.xyz, stone * ((e_1 < 0.1599999964237213134765625) ? 1.25 : 1.0), float3(smoothstep(aa, -aa, e_1 - 2.2999999523162841796875)));
                base.x = _1925.x;
                base.y = _1925.y;
                base.z = _1925.z;
                float2 t_3 = abs(fract(gq * 0.83329999446868896484375) - float2(0.5));
                if (e_1 > 0.180000007152557373046875)
                {
                    float4 _1957 = base;
                    float3 _1959 = _1957.xyz * (1.0 - ((0.300000011920928955078125 * smoothstep(0.48199999332427978515625, 0.495999991893768310546875, fast::max(t_3.x, t_3.y))) * (1.0 - away)));
                    base.x = _1959.x;
                    base.y = _1959.y;
                    base.z = _1959.z;
                }
            }
            else
            {
                float4 _1967 = base;
                float3 _1981 = mix(_1967.xyz, float3(0.20000000298023223876953125, 0.16500000655651092529296875, 0.119999997317790985107421875) * (0.60000002384185791015625 + (0.800000011920928955078125 * g2.y)), float3(0.75 * smoothstep(0.89999997615814208984375, 0.0, e_1 + h)));
                base.x = _1981.x;
                base.y = _1981.y;
                base.z = _1981.z;
            }
            float3 tar = (float3(0.06800000369548797607421875, 0.06800000369548797607421875, 0.071000002324581146240234375) * (4.0 * street.x)) * (0.75 + (0.5 * g2.w));
            tar *= (1.0 - (((0.4199999868869781494140625 * smoothstep(0.02199999988079071044921875, 0.0040000001899898052215576171875, abs(g2.y - 0.4699999988079071044921875))) + (0.300000011920928955078125 * smoothstep(0.62000000476837158203125, 0.699999988079071044921875, g2.x))) * (1.0 - away)));
            float s = 0.054999999701976776123046875 + (0.5 * aa);
            float _2028;
            if (road.z > 0.75)
            {
                _2028 = 0.0;
            }
            else
            {
                _2028 = smoothstep(s + (aa * 0.5), s - (aa * 0.5), abs(e_1 + 0.319999992847442626953125));
            }
            float line = _2028;
            float dash = smoothstep(s + (aa * 0.5), s - (aa * 0.5), abs(x)) * step(fract(dot(in.vWorldPos.xz, float2(0.1599999964237213134765625))), 0.5);
            tar = mix(tar, float3(0.550000011920928955078125, 0.5299999713897705078125, 0.4699999988079071044921875), float3(((fast::max(line, dash) * road.w) * fast::min(1.0, 0.10999999940395355224609375 / s)) * 0.85000002384185791015625));
            float4 _2082 = base;
            float3 _2091 = mix(_2082.xyz, tar, float3(smoothstep(aa, -aa, e_1)));
            base.x = _2091.x;
            base.y = _2091.y;
            base.z = _2091.z;
        }
    }
    base.w = 1.0;
    float4 mr = _1204.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    metallic = 0.0;
    rough = 0.949999988079071044921875;
    float3 emissive = float3(0.0);
    float4 em = float4(0.0);
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    if (!(v_644.f.aoParams.y > 0.75))
    {
        float3 px = dfdx(in.vWorldPos);
        float3 py = dfdy(in.vWorldPos);
        float3 g0 = fast::normalize(in.vNormal);
        float3 r1 = cross(py, g0);
        float3 r2 = cross(g0, px);
        float det = dot(px, r1);
        float hx = dfdx(bump);
        float hy = dfdy(bump);
        float3 gr = (((r1 * hx) + (r2 * hy)) / float3(abs(det) + 1.0000000116860974230803549289703e-07)) * sign(det);
        float gl = length(gr);
        N = fast::normalize(g0 - (gr * fast::min(1.0, 0.75 / fast::max(gl, 9.9999997473787516355514526367188e-05))));
    }
    float3 toEye = v_644.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    bool _2203 = ((flags & 8u) != 0u) && false;
    bool _2210;
    if (_2203)
    {
        _2210 = !(v_644.f.aoParams.y > 0.75);
    }
    else
    {
        _2210 = _2203;
    }
    if (_2210)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _2241 = nt;
        float2 _2243 = _2241.xy * mr.w;
        nt.x = _2243.x;
        nt.y = _2243.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        out.outColor = float4(base.xyz + emissive, 1.0);
        if (in.vUV1.y > 0.0)
        {
            float3 sky0 = mix(v_644.f.groundColor.xyz, v_644.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_644.f.skyZenith.w;
            float3 param_2 = base.xyz;
            float3 param_3 = in.vTangent.xyz;
            float2 param_4 = in.vUV1;
            float param_5 = rough;
            float3 param_6 = in.vWorldPos;
            float3 param_7 = toEye / float3(dist);
            float3 param_8 = sky0;
            float3 _2332 = nxInterior(param_2, param_3, param_4, param_5, param_6, param_7, param_8);
            float3 _2344 = _2332 + ((((base.xyz * 0.300000011920928955078125) + float3(0.0199999995529651641845703125)) * sky0) * smoothstep(10.0, 40.0, dist));
            out.outColor.x = _2344.x;
            out.outColor.y = _2344.y;
            out.outColor.z = _2344.z;
            float dens = v_644.f.fogColor.w;
            float fd = dist - v_644.f.fogParams.z;
            if ((dens > 0.0) && (fd > 0.0))
            {
                float k_1 = fast::max(v_644.f.fogParams.x, 9.9999997473787516355514526367188e-05);
                float dh = k_1 * (in.vWorldPos.y - v_644.f.cameraPos.y);
                float e0 = exp((-k_1) * (v_644.f.cameraPos.y - v_644.f.fogParams.y));
                float _2396;
                if (abs(dh) > 0.001000000047497451305389404296875)
                {
                    _2396 = (e0 * (1.0 - exp(-dh))) / dh;
                }
                else
                {
                    _2396 = e0;
                }
                float fh = _2396;
                float4 _2410 = out.outColor;
                float3 _2428 = mix(_2410.xyz, v_644.f.fogColor.xyz, float3(fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_644.f.fogParams.w)));
                out.outColor.x = _2428.x;
                out.outColor.y = _2428.y;
                out.outColor.z = _2428.z;
            }
        }
        return out;
    }
    bool glass = rough < 0.100000001490116119384765625;
    if (mr.z <= 0.0)
    {
        float param_9 = dot(N, V);
        float NoV = saturate0(param_9);
        float fr = 1.0 - NoV;
        fr *= fr;
        fr *= fr;
        float3 li = mix(v_644.f.groundColor.xyz, v_644.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_644.f.skyZenith.w;
        for (uint i = 0u; i < min(v_644.f.counts.x, 2u); i++)
        {
            float param_10 = -dot(N, v_758.lights[i].directionType.xyz);
            li += (v_758.lights[i].color.xyz * (saturate0(param_10) * 0.3183098733425140380859375));
        }
        float3 col = (base.xyz * li) + emissive;
        if (rough < 0.60000002384185791015625)
        {
            float3 param_11 = reflect(-V, N);
            col += (skyAt(param_11, v_644) * ((0.070000000298023223876953125 + (0.930000007152557373046875 * fr)) * (1.0 - rough)));
        }
        float dens_1 = v_644.f.fogColor.w;
        float fd_1 = dist - v_644.f.fogParams.z;
        if ((dens_1 > 0.0) && (fd_1 > 0.0))
        {
            float k_2 = fast::max(v_644.f.fogParams.x, 9.9999997473787516355514526367188e-05);
            float dh_1 = k_2 * (in.vWorldPos.y - v_644.f.cameraPos.y);
            float e0_1 = exp((-k_2) * (v_644.f.cameraPos.y - v_644.f.fogParams.y));
            float _2574;
            if (abs(dh_1) > 0.001000000047497451305389404296875)
            {
                _2574 = (e0_1 * (1.0 - exp(-dh_1))) / dh_1;
            }
            else
            {
                _2574 = e0_1;
            }
            float fh_1 = _2574;
            float param_12 = -dot(V, v_644.f.sunDir.xyz);
            float s_1 = saturate0(param_12);
            s_1 *= s_1;
            s_1 *= s_1;
            s_1 *= s_1;
            col = mix(col, v_644.f.fogColor.xyz + ((v_644.f.sunColor.xyz * s_1) * 0.1500000059604644775390625), float3(fast::min(1.0 - exp(((-dens_1) * fd_1) * fast::max(fh_1, 0.0)), v_644.f.fogParams.w)));
        }
        out.outColor = float4(col, 1.0);
        return out;
    }
    if ((flags & 1024u) != 0u)
    {
        float3 T_1 = fast::normalize(in.vTangent.xyz);
        float3 W = fast::normalize(in.vNormal);
        float2 param_13 = uv0;
        float3 param_14 = W;
        float3 param_15 = T_1;
        float3 param_16 = toEye / float3(dist);
        float param_17 = em.w;
        float3 param_18 = mix(v_644.f.groundColor.xyz, v_644.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_644.f.skyZenith.w;
        float3 param_19 = _1204.materials[mi].baseColor.xyz;
        float2 param_20;
        float3 _2683 = nxRoom(tBase, smp, param_13, param_14, param_15, param_16, param_17, param_18, param_19, param_20);
        float2 tilt = param_20;
        emissive = _2683;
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
    float NoV_1 = saturate0(param_22);
    float fr_1 = 1.0 - NoV_1;
    fr_1 *= fr_1;
    fr_1 *= fr_1;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    uint dirs = min(v_644.f.counts.x, 2u);
    for (uint i_1 = 0u; i_1 < dirs; i_1++)
    {
        float3 L = -v_758.lights[i_1].directionType.xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0)
        {
            continue;
        }
        uint param_23 = i_1;
        float3 param_24 = in.vNormal;
        float3 rad = v_758.lights[i_1].color.xyz * (NoL * sunShadow(param_23, param_24, v_644, in.vWorldPos, tSunMap, smp, v_758, in.vViewDepth, gl_FragCoord, v_874, tAtlas, cmp));
        lit += (rad * 0.3183098733425140380859375);
        bool _2788 = rough < 0.800000011920928955078125;
        bool _2795;
        if (_2788)
        {
            _2795 = !(v_644.f.aoParams.y > 0.75);
        }
        else
        {
            _2795 = _2788;
        }
        if (_2795)
        {
            float3 H = fast::normalize(V + L);
            float param_25 = dot(N, H);
            float NoH = saturate0(param_25);
            float param_26 = dot(V, H);
            float VoH = saturate0(param_26);
            float a = fast::max(rough * rough, 0.01200000010430812835693359375);
            float d_1 = ((((NoH * a) * a) - NoH) * NoH) + 1.0;
            spec += (((f0 + ((float3(1.0) - f0) * pow(1.0 - VoH, 5.0))) * fast::min((((a * a) / ((3.1415927410125732421875 * d_1) * d_1)) * 0.25) / mix(NoL * NoV_1, 1.0, 0.25 + (0.75 * rough)), 64.0)) * rad);
        }
    }
    uint n = ((device uint*)&_1192.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k_3 = 0u; k_3 < n; k_3++)
    {
        uint li_1 = (((device uint*)&_1192.inst[in.vInstance].lights)[k_3 >> uint(2)] >> ((k_3 & 3u) * 8u)) & 255u;
        float3 d_2 = v_758.lights[li_1].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_2, d_2);
        float rg = ((device float*)&v_758.lights[li_1].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x_1 = d2 / (rg * rg);
        float w_1 = 1.0 - (x_1 * x_1);
        float param_27 = dot(N, d_2) * rsqrt(d2);
        float att = ((w_1 * w_1) / (d2 + 1.0)) * saturate0(param_27);
        if (uint(((device float*)&v_758.lights[li_1].directionType)[3u]) == 2u)
        {
            float param_28 = dot((-d_2) * rsqrt(d2), v_758.lights[li_1].directionType.xyz);
            float param_29 = ((device float*)&v_758.lights[li_1].spot)[0u];
            float param_30 = ((device float*)&v_758.lights[li_1].spot)[1u];
            att *= spotAttenuation(param_28, param_29, param_30);
        }
        if (glass && (rg > 20.0))
        {
            float a_1 = fast::max(dot(reflect(-V, N), d_2) * rsqrt(d2), 0.0);
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            spec += (v_758.lights[li_1].color.xyz * ((((((0.0500000007450580596923828125 * w_1) * w_1) / ((d2 * 0.0500000007450580596923828125) + 1.0)) * a_1) * a_1) * a_1));
        }
        lit += (v_758.lights[li_1].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 amb = mix(v_644.f.groundColor.xyz, v_644.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_644.f.skyZenith.w;
    float3 col_1 = ((diffuse * (lit + amb)) + spec) + emissive;
    if (rough >= 0.60000002384185791015625)
    {
        col_1 += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr_1 * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _3090;
        if (glass)
        {
            float3 param_31 = R;
            _3090 = glassSky(param_31, v_644);
        }
        else
        {
            float3 param_32 = R;
            _3090 = skyAt(param_32, v_644);
        }
        col_1 += (_3090 * (f0 + (((float3(1.0) - f0) * fr_1) * (1.0 - rough))));
    }
    float dens_2 = v_644.f.fogColor.w;
    float fd_2 = dist - v_644.f.fogParams.z;
    if ((dens_2 > 0.0) && (fd_2 > 0.0))
    {
        float k_4 = fast::max(v_644.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_644.f.cameraPos.y - v_644.f.fogParams.y;
        float dh_2 = k_4 * (in.vWorldPos.y - v_644.f.cameraPos.y);
        float e0_2 = exp((-k_4) * h0);
        float _3157;
        if (abs(dh_2) > 0.001000000047497451305389404296875)
        {
            _3157 = (e0_2 * (1.0 - exp(-dh_2))) / dh_2;
        }
        else
        {
            _3157 = e0_2;
        }
        float fh_2 = _3157;
        float amount = fast::min(1.0 - exp(((-dens_2) * fd_2) * fast::max(fh_2, 0.0)), v_644.f.fogParams.w);
        float param_33 = -dot(V, v_644.f.sunDir.xyz);
        float s_2 = saturate0(param_33);
        s_2 *= s_2;
        s_2 *= s_2;
        s_2 *= s_2;
        col_1 = mix(col_1, (v_644.f.fogColor.xyz + ((v_644.f.sunColor.xyz * s_2) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col_1, alpha);
    return out;
}

