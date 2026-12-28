// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_MASKED. Do not edit.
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
float sunShadow(thread const uint& li, thread const float3& N, const device NxLights& v_256, constant NxFrameBlock& v_286, thread float& vViewDepth, thread float4& gl_FragCoord, thread float3& vWorldPos, const device NxShadowViews& v_373, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_256.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_256.lights[li].shadow)[2u]);
    bool _275 = (first < 0) || (count == 0u);
    bool _292;
    if (!_275)
    {
        _292 = v_286.f.counts.z == 0u;
    }
    else
    {
        _292 = _275;
    }
    if (_292)
    {
        return 1.0;
    }
    float param = (v_286.f.shadowParams.w - vViewDepth) / (v_286.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param);
    if (fade <= 0.0)
    {
        return 1.0;
    }
    float2 param_1 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_1)));
    uint vi = uint(first);
    bool _334 = count > 1u;
    bool _342;
    if (_334)
    {
        _342 = zd > v_286.f.cascadeSplits.x;
    }
    else
    {
        _342 = _334;
    }
    if (_342)
    {
        vi++;
    }
    bool _349 = count > 2u;
    bool _356;
    if (_349)
    {
        _356 = zd > v_286.f.cascadeSplits.y;
    }
    else
    {
        _356 = _349;
    }
    if (_356)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * (((device float*)&v_256.lights[li].shadow)[0u] * ((device float*)&v_373.views[vi].params)[0u]));
    float4 c = v_373.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _407 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _414;
    if (!_407)
    {
        _414 = c.z > 1.0;
    }
    else
    {
        _414 = _407;
    }
    if (_414)
    {
        return 1.0;
    }
    float4 r = v_373.views[vi].atlasRect;
    float t = v_286.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_286.f.aoParams.y > 0.75)
    {
        float3 _470 = float3(uv, c.z);
        float _480 = mix(1.0, tAtlas.sample_compare(cmp, _470.xy, _470.z), fade * ((device float*)&v_256.lights[li].spot)[3u]);
        return _480;
    }
    float s = 0.0;
    float3 _496 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _496.xy, _496.z);
    float3 _512 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _512.xy, _512.z);
    float3 _529 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _529.xy, _529.z);
    float3 _545 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _545.xy, _545.z);
    float _559 = mix(1.0, s * 0.25, fade * ((device float*)&v_256.lights[li].spot)[3u]);
    return _559;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 glassSky(thread const float3& R, constant NxFrameBlock& v_286)
{
    float h = ((0.0900000035762786865234375 + (0.017999999225139617919921875 * sin((R.x * 9.0) + 1.2999999523162841796875))) + (0.01200000010430812835693359375 * sin(R.z * 14.0))) + (0.006000000052154064178466796875 * sin((R.x - R.z) * 41.0));
    float param = R.y;
    float3 s = mix(v_286.f.skyHorizon.xyz, v_286.f.skyZenith.xyz, float3(saturate0(param))) * v_286.f.skyZenith.w;
    float param_1 = dot(R, v_286.f.sunDir.xyz);
    float g = saturate0(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (v_286.f.sunColor.xyz * ((0.100000001490116119384765625 * g) + (0.449999988079071044921875 * pow(g, 24.0))));
    return mix(s * 0.2199999988079071044921875, s, float3(smoothstep(h - 0.0500000007450580596923828125, h + 0.0500000007450580596923828125, R.y)));
}

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_286)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _593 = mix(v_286.f.groundColor.xyz, mix(v_286.f.skyHorizon.xyz, v_286.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_286.f.skyZenith.w;
    return _593;
}

fragment fs_lite_masked_out fs_lite_masked(fs_lite_masked_in in [[stage_in]], constant NxFrameBlock& v_286 [[buffer(1)]], const device NxInstances& _696 [[buffer(2)]], const device NxMaterials& _708 [[buffer(3)]], const device NxLights& v_256 [[buffer(5)]], const device NxShadowViews& v_373 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_masked_out out = {};
    uint mi = ((device uint*)&_696.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_708.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_708.materials[mi].flags)[1u];
    uint fw = ((device uint*)&_696.inst[in.vInstance].meta)[3u];
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125;
        float2 param = gl_FragCoord.xy;
        float n = ign(param);
        bool _743;
        if ((fw & 8u) != 0u)
        {
            _743 = n < t;
        }
        else
        {
            _743 = n >= t;
        }
        if (_743)
        {
            discard_fragment();
        }
    }
    float4 xf = _708.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _708.materials[mi].baseColor;
    if (in.vUV1.y < (-0.89999997615814208984375))
    {
        float param_1 = 2.0 + in.vUV1.y;
        float4 _813 = base;
        float3 _815 = _813.xyz * saturate0(param_1);
        base.x = _815.x;
        base.y = _815.y;
        base.z = _815.z;
    }
    if (!(v_286.f.aoParams.y > 0.75))
    {
        float2 _833;
        _833.x = tBase.calculate_clamped_lod(smp, uv0);
        _833.y = tBase.calculate_unclamped_lod(smp, uv0);
        float ql = _833.x;
        if (ql > (-0.5))
        {
            float4 _839 = base;
            float param_2 = (ql * 0.699999988079071044921875) - 0.25;
            float3 _864 = mix(_839.xyz, tBase.sample(smp, uv0, level(fast::max(ql, 0.0) + 2.0)).xyz * _708.materials[mi].baseColor.xyz, float3(0.60000002384185791015625 * saturate0(param_2)));
            base.x = _864.x;
            base.y = _864.y;
            base.z = _864.z;
        }
    }
    float2 _875;
    _875.x = tBase.calculate_clamped_lod(smp, uv0);
    _875.y = tBase.calculate_unclamped_lod(smp, uv0);
    base.w *= (1.0 + (0.300000011920928955078125 * fast::max(0.0, _875.x)));
    float3 gn = cross(dfdx(in.vWorldPos), dfdy(in.vWorldPos));
    float e = dot(gn, v_286.f.cameraPos.xyz - in.vWorldPos);
    base.w *= smoothstep(0.0040000001899898052215576171875, 0.0599999986588954925537109375, (e * e) / fast::max(dot(gn, gn) * dot(v_286.f.cameraPos.xyz - in.vWorldPos, v_286.f.cameraPos.xyz - in.vWorldPos), 9.9999996826552253889678874634872e-21));
    float param_3 = ((base.w - ((device float*)&_708.materials[mi].aoClip)[1u]) / fast::max(fwidth(base.w), 9.9999997473787516355514526367188e-05)) + 0.5;
    float cover = saturate0(param_3);
    if (cover < 0.0199999995529651641845703125)
    {
        discard_fragment();
    }
    float4 mr = _708.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        float2 gb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).yz;
        rough *= gb.x;
        metallic *= gb.y;
    }
    float3 emissive = float3(0.0);
    float4 em = _708.materials[mi].emissive;
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0)
    {
        emissive = (tEmissive.sample(smp, select(uv0, uv1, bool2(((uvSets >> 5u) & 1u) != 0u))).xyz * em.xyz) * em.w;
    }
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = v_286.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    bool _1055 = (flags & 8u) != 0u;
    bool _1062;
    if (_1055)
    {
        _1062 = !(v_286.f.aoParams.y > 0.75);
    }
    else
    {
        _1062 = _1055;
    }
    if (_1062)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1094 = nt;
        float2 _1096 = _1094.xy * mr.w;
        nt.x = _1096.x;
        nt.y = _1096.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        out.outColor = float4(base.xyz + emissive, 1.0);
        if (in.vUV1.y > 0.0)
        {
            float3 sky0 = mix(v_286.f.groundColor.xyz, v_286.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_286.f.skyZenith.w;
            float3 param_4 = base.xyz;
            float3 param_5 = in.vTangent.xyz;
            float2 param_6 = in.vUV1;
            float param_7 = rough;
            float3 param_8 = in.vWorldPos;
            float3 param_9 = toEye / float3(dist);
            float3 param_10 = sky0;
            float3 _1184 = nxInterior(param_4, param_5, param_6, param_7, param_8, param_9, param_10);
            float3 _1197 = _1184 + ((((base.xyz * 0.300000011920928955078125) + float3(0.0199999995529651641845703125)) * sky0) * smoothstep(10.0, 40.0, dist));
            out.outColor.x = _1197.x;
            out.outColor.y = _1197.y;
            out.outColor.z = _1197.z;
            float dens = v_286.f.fogColor.w;
            float fd = dist - v_286.f.fogParams.z;
            if ((dens > 0.0) && (fd > 0.0))
            {
                float k = fast::max(v_286.f.fogParams.x, 9.9999997473787516355514526367188e-05);
                float dh = k * (in.vWorldPos.y - v_286.f.cameraPos.y);
                float e0 = exp((-k) * (v_286.f.cameraPos.y - v_286.f.fogParams.y));
                float _1249;
                if (abs(dh) > 0.001000000047497451305389404296875)
                {
                    _1249 = (e0 * (1.0 - exp(-dh))) / dh;
                }
                else
                {
                    _1249 = e0;
                }
                float fh = _1249;
                float4 _1263 = out.outColor;
                float3 _1281 = mix(_1263.xyz, v_286.f.fogColor.xyz, float3(fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_286.f.fogParams.w)));
                out.outColor.x = _1281.x;
                out.outColor.y = _1281.y;
                out.outColor.z = _1281.z;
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
    uint dirs = min(v_286.f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -v_256.lights[i].directionType.xyz;
        float NoL = dot(N, L);
        uint param_13 = i;
        float3 param_14 = in.vNormal;
        float sh = 0.23999999463558197021484375 + (0.7599999904632568359375 * sunShadow(param_13, param_14, v_256, v_286, in.vViewDepth, gl_FragCoord, in.vWorldPos, v_373, tAtlas, cmp));
        float param_15 = -dot(V, L);
        float back = saturate0(param_15);
        back *= back;
        float param_16 = (NoL * 0.64999997615814208984375) + 0.3499999940395355224609375;
        lit += (v_256.lights[i].color.xyz * ((sh * (saturate0(param_16) + ((0.449999988079071044921875 * back) * back))) * 0.3183098733425140380859375));
    }
    uint n_1 = ((device uint*)&_696.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k_1 = 0u; k_1 < n_1; k_1++)
    {
        uint li = (((device uint*)&_696.inst[in.vInstance].lights)[k_1 >> uint(2)] >> ((k_1 & 3u) * 8u)) & 255u;
        float3 d_1 = v_256.lights[li].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_256.lights[li].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0 - (x * x);
        float param_21 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0)) * saturate0(param_21);
        if (uint(((device float*)&v_256.lights[li].directionType)[3u]) == 2u)
        {
            float param_22 = dot((-d_1) * rsqrt(d2), v_256.lights[li].directionType.xyz);
            float param_23 = ((device float*)&v_256.lights[li].spot)[0u];
            float param_24 = ((device float*)&v_256.lights[li].spot)[1u];
            att *= spotAttenuation(param_22, param_23, param_24);
        }
        att *= 0.4000000059604644775390625;
        lit += (v_256.lights[li].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 amb = mix(v_286.f.groundColor.xyz, v_286.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_286.f.skyZenith.w;
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    if (rough >= 0.60000002384185791015625)
    {
        col += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _1673;
        if (glass)
        {
            float3 param_25 = R;
            _1673 = glassSky(param_25, v_286);
        }
        else
        {
            float3 param_26 = R;
            _1673 = skyAt(param_26, v_286);
        }
        col += (_1673 * (f0 + (((float3(1.0) - f0) * fr) * (1.0 - rough))));
    }
    float dens_1 = v_286.f.fogColor.w;
    float fd_1 = dist - v_286.f.fogParams.z;
    if ((dens_1 > 0.0) && (fd_1 > 0.0))
    {
        float k_2 = fast::max(v_286.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_286.f.cameraPos.y - v_286.f.fogParams.y;
        float dh_1 = k_2 * (in.vWorldPos.y - v_286.f.cameraPos.y);
        float e0_1 = exp((-k_2) * h0);
        float _1740;
        if (abs(dh_1) > 0.001000000047497451305389404296875)
        {
            _1740 = (e0_1 * (1.0 - exp(-dh_1))) / dh_1;
        }
        else
        {
            _1740 = e0_1;
        }
        float fh_1 = _1740;
        float amount = fast::min(1.0 - exp(((-dens_1) * fd_1) * fast::max(fh_1, 0.0)), v_286.f.fogParams.w);
        float param_27 = -dot(V, v_286.f.sunDir.xyz);
        float s = saturate0(param_27);
        s *= s;
        s *= s;
        s *= s;
        col = mix(col, (v_286.f.fogColor.xyz + ((v_286.f.sunColor.xyz * s) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    alpha = cover;
    out.outColor = float4(col, alpha);
    return out;
}

