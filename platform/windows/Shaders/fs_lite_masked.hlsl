// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_MASKED. Do not edit.
struct FrameUniforms
{
    row_major float4x4 viewProj;
    row_major float4x4 view;
    row_major float4x4 proj;
    row_major float4x4 invViewProj;
    row_major float4x4 prevViewProj;
    row_major float4x4 invProj;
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

struct LightGPU
{
    float4 positionRange;
    float4 directionType;
    float4 color;
    float4 spot;
    float4 shadow;
};

struct ShadowViewGPU
{
    row_major float4x4 viewProj;
    float4 atlasRect;
    float4 params;
};

struct InstanceGPU
{
    row_major float4x4 model;
    row_major float4x4 normalMat;
    uint4 meta;
    uint4 lights;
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

cbuffer NxFrameBlock : register(b1, space1)
{
    FrameUniforms _262_f : packoffset(c0);
};

ByteAddressBuffer _384 : register(t5, space1);
ByteAddressBuffer _501 : register(t6, space1);
ByteAddressBuffer _1077 : register(t2, space1);
ByteAddressBuffer _1089 : register(t3, space1);
Texture2D<float4> tSunMap : register(t14, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
Texture2D<float4> tBase : register(t0, space2);
Texture2D<float4> tMetal : register(t2, space2);
Texture2D<float4> tEmissive : register(t5, space2);
Texture2D<float4> tNormal : register(t1, space2);
Texture2D<float4> tCorner : register(t10, space2);

static float4 gl_FragCoord;
static bool gl_FrontFacing;
static float3 vWorldPos;
static float vViewDepth;
static uint vInstance;
static float2 vUV;
static float2 vUV1;
static float3 vNormal;
static float4 vTangent;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float3 vWorldPos : TEXCOORD0;
    float3 vNormal : TEXCOORD1;
    float4 vTangent : TEXCOORD2;
    float2 vUV : TEXCOORD3;
    float2 vUV1 : TEXCOORD4;
    float vViewDepth : TEXCOORD5;
    nointerpolation uint vInstance : TEXCOORD6;
    float4 gl_FragCoord : SV_Position;
    bool gl_FrontFacing : SV_IsFrontFace;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

float3 nxInterior(float3 albedo, float3 tint, inout float2 light, float rough, float3 P, float3 V, float3 sky)
{
    light *= 2.0f;
    float3 lum = ((sky * light.x) * 1.7000000476837158203125f) + (float3(1.0f, 0.89999997615814208984375f, 0.769999980926513671875f) * light.y);
    if (rough >= 0.5f)
    {
        return ((albedo * tint) * tint) * lum;
    }
    float3 R = float3(-V.x, V.y, -V.z);
    float up = max(R.y, 0.0199999995529651641845703125f);
    float t = abs(tint.x) / up;
    float fr = 1.0f - up;
    fr *= fr;
    fr *= fr;
    float2 h = P.xz + (R.xz * t);
    float2 g = float2(4.5f, 3.599999904632568359375f);
    float2 q = abs((frac((h / g) + 0.5f.xx) - 0.5f.xx) * g);
    float b = rough * (0.3499999940395355224609375f + (0.1599999964237213134765625f * t));
    float lamp = ((((1.0f - smoothstep(1.5f - b, 1.5f + b, q.x)) * (1.0f - smoothstep(0.0f, 0.0500000007450580596923828125f + b, q.y))) * 0.100000001490116119384765625f) / (0.0500000007450580596923828125f + b)) * clamp(1.5f - (t * 0.0599999986588954925537109375f), 0.0f, 1.0f);
    float k = (0.0500000007450580596923828125f + (0.75f * fr)) * (1.0f - (0.449999988079071044921875f * rough));
    float3 room = ((lum * 0.4199999868869781494140625f) + ((float3(1.0f, 0.920000016689300537109375f, 0.800000011920928955078125f) * lamp) * 2.599999904632568359375f)) + (((sky * light.x) * smoothstep(0.4199999868869781494140625f, 0.0599999986588954925537109375f, up)) * 1.5f);
    return ((albedo * lum) * (1.0f - k)) + (room * k);
}

float sunFar(float3 N)
{
    if (_262_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_262_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _262_f.aoParams.z) + 0.5f.xx;
    float2 _300 = abs(uv - 0.5f.xx);
    if (any(bool2(_300.x > 0.499000012874603271484375f.xx.x, _300.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _335 = m;
    float3 _337 = _335.xyz * 40.0f;
    m.x = _337.x;
    m.y = _337.y;
    m.z = _337.z;
    float _374 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _374;
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_384.Load(li * 80 + 44)));
    uint count = uint(asfloat(_384.Load(li * 80 + 72)));
    float _400;
    if (li == 0u)
    {
        float3 param = N;
        _400 = sunFar(param);
    }
    else
    {
        _400 = 1.0f;
    }
    float wide = _400;
    bool _412 = (first < 0) || (count == 0u);
    bool _421;
    if (!_412)
    {
        _421 = _262_f.counts.z == 0u;
    }
    else
    {
        _421 = _412;
    }
    if (_421)
    {
        return wide;
    }
    float param_1 = (_262_f.shadowParams.w - vViewDepth) / (_262_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _464 = count > 1u;
    bool _472;
    if (_464)
    {
        _472 = zd > _262_f.cascadeSplits.x;
    }
    else
    {
        _472 = _464;
    }
    if (_472)
    {
        vi++;
    }
    bool _479 = count > 2u;
    bool _486;
    if (_479)
    {
        _486 = zd > _262_f.cascadeSplits.y;
    }
    else
    {
        _486 = _479;
    }
    if (_486)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_384.Load(li * 80 + 64)) * asfloat(_501.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _513 = asfloat(uint4x4(_501.Load4(vi * 96 + 0), _501.Load4(vi * 96 + 16), _501.Load4(vi * 96 + 32), _501.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _513);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _531 = abs(uv - 0.5f.xx);
    bool _534 = any(bool2(_531.x > 0.5f.xx.x, _531.y > 0.5f.xx.y));
    bool _541;
    if (!_534)
    {
        _541 = c.z > 1.0f;
    }
    else
    {
        _541 = _534;
    }
    if (_541)
    {
        return wide;
    }
    float4 r = asfloat(_501.Load4(vi * 96 + 64));
    float t = _262_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_262_f.aoParams.y > 0.75f)
    {
        float3 _596 = float3(uv, c.z);
        float _607 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _596.xy, _596.z), fade * asfloat(_384.Load(li * 80 + 60))));
        return _607;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_501.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_501.Load(vi * 96 + 8)), asfloat(_501.Load(vi * 96 + 24)), asfloat(_501.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
    float gap = 0.02999999932944774627685546875f / range;
    float reach = clamp(0.3400000035762786865234375f / texelW, 2.0f, 26.0f) * t;
    float2 lo = r.xy + (1.5f * t).xx;
    float2 hi = (r.xy + r.zw) - (1.5f * t).xx;
    float2 sz = (1.0f / t).xx;
    for (int i = 0; i < 12; i++)
    {
        float q = sqrt((float(i) + 0.5f) / 12.0f);
        float w = float(i) * 2.3999631404876708984375f;
        float2 o = float2(cos(w), sin(w)) * q;
        o = float2((o.x * ct) - (o.y * st), (o.x * st) + (o.y * ct));
        float z = tAtlas.Load(int3(int2(clamp(uv + (o * reach), lo, hi) * sz), 0)).x;
        if (z < (c.z - gap))
        {
            far_ += z;
            hits += 1.0f;
        }
    }
    if (hits < 0.5f)
    {
        return wide;
    }
    float metres = (c.z - (far_ / hits)) * range;
    float soft = clamp((metres * 0.02999999932944774627685546875f) / texelW, 0.89999997615814208984375f, 22.0f) * t;
    float s2 = 0.0f;
    for (int i_1 = 0; i_1 < 24; i_1++)
    {
        float q_1 = sqrt((float(i_1) + 0.5f) / 24.0f);
        float w_1 = float(i_1) * 2.3999631404876708984375f;
        float2 o_1 = float2(cos(w_1), sin(w_1)) * q_1;
        o_1 = float2((o_1.x * ct) - (o_1.y * st), (o_1.x * st) + (o_1.y * ct));
        float3 _848 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _848.xy, _848.z);
    }
    float _865 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_384.Load(li * 80 + 60))));
    return _865;
}

