// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_ARM. Do not edit.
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
    FrameUniforms _643_f : packoffset(c0);
};

ByteAddressBuffer _757 : register(t5, space1);
ByteAddressBuffer _873 : register(t6, space1);
ByteAddressBuffer _1354 : register(t2, space1);
ByteAddressBuffer _1366 : register(t3, space1);
Texture2D<float4> tSunMap : register(t14, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
Texture2D<float4> tBase : register(t0, space2);
Texture2D<float4> tEmissive : register(t5, space2);
Texture2D<float4> tMetal : register(t2, space2);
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
    float3 _1345 = lerp(_643_f.groundColor.xyz, lerp(_643_f.skyHorizon.xyz, _643_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _643_f.skyZenith.w;
    return _1345;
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
    float _349 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0f;
    float _353 = roomHash(param_2, param_3);
    tilt = (float2(_349, _353) - 0.5f.xx) * 0.02199999988079071044921875f;
    float2 param_4 = key;
    float param_5 = 3.0f;
    float _364 = roomHash(param_4, param_5);
    float r1 = _364;
    float2 param_6 = key;
    float param_7 = 4.0f;
    float _369 = roomHash(param_6, param_7);
    float r2 = _369;
    float2 param_8 = key;
    float param_9 = 5.0f;
    float _375 = roomHash(param_8, param_9);
    float r3 = _375;
    float2 param_10 = key;
    float param_11 = 6.0f;
    float _381 = roomHash(param_10, param_11);
    float r4 = _381;
    float3 d = float3((-dot(V, T)) / 3.0f, V.y / 3.400000095367431640625f, max(dot(V, N), 0.02999999932944774627685546875f) / 4.5f);
    if (r3 > 0.5f)
    {
        p.x = 1.0f - p.x;
        d.x = -d.x;
    }
    float3 _411 = d;
    float3 _415 = d;
    float2 _417 = abs(_415.xy);
    bool2 _419 = bool2(_417.x < 9.9999997473787516355514526367188e-06f.xx.x, _417.y < 9.9999997473787516355514526367188e-06f.xx.y);
    float2 _420 = float2(_419.x ? 9.9999997473787516355514526367188e-06f.xx.x : _411.xy.x, _419.y ? 9.9999997473787516355514526367188e-06f.xx.y : _411.xy.y);
    d.x = _420.x;
    d.y = _420.y;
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
    if (_643_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_643_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _643_f.aoParams.z) + 0.5f.xx;
    float2 _680 = abs(uv - 0.5f.xx);
    if (any(bool2(_680.x > 0.499000012874603271484375f.xx.x, _680.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _709 = m;
    float3 _711 = _709.xyz * 40.0f;
    m.x = _711.x;
    m.y = _711.y;
    m.z = _711.z;
    float _747 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _747;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_757.Load(li * 80 + 44)));
    uint count = uint(asfloat(_757.Load(li * 80 + 72)));
    float _773;
    if (li == 0u)
    {
        float3 param = N;
        _773 = sunFar(param);
    }
    else
    {
        _773 = 1.0f;
    }
    float wide = _773;
    bool _785 = (first < 0) || (count == 0u);
    bool _794;
    if (!_785)
    {
        _794 = _643_f.counts.z == 0u;
    }
    else
    {
        _794 = _785;
    }
    if (_794)
    {
        return wide;
    }
    float param_1 = (_643_f.shadowParams.w - vViewDepth) / (_643_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _836 = count > 1u;
    bool _844;
    if (_836)
    {
        _844 = zd > _643_f.cascadeSplits.x;
    }
    else
    {
        _844 = _836;
    }
    if (_844)
    {
        vi++;
    }
    bool _851 = count > 2u;
    bool _858;
    if (_851)
    {
        _858 = zd > _643_f.cascadeSplits.y;
    }
    else
    {
        _858 = _851;
    }
    if (_858)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_757.Load(li * 80 + 64)) * asfloat(_873.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _885 = asfloat(uint4x4(_873.Load4(vi * 96 + 0), _873.Load4(vi * 96 + 16), _873.Load4(vi * 96 + 32), _873.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _885);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _903 = abs(uv - 0.5f.xx);
    bool _906 = any(bool2(_903.x > 0.5f.xx.x, _903.y > 0.5f.xx.y));
    bool _913;
    if (!_906)
    {
        _913 = c.z > 1.0f;
    }
    else
    {
        _913 = _906;
    }
    if (_913)
    {
        return wide;
    }
    float4 r = asfloat(_873.Load4(vi * 96 + 64));
    float t = _643_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_643_f.aoParams.y > 0.75f)
    {
        float3 _968 = float3(uv, c.z);
        float _979 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _968.xy, _968.z), fade * asfloat(_757.Load(li * 80 + 60))));
        return _979;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_873.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_873.Load(vi * 96 + 8)), asfloat(_873.Load(vi * 96 + 24)), asfloat(_873.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _1217 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _1217.xy, _1217.z);
    }
    float _1234 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_757.Load(li * 80 + 60))));
    return _1234;
}

