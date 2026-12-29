// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_MEADOW. Do not edit.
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
    FrameUniforms _622_f : packoffset(c0);
};

ByteAddressBuffer _736 : register(t5, space1);
ByteAddressBuffer _852 : register(t6, space1);
ByteAddressBuffer _1333 : register(t2, space1);
ByteAddressBuffer _1345 : register(t3, space1);
Texture2D<float4> tSunMap : register(t14, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
Texture2D<float4> tBase : register(t0, space2);
Texture2D<float4> tEmissive : register(t5, space2);
Texture2D<float4> tNormal : register(t1, space2);
Texture2D<float4> tMetal : register(t2, space2);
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

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

float3 skyAt(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    float3 _1324 = lerp(_622_f.groundColor.xyz, lerp(_622_f.skyHorizon.xyz, _622_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _622_f.skyZenith.w;
    return _1324;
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
    float _330 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0f;
    float _334 = roomHash(param_2, param_3);
    tilt = (float2(_330, _334) - 0.5f.xx) * 0.02199999988079071044921875f;
    float2 param_4 = key;
    float param_5 = 3.0f;
    float _345 = roomHash(param_4, param_5);
    float r1 = _345;
    float2 param_6 = key;
    float param_7 = 4.0f;
    float _350 = roomHash(param_6, param_7);
    float r2 = _350;
    float2 param_8 = key;
    float param_9 = 5.0f;
    float _356 = roomHash(param_8, param_9);
    float r3 = _356;
    float2 param_10 = key;
    float param_11 = 6.0f;
    float _362 = roomHash(param_10, param_11);
    float r4 = _362;
    float3 d = float3((-dot(V, T)) / 3.0f, V.y / 3.400000095367431640625f, max(dot(V, N), 0.02999999932944774627685546875f) / 4.5f);
    if (r3 > 0.5f)
    {
        p.x = 1.0f - p.x;
        d.x = -d.x;
    }
    float3 _392 = d;
    float3 _396 = d;
    float2 _398 = abs(_396.xy);
    bool2 _400 = bool2(_398.x < 9.9999997473787516355514526367188e-06f.xx.x, _398.y < 9.9999997473787516355514526367188e-06f.xx.y);
    float2 _401 = float2(_400.x ? 9.9999997473787516355514526367188e-06f.xx.x : _392.xy.x, _400.y ? 9.9999997473787516355514526367188e-06f.xx.y : _392.xy.y);
    d.x = _401.x;
    d.y = _401.y;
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
    if (_622_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_622_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _622_f.aoParams.z) + 0.5f.xx;
    float2 _659 = abs(uv - 0.5f.xx);
    if (any(bool2(_659.x > 0.499000012874603271484375f.xx.x, _659.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _688 = m;
    float3 _690 = _688.xyz * 40.0f;
    m.x = _690.x;
    m.y = _690.y;
    m.z = _690.z;
    float _726 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _726;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_736.Load(li * 80 + 44)));
    uint count = uint(asfloat(_736.Load(li * 80 + 72)));
    float _752;
    if (li == 0u)
    {
        float3 param = N;
        _752 = sunFar(param);
    }
    else
    {
        _752 = 1.0f;
    }
    float wide = _752;
    bool _764 = (first < 0) || (count == 0u);
    bool _773;
    if (!_764)
    {
        _773 = _622_f.counts.z == 0u;
    }
    else
    {
        _773 = _764;
    }
    if (_773)
    {
        return wide;
    }
    float param_1 = (_622_f.shadowParams.w - vViewDepth) / (_622_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _815 = count > 1u;
    bool _823;
    if (_815)
    {
        _823 = zd > _622_f.cascadeSplits.x;
    }
    else
    {
        _823 = _815;
    }
    if (_823)
    {
        vi++;
    }
    bool _830 = count > 2u;
    bool _837;
    if (_830)
    {
        _837 = zd > _622_f.cascadeSplits.y;
    }
    else
    {
        _837 = _830;
    }
    if (_837)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_736.Load(li * 80 + 64)) * asfloat(_852.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _864 = asfloat(uint4x4(_852.Load4(vi * 96 + 0), _852.Load4(vi * 96 + 16), _852.Load4(vi * 96 + 32), _852.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _864);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _882 = abs(uv - 0.5f.xx);
    bool _885 = any(bool2(_882.x > 0.5f.xx.x, _882.y > 0.5f.xx.y));
    bool _892;
    if (!_885)
    {
        _892 = c.z > 1.0f;
    }
    else
    {
        _892 = _885;
    }
    if (_892)
    {
        return wide;
    }
    float4 r = asfloat(_852.Load4(vi * 96 + 64));
    float t = _622_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_622_f.aoParams.y > 0.75f)
    {
        float3 _947 = float3(uv, c.z);
        float _958 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _947.xy, _947.z), fade * asfloat(_736.Load(li * 80 + 60))));
        return _958;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_852.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_852.Load(vi * 96 + 8)), asfloat(_852.Load(vi * 96 + 24)), asfloat(_852.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _1196 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _1196.xy, _1196.z);
    }
    float _1213 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_736.Load(li * 80 + 60))));
    return _1213;
}