float spotAttenuation(float cosAngle, float cosOuter, float invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate(param);
    return t * t;
}

float3 glassSky(float3 R)
{
    float h = ((0.0900000035762786865234375f + (0.017999999225139617919921875f * sin((R.x * 9.0f) + 1.2999999523162841796875f))) + (0.01200000010430812835693359375f * sin(R.z * 14.0f))) + (0.006000000052154064178466796875f * sin((R.x - R.z) * 41.0f));
    float param = R.y;
    float3 s = lerp(_262_f.skyHorizon.xyz, _262_f.skyZenith.xyz, saturate(param).xxx) * _262_f.skyZenith.w;
    float param_1 = dot(R, _262_f.sunDir.xyz);
    float g = saturate(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (_262_f.sunColor.xyz * ((0.100000001490116119384765625f * g) + (0.449999988079071044921875f * pow(g, 24.0f))));
    return lerp(s * 0.2199999988079071044921875f, s, smoothstep(h - 0.0500000007450580596923828125f, h + 0.0500000007450580596923828125f, R.y).xxx);
}

float3 skyAt(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    float3 _976 = lerp(_262_f.groundColor.xyz, lerp(_262_f.skyHorizon.xyz, _262_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _262_f.skyZenith.w;
    return _976;
}

void frag_main()
{
    uint mi = _1077.Load(vInstance * 160 + 128);
    uint flags = _1089.Load(mi * 96 + 80);
    uint uvSets = _1089.Load(mi * 96 + 84);
    uint fw = _1077.Load(vInstance * 160 + 140);
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125f;
        float2 param = gl_FragCoord.xy;
        float n = ign(param);
        bool _1122;
        if ((fw & 8u) != 0u)
        {
            _1122 = n < t;
        }
        else
        {
            _1122 = n >= t;
        }
        if (_1122)
        {
            discard;
        }
    }
    float4 xf = asfloat(_1089.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _1170 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_1170.x ? uv1.x : uv0.x, _1170.y ? uv1.y : uv0.y)) * asfloat(_1089.Load4(mi * 96 + 0));
    if (vUV1.y < (-0.89999997615814208984375f))
    {
        float param_1 = 2.0f + vUV1.y;
        float4 _1188 = base;
        float3 _1190 = _1188.xyz * saturate(param_1);
        base.x = _1190.x;
        base.y = _1190.y;
        base.z = _1190.z;
    }
    if (!(_262_f.aoParams.y > 0.75f))
    {
        float _1208_tmp = tBase.CalculateLevelOfDetail(smp, uv0);
        float2 _1208 = _1208_tmp.xx;
        float ql = _1208.x;
        if (ql > (-0.5f))
        {
            float4 _1214 = base;
            float param_2 = (ql * 0.699999988079071044921875f) - 0.3499999940395355224609375f;
            float3 _1240 = lerp(_1214.xyz, tBase.SampleLevel(smp, uv0, max(ql, 0.0f) + 1.2000000476837158203125f).xyz * asfloat(_1089.Load4(mi * 96 + 0)).xyz, (0.4000000059604644775390625f * saturate(param_2)).xxx);
            base.x = _1240.x;
            base.y = _1240.y;
            base.z = _1240.z;
        }
    }
    float _1251_tmp = tBase.CalculateLevelOfDetail(smp, uv0);
    float2 _1251 = _1251_tmp.xx;
    base.w *= (1.0f + (0.300000011920928955078125f * max(0.0f, _1251.x)));
    float3 gn = cross(ddx(vWorldPos), ddy(vWorldPos));
    float e = dot(gn, _262_f.cameraPos.xyz - vWorldPos);
    base.w *= smoothstep(0.0040000001899898052215576171875f, 0.0599999986588954925537109375f, (e * e) / max(dot(gn, gn) * dot(_262_f.cameraPos.xyz - vWorldPos, _262_f.cameraPos.xyz - vWorldPos), 9.9999996826552253889678874634872e-21f));
    float param_3 = ((base.w - asfloat(_1089.Load(mi * 96 + 52))) / max(fwidth(base.w), 9.9999997473787516355514526367188e-05f)) + 0.5f;
    float cover = saturate(param_3);
    if (cover < 0.0199999995529651641845703125f)
    {
        discard;
    }
    float4 mr = asfloat(_1089.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        bool2 _1349 = (((uvSets >> 2u) & 1u) != 0u).xx;
        float3 rgb = tMetal.Sample(smp, float2(_1349.x ? uv1.x : uv0.x, _1349.y ? uv1.y : uv0.y)).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
    }
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_1089.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _1392 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_1392.x ? uv1.x : uv0.x, _1392.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = _262_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    bool _1432 = ((flags & 8u) != 0u) && true;
    bool _1439;
    if (_1432)
    {
        _1439 = !(_262_f.aoParams.y > 0.75f);
    }
    else
    {
        _1439 = _1432;
    }
    if (_1439)
    {
        bool2 _1453 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_1453.x ? uv1.x : uv0.x, _1453.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1471 = nt;
        float2 _1473 = _1471.xy * mr.w;
        nt.x = _1473.x;
        nt.y = _1473.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        outColor = float4(base.xyz + emissive, 1.0f);
        if (vUV1.y > 0.0f)
        {
            float3 sky0 = lerp(_262_f.groundColor.xyz, _262_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _262_f.skyZenith.w;
            float3 param_4 = base.xyz;
            float3 param_5 = vTangent.xyz;
            float2 param_6 = vUV1;
            float param_7 = rough;
            float3 param_8 = vWorldPos;
            float3 param_9 = toEye / dist.xxx;
            float3 param_10 = sky0;
            float3 _1561 = nxInterior(param_4, param_5, param_6, param_7, param_8, param_9, param_10);
            float3 _1573 = _1561 + ((((base.xyz * 0.300000011920928955078125f) + 0.0199999995529651641845703125f.xxx) * sky0) * smoothstep(10.0f, 40.0f, dist));
            outColor.x = _1573.x;
            outColor.y = _1573.y;
            outColor.z = _1573.z;
            float dens = _262_f.fogColor.w;
            float fd = dist - _262_f.fogParams.z;
            if ((dens > 0.0f) && (fd > 0.0f))
            {
                float k = max(_262_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
                float dh = k * (vWorldPos.y - _262_f.cameraPos.y);
                float e0 = exp((-k) * (_262_f.cameraPos.y - _262_f.fogParams.y));
                float _1625;
                if (abs(dh) > 0.001000000047497451305389404296875f)
                {
                    _1625 = (e0 * (1.0f - exp(-dh))) / dh;
                }
                else
                {
                    _1625 = e0;
                }
                float fh = _1625;
                float4 _1639 = outColor;
                float3 _1657 = lerp(_1639.xyz, _262_f.fogColor.xyz, min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _262_f.fogParams.w).xxx);
                outColor.x = _1657.x;
                outColor.y = _1657.y;
                outColor.z = _1657.z;
            }
        }
        return;
    }
    bool glass = rough < 0.100000001490116119384765625f;
    float alpha = 1.0f;
    rough = clamp(rough, 0.07999999821186065673828125f, 1.0f);
    float param_11 = metallic;
    metallic = saturate(param_11);
    float3 diffuse = base.xyz * (1.0f - metallic);
    float3 f0 = lerp((0.07999999821186065673828125f * mr.z).xxx, base.xyz, metallic.xxx);
    float param_12 = dot(N, V);
    float NoV = saturate(param_12);
    float fr = 1.0f - NoV;
    fr *= fr;
    fr *= fr;
    fr = 0.0f;
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    uint dirs = min(_262_f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -asfloat(_384.Load4(i * 80 + 16)).xyz;
        float NoL = dot(N, L);
        uint param_13 = i;
        float3 param_14 = vNormal;
        float sh = 0.23999999463558197021484375f + (0.7599999904632568359375f * sunShadow(param_13, param_14));
        float param_15 = -dot(V, L);
        float back = saturate(param_15);
        back *= back;
        float param_16 = (NoL * 0.7799999713897705078125f) + 0.2199999988079071044921875f;
        lit += (asfloat(_384.Load4(i * 80 + 32)).xyz * ((sh * ((saturate(param_16) * 1.08000004291534423828125f) + ((0.550000011920928955078125f * back) * back))) * 0.3183098733425140380859375f));
    }
    uint n_1 = _1077.Load(vInstance * 160 + 136) & 255u;
    for (uint k_1 = 0u; k_1 < n_1; k_1++)
    {
        uint li = (_1077.Load(vInstance * 160 + (k_1 >> uint(2)) * 4 + 144) >> ((k_1 & 3u) * 8u)) & 255u;
        float3 d_1 = asfloat(_384.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = asfloat(_384.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float param_21 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0f)) * saturate(param_21);
        if (uint(asfloat(_384.Load(li * 80 + 28))) == 2u)
        {
            float param_22 = dot((-d_1) * rsqrt(d2), asfloat(_384.Load4(li * 80 + 16)).xyz);
            float param_23 = asfloat(_384.Load(li * 80 + 48));
            float param_24 = asfloat(_384.Load(li * 80 + 52));
            att *= spotAttenuation(param_22, param_23, param_24);
        }
        att *= 0.4000000059604644775390625f;
        lit += (asfloat(_384.Load4(li * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 amb = lerp(_262_f.groundColor.xyz, _262_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _262_f.skyZenith.w;
    if (_262_f.aoParams.x > 0.5f)
    {
        float corner = tCorner.SampleLevel(smp, gl_FragCoord.xy / _262_f.cameraParams.zw, 0.0f).x;
        amb *= lerp(float3(corner * corner, corner, corner), corner.xxx, (0.60000002384185791015625f + (0.4000000059604644775390625f * corner)).xxx);
        lit *= (0.550000011920928955078125f + (0.449999988079071044921875f * corner));
    }
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    if (rough >= 0.60000002384185791015625f)
    {
        col += (amb * ((f0 * 0.800000011920928955078125f) + ((1.0f.xxx - f0) * ((fr * (1.0f - rough)) * 0.5f))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _2089;
        if (glass)
        {
            float3 param_25 = R;
            _2089 = glassSky(param_25);
        }
        else
        {
            float3 param_26 = R;
            _2089 = skyAt(param_26);
        }
        col += (_2089 * (f0 + (((1.0f.xxx - f0) * fr) * (1.0f - rough))));
    }
    float dens_1 = _262_f.fogColor.w;
    float fd_1 = dist - _262_f.fogParams.z;
    if ((dens_1 > 0.0f) && (fd_1 > 0.0f))
    {
        float k_2 = max(_262_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _262_f.cameraPos.y - _262_f.fogParams.y;
        float dh_1 = k_2 * (vWorldPos.y - _262_f.cameraPos.y);
        float e0_1 = exp((-k_2) * h0);
        float _2156;
        if (abs(dh_1) > 0.001000000047497451305389404296875f)
        {
            _2156 = (e0_1 * (1.0f - exp(-dh_1))) / dh_1;
        }
        else
        {
            _2156 = e0_1;
        }
        float fh_1 = _2156;
        float amount = min(1.0f - exp(((-dens_1) * fd_1) * max(fh_1, 0.0f)), _262_f.fogParams.w);
        float param_27 = -dot(V, _262_f.sunDir.xyz);
        float s = saturate(param_27);
        s *= s;
        s *= s;
        s *= s;
        col = lerp(col, (_262_f.fogColor.xyz + ((_262_f.sunColor.xyz * s) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
    }
    alpha = cover;
    outColor = float4(col, alpha);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_FragCoord = stage_input.gl_FragCoord;
    gl_FragCoord.w = 1.0 / gl_FragCoord.w;
    gl_FrontFacing = stage_input.gl_FrontFacing;
    vWorldPos = stage_input.vWorldPos;
    vViewDepth = stage_input.vViewDepth;
    vInstance = stage_input.vInstance;
    vUV = stage_input.vUV;
    vUV1 = stage_input.vUV1;
    vNormal = stage_input.vNormal;
    vTangent = stage_input.vTangent;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
