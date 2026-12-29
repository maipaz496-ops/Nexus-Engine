// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_ARM. Do not edit.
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

struct fs_lite_arm_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_arm_in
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
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_641)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _1089 = mix(v_641.f.groundColor.xyz, mix(v_641.f.skyHorizon.xyz, v_641.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_641.f.skyZenith.w;
    return _1089;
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
    float _349 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0;
    float _353 = roomHash(param_2, param_3);
    tilt = (float2(_349, _353) - float2(0.5)) * 0.02199999988079071044921875;
    float2 param_4 = key;
    float param_5 = 3.0;
    float _364 = roomHash(param_4, param_5);
    float r1 = _364;
    float2 param_6 = key;
    float param_7 = 4.0;
    float _369 = roomHash(param_6, param_7);
    float r2 = _369;
    float2 param_8 = key;
    float param_9 = 5.0;
    float _375 = roomHash(param_8, param_9);
    float r3 = _375;
    float2 param_10 = key;
    float param_11 = 6.0;
    float _381 = roomHash(param_10, param_11);
    float r4 = _381;
    float3 d = float3((-dot(V, T)) / 3.0, V.y / 3.400000095367431640625, fast::max(dot(V, N), 0.02999999932944774627685546875) / 4.5);
    if (r3 > 0.5)
    {
        p.x = 1.0 - p.x;
        d.x = -d.x;
    }
    float3 _411 = d;
    float3 _415 = d;
    float2 _420 = select(_411.xy, float2(9.9999997473787516355514526367188e-06), abs(_415.xy) < float2(9.9999997473787516355514526367188e-06));
    d.x = _420.x;
    d.y = _420.y;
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
float sunFar(thread const float3& N, constant NxFrameBlock& v_641, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_641.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_641.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_641.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _707 = m;
    float3 _709 = _707.xyz * 40.0;
    m.x = _709.x;
    m.y = _709.y;
    m.z = _709.z;
    float _745 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _745;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_641, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_755, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_871, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_755.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_755.lights[li].shadow)[2u]);
    float _771;
    if (li == 0u)
    {
        float3 param = N;
        _771 = sunFar(param, v_641, vWorldPos, tSunMap, smp);
    }
    else
    {
        _771 = 1.0;
    }
    float wide = _771;
    bool _783 = (first < 0) || (count == 0u);
    bool _792;
    if (!_783)
    {
        _792 = v_641.f.counts.z == 0u;
    }
    else
    {
        _792 = _783;
    }
    if (_792)
    {
        return wide;
    }
    float param_1 = (v_641.f.shadowParams.w - vViewDepth) / (v_641.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _834 = count > 1u;
    bool _842;
    if (_834)
    {
        _842 = zd > v_641.f.cascadeSplits.x;
    }
    else
    {
        _842 = _834;
    }
    if (_842)
    {
        vi++;
    }
    bool _849 = count > 2u;
    bool _856;
    if (_849)
    {
        _856 = zd > v_641.f.cascadeSplits.y;
    }
    else
    {
        _856 = _849;
    }
    if (_856)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_755.lights[li].shadow)[0u] * ((device float*)&v_871.views[vi].params)[0u]) * 1.0));
    float4 c = v_871.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _904 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _911;
    if (!_904)
    {
        _911 = c.z > 1.0;
    }
    else
    {
        _911 = _904;
    }
    if (_911)
    {
        return wide;
    }
    float4 r = v_871.views[vi].atlasRect;
    float t = v_641.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_641.f.aoParams.y > 0.75)
    {
        float3 _966 = float3(uv, c.z);
        float _977 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _966.xy, _966.z), fade * ((device float*)&v_755.lights[li].spot)[3u]));
        return _977;
    }
    float s = 0.0;
    float3 _993 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _993.xy, _993.z);
    float3 _1009 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1009.xy, _1009.z);
    float3 _1026 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1026.xy, _1026.z);
    float3 _1042 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _1042.xy, _1042.z);
    float _1056 = mix(wide, s * 0.25, fade * ((device float*)&v_755.lights[li].spot)[3u]);
    return _1056;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