void frag_main()
{
    uint mi = _1333.Load(vInstance * 160 + 128);
    uint flags = _1345.Load(mi * 96 + 80);
    uint uvSets = _1345.Load(mi * 96 + 84);
    float4 xf = asfloat(_1345.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _1388 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_1388.x ? uv1.x : uv0.x, _1388.y ? uv1.y : uv0.y)) * asfloat(_1345.Load4(mi * 96 + 0));
    if (asfloat(_1345.Load(mi * 96 + 56)) > 0.5f)
    {
        float2 q = vUV1;
        float a = tEmissive.Sample(smp, (q * 0.0430000014603137969970703125f) + 0.12999999523162841796875f.xx).w;
        float b = tEmissive.Sample(smp, q * float2(0.189999997615814208984375f, 0.01200000010430812835693359375f)).w;
        float _1431;
        if (_622_f.aoParams.y > 0.75f)
        {
            _1431 = 0.5f;
        }
        else
        {
            _1431 = tEmissive.Sample(smp, q * 0.310000002384185791015625f).x;
        }
        float c = _1431;
        float4 _1459 = base;
        float3 _1461 = _1459.xyz * clamp(((1.0f + ((a - 0.5f) * 0.89999997615814208984375f)) + ((b - 0.5f) * 0.800000011920928955078125f)) + ((c - 0.5f) * 0.4000000059604644775390625f), 0.62000000476837158203125f, 1.2799999713897705078125f);
        base.x = _1461.x;
        base.y = _1461.y;
        base.z = _1461.z;
        if (abs(vNormal.y) < 0.5f)
        {
            float4 _1483 = base;
            float3 _1485 = _1483.xyz * (0.800000011920928955078125f + (0.20000000298023223876953125f * smoothstep(0.0f, 2.2000000476837158203125f, -q.y)));
            base.x = _1485.x;
            base.y = _1485.y;
            base.z = _1485.z;
        }
        else
        {
            bool _1495 = vNormal.y > 0.300000011920928955078125f;
            bool _1502;
            if (_1495)
            {
                _1502 = vNormal.y < 0.9700000286102294921875f;
            }
            else
            {
                _1502 = _1495;
            }
            if (_1502)
            {
                float4 _1514 = base;
                float3 _1516 = _1514.xyz * lerp(0.86000001430511474609375f, 1.08000004291534423828125f, smoothstep(0.100000001490116119384765625f, 0.5f, abs(frac(q.y * 2.599999904632568359375f) - 0.5f)));
                base.x = _1516.x;
                base.y = _1516.y;
                base.z = _1516.z;
            }
        }
    }
    float4 mr = asfloat(_1345.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_1345.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _1563 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_1563.x ? uv1.x : uv0.x, _1563.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = _622_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    bool _1603 = ((flags & 8u) != 0u) && true;
    bool _1610;
    if (_1603)
    {
        _1610 = !(_622_f.aoParams.y > 0.75f);
    }
    else
    {
        _1610 = _1603;
    }
    if (_1610)
    {
        bool2 _1624 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_1624.x ? uv1.x : uv0.x, _1624.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1642 = nt;
        float2 _1644 = _1642.xy * mr.w;
        nt.x = _1644.x;
        nt.y = _1644.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        outColor = float4(base.xyz + emissive, 1.0f);
        if (vUV1.y > 0.0f)
        {
            float3 sky0 = lerp(_622_f.groundColor.xyz, _622_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _622_f.skyZenith.w;
            float3 param = base.xyz;
            float3 param_1 = vTangent.xyz;
            float2 param_2 = vUV1;
            float param_3 = rough;
            float3 param_4 = vWorldPos;
            float3 param_5 = toEye / dist.xxx;
            float3 param_6 = sky0;
            float3 _1734 = nxInterior(param, param_1, param_2, param_3, param_4, param_5, param_6);
            float3 _1746 = _1734 + ((((base.xyz * 0.300000011920928955078125f) + 0.0199999995529651641845703125f.xxx) * sky0) * smoothstep(10.0f, 40.0f, dist));
            outColor.x = _1746.x;
            outColor.y = _1746.y;
            outColor.z = _1746.z;
            float dens = _622_f.fogColor.w;
            float fd = dist - _622_f.fogParams.z;
            if ((dens > 0.0f) && (fd > 0.0f))
            {
                float k = max(_622_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
                float dh = k * (vWorldPos.y - _622_f.cameraPos.y);
                float e0 = exp((-k) * (_622_f.cameraPos.y - _622_f.fogParams.y));
                float _1798;
                if (abs(dh) > 0.001000000047497451305389404296875f)
                {
                    _1798 = (e0 * (1.0f - exp(-dh))) / dh;
                }
                else
                {
                    _1798 = e0;
                }
                float fh = _1798;
                float4 _1812 = outColor;
                float3 _1830 = lerp(_1812.xyz, _622_f.fogColor.xyz, min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _622_f.fogParams.w).xxx);
                outColor.x = _1830.x;
                outColor.y = _1830.y;
                outColor.z = _1830.z;
            }
        }
        return;
    }
    bool glass = rough < 0.100000001490116119384765625f;
    if (mr.z <= 0.0f)
    {
        float param_7 = dot(N, V);
        float NoV = saturate(param_7);
        float fr = 1.0f - NoV;
        fr *= fr;
        fr *= fr;
        float3 li = lerp(_622_f.groundColor.xyz, _622_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _622_f.skyZenith.w;
        for (uint i = 0u; i < min(_622_f.counts.x, 2u); i++)
        {
            float param_8 = -dot(N, asfloat(_736.Load4(i * 80 + 16)).xyz);
            li += (asfloat(_736.Load4(i * 80 + 32)).xyz * (saturate(param_8) * 0.3183098733425140380859375f));
        }
        float3 col = (base.xyz * li) + emissive;
        if (rough < 0.60000002384185791015625f)
        {
            float3 param_9 = reflect(-V, N);
            col += (skyAt(param_9) * ((0.070000000298023223876953125f + (0.930000007152557373046875f * fr)) * (1.0f - rough)));
        }
        float dens_1 = _622_f.fogColor.w;
        float fd_1 = dist - _622_f.fogParams.z;
        if ((dens_1 > 0.0f) && (fd_1 > 0.0f))
        {
            float k_1 = max(_622_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
            float dh_1 = k_1 * (vWorldPos.y - _622_f.cameraPos.y);
            float e0_1 = exp((-k_1) * (_622_f.cameraPos.y - _622_f.fogParams.y));
            float _1977;
            if (abs(dh_1) > 0.001000000047497451305389404296875f)
            {
                _1977 = (e0_1 * (1.0f - exp(-dh_1))) / dh_1;
            }
            else
            {
                _1977 = e0_1;
            }
            float fh_1 = _1977;
            float param_10 = -dot(V, _622_f.sunDir.xyz);
            float s = saturate(param_10);
            s *= s;
            s *= s;
            s *= s;
            col = lerp(col, _622_f.fogColor.xyz + ((_622_f.sunColor.xyz * s) * 0.1500000059604644775390625f), min(1.0f - exp(((-dens_1) * fd_1) * max(fh_1, 0.0f)), _622_f.fogParams.w).xxx);
        }
        outColor = float4(col, 1.0f);
        return;
    }
    if ((flags & 1024u) != 0u)
    {
        float3 T_1 = normalize(vTangent.xyz);
        float3 W = normalize(vNormal);
        float2 param_11 = uv0;
        float3 param_12 = W;
        float3 param_13 = T_1;
        float3 param_14 = toEye / dist.xxx;
        float param_15 = em.w;
        float3 param_16 = lerp(_622_f.groundColor.xyz, _622_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _622_f.skyZenith.w;
        float3 param_17 = asfloat(_1345.Load4(mi * 96 + 0)).xyz;
        float2 param_18;
        float3 _2088 = nxRoom(tBase, smp, param_11, param_12, param_13, param_14, param_15, param_16, param_17, param_18);
        float2 tilt = param_18;
        emissive = _2088;
        base.x = 0.0f;
        base.y = 0.0f;
        base.z = 0.0f;
        N = normalize((W + (T_1 * tilt.x)) + float3(0.0f, tilt.y, 0.0f));
    }
    float alpha = 1.0f;
    float3 G = normalize(vNormal);
    float mode = vUV.y;
    float2 q_1 = vWorldPos.xz;
    float3 c_1 = base.xyz;
    float3 sum = 0.0f.xxx;
    float trans = 0.0f;
    float wrap = 0.100000001490116119384765625f;
    float hard = 0.300000011920928955078125f;
    if (mode < 1.5f)
    {
        float4 g1 = tEmissive.Sample(smp, q_1 * 0.02099999971687793731689453125f);
        float4 g2 = tEmissive.Sample(smp, (q_1 * 0.0046999999321997165679931640625f) + 0.300000011920928955078125f.xx);
        float p = tEmissive.Sample(smp, q_1 * 0.12999999523162841796875f).x;
        float near = smoothstep(90.0f, 20.0f, dist);
        c_1 *= (0.660000026226043701171875f + (0.680000007152557373046875f * smoothstep(0.37999999523162841796875f, 0.63999998569488525390625f, g2.x)));
        c_1 = lerp(c_1, c_1 * float3(1.4500000476837158203125f, 1.12000000476837158203125f, 0.62000000476837158203125f), (0.699999988079071044921875f * smoothstep(0.4699999988079071044921875f, 0.60000002384185791015625f, g2.y)).xxx);
        c_1 = lerp(c_1, c_1 * float3(0.62000000476837158203125f, 0.89999997615814208984375f, 0.87999999523162841796875f), (0.75f * smoothstep(0.5f, 0.62000000476837158203125f, g1.z)).xxx);
        c_1 *= (1.0f + ((0.2199999988079071044921875f * (smoothstep(0.4000000059604644775390625f, 0.60000002384185791015625f, p) - 0.5f)) * near));
        if (mode < 0.0f)
        {
            float up = ((-mode) - 1.0f) * 8.0f;
            float e = vUV.x;
            float steep = smoothstep(0.800000011920928955078125f, 0.63999998569488525390625f, G.y + ((g1.x - 0.5f) * 0.2199999988079071044921875f));
            float band = tEmissive.Sample(smp, float2(dot(q_1, 0.010999999940395355224609375f.xx), vWorldPos.y * 0.07500000298023223876953125f)).x;
            float3 rock = lerp(float3(0.185000002384185791015625f, 0.16500000655651092529296875f, 0.16500000655651092529296875f), float3(0.3849999904632568359375f, 0.3400000035762786865234375f, 0.300000011920928955078125f), smoothstep(0.37999999523162841796875f, 0.62000000476837158203125f, band + (0.25f * (p - 0.5f))).xxx);
            c_1 = lerp(c_1, rock, steep.xxx);
            float shore = smoothstep(1.89999997615814208984375f, 0.699999988079071044921875f, up + (1.60000002384185791015625f * (g1.y - 0.5f))) * (1.0f - steep);
            c_1 = lerp(c_1, float3(0.63999998569488525390625f, 0.535000026226043701171875f, 0.3499999940395355224609375f) * (0.89999997615814208984375f + (0.20000000298023223876953125f * p)), shore.xxx);
            c_1 *= (1.0f - (0.3499999940395355224609375f * smoothstep(0.3499999940395355224609375f, 0.0500000007450580596923828125f, up)));
            float k_2 = smoothstep(0.699999988079071044921875f, -0.4000000059604644775390625f, (e + ((p - 0.5f) * 2.2000000476837158203125f)) + (g1.x - 0.5f));
            c_1 = lerp(c_1, float3(0.519999980926513671875f, 0.375f, 0.2249999940395355224609375f) * (0.819999992847442626953125f + (0.36000001430511474609375f * tEmissive.Sample(smp, q_1 * 0.310000002384185791015625f).x)), k_2.xxx);
            c_1 *= (1.0f - (0.100000001490116119384765625f * smoothstep(1.39999997615814208984375f, 0.20000000298023223876953125f, abs(e - 0.4000000059604644775390625f))));
        }
        else
        {
            c_1 *= (lerp(0.699999988079071044921875f, 1.2200000286102294921875f, mode) * (0.839999973773956298828125f + (0.319999992847442626953125f * vUV.x)));
            c_1 = lerp(c_1, c_1 * float3(1.2000000476837158203125f, 1.08000004291534423828125f, 0.699999988079071044921875f), (0.550000011920928955078125f * mode).xxx);
            trans = 0.550000011920928955078125f * mode;
            wrap = 0.25f;
            G = normalize(lerp(G, float3(0.0f, 1.0f, 0.0f), 0.300000011920928955078125f.xxx));
        }
    }
    else
    {
        float3 paint = tMetal.SampleLevel(smp, float2(vUV.x, 0.5f), 0.0f).xyz;
        float l = frac(mode);
        if (mode < 3.5f)
        {
            c_1 = paint * lerp(float3(0.4199999868869781494140625f, 0.5f, 0.62000000476837158203125f), float3(1.2200000286102294921875f, 1.13999998569488525390625f, 0.920000016689300537109375f), l.xxx);
            trans = 0.3499999940395355224609375f * l;
            wrap = 0.2199999988079071044921875f;
            hard = 0.2199999988079071044921875f;
        }
        else
        {
            c_1 = paint * (0.3499999940395355224609375f + (0.64999997615814208984375f * l));
            hard = 0.119999997317790985107421875f;
            wrap = 0.039999999105930328369140625f;
        }
    }
    float3 cool = c_1 * float3(0.62000000476837158203125f, 0.7400000095367431640625f, 1.0499999523162841796875f);
    for (uint i_1 = 0u; i_1 < min(_622_f.counts.x, 2u); i_1++)
    {
        float3 L = -asfloat(_736.Load4(i_1 * 80 + 16)).xyz;
        float3 lc = asfloat(_736.Load4(i_1 * 80 + 32)).xyz * 0.3183098733425140380859375f;
        float NoL = dot(G, L);
        uint param_19 = i_1;
        float3 param_20 = normalize(vNormal);
        float place = sunShadow(param_19, param_20);
        float t = smoothstep(-wrap, hard, NoL) * place;
        sum += (lc * lerp(cool * 0.12999999523162841796875f, c_1 * 0.5f, t.xxx));
        if (trans > 0.0f)
        {
            float param_21 = -dot(V, L);
            float b_1 = saturate(param_21);
            b_1 *= b_1;
            sum += (((lc * c_1) * float3(1.14999997615814208984375f, 1.10000002384185791015625f, 0.449999988079071044921875f)) * (((trans * b_1) * 0.550000011920928955078125f) * place));
        }
    }
    uint n = _1333.Load(vInstance * 160 + 136) & 255u;
    for (uint k_3 = 0u; k_3 < n; k_3++)
    {
        uint li_1 = (_1333.Load(vInstance * 160 + (k_3 >> uint(2)) * 4 + 144) >> ((k_3 & 3u) * 8u)) & 255u;
        float3 d = asfloat(_736.Load4(li_1 * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d, d);
        float rg = asfloat(_736.Load(li_1 * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w2 = 1.0f - (x * x);
        float param_22 = ((dot(G, d) * rsqrt(d2)) * 0.60000002384185791015625f) + 0.4000000059604644775390625f;
        sum += ((asfloat(_736.Load4(li_1 * 80 + 32)).xyz * c_1) * ((((w2 * w2) / (d2 + 1.0f)) * 0.3183098733425140380859375f) * saturate(param_22)));
    }
    float3 col_1 = sum + ((lerp(_622_f.groundColor.xyz, _622_f.skyHorizon.xyz, (0.550000011920928955078125f + (0.3499999940395355224609375f * G.y)).xxx) * (_622_f.skyZenith.w * 0.660000026226043701171875f)) * lerp(c_1, cool, 0.3499999940395355224609375f.xxx));
    float dens_2 = _622_f.fogColor.w;
    float fd_2 = dist - _622_f.fogParams.z;
    if ((dens_2 > 0.0f) && (fd_2 > 0.0f))
    {
        float k_4 = max(_622_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _622_f.cameraPos.y - _622_f.fogParams.y;
        float dh_2 = k_4 * (vWorldPos.y - _622_f.cameraPos.y);
        float e0_2 = exp((-k_4) * h0);
        float _2640;
        if (abs(dh_2) > 0.001000000047497451305389404296875f)
        {
            _2640 = (e0_2 * (1.0f - exp(-dh_2))) / dh_2;
        }
        else
        {
            _2640 = e0_2;
        }
        float fh_2 = _2640;
        float amount = min(1.0f - exp(((-dens_2) * fd_2) * max(fh_2, 0.0f)), _622_f.fogParams.w);
        float param_23 = -dot(V, _622_f.sunDir.xyz);
        float s_1 = saturate(param_23);
        s_1 *= s_1;
        s_1 *= s_1;
        s_1 *= s_1;
        col_1 = lerp(col_1, (_622_f.fogColor.xyz + ((_622_f.sunColor.xyz * s_1) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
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
