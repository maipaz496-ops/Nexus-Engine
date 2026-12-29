// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_CITY. Do not edit.
struct Facade
{
    float3 color;
    float glass;
    float3 N;
    float f0;
};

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
    FrameUniforms _2186_f : packoffset(c0);
};

ByteAddressBuffer _2294 : register(t5, space1);
ByteAddressBuffer _2408 : register(t6, space1);
ByteAddressBuffer _2974 : register(t2, space1);
ByteAddressBuffer _2986 : register(t3, space1);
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

float ch1(float2 p)
{
    float3 q = frac(p.xyx * 0.103100001811981201171875f);
    q += dot(q, q.yzx + 33.3300018310546875f.xxx).xxx;
    return frac((q.x + q.y) * q.z);
}

float2 ch2(float2 p)
{
    float3 q = frac(p.xyx * float3(0.103100001811981201171875f, 0.10300000011920928955078125f, 0.097300000488758087158203125f));
    q += dot(q, q.yzx + 33.3300018310546875f.xxx).xxx;
    return frac((q.xx + q.yz) * q.zy);
}

float3 cityNeon(float h)
{
    float3 _793;
    if (h < 0.3400000035762786865234375f)
    {
        _793 = float3(0.07999999821186065673828125f, 0.800000011920928955078125f, 1.0f);
    }
    else
    {
        float3 _802;
        if (h < 0.680000007152557373046875f)
        {
            _802 = float3(1.0f, 0.070000000298023223876953125f, 0.4799999892711639404296875f);
        }
        else
        {
            bool3 _815 = (h < 0.85000002384185791015625f).xxx;
            _802 = float3(_815.x ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).x : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).x, _815.y ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).y : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).y, _815.z ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).z : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).z);
        }
        _793 = _802;
    }
    return _793;
}

Facade cityFacade(Texture2D<float4> maskT, SamplerState smp_1, float2 uv, float3 P, float3 N, float3 T, float3 V, float seed, float warm, float coat, float night, float3 sky)
{
    float2 c = uv * float2(8.0f, 16.0f);
    float2 cell = floor(c);
    float2 p = c - cell;
    float fw = max(length(ddx(c)), length(ddy(c)));
    float melt = smoothstep(0.449999988079071044921875f, 1.2999999523162841796875f, fw);
    float3 mk = maskT.Sample(smp_1, uv).xyz;
    float face = floor(dot(N.xz, float2(3.0f, 7.0f)) + 0.5f);
    float2 key = float2(cell.y + (seed * 91.0f), (face * 13.0f) + (seed * 37.0f));
    float2 param = key;
    float hr = ch1(param);
    float run = 1.0f + floor(hr * 3.9900000095367431640625f);
    float grp = floor((cell.x + floor(hr * 7.0f)) / run);
    float2 param_1 = float2((grp * 7.0f) + face, cell.y) + (seed * 211.0f).xx;
    float2 h = ch2(param_1);
    float2 param_2 = ((cell * float2(1.0f, 3.0f)) + (seed * 97.0f).xx) + face.xx;
    float2 hp = ch2(param_2);
    float2 param_3 = float2(floor(cell.y / 6.0f), (seed * 53.0f) + face);
    float share = lerp(0.3400000035762786865234375f, 0.4199999868869781494140625f, warm) * (0.550000011920928955078125f + (0.89999997615814208984375f * ch1(param_3)));
    float lit = (step(1.0f - share, h.x) * (0.449999988079071044921875f + (0.75f * h.y))) * step(0.100000001490116119384765625f, hp.x);
    bool flat_ = ((hp.y * 0.3499999940395355224609375f) + (h.y * 0.64999997615814208984375f)) < warm;
    float3 _1839;
    if (flat_)
    {
        _1839 = lerp(float3(1.0f, 0.550000011920928955078125f, 0.2199999988079071044921875f), float3(1.0f, 0.7599999904632568359375f, 0.4600000083446502685546875f), hp.x.xxx);
    }
    else
    {
        _1839 = lerp(float3(0.4199999868869781494140625f, 0.800000011920928955078125f, 1.0f), float3(0.86000001430511474609375f, 0.949999988079071044921875f, 1.0f), hp.x.xxx);
    }
    float3 col = _1839;
    float party = (P.y < 46.0f) ? 0.1599999964237213134765625f : 0.0350000001490116119384765625f;
    if (hp.y > (1.0f - party))
    {
        float param_4 = hp.x;
        col = cityNeon(param_4);
    }
    Facade o;
    o.glass = mk.x;
    o.N = (N + (T * ((hp.x - 0.5f) * 0.02999999932944774627685546875f))) + float3(0.0f, (hp.y - 0.5f) * 0.0240000002086162567138671875f, 0.0f);
    o.f0 = coat;
    float3 room;
    if (fw < 0.300000011920928955078125f)
    {
        float3 d = float3((-dot(V, T)) / 3.2000000476837158203125f, V.y / 3.599999904632568359375f, max(dot(V, N), 0.0500000007450580596923828125f) / 4.599999904632568359375f);
        float3 _1916 = d;
        float3 _1918 = d;
        float2 _1920 = abs(_1918.xy);
        bool2 _1921 = bool2(_1920.x < 9.9999997473787516355514526367188e-06f.xx.x, _1920.y < 9.9999997473787516355514526367188e-06f.xx.y);
        float2 _1922 = float2(_1921.x ? 9.9999997473787516355514526367188e-06f.xx.x : _1916.xy.x, _1921.y ? 9.9999997473787516355514526367188e-06f.xx.y : _1916.xy.y);
        d.x = _1922.x;
        d.y = _1922.y;
        float2 q = (step(0.0f.xx, d.xy) - p) / d.xy;
        float k = min(min(q.x, q.y), 1.0f / d.z);
        float3 hit = float3(p, 0.0f) + (d * k);
        bool back = (1.0f / d.z) <= min(q.x, q.y);
        bool vert = q.y < q.x;
        float up = step(d.y, 0.0f);
        float3 paint = lerp(float3(0.7200000286102294921875f, 0.680000007152557373046875f, 0.62000000476837158203125f), float3(0.5f, 0.560000002384185791015625f, 0.63999998569488525390625f), hp.y.xxx) * (0.75f + (0.3499999940395355224609375f * h.y));
        float lamp = 0.0f;
        if (back)
        {
            float thing = maskT.Sample(smp_1, (cell + clamp(hit.xy, 0.0599999986588954925537109375f.xx, 0.939999997615814208984375f.xx)) / float2(8.0f, 16.0f)).y;
            paint *= lerp(0.319999992847442626953125f, 1.0f, thing);
        }
        else
        {
            if (vert && (up > 0.5f))
            {
                lamp = smoothstep(0.17000000178813934326171875f, 0.119999997317790985107421875f, abs(hit.x - 0.5f)) * smoothstep(0.3400000035762786865234375f, 0.2800000011920928955078125f, abs(frac(hit.z * 2.0f) - 0.5f));
                paint *= 0.89999997615814208984375f;
            }
            else
            {
                if (vert)
                {
                    paint *= float3(0.4199999868869781494140625f, 0.36000001430511474609375f, 0.319999992847442626953125f);
                }
                else
                {
                    paint *= 0.7200000286102294921875f;
                }
            }
        }
        float deep = hit.z;
        float3 light = (((col * lit) * (0.300000011920928955078125f + (0.550000011920928955078125f * (1.0f - hit.y)))) * lerp(0.300000011920928955078125f, 1.0f, night)) + (sky * (((0.3400000035762786865234375f * (1.0f - deep)) * (1.0f - deep)) + 0.02999999932944774627685546875f));
        room = (paint * light) + ((((col * lit) * lamp) * 1.89999997615814208984375f) * lerp(0.449999988079071044921875f, 1.0f, night));
        if (h.y > 0.62000000476837158203125f)
        {
            float b = 0.1500000059604644775390625f + (0.60000002384185791015625f * hp.x);
            if (p.y < b)
            {
                room = (lerp(float3(0.550000011920928955078125f, 0.5299999713897705078125f, 0.5f), float3(0.36000001430511474609375f, 0.4000000059604644775390625f, 0.4600000083446502685546875f), hp.y.xxx) * (0.819999992847442626953125f + (0.180000007152557373046875f * sin(p.y * 170.0f)))) * ((((col * lit) * 0.3400000035762786865234375f) * night) + (sky * 0.300000011920928955078125f));
            }
        }
        room = lerp(room, ((((col * lit) * mk.y) * 0.4199999868869781494140625f) * lerp(0.25f, 1.0f, night)) + (sky * 0.070000000298023223876953125f), smoothstep(0.20000000298023223876953125f, 0.300000011920928955078125f, fw).xxx);
    }
    else
    {
        room = (lerp(((col * lit) * mk.y) * 0.4199999868869781494140625f, (lerp(float3(0.550000011920928955078125f, 0.7799999713897705078125f, 1.0f), float3(1.0f, 0.699999988079071044921875f, 0.4199999868869781494140625f), warm.xxx) * share) * 0.23999999463558197021484375f, melt.xxx) * lerp(0.25f, 1.0f, night)) + (sky * 0.070000000298023223876953125f);
    }
    o.color = room;
    return o;
}