fragment fs_lite_arm_out fs_lite_arm(fs_lite_arm_in in [[stage_in]], constant NxFrameBlock& v_641 [[buffer(1)]], const device NxInstances& _1098 [[buffer(2)]], const device NxMaterials& _1110 [[buffer(3)]], const device NxLights& v_755 [[buffer(5)]], const device NxShadowViews& v_871 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_arm_out out = {};
    uint mi = ((device uint*)&_1098.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_1110.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_1110.materials[mi].flags)[1u];
    float4 xf = _1110.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _1110.materials[mi].baseColor;
    if (((device float*)&_1110.materials[mi].aoClip)[2u] > 0.5)
    {
        float2 q = in.vUV1;
        float a = tEmissive.sample(smp, ((q * 0.0430000014603137969970703125) + float2(0.12999999523162841796875))).w;
        float b = tEmissive.sample(smp, (q * float2(0.189999997615814208984375, 0.01200000010430812835693359375))).w;
        float _1196;
        if (v_641.f.aoParams.y > 0.75)
        {
            _1196 = 0.5;
        }
        else
        {
            _1196 = tEmissive.sample(smp, (q * 0.310000002384185791015625)).x;
        }
        float c = _1196;
        float4 _1224 = base;
        float3 _1226 = _1224.xyz * fast::clamp(((1.0 + ((a - 0.5) * 0.89999997615814208984375)) + ((b - 0.5) * 0.800000011920928955078125)) + ((c - 0.5) * 0.4000000059604644775390625), 0.62000000476837158203125, 1.2799999713897705078125);
        base.x = _1226.x;
        base.y = _1226.y;
        base.z = _1226.z;
        if (abs(in.vNormal.y) < 0.5)
        {
            float4 _1248 = base;
            float3 _1250 = _1248.xyz * (0.800000011920928955078125 + (0.20000000298023223876953125 * smoothstep(0.0, 2.2000000476837158203125, -q.y)));
            base.x = _1250.x;
            base.y = _1250.y;
            base.z = _1250.z;
        }
        else
        {
            bool _1260 = in.vNormal.y > 0.300000011920928955078125;
            bool _1267;
            if (_1260)
            {
                _1267 = in.vNormal.y < 0.9700000286102294921875;
            }
            else
            {
                _1267 = _1260;
            }
            if (_1267)
            {
                float4 _1279 = base;
                float3 _1281 = _1279.xyz * mix(0.86000001430511474609375, 1.08000004291534423828125, smoothstep(0.100000001490116119384765625, 0.5, abs(fract(q.y * 2.599999904632568359375) - 0.5)));
                base.x = _1281.x;
                base.y = _1281.y;
                base.z = _1281.z;
            }
        }
    }
    float4 mr = _1110.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    float3 orm = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
    float shutIn = 1.0 - orm.x;
    rough *= orm.y;
    metallic *= orm.z;
    float3 emissive = float3(0.0);
    float4 em = _1110.materials[mi].emissive;
    if (em.w > 0.0)
    {
        float g = dot(base.xyz, float3(0.300000011920928955078125, 0.550000011920928955078125, 0.1500000059604644775390625));
        float on = 0.89999997615814208984375 * smoothstep(0.62000000476837158203125, 0.300000011920928955078125, metallic * (1.0 - rough));
        float4 _1350 = base;
        float3 _1361 = mix(_1350.xyz, em.xyz * (0.300000011920928955078125 + (2.599999904632568359375 * sqrt(g))), float3(on));
        base.x = _1361.x;
        base.y = _1361.y;
        base.z = _1361.z;
        metallic = mix(metallic, em.w - 1.0, on);
        rough = mix(rough, rough * 0.62000000476837158203125, on);
    }
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = v_641.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    bool _1409 = ((flags & 8u) != 0u) && true;
    bool _1416;
    if (_1409)
    {
        _1416 = !(v_641.f.aoParams.y > 0.75);
    }
    else
    {
        _1416 = _1409;
    }
    if (_1416)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1448 = nt;
        float2 _1450 = _1448.xy * mr.w;
        nt.x = _1450.x;
        nt.y = _1450.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        out.outColor = float4(base.xyz + emissive, 1.0);
        if (in.vUV1.y > 0.0)
        {
            float3 sky0 = mix(v_641.f.groundColor.xyz, v_641.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_641.f.skyZenith.w;
            float3 param = base.xyz;
            float3 param_1 = in.vTangent.xyz;
            float2 param_2 = in.vUV1;
            float param_3 = rough;
            float3 param_4 = in.vWorldPos;
            float3 param_5 = toEye / float3(dist);
            float3 param_6 = sky0;
            float3 _1540 = nxInterior(param, param_1, param_2, param_3, param_4, param_5, param_6);
            float3 _1552 = _1540 + ((((base.xyz * 0.300000011920928955078125) + float3(0.0199999995529651641845703125)) * sky0) * smoothstep(10.0, 40.0, dist));
            out.outColor.x = _1552.x;
            out.outColor.y = _1552.y;
            out.outColor.z = _1552.z;
            float dens = v_641.f.fogColor.w;
            float fd = dist - v_641.f.fogParams.z;
            if ((dens > 0.0) && (fd > 0.0))
            {
                float k = fast::max(v_641.f.fogParams.x, 9.9999997473787516355514526367188e-05);
                float dh = k * (in.vWorldPos.y - v_641.f.cameraPos.y);
                float e0 = exp((-k) * (v_641.f.cameraPos.y - v_641.f.fogParams.y));
                float _1604;
                if (abs(dh) > 0.001000000047497451305389404296875)
                {
                    _1604 = (e0 * (1.0 - exp(-dh))) / dh;
                }
                else
                {
                    _1604 = e0;
                }
                float fh = _1604;
                float4 _1618 = out.outColor;
                float3 _1636 = mix(_1618.xyz, v_641.f.fogColor.xyz, float3(fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_641.f.fogParams.w)));
                out.outColor.x = _1636.x;
                out.outColor.y = _1636.y;
                out.outColor.z = _1636.z;
            }
        }
        return out;
    }
    bool glass = rough < 0.100000001490116119384765625;
    if (mr.z <= 0.0)
    {
        float param_7 = dot(N, V);
        float NoV = saturate0(param_7);
        float fr = 1.0 - NoV;
        fr *= fr;
        fr *= fr;
        float3 li = mix(v_641.f.groundColor.xyz, v_641.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_641.f.skyZenith.w;
        for (uint i = 0u; i < min(v_641.f.counts.x, 2u); i++)
        {
            float param_8 = -dot(N, v_755.lights[i].directionType.xyz);
            li += (v_755.lights[i].color.xyz * (saturate0(param_8) * 0.3183098733425140380859375));
        }
        float3 col = (base.xyz * li) + emissive;
        if (rough < 0.60000002384185791015625)
        {
            float3 param_9 = reflect(-V, N);
            col += (skyAt(param_9, v_641) * ((0.070000000298023223876953125 + (0.930000007152557373046875 * fr)) * (1.0 - rough)));
        }
        float dens_1 = v_641.f.fogColor.w;
        float fd_1 = dist - v_641.f.fogParams.z;
        if ((dens_1 > 0.0) && (fd_1 > 0.0))
        {
            float k_1 = fast::max(v_641.f.fogParams.x, 9.9999997473787516355514526367188e-05);
            float dh_1 = k_1 * (in.vWorldPos.y - v_641.f.cameraPos.y);
            float e0_1 = exp((-k_1) * (v_641.f.cameraPos.y - v_641.f.fogParams.y));
            float _1783;
            if (abs(dh_1) > 0.001000000047497451305389404296875)
            {
                _1783 = (e0_1 * (1.0 - exp(-dh_1))) / dh_1;
            }
            else
            {
                _1783 = e0_1;
            }
            float fh_1 = _1783;
            float param_10 = -dot(V, v_641.f.sunDir.xyz);
            float s = saturate0(param_10);
            s *= s;
            s *= s;
            s *= s;
            col = mix(col, v_641.f.fogColor.xyz + ((v_641.f.sunColor.xyz * s) * 0.1500000059604644775390625), float3(fast::min(1.0 - exp(((-dens_1) * fd_1) * fast::max(fh_1, 0.0)), v_641.f.fogParams.w)));
        }
        out.outColor = float4(col, 1.0);
        return out;
    }
    if ((flags & 1024u) != 0u)
    {
        float3 T_1 = fast::normalize(in.vTangent.xyz);
        float3 W = fast::normalize(in.vNormal);
        float2 param_11 = uv0;
        float3 param_12 = W;
        float3 param_13 = T_1;
        float3 param_14 = toEye / float3(dist);
        float param_15 = em.w;
        float3 param_16 = mix(v_641.f.groundColor.xyz, v_641.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_641.f.skyZenith.w;
        float3 param_17 = _1110.materials[mi].baseColor.xyz;
        float2 param_18;
        float3 _1893 = nxRoom(tBase, smp, param_11, param_12, param_13, param_14, param_15, param_16, param_17, param_18);
        float2 tilt = param_18;
        emissive = _1893;
        base.x = 0.0;
        base.y = 0.0;
        base.z = 0.0;
        N = fast::normalize((W + (T_1 * tilt.x)) + float3(0.0, tilt.y, 0.0));
    }
    float alpha = 1.0;
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param_19 = metallic;
    metallic = saturate0(param_19);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_20 = dot(N, V);
    float NoV_1 = saturate0(param_20);
    float fr_1 = 1.0 - NoV_1;
    fr_1 *= fr_1;
    fr_1 *= fr_1;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    uint dirs = min(v_641.f.counts.x, 2u);
    for (uint i_1 = 0u; i_1 < dirs; i_1++)
    {
        float3 L = -v_755.lights[i_1].directionType.xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0)
        {
            continue;
        }
        uint param_21 = i_1;
        float3 param_22 = in.vNormal;
        float3 rad = v_755.lights[i_1].color.xyz * (NoL * sunShadow(param_21, param_22, v_641, in.vWorldPos, tSunMap, smp, v_755, in.vViewDepth, gl_FragCoord, v_871, tAtlas, cmp));
        lit += (rad * 0.3183098733425140380859375);
        bool _1998 = rough < 0.800000011920928955078125;
        bool _2005;
        if (_1998)
        {
            _2005 = !(v_641.f.aoParams.y > 0.75);
        }
        else
        {
            _2005 = _1998;
        }
        if (_2005)
        {
            float3 H = fast::normalize(V + L);
            float param_23 = dot(N, H);
            float NoH = saturate0(param_23);
            float param_24 = dot(V, H);
            float VoH = saturate0(param_24);
            float a_1 = fast::max(rough * rough, 0.01200000010430812835693359375);
            float d = ((((NoH * a_1) * a_1) - NoH) * NoH) + 1.0;
            spec += (((f0 + ((float3(1.0) - f0) * pow(1.0 - VoH, 5.0))) * fast::min((((a_1 * a_1) / ((3.1415927410125732421875 * d) * d)) * 0.25) / mix(NoL * NoV_1, 1.0, 0.25 + (0.75 * rough)), 64.0)) * rad);
        }
    }
    uint n = ((device uint*)&_1098.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k_2 = 0u; k_2 < n; k_2++)
    {
        uint li_1 = (((device uint*)&_1098.inst[in.vInstance].lights)[k_2 >> uint(2)] >> ((k_2 & 3u) * 8u)) & 255u;
        float3 d_1 = v_755.lights[li_1].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_755.lights[li_1].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_25 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_25);
        if (uint(((device float*)&v_755.lights[li_1].directionType)[3u]) == 2u)
        {
            float param_26 = dot((-d_1) * rsqrt(d2), v_755.lights[li_1].directionType.xyz);
            float param_27 = ((device float*)&v_755.lights[li_1].spot)[0u];
            float param_28 = ((device float*)&v_755.lights[li_1].spot)[1u];
            att *= spotAttenuation(param_26, param_27, param_28);
        }
        if (glass && (rg > 20.0))
        {
            float a_2 = fast::max(dot(reflect(-V, N), d_1) * rsqrt(d2), 0.0);
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            spec += (v_755.lights[li_1].color.xyz * ((((((0.0500000007450580596923828125 * w) * w) / ((d2 * 0.0500000007450580596923828125) + 1.0)) * a_2) * a_2) * a_2));
        }
        lit += (v_755.lights[li_1].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 amb = mix(v_641.f.groundColor.xyz, v_641.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_641.f.skyZenith.w;
    float3 col_1 = ((diffuse * (lit + amb)) + spec) + emissive;
    float3 R = reflect(-V, N);
    float open_ = 1.0 - shutIn;
    float param_29 = (((open_ * open_) * 1.25) - 0.119999997317790985107421875) + ((0.5 * NoV_1) * open_);
    float so = saturate0(param_29);
    float4 q_1 = (float4(-1.0, -0.0274999998509883880615234375, -0.572000026702880859375, 0.02199999988079071044921875) * rough) + float4(1.0, 0.0425000004470348358154296875, 1.03999996185302734375, -0.039999999105930328369140625);
    float a4 = (fast::min(q_1.x * q_1.x, exp2((-9.27999973297119140625) * NoV_1)) * q_1.x) + q_1.y;
    float2 ab = (float2(-1.03999996185302734375, 1.03999996185302734375) * a4) + q_1.zw;
    float3 F = (f0 * ab.x) + float3(ab.y);
    float soft = 0.02999999932944774627685546875 + (0.550000011920928955078125 * rough);
    float line = 1.0 - smoothstep(0.0199999995529651641845703125, 0.100000001490116119384765625 + soft, abs(R.y - 0.0500000007450580596923828125));
    float3 param_30 = R;
    float3 env = skyAt(param_30, v_641) * (1.0 - ((0.62000000476837158203125 * line) * (1.0 - (0.60000002384185791015625 * rough))));
    env += (((env * smoothstep(0.3499999940395355224609375 - soft, 0.550000011920928955078125 + soft, R.y)) * 0.550000011920928955078125) * (1.0 - rough));
    float param_31 = dot(R, -v_641.f.sunDir.xyz);
    float sun = saturate0(param_31);
    sun *= sun;
    sun *= sun;
    env += (v_641.f.sunColor.xyz * (sun * (0.0199999995529651641845703125 + ((0.100000001490116119384765625 * (1.0 - rough)) * sun))));
    env = mix(env, amb, float3((rough * rough) * 0.75));
    col_1 -= ((diffuse * amb) * (shutIn * 0.75));
    col_1 += ((env * F) * so);
    if (rough < 0.100000001490116119384765625)
    {
        float3 param_32 = R;
        float param_33 = (NoV_1 * 1.39999997615814208984375) - 0.300000011920928955078125;
        col_1 += ((skyAt(param_32, v_641) * mix(float3(0.100000001490116119384765625, 0.0500000007450580596923828125, 0.300000011920928955078125), float3(0.0500000007450580596923828125, 0.2199999988079071044921875, 0.20000000298023223876953125), float3(saturate0(param_33)))) * (0.3499999940395355224609375 + fr_1));
    }
    float dens_2 = v_641.f.fogColor.w;
    float fd_2 = dist - v_641.f.fogParams.z;
    if ((dens_2 > 0.0) && (fd_2 > 0.0))
    {
        float k_3 = fast::max(v_641.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_641.f.cameraPos.y - v_641.f.fogParams.y;
        float dh_2 = k_3 * (in.vWorldPos.y - v_641.f.cameraPos.y);
        float e0_2 = exp((-k_3) * h0);
        float _2499;
        if (abs(dh_2) > 0.001000000047497451305389404296875)
        {
            _2499 = (e0_2 * (1.0 - exp(-dh_2))) / dh_2;
        }
        else
        {
            _2499 = e0_2;
        }
        float fh_2 = _2499;
        float amount = fast::min(1.0 - exp(((-dens_2) * fd_2) * fast::max(fh_2, 0.0)), v_641.f.fogParams.w);
        float param_34 = -dot(V, v_641.f.sunDir.xyz);
        float s_1 = saturate0(param_34);
        s_1 *= s_1;
        s_1 *= s_1;
        s_1 *= s_1;
        col_1 = mix(col_1, (v_641.f.fogColor.xyz + ((v_641.f.sunColor.xyz * s_1) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col_1, alpha);
    return out;
}