float spotAttenuation(float cosAngle, float cosOuter, float invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate(param);
    return t * t;
}

void frag_main()
{
    uint mi = _1354.Load(vInstance * 160 + 128);
    uint flags = _1366.Load(mi * 96 + 80);
    uint uvSets = _1366.Load(mi * 96 + 84);
    float4 xf = asfloat(_1366.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _1409 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_1409.x ? uv1.x : uv0.x, _1409.y ? uv1.y : uv0.y)) * asfloat(_1366.Load4(mi * 96 + 0));
    if (asfloat(_1366.Load(mi * 96 + 56)) > 0.5f)
    {
        float2 q = vUV1;
        float a = tEmissive.Sample(smp, (q * 0.0430000014603137969970703125f) + 0.12999999523162841796875f.xx).w;
        float b = tEmissive.Sample(smp, q * float2(0.189999997615814208984375f, 0.01200000010430812835693359375f)).w;
        float _1452;
        if (_643_f.aoParams.y > 0.75f)
        {
            _1452 = 0.5f;
        }
        else
        {
            _1452 = tEmissive.Sample(smp, q * 0.310000002384185791015625f).x;
        }
        float c = _1452;
        float4 _1480 = base;
        float3 _1482 = _1480.xyz * clamp(((1.0f + ((a - 0.5f) * 0.89999997615814208984375f)) + ((b - 0.5f) * 0.800000011920928955078125f)) + ((c - 0.5f) * 0.4000000059604644775390625f), 0.62000000476837158203125f, 1.2799999713897705078125f);
        base.x = _1482.x;
        base.y = _1482.y;
        base.z = _1482.z;
        if (abs(vNormal.y) < 0.5f)
        {
            float4 _1504 = base;
            float3 _1506 = _1504.xyz * (0.800000011920928955078125f + (0.20000000298023223876953125f * smoothstep(0.0f, 2.2000000476837158203125f, -q.y)));
            base.x = _1506.x;
            base.y = _1506.y;
            base.z = _1506.z;
        }
        else
        {
            bool _1516 = vNormal.y > 0.300000011920928955078125f;
            bool _1523;
            if (_1516)
            {
                _1523 = vNormal.y < 0.9700000286102294921875f;
            }
            else
            {
                _1523 = _1516;
            }
            if (_1523)
            {
                float4 _1535 = base;
                float3 _1537 = _1535.xyz * lerp(0.86000001430511474609375f, 1.08000004291534423828125f, smoothstep(0.100000001490116119384765625f, 0.5f, abs(frac(q.y * 2.599999904632568359375f) - 0.5f)));
                base.x = _1537.x;
                base.y = _1537.y;
                base.z = _1537.z;
            }
        }
    }
    float4 mr = asfloat(_1366.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    bool2 _1565 = (((uvSets >> 2u) & 1u) != 0u).xx;
    float3 orm = tMetal.Sample(smp, float2(_1565.x ? uv1.x : uv0.x, _1565.y ? uv1.y : uv0.y)).xyz;
    float shutIn = 1.0f - orm.x;
    rough *= orm.y;
    metallic *= orm.z;
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_1366.Load4(mi * 96 + 16));
    if (em.w > 0.0f)
    {
        float g = dot(base.xyz, float3(0.300000011920928955078125f, 0.550000011920928955078125f, 0.1500000059604644775390625f));
        float on = 0.89999997615814208984375f * smoothstep(0.62000000476837158203125f, 0.300000011920928955078125f, metallic * (1.0f - rough));
        float4 _1606 = base;
        float3 _1617 = lerp(_1606.xyz, em.xyz * (0.300000011920928955078125f + (2.599999904632568359375f * sqrt(g))), on.xxx);
        base.x = _1617.x;
        base.y = _1617.y;
        base.z = _1617.z;
        metallic = lerp(metallic, em.w - 1.0f, on);
        rough = lerp(rough, rough * 0.62000000476837158203125f, on);
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = _643_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    bool _1665 = ((flags & 8u) != 0u) && true;
    bool _1672;
    if (_1665)
    {
        _1672 = !(_643_f.aoParams.y > 0.75f);
    }
    else
    {
        _1672 = _1665;
    }
    if (_1672)
    {
        bool2 _1686 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_1686.x ? uv1.x : uv0.x, _1686.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1704 = nt;
        float2 _1706 = _1704.xy * mr.w;
        nt.x = _1706.x;
        nt.y = _1706.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        outColor = float4(base.xyz + emissive, 1.0f);
        if (vUV1.y > 0.0f)
        {
            float3 sky0 = lerp(_643_f.groundColor.xyz, _643_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _643_f.skyZenith.w;
            float3 param = base.xyz;
            float3 param_1 = vTangent.xyz;
            float2 param_2 = vUV1;
            float param_3 = rough;
            float3 param_4 = vWorldPos;
            float3 param_5 = toEye / dist.xxx;
            float3 param_6 = sky0;
            float3 _1795 = nxInterior(param, param_1, param_2, param_3, param_4, param_5, param_6);
            float3 _1807 = _1795 + ((((base.xyz * 0.300000011920928955078125f) + 0.0199999995529651641845703125f.xxx) * sky0) * smoothstep(10.0f, 40.0f, dist));
            outColor.x = _1807.x;
            outColor.y = _1807.y;
            outColor.z = _1807.z;
            float dens = _643_f.fogColor.w;
            float fd = dist - _643_f.fogParams.z;
            if ((dens > 0.0f) && (fd > 0.0f))
            {
                float k = max(_643_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
                float dh = k * (vWorldPos.y - _643_f.cameraPos.y);
                float e0 = exp((-k) * (_643_f.cameraPos.y - _643_f.fogParams.y));
                float _1859;
                if (abs(dh) > 0.001000000047497451305389404296875f)
                {
                    _1859 = (e0 * (1.0f - exp(-dh))) / dh;
                }
                else
                {
                    _1859 = e0;
                }
                float fh = _1859;
                float4 _1873 = outColor;
                float3 _1891 = lerp(_1873.xyz, _643_f.fogColor.xyz, min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _643_f.fogParams.w).xxx);
                outColor.x = _1891.x;
                outColor.y = _1891.y;
                outColor.z = _1891.z;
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
        float3 li = lerp(_643_f.groundColor.xyz, _643_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _643_f.skyZenith.w;
        for (uint i = 0u; i < min(_643_f.counts.x, 2u); i++)
        {
            float param_8 = -dot(N, asfloat(_757.Load4(i * 80 + 16)).xyz);
            li += (asfloat(_757.Load4(i * 80 + 32)).xyz * (saturate(param_8) * 0.3183098733425140380859375f));
        }
        float3 col = (base.xyz * li) + emissive;
        if (rough < 0.60000002384185791015625f)
        {
            float3 param_9 = reflect(-V, N);
            col += (skyAt(param_9) * ((0.070000000298023223876953125f + (0.930000007152557373046875f * fr)) * (1.0f - rough)));
        }
        float dens_1 = _643_f.fogColor.w;
        float fd_1 = dist - _643_f.fogParams.z;
        if ((dens_1 > 0.0f) && (fd_1 > 0.0f))
        {
            float k_1 = max(_643_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
            float dh_1 = k_1 * (vWorldPos.y - _643_f.cameraPos.y);
            float e0_1 = exp((-k_1) * (_643_f.cameraPos.y - _643_f.fogParams.y));
            float _2038;
            if (abs(dh_1) > 0.001000000047497451305389404296875f)
            {
                _2038 = (e0_1 * (1.0f - exp(-dh_1))) / dh_1;
            }
            else
            {
                _2038 = e0_1;
            }
            float fh_1 = _2038;
            float param_10 = -dot(V, _643_f.sunDir.xyz);
            float s = saturate(param_10);
            s *= s;
            s *= s;
            s *= s;
            col = lerp(col, _643_f.fogColor.xyz + ((_643_f.sunColor.xyz * s) * 0.1500000059604644775390625f), min(1.0f - exp(((-dens_1) * fd_1) * max(fh_1, 0.0f)), _643_f.fogParams.w).xxx);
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
        float3 param_16 = lerp(_643_f.groundColor.xyz, _643_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _643_f.skyZenith.w;
        float3 param_17 = asfloat(_1366.Load4(mi * 96 + 0)).xyz;
        float2 param_18;
        float3 _2148 = nxRoom(tBase, smp, param_11, param_12, param_13, param_14, param_15, param_16, param_17, param_18);
        float2 tilt = param_18;
        emissive = _2148;
        base.x = 0.0f;
        base.y = 0.0f;
        base.z = 0.0f;
        N = normalize((W + (T_1 * tilt.x)) + float3(0.0f, tilt.y, 0.0f));
    }
    float alpha = 1.0f;
    rough = clamp(rough, 0.07999999821186065673828125f, 1.0f);
    float param_19 = metallic;
    metallic = saturate(param_19);
    float3 diffuse = base.xyz * (1.0f - metallic);
    float3 f0 = lerp((0.07999999821186065673828125f * mr.z).xxx, base.xyz, metallic.xxx);
    float param_20 = dot(N, V);
    float NoV_1 = saturate(param_20);
    float fr_1 = 1.0f - NoV_1;
    fr_1 *= fr_1;
    fr_1 *= fr_1;
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    uint dirs = min(_643_f.counts.x, 2u);
    for (uint i_1 = 0u; i_1 < dirs; i_1++)
    {
        float3 L = -asfloat(_757.Load4(i_1 * 80 + 16)).xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0f)
        {
            continue;
        }
        uint param_21 = i_1;
        float3 param_22 = vNormal;
        float3 rad = asfloat(_757.Load4(i_1 * 80 + 32)).xyz * (NoL * sunShadow(param_21, param_22));
        lit += (rad * 0.3183098733425140380859375f);
        bool _2253 = rough < 0.800000011920928955078125f;
        bool _2260;
        if (_2253)
        {
            _2260 = !(_643_f.aoParams.y > 0.75f);
        }
        else
        {
            _2260 = _2253;
        }
        if (_2260)
        {
            float3 H = normalize(V + L);
            float param_23 = dot(N, H);
            float NoH = saturate(param_23);
            float param_24 = dot(V, H);
            float VoH = saturate(param_24);
            float a_1 = max(rough * rough, 0.01200000010430812835693359375f);
            float d = ((((NoH * a_1) * a_1) - NoH) * NoH) + 1.0f;
            spec += (((f0 + ((1.0f.xxx - f0) * pow(1.0f - VoH, 5.0f))) * min((((a_1 * a_1) / ((3.1415927410125732421875f * d) * d)) * 0.25f) / lerp(NoL * NoV_1, 1.0f, 0.25f + (0.75f * rough)), 64.0f)) * rad);
        }
    }
    uint n = _1354.Load(vInstance * 160 + 136) & 255u;
    for (uint k_2 = 0u; k_2 < n; k_2++)
    {
        uint li_1 = (_1354.Load(vInstance * 160 + (k_2 >> uint(2)) * 4 + 144) >> ((k_2 & 3u) * 8u)) & 255u;
        float3 d_1 = asfloat(_757.Load4(li_1 * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = asfloat(_757.Load(li_1 * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float param_25 = dot(N, d_1) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0f)) * saturate(param_25);
        if (uint(asfloat(_757.Load(li_1 * 80 + 28))) == 2u)
        {
            float param_26 = dot((-d_1) * rsqrt(d2), asfloat(_757.Load4(li_1 * 80 + 16)).xyz);
            float param_27 = asfloat(_757.Load(li_1 * 80 + 48));
            float param_28 = asfloat(_757.Load(li_1 * 80 + 52));
            att *= spotAttenuation(param_26, param_27, param_28);
        }
        if (glass && (rg > 20.0f))
        {
            float a_2 = max(dot(reflect(-V, N), d_1) * rsqrt(d2), 0.0f);
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            spec += (asfloat(_757.Load4(li_1 * 80 + 32)).xyz * ((((((0.0500000007450580596923828125f * w) * w) / ((d2 * 0.0500000007450580596923828125f) + 1.0f)) * a_2) * a_2) * a_2));
        }
        lit += (asfloat(_757.Load4(li_1 * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 amb = lerp(_643_f.groundColor.xyz, _643_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _643_f.skyZenith.w;
    if (_643_f.aoParams.x > 0.5f)
    {
        float corner = tCorner.SampleLevel(smp, gl_FragCoord.xy / _643_f.cameraParams.zw, 0.0f).x;
        amb *= lerp(float3(corner * corner, corner, corner), corner.xxx, (0.60000002384185791015625f + (0.4000000059604644775390625f * corner)).xxx);
        lit *= (0.550000011920928955078125f + (0.449999988079071044921875f * corner));
    }
    float3 col_1 = ((diffuse * (lit + amb)) + spec) + emissive;
    float3 R = reflect(-V, N);
    float open_ = 1.0f - shutIn;
    float param_29 = (((open_ * open_) * 1.25f) - 0.119999997317790985107421875f) + ((0.5f * NoV_1) * open_);
    float so = saturate(param_29);
    float4 q_1 = (float4(-1.0f, -0.0274999998509883880615234375f, -0.572000026702880859375f, 0.02199999988079071044921875f) * rough) + float4(1.0f, 0.0425000004470348358154296875f, 1.03999996185302734375f, -0.039999999105930328369140625f);
    float a4 = (min(q_1.x * q_1.x, exp2((-9.27999973297119140625f) * NoV_1)) * q_1.x) + q_1.y;
    float2 ab = (float2(-1.03999996185302734375f, 1.03999996185302734375f) * a4) + q_1.zw;
    float3 F = (f0 * ab.x) + ab.y.xxx;
    float soft = 0.02999999932944774627685546875f + (0.550000011920928955078125f * rough);
    float _line = 1.0f - smoothstep(0.0199999995529651641845703125f, 0.100000001490116119384765625f + soft, abs(R.y - 0.0500000007450580596923828125f));
    float3 param_30 = R;
    float3 env = skyAt(param_30) * (1.0f - ((0.62000000476837158203125f * _line) * (1.0f - (0.60000002384185791015625f * rough))));
    env += (((env * smoothstep(0.3499999940395355224609375f - soft, 0.550000011920928955078125f + soft, R.y)) * 0.550000011920928955078125f) * (1.0f - rough));
    float param_31 = dot(R, -_643_f.sunDir.xyz);
    float sun = saturate(param_31);
    sun *= sun;
    sun *= sun;
    env += (_643_f.sunColor.xyz * (sun * (0.0199999995529651641845703125f + ((0.100000001490116119384765625f * (1.0f - rough)) * sun))));
    env = lerp(env, amb, ((rough * rough) * 0.75f).xxx);
    col_1 -= ((diffuse * amb) * (shutIn * 0.75f));
    col_1 += ((env * F) * so);
    if (rough < 0.100000001490116119384765625f)
    {
        float3 param_32 = R;
        float param_33 = (NoV_1 * 1.39999997615814208984375f) - 0.300000011920928955078125f;
        col_1 += ((skyAt(param_32) * lerp(float3(0.100000001490116119384765625f, 0.0500000007450580596923828125f, 0.300000011920928955078125f), float3(0.0500000007450580596923828125f, 0.2199999988079071044921875f, 0.20000000298023223876953125f), saturate(param_33).xxx)) * (0.3499999940395355224609375f + fr_1));
    }
    float dens_2 = _643_f.fogColor.w;
    float fd_2 = dist - _643_f.fogParams.z;
    if ((dens_2 > 0.0f) && (fd_2 > 0.0f))
    {
        float k_3 = max(_643_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _643_f.cameraPos.y - _643_f.fogParams.y;
        float dh_2 = k_3 * (vWorldPos.y - _643_f.cameraPos.y);
        float e0_2 = exp((-k_3) * h0);
        float _2792;
        if (abs(dh_2) > 0.001000000047497451305389404296875f)
        {
            _2792 = (e0_2 * (1.0f - exp(-dh_2))) / dh_2;
        }
        else
        {
            _2792 = e0_2;
        }
        float fh_2 = _2792;
        float amount = min(1.0f - exp(((-dens_2) * fd_2) * max(fh_2, 0.0f)), _643_f.fogParams.w);
        float param_34 = -dot(V, _643_f.sunDir.xyz);
        float s_1 = saturate(param_34);
        s_1 *= s_1;
        s_1 *= s_1;
        s_1 *= s_1;
        col_1 = lerp(col_1, (_643_f.fogColor.xyz + ((_643_f.sunColor.xyz * s_1) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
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