float cityHeight(float2 b)
{
    bool _870 = b.x < 0.0f;
    bool _877;
    if (!_870)
    {
        _877 = b.y < 0.0f;
    }
    else
    {
        _877 = _870;
    }
    bool _885;
    if (!_877)
    {
        _885 = b.x > 18.0f;
    }
    else
    {
        _885 = _877;
    }
    bool _893;
    if (!_885)
    {
        _893 = b.y > 13.0f;
    }
    else
    {
        _893 = _885;
    }
    bool _922;
    if (!_893)
    {
        bool _900 = b.x > 8.5f;
        bool _907;
        if (_900)
        {
            _907 = b.x < 13.5f;
        }
        else
        {
            _907 = _900;
        }
        bool _914;
        if (_907)
        {
            _914 = b.y > 6.5f;
        }
        else
        {
            _914 = _907;
        }
        bool _921;
        if (_914)
        {
            _921 = b.y < 10.5f;
        }
        else
        {
            _921 = _914;
        }
        _922 = _921;
    }
    else
    {
        _922 = _893;
    }
    if (_922)
    {
        return 0.0f;
    }
    float2 c = b - float2(6.30000019073486328125f, 6.650000095367431640625f);
    float e = length(float2(c.x / 1.35000002384185791015625f, c.y));
    float2 param = b + 7.0f.xx;
    float h = ch1(param);
    float _950;
    if (e < 3.2999999523162841796875f)
    {
        _950 = 210.0f;
    }
    else
    {
        _950 = (e < 5.19999980926513671875f) ? 140.0f : 58.0f;
    }
    return _950 * (0.550000011920928955078125f + (0.75f * h));
}

float3 cityShop(float m, float b)
{
    float2 param = float2(m, (b * 57.0f) + 3.0f);
    float h = ch1(param);
    float3 _833;
    if (h < 0.36000001430511474609375f)
    {
        _833 = float3(0.02999999932944774627685546875f, 0.0199999995529651641845703125f, 0.0500000007450580596923828125f);
    }
    else
    {
        float3 _841;
        if (h < 0.519999980926513671875f)
        {
            _841 = float3(1.0f, 0.519999980926513671875f, 0.180000007152557373046875f);
        }
        else
        {
            float3 _849;
            if (h < 0.680000007152557373046875f)
            {
                _849 = float3(0.550000011920928955078125f, 0.20000000298023223876953125f, 1.0f);
            }
            else
            {
                bool3 _861 = (h < 0.839999973773956298828125f).xxx;
                _849 = float3(_861.x ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).x : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).x, _861.y ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).y : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).y, _861.z ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).z : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).z);
            }
            _841 = _849;
        }
        _833 = _841;
    }
    return _833;
}

