// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene.frag NX_MASKED. Do not edit.
struct Facade
{
    float3 color;
    float glass;
    float3 N;
    float f0;
};

struct ShadowViewGPU
{
    row_major float4x4 viewProj;
    float4 atlasRect;
    float4 params;
};

struct LightGPU
{
    float4 positionRange;
    float4 directionType;
    float4 color;
    float4 spot;
    float4 shadow;
};

struct ProbeGPU
{
    float4 position;
    float4 boxMin;
    float4 boxMax;
};

struct Shaded
{
    float3 diffuse;
    float3 specular;
    float alpha;
    float3 N;
    float roughness;
    float reflectivity;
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

static const float2 _2735[16] = { float2(-0.94201624393463134765625f, -0.39906215667724609375f), float2(0.94558608531951904296875f, -0.768907248973846435546875f), float2(-0.094184100627899169921875f, -0.929388701915740966796875f), float2(0.34495937824249267578125f, 0.29387760162353515625f), float2(-0.91588580608367919921875f, 0.4577143192291259765625f), float2(-0.8154423236846923828125f, -0.87912464141845703125f), float2(-0.38277542591094970703125f, 0.2767684459686279296875f), float2(0.9748439788818359375f, 0.7564837932586669921875f), float2(0.4432332515716552734375f, -0.9751155376434326171875f), float2(0.5374298095703125f, -0.473734200000762939453125f), float2(-0.2649691104888916015625f, -0.418930232524871826171875f), float2(0.79197514057159423828125f, 0.19090187549591064453125f), float2(-0.24188840389251708984375f, 0.997065067291259765625f), float2(-0.8140995502471923828125f, 0.91437590122222900390625f), float2(0.1998412609100341796875f, 0.786413669586181640625f), float2(0.14383161067962646484375f, -0.141007900238037109375f) };

cbuffer NxFrameBlock : register(b1, space1)
{
    FrameUniforms _2435_f : packoffset(c0);
};

ByteAddressBuffer _2952 : register(t6, space1);
ByteAddressBuffer _3354 : register(t2, space1);
ByteAddressBuffer _3377 : register(t3, space1);
ByteAddressBuffer _3826 : register(t5, space1);
ByteAddressBuffer _5102 : register(t4, space1);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
Texture2D<float4> tBase : register(t0, space2);
SamplerState clampSmp : register(s1, space3);
Texture2D<float4> tNormal : register(t1, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tMetal : register(t2, space2);
Texture2D<float4> tRough : register(t3, space2);
Texture2D<float4> tAO : register(t4, space2);
Texture2D<float4> tEmissive : register(t5, space2);
Texture2D<float4> tSSAO : register(t10, space2);
Texture2D<float4> tDFG : register(t6, space2);
TextureCube<float4> tLocalProbe : register(t8, space2);
TextureCube<float4> tSkyProbe : register(t9, space2);
Texture2D<float4> tPlanar : register(t12, space2);
Texture2D<float4> tRefract : register(t13, space2);

static float4 gl_FragCoord;
static bool gl_FrontFacing;
static uint vInstance;
static float2 vUV;
static float2 vUV1;
static float3 vWorldPos;
static float3 vNormal;
static float4 vTangent;
static float vViewDepth;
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

void nxFadeDiscard()
{
    uint fw = _3354.Load(vInstance * 160 + 140);
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125f;
        float n = frac(52.98291778564453125f * frac(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
        bool _5798;
        if ((fw & 8u) != 0u)
        {
            _5798 = n < t;
        }
        else
        {
            _5798 = n >= t;
        }
        if (_5798)
        {
            discard;
        }
    }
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
    float _666 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0f;
    float _670 = roomHash(param_2, param_3);
    tilt = (float2(_666, _670) - 0.5f.xx) * 0.02199999988079071044921875f;
    float2 param_4 = key;
    float param_5 = 3.0f;
    float _681 = roomHash(param_4, param_5);
    float r1 = _681;
    float2 param_6 = key;
    float param_7 = 4.0f;
    float _686 = roomHash(param_6, param_7);
    float r2 = _686;
    float2 param_8 = key;
    float param_9 = 5.0f;
    float _691 = roomHash(param_8, param_9);
    float r3 = _691;
    float2 param_10 = key;
    float param_11 = 6.0f;
    float _697 = roomHash(param_10, param_11);
    float r4 = _697;
    float3 d = float3((-dot(V, T)) / 3.0f, V.y / 3.400000095367431640625f, max(dot(V, N), 0.02999999932944774627685546875f) / 4.5f);
    if (r3 > 0.5f)
    {
        p.x = 1.0f - p.x;
        d.x = -d.x;
    }
    float3 _727 = d;
    float3 _730 = d;
    float2 _732 = abs(_730.xy);
    bool2 _734 = bool2(_732.x < 9.9999997473787516355514526367188e-06f.xx.x, _732.y < 9.9999997473787516355514526367188e-06f.xx.y);
    float2 _735 = float2(_734.x ? 9.9999997473787516355514526367188e-06f.xx.x : _727.xy.x, _734.y ? 9.9999997473787516355514526367188e-06f.xx.y : _727.xy.y);
    d.x = _735.x;
    d.y = _735.y;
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
    float3 _1044;
    if (h < 0.3400000035762786865234375f)
    {
        _1044 = float3(0.07999999821186065673828125f, 0.800000011920928955078125f, 1.0f);
    }
    else
    {
        float3 _1053;
        if (h < 0.680000007152557373046875f)
        {
            _1053 = float3(1.0f, 0.070000000298023223876953125f, 0.4799999892711639404296875f);
        }
        else
        {
            bool3 _1066 = (h < 0.85000002384185791015625f).xxx;
            _1053 = float3(_1066.x ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).x : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).x, _1066.y ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).y : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).y, _1066.z ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).z : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).z);
        }
        _1044 = _1053;
    }
    return _1044;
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
    float3 _2089;
    if (flat_)
    {
        _2089 = lerp(float3(1.0f, 0.550000011920928955078125f, 0.2199999988079071044921875f), float3(1.0f, 0.7599999904632568359375f, 0.4600000083446502685546875f), hp.x.xxx);
    }
    else
    {
        _2089 = lerp(float3(0.4199999868869781494140625f, 0.800000011920928955078125f, 1.0f), float3(0.86000001430511474609375f, 0.949999988079071044921875f, 1.0f), hp.x.xxx);
    }
    float3 col = _2089;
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
        float3 _2166 = d;
        float3 _2168 = d;
        float2 _2170 = abs(_2168.xy);
        bool2 _2171 = bool2(_2170.x < 9.9999997473787516355514526367188e-06f.xx.x, _2170.y < 9.9999997473787516355514526367188e-06f.xx.y);
        float2 _2172 = float2(_2171.x ? 9.9999997473787516355514526367188e-06f.xx.x : _2166.xy.x, _2171.y ? 9.9999997473787516355514526367188e-06f.xx.y : _2166.xy.y);
        d.x = _2172.x;
        d.y = _2172.y;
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
    bool _1121 = b.x < 0.0f;
    bool _1128;
    if (!_1121)
    {
        _1128 = b.y < 0.0f;
    }
    else
    {
        _1128 = _1121;
    }
    bool _1136;
    if (!_1128)
    {
        _1136 = b.x > 18.0f;
    }
    else
    {
        _1136 = _1128;
    }
    bool _1144;
    if (!_1136)
    {
        _1144 = b.y > 13.0f;
    }
    else
    {
        _1144 = _1136;
    }
    bool _1173;
    if (!_1144)
    {
        bool _1151 = b.x > 8.5f;
        bool _1158;
        if (_1151)
        {
            _1158 = b.x < 13.5f;
        }
        else
        {
            _1158 = _1151;
        }
        bool _1165;
        if (_1158)
        {
            _1165 = b.y > 6.5f;
        }
        else
        {
            _1165 = _1158;
        }
        bool _1172;
        if (_1165)
        {
            _1172 = b.y < 10.5f;
        }
        else
        {
            _1172 = _1165;
        }
        _1173 = _1172;
    }
    else
    {
        _1173 = _1144;
    }
    if (_1173)
    {
        return 0.0f;
    }
    float2 c = b - float2(6.30000019073486328125f, 6.650000095367431640625f);
    float e = length(float2(c.x / 1.35000002384185791015625f, c.y));
    float2 param = b + 7.0f.xx;
    float h = ch1(param);
    float _1201;
    if (e < 3.2999999523162841796875f)
    {
        _1201 = 210.0f;
    }
    else
    {
        _1201 = (e < 5.19999980926513671875f) ? 140.0f : 58.0f;
    }
    return _1201 * (0.550000011920928955078125f + (0.75f * h));
}

