// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_TRANSLUCENT. Do not edit.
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
    FrameUniforms _646_f : packoffset(c0);
};

ByteAddressBuffer _760 : register(t5, space1);
ByteAddressBuffer _876 : register(t6, space1);
ByteAddressBuffer _1448 : register(t2, space1);
ByteAddressBuffer _1460 : register(t3, space1);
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

float roomHash(inout float2 p, float s)
{
    p = frac((p * float2(0.103100001811981201171875f, 0.112999998033046722412109375f)) + (s * 0.071000002324581146240234375f).xx);
    p += dot(p, p.yx + 33.3300018310546875f.xx).xx;
    return frac(((p.x + p.y) * p.x) * 7.13000011444091796875f);
}

float3 nxRoom(Texture2D<float4> atlas, SamplerState smp_1, float2 uv, float3 N, float3 T, float3 V, float night, float3 sky, float3 tint, out float2 tilt)
{
    float lod = log2(max(max(length(ddx(uv)), length(ddy(uv))) * 1024.0f, 1.0f));
    float2 g = uv * 4.0f;
    float2 cell = floor(g);
    float2 p = g - cell;
    float2 key = cell + (floor((N.xz * 7.0f) + 0.5f.xx) * 17.0f);
    float2 pane = floor(uv * float2(8.0f, 4.0f));
    float2 param = pane;
    float param_1 = 1.0f;
    float _352 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0f;
    float _356 = roomHash(param_2, param_3);
    tilt = (float2(_352, _356) - 0.5f.xx) * 0.02199999988079071044921875f;
    float2 param_4 = key;
    float param_5 = 3.0f;
    float _367 = roomHash(param_4, param_5);
    float r1 = _367;
    float2 param_6 = key;
    float param_7 = 4.0f;
    float _372 = roomHash(param_6, param_7);
    float r2 = _372;
    float2 param_8 = key;
    float param_9 = 5.0f;
    float _378 = roomHash(param_8, param_9);
    float r3 = _378;
    float2 param_10 = key;
    float param_11 = 6.0f;
    float _384 = roomHash(param_10, param_11);
    float r4 = _384;
    float3 d = float3((-dot(V, T)) / 3.0f, V.y / 3.400000095367431640625f, max(dot(V, N), 0.02999999932944774627685546875f) / 4.5f);
    if (r3 > 0.5f)
    {
        p.x = 1.0f - p.x;
        d.x = -d.x;
    }
    float3 _414 = d;
    float3 _418 = d;
    float2 _420 = abs(_418.xy);
    bool2 _422 = bool2(_420.x < 9.9999997473787516355514526367188e-06f.xx.x, _420.y < 9.9999997473787516355514526367188e-06f.xx.y);
    float2 _423 = float2(_422.x ? 9.9999997473787516355514526367188e-06f.xx.x : _414.xy.x, _422.y ? 9.9999997473787516355514526367188e-06f.xx.y : _414.xy.y);
    d.x = _423.x;
    d.y = _423.y;
    float2 t = (step(0.0f.xx, d.xy) - p) / d.xy;
    float k = min(min(t.x, t.y), 1.0f / d.z);
    float3 hit = float3(p, 0.0f) + (d * k);
    float2 q = clamp(0.5f.xx + ((hit.xy - 0.5f.xx) / (1.0f + hit.z).xx), 0.008000000379979610443115234375f.xx, 0.99199998378753662109375f.xx);
    float3 c = atlas.SampleLevel(smp_1, (floor(float2(r1, r2) * 3.999000072479248046875f) + q) * 0.25f, min(lod, 5.0f)).xyz;
    float lamp = float(r4 < 0.4600000083446502685546875f);
    float3 warm = lerp(float3(1.0f, 0.7200000286102294921875f, 0.4199999868869781494140625f), float3(0.949999988079071044921875f, 0.980000019073486328125f, 1.0f), (r1 * r1).xxx);
    float3 light = ((sky * lerp(0.949999988079071044921875f, 0.3400000035762786865234375f, hit.z)) + ((warm * lamp) * lerp(0.300000011920928955078125f, 1.0f, night))) + (float3(0.014999999664723873138427734375f, 0.0199999995529651641845703125f, 0.0350000001490116119384765625f) * night);
    c *= light;
    if (r2 < 0.4199999868869781494140625f)
    {
        float w = 0.100000001490116119384765625f + (0.3400000035762786865234375f * r1);
        float e = min(p.x, 1.0f - p.x);
        if (e < w)
        {
            c = (lerp(float3(0.62000000476837158203125f, 0.60000002384185791015625f, 0.560000002384185791015625f), float3(0.449999988079071044921875f, 0.5f, 0.540000021457672119140625f), r3.xxx) * (0.7799999713897705078125f + (0.2199999988079071044921875f * sin(e * 95.0f)))) * ((sky * 0.75f) + ((warm * lamp) * lerp(0.119999997317790985107421875f, 0.4199999868869781494140625f, night)));
        }
    }
    float2 f = frac(uv * float2(8.0f, 4.0f));
    float2 aa = max(fwidth(uv * float2(8.0f, 4.0f)), 9.9999997473787516355514526367188e-05f.xx);
    float2 m = min(f, 1.0f.xx - f) * float2(1.5f, 3.400000095367431640625f);
    float2 a2 = aa * float2(1.5f, 3.400000095367431640625f);
    float fr = min(smoothstep(0.0350000001490116119384765625f - a2.x, 0.0350000001490116119384765625f + a2.x, m.x), smoothstep(0.0599999986588954925537109375f - a2.y, 0.0599999986588954925537109375f + a2.y, m.y));
    return lerp(sky * 0.0350000001490116119384765625f, (c * tint) * 0.86000001430511474609375f, fr.xxx);
}