float3 cityMirror(float3 P, float3 R, float night, float3 sky, float3 amb, float blur)
{
    float2 g = (P.xz - float2(1250.0f, -500.0f)) * 0.00999999977648258209228515625f;
    float2 d = R.xz * 0.00999999977648258209228515625f;
    float2 _985 = abs(d);
    bool2 _986 = bool2(_985.x < 9.9999999747524270787835121154785e-07f.xx.x, _985.y < 9.9999999747524270787835121154785e-07f.xx.y);
    d = float2(_986.x ? 9.9999999747524270787835121154785e-07f.xx.x : d.x, _986.y ? 9.9999999747524270787835121154785e-07f.xx.y : d.y);
    float2 up = step(0.0f.xx, d);
    float2 e = lerp(0.839999973773956298828125f.xx, 0.1599999964237213134765625f.xx, up);
    float2 n = lerp(ceil((g - e) - 0.00200000009499490261077880859375f.xx) - 1.0f.xx, floor((g - e) + 0.00200000009499490261077880859375f.xx) + 1.0f.xx, up) + e;
    float2 t = (n - g) / d;
    float2 dt = 1.0f.xx / abs(d);
    float _1050;
    float _1067;
    float3 _1206;
    for (int k = 0; k < 3; k++)
    {
        bool ax = t.x < t.y;
        if (ax)
        {
            _1050 = t.x;
        }
        else
        {
            _1050 = t.y;
        }
        float s = _1050;
        float2 q = g + (d * s);
        if (ax)
        {
            _1067 = q.y;
        }
        else
        {
            _1067 = q.x;
        }
        float w = _1067;
        float u = frac(w);
        float y = P.y + (R.y * s);
        if ((u > 0.1599999964237213134765625f) && (u < 0.839999973773956298828125f))
        {
            float2 b = floor(q + ((d * 0.001000000047497451305389404296875f) / max(length(d), 9.9999999747524270787835121154785e-07f).xx));
            float2 param = b;
            float H = cityHeight(param);
            if (y < H)
            {
                float id = ((b.x * 3.0f) + (b.y * 41.0f)) + (ax ? 0.5f : 0.0f);
                float2 param_1 = float2(id, 5.0f);
                float hb = ch1(param_1);
                u *= 100.0f;
                y = abs(y);
                float3 wall = lerp(sky * (0.300000011920928955078125f + (0.25f * hb)), amb * (0.100000001490116119384765625f + (0.100000001490116119384765625f * hb)), 0.550000011920928955078125f.xxx);
                float param_2 = blur + (s * 0.0040000001899898052215576171875f);
                float soft = saturate(param_2);
                float2 c = float2(u / 3.2000000476837158203125f, y / 3.599999904632568359375f);
                float2 i = floor(c);
                float2 param_3 = i + id.xx;
                float2 r = ch2(param_3);
                float2 f2 = abs(frac(c) - 0.5f.xx);
                float pane = smoothstep(0.5f, lerp(0.4000000059604644775390625f, 0.0500000007450580596923828125f, soft), f2.x) * smoothstep(0.5f, lerp(0.36000001430511474609375f, 0.0f, soft), f2.y);
                wall *= lerp(1.0f, 0.7200000286102294921875f + (0.5f * pane), 1.0f - blur);
                if (r.y < 0.449999988079071044921875f)
                {
                    _1206 = float3(1.0f, 0.660000026226043701171875f, 0.36000001430511474609375f);
                }
                else
                {
                    bool3 _1220 = (r.y < 0.87999999523162841796875f).xxx;
                    _1206 = float3(_1220.x ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).x : float3(1.0f, 0.25f, 0.64999997615814208984375f).x, _1220.y ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).y : float3(1.0f, 0.25f, 0.64999997615814208984375f).y, _1220.z ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).z : float3(1.0f, 0.25f, 0.64999997615814208984375f).z);
                }
                float3 win = _1206 * ((step(0.660000026226043701171875f, r.x) * pane) * (0.3499999940395355224609375f + r.x));
                float param_4 = (blur * 0.800000011920928955078125f) + (s * 0.0030000000260770320892333984375f);
                win = lerp(win, float3(0.1599999964237213134765625f, 0.1500000059604644775390625f, 0.17000000178813934326171875f), saturate(param_4).xxx);
                float m = (u / 4.30000019073486328125f) - 0.5f;
                float mk = floor(m);
                float ms = smoothstep(0.5f - (0.5f * max(soft, 0.119999997317790985107421875f)), 0.5f + (0.5f * max(soft, 0.119999997317790985107421875f)), m - mk);
                float param_5 = mk;
                float param_6 = id;
                float param_7 = mk + 1.0f;
                float param_8 = id;
                float3 shop = lerp(cityShop(param_5, param_6), cityShop(param_7, param_8), ms.xxx);
                shop = lerp(shop, float3(0.4199999868869781494140625f, 0.36000001430511474609375f, 0.439999997615814208984375f), 0.449999988079071044921875f.xxx);
                float ty = (y - 4.849999904632568359375f) / (0.2199999988079071044921875f + (1.10000002384185791015625f * soft));
                float low = 1.0f - smoothstep(3.599999904632568359375f, 4.599999904632568359375f + soft, y);
                float2 param_9 = float2(id, 9.0f);
                float param_10 = ch1(param_9);
                float3 tube = cityNeon(param_10);
                float3 glow = ((win * (0.62000000476837158203125f * smoothstep(5.0f, 6.5f, y))) + (shop * ((0.36000001430511474609375f * low) * (0.550000011920928955078125f + ((0.449999988079071044921875f * y) / 4.0f))))) + (tube * ((exp((-ty) * ty) * (1.7000000476837158203125f / (1.0f + (2.2000000476837158203125f * soft)))) + (0.100000001490116119384765625f * exp((-abs(y - 4.849999904632568359375f)) * 0.4000000059604644775390625f))));
                float edge = min(u - 16.0f, 84.0f - u);
                if ((hb > 0.4000000059604644775390625f) && (y > 5.400000095367431640625f))
                {
                    float param_11 = hb;
                    glow += (cityNeon(param_11) * (exp(((-edge) * edge) * 2.0f) * 0.89999997615814208984375f));
                }
                return (wall * (1.0f - (0.75f * night))) + ((glow * lerp(0.180000007152557373046875f, 1.0f, night)) * (1.0f - (0.60000002384185791015625f * smoothstep(80.0f, 260.0f, s))));
            }
        }
        if (ax)
        {
            t.x += dt.x;
        }
        else
        {
            t.y += dt.y;
        }
    }
    return sky;
}

