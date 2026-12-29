// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_MASKED. Do not edit.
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

struct fs_lite_masked_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_masked_in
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
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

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
float sunFar(thread const float3& N, constant NxFrameBlock& v_260, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_260.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_260.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_260.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _333 = m;
    float3 _335 = _333.xyz * 40.0;
    m.x = _335.x;
    m.y = _335.y;
    m.z = _335.z;
    float _372 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _372;
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_260, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_382, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_499, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_382.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_382.lights[li].shadow)[2u]);
    float _398;
    if (li == 0u)
    {
        float3 param = N;
        _398 = sunFar(param, v_260, vWorldPos, tSunMap, smp);
    }
    else
    {
        _398 = 1.0;
    }
    float wide = _398;
    bool _410 = (first < 0) || (count == 0u);
    bool _419;
    if (!_410)
    {
        _419 = v_260.f.counts.z == 0u;
    }
    else
    {
        _419 = _410;
    }
    if (_419)
    {
        return wide;
    }
    float param_1 = (v_260.f.shadowParams.w - vViewDepth) / (v_260.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _462 = count > 1u;
    bool _470;
    if (_462)
    {
        _470 = zd > v_260.f.cascadeSplits.x;
    }
    else
    {
        _470 = _462;
    }
    if (_470)
    {
        vi++;
    }
    bool _477 = count > 2u;
    bool _484;
    if (_477)
    {
        _484 = zd > v_260.f.cascadeSplits.y;
    }
    else
    {
        _484 = _477;
    }
    if (_484)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_382.lights[li].shadow)[0u] * ((device float*)&v_499.views[vi].params)[0u]) * 1.0));
    float4 c = v_499.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _532 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _539;
    if (!_532)
    {
        _539 = c.z > 1.0;
    }
    else
    {
        _539 = _532;
    }
    if (_539)
    {
        return wide;
    }
    float4 r = v_499.views[vi].atlasRect;
    float t = v_260.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_260.f.aoParams.y > 0.75)
    {
        float3 _594 = float3(uv, c.z);
        float _605 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _594.xy, _594.z), fade * ((device float*)&v_382.lights[li].spot)[3u]));
        return _605;
    }
    float s = 0.0;
    float3 _621 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _621.xy, _621.z);
    float3 _637 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _637.xy, _637.z);
    float3 _654 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _654.xy, _654.z);
    float3 _670 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _670.xy, _670.z);
    float _684 = mix(wide, s * 0.25, fade * ((device float*)&v_382.lights[li].spot)[3u]);
    return _684;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 glassSky(thread const float3& R, constant NxFrameBlock& v_260)
{
    float h = ((0.0900000035762786865234375 + (0.017999999225139617919921875 * sin((R.x * 9.0) + 1.2999999523162841796875))) + (0.01200000010430812835693359375 * sin(R.z * 14.0))) + (0.006000000052154064178466796875 * sin((R.x - R.z) * 41.0));
    float param = R.y;
    float3 s = mix(v_260.f.skyHorizon.xyz, v_260.f.skyZenith.xyz, float3(saturate0(param))) * v_260.f.skyZenith.w;
    float param_1 = dot(R, v_260.f.sunDir.xyz);
    float g = saturate0(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (v_260.f.sunColor.xyz * ((0.100000001490116119384765625 * g) + (0.449999988079071044921875 * pow(g, 24.0))));
    return mix(s * 0.2199999988079071044921875, s, float3(smoothstep(h - 0.0500000007450580596923828125, h + 0.0500000007450580596923828125, R.y)));
}

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_260)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _717 = mix(v_260.f.groundColor.xyz, mix(v_260.f.skyHorizon.xyz, v_260.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_260.f.skyZenith.w;
    return _717;
}

fragment fs_lite_masked_out fs_lite_masked(fs_lite_masked_in in [[stage_in]], constant NxFrameBlock& v_260 [[buffer(1)]], const device NxInstances& _819 [[buffer(2)]], const device NxMaterials& _831 [[buffer(3)]], const device NxLights& v_382 [[buffer(5)]], const device NxShadowViews& v_499 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_masked_out out = {};
    uint mi = ((device uint*)&_819.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_831.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_831.materials[mi].flags)[1u];
    uint fw = ((device uint*)&_819.inst[in.vInstance].meta)[3u];
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125;
        float2 param = gl_FragCoord.xy;
        float n = ign(param);
        bool _866;
        if ((fw & 8u) != 0u)
        {
            _866 = n < t;
        }
        else
        {
            _866 = n >= t;
        }
        if (_866)
        {
            discard_fragment();
        }
    }
    float4 xf = _831.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _831.materials[mi].baseColor;
    if (in.vUV1.y < (-0.89999997615814208984375))
    {
        float param_1 = 2.0 + in.vUV1.y;
        float4 _932 = base;
        float3 _934 = _932.xyz * saturate0(param_1);
        base.x = _934.x;
        base.y = _934.y;
        base.z = _934.z;
    }
    if (!(v_260.f.aoParams.y > 0.75))
    {
        float2 _952;
        _952.x = tBase.calculate_clamped_lod(smp, uv0);
        _952.y = tBase.calculate_unclamped_lod(smp, uv0);
        float ql = _952.x;
        if (ql > (-0.5))
        {
            float4 _958 = base;
            float param_2 = (ql * 0.699999988079071044921875) - 0.3499999940395355224609375;
            float3 _984 = mix(_958.xyz, tBase.sample(smp, uv0, level(fast::max(ql, 0.0) + 1.2000000476837158203125)).xyz * _831.materials[mi].baseColor.xyz, float3(0.4000000059604644775390625 * saturate0(param_2)));
            base.x = _984.x;
            base.y = _984.y;
            base.z = _984.z;
        }
    }
    float2 _995;
    _995.x = tBase.calculate_clamped_lod(smp, uv0);
    _995.y = tBase.calculate_unclamped_lod(smp, uv0);
    base.w *= (1.0 + (0.300000011920928955078125 * fast::max(0.0, _995.x)));
    float3 gn = cross(dfdx(in.vWorldPos), dfdy(in.vWorldPos));
    float e = dot(gn, v_260.f.cameraPos.xyz - in.vWorldPos);
    base.w *= smoothstep(0.0040000001899898052215576171875, 0.0599999986588954925537109375, (e * e) / fast::max(dot(gn, gn) * dot(v_260.f.cameraPos.xyz - in.vWorldPos, v_260.f.cameraPos.xyz - in.vWorldPos), 9.9999996826552253889678874634872e-21));
    float param_3 = ((base.w - ((device float*)&_831.materials[mi].aoClip)[1u]) / fast::max(fwidth(base.w), 9.9999997473787516355514526367188e-05)) + 0.5;
    float cover = saturate0(param_3);
    if (cover < 0.0199999995529651641845703125)
    {
        discard_fragment();
    }
    float4 mr = _831.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        float3 rgb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
    }
    float3 emissive = float3(0.0);
    float4 em = _831.materials[mi].emissive;
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0)
    {
        emissive = (tEmissive.sample(smp, select(uv0, uv1, bool2(((uvSets >> 5u) & 1u) != 0u))).xyz * em.xyz) * em.w;
    }
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = v_260.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    bool _1177 = ((flags & 8u) != 0u) && true;
    bool _1184;
    if (_1177)
    {
        _1184 = !(v_260.f.aoParams.y > 0.75);
    }
    else
    {
        _1184 = _1177;
    }
    if (_1184)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1216 = nt;
        float2 _1218 = _1216.xy * mr.w;
        nt.x = _1218.x;
        nt.y = _1218.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        out.outColor = float4(base.xyz + emissive, 1.0);
        if (in.vUV1.y > 0.0)
        {
            float3 sky0 = mix(v_260.f.groundColor.xyz, v_260.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_260.f.skyZenith.w;
            float3 param_4 = base.xyz;
            float3 param_5 = in.vTangent.xyz;
            float2 param_6 = in.vUV1;
            float param_7 = rough;
            float3 param_8 = in.vWorldPos;
            float3 param_9 = toEye / float3(dist);
            float3 param_10 = sky0;
            float3 _1306 = nxInterior(param_4, param_5, param_6, param_7, param_8, param_9, param_10);
            float3 _1318 = _1306 + ((((base.xyz * 0.300000011920928955078125) + float3(0.0199999995529651641845703125)) * sky0) * smoothstep(10.0, 40.0, dist));
            out.outColor.x = _1318.x;
            out.outColor.y = _1318.y;
            out.outColor.z = _1318.z;
            float dens = v_260.f.fogColor.w;
            float fd = dist - v_260.f.fogParams.z;
            if ((dens > 0.0) && (fd > 0.0))
            {
                float k = fast::max(v_260.f.fogParams.x, 9.9999997473787516355514526367188e-05);
                float dh = k * (in.vWorldPos.y - v_260.f.cameraPos.y);
                float e0 = exp((-k) * (v_260.f.cameraPos.y - v_260.f.fogParams.y));
                float _1370;
                if (abs(dh) > 0.001000000047497451305389404296875)
                {
                    _1370 = (e0 * (1.0 - exp(-dh))) / dh;
                }
                else
                {
                    _1370 = e0;
                }
                float fh = _1370;
                float4 _1384 = out.outColor;
                float3 _1402 = mix(_1384.xyz, v_260.f.fogColor.xyz, float3(fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_260.f.fogParams.w)));
                out.outColor.x = _1402.x;
                out.outColor.y = _1402.y;
                out.outColor.z = _1402.z;
            }
        }
        return out;
    }
    bool glass = rough < 0.100000001490116119384765625;
    float alpha = 1.0;
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param_11 = metallic;
    metallic = saturate0(param_11);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_12 = dot(N, V);
    float NoV = saturate0(param_12);
    float fr = 1.0 - NoV;
    fr *= fr;
    fr *= fr;
    fr = 0.0;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    uint dirs = min(v_260.f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -v_382.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        uint param_13 = i;
        float3 param_14 = in.vNormal;
        float sh = 0.23999999463558197021484375 + (0.7599999904632568359375 * sunShadow(param_13, param_14, v_260, in.vWorldPos, tSunMap, smp, v_382, in.vViewDepth, gl_FragCoord, v_499, tAtlas, cmp));
        float param_15 = -dot(V, L);
        float back = saturate0(param_15);
        back *= back;
        float param_16 = (NoL * 0.7799999713897705078125) + 0.2199999988079071044921875;
        lit += (v_382.lights[i].color.xyz * ((sh * ((saturate0(param_16) * 1.08000004291534423828125) + ((0.550000011920928955078125 * back) * back))) * 0.3183098733425140380859375));
    }
    uint n_1 = ((device uint*)&_819.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k_1 = 0u; k_1 < n_1; k_1++)
    {
        uint li = (((device uint*)&_819.inst[in.vInstance].lights)[k_1 >> uint(2)] >> ((k_1 & 3u) * 8u)) & 255u;
        float3 d_1 = v_382.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_382.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_21 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_21);
        if (uint(((device float*)&v_382.lights[li].directionType)[3u]) == 2u)
        {
            float param_22 = dot((-d_1) * rsqrt(d2), v_382.lights[li].directionType.xyz);
            float param_23 = ((device float*)&v_382.lights[li].spot)[0u];
            float param_24 = ((device float*)&v_382.lights[li].spot)[1u];
            att *= spotAttenuation(param_22, param_23, param_24);
        }
        att *= 0.4000000059604644775390625;
        lit += (v_382.lights[li].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 amb = mix(v_260.f.groundColor.xyz, v_260.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_260.f.skyZenith.w;
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    if (rough >= 0.60000002384185791015625)
    {
        col += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _1796;
        if (glass)
        {
            float3 param_25 = R;
            _1796 = glassSky(param_25, v_260);
        }
        else
        {
            float3 param_26 = R;
            _1796 = skyAt(param_26, v_260);
        }
        col += (_1796 * (f0 + (((float3(1.0) - f0) * fr) * (1.0 - rough))));
    }
    float dens_1 = v_260.f.fogColor.w;
    float fd_1 = dist - v_260.f.fogParams.z;
    if ((dens_1 > 0.0) && (fd_1 > 0.0))
    {
        float k_2 = fast::max(v_260.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_260.f.cameraPos.y - v_260.f.fogParams.y;
        float dh_1 = k_2 * (in.vWorldPos.y - v_260.f.cameraPos.y);
        float e0_1 = exp((-k_2) * h0);
        float _1863;
        if (abs(dh_1) > 0.001000000047497451305389404296875)
        {
            _1863 = (e0_1 * (1.0 - exp(-dh_1))) / dh_1;
        }
        else
        {
            _1863 = e0_1;
        }
        float fh_1 = _1863;
        float amount = fast::min(1.0 - exp(((-dens_1) * fd_1) * fast::max(fh_1, 0.0)), v_260.f.fogParams.w);
        float param_27 = -dot(V, v_260.f.sunDir.xyz);
        float s = saturate0(param_27);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_260.f.fogColor.xyz + ((v_260.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    alpha = cover;
    out.outColor = float4(col, alpha);
    return out;
}