float3 cityShop(float m, float b)
{
    float2 param = float2(m, (b * 57.0f) + 3.0f);
    float h = ch1(param);
    float3 _1084;
    if (h < 0.36000001430511474609375f)
    {
        _1084 = float3(0.02999999932944774627685546875f, 0.0199999995529651641845703125f, 0.0500000007450580596923828125f);
    }
    else
    {
        float3 _1092;
        if (h < 0.519999980926513671875f)
        {
            _1092 = float3(1.0f, 0.519999980926513671875f, 0.180000007152557373046875f);
        }
        else
        {
            float3 _1100;
            if (h < 0.680000007152557373046875f)
            {
                _1100 = float3(0.550000011920928955078125f, 0.20000000298023223876953125f, 1.0f);
            }
            else
            {
                bool3 _1112 = (h < 0.839999973773956298828125f).xxx;
                _1100 = float3(_1112.x ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).x : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).x, _1112.y ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).y : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).y, _1112.z ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).z : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).z);
            }
            _1092 = _1100;
        }
        _1084 = _1092;
    }
    return _1084;
}

float3 cityMirror(float3 P, float3 R, float night, float3 sky, float3 amb, float blur)
{
    float2 g = (P.xz - float2(1250.0f, -500.0f)) * 0.00999999977648258209228515625f;
    float2 d = R.xz * 0.00999999977648258209228515625f;
    float2 _1236 = abs(d);
    bool2 _1237 = bool2(_1236.x < 9.9999999747524270787835121154785e-07f.xx.x, _1236.y < 9.9999999747524270787835121154785e-07f.xx.y);
    d = float2(_1237.x ? 9.9999999747524270787835121154785e-07f.xx.x : d.x, _1237.y ? 9.9999999747524270787835121154785e-07f.xx.y : d.y);
    float2 up = step(0.0f.xx, d);
    float2 e = lerp(0.839999973773956298828125f.xx, 0.1599999964237213134765625f.xx, up);
    float2 n = lerp(ceil((g - e) - 0.00200000009499490261077880859375f.xx) - 1.0f.xx, floor((g - e) + 0.00200000009499490261077880859375f.xx) + 1.0f.xx, up) + e;
    float2 t = (n - g) / d;
    float2 dt = 1.0f.xx / abs(d);
    float _1300;
    float _1317;
    float3 _1456;
    for (int k = 0; k < 3; k++)
    {
        bool ax = t.x < t.y;
        if (ax)
        {
            _1300 = t.x;
        }
        else
        {
            _1300 = t.y;
        }
        float s = _1300;
        float2 q = g + (d * s);
        if (ax)
        {
            _1317 = q.y;
        }
        else
        {
            _1317 = q.x;
        }
        float w = _1317;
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
                    _1456 = float3(1.0f, 0.660000026226043701171875f, 0.36000001430511474609375f);
                }
                else
                {
                    bool3 _1470 = (r.y < 0.87999999523162841796875f).xxx;
                    _1456 = float3(_1470.x ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).x : float3(1.0f, 0.25f, 0.64999997615814208984375f).x, _1470.y ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).y : float3(1.0f, 0.25f, 0.64999997615814208984375f).y, _1470.z ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).z : float3(1.0f, 0.25f, 0.64999997615814208984375f).z);
                }
                float3 win = _1456 * ((step(0.660000026226043701171875f, r.x) * pane) * (0.3499999940395355224609375f + r.x));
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