float3 skyAt(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    float3 _2877 = lerp(_2186_f.groundColor.xyz, lerp(_2186_f.skyHorizon.xyz, _2186_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _2186_f.skyZenith.w;
    return _2877;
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
    float _411 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0f;
    float _415 = roomHash(param_2, param_3);
    tilt = (float2(_411, _415) - 0.5f.xx) * 0.02199999988079071044921875f;
    float2 param_4 = key;
    float param_5 = 3.0f;
    float _426 = roomHash(param_4, param_5);
    float r1 = _426;
    float2 param_6 = key;
    float param_7 = 4.0f;
    float _431 = roomHash(param_6, param_7);
    float r2 = _431;
    float2 param_8 = key;
    float param_9 = 5.0f;
    float _437 = roomHash(param_8, param_9);
    float r3 = _437;
    float2 param_10 = key;
    float param_11 = 6.0f;
    float _443 = roomHash(param_10, param_11);
    float r4 = _443;
    float3 d = float3((-dot(V, T)) / 3.0f, V.y / 3.400000095367431640625f, max(dot(V, N), 0.02999999932944774627685546875f) / 4.5f);
    if (r3 > 0.5f)
    {
        p.x = 1.0f - p.x;
        d.x = -d.x;
    }
    float3 _473 = d;
    float3 _477 = d;
    float2 _479 = abs(_477.xy);
    bool2 _481 = bool2(_479.x < 9.9999997473787516355514526367188e-06f.xx.x, _479.y < 9.9999997473787516355514526367188e-06f.xx.y);
    float2 _482 = float2(_481.x ? 9.9999997473787516355514526367188e-06f.xx.x : _473.xy.x, _481.y ? 9.9999997473787516355514526367188e-06f.xx.y : _473.xy.y);
    d.x = _482.x;
    d.y = _482.y;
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

float4 cityFoot(float3 P, float night)
{
    float2 g = (P.xz - float2(1250.0f, -500.0f)) * 0.00999999977648258209228515625f;
    float2 b = floor(g);
    float2 u = frac(g);
    float2 o = max(0.1599999964237213134765625f.xx - u, u - 0.839999973773956298828125f.xx);
    float2 q = b + (step(0.839999973773956298828125f.xx, u) * 0.0f);
    float2 from = max(o, 0.0f.xx) * 100.0f;
    float dist = length(from);
    if (dist > 17.0f)
    {
        return float4(0.0f, 0.0f, 0.0f, 1.0f);
    }
    float2 param = b;
    if (cityHeight(param) <= 0.0f)
    {
        return float4(0.0f, 0.0f, 0.0f, 1.0f);
    }
    bool ax = o.x > o.y;
    float _1587;
    if (ax)
    {
        _1587 = u.y;
    }
    else
    {
        _1587 = u.x;
    }
    float w = _1587 * 100.0f;
    float id = ((b.x * 3.0f) + (b.y * 41.0f)) + (ax ? 0.5f : 0.0f);
    float m = (w / 4.30000019073486328125f) - 0.5f;
    float k = floor(m);
    float s = smoothstep(0.25f, 0.75f, m - k);
    float param_1 = dist / 9.0f;
    float spread = saturate(param_1);
    float param_2 = k;
    float param_3 = id;
    float param_4 = k + 1.0f;
    float param_5 = id;
    float3 shop = lerp(cityShop(param_2, param_3), cityShop(param_4, param_5), lerp(s, 0.5f, spread).xxx);
    float2 param_6 = float2(id, 9.0f);
    float param_7 = ch1(param_6);
    float3 tube = cityNeon(param_7);
    float _1656;
    if (max(o.x, o.y) < 0.0f)
    {
        _1656 = 1.0f;
    }
    else
    {
        _1656 = exp((-dist) * 0.300000011920928955078125f);
    }
    float inner = _1656;
    return float4(((lerp(shop, float3(0.449999988079071044921875f, 0.4000000059604644775390625f, 0.4600000083446502685546875f), 0.3499999940395355224609375f.xxx) * (0.60000002384185791015625f * inner)) + (tube * (0.3400000035762786865234375f * exp((-dist) * 0.1599999964237213134765625f)))) * night, 1.0f - (0.550000011920928955078125f * exp((-dist) * 0.89999997615814208984375f)));
}

float cnoise(float2 p)
{
    float2 i = floor(p);
    float2 u = frac(p);
    u = (u * u) * (3.0f.xx - (u * 2.0f));
    float2 param = i;
    float2 param_1 = i + float2(1.0f, 0.0f);
    float2 param_2 = i + float2(0.0f, 1.0f);
    float2 param_3 = i + 1.0f.xx;
    return lerp(lerp(ch1(param), ch1(param_1), u.x), lerp(ch1(param_2), ch1(param_3), u.x), u.y);
}

float2 cityDrops(float2 p, float t, float amount)
{
    float2 o = 0.0f.xx;
    for (int k = 0; k < 2; k++)
    {
        float2 q = (p * ((k == 0) ? 2.599999904632568359375f : 3.7000000476837158203125f)) + (float(k) * 17.299999237060546875f).xx;
        float2 i = floor(q);
        float2 param = i + (float(k) * 7.0f).xx;
        float2 h = ch2(param);
        float s = (t * 1.35000002384185791015625f) + (h.x * 9.0f);
        float n = floor(s);
        float a = s - n;
        float2 param_1 = (i + (n * 3.099999904632568359375f).xx) + 0.5f.xx;
        float2 e = (ch2(param_1) * 0.5f) + 0.25f.xx;
        if (h.y > amount)
        {
            continue;
        }
        float2 v = (q - i) - e;
        float r = length(v) + 9.9999997473787516355514526367188e-05f;
        float x = (r - (a * 0.4199999868869781494140625f)) * 26.0f;
        o += ((v / r.xx) * ((((sin(x) * exp(((-x) * x) * 0.100000001490116119384765625f)) * (1.0f - a)) * (1.0f - a)) * step(r, 0.4799999892711639404296875f)));
    }
    return o;
}

float sunFar(float3 N)
{
    if (_2186_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_2186_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _2186_f.aoParams.z) + 0.5f.xx;
    float2 _2220 = abs(uv - 0.5f.xx);
    if (any(bool2(_2220.x > 0.499000012874603271484375f.xx.x, _2220.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _2248 = m;
    float3 _2250 = _2248.xyz * 40.0f;
    m.x = _2250.x;
    m.y = _2250.y;
    m.z = _2250.z;
    float _2285 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _2285;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_2294.Load(li * 80 + 44)));
    uint count = uint(asfloat(_2294.Load(li * 80 + 72)));
    float _2309;
    if (li == 0u)
    {
        float3 param = N;
        _2309 = sunFar(param);
    }
    else
    {
        _2309 = 1.0f;
    }
    float wide = _2309;
    bool _2321 = (first < 0) || (count == 0u);
    bool _2330;
    if (!_2321)
    {
        _2330 = _2186_f.counts.z == 0u;
    }
    else
    {
        _2330 = _2321;
    }
    if (_2330)
    {
        return wide;
    }
    float param_1 = (_2186_f.shadowParams.w - vViewDepth) / (_2186_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _2372 = count > 1u;
    bool _2380;
    if (_2372)
    {
        _2380 = zd > _2186_f.cascadeSplits.x;
    }
    else
    {
        _2380 = _2372;
    }
    if (_2380)
    {
        vi++;
    }
    bool _2386 = count > 2u;
    bool _2393;
    if (_2386)
    {
        _2393 = zd > _2186_f.cascadeSplits.y;
    }
    else
    {
        _2393 = _2386;
    }
    if (_2393)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_2294.Load(li * 80 + 64)) * asfloat(_2408.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _2420 = asfloat(uint4x4(_2408.Load4(vi * 96 + 0), _2408.Load4(vi * 96 + 16), _2408.Load4(vi * 96 + 32), _2408.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _2420);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _2438 = abs(uv - 0.5f.xx);
    bool _2441 = any(bool2(_2438.x > 0.5f.xx.x, _2438.y > 0.5f.xx.y));
    bool _2448;
    if (!_2441)
    {
        _2448 = c.z > 1.0f;
    }
    else
    {
        _2448 = _2441;
    }
    if (_2448)
    {
        return wide;
    }
    float4 r = asfloat(_2408.Load4(vi * 96 + 64));
    float t = _2186_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_2186_f.aoParams.y > 0.75f)
    {
        float3 _2503 = float3(uv, c.z);
        float _2513 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _2503.xy, _2503.z), fade * asfloat(_2294.Load(li * 80 + 60))));
        return _2513;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_2408.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_2408.Load(vi * 96 + 8)), asfloat(_2408.Load(vi * 96 + 24)), asfloat(_2408.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _2749 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _2749.xy, _2749.z);
    }
    float _2766 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_2294.Load(li * 80 + 60))));
    return _2766;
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
    float3 s = lerp(_2186_f.skyHorizon.xyz, _2186_f.skyZenith.xyz, saturate(param).xxx) * _2186_f.skyZenith.w;
    float param_1 = dot(R, _2186_f.sunDir.xyz);
    float g = saturate(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (_2186_f.sunColor.xyz * ((0.100000001490116119384765625f * g) + (0.449999988079071044921875f * pow(g, 24.0f))));
    return lerp(s * 0.2199999988079071044921875f, s, smoothstep(h - 0.0500000007450580596923828125f, h + 0.0500000007450580596923828125f, R.y).xxx);
}

