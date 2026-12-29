// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene.frag NX_MASKED NX_GB. Do not edit.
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

static const float2 _2788[16] = { float2(-0.94201624393463134765625f, -0.39906215667724609375f), float2(0.94558608531951904296875f, -0.768907248973846435546875f), float2(-0.094184100627899169921875f, -0.929388701915740966796875f), float2(0.34495937824249267578125f, 0.29387760162353515625f), float2(-0.91588580608367919921875f, 0.4577143192291259765625f), float2(-0.8154423236846923828125f, -0.87912464141845703125f), float2(-0.38277542591094970703125f, 0.2767684459686279296875f), float2(0.9748439788818359375f, 0.7564837932586669921875f), float2(0.4432332515716552734375f, -0.9751155376434326171875f), float2(0.5374298095703125f, -0.473734200000762939453125f), float2(-0.2649691104888916015625f, -0.418930232524871826171875f), float2(0.79197514057159423828125f, 0.19090187549591064453125f), float2(-0.24188840389251708984375f, 0.997065067291259765625f), float2(-0.8140995502471923828125f, 0.91437590122222900390625f), float2(0.1998412609100341796875f, 0.786413669586181640625f), float2(0.14383161067962646484375f, -0.141007900238037109375f) };

cbuffer NxFrameBlock : register(b1, space1)
{
    FrameUniforms _2488_f : packoffset(c0);
};

ByteAddressBuffer _3005 : register(t6, space1);
ByteAddressBuffer _3448 : register(t2, space1);
ByteAddressBuffer _3471 : register(t3, space1);
ByteAddressBuffer _4030 : register(t5, space1);
ByteAddressBuffer _5366 : register(t4, space1);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
SamplerState smp : register(s0, space3);
Texture2D<float4> tBase : register(t0, space2);
SamplerState clampSmp : register(s1, space3);
Texture2D<float4> tNormal : register(t1, space2);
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
static float4 outGBuffer;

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
    float4 outGBuffer : SV_Target1;
};

void nxFadeDiscard()
{
    uint fw = _3448.Load(vInstance * 160 + 140);
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125f;
        float n = frac(52.98291778564453125f * frac(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
        bool _6263;
        if ((fw & 8u) != 0u)
        {
            _6263 = n < t;
        }
        else
        {
            _6263 = n >= t;
        }
        if (_6263)
        {
            discard;
        }
    }
}

float ch1(float2 p)
{
    float3 q = frac(p.xyx * 0.103100001811981201171875f);
    q += dot(q, q.yzx + 33.3300018310546875f.xxx).xxx;
    return frac((q.x + q.y) * q.z);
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

float3 nxGround(Texture2D<float4> t, float2 uv, float k)
{
    float2 r = (float2((uv.x * 0.8090000152587890625f) - (uv.y * 0.587999999523162841796875f), (uv.x * 0.587999999523162841796875f) + (uv.y * 0.8090000152587890625f)) * 0.430000007152557373046875f) + 0.37000000476837158203125f.xx;
    return lerp(t.Sample(smp, uv).xyz, t.Sample(smp, r).xyz, k.xxx);
}

float luminance(float3 c)
{
    return dot(c, float3(0.2125999927520751953125f, 0.715200006961822509765625f, 0.072200000286102294921875f));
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
    float _720 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0f;
    float _724 = roomHash(param_2, param_3);
    tilt = (float2(_720, _724) - 0.5f.xx) * 0.02199999988079071044921875f;
    float2 param_4 = key;
    float param_5 = 3.0f;
    float _735 = roomHash(param_4, param_5);
    float r1 = _735;
    float2 param_6 = key;
    float param_7 = 4.0f;
    float _740 = roomHash(param_6, param_7);
    float r2 = _740;
    float2 param_8 = key;
    float param_9 = 5.0f;
    float _745 = roomHash(param_8, param_9);
    float r3 = _745;
    float2 param_10 = key;
    float param_11 = 6.0f;
    float _751 = roomHash(param_10, param_11);
    float r4 = _751;
    float3 d = float3((-dot(V, T)) / 3.0f, V.y / 3.400000095367431640625f, max(dot(V, N), 0.02999999932944774627685546875f) / 4.5f);
    if (r3 > 0.5f)
    {
        p.x = 1.0f - p.x;
        d.x = -d.x;
    }
    float3 _781 = d;
    float3 _784 = d;
    float2 _786 = abs(_784.xy);
    bool2 _787 = bool2(_786.x < 9.9999997473787516355514526367188e-06f.xx.x, _786.y < 9.9999997473787516355514526367188e-06f.xx.y);
    float2 _788 = float2(_787.x ? 9.9999997473787516355514526367188e-06f.xx.x : _781.xy.x, _787.y ? 9.9999997473787516355514526367188e-06f.xx.y : _781.xy.y);
    d.x = _788.x;
    d.y = _788.y;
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

float2 ch2(float2 p)
{
    float3 q = frac(p.xyx * float3(0.103100001811981201171875f, 0.10300000011920928955078125f, 0.097300000488758087158203125f));
    q += dot(q, q.yzx + 33.3300018310546875f.xxx).xxx;
    return frac((q.xx + q.yz) * q.zy);
}

float3 cityNeon(float h)
{
    float3 _1097;
    if (h < 0.3400000035762786865234375f)
    {
        _1097 = float3(0.07999999821186065673828125f, 0.800000011920928955078125f, 1.0f);
    }
    else
    {
        float3 _1106;
        if (h < 0.680000007152557373046875f)
        {
            _1106 = float3(1.0f, 0.070000000298023223876953125f, 0.4799999892711639404296875f);
        }
        else
        {
            bool3 _1119 = (h < 0.85000002384185791015625f).xxx;
            _1106 = float3(_1119.x ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).x : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).x, _1119.y ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).y : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).y, _1119.z ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).z : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).z);
        }
        _1097 = _1106;
    }
    return _1097;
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
    float3 _2142;
    if (flat_)
    {
        _2142 = lerp(float3(1.0f, 0.550000011920928955078125f, 0.2199999988079071044921875f), float3(1.0f, 0.7599999904632568359375f, 0.4600000083446502685546875f), hp.x.xxx);
    }
    else
    {
        _2142 = lerp(float3(0.4199999868869781494140625f, 0.800000011920928955078125f, 1.0f), float3(0.86000001430511474609375f, 0.949999988079071044921875f, 1.0f), hp.x.xxx);
    }
    float3 col = _2142;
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
        float3 _2219 = d;
        float3 _2221 = d;
        float2 _2223 = abs(_2221.xy);
        bool2 _2224 = bool2(_2223.x < 9.9999997473787516355514526367188e-06f.xx.x, _2223.y < 9.9999997473787516355514526367188e-06f.xx.y);
        float2 _2225 = float2(_2224.x ? 9.9999997473787516355514526367188e-06f.xx.x : _2219.xy.x, _2224.y ? 9.9999997473787516355514526367188e-06f.xx.y : _2219.xy.y);
        d.x = _2225.x;
        d.y = _2225.y;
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
    bool _1174 = b.x < 0.0f;
    bool _1181;
    if (!_1174)
    {
        _1181 = b.y < 0.0f;
    }
    else
    {
        _1181 = _1174;
    }
    bool _1189;
    if (!_1181)
    {
        _1189 = b.x > 18.0f;
    }
    else
    {
        _1189 = _1181;
    }
    bool _1197;
    if (!_1189)
    {
        _1197 = b.y > 13.0f;
    }
    else
    {
        _1197 = _1189;
    }
    bool _1226;
    if (!_1197)
    {
        bool _1204 = b.x > 8.5f;
        bool _1211;
        if (_1204)
        {
            _1211 = b.x < 13.5f;
        }
        else
        {
            _1211 = _1204;
        }
        bool _1218;
        if (_1211)
        {
            _1218 = b.y > 6.5f;
        }
        else
        {
            _1218 = _1211;
        }
        bool _1225;
        if (_1218)
        {
            _1225 = b.y < 10.5f;
        }
        else
        {
            _1225 = _1218;
        }
        _1226 = _1225;
    }
    else
    {
        _1226 = _1197;
    }
    if (_1226)
    {
        return 0.0f;
    }
    float2 c = b - float2(6.30000019073486328125f, 6.650000095367431640625f);
    float e = length(float2(c.x / 1.35000002384185791015625f, c.y));
    float2 param = b + 7.0f.xx;
    float h = ch1(param);
    float _1254;
    if (e < 3.2999999523162841796875f)
    {
        _1254 = 210.0f;
    }
    else
    {
        _1254 = (e < 5.19999980926513671875f) ? 140.0f : 58.0f;
    }
    return _1254 * (0.550000011920928955078125f + (0.75f * h));
}

