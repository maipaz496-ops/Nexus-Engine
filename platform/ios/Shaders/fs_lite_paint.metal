// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_PAINT. Do not edit.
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

struct fs_lite_paint_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_paint_in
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
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_667)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _969 = mix(v_667.f.groundColor.xyz, mix(v_667.f.skyHorizon.xyz, v_667.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_667.f.skyZenith.w;
    return _969;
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
    float _345 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0;
    float _349 = roomHash(param_2, param_3);
    tilt = (float2(_345, _349) - float2(0.5)) * 0.02199999988079071044921875;
    float2 param_4 = key;
    float param_5 = 3.0;
    float _360 = roomHash(param_4, param_5);
    float r1 = _360;
    float2 param_6 = key;
    float param_7 = 4.0;
    float _365 = roomHash(param_6, param_7);
    float r2 = _365;
    float2 param_8 = key;
    float param_9 = 5.0;
    float _371 = roomHash(param_8, param_9);
    float r3 = _371;
    float2 param_10 = key;
    float param_11 = 6.0;
    float _377 = roomHash(param_10, param_11);
    float r4 = _377;
    float3 d = float3((-dot(V, T)) / 3.0, V.y / 3.400000095367431640625, fast::max(dot(V, N), 0.02999999932944774627685546875) / 4.5);
    if (r3 > 0.5)
    {
        p.x = 1.0 - p.x;
        d.x = -d.x;
    }
    float3 _407 = d;
    float3 _411 = d;
    float2 _416 = select(_407.xy, float2(9.9999997473787516355514526367188e-06), abs(_411.xy) < float2(9.9999997473787516355514526367188e-06));
    d.x = _416.x;
    d.y = _416.y;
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
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, const device NxLights& v_637, constant NxFrameBlock& v_667, thread float& vViewDepth, thread float4& gl_FragCoord, thread float3& vWorldPos, const device NxShadowViews& v_753, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_637.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_637.lights[li].shadow)[2u]);
    bool _656 = (first < 0) || (count == 0u);
    bool _673;
    if (!_656)
    {
        _673 = v_667.f.counts.z == 0u;
    }
    else
    {
        _673 = _656;
    }
    if (_673)
    {
        return 1.0;
    }
    float param = (v_667.f.shadowParams.w - vViewDepth) / (v_667.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param);
    if (fade <= 0.0)
    {
        return 1.0;
    }
    float2 param_1 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_1)));
    uint vi = uint(first);
    bool _714 = count > 1u;
    bool _722;
    if (_714)
    {
        _722 = zd > v_667.f.cascadeSplits.x;
    }
    else
    {
        _722 = _714;
    }
    if (_722)
    {
        vi++;
    }
    bool _729 = count > 2u;
    bool _736;
    if (_729)
    {
        _736 = zd > v_667.f.cascadeSplits.y;
    }
    else
    {
        _736 = _729;
    }
    if (_736)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * (((device float*)&v_637.lights[li].shadow)[0u] * ((device float*)&v_753.views[vi].params)[0u]));
    float4 c = v_753.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _786 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _793;
    if (!_786)
    {
        _793 = c.z > 1.0;
    }
    else
    {
        _793 = _786;
    }
    if (_793)
    {
        return 1.0;
    }
    float4 r = v_753.views[vi].atlasRect;
    float t = v_667.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_667.f.aoParams.y > 0.75)
    {
        float3 _847 = float3(uv, c.z);
        float _857 = mix(1.0, tAtlas.sample_compare(cmp, _847.xy, _847.z), fade * ((device float*)&v_637.lights[li].spot)[3u]);
        return _857;
    }
    float s = 0.0;
    float3 _873 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _873.xy, _873.z);
    float3 _889 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _889.xy, _889.z);
    float3 _906 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _906.xy, _906.z);
    float3 _922 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _922.xy, _922.z);
    float _935 = mix(1.0, s * 0.25, fade * ((device float*)&v_637.lights[li].spot)[3u]);
    return _935;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