void frag_main()
{
    uint mi = _2974.Load(vInstance * 160 + 128);
    uint flags = _2986.Load(mi * 96 + 80);
    uint uvSets = _2986.Load(mi * 96 + 84);
    float4 xf = asfloat(_2986.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _3029 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_3029.x ? uv1.x : uv0.x, _3029.y ? uv1.y : uv0.y)) * asfloat(_2986.Load4(mi * 96 + 0));
    float4 mr = asfloat(_2986.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        bool2 _3063 = (((uvSets >> 2u) & 1u) != 0u).xx;
        float3 rgb = tMetal.Sample(smp, float2(_3063.x ? uv1.x : uv0.x, _3063.y ? uv1.y : uv0.y)).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
    }
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_2986.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _3106 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_3106.x ? uv1.x : uv0.x, _3106.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = _2186_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    if (((flags & 8u) != 0u) && true)
    {
        bool2 _3161 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_3161.x ? uv1.x : uv0.x, _3161.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _3179 = nt;
        float2 _3181 = _3179.xy * mr.w;
        nt.x = _3181.x;
        nt.y = _3181.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        outColor = float4(base.xyz + emissive, 1.0f);
        if (vUV1.y > 0.0f)
        {
            float3 sky0 = lerp(_2186_f.groundColor.xyz, _2186_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2186_f.skyZenith.w;
            float3 param = base.xyz;
            float3 param_1 = vTangent.xyz;
            float2 param_2 = vUV1;
            float param_3 = rough;
            float3 param_4 = vWorldPos;
            float3 param_5 = toEye / dist.xxx;
            float3 param_6 = sky0;
            float3 _3269 = nxInterior(param, param_1, param_2, param_3, param_4, param_5, param_6);
            float3 _3281 = _3269 + ((((base.xyz * 0.300000011920928955078125f) + 0.0199999995529651641845703125f.xxx) * sky0) * smoothstep(10.0f, 40.0f, dist));
            outColor.x = _3281.x;
            outColor.y = _3281.y;
            outColor.z = _3281.z;
            float dens = _2186_f.fogColor.w;
            float fd = dist - _2186_f.fogParams.z;
            if ((dens > 0.0f) && (fd > 0.0f))
            {
                float k = max(_2186_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
                float dh = k * (vWorldPos.y - _2186_f.cameraPos.y);
                float e0 = exp((-k) * (_2186_f.cameraPos.y - _2186_f.fogParams.y));
                float _3332;
                if (abs(dh) > 0.001000000047497451305389404296875f)
                {
                    _3332 = (e0 * (1.0f - exp(-dh))) / dh;
                }
                else
                {
                    _3332 = e0;
                }
                float fh = _3332;
                float4 _3346 = outColor;
                float3 _3364 = lerp(_3346.xyz, _2186_f.fogColor.xyz, min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _2186_f.fogParams.w).xxx);
                outColor.x = _3364.x;
                outColor.y = _3364.y;
                outColor.z = _3364.z;
            }
        }
        return;
    }
    if ((flags & 2048u) != 0u)
    {
        float param_7 = em.w;
        float night = saturate(param_7);
        float y0 = max(vWorldPos.y - 5.0f, 0.0f);
        float3 T_1 = normalize(vTangent.xyz);
        float3 sky0_1 = lerp(_2186_f.groundColor.xyz, _2186_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2186_f.skyZenith.w;
        float2 param_8 = floor(asfloat(_2974.Load4(vInstance * 160 + 48)).xz * 0.100000001490116119384765625f);
        float seed = ch1(param_8);
        float2 param_9 = uv0;
        float3 param_10 = vWorldPos;
        float3 param_11 = N;
        float3 param_12 = T_1;
        float3 param_13 = V;
        float param_14 = seed;
        float param_15 = mr.x;
        float param_16 = mr.z;
        float param_17 = night;
        float3 param_18 = sky0_1;
        Facade w = cityFacade(tEmissive, smp, param_9, param_10, param_11, param_12, param_13, param_14, param_15, param_16, param_17, param_18);
        float glint = 0.0f;
        float3 li = lerp(_2186_f.groundColor.xyz, _2186_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2186_f.skyZenith.w;
        float3 R = reflect(-V, w.N);
        for (uint i = 0u; i < min(_2186_f.counts.x, 2u); i++)
        {
            float param_19 = -dot(N, asfloat(_2294.Load4(i * 80 + 16)).xyz);
            li += (asfloat(_2294.Load4(i * 80 + 32)).xyz * (saturate(param_19) * 0.3183098733425140380859375f));
        }
        float param_20 = dot(N, V);
        float NoV = saturate(param_20);
        float fr = 1.0f - NoV;
        fr = (((fr * fr) * fr) * fr) * fr;
        float F = w.f0 + ((1.0f - w.f0) * fr);
        float param_21 = R.y;
        float3 skyR = lerp(_2186_f.skyHorizon.xyz, _2186_f.skyZenith.xyz, saturate(param_21).xxx) * _2186_f.skyZenith.w;
        float param_22 = dot(R, _2186_f.sunDir.xyz);
        float sg = saturate(param_22);
        sg *= sg;
        sg *= sg;
        sg *= sg;
        skyR += (_2186_f.sunColor.xyz * ((0.0500000007450580596923828125f * sg) + (0.550000011920928955078125f * pow(sg, 40.0f))));
        float3 _3572;
        if (dist < (420.0f - (330.0f * _2186_f.aoParams.y)))
        {
            float3 param_23 = vWorldPos;
            float3 param_24 = R;
            float param_25 = night;
            float3 param_26 = skyR;
            float3 param_27 = sky0_1;
            float param_28 = smoothstep(30.0f, 200.0f, dist);
            _3572 = cityMirror(param_23, param_24, param_25, param_26, param_27, param_28);
        }
        else
        {
            float param_29 = 1.0f - (R.y * 2.0f);
            _3572 = lerp(skyR, sky0_1 * 0.4000000059604644775390625f, (0.449999988079071044921875f * saturate(param_29)).xxx);
        }
        float3 mirror = _3572;
        float2 param_30 = float2(seed * 31.0f, 4.0f);
        float param_31 = ch1(param_30);
        float3 tube = cityNeon(param_31);
        float3 param_32 = R;
        float3 wall = (base.xyz * (li + (tube * ((night * 0.4199999868869781494140625f) * exp((-y0) * 0.085000000894069671630859375f))))) + ((skyAt(param_32) * (0.039999999105930328369140625f + (0.5f * fr))) * 0.3499999940395355224609375f);
        float strip = tEmissive.Sample(smp, uv0).z;
        float3 col = lerp(wall, (w.color * (1.0f - F)) + ((mirror * F) * lerp(float3(0.800000011920928955078125f, 0.930000007152557373046875f, 1.0f), 1.0f.xxx, fr.xxx)), w.glass.xxx) + ((tube * strip) * lerp(0.0599999986588954925537109375f, 0.85000002384185791015625f, night));
        float dens_1 = _2186_f.fogColor.w;
        float fd_1 = dist - _2186_f.fogParams.z;
        if ((dens_1 > 0.0f) && (fd_1 > 0.0f))
        {
            float k_1 = max(_2186_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
            float dh_1 = k_1 * (vWorldPos.y - _2186_f.cameraPos.y);
            float e0_1 = exp((-k_1) * (_2186_f.cameraPos.y - _2186_f.fogParams.y));
            float _3716;
            if (abs(dh_1) > 0.001000000047497451305389404296875f)
            {
                _3716 = (e0_1 * (1.0f - exp(-dh_1))) / dh_1;
            }
            else
            {
                _3716 = e0_1;
            }
            float fh_1 = _3716;
            float param_33 = -dot(V, _2186_f.sunDir.xyz);
            float s = saturate(param_33);
            s *= s;
            s *= s;
            s *= s;
            col = lerp(col, _2186_f.fogColor.xyz + ((_2186_f.sunColor.xyz * s) * 0.1500000059604644775390625f), min(1.0f - exp(((-dens_1) * fd_1) * max(fh_1, 0.0f)), _2186_f.fogParams.w).xxx);
        }
        outColor = float4(col, 1.0f);
        return;
    }
    bool glass = rough < 0.100000001490116119384765625f;
    if (mr.z <= 0.0f)
    {
        float param_34 = dot(N, V);
        float NoV_1 = saturate(param_34);
        float fr_1 = 1.0f - NoV_1;
        fr_1 *= fr_1;
        fr_1 *= fr_1;
        float3 li_1 = lerp(_2186_f.groundColor.xyz, _2186_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2186_f.skyZenith.w;
        for (uint i_1 = 0u; i_1 < min(_2186_f.counts.x, 2u); i_1++)
        {
            float param_35 = -dot(N, asfloat(_2294.Load4(i_1 * 80 + 16)).xyz);
            li_1 += (asfloat(_2294.Load4(i_1 * 80 + 32)).xyz * (saturate(param_35) * 0.3183098733425140380859375f));
        }
        float3 col_1 = (base.xyz * li_1) + emissive;
        if (rough < 0.60000002384185791015625f)
        {
            float3 param_36 = reflect(-V, N);
            col_1 += (skyAt(param_36) * ((0.070000000298023223876953125f + (0.930000007152557373046875f * fr_1)) * (1.0f - rough)));
        }
        float dens_2 = _2186_f.fogColor.w;
        float fd_2 = dist - _2186_f.fogParams.z;
        if ((dens_2 > 0.0f) && (fd_2 > 0.0f))
        {
            float k_2 = max(_2186_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
            float dh_2 = k_2 * (vWorldPos.y - _2186_f.cameraPos.y);
            float e0_2 = exp((-k_2) * (_2186_f.cameraPos.y - _2186_f.fogParams.y));
            float _3915;
            if (abs(dh_2) > 0.001000000047497451305389404296875f)
            {
                _3915 = (e0_2 * (1.0f - exp(-dh_2))) / dh_2;
            }
            else
            {
                _3915 = e0_2;
            }
            float fh_2 = _3915;
            float param_37 = -dot(V, _2186_f.sunDir.xyz);
            float s_1 = saturate(param_37);
            s_1 *= s_1;
            s_1 *= s_1;
            s_1 *= s_1;
            col_1 = lerp(col_1, _2186_f.fogColor.xyz + ((_2186_f.sunColor.xyz * s_1) * 0.1500000059604644775390625f), min(1.0f - exp(((-dens_2) * fd_2) * max(fh_2, 0.0f)), _2186_f.fogParams.w).xxx);
        }
        outColor = float4(col_1, 1.0f);
        return;
    }
    if ((flags & 1024u) != 0u)
    {
        float3 T_2 = normalize(vTangent.xyz);
        float3 W = normalize(vNormal);
        float2 param_38 = uv0;
        float3 param_39 = W;
        float3 param_40 = T_2;
        float3 param_41 = toEye / dist.xxx;
        float param_42 = em.w;
        float3 param_43 = lerp(_2186_f.groundColor.xyz, _2186_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2186_f.skyZenith.w;
        float3 param_44 = asfloat(_2986.Load4(mi * 96 + 0)).xyz;
        float2 param_45;
        float3 _4024 = nxRoom(tBase, smp, param_38, param_39, param_40, param_41, param_42, param_43, param_44, param_45);
        float2 tilt = param_45;
        emissive = _4024;
        base.x = 0.0f;
        base.y = 0.0f;
        base.z = 0.0f;
        N = normalize((W + (T_2 * tilt.x)) + float3(0.0f, tilt.y, 0.0f));
    }
    float param_46 = (em.w - 0.60000002384185791015625f) * 2.5f;
    float cnight = saturate(param_46);
    float wet = 0.0f;
    float soaked = _2186_f.renderParams.z;
    float rain = _2186_f.renderParams.w;
    float2 rings = 0.0f.xx;
    float3 bounce = 0.0f.xxx;
    bool _4069 = dist < (160.0f - (90.0f * _2186_f.aoParams.y));
    bool _4075;
    if (_4069)
    {
        _4075 = vWorldPos.y < 9.0f;
    }
    else
    {
        _4075 = _4069;
    }
    bool _4082;
    if (_4075)
    {
        _4082 = vWorldPos.y > (-1.0f);
    }
    else
    {
        _4082 = _4075;
    }
    float4 _4083;
    if (_4082)
    {
        float3 param_47 = vWorldPos;
        float param_48 = cnight;
        _4083 = cityFoot(param_47, param_48);
    }
    else
    {
        _4083 = float4(0.0f, 0.0f, 0.0f, 1.0f);
    }
    float4 foot = _4083;
    bool flat_ = vNormal.y > 0.699999988079071044921875f;
    if (flat_)
    {
        bounce = foot.xyz * 0.62000000476837158203125f;
        float4 _4106 = base;
        float3 _4108 = _4106.xyz * lerp(1.0f, foot.w, 0.75f);
        base.x = _4108.x;
        base.y = _4108.y;
        base.z = _4108.z;
        if (dist < 200.0f)
        {
            float2 q = vWorldPos.xz;
            float2 param_49 = q * 0.12999999523162841796875f;
            float2 param_50 = (q * 0.4699999988079071044921875f) + 9.0f.xx;
            float _4144;
            if (dist < (45.0f - (40.0f * _2186_f.aoParams.y)))
            {
                float2 param_51 = q * 1.89999997615814208984375f;
                _4144 = 0.1599999964237213134765625f * cnoise(param_51);
            }
            else
            {
                _4144 = 0.07999999821186065673828125f;
            }
            float n = (cnoise(param_49) + (0.449999988079071044921875f * cnoise(param_50))) + _4144;
            wet = (smoothstep(lerp(0.800000011920928955078125f, 0.5f, soaked), lerp(0.980000019073486328125f, 0.86000001430511474609375f, soaked), n) * max(lerp(0.550000011920928955078125f, 1.0f, cnight), soaked)) * (1.0f - smoothstep(120.0f, 200.0f, dist));
            N = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), (0.939999997615814208984375f * wet).xxx));
            float4 _4188 = base;
            float3 _4190 = _4188.xyz * (((1.0f - (0.449999988079071044921875f * wet)) - (0.119999997317790985107421875f * cnight)) * (1.0f - (0.4199999868869781494140625f * soaked)));
            base.x = _4190.x;
            base.y = _4190.y;
            base.z = _4190.z;
            float far = 24.0f - (15.0f * _2186_f.aoParams.y);
            if ((rain > 0.0f) && (dist < far))
            {
                float2 param_52 = q;
                float param_53 = _2186_f.cameraParams.y;
                float param_54 = 0.25f + (0.550000011920928955078125f * rain);
                rings = cityDrops(param_52, param_53, param_54) * ((0.3499999940395355224609375f + (0.64999997615814208984375f * wet)) * (1.0f - (dist / far)));
                N = normalize(N + (float3(rings.x, 0.0f, rings.y) * 0.449999988079071044921875f));
            }
        }
    }
    else
    {
        float2 param_55 = floor(vWorldPos.xz * 0.0199999995529651641845703125f) + 3.0f.xx;
        float param_56 = ch1(param_55);
        bounce = cityNeon(param_56) * ((cnight * 0.20000000298023223876953125f) * exp((-abs(vWorldPos.y - 5.0f)) * 0.2199999988079071044921875f));
    }
    float alpha = 1.0f;
    rough = clamp(rough, 0.07999999821186065673828125f, 1.0f);
    float param_57 = metallic;
    metallic = saturate(param_57);
    float3 diffuse = base.xyz * (1.0f - metallic);
    float3 f0 = lerp((0.07999999821186065673828125f * mr.z).xxx, base.xyz, metallic.xxx);
    float param_58 = dot(N, V);
    float NoV_2 = saturate(param_58);
    float fr_2 = 1.0f - NoV_2;
    fr_2 *= fr_2;
    fr_2 *= fr_2;
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    uint dirs = min(_2186_f.counts.x, 2u);
    for (uint i_2 = 0u; i_2 < dirs; i_2++)
    {
        float3 L = -asfloat(_2294.Load4(i_2 * 80 + 16)).xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0f)
        {
            continue;
        }
        uint param_59 = i_2;
        float3 param_60 = vNormal;
        float3 rad = asfloat(_2294.Load4(i_2 * 80 + 32)).xyz * (NoL * sunShadow(param_59, param_60));
        lit += (rad * 0.3183098733425140380859375f);
        if (rough < 0.800000011920928955078125f)
        {
            float3 H = normalize(V + L);
            float param_61 = dot(N, H);
            float NoH = saturate(param_61);
            float param_62 = dot(V, H);
            float VoH = saturate(param_62);
            float a = max(rough * rough, 0.01200000010430812835693359375f);
            float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0f;
            spec += (((f0 + ((1.0f.xxx - f0) * pow(1.0f - VoH, 5.0f))) * min((((a * a) / ((3.1415927410125732421875f * d) * d)) * 0.25f) / lerp(NoL * NoV_2, 1.0f, 0.25f + (0.75f * rough)), 64.0f)) * rad);
        }
    }
    uint n_1 = _2974.Load(vInstance * 160 + 136) & 255u;
    for (uint k_3 = 0u; k_3 < n_1; k_3++)
    {
        uint li_2 = (_2974.Load(vInstance * 160 + (k_3 >> uint(2)) * 4 + 144) >> ((k_3 & 3u) * 8u)) & 255u;
        float3 d_1 = asfloat(_2294.Load4(li_2 * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = asfloat(_2294.Load(li_2 * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w_1 = 1.0f - (x * x);
        float param_63 = dot(N, d_1) * rsqrt(d2);
        float att = ((w_1 * w_1) / (d2 + 1.0f)) * saturate(param_63);
        if (uint(asfloat(_2294.Load(li_2 * 80 + 28))) == 2u)
        {
            float param_64 = dot((-d_1) * rsqrt(d2), asfloat(_2294.Load4(li_2 * 80 + 16)).xyz);
            float param_65 = asfloat(_2294.Load(li_2 * 80 + 48));
            float param_66 = asfloat(_2294.Load(li_2 * 80 + 52));
            att *= spotAttenuation(param_64, param_65, param_66);
        }
        if (glass && (rg > 20.0f))
        {
            float a_1 = max(dot(reflect(-V, N), d_1) * rsqrt(d2), 0.0f);
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            spec += (asfloat(_2294.Load4(li_2 * 80 + 32)).xyz * ((((((0.0500000007450580596923828125f * w_1) * w_1) / ((d2 * 0.0500000007450580596923828125f) + 1.0f)) * a_1) * a_1) * a_1));
        }
        if (vNormal.y > 0.699999988079071044921875f)
        {
            float3 R_1 = reflect(-V, N);
            float3 Ld = d_1 * rsqrt(d2);
            float a_2 = max(dot(normalize(float3(R_1.x, R_1.y * 0.3499999940395355224609375f, R_1.z)), normalize(float3(Ld.x, Ld.y * 0.3499999940395355224609375f, Ld.z))), 0.0f);
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            spec += (asfloat(_2294.Load4(li_2 * 80 + 32)).xyz * (((((0.002199999988079071044921875f * w_1) * w_1) / (1.0f + (d2 * 0.0199999995529651641845703125f))) * a_2) * ((0.25f * cnight) + wet)));
        }
        lit += (asfloat(_2294.Load4(li_2 * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 amb = lerp(_2186_f.groundColor.xyz, _2186_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2186_f.skyZenith.w;
    if (_2186_f.aoParams.x > 0.5f)
    {
        float corner = tCorner.SampleLevel(smp, gl_FragCoord.xy / _2186_f.cameraParams.zw, 0.0f).x;
        amb *= lerp(float3(corner * corner, corner, corner), corner.xxx, (0.60000002384185791015625f + (0.4000000059604644775390625f * corner)).xxx);
        lit *= (0.550000011920928955078125f + (0.449999988079071044921875f * corner));
    }
    lit += bounce;
    float3 col_2 = ((diffuse * (lit + amb)) + spec) + emissive;
    bool ground = vNormal.y > 0.699999988079071044921875f;
    bool _4744 = !ground;
    bool _4750;
    if (_4744)
    {
        _4750 = em.x > 0.0f;
    }
    else
    {
        _4750 = _4744;
    }
    bool _4804;
    if (_4750)
    {
        bool _4756 = uv0.y < 0.3125f;
        bool _4776;
        if (!_4756)
        {
            bool _4763 = uv0.y < 0.625f;
            bool _4769;
            if (_4763)
            {
                _4769 = uv0.x > 0.5f;
            }
            else
            {
                _4769 = _4763;
            }
            bool _4775;
            if (_4769)
            {
                _4775 = uv0.x < 0.75f;
            }
            else
            {
                _4775 = _4769;
            }
            _4776 = _4775;
        }
        else
        {
            _4776 = _4756;
        }
        bool _4803;
        if (!_4776)
        {
            bool _4782 = uv0.y > 0.75f;
            bool _4789;
            if (_4782)
            {
                _4789 = uv0.y < 0.875f;
            }
            else
            {
                _4789 = _4782;
            }
            bool _4796;
            if (_4789)
            {
                _4796 = uv0.x > 0.4375f;
            }
            else
            {
                _4796 = _4789;
            }
            bool _4802;
            if (_4796)
            {
                _4802 = uv0.x < 0.625f;
            }
            else
            {
                _4802 = _4796;
            }
            _4803 = _4802;
        }
        else
        {
            _4803 = _4776;
        }
        _4804 = _4803;
    }
    else
    {
        _4804 = _4750;
    }
    bool _4815;
    if (_4804)
    {
        _4815 = dist < (70.0f - (50.0f * _2186_f.aoParams.y));
    }
    else
    {
        _4815 = _4804;
    }
    bool pane = _4815;
    float _4818;
    if (ground)
    {
        _4818 = max(wet, max(0.300000011920928955078125f * cnight, 0.519999980926513671875f * soaked));
    }
    else
    {
        _4818 = 0.0f;
    }
    float film = _4818;
    bool _4849;
    if (!pane)
    {
        bool _4839 = film > (0.0199999995529651641845703125f + (0.100000001490116119384765625f * _2186_f.aoParams.y));
        bool _4848;
        if (_4839)
        {
            _4848 = dist < (170.0f - (100.0f * _2186_f.aoParams.y));
        }
        else
        {
            _4848 = _4839;
        }
        _4849 = _4848;
    }
    else
    {
        _4849 = pane;
    }
    if (_4849)
    {
        float3 _4854;
        if (ground)
        {
            _4854 = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), 0.75f.xxx) + (float3(rings.x, 0.0f, rings.y) * 0.100000001490116119384765625f));
        }
        else
        {
            _4854 = normalize(vNormal);
        }
        float3 M = _4854;
        float3 R_2 = reflect(-V, M);
        float _4878;
        if (ground)
        {
            _4878 = max(R_2.y, 0.0199999995529651641845703125f);
        }
        else
        {
            _4878 = R_2.y;
        }
        R_2.y = _4878;
        float param_67 = dot(M, V);
        float c = 1.0f - saturate(param_67);
        float c2 = c * c;
        float F_1 = (ground ? 0.02999999932944774627685546875f : 0.04500000178813934326171875f) + (((0.949999988079071044921875f * c2) * c2) * c);
        float3 sky0_2 = lerp(_2186_f.groundColor.xyz, _2186_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2186_f.skyZenith.w;
        float3 param_68 = R_2;
        float _4932;
        if (ground)
        {
            _4932 = lerp(1.0f, 0.25f, wet);
        }
        else
        {
            _4932 = 0.0f;
        }
        float3 param_69 = vWorldPos + (M * 0.0500000007450580596923828125f);
        float3 param_70 = R_2;
        float param_71 = cnight;
        float3 param_72 = skyAt(param_68);
        float3 param_73 = sky0_2;
        float param_74 = _4932;
        float3 seen = cityMirror(param_69, param_70, param_71, param_72, param_73, param_74);
        F_1 *= (ground ? film : 1.0f);
        col_2 = (col_2 * (1.0f - F_1)) + (seen * F_1);
    }
    if (rough >= 0.60000002384185791015625f)
    {
        col_2 += (amb * ((f0 * 0.800000011920928955078125f) + ((1.0f.xxx - f0) * ((fr_2 * (1.0f - rough)) * 0.5f))));
    }
    else
    {
        float3 R_3 = reflect(-V, N);
        float3 _4989;
        if (glass)
        {
            float3 param_75 = R_3;
            _4989 = glassSky(param_75);
        }
        else
        {
            float3 param_76 = R_3;
            _4989 = skyAt(param_76);
        }
        col_2 += (_4989 * (f0 + (((1.0f.xxx - f0) * fr_2) * (1.0f - rough))));
    }
    float dens_3 = _2186_f.fogColor.w;
    float fd_3 = dist - _2186_f.fogParams.z;
    if ((dens_3 > 0.0f) && (fd_3 > 0.0f))
    {
        float k_4 = max(_2186_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _2186_f.cameraPos.y - _2186_f.fogParams.y;
        float dh_3 = k_4 * (vWorldPos.y - _2186_f.cameraPos.y);
        float e0_3 = exp((-k_4) * h0);
        float _5056;
        if (abs(dh_3) > 0.001000000047497451305389404296875f)
        {
            _5056 = (e0_3 * (1.0f - exp(-dh_3))) / dh_3;
        }
        else
        {
            _5056 = e0_3;
        }
        float fh_3 = _5056;
        float amount = min(1.0f - exp(((-dens_3) * fd_3) * max(fh_3, 0.0f)), _2186_f.fogParams.w);
        float param_77 = -dot(V, _2186_f.sunDir.xyz);
        float s_2 = saturate(param_77);
        s_2 *= s_2;
        s_2 *= s_2;
        s_2 *= s_2;
        col_2 = lerp(col_2, (_2186_f.fogColor.xyz + ((_2186_f.sunColor.xyz * s_2) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
    }
    outColor = float4(col_2, alpha);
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