float3 cityShop(float m, float b)
{
    float2 param = float2(m, (b * 57.0f) + 3.0f);
    float h = ch1(param);
    float3 _1137;
    if (h < 0.36000001430511474609375f)
    {
        _1137 = float3(0.02999999932944774627685546875f, 0.0199999995529651641845703125f, 0.0500000007450580596923828125f);
    }
    else
    {
        float3 _1145;
        if (h < 0.519999980926513671875f)
        {
            _1145 = float3(1.0f, 0.519999980926513671875f, 0.180000007152557373046875f);
        }
        else
        {
            float3 _1153;
            if (h < 0.680000007152557373046875f)
            {
                _1153 = float3(0.550000011920928955078125f, 0.20000000298023223876953125f, 1.0f);
            }
            else
            {
                bool3 _1165 = (h < 0.839999973773956298828125f).xxx;
                _1153 = float3(_1165.x ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).x : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).x, _1165.y ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).y : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).y, _1165.z ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).z : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).z);
            }
            _1145 = _1153;
        }
        _1137 = _1145;
    }
    return _1137;
}

float3 cityMirror(float3 P, float3 R, float night, float3 sky, float3 amb, float blur)
{
    float2 g = (P.xz - float2(1250.0f, -500.0f)) * 0.00999999977648258209228515625f;
    float2 d = R.xz * 0.00999999977648258209228515625f;
    float2 _1289 = abs(d);
    bool2 _1290 = bool2(_1289.x < 9.9999999747524270787835121154785e-07f.xx.x, _1289.y < 9.9999999747524270787835121154785e-07f.xx.y);
    d = float2(_1290.x ? 9.9999999747524270787835121154785e-07f.xx.x : d.x, _1290.y ? 9.9999999747524270787835121154785e-07f.xx.y : d.y);
    float2 up = step(0.0f.xx, d);
    float2 e = lerp(0.839999973773956298828125f.xx, 0.1599999964237213134765625f.xx, up);
    float2 n = lerp(ceil((g - e) - 0.00200000009499490261077880859375f.xx) - 1.0f.xx, floor((g - e) + 0.00200000009499490261077880859375f.xx) + 1.0f.xx, up) + e;
    float2 t = (n - g) / d;
    float2 dt = 1.0f.xx / abs(d);
    float _1353;
    float _1370;
    float3 _1509;
    for (int k = 0; k < 3; k++)
    {
        bool ax = t.x < t.y;
        if (ax)
        {
            _1353 = t.x;
        }
        else
        {
            _1353 = t.y;
        }
        float s = _1353;
        float2 q = g + (d * s);
        if (ax)
        {
            _1370 = q.y;
        }
        else
        {
            _1370 = q.x;
        }
        float w = _1370;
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
                    _1509 = float3(1.0f, 0.660000026226043701171875f, 0.36000001430511474609375f);
                }
                else
                {
                    bool3 _1523 = (r.y < 0.87999999523162841796875f).xxx;
                    _1509 = float3(_1523.x ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).x : float3(1.0f, 0.25f, 0.64999997615814208984375f).x, _1523.y ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).y : float3(1.0f, 0.25f, 0.64999997615814208984375f).y, _1523.z ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).z : float3(1.0f, 0.25f, 0.64999997615814208984375f).z);
                }
                float3 win = _1509 * ((step(0.660000026226043701171875f, r.x) * pane) * (0.3499999940395355224609375f + r.x));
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
    return lerp(_2488_f.groundColor.xyz, lerp(_2488_f.skyHorizon.xyz, _2488_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _2488_f.skyZenith.w;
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
    float _1890;
    if (ax)
    {
        _1890 = u.y;
    }
    else
    {
        _1890 = u.x;
    }
    float w = _1890 * 100.0f;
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
    float _1959;
    if (max(o.x, o.y) < 0.0f)
    {
        _1959 = 1.0f;
    }
    else
    {
        _1959 = exp((-dist) * 0.300000011920928955078125f);
    }
    float inner = _1959;
    return float4(((lerp(shop, float3(0.449999988079071044921875f, 0.4000000059604644775390625f, 0.4600000083446502685546875f), 0.3499999940395355224609375f.xxx) * (0.60000002384185791015625f * inner)) + (tube * (0.3400000035762786865234375f * exp((-dist) * 0.1599999964237213134765625f)))) * night, 1.0f - (0.550000011920928955078125f * exp((-dist) * 0.89999997615814208984375f)));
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

float shadowTap(float2 uv, float ref)
{
    float3 _2630 = float3(uv, ref);
    return tAtlas.SampleCmp(cmp, _2630.xy, _2630.z);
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
        float2 param_5 = clamp(uv + ((mul(_2788[i], rot) * texel) * radius), tileMin, tileMax);
        float param_6 = ref;
        s_1 += shadowTap(param_5, param_6);
    }
    return s_1 / 16.0f;
}

float viewShadow(ShadowViewGPU v, float3 P, float3 N, float normalBias, float2 pixel)
{
    float3 Pn = P + (N * (normalBias * v.params.x));
    float4 c = mul(float4(Pn, 1.0f), v.viewProj);
    float _2836 = c.w;
    float4 _2837 = c;
    float3 _2840 = _2837.xyz / _2836.xxx;
    c.x = _2840.x;
    c.y = _2840.y;
    c.z = _2840.z;
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    bool _2857 = any(bool2(uv.x < 0.0f.xx.x, uv.y < 0.0f.xx.y));
    bool _2864;
    if (!_2857)
    {
        _2864 = any(bool2(uv.x > 1.0f.xx.x, uv.y > 1.0f.xx.y));
    }
    else
    {
        _2864 = _2857;
    }
    bool _2871;
    if (!_2864)
    {
        _2871 = c.z > 1.0f;
    }
    else
    {
        _2871 = _2864;
    }
    bool _2878;
    if (!_2871)
    {
        _2878 = c.z < 0.0f;
    }
    else
    {
        _2878 = _2871;
    }
    if (_2878)
    {
        return 1.0f;
    }
    float texel = _2488_f.shadowParams.x;
    float2 auv = v.atlasRect.xy + (uv * v.atlasRect.zw);
    float2 tileMin = v.atlasRect.xy + texel.xx;
    float2 tileMax = (v.atlasRect.xy + v.atlasRect.zw) - texel.xx;
    float2 param = auv;
    float param_1 = c.z;
    float2 param_2 = tileMin;
    float2 param_3 = tileMax;
    uint param_4 = _2488_f.counts.z;
    float param_5 = _2488_f.shadowParams.y;
    float param_6 = texel;
    float2 param_7 = pixel;
    return pcf(param, param_1, param_2, param_3, param_4, param_5, param_6, param_7);
}

uint cubeFace(float3 d)
{
    float3 a = abs(d);
    bool _397 = a.x >= a.y;
    bool _406;
    if (_397)
    {
        _406 = a.x >= a.z;
    }
    else
    {
        _406 = _397;
    }
    if (_406)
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
    bool _2951 = (first < 0) || (count == 0u);
    bool _2958;
    if (!_2951)
    {
        _2958 = _2488_f.counts.z == 0u;
    }
    else
    {
        _2958 = _2951;
    }
    if (_2958)
    {
        return 1.0f;
    }
    uint type = uint(L.directionType.w);
    float s;
    if (type == 0u)
    {
        if (viewDepth > _2488_f.shadowParams.w)
        {
            return 1.0f;
        }
        uint ci = count - 1u;
        for (uint i = 0u; i < count; i++)
        {
            if (viewDepth < _2488_f.cascadeSplits[i])
            {
                ci = i;
                break;
            }
        }
        ShadowViewGPU _3013;
        _3013.viewProj = asfloat(uint4x4(_3005.Load4((uint(first) + ci) * 96 + 0), _3005.Load4((uint(first) + ci) * 96 + 16), _3005.Load4((uint(first) + ci) * 96 + 32), _3005.Load4((uint(first) + ci) * 96 + 48)));
        _3013.atlasRect = asfloat(_3005.Load4((uint(first) + ci) * 96 + 64));
        _3013.params = asfloat(_3005.Load4((uint(first) + ci) * 96 + 80));
        ShadowViewGPU param;
        param.viewProj = _3013.viewProj;
        param.atlasRect = _3013.atlasRect;
        param.params = _3013.params;
        float3 param_1 = P;
        float3 param_2 = N;
        float param_3 = L.shadow.x;
        float2 param_4 = pixel;
        s = viewShadow(param, param_1, param_2, param_3, param_4);
        float end = _2488_f.cascadeSplits[ci];
        float _3037;
        if (ci > 0u)
        {
            _3037 = _2488_f.cascadeSplits[ci - 1u];
        }
        else
        {
            _3037 = 0.0f;
        }
        float start = _3037;
        float band = (end - start) * _2488_f.shadowParams.z;
        float param_5 = (viewDepth - (end - band)) / max(band, 0.001000000047497451305389404296875f);
        float t = saturate(param_5);
        if (t > 0.0f)
        {
            float _3073;
            if ((ci + 1u) < count)
            {
                ShadowViewGPU _3083;
                _3083.viewProj = asfloat(uint4x4(_3005.Load4(((uint(first) + ci) + 1u) * 96 + 0), _3005.Load4(((uint(first) + ci) + 1u) * 96 + 16), _3005.Load4(((uint(first) + ci) + 1u) * 96 + 32), _3005.Load4(((uint(first) + ci) + 1u) * 96 + 48)));
                _3083.atlasRect = asfloat(_3005.Load4(((uint(first) + ci) + 1u) * 96 + 64));
                _3083.params = asfloat(_3005.Load4(((uint(first) + ci) + 1u) * 96 + 80));
                ShadowViewGPU param_6;
                param_6.viewProj = _3083.viewProj;
                param_6.atlasRect = _3083.atlasRect;
                param_6.params = _3083.params;
                float3 param_7 = P;
                float3 param_8 = N;
                float param_9 = L.shadow.x;
                float2 param_10 = pixel;
                _3073 = viewShadow(param_6, param_7, param_8, param_9, param_10);
            }
            else
            {
                _3073 = 1.0f;
            }
            s = lerp(s, _3073, t);
        }
    }
    else
    {
        if (type == 2u)
        {
            ShadowViewGPU _3112;
            _3112.viewProj = asfloat(uint4x4(_3005.Load4(first * 96 + 0), _3005.Load4(first * 96 + 16), _3005.Load4(first * 96 + 32), _3005.Load4(first * 96 + 48)));
            _3112.atlasRect = asfloat(_3005.Load4(first * 96 + 64));
            _3112.params = asfloat(_3005.Load4(first * 96 + 80));
            ShadowViewGPU param_11;
            param_11.viewProj = _3112.viewProj;
            param_11.atlasRect = _3112.atlasRect;
            param_11.params = _3112.params;
            float3 param_12 = P;
            float3 param_13 = N;
            float param_14 = L.shadow.x;
            float2 param_15 = pixel;
            s = viewShadow(param_11, param_12, param_13, param_14, param_15);
        }
        else
        {
            float3 param_16 = P - L.positionRange.xyz;
            ShadowViewGPU _3142;
            _3142.viewProj = asfloat(uint4x4(_3005.Load4((uint(first) + cubeFace(param_16)) * 96 + 0), _3005.Load4((uint(first) + cubeFace(param_16)) * 96 + 16), _3005.Load4((uint(first) + cubeFace(param_16)) * 96 + 32), _3005.Load4((uint(first) + cubeFace(param_16)) * 96 + 48)));
            _3142.atlasRect = asfloat(_3005.Load4((uint(first) + cubeFace(param_16)) * 96 + 64));
            _3142.params = asfloat(_3005.Load4((uint(first) + cubeFace(param_16)) * 96 + 80));
            ShadowViewGPU param_17;
            param_17.viewProj = _3142.viewProj;
            param_17.atlasRect = _3142.atlasRect;
            param_17.params = _3142.params;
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
    InstanceGPU _3454;
    _3454.model = asfloat(uint4x4(_3448.Load4(vInstance * 160 + 0), _3448.Load4(vInstance * 160 + 16), _3448.Load4(vInstance * 160 + 32), _3448.Load4(vInstance * 160 + 48)));
    _3454.normalMat = asfloat(uint4x4(_3448.Load4(vInstance * 160 + 64), _3448.Load4(vInstance * 160 + 80), _3448.Load4(vInstance * 160 + 96), _3448.Load4(vInstance * 160 + 112)));
    _3454.meta = _3448.Load4(vInstance * 160 + 128);
    _3454.lights = _3448.Load4(vInstance * 160 + 144);
    InstanceGPU I;
    I.model = _3454.model;
    I.normalMat = _3454.normalMat;
    I.meta = _3454.meta;
    I.lights = _3454.lights;
    MaterialParams _3476;
    _3476.baseColor = asfloat(_3471.Load4(I.meta.x * 96 + 0));
    _3476.emissive = asfloat(_3471.Load4(I.meta.x * 96 + 16));
    _3476.mrsn = asfloat(_3471.Load4(I.meta.x * 96 + 32));
    _3476.aoClip = asfloat(_3471.Load4(I.meta.x * 96 + 48));
    _3476.uvTransform = asfloat(_3471.Load4(I.meta.x * 96 + 64));
    _3476.flags = _3471.Load4(I.meta.x * 96 + 80);
    MaterialParams m;
    m.baseColor = _3476.baseColor;
    m.emissive = _3476.emissive;
    m.mrsn = _3476.mrsn;
    m.aoClip = _3476.aoClip;
    m.uvTransform = _3476.uvTransform;
    m.flags = _3476.flags;
    uint flags = m.flags.x;
    uint uvSets = m.flags.y;
    float2 _3520[2] = { (vUV * m.uvTransform.xy) + m.uvTransform.zw, (vUV1 * m.uvTransform.xy) + m.uvTransform.zw };
    float2 uvT[2] = _3520;
    float4 base;
    if ((flags & 512u) != 0u)
    {
        float4 wgt = tBase.Sample(clampSmp, vUV);
        wgt /= max(((wgt.x + wgt.y) + wgt.z) + wgt.w, 9.9999997473787516355514526367188e-05f).xxxx;
        float2 wq = vWorldPos.xz + _2488_f.worldOrigin.xz;
        float2 tuv = wq * m.uvTransform.xy;
        float2 param = wq * 0.10999999940395355224609375f;
        float2 param_1 = (wq * 0.310000002384185791015625f) + 7.0f.xx;
        float turn = smoothstep(0.37999999523162841796875f, 0.62000000476837158203125f, (cnoise(param) * 0.60000002384185791015625f) + (cnoise(param_1) * 0.4000000059604644775390625f));
        float2 param_2 = wq * 0.0170000009238719940185546875f;
        float2 param_3 = (wq * 0.05200000107288360595703125f) + 31.0f.xx;
        float broad = (cnoise(param_2) * 0.60000002384185791015625f) + (cnoise(param_3) * 0.4000000059604644775390625f);
        float2 param_4 = tuv;
        float param_5 = turn;
        float3 g0 = nxGround(tNormal, param_4, param_5);
        float2 param_6 = tuv;
        float param_7 = turn;
        float3 g1 = nxGround(tMetal, param_6, param_7);
        float2 param_8 = tuv;
        float param_9 = turn;
        float3 g2 = nxGround(tRough, param_8, param_9);
        float2 param_10 = tuv;
        float param_11 = turn;
        float3 g3 = nxGround(tAO, param_10, param_11);
        float3 param_12 = g0;
        float3 param_13 = g1;
        float3 param_14 = g2;
        float3 param_15 = g3;
        float4 hi = wgt + ((float4(luminance(param_12), luminance(param_13), luminance(param_14), luminance(param_15)) * 0.550000011920928955078125f) * step(0.0040000001899898052215576171875f.xxxx, wgt));
        hi = max(hi - (max(max(hi.x, hi.y), max(hi.z, hi.w)) - 0.2199999988079071044921875f).xxxx, 0.0f.xxxx) * step(0.0040000001899898052215576171875f.xxxx, wgt);
        hi /= max(((hi.x + hi.y) + hi.z) + hi.w, 9.9999997473787516355514526367188e-05f).xxxx;
        base = float4(((((g0 * hi.x) + (g1 * hi.y)) + (g2 * hi.z)) + (g3 * hi.w)) * lerp(float3(0.800000011920928955078125f, 0.839999973773956298828125f, 0.86000001430511474609375f), float3(1.15999996662139892578125f, 1.12000000476837158203125f, 1.03999996185302734375f), broad.xxx), 1.0f) * m.baseColor;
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
        float3 _3781;
        if (vUV1.y > 0.0f)
        {
            float3 param_16 = base.xyz;
            float3 param_17 = vTangent.xyz;
            float2 param_18 = vUV1;
            float param_19 = m.mrsn.y;
            float3 param_20 = vWorldPos;
            float3 param_21 = normalize(_2488_f.cameraPos.xyz - vWorldPos);
            float3 param_22 = lerp(_2488_f.groundColor.xyz, _2488_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2488_f.skyZenith.w;
            float3 _3818 = nxInterior(param_16, param_17, param_18, param_19, param_20, param_21, param_22);
            _3781 = _3818;
        }
        else
        {
            _3781 = base.xyz;
        }
        s.diffuse = _3781;
        s.specular = emissive;
        return s;
    }
    if ((flags & 1024u) != 0u)
    {
        float3 T = normalize(vTangent.xyz);
        float3 W = N;
        float2 param_23 = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 param_24 = W;
        float3 param_25 = T;
        float3 param_26 = normalize(_2488_f.cameraPos.xyz - vWorldPos);
        float param_27 = m.emissive.w;
        float3 param_28 = lerp(_2488_f.groundColor.xyz, _2488_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2488_f.skyZenith.w;
        float3 param_29 = m.baseColor.xyz;
        float2 param_30;
        float3 _3882 = nxRoom(tBase, smp, param_23, param_24, param_25, param_26, param_27, param_28, param_29, param_30);
        float2 tilt = param_30;
        emissive = _3882;
        base.x = 0.0f;
        base.y = 0.0f;
        base.z = 0.0f;
        N = normalize((W + (T * tilt.x)) + float3(0.0f, tilt.y, 0.0f));
    }
    if ((flags & 2048u) != 0u)
    {
        float2 fuv = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 toE = _2488_f.cameraPos.xyz - vWorldPos;
        float dist = length(toE);
        float3 V = toE / dist.xxx;
        float param_31 = m.emissive.w;
        float night = saturate(param_31);
        float y0 = max(vWorldPos.y - 5.0f, 0.0f);
        float3 T_1 = normalize(vTangent.xyz);
        float3 sky0 = lerp(_2488_f.groundColor.xyz, _2488_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2488_f.skyZenith.w;
        float2 param_32 = floor(asfloat(_3448.Load4(vInstance * 160 + 48)).xz * 0.100000001490116119384765625f);
        float seed = ch1(param_32);
        float2 param_33 = fuv;
        float3 param_34 = vWorldPos;
        float3 param_35 = N;
        float3 param_36 = T_1;
        float3 param_37 = V;
        float param_38 = seed;
        float param_39 = m.mrsn.x;
        float param_40 = m.mrsn.z;
        float param_41 = night;
        float3 param_42 = sky0;
        Facade w = cityFacade(tEmissive, smp, param_33, param_34, param_35, param_36, param_37, param_38, param_39, param_40, param_41, param_42);
        float glint = 0.0f;
        float3 li = lerp(_2488_f.groundColor.xyz, _2488_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2488_f.skyZenith.w;
        float3 R = reflect(-V, w.N);
        for (uint i = 0u; i < min(_2488_f.counts.x, 2u); i++)
        {
            float param_43 = -dot(N, asfloat(_4030.Load4(i * 80 + 16)).xyz);
            li += (asfloat(_4030.Load4(i * 80 + 32)).xyz * (saturate(param_43) * 0.3183098733425140380859375f));
        }
        float param_44 = dot(N, V);
        float NoV = saturate(param_44);
        float fr = 1.0f - NoV;
        fr = (((fr * fr) * fr) * fr) * fr;
        float F = w.f0 + ((1.0f - w.f0) * fr);
        float param_45 = R.y;
        float3 skyR = lerp(_2488_f.skyHorizon.xyz, _2488_f.skyZenith.xyz, saturate(param_45).xxx) * _2488_f.skyZenith.w;
        float param_46 = dot(R, _2488_f.sunDir.xyz);
        float sg = saturate(param_46);
        sg *= sg;
        sg *= sg;
        sg *= sg;
        skyR += (_2488_f.sunColor.xyz * ((0.0500000007450580596923828125f * sg) + (0.550000011920928955078125f * pow(sg, 40.0f))));
        float3 _4128;
        if (dist < 420.0f)
        {
            float3 param_47 = vWorldPos;
            float3 param_48 = R;
            float param_49 = night;
            float3 param_50 = skyR;
            float3 param_51 = sky0;
            float param_52 = smoothstep(30.0f, 200.0f, dist);
            _4128 = cityMirror(param_47, param_48, param_49, param_50, param_51, param_52);
        }
        else
        {
            float param_53 = 1.0f - (R.y * 2.0f);
            _4128 = lerp(skyR, sky0 * 0.4000000059604644775390625f, (0.449999988079071044921875f * saturate(param_53)).xxx);
        }
        float3 mirror = _4128;
        float2 param_54 = float2(seed * 31.0f, 4.0f);
        float param_55 = ch1(param_54);
        float3 tube = cityNeon(param_55);
        float3 param_56 = R;
        float3 wall = (base.xyz * (li + (tube * ((night * 0.4199999868869781494140625f) * exp((-y0) * 0.085000000894069671630859375f))))) + ((nxSky(param_56) * (0.039999999105930328369140625f + (0.5f * fr))) * 0.3499999940395355224609375f);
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
        float near = 1.0f - smoothstep(12.0f, 70.0f, length(vWorldPos - _2488_f.cameraPos.xyz));
        float3 param_57 = base.xyz;
        float hl = luminance(param_57);
        float3 sx = ddx(vWorldPos);
        float3 sy = ddy(vWorldPos);
        float3 r1 = cross(sy, N);
        float3 r2 = cross(N, sx);
        float det = dot(sx, r1);
        float3 slope = (((r1 * ddx(hl)) + (r2 * ddy(hl))) * sign(det)) * (0.300000011920928955078125f * near);
        N = normalize((N * abs(det)) - slope);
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
    if ((flags & 256u) != 0u)
    {
        ao = 1.0f;
    }
    float param_58 = metallic * m.mrsn.x;
    metallic = saturate(param_58);
    roughness = clamp(roughness * m.mrsn.y, 0.04500000178813934326171875f, 1.0f);
    ao = lerp(1.0f, ao, m.aoClip.x);
    if (_2488_f.aoParams.x > 0.5f)
    {
        ao *= tSSAO.Sample(clampSmp, gl_FragCoord.xy * _2488_f.renderParams.xy).x;
    }
    if ((flags & 256u) != 0u)
    {
        float tm = _2488_f.cameraParams.y;
        float2 wp = vWorldPos.xz;
        float camDist = length(vWorldPos - _2488_f.cameraPos.xyz);
        float param_59 = (camDist - 8.0f) / 80.0f;
        float nearF = 1.0f - saturate(param_59);
        float2 flow = vTangent.xz;
        float2 rip;
        if (dot(flow, flow) > 9.9999997473787516355514526367188e-05f)
        {
            float p0 = frac(tm * 0.25f);
            float p1 = frac((tm * 0.25f) + 0.5f);
            float k = abs((2.0f * p0) - 1.0f);
            float2 param_60 = wp - (flow * (p0 * 4.0f));
            float param_61 = tm;
            float param_62 = nearF;
            float2 param_63 = wp - (flow * (p1 * 4.0f));
            float param_64 = tm;
            float param_65 = nearF;
            rip = lerp(nxWaterRipple(param_60, param_61, param_62), nxWaterRipple(param_63, param_64, param_65), k.xx);
        }
        else
        {
            float2 param_66 = wp;
            float param_67 = tm;
            float param_68 = nearF;
            rip = nxWaterRipple(param_66, param_67, param_68);
        }
        float2 push = 0.0f.xx;
        for (uint ri = 0u; ri < 8u; ri++)
        {
            float4 rp = _2488_f.waterRipples[ri];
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
        float3 _4662 = nt;
        float2 _4664 = _4662.xy * m.mrsn.w;
        nt.x = _4664.x;
        nt.y = _4664.y;
        float3 T_2 = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        float3 B = cross(N, T_2) * vTangent.w;
        N = normalize(((T_2 * nt.x) + (B * nt.y)) + (N * nt.z));
    }
    float cnight = 0.0f;
    float wet = 0.0f;
    float soaked = _2488_f.renderParams.z;
    float rain = _2488_f.renderParams.w;
    float2 rings = 0.0f.xx;
    float3 bounce = 0.0f.xxx;
    bool street = (flags & 4096u) != 0u;
    if (street)
    {
        float param_69 = (m.emissive.w - 0.60000002384185791015625f) * 2.5f;
        cnight = saturate(param_69);
        float dist_1 = length(_2488_f.cameraPos.xyz - vWorldPos);
        bool _4737 = dist_1 < 220.0f;
        bool _4743;
        if (_4737)
        {
            _4743 = vWorldPos.y < 9.0f;
        }
        else
        {
            _4743 = _4737;
        }
        bool _4749;
        if (_4743)
        {
            _4749 = vWorldPos.y > (-1.0f);
        }
        else
        {
            _4749 = _4743;
        }
        float4 _4750;
        if (_4749)
        {
            float3 param_70 = vWorldPos;
            float param_71 = cnight;
            _4750 = cityFoot(param_70, param_71);
        }
        else
        {
            _4750 = float4(0.0f, 0.0f, 0.0f, 1.0f);
        }
        float4 foot = _4750;
        if (vNormal.y > 0.699999988079071044921875f)
        {
            bounce = foot.xyz * 0.62000000476837158203125f;
            ao *= foot.w;
            float2 q = vWorldPos.xz;
            float2 param_72 = q * 0.12999999523162841796875f;
            float2 param_73 = (q * 0.4699999988079071044921875f) + 9.0f.xx;
            float2 param_74 = q * 1.89999997615814208984375f;
            float n = (cnoise(param_72) + (0.449999988079071044921875f * cnoise(param_73))) + (0.1599999964237213134765625f * cnoise(param_74));
            wet = (smoothstep(lerp(0.800000011920928955078125f, 0.5f, soaked), lerp(0.980000019073486328125f, 0.86000001430511474609375f, soaked), n) * max(lerp(0.550000011920928955078125f, 1.0f, cnight), soaked)) * (1.0f - smoothstep(160.0f, 260.0f, dist_1));
            N = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), (0.939999997615814208984375f * wet).xxx));
            float4 _4829 = base;
            float3 _4831 = _4829.xyz * (((1.0f - (0.449999988079071044921875f * wet)) - (0.119999997317790985107421875f * cnight)) * (1.0f - (0.300000011920928955078125f * soaked)));
            base.x = _4831.x;
            base.y = _4831.y;
            base.z = _4831.z;
            if ((rain > 0.0f) && (dist_1 < 30.0f))
            {
                float2 param_75 = q;
                float param_76 = _2488_f.cameraParams.y;
                float param_77 = 0.25f + (0.550000011920928955078125f * rain);
                rings = cityDrops(param_75, param_76, param_77) * ((0.3499999940395355224609375f + (0.64999997615814208984375f * wet)) * (1.0f - (dist_1 / 30.0f)));
                N = normalize(N + (float3(rings.x, 0.0f, rings.y) * 0.449999988079071044921875f));
            }
        }
        else
        {
            float2 param_78 = floor(vWorldPos.xz * 0.0199999995529651641845703125f) + 3.0f.xx;
            float param_79 = ch1(param_78);
            bounce = cityNeon(param_79) * ((cnight * 0.20000000298023223876953125f) * exp((-abs(vWorldPos.y - 5.0f)) * 0.2199999988079071044921875f));
        }
    }
    float2 suv0 = uvT[(uvSets >> 5u) & 1u];
    s.N = N;
    s.roughness = roughness;
    float3 P = vWorldPos;
    float3 V_1 = normalize(_2488_f.cameraPos.xyz - P);
    float NoV_1 = max(dot(N, V_1), 9.9999997473787516355514526367188e-05f);
    float a = roughness * roughness;
    float3 f0 = lerp((0.07999999821186065673828125f * m.mrsn.z).xxx, base.xyz, metallic.xxx);
    float3 diffuseColor = base.xyz * (1.0f - metallic);
    float2 dfg = tDFG.SampleLevel(clampSmp, float2(NoV_1, roughness), 0.0f).xy;
    float3 energyComp = 1.0f.xxx + (f0 * ((1.0f / max(dfg.x + dfg.y, 0.001000000047497451305389404296875f)) - 1.0f));
    float3 param_80 = (f0 * dfg.x) + dfg.y.xxx;
    float param_81 = luminance(param_80) * (1.0f - roughness);
    s.reflectivity = saturate(param_81);
    if ((flags & 256u) != 0u)
    {
        float fr_1 = pow(1.0f - NoV_1, 4.0f);
        float param_82 = lerp(s.alpha, 1.0f, fr_1);
        s.alpha = saturate(param_82);
        s.reflectivity = max(s.reflectivity, lerp(0.25f, 0.89999997615814208984375f, fr_1));
    }
    float3 dif = 0.0f.xxx;
    float3 spe = 0.0f.xxx;
    float2 pixel = gl_FragCoord.xy;
    LightGPU L;
    for (uint i_1 = 0u; i_1 < _2488_f.counts.x; i_1++)
    {
        LightGPU _5018;
        _5018.positionRange = asfloat(_4030.Load4(i_1 * 80 + 0));
        _5018.directionType = asfloat(_4030.Load4(i_1 * 80 + 16));
        _5018.color = asfloat(_4030.Load4(i_1 * 80 + 32));
        _5018.spot = asfloat(_4030.Load4(i_1 * 80 + 48));
        _5018.shadow = asfloat(_4030.Load4(i_1 * 80 + 64));
        L.positionRange = _5018.positionRange;
        L.directionType = _5018.directionType;
        L.color = _5018.color;
        L.spot = _5018.spot;
        L.shadow = _5018.shadow;
        LightGPU param_83 = L;
        float3 param_84 = P;
        float3 param_85 = N;
        float param_86 = vViewDepth;
        float2 param_87 = pixel;
        float sh = lightShadow(param_83, param_84, param_85, param_86, param_87);
        if (sh > 0.0f)
        {
            float3 Ls = -L.directionType.xyz;
            bool _5053 = _2488_f.sunDir.w > 0.0f;
            bool _5063;
            if (_5053)
            {
                _5063 = dot(Ls, _2488_f.sunDir.xyz) > 0.99989998340606689453125f;
            }
            else
            {
                _5063 = _5053;
            }
            if (_5063)
            {
                float sr = 0.0046999999321997165679931640625f * max(_2488_f.sunDir.w, 0.100000001490116119384765625f);
                float3 Rr = reflect(-V_1, N);
                float3 cr = (Rr * dot(Ls, Rr)) - Ls;
                float param_88 = sr / max(length(cr), 9.9999997473787516355514526367188e-06f);
                float3 Lc = normalize(Ls + (cr * saturate(param_88)));
                float param_89 = a + sr;
                float ap = saturate(param_89);
                float norm = (a / ap) * (a / ap);
                float3 sp = 0.0f.xxx;
                float3 d0 = 0.0f.xxx;
                float3 s1 = 0.0f.xxx;
                float3 param_90 = Ls;
                float3 param_91 = L.color.xyz * sh;
                float3 param_92 = N;
                float3 param_93 = V_1;
                float param_94 = NoV_1;
                float param_95 = a;
                float3 param_96 = f0;
                float3 param_97 = diffuseColor;
                float3 param_98 = dif;
                float3 param_99 = sp;
                addLight(param_90, param_91, param_92, param_93, param_94, param_95, param_96, param_97, param_98, param_99);
                dif = param_98;
                sp = param_99;
                float3 param_100 = Lc;
                float3 param_101 = L.color.xyz * sh;
                float3 param_102 = N;
                float3 param_103 = V_1;
                float param_104 = NoV_1;
                float param_105 = a;
                float3 param_106 = f0;
                float3 param_107 = diffuseColor;
                float3 param_108 = d0;
                float3 param_109 = s1;
                addLight(param_100, param_101, param_102, param_103, param_104, param_105, param_106, param_107, param_108, param_109);
                d0 = param_108;
                s1 = param_109;
                spe += (s1 * norm);
            }
            else
            {
                float3 param_110 = Ls;
                float3 param_111 = L.color.xyz * sh;
                float3 param_112 = N;
                float3 param_113 = V_1;
                float param_114 = NoV_1;
                float param_115 = a;
                float3 param_116 = f0;
                float3 param_117 = diffuseColor;
                float3 param_118 = dif;
                float3 param_119 = spe;
                addLight(param_110, param_111, param_112, param_113, param_114, param_115, param_116, param_117, param_118, param_119);
                dif = param_118;
                spe = param_119;
            }
        }
    }
    uint localCount = I.meta.z & 255u;
    LightGPU L_1;
    for (uint k_1 = 0u; k_1 < localCount; k_1++)
    {
        uint idx = (I.lights[k_1 >> uint(2)] >> ((k_1 & 3u) * 8u)) & 255u;
        LightGPU _5231;
        _5231.positionRange = asfloat(_4030.Load4(idx * 80 + 0));
        _5231.directionType = asfloat(_4030.Load4(idx * 80 + 16));
        _5231.color = asfloat(_4030.Load4(idx * 80 + 32));
        _5231.spot = asfloat(_4030.Load4(idx * 80 + 48));
        _5231.shadow = asfloat(_4030.Load4(idx * 80 + 64));
        L_1.positionRange = _5231.positionRange;
        L_1.directionType = _5231.directionType;
        L_1.color = _5231.color;
        L_1.spot = _5231.spot;
        L_1.shadow = _5231.shadow;
        float3 toL = L_1.positionRange.xyz - P;
        float d_1 = length(toL);
        float3 Ld = toL / max(d_1, 9.9999997473787516355514526367188e-05f).xxx;
        float param_120 = d_1;
        float param_121 = L_1.positionRange.w;
        float att = distanceAttenuation(param_120, param_121);
        if (uint(L_1.directionType.w) == 2u)
        {
            float param_122 = dot(-Ld, L_1.directionType.xyz);
            float param_123 = L_1.spot.x;
            float param_124 = L_1.spot.y;
            att *= spotAttenuation(param_122, param_123, param_124);
        }
        if (att <= 0.0f)
        {
            continue;
        }
        LightGPU param_125 = L_1;
        float3 param_126 = P;
        float3 param_127 = N;
        float param_128 = vViewDepth;
        float2 param_129 = pixel;
        float sh_1 = lightShadow(param_125, param_126, param_127, param_128, param_129);
        float3 param_130 = Ld;
        float3 param_131 = (L_1.color.xyz * att) * sh_1;
        float3 param_132 = N;
        float3 param_133 = V_1;
        float param_134 = NoV_1;
        float param_135 = a;
        float3 param_136 = f0;
        float3 param_137 = diffuseColor;
        float3 param_138 = dif;
        float3 param_139 = spe;
        addLight(param_130, param_131, param_132, param_133, param_134, param_135, param_136, param_137, param_138, param_139);
        dif = param_138;
        spe = param_139;
    }
    spe *= energyComp;
    float3 R_1 = reflect(-V_1, N);
    float probeMips = _2488_f.groundColor.w;
    float3 prefiltered;
    float3 irradiance;
    if (probeMips > 0.0f)
    {
        uint probe = (I.meta.z >> uint(8)) & 255u;
        float intensity = _2488_f.aoParams.z;
        if (probe != 255u)
        {
            ProbeGPU _5370;
            _5370.position = asfloat(_5366.Load4(probe * 48 + 0));
            _5370.boxMin = asfloat(_5366.Load4(probe * 48 + 16));
            _5370.boxMax = asfloat(_5366.Load4(probe * 48 + 32));
            ProbeGPU p;
            p.position = _5370.position;
            p.boxMin = _5370.boxMin;
            p.boxMax = _5370.boxMax;
            float mips = p.boxMin.w;
            float3 param_140 = P;
            float3 param_141 = R_1;
            ProbeGPU param_142 = p;
            prefiltered = tLocalProbe.SampleLevel(clampSmp, boxProject(param_140, param_141, param_142), roughness * (mips - 1.0f)).xyz * p.position.w;
            float3 param_143 = P;
            float3 param_144 = N;
            ProbeGPU param_145 = p;
            irradiance = tLocalProbe.SampleLevel(clampSmp, boxProject(param_143, param_144, param_145), mips - 1.0f).xyz * p.position.w;
        }
        else
        {
            prefiltered = tSkyProbe.SampleLevel(clampSmp, R_1, roughness * (probeMips - 1.0f)).xyz;
            irradiance = tSkyProbe.SampleLevel(clampSmp, N, probeMips - 1.0f).xyz;
        }
        prefiltered *= (intensity * _2488_f.skyZenith.w);
        irradiance *= (intensity * _2488_f.skyZenith.w);
    }
    else
    {
        irradiance = lerp(_2488_f.groundColor.xyz, _2488_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2488_f.skyZenith.w;
        float param_146 = R_1.y;
        float param_147 = 0.5f + (R_1.y * 2.0f);
        prefiltered = lerp(_2488_f.groundColor.xyz, lerp(_2488_f.skyHorizon.xyz, _2488_f.skyZenith.xyz, saturate(param_146).xxx), saturate(param_147).xxx) * _2488_f.skyZenith.w;
    }
    float param_148 = (pow(NoV_1 + ao, exp2(((-16.0f) * a) - 1.0f)) - 1.0f) + ao;
    float specAO = lerp(1.0f, saturate(param_148), _2488_f.aoParams.y);
    s.diffuse = dif + ((diffuseColor * irradiance) * ao);
    s.specular = (spe + (((prefiltered * ((f0 * dfg.x) + dfg.y.xxx)) * energyComp) * specAO)) + emissive;
    if (street)
    {
        bool ground = vNormal.y > 0.699999988079071044921875f;
        bool _5550 = !ground;
        bool _5556;
        if (_5550)
        {
            _5556 = m.emissive.x > 0.0f;
        }
        else
        {
            _5556 = _5550;
        }
        bool _5610;
        if (_5556)
        {
            bool _5562 = suv0.y < 0.3125f;
            bool _5582;
            if (!_5562)
            {
                bool _5569 = suv0.y < 0.625f;
                bool _5575;
                if (_5569)
                {
                    _5575 = suv0.x > 0.5f;
                }
                else
                {
                    _5575 = _5569;
                }
                bool _5581;
                if (_5575)
                {
                    _5581 = suv0.x < 0.75f;
                }
                else
                {
                    _5581 = _5575;
                }
                _5582 = _5581;
            }
            else
            {
                _5582 = _5562;
            }
            bool _5609;
            if (!_5582)
            {
                bool _5588 = suv0.y > 0.75f;
                bool _5595;
                if (_5588)
                {
                    _5595 = suv0.y < 0.875f;
                }
                else
                {
                    _5595 = _5588;
                }
                bool _5602;
                if (_5595)
                {
                    _5602 = suv0.x > 0.4375f;
                }
                else
                {
                    _5602 = _5595;
                }
                bool _5608;
                if (_5602)
                {
                    _5608 = suv0.x < 0.625f;
                }
                else
                {
                    _5608 = _5602;
                }
                _5609 = _5608;
            }
            else
            {
                _5609 = _5582;
            }
            _5610 = _5609;
        }
        else
        {
            _5610 = _5556;
        }
        bool pane = _5610;
        float _5613;
        if (ground)
        {
            _5613 = max(wet, max(0.300000011920928955078125f * cnight, 0.519999980926513671875f * soaked));
        }
        else
        {
            _5613 = 0.0f;
        }
        float film = _5613;
        s.diffuse += (diffuseColor * bounce);
        if (pane || (film > 0.0199999995529651641845703125f))
        {
            float3 _5640;
            if (ground)
            {
                _5640 = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), 0.75f.xxx) + (float3(rings.x, 0.0f, rings.y) * 0.100000001490116119384765625f));
            }
            else
            {
                _5640 = normalize(vNormal);
            }
            float3 M = _5640;
            float3 Q = reflect(-V_1, M);
            float _5664;
            if (ground)
            {
                _5664 = max(Q.y, 0.0199999995529651641845703125f);
            }
            else
            {
                _5664 = Q.y;
            }
            Q.y = _5664;
            float param_149 = dot(M, V_1);
            float c = 1.0f - saturate(param_149);
            float c2 = c * c;
            float F_1 = (ground ? 0.02999999932944774627685546875f : 0.04500000178813934326171875f) + (((0.949999988079071044921875f * c2) * c2) * c);
            float3 param_150 = Q;
            float _5716;
            if (ground)
            {
                _5716 = lerp(1.0f, 0.25f, wet);
            }
            else
            {
                _5716 = 0.0f;
            }
            float3 param_151 = P + (M * 0.0500000007450580596923828125f);
            float3 param_152 = Q;
            float param_153 = cnight;
            float3 param_154 = nxSky(param_150);
            float3 param_155 = lerp(_2488_f.groundColor.xyz, _2488_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2488_f.skyZenith.w;
            float param_156 = _5716;
            float3 seen = cityMirror(param_151, param_152, param_153, param_154, param_155, param_156);
            F_1 *= (ground ? film : 1.0f);
            s.diffuse *= (1.0f - F_1);
            s.specular = (s.specular * (1.0f - F_1)) + (seen * F_1);
        }
    }
    bool _5755 = (flags & 256u) == 0u;
    bool _5762;
    if (_5755)
    {
        _5762 = _2488_f.waterCaustics.x > 0.5f;
    }
    else
    {
        _5762 = _5755;
    }
    bool _5770;
    if (_5762)
    {
        _5770 = P.y < _2488_f.waterCaustics.y;
    }
    else
    {
        _5770 = _5762;
    }
    if (_5770)
    {
        float wd = _2488_f.waterCaustics.y - P.y;
        float tc = _2488_f.cameraParams.y * 0.60000002384185791015625f;
        float2 cp = P.xz * 0.699999988079071044921875f;
        float2 param_157 = ((P.xz * 0.800000011920928955078125f) + (_2488_f.worldOrigin.xz * 0.800000011920928955078125f)) + (float2(0.5f, 0.3499999940395355224609375f) * tc);
        float c1 = cnoise(param_157);
        float2 param_158 = ((P.xz * 1.25f) + (_2488_f.worldOrigin.xz * 1.25f)) - (float2(0.4000000059604644775390625f, 0.60000002384185791015625f) * tc);
        float c2_1 = cnoise(param_158);
        float param_159 = N.y;
        float param_160 = _2488_f.sunDir.y * 2.0f;
        float caus = ((((pow(1.0f - abs((c1 + c2_1) - 1.0f), 14.0f) * 1.7999999523162841796875f) * exp((-wd) * 0.300000011920928955078125f)) * smoothstep(0.0f, 0.25f, wd)) * saturate(param_159)) * saturate(param_160);
        s.diffuse += (((((diffuseColor * _2488_f.sunColor.xyz) * caus) * _2488_f.waterCaustics.z) * ao) * (1.0f - smoothstep(25.0f, 110.0f, length(P - _2488_f.cameraPos.xyz))));
    }
    if ((flags & 256u) != 0u)
    {
        float2 suv = gl_FragCoord.xy * _2488_f.renderParams.xy;
        float2 dN = N.xz - normalize(vNormal).xz;
        float fr_2 = pow(1.0f - NoV_1, 4.0f);
        float F_2 = lerp(0.0199999995529651641845703125f, 0.85000002384185791015625f, fr_2);
        float3 refl = prefiltered;
        if (_2488_f.waterParams.x > 0.5f)
        {
            float2 param_161 = suv + (dN * 0.5f);
            float param_162 = _2488_f.waterParams.z;
            refl = lerp(refl, tPlanar.Sample(clampSmp, saturate(param_161)).xyz, saturate(param_162).xxx);
        }
        s.specular = (spe + (((refl * F_2) * energyComp) * specAO)) + emissive;
        if (_2488_f.waterParams.y > 0.5f)
        {
            float2 param_163 = suv + ((dN * _2488_f.waterParams.w) * 10.0f);
            float3 seen_1 = tRefract.Sample(clampSmp, saturate(param_163)).xyz;
            float param_164 = s.alpha;
            s.diffuse = lerp(seen_1, s.diffuse, saturate(param_164).xxx) * (1.0f - F_2);
            s.alpha = 1.0f;
        }
        float steep = 1.0f - normalize(vNormal).y;
        float2 fp = (vWorldPos.xz * 3.099999904632568359375f) + (float2(0.4000000059604644775390625f, 0.300000011920928955078125f) * _2488_f.cameraParams.y);
        float breakup = 0.550000011920928955078125f + ((0.449999988079071044921875f * sin(fp.x)) * sin((fp.y * 1.2999999523162841796875f) + (fp.x * 0.5f)));
        float param_165 = (length(vWorldPos - _2488_f.cameraPos.xyz) - 40.0f) / 120.0f;
        float foam = (smoothstep(0.2199999988079071044921875f, 0.449999988079071044921875f, steep) * breakup) * (1.0f - saturate(param_165));
        float3 shore = tAO.Sample(clampSmp, vUV).xyz;
        bool _6032 = shore.z < 0.980000019073486328125f;
        bool _6039;
        if (_6032)
        {
            _6039 = shore.x < 0.9900000095367431640625f;
        }
        else
        {
            _6039 = _6032;
        }
        if (_6039)
        {
            float deep = shore.x * 8.0f;
            float wide = max(shore.z * 8.0f, 0.0500000007450580596923828125f);
            float tm_1 = _2488_f.cameraParams.y;
            float far = smoothstep(60.0f, 420.0f, length(vWorldPos - _2488_f.cameraPos.xyz));
            float2 q_1 = vWorldPos.xz + _2488_f.worldOrigin.xz;
            float2 param_166 = (q_1 * 0.550000011920928955078125f) + (float2(0.100000001490116119384765625f, 0.0599999986588954925537109375f) * tm_1);
            float n1 = lerp(cnoise(param_166), 0.5f, far);
            float2 param_167 = (q_1 * 1.35000002384185791015625f) - (float2(0.119999997317790985107421875f, 0.17000000178813934326171875f) * tm_1);
            float n2 = cnoise(param_167);
            float2 param_168 = ((q_1 * 0.20999999344348907470703125f) + 11.0f.xx) + (tm_1 * 0.0500000007450580596923828125f).xx;
            float n3 = cnoise(param_168);
            float web = lerp(smoothstep(0.0500000007450580596923828125f + (0.2199999988079071044921875f * n3), 0.0f, abs((n1 + n2) - 1.0f)), 0.3499999940395355224609375f, far);
            float rim = smoothstep(wide * 0.449999988079071044921875f, 0.0f, deep + (((n1 - 0.5f) * wide) * 0.3499999940395355224609375f));
            float roll = (smoothstep(0.7200000286102294921875f, 1.0f, sin((((deep / wide) * 7.0f) + (tm_1 * 0.800000011920928955078125f)) + ((n1 - 0.5f) * 3.0f))) * smoothstep(wide * 1.7000000476837158203125f, wide * 0.300000011920928955078125f, deep)) * lerp(smoothstep(0.3499999940395355224609375f, 0.64999997615814208984375f, n2), 0.5f, far);
            float param_169 = ((rim * (0.449999988079071044921875f + (0.550000011920928955078125f * web))) + (roll * 0.699999988079071044921875f)) + ((smoothstep(wide * 1.39999997615814208984375f, 0.0f, deep) * web) * 0.3499999940395355224609375f);
            foam = max(foam, shore.y * saturate(param_169));
            float param_170 = foam;
            s.alpha = max(s.alpha, saturate(param_170));
        }
        float3 white = irradiance;
        for (uint i_2 = 0u; i_2 < min(_2488_f.counts.x, 2u); i_2++)
        {
            float param_171 = -asfloat(_4030.Load(i_2 * 80 + 20));
            white += (asfloat(_4030.Load4(i_2 * 80 + 32)).xyz * (saturate(param_171) / 3.1415927410125732421875f));
        }
        float param_172 = foam;
        s.diffuse = lerp(s.diffuse, float3(0.86000001430511474609375f, 0.89999997615814208984375f, 0.920000016689300537109375f) * white, (saturate(param_172) * 0.920000016689300537109375f).xxx);
        float param_173 = foam;
        s.specular *= (1.0f - (0.800000011920928955078125f * saturate(param_173)));
    }
    return s;
}

float3 applyFog(float3 color, float3 P, float alpha)
{
    float density = _2488_f.fogColor.w;
    if (density <= 0.0f)
    {
        return color;
    }
    float3 V = P - _2488_f.cameraPos.xyz;
    float dist = length(V);
    float d = max(0.0f, dist - _2488_f.fogParams.z);
    if (d <= 0.0f)
    {
        return color;
    }
    float k = max(_2488_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
    float h0 = _2488_f.cameraPos.y - _2488_f.fogParams.y;
    float h1 = P.y - _2488_f.fogParams.y;
    float dh = k * (h1 - h0);
    float _2549;
    if (abs(dh) > 9.9999997473787516355514526367188e-05f)
    {
        _2549 = (exp((-k) * h0) - exp((-k) * h1)) / dh;
    }
    else
    {
        _2549 = exp((-k) * h0);
    }
    float fh = _2549;
    float amount = min(1.0f - exp(((-density) * d) * max(fh, 0.0f)), _2488_f.fogParams.w);
    float param = dot(V / max(dist, 9.9999997473787516355514526367188e-05f).xxx, _2488_f.sunDir.xyz);
    float3 fogC = _2488_f.fogColor.xyz + ((_2488_f.sunColor.xyz * pow(saturate(param), 8.0f)) * 0.1500000059604644775390625f);
    return lerp(color, fogC * alpha, amount.xxx);
}

float2 octEncode(inout float3 n)
{
    n /= ((abs(n.x) + abs(n.y)) + abs(n.z)).xxx;
    float2 _453;
    if (n.z >= 0.0f)
    {
        _453 = n.xy;
    }
    else
    {
        bool2 _469 = bool2(n.xy.x >= 0.0f.xx.x, n.xy.y >= 0.0f.xx.y);
        _453 = (1.0f.xx - abs(n.yx)) * float2(_469.x ? 1.0f.xx.x : (-1.0f).xx.x, _469.y ? 1.0f.xx.y : (-1.0f).xx.y);
    }
    float2 e = _453;
    return (e * 0.5f) + 0.5f.xx;
}

void frag_main()
{
    nxFadeDiscard();
    bool param = gl_FrontFacing;
    Shaded s = shadeSurface(param);
    if (s.alpha < asfloat(_3471.Load(_3448.Load(vInstance * 160 + 128) * 96 + 52)))
    {
        discard;
    }
    float3 param_1 = s.diffuse + s.specular;
    float3 param_2 = vWorldPos;
    float param_3 = 1.0f;
    outColor = float4(applyFog(param_1, param_2, param_3), 1.0f);
    float3 param_4 = s.N;
    float2 _6315 = octEncode(param_4);
    outGBuffer = float4(_6315, s.roughness, s.reflectivity);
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
    stage_output.outGBuffer = outGBuffer;
    return stage_output;
}
