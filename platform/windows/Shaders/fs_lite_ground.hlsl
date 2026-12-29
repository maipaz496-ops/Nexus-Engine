// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_GROUND. Do not edit.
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
Texture2D<float4> tAO : register(t4, space2);
Texture2D<float4> tNormal : register(t1, space2);
Texture2D<float4> tRough : register(t3, space2);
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

float3 skyAt(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    float3 _1348 = lerp(_646_f.groundColor.xyz, lerp(_646_f.skyHorizon.xyz, _646_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _646_f.skyZenith.w;
    return _1348;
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

void frag_main()
{
    uint mi = _1448.Load(vInstance * 160 + 128);
    uint flags = _1460.Load(mi * 96 + 80);
    uint uvSets = _1460.Load(mi * 96 + 84);
    float4 xf = asfloat(_1460.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.Sample(smp, uv1);
    float4 road = tMetal.Sample(smp, uv1);
    float2 gq = vWorldPos.xz;
    float bump = 0.0f;
    float4 g1 = tEmissive.Sample(smp, gq * 0.20999999344348907470703125f);
    float4 g2 = tEmissive.Sample(smp, (gq * 0.0309999994933605194091796875f) + 0.37000000476837158203125f.xx);
    float steep = smoothstep(0.949999988079071044921875f, 0.839999973773956298828125f, vNormal.y);
    float3 gx = ddx(vWorldPos) * 0.12999999523162841796875f;
    float3 gy = ddy(vWorldPos) * 0.12999999523162841796875f;
    float3 gp = vWorldPos * 0.12999999523162841796875f;
    if (steep > 0.0f)
    {
        float e = smoothstep(0.3499999940395355224609375f, 0.64999997615814208984375f, abs(vNormal.x) / ((abs(vNormal.x) + abs(vNormal.z)) + 9.9999997473787516355514526367188e-05f));
        g1 = lerp(g1, lerp(tEmissive.SampleGrad(smp, gp.xy, gx.xy, gy.xy), tEmissive.SampleGrad(smp, gp.zy, gx.zy, gy.zy), e.xxxx), steep.xxxx);
    }
    float stony = 0.5f;
    float3 an = abs(normalize(vNormal));
    float n0 = (g2.x - 0.5f) * 0.89999997615814208984375f;
    float3 q = vWorldPos;
    float3 qx = ddx(q);
    float3 qy = ddy(q);
    bool flat_ = (an.y + (n0 * 0.3499999940395355224609375f)) > 0.86000001430511474609375f;
    bool east = (an.x + n0) > an.z;
    float2 _1630;
    if (flat_)
    {
        _1630 = q.xz;
    }
    else
    {
        float2 _1637;
        if (east)
        {
            _1637 = q.zy * float2(1.0f, -1.0f);
        }
        else
        {
            _1637 = q.xy * float2(1.0f, -1.0f);
        }
        _1630 = _1637;
    }
    float2 rp = _1630;
    float2 _1653;
    if (flat_)
    {
        _1653 = qx.xz;
    }
    else
    {
        float2 _1660;
        if (east)
        {
            _1660 = qx.zy * float2(1.0f, -1.0f);
        }
        else
        {
            _1660 = qx.xy * float2(1.0f, -1.0f);
        }
        _1653 = _1660;
    }
    float2 rx = _1653;
    float2 _1674;
    if (flat_)
    {
        _1674 = qy.xz;
    }
    else
    {
        float2 _1681;
        if (east)
        {
            _1681 = qy.zy * float2(1.0f, -1.0f);
        }
        else
        {
            _1681 = qy.xy * float2(1.0f, -1.0f);
        }
        _1674 = _1681;
    }
    float2 ry = _1674;
    bool _1696 = base.w > 0.36000001430511474609375f;
    bool _1703;
    if (!_1696)
    {
        _1703 = base.y > 0.5f;
    }
    else
    {
        _1703 = _1696;
    }
    if (_1703)
    {
        float r1 = tAO.SampleGrad(smp, rp * 0.0599999986588954925537109375f, rx * 0.0599999986588954925537109375f, ry * 0.0599999986588954925537109375f).w;
        float r2 = tAO.SampleGrad(smp, (rp * 0.2899999916553497314453125f) + 0.310000002384185791015625f.xx, rx * 0.2899999916553497314453125f, ry * 0.2899999916553497314453125f).w;
        stony = lerp(r1, ((0.5f * r1) + (0.5f * r2)) + (0.5f * (r2 - 0.5f)), smoothstep(70.0f, 18.0f, length(_646_f.cameraPos.xyz - vWorldPos)) * 0.800000011920928955078125f);
    }
    float4 w = max(0.0f.xxxx, 1.0f.xxxx - abs((base.w * 3.0f).xxxx - float4(0.0f, 1.0f, 2.0f, 3.0f)));
    float away = smoothstep(25.0f, 110.0f, length(_646_f.cameraPos.xyz - vWorldPos));
    float powder = 0.0f;
    float param = (base.y - 0.2199999988079071044921875f) * 1.7000000476837158203125f;
    float t = saturate(param);
    bool _1788 = t > 0.0f;
    bool _1794;
    if (_1788)
    {
        _1794 = base.w < 0.800000011920928955078125f;
    }
    else
    {
        _1794 = _1788;
    }
    bool _1803;
    if (_1794)
    {
        _1803 = base.z > (base.x * 0.86000001430511474609375f);
    }
    else
    {
        _1803 = _1794;
    }
    if (_1803)
    {
        t = smoothstep(0.23999999463558197021484375f, 0.439999997615814208984375f, (((t + (0.550000011920928955078125f * smoothstep(0.930000007152557373046875f, 0.98500001430511474609375f, vNormal.y))) + ((g2.z - 0.5f) * 0.699999988079071044921875f)) + (clamp(stony - 0.5f, -0.300000011920928955078125f, 0.300000011920928955078125f) * 1.2999999523162841796875f)) - (0.5f * smoothstep(0.86000001430511474609375f, 0.660000026226043701171875f, vNormal.y)));
        float4 _1835 = base;
        float _1857 = base.z;
        float _1859 = base.x;
        float3 _1863 = lerp(_1835.xyz, lerp(float3(0.189999997615814208984375f, 0.16500000655651092529296875f, 0.14000000059604644775390625f), float3(0.430000007152557373046875f, 0.4900000095367431640625f, 0.579999983310699462890625f) * ((0.550000011920928955078125f + (0.3499999940395355224609375f * g2.w)) + (0.550000011920928955078125f * g2.x)), t.xxx), smoothstep(0.86000001430511474609375f, 0.949999988079071044921875f, _1857 / _1859).xxx);
        base.x = _1863.x;
        base.y = _1863.y;
        base.z = _1863.z;
        powder = t * smoothstep(0.86000001430511474609375f, 0.949999988079071044921875f, base.z / base.x);
        if (t < 0.5f)
        {
            w = float4(0.0f, 0.0f, 1.0f, 0.0f);
        }
    }
    float white = max(powder, smoothstep(0.5f, 0.7200000286102294921875f, base.y));
    float2 dx = ddx(gq) * 0.37999999523162841796875f;
    float2 dy = ddy(gq) * 0.37999999523162841796875f;
    float2 sq = gq * 0.37999999523162841796875f;
    bool _1904 = road.z < 0.25f;
    bool _1910;
    if (_1904)
    {
        _1910 = road.x < 0.89999997615814208984375f;
    }
    else
    {
        _1910 = _1904;
    }
    bool dirt = _1910;
    float4 lawn = 0.25f.xxxx;
    float4 soil = float4(0.25f, 0.25f, 0.25f, 0.4000000059604644775390625f);
    float3 street = 0.25f.xxx;
    if (w.x > 0.0f)
    {
        lawn = tNormal.SampleGrad(smp, sq, dx, dy);
    }
    if ((w.y > 0.0f) || dirt)
    {
        soil = tRough.SampleGrad(smp, (sq * 0.920000016689300537109375f) + 0.300000011920928955078125f.xx, dx * 0.920000016689300537109375f, dy * 0.920000016689300537109375f);
    }
    bool _1953 = w.w > 0.0f;
    bool _1960;
    if (!_1953)
    {
        _1960 = road.x < 0.89999997615814208984375f;
    }
    else
    {
        _1960 = _1953;
    }
    bool _1967;
    if (!_1960)
    {
        _1967 = base.x > 0.449999988079071044921875f;
    }
    else
    {
        _1967 = _1960;
    }
    if (_1967)
    {
        street = tAO.SampleGrad(smp, sq, dx, dy).xyz;
    }
    bool _1980 = w.x > 0.0f;
    bool _1986;
    if (_1980)
    {
        _1986 = w.y > 0.0f;
    }
    else
    {
        _1986 = _1980;
    }
    if (_1986)
    {
        float t_1 = smoothstep(0.300000011920928955078125f, 0.699999988079071044921875f, (w.x + (((lawn.w - soil.w) * 0.89999997615814208984375f) * (1.0f - (0.699999988079071044921875f * away)))) + ((g2.x - 0.5f) * 0.800000011920928955078125f));
        float d = (4.0f * w.x) * w.y;
        float4 _2028 = base;
        float3 _2030 = _2028.xyz * lerp(1.0f.xxx, lerp(float3(1.2200000286102294921875f, 0.959999978542327880859375f, 0.920000016689300537109375f), float3(0.800000011920928955078125f, 1.0499999523162841796875f, 0.7200000286102294921875f), t_1.xxx), d.xxx);
        base.x = _2030.x;
        base.y = _2030.y;
        base.z = _2030.z;
        w.x = t_1;
        w.y = 1.0f - t_1;
    }
    float dune = (smoothstep(0.37999999523162841796875f, 0.550000011920928955078125f, base.x) * w.y) * (1.0f - smoothstep(0.800000011920928955078125f, 0.949999988079071044921875f, base.z / max(base.x, 0.00999999977648258209228515625f)));
    float3 near = (((lawn.xyz * float3(3.349999904632568359375f, 3.5499999523162841796875f, 3.7000000476837158203125f)) * w.x) + (lerp(soil.xyz * 4.0f, (street.z * 4.0f).xxx, (0.800000011920928955078125f * dune).xxx) * w.y)) + (((0.2199999988079071044921875f + ((3.099999904632568359375f * stony) * stony)) * w.z) + ((4.0f * street.y) * w.w)).xxx;
    float large = lerp(1.0f, 2.0f * dot(g2, w), 0.3400000035762786865234375f + (0.20000000298023223876953125f * w.x));
    float param_1 = large * 0.5f;
    float4 _2136 = base;
    float3 _2138 = _2136.xyz * lerp(1.0f.xxx, lerp(float3(0.839999973773956298828125f, 0.959999978542327880859375f, 1.10000002384185791015625f), float3(1.13999998569488525390625f, 1.03999996185302734375f, 0.839999973773956298828125f), saturate(param_1).xxx), ((0.800000011920928955078125f * (1.0f - white)) * (w.x + (0.5f * w.y))).xxx);
    base.x = _2138.x;
    base.y = _2138.y;
    base.z = _2138.z;
    bump = ((((g1.z * 0.100000001490116119384765625f) * w.z) + (((soil.w * 0.04500000178813934326171875f) * w.y) * (1.0f - dune))) * (1.0f - away)) * (1.0f - (0.800000011920928955078125f * white));
    float4 _2176 = base;
    float3 _2178 = _2176.xyz * lerp(near * large, 1.0f.xxx, (0.86000001430511474609375f * white).xxx);
    base.x = _2178.x;
    base.y = _2178.y;
    base.z = _2178.z;
    float4 _2185 = base;
    float4 _2187 = base;
    float3 _2195 = lerp(_2185.xyz, _2187.xyz * float3(0.939999997615814208984375f, 0.980000019073486328125f, 1.059999942779541015625f), white.xxx);
    base.x = _2195.x;
    base.y = _2195.y;
    base.z = _2195.z;
    float4 _2211 = base;
    float3 _2213 = _2211.xyz * lerp(1.0f.xxx, float3(0.60000002384185791015625f, 0.680000007152557373046875f, 0.800000011920928955078125f), (w.z * (1.0f - white)).xxx);
    base.x = _2213.x;
    base.y = _2213.y;
    base.z = _2213.z;
    if (w.w > 0.800000011920928955078125f)
    {
        float2 t_2 = abs(frac(gq * 0.5f) - 0.5f.xx);
        float2 a2 = fwidth(gq) * 0.60000002384185791015625f;
        float2 j = clamp(1.0f.xx - (((0.5f.xx - t_2) - 0.0040000001899898052215576171875f.xx) / (0.0040000001899898052215576171875f.xx + a2)), 0.0f.xx, 1.0f.xx) * min(1.0f.xx, 0.01600000075995922088623046875f.xx / (0.0040000001899898052215576171875f.xx + a2));
        float4 _2285 = base;
        float3 _2287 = _2285.xyz * ((1.0f - (((0.449999988079071044921875f * max(j.x, j.y)) * (1.0f - away)) * smoothstep(0.800000011920928955078125f, 0.949999988079071044921875f, w.w))) * (0.939999997615814208984375f + (0.119999997317790985107421875f * frac(dot(floor(gq * 0.5f), float2(0.37000000476837158203125f, 0.61000001430511474609375f))))));
        base.x = _2287.x;
        base.y = _2287.y;
        base.z = _2287.z;
    }
    if (road.x < 0.560000002384185791015625f)
    {
        bump *= 0.3499999940395355224609375f;
    }
    if (road.x < 0.89999997615814208984375f)
    {
        float e_1 = (road.x - 0.5f) * 16.0f;
        float x = (road.y - 0.5f) * 16.0f;
        float aa = max(fwidth(e_1), 0.0500000007450580596923828125f);
        float h = soil.w - 0.5f;
        if (road.z < 0.25f)
        {
            float k = smoothstep(0.699999988079071044921875f, -0.5f, e_1 + (h * 2.2000000476837158203125f));
            float4 _2336 = base;
            float3 _2361 = lerp(_2336.xyz, ((float3(0.2150000035762786865234375f, 0.1500000059604644775390625f, 0.092000000178813934326171875f) * (soil.xyz * 4.0f)) * (0.75f + (0.5f * g2.y))) * (1.0f - (0.2199999988079071044921875f * smoothstep(0.3499999940395355224609375f, 0.0f, abs(abs(x) - 0.75f)))), k.xxx);
            base.x = _2361.x;
            base.y = _2361.y;
            base.z = _2361.z;
        }
        else
        {
            float3 stone = (float3(0.36000001430511474609375f, 0.3499999940395355224609375f, 0.324999988079071044921875f) * (4.0f * street.y)) * (0.85000002384185791015625f + (0.300000011920928955078125f * g2.w));
            if (road.z > 0.75f)
            {
                float4 _2387 = base;
                float3 _2403 = lerp(_2387.xyz, stone * ((e_1 < 0.1599999964237213134765625f) ? 1.25f : 1.0f), smoothstep(aa, -aa, e_1 - 2.2999999523162841796875f).xxx);
                base.x = _2403.x;
                base.y = _2403.y;
                base.z = _2403.z;
                float2 t_3 = abs(frac(gq * 0.83329999446868896484375f) - 0.5f.xx);
                if (e_1 > 0.180000007152557373046875f)
                {
                    float4 _2436 = base;
                    float3 _2438 = _2436.xyz * (1.0f - ((0.300000011920928955078125f * smoothstep(0.48199999332427978515625f, 0.495999991893768310546875f, max(t_3.x, t_3.y))) * (1.0f - away)));
                    base.x = _2438.x;
                    base.y = _2438.y;
                    base.z = _2438.z;
                }
            }
            else
            {
                float4 _2446 = base;
                float3 _2460 = lerp(_2446.xyz, float3(0.20000000298023223876953125f, 0.16500000655651092529296875f, 0.119999997317790985107421875f) * (0.60000002384185791015625f + (0.800000011920928955078125f * g2.y)), (0.75f * smoothstep(0.89999997615814208984375f, 0.0f, e_1 + h)).xxx);
                base.x = _2460.x;
                base.y = _2460.y;
                base.z = _2460.z;
            }
            float3 tar = (float3(0.06800000369548797607421875f, 0.06800000369548797607421875f, 0.071000002324581146240234375f) * (4.0f * street.x)) * (0.75f + (0.5f * g2.w));
            tar *= (1.0f - (((0.4199999868869781494140625f * smoothstep(0.02199999988079071044921875f, 0.0040000001899898052215576171875f, abs(g2.y - 0.4699999988079071044921875f))) + (0.300000011920928955078125f * smoothstep(0.62000000476837158203125f, 0.699999988079071044921875f, g2.x))) * (1.0f - away)));
            float s = 0.054999999701976776123046875f + (0.5f * aa);
            float _2506;
            if (road.z > 0.75f)
            {
                _2506 = 0.0f;
            }
            else
            {
                _2506 = smoothstep(s + (aa * 0.5f), s - (aa * 0.5f), abs(e_1 + 0.319999992847442626953125f));
            }
            float _line = _2506;
            float dash = smoothstep(s + (aa * 0.5f), s - (aa * 0.5f), abs(x)) * step(frac(dot(vWorldPos.xz, 0.1599999964237213134765625f.xx)), 0.5f);
            tar = lerp(tar, float3(0.550000011920928955078125f, 0.5299999713897705078125f, 0.4699999988079071044921875f), (((max(_line, dash) * road.w) * min(1.0f, 0.10999999940395355224609375f / s)) * 0.85000002384185791015625f).xxx);
            float4 _2560 = base;
            float3 _2569 = lerp(_2560.xyz, tar, smoothstep(aa, -aa, e_1).xxx);
            base.x = _2569.x;
            base.y = _2569.y;
            base.z = _2569.z;
        }
    }
    base.w = 1.0f;
    float4 mr = asfloat(_1460.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    metallic = 0.0f;
    rough = 0.949999988079071044921875f;
    float3 emissive = 0.0f.xxx;
    float4 em = 0.0f.xxxx;
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    if (!(_646_f.aoParams.y > 0.75f))
    {
        float3 px = ddx(vWorldPos);
        float3 py = ddy(vWorldPos);
        float3 g0 = normalize(vNormal);
        float3 r1_1 = cross(py, g0);
        float3 r2_1 = cross(g0, px);
        float det = dot(px, r1_1);
        float hx = ddx(bump);
        float hy = ddy(bump);
        float3 gr = (((r1_1 * hx) + (r2_1 * hy)) / (abs(det) + 1.0000000116860974230803549289703e-07f).xxx) * sign(det);
        float gl = length(gr);
        N = normalize(g0 - (gr * min(1.0f, 0.75f / max(gl, 9.9999997473787516355514526367188e-05f))));
    }
    float3 toEye = _646_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    bool _2681 = ((flags & 8u) != 0u) && false;
    bool _2688;
    if (_2681)
    {
        _2688 = !(_646_f.aoParams.y > 0.75f);
    }
    else
    {
        _2688 = _2681;
    }
    if (_2688)
    {
        bool2 _2701 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_2701.x ? uv1.x : uv0.x, _2701.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _2719 = nt;
        float2 _2721 = _2719.xy * mr.w;
        nt.x = _2721.x;
        nt.y = _2721.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        outColor = float4(base.xyz + emissive, 1.0f);
        if (vUV1.y > 0.0f)
        {
            float3 sky0 = lerp(_646_f.groundColor.xyz, _646_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _646_f.skyZenith.w;
            float3 param_2 = base.xyz;
            float3 param_3 = vTangent.xyz;
            float2 param_4 = vUV1;
            float param_5 = rough;
            float3 param_6 = vWorldPos;
            float3 param_7 = toEye / dist.xxx;
            float3 param_8 = sky0;
            float3 _2809 = nxInterior(param_2, param_3, param_4, param_5, param_6, param_7, param_8);
            float3 _2821 = _2809 + ((((base.xyz * 0.300000011920928955078125f) + 0.0199999995529651641845703125f.xxx) * sky0) * smoothstep(10.0f, 40.0f, dist));
            outColor.x = _2821.x;
            outColor.y = _2821.y;
            outColor.z = _2821.z;
            float dens = _646_f.fogColor.w;
            float fd = dist - _646_f.fogParams.z;
            if ((dens > 0.0f) && (fd > 0.0f))
            {
                float k_1 = max(_646_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
                float dh = k_1 * (vWorldPos.y - _646_f.cameraPos.y);
                float e0 = exp((-k_1) * (_646_f.cameraPos.y - _646_f.fogParams.y));
                float _2873;
                if (abs(dh) > 0.001000000047497451305389404296875f)
                {
                    _2873 = (e0 * (1.0f - exp(-dh))) / dh;
                }
                else
                {
                    _2873 = e0;
                }
                float fh = _2873;
                float4 _2887 = outColor;
                float3 _2905 = lerp(_2887.xyz, _646_f.fogColor.xyz, min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _646_f.fogParams.w).xxx);
                outColor.x = _2905.x;
                outColor.y = _2905.y;
                outColor.z = _2905.z;
            }
        }
        return;
    }
    bool glass = rough < 0.100000001490116119384765625f;
    if (mr.z <= 0.0f)
    {
        float param_9 = dot(N, V);
        float NoV = saturate(param_9);
        float fr = 1.0f - NoV;
        fr *= fr;
        fr *= fr;
        float3 li = lerp(_646_f.groundColor.xyz, _646_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _646_f.skyZenith.w;
        for (uint i = 0u; i < min(_646_f.counts.x, 2u); i++)
        {
            float param_10 = -dot(N, asfloat(_760.Load4(i * 80 + 16)).xyz);
            li += (asfloat(_760.Load4(i * 80 + 32)).xyz * (saturate(param_10) * 0.3183098733425140380859375f));
        }
        float3 col = (base.xyz * li) + emissive;
        if (rough < 0.60000002384185791015625f)
        {
            float3 param_11 = reflect(-V, N);
            col += (skyAt(param_11) * ((0.070000000298023223876953125f + (0.930000007152557373046875f * fr)) * (1.0f - rough)));
        }
        float dens_1 = _646_f.fogColor.w;
        float fd_1 = dist - _646_f.fogParams.z;
        if ((dens_1 > 0.0f) && (fd_1 > 0.0f))
        {
            float k_2 = max(_646_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
            float dh_1 = k_2 * (vWorldPos.y - _646_f.cameraPos.y);
            float e0_1 = exp((-k_2) * (_646_f.cameraPos.y - _646_f.fogParams.y));
            float _3051;
            if (abs(dh_1) > 0.001000000047497451305389404296875f)
            {
                _3051 = (e0_1 * (1.0f - exp(-dh_1))) / dh_1;
            }
            else
            {
                _3051 = e0_1;
            }
            float fh_1 = _3051;
            float param_12 = -dot(V, _646_f.sunDir.xyz);
            float s_1 = saturate(param_12);
            s_1 *= s_1;
            s_1 *= s_1;
            s_1 *= s_1;
            col = lerp(col, _646_f.fogColor.xyz + ((_646_f.sunColor.xyz * s_1) * 0.1500000059604644775390625f), min(1.0f - exp(((-dens_1) * fd_1) * max(fh_1, 0.0f)), _646_f.fogParams.w).xxx);
        }
        outColor = float4(col, 1.0f);
        return;
    }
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
        float3 _3160 = nxRoom(tBase, smp, param_13, param_14, param_15, param_16, param_17, param_18, param_19, param_20);
        float2 tilt = param_20;
        emissive = _3160;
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
    float NoV_1 = saturate(param_22);
    float fr_1 = 1.0f - NoV_1;
    fr_1 *= fr_1;
    fr_1 *= fr_1;
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    uint dirs = min(_646_f.counts.x, 2u);
    for (uint i_1 = 0u; i_1 < dirs; i_1++)
    {
        float3 L = -asfloat(_760.Load4(i_1 * 80 + 16)).xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0f)
        {
            continue;
        }
        uint param_23 = i_1;
        float3 param_24 = vNormal;
        float3 rad = asfloat(_760.Load4(i_1 * 80 + 32)).xyz * (NoL * sunShadow(param_23, param_24));
        lit += (rad * 0.3183098733425140380859375f);
        bool _3265 = rough < 0.800000011920928955078125f;
        bool _3272;
        if (_3265)
        {
            _3272 = !(_646_f.aoParams.y > 0.75f);
        }
        else
        {
            _3272 = _3265;
        }
        if (_3272)
        {
            float3 H = normalize(V + L);
            float param_25 = dot(N, H);
            float NoH = saturate(param_25);
            float param_26 = dot(V, H);
            float VoH = saturate(param_26);
            float a = max(rough * rough, 0.01200000010430812835693359375f);
            float d_1 = ((((NoH * a) * a) - NoH) * NoH) + 1.0f;
            spec += (((f0 + ((1.0f.xxx - f0) * pow(1.0f - VoH, 5.0f))) * min((((a * a) / ((3.1415927410125732421875f * d_1) * d_1)) * 0.25f) / lerp(NoL * NoV_1, 1.0f, 0.25f + (0.75f * rough)), 64.0f)) * rad);
        }
    }
    uint n = _1448.Load(vInstance * 160 + 136) & 255u;
    for (uint k_3 = 0u; k_3 < n; k_3++)
    {
        uint li_1 = (_1448.Load(vInstance * 160 + (k_3 >> uint(2)) * 4 + 144) >> ((k_3 & 3u) * 8u)) & 255u;
        float3 d_2 = asfloat(_760.Load4(li_1 * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_2, d_2);
        float rg = asfloat(_760.Load(li_1 * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x_1 = d2 / (rg * rg);
        float w_1 = 1.0f - (x_1 * x_1);
        float param_27 = dot(N, d_2) * rsqrt(d2);
        float att = ((w_1 * w_1) / (d2 + 1.0f)) * saturate(param_27);
        if (uint(asfloat(_760.Load(li_1 * 80 + 28))) == 2u)
        {
            float param_28 = dot((-d_2) * rsqrt(d2), asfloat(_760.Load4(li_1 * 80 + 16)).xyz);
            float param_29 = asfloat(_760.Load(li_1 * 80 + 48));
            float param_30 = asfloat(_760.Load(li_1 * 80 + 52));
            att *= spotAttenuation(param_28, param_29, param_30);
        }
        if (glass && (rg > 20.0f))
        {
            float a_1 = max(dot(reflect(-V, N), d_2) * rsqrt(d2), 0.0f);
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            spec += (asfloat(_760.Load4(li_1 * 80 + 32)).xyz * ((((((0.0500000007450580596923828125f * w_1) * w_1) / ((d2 * 0.0500000007450580596923828125f) + 1.0f)) * a_1) * a_1) * a_1));
        }
        lit += (asfloat(_760.Load4(li_1 * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 amb = lerp(_646_f.groundColor.xyz, _646_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _646_f.skyZenith.w;
    if (_646_f.aoParams.x > 0.5f)
    {
        float corner = tCorner.SampleLevel(smp, gl_FragCoord.xy / _646_f.cameraParams.zw, 0.0f).x;
        amb *= lerp(float3(corner * corner, corner, corner), corner.xxx, (0.60000002384185791015625f + (0.4000000059604644775390625f * corner)).xxx);
        lit *= (0.550000011920928955078125f + (0.449999988079071044921875f * corner));
    }
    float3 col_1 = ((diffuse * (lit + amb)) + spec) + emissive;
    if (rough >= 0.60000002384185791015625f)
    {
        col_1 += (amb * ((f0 * 0.800000011920928955078125f) + ((1.0f.xxx - f0) * ((fr_1 * (1.0f - rough)) * 0.5f))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _3605;
        if (glass)
        {
            float3 param_31 = R;
            _3605 = glassSky(param_31);
        }
        else
        {
            float3 param_32 = R;
            _3605 = skyAt(param_32);
        }
        col_1 += (_3605 * (f0 + (((1.0f.xxx - f0) * fr_1) * (1.0f - rough))));
    }
    float dens_2 = _646_f.fogColor.w;
    float fd_2 = dist - _646_f.fogParams.z;
    if ((dens_2 > 0.0f) && (fd_2 > 0.0f))
    {
        float k_4 = max(_646_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _646_f.cameraPos.y - _646_f.fogParams.y;
        float dh_2 = k_4 * (vWorldPos.y - _646_f.cameraPos.y);
        float e0_2 = exp((-k_4) * h0);
        float _3672;
        if (abs(dh_2) > 0.001000000047497451305389404296875f)
        {
            _3672 = (e0_2 * (1.0f - exp(-dh_2))) / dh_2;
        }
        else
        {
            _3672 = e0_2;
        }
        float fh_2 = _3672;
        float amount = min(1.0f - exp(((-dens_2) * fd_2) * max(fh_2, 0.0f)), _646_f.fogParams.w);
        float param_33 = -dot(V, _646_f.sunDir.xyz);
        float s_2 = saturate(param_33);
        s_2 *= s_2;
        s_2 *= s_2;
        s_2 *= s_2;
        col_1 = lerp(col_1, (_646_f.fogColor.xyz + ((_646_f.sunColor.xyz * s_2) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
    }
    outColor = float4(col_1, alpha);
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