fragment fs_lite_paint_out fs_lite_paint(fs_lite_paint_in in [[stage_in]], constant NxFrameBlock& v_667 [[buffer(1)]], const device NxInstances& _978 [[buffer(2)]], const device NxMaterials& _990 [[buffer(3)]], const device NxLights& v_637 [[buffer(5)]], const device NxShadowViews& v_753 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_paint_out out = {};
    uint mi = ((device uint*)&_978.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_990.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_990.materials[mi].flags)[1u];
    uint2 flagsZW = _990.materials[mi].flags.zw;
    float4 xf = _990.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _990.materials[mi].baseColor;
    float4 mr = _990.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        float2 gb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).yz;
        rough *= gb.x;
        metallic *= gb.y;
    }
    float3 emissive = float3(0.0);
    float4 em = _990.materials[mi].emissive;
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0)
    {
        emissive = (tEmissive.sample(smp, select(uv0, uv1, bool2(((uvSets >> 5u) & 1u) != 0u))).xyz * em.xyz) * em.w;
    }
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = v_667.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    bool _1158 = (flags & 8u) != 0u;
    bool _1165;
    if (_1158)
    {
        _1165 = !(v_667.f.aoParams.y > 0.75);
    }
    else
    {
        _1165 = _1158;
    }
    if (_1165)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1197 = nt;
        float2 _1199 = _1197.xy * mr.w;
        nt.x = _1199.x;
        nt.y = _1199.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        out.outColor = float4(base.xyz + emissive, 1.0);
        if (in.vUV1.y > 0.0)
        {
            float3 sky0 = mix(v_667.f.groundColor.xyz, v_667.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_667.f.skyZenith.w;
            float3 param = base.xyz;
            float3 param_1 = in.vTangent.xyz;
            float2 param_2 = in.vUV1;
            float param_3 = rough;
            float3 param_4 = in.vWorldPos;
            float3 param_5 = toEye / float3(dist);
            float3 param_6 = sky0;
            float3 _1289 = nxInterior(param, param_1, param_2, param_3, param_4, param_5, param_6);
            float3 _1302 = _1289 + ((((base.xyz * 0.300000011920928955078125) + float3(0.0199999995529651641845703125)) * sky0) * smoothstep(10.0, 40.0, dist));
            out.outColor.x = _1302.x;
            out.outColor.y = _1302.y;
            out.outColor.z = _1302.z;
            float dens = v_667.f.fogColor.w;
            float fd = dist - v_667.f.fogParams.z;
            if ((dens > 0.0) && (fd > 0.0))
            {
                float k = fast::max(v_667.f.fogParams.x, 9.9999997473787516355514526367188e-05);
                float dh = k * (in.vWorldPos.y - v_667.f.cameraPos.y);
                float e0 = exp((-k) * (v_667.f.cameraPos.y - v_667.f.fogParams.y));
                float _1354;
                if (abs(dh) > 0.001000000047497451305389404296875)
                {
                    _1354 = (e0 * (1.0 - exp(-dh))) / dh;
                }
                else
                {
                    _1354 = e0;
                }
                float fh = _1354;
                float4 _1368 = out.outColor;
                float3 _1386 = mix(_1368.xyz, v_667.f.fogColor.xyz, float3(fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_667.f.fogParams.w)));
                out.outColor.x = _1386.x;
                out.outColor.y = _1386.y;
                out.outColor.z = _1386.z;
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
        float3 li = mix(v_667.f.groundColor.xyz, v_667.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_667.f.skyZenith.w;
        for (uint i = 0u; i < min(v_667.f.counts.x, 2u); i++)
        {
            float param_8 = -dot(N, v_637.lights[i].directionType.xyz);
            li += (v_637.lights[i].color.xyz * (saturate0(param_8) * 0.3183098733425140380859375));
        }
        float3 col = (base.xyz * li) + emissive;
        if (rough < 0.60000002384185791015625)
        {
            float3 param_9 = reflect(-V, N);
            col += (skyAt(param_9, v_667) * ((0.070000000298023223876953125 + (0.930000007152557373046875 * fr)) * (1.0 - rough)));
        }
        float dens_1 = v_667.f.fogColor.w;
        float fd_1 = dist - v_667.f.fogParams.z;
        if ((dens_1 > 0.0) && (fd_1 > 0.0))
        {
            float k_1 = fast::max(v_667.f.fogParams.x, 9.9999997473787516355514526367188e-05);
            float dh_1 = k_1 * (in.vWorldPos.y - v_667.f.cameraPos.y);
            float e0_1 = exp((-k_1) * (v_667.f.cameraPos.y - v_667.f.fogParams.y));
            float _1533;
            if (abs(dh_1) > 0.001000000047497451305389404296875)
            {
                _1533 = (e0_1 * (1.0 - exp(-dh_1))) / dh_1;
            }
            else
            {
                _1533 = e0_1;
            }
            float fh_1 = _1533;
            float param_10 = -dot(V, v_667.f.sunDir.xyz);
            float s = saturate0(param_10);
            s *= s;
            s *= s;
            s *= s;
            col = mix(col, v_667.f.fogColor.xyz + ((v_667.f.sunColor.xyz * s) * 0.1500000059604644775390625), float3(fast::min(1.0 - exp(((-dens_1) * fd_1) * fast::max(fh_1, 0.0)), v_667.f.fogParams.w)));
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
        float3 param_16 = mix(v_667.f.groundColor.xyz, v_667.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_667.f.skyZenith.w;
        float3 param_17 = _990.materials[mi].baseColor.xyz;
        float2 param_18;
        float3 _1645 = nxRoom(tBase, smp, param_11, param_12, param_13, param_14, param_15, param_16, param_17, param_18);
        float2 tilt = param_18;
        emissive = _1645;
        base.x = 0.0;
        base.y = 0.0;
        base.z = 0.0;
        N = fast::normalize((W + (T_1 * tilt.x)) + float3(0.0, tilt.y, 0.0));
    }
    float alpha = 1.0;
    float kDetail = ((device float*)&_990.materials[mi].aoClip)[2u];
    float kSheen = ((device float*)&_990.materials[mi].aoClip)[3u];
    float kAniso = as_type<float>(flagsZW.x);
    float kSoft = as_type<float>(flagsZW.y);
    float param_19 = dot(N, V);
    float NoV_1 = saturate0(param_19);
    float slant = 1.0 - NoV_1;
    float s2 = slant * slant;
    float coat = kSheen * (0.039999999105930328369140625 + (((0.959999978542327880859375 * s2) * s2) * slant));
    float3 other = _990.materials[mi].emissive.xyz;
    float3 tone = mix(base.xyz, other, float3(kAniso * smoothstep(0.1500000059604644775390625, 0.85000002384185791015625, slant)));
    float3 body = tone * mix(1.0, 1.14999997615814208984375 - (0.449999988079071044921875 * slant), 0.3499999940395355224609375 + (0.64999997615814208984375 * metallic));
    float3 Nf = N;
    float spark = 0.0;
    if ((kDetail > 0.0) && (dist < 9.0))
    {
        float3 p = float3(in.vUV * 6.0, in.vUV1.x);
        float4x4 M = _978.inst[in.vInstance].model;
        float3 q = in.vWorldPos - M[3].xyz;
        p = float3(dot(q, M[0].xyz), dot(q, M[1].xyz), dot(q, M[2].xyz)) * (420.0 / (0.3499999940395355224609375 + (2.0 * kSoft)));
        float param_20 = 1.5 - (1.2000000476837158203125 * length(fwidth(p)));
        float seen = saturate0(param_20);
        if (seen > 0.0)
        {
            float3 i_1 = floor(p);
            float3 h = fract(sin(float3(dot(i_1, float3(127.09999847412109375, 311.70001220703125, 74.6999969482421875)), dot(i_1, float3(269.5, 183.3000030517578125, 246.100006103515625)), dot(i_1, float3(113.5, 271.899993896484375, 124.59999847412109375)))) * 4375.85009765625);
            Nf = fast::normalize(N + ((h - float3(0.5)) * ((0.550000011920928955078125 * kDetail) * seen)));
            spark = (h.x * h.x) * seen;
        }
    }
    float3 lit = float3(0.0);
    float3 gloss = float3(0.0);
    float3 film = float3(0.0);
    float ac = mix(0.449999988079071044921875, 0.0350000001490116119384765625, kSheen);
    float a2 = ac * ac;
    float af = fast::max(0.100000001490116119384765625, (rough * rough) + 0.100000001490116119384765625);
    float f2 = af * af;
    for (uint i_2 = 0u; i_2 < min(v_667.f.counts.x, 2u); i_2++)
    {
        float3 L = -v_637.lights[i_2].directionType.xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0)
        {
            continue;
        }
        uint param_21 = i_2;
        float3 param_22 = in.vNormal;
        float sh = sunShadow(param_21, param_22, v_637, v_667, in.vViewDepth, gl_FragCoord, in.vWorldPos, v_753, tAtlas, cmp);
        float3 rad = v_637.lights[i_2].color.xyz * (NoL * sh);
        lit += (rad * 0.3183098733425140380859375);
        float3 H = fast::normalize(V + L);
        float param_23 = dot(Nf, H);
        float n1 = saturate0(param_23);
        float param_24 = dot(N, H);
        float n2 = saturate0(param_24);
        float d1 = ((n1 * n1) * (f2 - 1.0)) + 1.0;
        float d2 = ((n2 * n2) * (a2 - 1.0)) + 1.0;
        gloss += ((rad * fast::min((f2 / ((3.1415927410125732421875 * d1) * d1)) * 0.25, 10.0)) * (1.0 + ((5.0 * spark) * kDetail)));
        film += (rad * fast::min((a2 / ((3.1415927410125732421875 * d2) * d2)) * 0.25, 40.0));
    }
    uint n = ((device uint*)&_978.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k_2 = 0u; k_2 < n; k_2++)
    {
        uint li_1 = (((device uint*)&_978.inst[in.vInstance].lights)[k_2 >> uint(2)] >> ((k_2 & 3u) * 8u)) & 255u;
        float3 d = v_637.lights[li_1].positionRange.xyz - in.vWorldPos;
        float dd = dot(d, d);
        float rg = ((device float*)&v_637.lights[li_1].positionRange)[3u];
        if (dd >= (rg * rg))
        {
            continue;
        }
        float x = dd / (rg * rg);
        float w = 1.0 - (x * x);
        float att = (w * w) / (dd + 1.0);
        float3 L_1 = d * rsqrt(dd);
        if (uint(((device float*)&v_637.lights[li_1].directionType)[3u]) == 2u)
        {
            float param_25 = dot(-L_1, v_637.lights[li_1].directionType.xyz);
            float param_26 = ((device float*)&v_637.lights[li_1].spot)[0u];
            float param_27 = ((device float*)&v_637.lights[li_1].spot)[1u];
            att *= spotAttenuation(param_25, param_26, param_27);
        }
        float param_28 = dot(N, L_1);
        float NoL_1 = saturate0(param_28);
        if (NoL_1 <= 0.0)
        {
            continue;
        }
        float3 rad_1 = v_637.lights[li_1].color.xyz * (att * NoL_1);
        lit += (rad_1 * 0.3183098733425140380859375);
        float3 H_1 = fast::normalize(V + L_1);
        float param_29 = dot(Nf, H_1);
        float n1_1 = saturate0(param_29);
        float param_30 = dot(N, H_1);
        float n2_1 = saturate0(param_30);
        float d1_1 = ((n1_1 * n1_1) * (f2 - 1.0)) + 1.0;
        float d2_1 = ((n2_1 * n2_1) * (a2 - 1.0)) + 1.0;
        gloss += ((rad_1 * fast::min((f2 / ((3.1415927410125732421875 * d1_1) * d1_1)) * 0.25, 6.0)) * (1.0 + ((5.0 * spark) * kDetail)));
        film += (rad_1 * fast::min((a2 / ((3.1415927410125732421875 * d2_1) * d2_1)) * 0.25, 12.0));
    }
    float3 amb = mix(v_667.f.groundColor.xyz, v_667.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_667.f.skyZenith.w;
    float3 R = reflect(-V, N);
    float3 param_31 = R;
    float3 sky = skyAt(param_31, v_667);
    float3 sky0_1 = mix(v_667.f.groundColor.xyz, v_667.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_667.f.skyZenith.w;
    float param_32 = 1.35000002384185791015625 - (4.5 * fast::max(sky0_1.y, sky0_1.z));
    float night = saturate0(param_32);
    float3 around = mix(float3(1.0, 0.2199999988079071044921875, 0.62000000476837158203125), float3(0.180000007152557373046875, 0.800000011920928955078125, 1.0), float3(0.5 + (0.5 * sin(((in.vWorldPos.x * 0.89999997615814208984375) + (in.vWorldPos.z * 0.699999988079071044921875)) + (R.x * 0.5))))) * ((night * exp((-1.2999999523162841796875) * abs(R.y - 0.1500000059604644775390625))) * ((in.vWorldPos.x > 900.0) ? 0.37999999523162841796875 : 0.100000001490116119384765625));
    float3 seen_1 = sky + (around * 1.2000000476837158203125);
    float3 metalSky = mix(amb, sky * 0.699999988079071044921875, float3(0.1599999964237213134765625)) + (around * 0.5);
    amb += (around * 0.119999997317790985107421875);
    float3 col_1 = ((((body * (((lit + amb) * (1.0 - (0.449999988079071044921875 * metallic))) + (((gloss * 1.60000002384185791015625) + (metalSky * 1.10000002384185791015625)) * metallic))) * (1.0 - coat)) + ((body * gloss) * (0.25 * (1.0 - metallic)))) + ((film * (0.0500000007450580596923828125 + (((0.949999988079071044921875 * s2) * s2) * slant))) * kSheen)) + (seen_1 * ((coat * mix(0.60000002384185791015625, 1.0, kSheen)) * (1.0 + (0.5 * night))));
    float dens_2 = v_667.f.fogColor.w;
    float fd_2 = dist - v_667.f.fogParams.z;
    if ((dens_2 > 0.0) && (fd_2 > 0.0))
    {
        float k_3 = fast::max(v_667.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_667.f.cameraPos.y - v_667.f.fogParams.y;
        float dh_2 = k_3 * (in.vWorldPos.y - v_667.f.cameraPos.y);
        float e0_2 = exp((-k_3) * h0);
        float _2364;
        if (abs(dh_2) > 0.001000000047497451305389404296875)
        {
            _2364 = (e0_2 * (1.0 - exp(-dh_2))) / dh_2;
        }
        else
        {
            _2364 = e0_2;
        }
        float fh_2 = _2364;
        float amount = fast::min(1.0 - exp(((-dens_2) * fd_2) * fast::max(fh_2, 0.0)), v_667.f.fogParams.w);
        float param_33 = -dot(V, v_667.f.sunDir.xyz);
        float s_1 = saturate0(param_33);
        s_1 *= s_1;
        s_1 *= s_1;
        s_1 *= s_1;
        col_1 = mix(col_1, (v_667.f.fogColor.xyz + ((v_667.f.sunColor.xyz * s_1) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col_1, alpha);
    return out;
}