float3 nxSky(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    return lerp(_2435_f.groundColor.xyz, lerp(_2435_f.skyHorizon.xyz, _2435_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _2435_f.skyZenith.w;
}

float2 nxWaterRipple(float2 wp, float tm, float nearF)
{
    float2 w1 = (wp * 0.89999997615814208984375f) + (float2(0.699999988079071044921875f, 0.4000000059604644775390625f) * tm);
    float2 w2 = (wp * 2.099999904632568359375f) - (float2(0.5f, -0.800000011920928955078125f) * tm);
    float2 w3 = (wp * 4.69999980926513671875f) + (float2(-1.10000002384185791015625f, 0.60000002384185791015625f) * tm);
    return float2(((cos(w1.x + (w1.y * 0.60000002384185791015625f)) * 0.60000002384185791015625f) + (cos((w2.x * 1.2999999523162841796875f) - w2.y) * 0.3499999940395355224609375f)) + ((cos(w3.x + (w3.y * 0.4000000059604644775390625f)) * 0.20000000298023223876953125f) * nearF), ((cos(w1.y - (w1.x * 0.5f)) * 0.60000002384185791015625f) + (cos((w2.y * 1.10000002384185791015625f) + (w2.x * 0.699999988079071044921875f)) * 0.3499999940395355224609375f)) + ((cos(w3.y - (w3.x * 0.300000011920928955078125f)) * 0.20000000298023223876953125f) * nearF));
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
    float _1837;
    if (ax)
    {
        _1837 = u.y;
    }
    else
    {
        _1837 = u.x;
    }
    float w = _1837 * 100.0f;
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
    float _1906;
    if (max(o.x, o.y) < 0.0f)
    {
        _1906 = 1.0f;
    }
    else
    {
        _1906 = exp((-dist) * 0.300000011920928955078125f);
    }
    float inner = _1906;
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

float luminance(float3 c)
{
    return dot(c, float3(0.2125999927520751953125f, 0.715200006961822509765625f, 0.072200000286102294921875f));
}

float shadowTap(float2 uv, float ref)
{
    float3 _2577 = float3(uv, ref);
    return tAtlas.SampleCmp(cmp, _2577.xy, _2577.z);
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float pcf(float2 uv, float ref, float2 tileMin, float2 tileMax, uint mode, float radius, float texel, float2 pixel)
{
    if (mode == 1u)
    {
        float2 param = clamp(uv, tileMin, tileMax);
        float param_1 = ref;
        return shadowTap(param, param_1);
    }
    if (mode == 2u)
    {
        float s = 0.0f;
        for (int y = -1; y <= 1; y++)
        {
            for (int x = -1; x <= 1; x++)
            {
                float2 param_2 = clamp(uv + (((float2(float(x), float(y)) * texel) * radius) * 0.66670000553131103515625f), tileMin, tileMax);
                float param_3 = ref;
                s += shadowTap(param_2, param_3);
            }
        }
        return s / 9.0f;
    }
    float2 param_4 = pixel;
    float ang = (ign(param_4) * 2.0f) * 3.1415927410125732421875f;
    float2x2 rot = float2x2(float2(float2(cos(ang), sin(ang))), float2(float2(-sin(ang), cos(ang))));
    float s_1 = 0.0f;
    for (int i = 0; i < 16; i++)
    {
        float2 param_5 = clamp(uv + ((mul(_2735[i], rot) * texel) * radius), tileMin, tileMax);
        float param_6 = ref;
        s_1 += shadowTap(param_5, param_6);
    }
    return s_1 / 16.0f;
}

float viewShadow(ShadowViewGPU v, float3 P, float3 N, float normalBias, float2 pixel)
{
    float3 Pn = P + (N * (normalBias * v.params.x));
    float4 c = mul(float4(Pn, 1.0f), v.viewProj);
    float _2783 = c.w;
    float4 _2784 = c;
    float3 _2787 = _2784.xyz / _2783.xxx;
    c.x = _2787.x;
    c.y = _2787.y;
    c.z = _2787.z;
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    bool _2804 = any(bool2(uv.x < 0.0f.xx.x, uv.y < 0.0f.xx.y));
    bool _2811;
    if (!_2804)
    {
        _2811 = any(bool2(uv.x > 1.0f.xx.x, uv.y > 1.0f.xx.y));
    }
    else
    {
        _2811 = _2804;
    }
    bool _2818;
    if (!_2811)
    {
        _2818 = c.z > 1.0f;
    }
    else
    {
        _2818 = _2811;
    }
    bool _2825;
    if (!_2818)
    {
        _2825 = c.z < 0.0f;
    }
    else
    {
        _2825 = _2818;
    }
    if (_2825)
    {
        return 1.0f;
    }
    float texel = _2435_f.shadowParams.x;
    float2 auv = v.atlasRect.xy + (uv * v.atlasRect.zw);
    float2 tileMin = v.atlasRect.xy + texel.xx;
    float2 tileMax = (v.atlasRect.xy + v.atlasRect.zw) - texel.xx;
    float2 param = auv;
    float param_1 = c.z;
    float2 param_2 = tileMin;
    float2 param_3 = tileMax;
    uint param_4 = _2435_f.counts.z;
    float param_5 = _2435_f.shadowParams.y;
    float param_6 = texel;
    float2 param_7 = pixel;
    return pcf(param, param_1, param_2, param_3, param_4, param_5, param_6, param_7);
}

uint cubeFace(float3 d)
{
    float3 a = abs(d);
    bool _387 = a.x >= a.y;
    bool _396;
    if (_387)
    {
        _396 = a.x >= a.z;
    }
    else
    {
        _396 = _387;
    }
    if (_396)
    {
        return (d.x >= 0.0f) ? 0u : 1u;
    }
    if (a.y >= a.z)
    {
        return (d.y >= 0.0f) ? 2u : 3u;
    }
    return (d.z >= 0.0f) ? 4u : 5u;
}

float lightShadow(LightGPU L, float3 P, float3 N, float viewDepth, float2 pixel)
{
    int first = int(L.color.w);
    uint count = uint(L.shadow.z);
    bool _2898 = (first < 0) || (count == 0u);
    bool _2905;
    if (!_2898)
    {
        _2905 = _2435_f.counts.z == 0u;
    }
    else
    {
        _2905 = _2898;
    }
    if (_2905)
    {
        return 1.0f;
    }
    uint type = uint(L.directionType.w);
    float s;
    if (type == 0u)
    {
        if (viewDepth > _2435_f.shadowParams.w)
        {
            return 1.0f;
        }
        uint ci = count - 1u;
        for (uint i = 0u; i < count; i++)
        {
            if (viewDepth < _2435_f.cascadeSplits[i])
            {
                ci = i;
                break;
            }
        }
        ShadowViewGPU _2960;
        _2960.viewProj = asfloat(uint4x4(_2952.Load4((uint(first) + ci) * 96 + 0), _2952.Load4((uint(first) + ci) * 96 + 16), _2952.Load4((uint(first) + ci) * 96 + 32), _2952.Load4((uint(first) + ci) * 96 + 48)));
        _2960.atlasRect = asfloat(_2952.Load4((uint(first) + ci) * 96 + 64));
        _2960.params = asfloat(_2952.Load4((uint(first) + ci) * 96 + 80));
        ShadowViewGPU param;
        param.viewProj = _2960.viewProj;
        param.atlasRect = _2960.atlasRect;
        param.params = _2960.params;
        float3 param_1 = P;
        float3 param_2 = N;
        float param_3 = L.shadow.x;
        float2 param_4 = pixel;
        s = viewShadow(param, param_1, param_2, param_3, param_4);
        float end = _2435_f.cascadeSplits[ci];
        float _2984;
        if (ci > 0u)
        {
            _2984 = _2435_f.cascadeSplits[ci - 1u];
        }
        else
        {
            _2984 = 0.0f;
        }
        float start = _2984;
        float band = (end - start) * _2435_f.shadowParams.z;
        float param_5 = (viewDepth - (end - band)) / max(band, 0.001000000047497451305389404296875f);
        float t = saturate(param_5);
        if (t > 0.0f)
        {
            float _3020;
            if ((ci + 1u) < count)
            {
                ShadowViewGPU _3030;
                _3030.viewProj = asfloat(uint4x4(_2952.Load4(((uint(first) + ci) + 1u) * 96 + 0), _2952.Load4(((uint(first) + ci) + 1u) * 96 + 16), _2952.Load4(((uint(first) + ci) + 1u) * 96 + 32), _2952.Load4(((uint(first) + ci) + 1u) * 96 + 48)));
                _3030.atlasRect = asfloat(_2952.Load4(((uint(first) + ci) + 1u) * 96 + 64));
                _3030.params = asfloat(_2952.Load4(((uint(first) + ci) + 1u) * 96 + 80));
                ShadowViewGPU param_6;
                param_6.viewProj = _3030.viewProj;
                param_6.atlasRect = _3030.atlasRect;
                param_6.params = _3030.params;
                float3 param_7 = P;
                float3 param_8 = N;
                float param_9 = L.shadow.x;
                float2 param_10 = pixel;
                _3020 = viewShadow(param_6, param_7, param_8, param_9, param_10);
            }
            else
            {
                _3020 = 1.0f;
            }
            s = lerp(s, _3020, t);
        }
    }
    else
    {
        if (type == 2u)
        {
            ShadowViewGPU _3059;
            _3059.viewProj = asfloat(uint4x4(_2952.Load4(first * 96 + 0), _2952.Load4(first * 96 + 16), _2952.Load4(first * 96 + 32), _2952.Load4(first * 96 + 48)));
            _3059.atlasRect = asfloat(_2952.Load4(first * 96 + 64));
            _3059.params = asfloat(_2952.Load4(first * 96 + 80));
            ShadowViewGPU param_11;
            param_11.viewProj = _3059.viewProj;
            param_11.atlasRect = _3059.atlasRect;
            param_11.params = _3059.params;
            float3 param_12 = P;
            float3 param_13 = N;
            float param_14 = L.shadow.x;
            float2 param_15 = pixel;
            s = viewShadow(param_11, param_12, param_13, param_14, param_15);
        }
        else
        {
            float3 param_16 = P - L.positionRange.xyz;
            ShadowViewGPU _3089;
            _3089.viewProj = asfloat(uint4x4(_2952.Load4((uint(first) + cubeFace(param_16)) * 96 + 0), _2952.Load4((uint(first) + cubeFace(param_16)) * 96 + 16), _2952.Load4((uint(first) + cubeFace(param_16)) * 96 + 32), _2952.Load4((uint(first) + cubeFace(param_16)) * 96 + 48)));
            _3089.atlasRect = asfloat(_2952.Load4((uint(first) + cubeFace(param_16)) * 96 + 64));
            _3089.params = asfloat(_2952.Load4((uint(first) + cubeFace(param_16)) * 96 + 80));
            ShadowViewGPU param_17;
            param_17.viewProj = _3089.viewProj;
            param_17.atlasRect = _3089.atlasRect;
            param_17.params = _3089.params;
            float3 param_18 = P;
            float3 param_19 = N;
            float param_20 = L.shadow.x;
            float2 param_21 = pixel;
            s = viewShadow(param_17, param_18, param_19, param_20, param_21);
        }
    }
    return lerp(1.0f, s, L.spot.w);
}

float3 F_Schlick(float3 f0, float VoH)
{
    float p = pow(1.0f - VoH, 5.0f);
    return f0 + ((1.0f.xxx - f0) * p);
}

float D_GGX(float NoH, float a)
{
    float a2 = a * a;
    float d = (((NoH * a2) - NoH) * NoH) + 1.0f;
    return a2 / ((3.1415927410125732421875f * d) * d);
}

float V_SmithGGXCorrelated(float NoV, float NoL, float a)
{
    float a2 = a * a;
    float gv = NoL * sqrt(((NoV * NoV) * (1.0f - a2)) + a2);
    float gl = NoV * sqrt(((NoL * NoL) * (1.0f - a2)) + a2);
    return 0.5f / max(gv + gl, 9.9999997473787516355514526367188e-06f);
}

void addLight(float3 L, float3 radiance, float3 N, float3 V, float NoV, float a, float3 f0, float3 diffuseColor, inout float3 dif, inout float3 spe)
{
    float param = dot(N, L);
    float NoL = saturate(param);
    if (NoL <= 0.0f)
    {
        return;
    }
    float3 H = normalize(V + L);
    float param_1 = dot(N, H);
    float NoH = saturate(param_1);
    float param_2 = dot(V, H);
    float VoH = saturate(param_2);
    dif += (diffuseColor * ((radiance * NoL) / 3.1415927410125732421875f.xxx));
    float3 param_3 = f0;
    float param_4 = VoH;
    float param_5 = NoH;
    float param_6 = a;
    float param_7 = NoV;
    float param_8 = NoL;
    float param_9 = a;
    spe += (((F_Schlick(param_3, param_4) * (D_GGX(param_5, param_6) * V_SmithGGXCorrelated(param_7, param_8, param_9))) * radiance) * NoL);
}

float distanceAttenuation(float d, float range)
{
    if (d >= range)
    {
        return 0.0f;
    }
    float x = d / range;
    float param = 1.0f - (((x * x) * x) * x);
    float w = saturate(param);
    return (w * w) / ((d * d) + 1.0f);
}

float spotAttenuation(float cosAngle, float cosOuter, float invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate(param);
    return t * t;
}

float3 boxProject(float3 P, float3 R, ProbeGPU p)
{
    if (p.boxMax.w < 0.5f)
    {
        return R;
    }
    float3 inv = 1.0f.xxx / R;
    float3 a = (p.boxMax.xyz - P) * inv;
    float3 b = (p.boxMin.xyz - P) * inv;
    float t = min(min(max(a.x, b.x), max(a.y, b.y)), max(a.z, b.z));
    return (P + (R * max(t, 0.0f))) - p.position.xyz;
}

float2 saturate(float2 x)
{
    return clamp(x, 0.0f.xx, 1.0f.xx);
}

Shaded shadeSurface(bool frontFacing)
{
    InstanceGPU _3360;
    _3360.model = asfloat(uint4x4(_3354.Load4(vInstance * 160 + 0), _3354.Load4(vInstance * 160 + 16), _3354.Load4(vInstance * 160 + 32), _3354.Load4(vInstance * 160 + 48)));
    _3360.normalMat = asfloat(uint4x4(_3354.Load4(vInstance * 160 + 64), _3354.Load4(vInstance * 160 + 80), _3354.Load4(vInstance * 160 + 96), _3354.Load4(vInstance * 160 + 112)));
    _3360.meta = _3354.Load4(vInstance * 160 + 128);
    _3360.lights = _3354.Load4(vInstance * 160 + 144);
    InstanceGPU I;
    I.model = _3360.model;
    I.normalMat = _3360.normalMat;
    I.meta = _3360.meta;
    I.lights = _3360.lights;
    MaterialParams _3382;
    _3382.baseColor = asfloat(_3377.Load4(I.meta.x * 96 + 0));
    _3382.emissive = asfloat(_3377.Load4(I.meta.x * 96 + 16));
    _3382.mrsn = asfloat(_3377.Load4(I.meta.x * 96 + 32));
    _3382.aoClip = asfloat(_3377.Load4(I.meta.x * 96 + 48));
    _3382.uvTransform = asfloat(_3377.Load4(I.meta.x * 96 + 64));
    _3382.flags = _3377.Load4(I.meta.x * 96 + 80);
    MaterialParams m;
    m.baseColor = _3382.baseColor;
    m.emissive = _3382.emissive;
    m.mrsn = _3382.mrsn;
    m.aoClip = _3382.aoClip;
    m.uvTransform = _3382.uvTransform;
    m.flags = _3382.flags;
    uint flags = m.flags.x;
    uint uvSets = m.flags.y;
    float2 _3426[2] = { (vUV * m.uvTransform.xy) + m.uvTransform.zw, (vUV1 * m.uvTransform.xy) + m.uvTransform.zw };
    float2 uvT[2] = _3426;
    float4 base;
    if ((flags & 512u) != 0u)
    {
        float4 wgt = tBase.Sample(clampSmp, vUV);
        wgt /= max(((wgt.x + wgt.y) + wgt.z) + wgt.w, 9.9999997473787516355514526367188e-05f).xxxx;
        float2 tuv = vWorldPos.xz * m.uvTransform.xy;
        base = float4((((tNormal.Sample(smp, tuv).xyz * wgt.x) + (tMetal.Sample(smp, tuv).xyz * wgt.y)) + (tRough.Sample(smp, tuv).xyz * wgt.z)) + (tAO.Sample(smp, tuv).xyz * wgt.w), 1.0f) * m.baseColor;
    }
    else
    {
        base = tBase.Sample(smp, uvT[(uvSets >> 0u) & 1u]) * m.baseColor;
    }
    float3 emissive = (tEmissive.Sample(smp, uvT[(uvSets >> 5u) & 1u]).xyz * m.emissive.xyz) * m.emissive.w;
    Shaded s;
    s.alpha = base.w;
    s.roughness = 1.0f;
    s.reflectivity = 0.0f;
    float3 N = normalize(vNormal);
    if (!frontFacing)
    {
        N = -N;
    }
    s.N = N;
    if ((flags & 4u) != 0u)
    {
        float3 _3577;
        if (vUV1.y > 0.0f)
        {
            float3 param = base.xyz;
            float3 param_1 = vTangent.xyz;
            float2 param_2 = vUV1;
            float param_3 = m.mrsn.y;
            float3 param_4 = vWorldPos;
            float3 param_5 = normalize(_2435_f.cameraPos.xyz - vWorldPos);
            float3 param_6 = lerp(_2435_f.groundColor.xyz, _2435_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2435_f.skyZenith.w;
            float3 _3614 = nxInterior(param, param_1, param_2, param_3, param_4, param_5, param_6);
            _3577 = _3614;
        }
        else
        {
            _3577 = base.xyz;
        }
        s.diffuse = _3577;
        s.specular = emissive;
        return s;
    }
    if ((flags & 1024u) != 0u)
    {
        float3 T = normalize(vTangent.xyz);
        float3 W = N;
        float2 param_7 = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 param_8 = W;
        float3 param_9 = T;
        float3 param_10 = normalize(_2435_f.cameraPos.xyz - vWorldPos);
        float param_11 = m.emissive.w;
        float3 param_12 = lerp(_2435_f.groundColor.xyz, _2435_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2435_f.skyZenith.w;
        float3 param_13 = m.baseColor.xyz;
        float2 param_14;
        float3 _3678 = nxRoom(tBase, smp, param_7, param_8, param_9, param_10, param_11, param_12, param_13, param_14);
        float2 tilt = param_14;
        emissive = _3678;
        base.x = 0.0f;
        base.y = 0.0f;
        base.z = 0.0f;
        N = normalize((W + (T * tilt.x)) + float3(0.0f, tilt.y, 0.0f));
    }
    if ((flags & 2048u) != 0u)
    {
        float2 fuv = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 toE = _2435_f.cameraPos.xyz - vWorldPos;
        float dist = length(toE);
        float3 V = toE / dist.xxx;
        float param_15 = m.emissive.w;
        float night = saturate(param_15);
        float y0 = max(vWorldPos.y - 5.0f, 0.0f);
        float3 T_1 = normalize(vTangent.xyz);
        float3 sky0 = lerp(_2435_f.groundColor.xyz, _2435_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2435_f.skyZenith.w;
        float2 param_16 = floor(asfloat(_3354.Load4(vInstance * 160 + 48)).xz * 0.100000001490116119384765625f);
        float seed = ch1(param_16);
        float2 param_17 = fuv;
        float3 param_18 = vWorldPos;
        float3 param_19 = N;
        float3 param_20 = T_1;
        float3 param_21 = V;
        float param_22 = seed;
        float param_23 = m.mrsn.x;
        float param_24 = m.mrsn.z;
        float param_25 = night;
        float3 param_26 = sky0;
        Facade w = cityFacade(tEmissive, smp, param_17, param_18, param_19, param_20, param_21, param_22, param_23, param_24, param_25, param_26);
        float glint = 0.0f;
        float3 li = lerp(_2435_f.groundColor.xyz, _2435_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2435_f.skyZenith.w;
        float3 R = reflect(-V, w.N);
        for (uint i = 0u; i < min(_2435_f.counts.x, 2u); i++)
        {
            float param_27 = -dot(N, asfloat(_3826.Load4(i * 80 + 16)).xyz);
            li += (asfloat(_3826.Load4(i * 80 + 32)).xyz * (saturate(param_27) * 0.3183098733425140380859375f));
        }
        float param_28 = dot(N, V);
        float NoV = saturate(param_28);
        float fr = 1.0f - NoV;
        fr = (((fr * fr) * fr) * fr) * fr;
        float F = w.f0 + ((1.0f - w.f0) * fr);
        float param_29 = R.y;
        float3 skyR = lerp(_2435_f.skyHorizon.xyz, _2435_f.skyZenith.xyz, saturate(param_29).xxx) * _2435_f.skyZenith.w;
        float param_30 = dot(R, _2435_f.sunDir.xyz);
        float sg = saturate(param_30);
        sg *= sg;
        sg *= sg;
        sg *= sg;
        skyR += (_2435_f.sunColor.xyz * ((0.0500000007450580596923828125f * sg) + (0.550000011920928955078125f * pow(sg, 40.0f))));
        float3 _3924;
        if (dist < 420.0f)
        {
            float3 param_31 = vWorldPos;
            float3 param_32 = R;
            float param_33 = night;
            float3 param_34 = skyR;
            float3 param_35 = sky0;
            float param_36 = smoothstep(30.0f, 200.0f, dist);
            _3924 = cityMirror(param_31, param_32, param_33, param_34, param_35, param_36);
        }
        else
        {
            float param_37 = 1.0f - (R.y * 2.0f);
            _3924 = lerp(skyR, sky0 * 0.4000000059604644775390625f, (0.449999988079071044921875f * saturate(param_37)).xxx);
        }
        float3 mirror = _3924;
        float2 param_38 = float2(seed * 31.0f, 4.0f);
        float param_39 = ch1(param_38);
        float3 tube = cityNeon(param_39);
        float3 param_40 = R;
        float3 wall = (base.xyz * (li + (tube * ((night * 0.4199999868869781494140625f) * exp((-y0) * 0.085000000894069671630859375f))))) + ((nxSky(param_40) * (0.039999999105930328369140625f + (0.5f * fr))) * 0.3499999940395355224609375f);
        float strip = tEmissive.Sample(smp, fuv).z;
        float3 col = lerp(wall, (w.color * (1.0f - F)) + ((mirror * F) * lerp(float3(0.800000011920928955078125f, 0.930000007152557373046875f, 1.0f), 1.0f.xxx, fr.xxx)), w.glass.xxx) + ((tube * strip) * lerp(0.0599999986588954925537109375f, 0.85000002384185791015625f, night));
        s.diffuse = col;
        s.specular = 0.0f.xxx;
        s.roughness = lerp(0.800000011920928955078125f, 0.100000001490116119384765625f, w.glass);
        return s;
    }
    float metallic;
    float roughness;
    float ao;
    if ((flags & 512u) != 0u)
    {
        metallic = 1.0f;
        roughness = 1.0f;
        ao = 1.0f;
    }
    else
    {
        if ((flags & 1u) != 0u)
        {
            float3 orm = tMetal.Sample(smp, uvT[(uvSets >> 2u) & 1u]).xyz;
            ao = orm.x;
            roughness = orm.y;
            metallic = orm.z;
        }
        else
        {
            if ((flags & 128u) != 0u)
            {
                float2 mr = tMetal.Sample(smp, uvT[(uvSets >> 2u) & 1u]).yz;
                roughness = mr.x;
                metallic = mr.y;
                ao = tAO.Sample(smp, uvT[(uvSets >> 4u) & 1u]).x;
            }
            else
            {
                metallic = tMetal.Sample(smp, uvT[(uvSets >> 2u) & 1u]).x;
                roughness = tRough.Sample(smp, uvT[(uvSets >> 3u) & 1u]).x;
                ao = tAO.Sample(smp, uvT[(uvSets >> 4u) & 1u]).x;
            }
        }
    }
    float param_41 = metallic * m.mrsn.x;
    metallic = saturate(param_41);
    roughness = clamp(roughness * m.mrsn.y, 0.04500000178813934326171875f, 1.0f);
    ao = lerp(1.0f, ao, m.aoClip.x);
    if (_2435_f.aoParams.x > 0.5f)
    {
        ao *= tSSAO.Sample(clampSmp, gl_FragCoord.xy * _2435_f.renderParams.xy).x;
    }
    if ((flags & 256u) != 0u)
    {
        float tm = _2435_f.cameraParams.y;
        float2 wp = vWorldPos.xz;
        float camDist = length(vWorldPos - _2435_f.cameraPos.xyz);
        float param_42 = (camDist - 8.0f) / 80.0f;
        float nearF = 1.0f - saturate(param_42);
        float2 flow = vTangent.xz;
        float2 rip;
        if (dot(flow, flow) > 9.9999997473787516355514526367188e-05f)
        {
            float p0 = frac(tm * 0.25f);
            float p1 = frac((tm * 0.25f) + 0.5f);
            float k = abs((2.0f * p0) - 1.0f);
            float2 param_43 = wp - (flow * (p0 * 4.0f));
            float param_44 = tm;
            float param_45 = nearF;
            float2 param_46 = wp - (flow * (p1 * 4.0f));
            float param_47 = tm;
            float param_48 = nearF;
            rip = lerp(nxWaterRipple(param_43, param_44, param_45), nxWaterRipple(param_46, param_47, param_48), k.xx);
        }
        else
        {
            float2 param_49 = wp;
            float param_50 = tm;
            float param_51 = nearF;
            rip = nxWaterRipple(param_49, param_50, param_51);
        }
        float2 push = 0.0f.xx;
        for (uint ri = 0u; ri < 8u; ri++)
        {
            float4 rp = _2435_f.waterRipples[ri];
            if (rp.w <= 0.001000000047497451305389404296875f)
            {
                continue;
            }
            float2 dv = vWorldPos.xz - rp.xy;
            float r = length(dv);
            float d = r - (rp.z * 2.400000095367431640625f);
            if (abs(d) > 3.0f)
            {
                continue;
            }
            float env = exp(((-d) * d) * 1.2999999523162841796875f);
            float amp = (rp.w * exp((-rp.z) * 0.800000011920928955078125f)) / (1.0f + (r * 0.5f));
            push += ((dv / (r + 0.001000000047497451305389404296875f).xx) * ((env * ((7.0f * cos(d * 7.0f)) - ((2.599999904632568359375f * d) * sin(d * 7.0f)))) * amp));
        }
        N = normalize((N + (float3(rip.x, 0.0f, rip.y) * (0.02500000037252902984619140625f + (0.054999999701976776123046875f * nearF)))) + (float3(push.x, 0.0f, push.y) * 0.0500000007450580596923828125f));
        roughness = clamp(roughness, lerp(0.039999999105930328369140625f, 0.100000001490116119384765625f, nearF), 0.5f);
    }
    if ((flags & 8u) != 0u)
    {
        float3 nt = (tNormal.Sample(smp, uvT[(uvSets >> 1u) & 1u]).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _4397 = nt;
        float2 _4399 = _4397.xy * m.mrsn.w;
        nt.x = _4399.x;
        nt.y = _4399.y;
        float3 T_2 = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        float3 B = cross(N, T_2) * vTangent.w;
        N = normalize(((T_2 * nt.x) + (B * nt.y)) + (N * nt.z));
    }
    float cnight = 0.0f;
    float wet = 0.0f;
    float soaked = _2435_f.renderParams.z;
    float rain = _2435_f.renderParams.w;
    float2 rings = 0.0f.xx;
    float3 bounce = 0.0f.xxx;
    bool street = (flags & 4096u) != 0u;
    if (street)
    {
        float param_52 = (m.emissive.w - 0.60000002384185791015625f) * 2.5f;
        cnight = saturate(param_52);
        float dist_1 = length(_2435_f.cameraPos.xyz - vWorldPos);
        bool _4472 = dist_1 < 220.0f;
        bool _4478;
        if (_4472)
        {
            _4478 = vWorldPos.y < 9.0f;
        }
        else
        {
            _4478 = _4472;
        }
        bool _4485;
        if (_4478)
        {
            _4485 = vWorldPos.y > (-1.0f);
        }
        else
        {
            _4485 = _4478;
        }
        float4 _4486;
        if (_4485)
        {
            float3 param_53 = vWorldPos;
            float param_54 = cnight;
            _4486 = cityFoot(param_53, param_54);
        }
        else
        {
            _4486 = float4(0.0f, 0.0f, 0.0f, 1.0f);
        }
        float4 foot = _4486;
        if (vNormal.y > 0.699999988079071044921875f)
        {
            bounce = foot.xyz * 0.62000000476837158203125f;
            ao *= foot.w;
            float2 q = vWorldPos.xz;
            float2 param_55 = q * 0.12999999523162841796875f;
            float2 param_56 = (q * 0.4699999988079071044921875f) + 9.0f.xx;
            float2 param_57 = q * 1.89999997615814208984375f;
            float n = (cnoise(param_55) + (0.449999988079071044921875f * cnoise(param_56))) + (0.1599999964237213134765625f * cnoise(param_57));
            wet = (smoothstep(lerp(0.800000011920928955078125f, 0.5f, soaked), lerp(0.980000019073486328125f, 0.86000001430511474609375f, soaked), n) * max(lerp(0.550000011920928955078125f, 1.0f, cnight), soaked)) * (1.0f - smoothstep(160.0f, 260.0f, dist_1));
            N = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), (0.939999997615814208984375f * wet).xxx));
            float4 _4565 = base;
            float3 _4567 = _4565.xyz * (((1.0f - (0.449999988079071044921875f * wet)) - (0.119999997317790985107421875f * cnight)) * (1.0f - (0.300000011920928955078125f * soaked)));
            base.x = _4567.x;
            base.y = _4567.y;
            base.z = _4567.z;
            if ((rain > 0.0f) && (dist_1 < 30.0f))
            {
                float2 param_58 = q;
                float param_59 = _2435_f.cameraParams.y;
                float param_60 = 0.25f + (0.550000011920928955078125f * rain);
                rings = cityDrops(param_58, param_59, param_60) * ((0.3499999940395355224609375f + (0.64999997615814208984375f * wet)) * (1.0f - (dist_1 / 30.0f)));
                N = normalize(N + (float3(rings.x, 0.0f, rings.y) * 0.449999988079071044921875f));
            }
        }
        else
        {
            float2 param_61 = floor(vWorldPos.xz * 0.0199999995529651641845703125f) + 3.0f.xx;
            float param_62 = ch1(param_61);
            bounce = cityNeon(param_62) * ((cnight * 0.20000000298023223876953125f) * exp((-abs(vWorldPos.y - 5.0f)) * 0.2199999988079071044921875f));
        }
    }
    float2 suv0 = uvT[(uvSets >> 5u) & 1u];
    s.N = N;
    s.roughness = roughness;
    float3 P = vWorldPos;
    float3 V_1 = normalize(_2435_f.cameraPos.xyz - P);
    float NoV_1 = max(dot(N, V_1), 9.9999997473787516355514526367188e-05f);
    float a = roughness * roughness;
    float3 f0 = lerp((0.07999999821186065673828125f * m.mrsn.z).xxx, base.xyz, metallic.xxx);
    float3 diffuseColor = base.xyz * (1.0f - metallic);
    float2 dfg = tDFG.SampleLevel(clampSmp, float2(NoV_1, roughness), 0.0f).xy;
    float3 energyComp = 1.0f.xxx + (f0 * ((1.0f / max(dfg.x + dfg.y, 0.001000000047497451305389404296875f)) - 1.0f));
    float3 param_63 = (f0 * dfg.x) + dfg.y.xxx;
    float param_64 = luminance(param_63) * (1.0f - roughness);
    s.reflectivity = saturate(param_64);
    if ((flags & 256u) != 0u)
    {
        float fr_1 = pow(1.0f - NoV_1, 4.0f);
        float param_65 = lerp(s.alpha, 1.0f, fr_1);
        s.alpha = saturate(param_65);
        s.reflectivity = max(s.reflectivity, lerp(0.25f, 0.89999997615814208984375f, fr_1));
    }
    float3 dif = 0.0f.xxx;
    float3 spe = 0.0f.xxx;
    float2 pixel = gl_FragCoord.xy;
    LightGPU L;
    for (uint i_1 = 0u; i_1 < _2435_f.counts.x; i_1++)
    {
        LightGPU _4754;
        _4754.positionRange = asfloat(_3826.Load4(i_1 * 80 + 0));
        _4754.directionType = asfloat(_3826.Load4(i_1 * 80 + 16));
        _4754.color = asfloat(_3826.Load4(i_1 * 80 + 32));
        _4754.spot = asfloat(_3826.Load4(i_1 * 80 + 48));
        _4754.shadow = asfloat(_3826.Load4(i_1 * 80 + 64));
        L.positionRange = _4754.positionRange;
        L.directionType = _4754.directionType;
        L.color = _4754.color;
        L.spot = _4754.spot;
        L.shadow = _4754.shadow;
        LightGPU param_66 = L;
        float3 param_67 = P;
        float3 param_68 = N;
        float param_69 = vViewDepth;
        float2 param_70 = pixel;
        float sh = lightShadow(param_66, param_67, param_68, param_69, param_70);
        if (sh > 0.0f)
        {
            float3 Ls = -L.directionType.xyz;
            bool _4789 = _2435_f.sunDir.w > 0.0f;
            bool _4799;
            if (_4789)
            {
                _4799 = dot(Ls, _2435_f.sunDir.xyz) > 0.99989998340606689453125f;
            }
            else
            {
                _4799 = _4789;
            }
            if (_4799)
            {
                float sr = 0.0046999999321997165679931640625f * max(_2435_f.sunDir.w, 0.100000001490116119384765625f);
                float3 Rr = reflect(-V_1, N);
                float3 cr = (Rr * dot(Ls, Rr)) - Ls;
                float param_71 = sr / max(length(cr), 9.9999997473787516355514526367188e-06f);
                float3 Lc = normalize(Ls + (cr * saturate(param_71)));
                float param_72 = a + sr;
                float ap = saturate(param_72);
                float norm = (a / ap) * (a / ap);
                float3 sp = 0.0f.xxx;
                float3 d0 = 0.0f.xxx;
                float3 s1 = 0.0f.xxx;
                float3 param_73 = Ls;
                float3 param_74 = L.color.xyz * sh;
                float3 param_75 = N;
                float3 param_76 = V_1;
                float param_77 = NoV_1;
                float param_78 = a;
                float3 param_79 = f0;
                float3 param_80 = diffuseColor;
                float3 param_81 = dif;
                float3 param_82 = sp;
                addLight(param_73, param_74, param_75, param_76, param_77, param_78, param_79, param_80, param_81, param_82);
                dif = param_81;
                sp = param_82;
                float3 param_83 = Lc;
                float3 param_84 = L.color.xyz * sh;
                float3 param_85 = N;
                float3 param_86 = V_1;
                float param_87 = NoV_1;
                float param_88 = a;
                float3 param_89 = f0;
                float3 param_90 = diffuseColor;
                float3 param_91 = d0;
                float3 param_92 = s1;
                addLight(param_83, param_84, param_85, param_86, param_87, param_88, param_89, param_90, param_91, param_92);
                d0 = param_91;
                s1 = param_92;
                spe += (s1 * norm);
            }
            else
            {
                float3 param_93 = Ls;
                float3 param_94 = L.color.xyz * sh;
                float3 param_95 = N;
                float3 param_96 = V_1;
                float param_97 = NoV_1;
                float param_98 = a;
                float3 param_99 = f0;
                float3 param_100 = diffuseColor;
                float3 param_101 = dif;
                float3 param_102 = spe;
                addLight(param_93, param_94, param_95, param_96, param_97, param_98, param_99, param_100, param_101, param_102);
                dif = param_101;
                spe = param_102;
            }
        }
    }
    uint localCount = I.meta.z & 255u;
    LightGPU L_1;
    for (uint k_1 = 0u; k_1 < localCount; k_1++)
    {
        uint idx = (I.lights[k_1 >> uint(2)] >> ((k_1 & 3u) * 8u)) & 255u;
        LightGPU _4967;
        _4967.positionRange = asfloat(_3826.Load4(idx * 80 + 0));
        _4967.directionType = asfloat(_3826.Load4(idx * 80 + 16));
        _4967.color = asfloat(_3826.Load4(idx * 80 + 32));
        _4967.spot = asfloat(_3826.Load4(idx * 80 + 48));
        _4967.shadow = asfloat(_3826.Load4(idx * 80 + 64));
        L_1.positionRange = _4967.positionRange;
        L_1.directionType = _4967.directionType;
        L_1.color = _4967.color;
        L_1.spot = _4967.spot;
        L_1.shadow = _4967.shadow;
        float3 toL = L_1.positionRange.xyz - P;
        float d_1 = length(toL);
        float3 Ld = toL / max(d_1, 9.9999997473787516355514526367188e-05f).xxx;
        float param_103 = d_1;
        float param_104 = L_1.positionRange.w;
        float att = distanceAttenuation(param_103, param_104);
        if (uint(L_1.directionType.w) == 2u)
        {
            float param_105 = dot(-Ld, L_1.directionType.xyz);
            float param_106 = L_1.spot.x;
            float param_107 = L_1.spot.y;
            att *= spotAttenuation(param_105, param_106, param_107);
        }
        if (att <= 0.0f)
        {
            continue;
        }
        LightGPU param_108 = L_1;
        float3 param_109 = P;
        float3 param_110 = N;
        float param_111 = vViewDepth;
        float2 param_112 = pixel;
        float sh_1 = lightShadow(param_108, param_109, param_110, param_111, param_112);
        float3 param_113 = Ld;
        float3 param_114 = (L_1.color.xyz * att) * sh_1;
        float3 param_115 = N;
        float3 param_116 = V_1;
        float param_117 = NoV_1;
        float param_118 = a;
        float3 param_119 = f0;
        float3 param_120 = diffuseColor;
        float3 param_121 = dif;
        float3 param_122 = spe;
        addLight(param_113, param_114, param_115, param_116, param_117, param_118, param_119, param_120, param_121, param_122);
        dif = param_121;
        spe = param_122;
    }
    spe *= energyComp;
    float3 R_1 = reflect(-V_1, N);
    float probeMips = _2435_f.groundColor.w;
    float3 prefiltered;
    float3 irradiance;
    if (probeMips > 0.0f)
    {
        uint probe = (I.meta.z >> uint(8)) & 255u;
        float intensity = _2435_f.aoParams.z;
        if (probe != 255u)
        {
            ProbeGPU _5106;
            _5106.position = asfloat(_5102.Load4(probe * 48 + 0));
            _5106.boxMin = asfloat(_5102.Load4(probe * 48 + 16));
            _5106.boxMax = asfloat(_5102.Load4(probe * 48 + 32));
            ProbeGPU p;
            p.position = _5106.position;
            p.boxMin = _5106.boxMin;
            p.boxMax = _5106.boxMax;
            float mips = p.boxMin.w;
            float3 param_123 = P;
            float3 param_124 = R_1;
            ProbeGPU param_125 = p;
            prefiltered = tLocalProbe.SampleLevel(clampSmp, boxProject(param_123, param_124, param_125), roughness * (mips - 1.0f)).xyz * p.position.w;
            float3 param_126 = P;
            float3 param_127 = N;
            ProbeGPU param_128 = p;
            irradiance = tLocalProbe.SampleLevel(clampSmp, boxProject(param_126, param_127, param_128), mips - 1.0f).xyz * p.position.w;
        }
        else
        {
            prefiltered = tSkyProbe.SampleLevel(clampSmp, R_1, roughness * (probeMips - 1.0f)).xyz;
            irradiance = tSkyProbe.SampleLevel(clampSmp, N, probeMips - 1.0f).xyz;
        }
        prefiltered *= (intensity * _2435_f.skyZenith.w);
        irradiance *= (intensity * _2435_f.skyZenith.w);
    }
    else
    {
        irradiance = lerp(_2435_f.groundColor.xyz, _2435_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2435_f.skyZenith.w;
        float param_129 = R_1.y;
        float param_130 = 0.5f + (R_1.y * 2.0f);
        prefiltered = lerp(_2435_f.groundColor.xyz, lerp(_2435_f.skyHorizon.xyz, _2435_f.skyZenith.xyz, saturate(param_129).xxx), saturate(param_130).xxx) * _2435_f.skyZenith.w;
    }
    float param_131 = (pow(NoV_1 + ao, exp2(((-16.0f) * a) - 1.0f)) - 1.0f) + ao;
    float specAO = lerp(1.0f, saturate(param_131), _2435_f.aoParams.y);
    s.diffuse = dif + ((diffuseColor * irradiance) * ao);
    s.specular = (spe + (((prefiltered * ((f0 * dfg.x) + dfg.y.xxx)) * energyComp) * specAO)) + emissive;
    if (street)
    {
        bool ground = vNormal.y > 0.699999988079071044921875f;
        bool _5286 = !ground;
        bool _5292;
        if (_5286)
        {
            _5292 = m.emissive.x > 0.0f;
        }
        else
        {
            _5292 = _5286;
        }
        bool _5346;
        if (_5292)
        {
            bool _5298 = suv0.y < 0.3125f;
            bool _5318;
            if (!_5298)
            {
                bool _5305 = suv0.y < 0.625f;
                bool _5311;
                if (_5305)
                {
                    _5311 = suv0.x > 0.5f;
                }
                else
                {
                    _5311 = _5305;
                }
                bool _5317;
                if (_5311)
                {
                    _5317 = suv0.x < 0.75f;
                }
                else
                {
                    _5317 = _5311;
                }
                _5318 = _5317;
            }
            else
            {
                _5318 = _5298;
            }
            bool _5345;
            if (!_5318)
            {
                bool _5324 = suv0.y > 0.75f;
                bool _5331;
                if (_5324)
                {
                    _5331 = suv0.y < 0.875f;
                }
                else
                {
                    _5331 = _5324;
                }
                bool _5338;
                if (_5331)
                {
                    _5338 = suv0.x > 0.4375f;
                }
                else
                {
                    _5338 = _5331;
                }
                bool _5344;
                if (_5338)
                {
                    _5344 = suv0.x < 0.625f;
                }
                else
                {
                    _5344 = _5338;
                }
                _5345 = _5344;
            }
            else
            {
                _5345 = _5318;
            }
            _5346 = _5345;
        }
        else
        {
            _5346 = _5292;
        }
        bool pane = _5346;
        float _5349;
        if (ground)
        {
            _5349 = max(wet, max(0.300000011920928955078125f * cnight, 0.519999980926513671875f * soaked));
        }
        else
        {
            _5349 = 0.0f;
        }
        float film = _5349;
        s.diffuse += (diffuseColor * bounce);
        if (pane || (film > 0.0199999995529651641845703125f))
        {
            float3 _5376;
            if (ground)
            {
                _5376 = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), 0.75f.xxx) + (float3(rings.x, 0.0f, rings.y) * 0.100000001490116119384765625f));
            }
            else
            {
                _5376 = normalize(vNormal);
            }
            float3 M = _5376;
            float3 Q = reflect(-V_1, M);
            float _5400;
            if (ground)
            {
                _5400 = max(Q.y, 0.0199999995529651641845703125f);
            }
            else
            {
                _5400 = Q.y;
            }
            Q.y = _5400;
            float param_132 = dot(M, V_1);
            float c = 1.0f - saturate(param_132);
            float c2 = c * c;
            float F_1 = (ground ? 0.02999999932944774627685546875f : 0.04500000178813934326171875f) + (((0.949999988079071044921875f * c2) * c2) * c);
            float3 param_133 = Q;
            float _5452;
            if (ground)
            {
                _5452 = lerp(1.0f, 0.25f, wet);
            }
            else
            {
                _5452 = 0.0f;
            }
            float3 param_134 = P + (M * 0.0500000007450580596923828125f);
            float3 param_135 = Q;
            float param_136 = cnight;
            float3 param_137 = nxSky(param_133);
            float3 param_138 = lerp(_2435_f.groundColor.xyz, _2435_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2435_f.skyZenith.w;
            float param_139 = _5452;
            float3 seen = cityMirror(param_134, param_135, param_136, param_137, param_138, param_139);
            F_1 *= (ground ? film : 1.0f);
            s.diffuse *= (1.0f - F_1);
            s.specular = (s.specular * (1.0f - F_1)) + (seen * F_1);
        }
    }
    bool _5491 = (flags & 256u) == 0u;
    bool _5498;
    if (_5491)
    {
        _5498 = _2435_f.waterCaustics.x > 0.5f;
    }
    else
    {
        _5498 = _5491;
    }
    bool _5506;
    if (_5498)
    {
        _5506 = P.y < _2435_f.waterCaustics.y;
    }
    else
    {
        _5506 = _5498;
    }
    if (_5506)
    {
        float wd = _2435_f.waterCaustics.y - P.y;
        float tc = _2435_f.cameraParams.y * 0.60000002384185791015625f;
        float2 cp = P.xz * 0.699999988079071044921875f;
        float c1 = 0.5f + (0.5f * sin(((cp.x * 3.0f) + (sin((cp.y * 2.2999999523162841796875f) + tc) * 1.5f)) + tc));
        float c2_1 = 0.5f + (0.5f * sin(((cp.y * 3.400000095367431640625f) + (sin((cp.x * 2.099999904632568359375f) - tc) * 1.7000000476837158203125f)) - (tc * 1.2000000476837158203125f)));
        float param_140 = N.y;
        float param_141 = _2435_f.sunDir.y * 2.0f;
        float caus = ((((pow(c1 * c2_1, 3.0f) * 6.0f) * exp((-wd) * 0.300000011920928955078125f)) * smoothstep(0.0f, 0.25f, wd)) * saturate(param_140)) * saturate(param_141);
        s.diffuse += ((((diffuseColor * _2435_f.sunColor.xyz) * caus) * _2435_f.waterCaustics.z) * ao);
    }
    if ((flags & 256u) != 0u)
    {
        float2 suv = gl_FragCoord.xy * _2435_f.renderParams.xy;
        float2 dN = N.xz - normalize(vNormal).xz;
        float fr_2 = pow(1.0f - NoV_1, 4.0f);
        float F_2 = lerp(0.0199999995529651641845703125f, 0.85000002384185791015625f, fr_2);
        float3 refl = prefiltered;
        if (_2435_f.waterParams.x > 0.5f)
        {
            float2 param_142 = suv + (dN * 0.5f);
            float param_143 = _2435_f.waterParams.z;
            refl = lerp(refl, tPlanar.Sample(clampSmp, saturate(param_142)).xyz, saturate(param_143).xxx);
        }
        s.specular = (spe + (((refl * F_2) * energyComp) * specAO)) + emissive;
        if (_2435_f.waterParams.y > 0.5f)
        {
            float2 param_144 = suv + ((dN * _2435_f.waterParams.w) * 10.0f);
            float3 seen_1 = tRefract.Sample(clampSmp, saturate(param_144)).xyz;
            float param_145 = s.alpha;
            s.diffuse = lerp(seen_1, s.diffuse, saturate(param_145).xxx) * (1.0f - F_2);
            s.alpha = 1.0f;
        }
        float steep = 1.0f - normalize(vNormal).y;
        float2 fp = (vWorldPos.xz * 3.099999904632568359375f) + (float2(0.4000000059604644775390625f, 0.300000011920928955078125f) * _2435_f.cameraParams.y);
        float breakup = 0.550000011920928955078125f + ((0.449999988079071044921875f * sin(fp.x)) * sin((fp.y * 1.2999999523162841796875f) + (fp.x * 0.5f)));
        float param_146 = (length(vWorldPos - _2435_f.cameraPos.xyz) - 40.0f) / 120.0f;
        float foam = (smoothstep(0.2199999988079071044921875f, 0.449999988079071044921875f, steep) * breakup) * (1.0f - saturate(param_146));
        float3 param_147 = dif;
        float3 param_148 = irradiance;
        float param_149 = foam;
        s.diffuse = lerp(s.diffuse, (float3(0.920000016689300537109375f, 0.959999978542327880859375f, 1.0f) * (luminance(param_147) + luminance(param_148))) * 0.89999997615814208984375f, (saturate(param_149) * 0.800000011920928955078125f).xxx);
    }
    return s;
}

float3 applyFog(float3 color, float3 P, float alpha)
{
    float density = _2435_f.fogColor.w;
    if (density <= 0.0f)
    {
        return color;
    }
    float3 V = P - _2435_f.cameraPos.xyz;
    float dist = length(V);
    float d = max(0.0f, dist - _2435_f.fogParams.z);
    if (d <= 0.0f)
    {
        return color;
    }
    float k = max(_2435_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
    float h0 = _2435_f.cameraPos.y - _2435_f.fogParams.y;
    float h1 = P.y - _2435_f.fogParams.y;
    float dh = k * (h1 - h0);
    float _2496;
    if (abs(dh) > 9.9999997473787516355514526367188e-05f)
    {
        _2496 = (exp((-k) * h0) - exp((-k) * h1)) / dh;
    }
    else
    {
        _2496 = exp((-k) * h0);
    }
    float fh = _2496;
    float amount = min(1.0f - exp(((-density) * d) * max(fh, 0.0f)), _2435_f.fogParams.w);
    float param = dot(V / max(dist, 9.9999997473787516355514526367188e-05f).xxx, _2435_f.sunDir.xyz);
    float3 fogC = _2435_f.fogColor.xyz + ((_2435_f.sunColor.xyz * pow(saturate(param), 8.0f)) * 0.1500000059604644775390625f);
    return lerp(color, fogC * alpha, amount.xxx);
}

void frag_main()
{
    nxFadeDiscard();
    bool param = gl_FrontFacing;
    Shaded s = shadeSurface(param);
    if (s.alpha < asfloat(_3377.Load(_3354.Load(vInstance * 160 + 128) * 96 + 52)))
    {
        discard;
    }
    float3 param_1 = s.diffuse + s.specular;
    float3 param_2 = vWorldPos;
    float param_3 = 1.0f;
    outColor = float4(applyFog(param_1, param_2, param_3), 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_FragCoord = stage_input.gl_FragCoord;
    gl_FragCoord.w = 1.0 / gl_FragCoord.w;
    gl_FrontFacing = stage_input.gl_FrontFacing;
    vInstance = stage_input.vInstance;
    vUV = stage_input.vUV;
    vUV1 = stage_input.vUV1;
    vWorldPos = stage_input.vWorldPos;
    vNormal = stage_input.vNormal;
    vTangent = stage_input.vTangent;
    vViewDepth = stage_input.vViewDepth;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