float sunFar(float3 N)
{
    if (_646_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_646_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _646_f.aoParams.z) + 0.5f.xx;
    float2 _683 = abs(uv - 0.5f.xx);
    if (any(bool2(_683.x > 0.499000012874603271484375f.xx.x, _683.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _712 = m;
    float3 _714 = _712.xyz * 40.0f;
    m.x = _714.x;
    m.y = _714.y;
    m.z = _714.z;
    float _750 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _750;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_760.Load(li * 80 + 44)));
    uint count = uint(asfloat(_760.Load(li * 80 + 72)));
    float _776;
    if (li == 0u)
    {
        float3 param = N;
        _776 = sunFar(param);
    }
    else
    {
        _776 = 1.0f;
    }
    float wide = _776;
    bool _788 = (first < 0) || (count == 0u);
    bool _797;
    if (!_788)
    {
        _797 = _646_f.counts.z == 0u;
    }
    else
    {
        _797 = _788;
    }
    if (_797)
    {
        return wide;
    }
    float param_1 = (_646_f.shadowParams.w - vViewDepth) / (_646_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _839 = count > 1u;
    bool _847;
    if (_839)
    {
        _847 = zd > _646_f.cascadeSplits.x;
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
        _861 = zd > _646_f.cascadeSplits.y;
    }
    else
    {
        _861 = _854;
    }
    if (_861)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_760.Load(li * 80 + 64)) * asfloat(_876.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _888 = asfloat(uint4x4(_876.Load4(vi * 96 + 0), _876.Load4(vi * 96 + 16), _876.Load4(vi * 96 + 32), _876.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _888);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _906 = abs(uv - 0.5f.xx);
    bool _909 = any(bool2(_906.x > 0.5f.xx.x, _906.y > 0.5f.xx.y));
    bool _916;
    if (!_909)
    {
        _916 = c.z > 1.0f;
    }
    else
    {
        _916 = _909;
    }
    if (_916)
    {
        return wide;
    }
    float4 r = asfloat(_876.Load4(vi * 96 + 64));
    float t = _646_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_646_f.aoParams.y > 0.75f)
    {
        float3 _971 = float3(uv, c.z);
        float _982 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _971.xy, _971.z), fade * asfloat(_760.Load(li * 80 + 60))));
        return _982;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_876.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_876.Load(vi * 96 + 8)), asfloat(_876.Load(vi * 96 + 24)), asfloat(_876.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _1220 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _1220.xy, _1220.z);
    }
    float _1237 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_760.Load(li * 80 + 60))));
    return _1237;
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
    float3 s = lerp(_646_f.skyHorizon.xyz, _646_f.skyZenith.xyz, saturate(param).xxx) * _646_f.skyZenith.w;
    float param_1 = dot(R, _646_f.sunDir.xyz);
    float g = saturate(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (_646_f.sunColor.xyz * ((0.100000001490116119384765625f * g) + (0.449999988079071044921875f * pow(g, 24.0f))));
    return lerp(s * 0.2199999988079071044921875f, s, smoothstep(h - 0.0500000007450580596923828125f, h + 0.0500000007450580596923828125f, R.y).xxx);
}

float3 skyAt(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    float3 _1348 = lerp(_646_f.groundColor.xyz, lerp(_646_f.skyHorizon.xyz, _646_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _646_f.skyZenith.w;
    return _1348;
}

void frag_main()
{
    uint mi = _1448.Load(vInstance * 160 + 128);
    uint flags = _1460.Load(mi * 96 + 80);
    uint uvSets = _1460.Load(mi * 96 + 84);
    float4 xf = asfloat(_1460.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _1503 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_1503.x ? uv1.x : uv0.x, _1503.y ? uv1.y : uv0.y)) * asfloat(_1460.Load4(mi * 96 + 0));
    float4 mr = asfloat(_1460.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        bool2 _1537 = (((uvSets >> 2u) & 1u) != 0u).xx;
        float3 rgb = tMetal.Sample(smp, float2(_1537.x ? uv1.x : uv0.x, _1537.y ? uv1.y : uv0.y)).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
    }
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_1460.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _1580 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_1580.x ? uv1.x : uv0.x, _1580.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = _646_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    bool _1621 = ((flags & 8u) != 0u) && true;
    bool _1628;
    if (_1621)
    {
        _1628 = !(_646_f.aoParams.y > 0.75f);
    }
    else
    {
        _1628 = _1621;
    }
    if (_1628)
    {
        bool2 _1642 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_1642.x ? uv1.x : uv0.x, _1642.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1660 = nt;
        float2 _1662 = _1660.xy * mr.w;
        nt.x = _1662.x;
        nt.y = _1662.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    bool water = (flags & 256u) != 0u;
    float nearF = 1.0f;
    if (water)
    {
        float param = (dist - 8.0f) / 80.0f;
        nearF = 1.0f - saturate(param);
        float tm = _646_f.cameraParams.y;
        float2 wq = vWorldPos.xz + _646_f.worldOrigin.xz;
        float2 w1 = (wq * 0.89999997615814208984375f) + (float2(0.699999988079071044921875f, 0.4000000059604644775390625f) * tm);
        float2 w2 = (wq * 2.099999904632568359375f) - (float2(0.5f, -0.800000011920928955078125f) * tm);
        float2 rip = float2((cos(w1.x + (w1.y * 0.60000002384185791015625f)) * 0.60000002384185791015625f) + (cos((w2.x * 1.2999999523162841796875f) - w2.y) * 0.3499999940395355224609375f), (cos(w1.y - (w1.x * 0.5f)) * 0.60000002384185791015625f) + (cos((w2.y * 1.10000002384185791015625f) + (w2.x * 0.699999988079071044921875f)) * 0.3499999940395355224609375f));
        float _1795;
        if (uv1.x > 0.0f)
        {
            _1795 = smoothstep(420.0f, 90.0f, dist);
        }
        else
        {
            _1795 = 1.0f;
        }
        N = normalize(N + (float3(rip.x, 0.0f, rip.y) * ((0.02999999932944774627685546875f + (0.0599999986588954925537109375f * nearF)) * _1795)));
        rough = 0.119999997317790985107421875f;
        metallic = 0.0f;
        if (uv1.x > 0.0f)
        {
            float _1817;
            if (vUV.y > 0.5f)
            {
                _1817 = vUV.x;
            }
            else
            {
                _1817 = (tMetal.Sample(smp, uv1).x * 8.0f) - 1.0f;
            }
            float deep = _1817;
            float2 q = wq;
            float param_1 = 0.5f + (3.0f * (tEmissive.SampleBias(smp, (q * 0.0309999994933605194091796875f) + (float2(0.006000000052154064178466796875f, 0.0040000001899898052215576171875f) * tm), 3.0f).x - 0.5f));
            float n1 = saturate(param_1);
            float param_2 = 0.5f + (3.0f * (tEmissive.SampleBias(smp, (q * 0.0670000016689300537109375f) - (float2(0.007000000216066837310791015625f, -0.0089999996125698089599609375f) * tm), 2.5f).z - 0.5f));
            float n2 = saturate(param_2);
            float clear = exp((-max(deep, 0.0f)) * 0.85000002384185791015625f);
            float3 _1903 = lerp(float3(0.00999999977648258209228515625f, 0.07500000298023223876953125f, 0.104999996721744537353515625f), float3(0.07500000298023223876953125f, 0.300000011920928955078125f, 0.2750000059604644775390625f), clear.xxx) * (0.800000011920928955078125f + (0.4000000059604644775390625f * tEmissive.Sample(smp, (q * 0.00449999980628490447998046875f) + 0.20000000298023223876953125f.xx).x));
            base.x = _1903.x;
            base.y = _1903.y;
            base.z = _1903.z;
            base.w = lerp(1.0f, 0.300000011920928955078125f, clear);
            float web = smoothstep(0.100000001490116119384765625f, 0.0199999995529651641845703125f, abs((n1 + n2) - 1.0f));
            float _line = smoothstep(0.800000011920928955078125f, 1.0f, sin(((deep * 6.5f) + (tm * 0.89999997615814208984375f)) + ((n1 - 0.5f) * 2.400000095367431640625f)));
            float foam = (smoothstep(0.20000000298023223876953125f, 0.02999999932944774627685546875f, deep + ((n2 - 0.5f) * 0.3400000035762786865234375f)) * (0.300000011920928955078125f + (0.699999988079071044921875f * smoothstep(0.300000011920928955078125f, 0.62000000476837158203125f, n1)))) + (((_line * smoothstep(1.2999999523162841796875f, 0.300000011920928955078125f, deep)) * smoothstep(0.300000011920928955078125f, 0.64999997615814208984375f, n2)) * 0.75f);
            float param_3 = foam;
            foam = saturate(param_3) * step(-0.949999988079071044921875f, deep);
            float4 _1963 = base;
            float3 _1968 = lerp(_1963.xyz, float3(0.7799999713897705078125f, 0.819999992847442626953125f, 0.819999992847442626953125f), foam.xxx);
            base.x = _1968.x;
            base.y = _1968.y;
            base.z = _1968.z;
            base.w = max(base.w, 0.949999988079071044921875f * foam);
            rough = lerp(lerp(0.119999997317790985107421875f, 0.3400000035762786865234375f, smoothstep(80.0f, 420.0f, dist)), 0.699999988079071044921875f, foam);
            float3 vNormal_1 = normalize(float3((rip.x * 0.0500000007450580596923828125f) + ((n1 - 0.5f) * 0.1599999964237213134765625f), 1.0f, (rip.y * 0.0500000007450580596923828125f) + ((n2 - 0.5f) * 0.1599999964237213134765625f)));
            float param_4 = dot(reflect(-V, vNormal_1), _646_f.sunDir.xyz);
            float s = saturate(param_4);
            float s2 = s * s;
            s2 *= s2;
            s2 *= s2;
            s2 *= s2;
            s2 *= s2;
            s2 *= s2;
            float param_5 = _646_f.sunDir.y * 12.0f;
            emissive += (_646_f.sunColor.xyz * ((((0.2199999988079071044921875f * s2) + ((((1.60000002384185791015625f * s2) * s2) * s2) * s2)) * (1.0f - foam)) * saturate(param_5)));
        }
        else
        {
            float2 q_1 = wq;
            float n1_1 = tEmissive.SampleBias(smp, (q_1 * 0.10999999940395355224609375f) + (float2(0.0130000002682209014892578125f, 0.0089999996125698089599609375f) * tm), 1.0f).x;
            float n2_1 = tEmissive.SampleBias(smp, (q_1 * 0.12999999523162841796875f) - (float2(0.010999999940395355224609375f, -0.01400000043213367462158203125f) * tm), 1.0f).z;
            float web_1 = smoothstep(0.07500000298023223876953125f, 0.0f, abs((n1_1 + n2_1) - 1.0f));
            float4 _2100 = base;
            float3 _2107 = lerp(_2100.xyz, float3(0.550000011920928955078125f, 0.85000002384185791015625f, 0.85000002384185791015625f), (0.60000002384185791015625f * web_1).xxx);
            base.x = _2107.x;
            base.y = _2107.y;
            base.z = _2107.z;
            base.w = lerp(base.w, 0.62000000476837158203125f, web_1);
        }
    }
    if ((flags & 4u) != 0u)
    {
        outColor = float4(base.xyz + emissive, 1.0f);
        if (vUV1.y > 0.0f)
        {
            float3 sky0 = lerp(_646_f.groundColor.xyz, _646_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _646_f.skyZenith.w;
            float3 param_6 = base.xyz;
            float3 param_7 = vTangent.xyz;
            float2 param_8 = vUV1;
            float param_9 = rough;
            float3 param_10 = vWorldPos;
            float3 param_11 = toEye / dist.xxx;
            float3 param_12 = sky0;
            float3 _2170 = nxInterior(param_6, param_7, param_8, param_9, param_10, param_11, param_12);
            float3 _2182 = _2170 + ((((base.xyz * 0.300000011920928955078125f) + 0.0199999995529651641845703125f.xxx) * sky0) * smoothstep(10.0f, 40.0f, dist));
            outColor.x = _2182.x;
            outColor.y = _2182.y;
            outColor.z = _2182.z;
            float dens = _646_f.fogColor.w;
            float fd = dist - _646_f.fogParams.z;
            if ((dens > 0.0f) && (fd > 0.0f))
            {
                float k = max(_646_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
                float dh = k * (vWorldPos.y - _646_f.cameraPos.y);
                float e0 = exp((-k) * (_646_f.cameraPos.y - _646_f.fogParams.y));
                float _2234;
                if (abs(dh) > 0.001000000047497451305389404296875f)
                {
                    _2234 = (e0 * (1.0f - exp(-dh))) / dh;
                }
                else
                {
                    _2234 = e0;
                }
                float fh = _2234;
                float4 _2248 = outColor;
                float3 _2266 = lerp(_2248.xyz, _646_f.fogColor.xyz, min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _646_f.fogParams.w).xxx);
                outColor.x = _2266.x;
                outColor.y = _2266.y;
                outColor.z = _2266.z;
            }
        }
        return;
    }
    bool glass = rough < 0.100000001490116119384765625f;
    if ((flags & 1024u) != 0u)
    {
        float3 T_1 = normalize(vTangent.xyz);
        float3 W = normalize(vNormal);
        float2 param_13 = uv0;
        float3 param_14 = W;
        float3 param_15 = T_1;
        float3 param_16 = toEye / dist.xxx;
        float param_17 = em.w;
        float3 param_18 = lerp(_646_f.groundColor.xyz, _646_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _646_f.skyZenith.w;
        float3 param_19 = asfloat(_1460.Load4(mi * 96 + 0)).xyz;
        float2 param_20;
        float3 _2323 = nxRoom(tBase, smp, param_13, param_14, param_15, param_16, param_17, param_18, param_19, param_20);
        float2 tilt = param_20;
        emissive = _2323;
        base.x = 0.0f;
        base.y = 0.0f;
        base.z = 0.0f;
        N = normalize((W + (T_1 * tilt.x)) + float3(0.0f, tilt.y, 0.0f));
    }
    float alpha = 1.0f;
    rough = clamp(rough, 0.07999999821186065673828125f, 1.0f);
    float param_21 = metallic;
    metallic = saturate(param_21);
    float3 diffuse = base.xyz * (1.0f - metallic);
    float3 f0 = lerp((0.07999999821186065673828125f * mr.z).xxx, base.xyz, metallic.xxx);
    float param_22 = dot(N, V);
    float NoV = saturate(param_22);
    float fr = 1.0f - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    uint dirs = min(_646_f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -asfloat(_760.Load4(i * 80 + 16)).xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0f)
        {
            continue;
        }
        uint param_23 = i;
        float3 param_24 = vNormal;
        float3 rad = asfloat(_760.Load4(i * 80 + 32)).xyz * (NoL * sunShadow(param_23, param_24));
        lit += (rad * 0.3183098733425140380859375f);
        bool _2429 = rough < 0.800000011920928955078125f;
        bool _2441;
        if (_2429)
        {
            bool _2440;
            if (!water)
            {
                _2440 = !(_646_f.aoParams.y > 0.75f);
            }
            else
            {
                _2440 = water;
            }
            _2441 = _2440;
        }
        else
        {
            _2441 = _2429;
        }
        if (_2441)
        {
            float3 H = normalize(V + L);
            float param_25 = dot(N, H);
            float NoH = saturate(param_25);
            float param_26 = dot(V, H);
            float VoH = saturate(param_26);
            float a = max(rough * rough, 0.01200000010430812835693359375f);
            float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0f;
            spec += (((f0 + ((1.0f.xxx - f0) * pow(1.0f - VoH, 5.0f))) * min((((a * a) / ((3.1415927410125732421875f * d) * d)) * 0.25f) / lerp(NoL * NoV, 1.0f, 0.25f + (0.75f * rough)), 64.0f)) * rad);
        }
    }
    uint n = _1448.Load(vInstance * 160 + 136) & 255u;
    for (uint k_1 = 0u; k_1 < n; k_1++)
    {
        uint li = (_1448.Load(vInstance * 160 + (k_1 >> uint(2)) * 4 + 144) >> ((k_1 & 3u) * 8u)) & 255u;
        float3 d_1 = asfloat(_760.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = asfloat(_760.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float param_27 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0f)) * saturate(param_27);
        if (uint(asfloat(_760.Load(li * 80 + 28))) == 2u)
        {
            float param_28 = dot((-d_1) * rsqrt(d2), asfloat(_760.Load4(li * 80 + 16)).xyz);
            float param_29 = asfloat(_760.Load(li * 80 + 48));
            float param_30 = asfloat(_760.Load(li * 80 + 52));
            att *= spotAttenuation(param_28, param_29, param_30);
        }
        if (glass && (rg > 20.0f))
        {
            float a_1 = max(dot(reflect(-V, N), d_1) * rsqrt(d2), 0.0f);
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            spec += (asfloat(_760.Load4(li * 80 + 32)).xyz * ((((((0.0500000007450580596923828125f * w) * w) / ((d2 * 0.0500000007450580596923828125f) + 1.0f)) * a_1) * a_1) * a_1));
        }
        lit += (asfloat(_760.Load4(li * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 amb = lerp(_646_f.groundColor.xyz, _646_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _646_f.skyZenith.w;
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    if (rough >= 0.60000002384185791015625f)
    {
        col += (amb * ((f0 * 0.800000011920928955078125f) + ((1.0f.xxx - f0) * ((fr * (1.0f - rough)) * 0.5f))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _2736;
        if (glass)
        {
            float3 param_31 = R;
            _2736 = glassSky(param_31);
        }
        else
        {
            float3 param_32 = R;
            _2736 = skyAt(param_32);
        }
        col += (_2736 * (f0 + (((1.0f.xxx - f0) * fr) * (1.0f - rough))));
    }
    alpha = base.w;
    if (water)
    {
        alpha = lerp(alpha, 1.0f, fr);
        float3 R_1 = reflect(-V, N);
        R_1.y = abs(R_1.y);
        float3 param_33 = R_1;
        col = ((((diffuse * (lit + amb)) * alpha) * (1.0f - (0.85000002384185791015625f * fr))) + (spec * lerp(1.0f, 0.2199999988079071044921875f, smoothstep(80.0f, 420.0f, dist)))) + (skyAt(param_33) * lerp(0.0199999995529651641845703125f, 0.85000002384185791015625f, fr));
    }
    else
    {
        col = ((diffuse * (lit + amb)) * alpha) + (col - (diffuse * (lit + amb)));
    }
    float dens_1 = _646_f.fogColor.w;
    float fd_1 = dist - _646_f.fogParams.z;
    if ((dens_1 > 0.0f) && (fd_1 > 0.0f))
    {
        float k_2 = max(_646_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _646_f.cameraPos.y - _646_f.fogParams.y;
        float dh_1 = k_2 * (vWorldPos.y - _646_f.cameraPos.y);
        float e0_1 = exp((-k_2) * h0);
        float _2860;
        if (abs(dh_1) > 0.001000000047497451305389404296875f)
        {
            _2860 = (e0_1 * (1.0f - exp(-dh_1))) / dh_1;
        }
        else
        {
            _2860 = e0_1;
        }
        float fh_1 = _2860;
        float amount = min(1.0f - exp(((-dens_1) * fd_1) * max(fh_1, 0.0f)), _646_f.fogParams.w);
        float param_34 = -dot(V, _646_f.sunDir.xyz);
        float s_1 = saturate(param_34);
        s_1 *= s_1;
        s_1 *= s_1;
        s_1 *= s_1;
        col = lerp(col, (_646_f.fogColor.xyz + ((_646_f.sunColor.xyz * s_1) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
    }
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
