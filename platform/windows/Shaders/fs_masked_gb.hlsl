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

static const float2 _5094[16] = { float2(-0.94201624393463134765625f, -0.39906215667724609375f), float2(0.94558608531951904296875f, -0.768907248973846435546875f), float2(-0.094184100627899169921875f, -0.929388701915740966796875f), float2(0.34495937824249267578125f, 0.29387760162353515625f), float2(-0.91588580608367919921875f, 0.4577143192291259765625f), float2(-0.8154423236846923828125f, -0.87912464141845703125f), float2(-0.38277542591094970703125f, 0.2767684459686279296875f), float2(0.9748439788818359375f, 0.7564837932586669921875f), float2(0.4432332515716552734375f, -0.9751155376434326171875f), float2(0.5374298095703125f, -0.473734200000762939453125f), float2(-0.2649691104888916015625f, -0.418930232524871826171875f), float2(0.79197514057159423828125f, 0.19090187549591064453125f), float2(-0.24188840389251708984375f, 0.997065067291259765625f), float2(-0.8140995502471923828125f, 0.91437590122222900390625f), float2(0.1998412609100341796875f, 0.786413669586181640625f), float2(0.14383161067962646484375f, -0.141007900238037109375f) };

cbuffer NxFrameBlock : register(b1, space1)
{
    FrameUniforms _2540_f : packoffset(c0);
};

ByteAddressBuffer _5307 : register(t6, space1);
ByteAddressBuffer _5745 : register(t2, space1);
ByteAddressBuffer _5768 : register(t3, space1);
ByteAddressBuffer _6323 : register(t5, space1);
ByteAddressBuffer _7925 : register(t4, space1);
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

float mod(float x, float y)
{
    return x - y * floor(x / y);
}

float2 mod(float2 x, float2 y)
{
    return x - y * floor(x / y);
}

float3 mod(float3 x, float3 y)
{
    return x - y * floor(x / y);
}

float4 mod(float4 x, float4 y)
{
    return x - y * floor(x / y);
}

void nxFadeDiscard()
{
    uint fw = _5745.Load(vInstance * 160 + 140);
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125f;
        float n = frac(52.98291778564453125f * frac(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
        bool _8837;
        if ((fw & 8u) != 0u)
        {
            _8837 = n < t;
        }
        else
        {
            _8837 = n >= t;
        }
        if (_8837)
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
    float _774 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0f;
    float _778 = roomHash(param_2, param_3);
    tilt = (float2(_774, _778) - 0.5f.xx) * 0.02199999988079071044921875f;
    float2 param_4 = key;
    float param_5 = 3.0f;
    float _789 = roomHash(param_4, param_5);
    float r1 = _789;
    float2 param_6 = key;
    float param_7 = 4.0f;
    float _794 = roomHash(param_6, param_7);
    float r2 = _794;
    float2 param_8 = key;
    float param_9 = 5.0f;
    float _799 = roomHash(param_8, param_9);
    float r3 = _799;
    float2 param_10 = key;
    float param_11 = 6.0f;
    float _805 = roomHash(param_10, param_11);
    float r4 = _805;
    float3 d = float3((-dot(V, T)) / 3.0f, V.y / 3.400000095367431640625f, max(dot(V, N), 0.02999999932944774627685546875f) / 4.5f);
    if (r3 > 0.5f)
    {
        p.x = 1.0f - p.x;
        d.x = -d.x;
    }
    float3 _835 = d;
    float3 _838 = d;
    float2 _840 = abs(_838.xy);
    bool2 _841 = bool2(_840.x < 9.9999997473787516355514526367188e-06f.xx.x, _840.y < 9.9999997473787516355514526367188e-06f.xx.y);
    float2 _842 = float2(_841.x ? 9.9999997473787516355514526367188e-06f.xx.x : _835.xy.x, _841.y ? 9.9999997473787516355514526367188e-06f.xx.y : _835.xy.y);
    d.x = _842.x;
    d.y = _842.y;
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
    float3 _1151;
    if (h < 0.3400000035762786865234375f)
    {
        _1151 = float3(0.07999999821186065673828125f, 0.800000011920928955078125f, 1.0f);
    }
    else
    {
        float3 _1160;
        if (h < 0.680000007152557373046875f)
        {
            _1160 = float3(1.0f, 0.070000000298023223876953125f, 0.4799999892711639404296875f);
        }
        else
        {
            bool3 _1173 = (h < 0.85000002384185791015625f).xxx;
            _1160 = float3(_1173.x ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).x : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).x, _1173.y ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).y : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).y, _1173.z ? float3(1.0f, 0.449999988079071044921875f, 0.07999999821186065673828125f).z : float3(0.4199999868869781494140625f, 0.1599999964237213134765625f, 1.0f).z);
        }
        _1151 = _1160;
    }
    return _1151;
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
    float3 _2194;
    if (flat_)
    {
        _2194 = lerp(float3(1.0f, 0.550000011920928955078125f, 0.2199999988079071044921875f), float3(1.0f, 0.7599999904632568359375f, 0.4600000083446502685546875f), hp.x.xxx);
    }
    else
    {
        _2194 = lerp(float3(0.4199999868869781494140625f, 0.800000011920928955078125f, 1.0f), float3(0.86000001430511474609375f, 0.949999988079071044921875f, 1.0f), hp.x.xxx);
    }
    float3 col = _2194;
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
        float3 _2271 = d;
        float3 _2273 = d;
        float2 _2275 = abs(_2273.xy);
        bool2 _2276 = bool2(_2275.x < 9.9999997473787516355514526367188e-06f.xx.x, _2275.y < 9.9999997473787516355514526367188e-06f.xx.y);
        float2 _2277 = float2(_2276.x ? 9.9999997473787516355514526367188e-06f.xx.x : _2271.xy.x, _2276.y ? 9.9999997473787516355514526367188e-06f.xx.y : _2271.xy.y);
        d.x = _2277.x;
        d.y = _2277.y;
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
    bool _1228 = b.x < 0.0f;
    bool _1235;
    if (!_1228)
    {
        _1235 = b.y < 0.0f;
    }
    else
    {
        _1235 = _1228;
    }
    bool _1243;
    if (!_1235)
    {
        _1243 = b.x > 18.0f;
    }
    else
    {
        _1243 = _1235;
    }
    bool _1251;
    if (!_1243)
    {
        _1251 = b.y > 13.0f;
    }
    else
    {
        _1251 = _1243;
    }
    bool _1280;
    if (!_1251)
    {
        bool _1258 = b.x > 8.5f;
        bool _1265;
        if (_1258)
        {
            _1265 = b.x < 13.5f;
        }
        else
        {
            _1265 = _1258;
        }
        bool _1272;
        if (_1265)
        {
            _1272 = b.y > 6.5f;
        }
        else
        {
            _1272 = _1265;
        }
        bool _1279;
        if (_1272)
        {
            _1279 = b.y < 10.5f;
        }
        else
        {
            _1279 = _1272;
        }
        _1280 = _1279;
    }
    else
    {
        _1280 = _1251;
    }
    if (_1280)
    {
        return 0.0f;
    }
    float2 c = b - float2(6.30000019073486328125f, 6.650000095367431640625f);
    float e = length(float2(c.x / 1.35000002384185791015625f, c.y));
    float2 param = b + 7.0f.xx;
    float h = ch1(param);
    float _1308;
    if (e < 3.2999999523162841796875f)
    {
        _1308 = 210.0f;
    }
    else
    {
        _1308 = (e < 5.19999980926513671875f) ? 140.0f : 58.0f;
    }
    return _1308 * (0.550000011920928955078125f + (0.75f * h));
}

float3 cityShop(float m, float b)
{
    float2 param = float2(m, (b * 57.0f) + 3.0f);
    float h = ch1(param);
    float3 _1191;
    if (h < 0.36000001430511474609375f)
    {
        _1191 = float3(0.02999999932944774627685546875f, 0.0199999995529651641845703125f, 0.0500000007450580596923828125f);
    }
    else
    {
        float3 _1199;
        if (h < 0.519999980926513671875f)
        {
            _1199 = float3(1.0f, 0.519999980926513671875f, 0.180000007152557373046875f);
        }
        else
        {
            float3 _1207;
            if (h < 0.680000007152557373046875f)
            {
                _1207 = float3(0.550000011920928955078125f, 0.20000000298023223876953125f, 1.0f);
            }
            else
            {
                bool3 _1219 = (h < 0.839999973773956298828125f).xxx;
                _1207 = float3(_1219.x ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).x : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).x, _1219.y ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).y : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).y, _1219.z ? float3(0.62000000476837158203125f, 0.89999997615814208984375f, 1.0f).z : float3(0.3499999940395355224609375f, 1.0f, 0.680000007152557373046875f).z);
            }
            _1199 = _1207;
        }
        _1191 = _1199;
    }
    return _1191;
}

float3 cityMirror(float3 P, float3 R, float night, float3 sky, float3 amb, float blur)
{
    float2 g = (P.xz - float2(1250.0f, -500.0f)) * 0.00999999977648258209228515625f;
    float2 d = R.xz * 0.00999999977648258209228515625f;
    float2 _1343 = abs(d);
    bool2 _1344 = bool2(_1343.x < 9.9999999747524270787835121154785e-07f.xx.x, _1343.y < 9.9999999747524270787835121154785e-07f.xx.y);
    d = float2(_1344.x ? 9.9999999747524270787835121154785e-07f.xx.x : d.x, _1344.y ? 9.9999999747524270787835121154785e-07f.xx.y : d.y);
    float2 up = step(0.0f.xx, d);
    float2 e = lerp(0.839999973773956298828125f.xx, 0.1599999964237213134765625f.xx, up);
    float2 n = lerp(ceil((g - e) - 0.00200000009499490261077880859375f.xx) - 1.0f.xx, floor((g - e) + 0.00200000009499490261077880859375f.xx) + 1.0f.xx, up) + e;
    float2 t = (n - g) / d;
    float2 dt = 1.0f.xx / abs(d);
    float _1405;
    float _1422;
    float3 _1561;
    for (int k = 0; k < 3; k++)
    {
        bool ax = t.x < t.y;
        if (ax)
        {
            _1405 = t.x;
        }
        else
        {
            _1405 = t.y;
        }
        float s = _1405;
        float2 q = g + (d * s);
        if (ax)
        {
            _1422 = q.y;
        }
        else
        {
            _1422 = q.x;
        }
        float w = _1422;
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
                    _1561 = float3(1.0f, 0.660000026226043701171875f, 0.36000001430511474609375f);
                }
                else
                {
                    bool3 _1575 = (r.y < 0.87999999523162841796875f).xxx;
                    _1561 = float3(_1575.x ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).x : float3(1.0f, 0.25f, 0.64999997615814208984375f).x, _1575.y ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).y : float3(1.0f, 0.25f, 0.64999997615814208984375f).y, _1575.z ? float3(0.449999988079071044921875f, 0.819999992847442626953125f, 1.0f).z : float3(1.0f, 0.25f, 0.64999997615814208984375f).z);
                }
                float3 win = _1561 * ((step(0.660000026226043701171875f, r.x) * pane) * (0.3499999940395355224609375f + r.x));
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
    return lerp(_2540_f.groundColor.xyz, lerp(_2540_f.skyHorizon.xyz, _2540_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _2540_f.skyZenith.w;
}

float2 nxWaterRipple(float2 wp, float tm, float nearF)
{
    float2 w1 = (wp * 0.89999997615814208984375f) + (float2(0.699999988079071044921875f, 0.4000000059604644775390625f) * tm);
    float2 w2 = (wp * 2.099999904632568359375f) - (float2(0.5f, -0.800000011920928955078125f) * tm);
    float2 w3 = (wp * 4.69999980926513671875f) + (float2(-1.10000002384185791015625f, 0.60000002384185791015625f) * tm);
    return float2(((cos(w1.x + (w1.y * 0.60000002384185791015625f)) * 0.60000002384185791015625f) + (cos((w2.x * 1.2999999523162841796875f) - w2.y) * 0.3499999940395355224609375f)) + ((cos(w3.x + (w3.y * 0.4000000059604644775390625f)) * 0.20000000298023223876953125f) * nearF), ((cos(w1.y - (w1.x * 0.5f)) * 0.60000002384185791015625f) + (cos((w2.y * 1.10000002384185791015625f) + (w2.x * 0.699999988079071044921875f)) * 0.3499999940395355224609375f)) + ((cos(w3.y - (w3.x * 0.300000011920928955078125f)) * 0.20000000298023223876953125f) * nearF));
}

float2 fxFlat(float3 o, float3 n)
{
    float3 a = abs(n);
    bool _2825 = a.y > a.x;
    bool _2833;
    if (_2825)
    {
        _2833 = a.y > a.z;
    }
    else
    {
        _2833 = _2825;
    }
    float2 _2834;
    if (_2833)
    {
        _2834 = o.xz;
    }
    else
    {
        float2 _2845;
        if (a.x > a.z)
        {
            _2845 = o.zy;
        }
        else
        {
            _2845 = o.xy;
        }
        _2834 = _2845;
    }
    return _2834;
}

float fxH(inout float3 p)
{
    p = frac(p * float3(0.103100001811981201171875f, 0.10300000011920928955078125f, 0.097300000488758087158203125f));
    p += dot(p, p.yxz + 33.3300018310546875f.xxx).xxx;
    return frac((p.x + p.y) * p.z);
}

float fxN(float3 p)
{
    float3 i = floor(p);
    float3 u = frac(p);
    u = (u * u) * (3.0f.xxx - (u * 2.0f));
    float3 param = i;
    float _2709 = fxH(param);
    float3 param_1 = i + float3(1.0f, 0.0f, 0.0f);
    float _2714 = fxH(param_1);
    float3 param_2 = i + float3(0.0f, 1.0f, 0.0f);
    float _2722 = fxH(param_2);
    float3 param_3 = i + float3(1.0f, 1.0f, 0.0f);
    float _2727 = fxH(param_3);
    float3 param_4 = i + float3(0.0f, 0.0f, 1.0f);
    float _2738 = fxH(param_4);
    float3 param_5 = i + float3(1.0f, 0.0f, 1.0f);
    float _2743 = fxH(param_5);
    float3 param_6 = i + float3(0.0f, 1.0f, 1.0f);
    float _2751 = fxH(param_6);
    float3 param_7 = i + 1.0f.xxx;
    float _2756 = fxH(param_7);
    return lerp(lerp(lerp(_2709, _2714, u.x), lerp(_2722, _2727, u.x), u.y), lerp(lerp(_2738, _2743, u.x), lerp(_2751, _2756, u.x), u.y), u.z);
}

float fxF(float3 p)
{
    float3 param = p;
    float3 param_1 = (p * 2.0299999713897705078125f) + 7.099999904632568359375f.xxx;
    float3 param_2 = (p * 4.090000152587890625f) + 3.7000000476837158203125f.xxx;
    float3 param_3 = (p * 8.19999980926513671875f) + 1.89999997615814208984375f.xxx;
    return (((fxN(param) * 0.519999980926513671875f) + (fxN(param_1) * 0.2700000107288360595703125f)) + (fxN(param_2) * 0.14000000059604644775390625f)) + (fxN(param_3) * 0.070000000298023223876953125f);
}

float3 fxBump(float3 P, float3 N, float h, float k)
{
    float3 sx = ddx(P);
    float3 sy = ddy(P);
    float3 r1 = cross(sy, N);
    float3 r2 = cross(N, sx);
    float det = dot(sx, r1);
    return normalize((N * abs(det)) - ((((r1 * ddx(h)) + (r2 * ddy(h))) * sign(det)) * k));
}

float2 fxHex(inout float2 p)
{
    p.x *= 1.1547000408172607421875f;
    p.y += (0.5f * mod(floor(p.x), 2.0f));
    float2 q = abs(frac(p) - 0.5f.xx);
    float3 param = float3(floor(p), 3.0f);
    float _2895 = fxH(param);
    return float2(abs(max((q.x * 1.5f) + q.y, q.y * 2.0f) - 1.0f), _2895);
}

float3 fxHue(float x)
{
    return 0.5f.xxx + (cos((x.xxx + float3(0.0f, 0.3300000131130218505859375f, 0.670000016689300537109375f)) * 6.283199787139892578125f) * 0.5f);
}

float4 fxCell(float3 p)
{
    float3 i = floor(p);
    float3 f = frac(p);
    float best = 9.0f;
    float3 id = 0.0f.xxx;
    for (int z = -1; z <= 1; z++)
    {
        for (int y = -1; y <= 1; y++)
        {
            for (int x = -1; x <= 1; x++)
            {
                float3 g = float3(float(x), float(y), float(z));
                float3 param = i + g;
                float _2987 = fxH(param);
                float3 param_1 = (i + g) + 17.0f.xxx;
                float _2994 = fxH(param_1);
                float3 param_2 = (i + g) + 31.0f.xxx;
                float _3002 = fxH(param_2);
                float3 q = (g + float3(_2987, _2994, _3002)) - f;
                float d = dot(q, q);
                if (d < best)
                {
                    best = d;
                    id = i + g;
                }
            }
        }
    }
    float3 param_3 = id + 3.0f.xxx;
    float _3030 = fxH(param_3);
    float3 param_4 = id + 7.0f.xxx;
    float _3035 = fxH(param_4);
    float3 param_5 = id + 11.0f.xxx;
    float _3041 = fxH(param_5);
    float3 param_6 = id + 19.0f.xxx;
    float _3047 = fxH(param_6);
    return float4(_3030, _3035, _3041, _3047);
}

void nxEffect(int id, float3 o, float3 on, float3 P, float3 V, float3 sun, float2 uv, float3 c1, float3 c2, float t, float k, float st, inout float3 N, inout float3 base, inout float metal, inout float rough, out float3 glow, inout float alpha)
{
    float param = dot(N, V);
    float nv = saturate(param);
    float rim = pow(1.0f - nv, 3.0f);
    glow = 0.0f.xxx;
    float3 param_1 = o;
    float3 param_2 = on;
    float2 q = fxFlat(param_1, param_2) / k.xx;
    if (id == 1)
    {
        float dye = 1.0f - min(c1.x, min(c1.y, c1.z));
        base = c1 * lerp(0.100000001490116119384765625f, 0.800000011920928955078125f, dye);
        metal = 0.0f;
        rough = 0.02999999932944774627685546875f;
        float param_3 = (0.070000000298023223876953125f + ((0.0599999986588954925537109375f + (0.37999999523162841796875f * dye)) * st)) + ((0.7200000286102294921875f * rim) * (1.0f - nv));
        alpha = saturate(param_3);
        glow = ((c1 * dye) * 0.1599999964237213134765625f) * st;
    }
    else
    {
        if (id == 2)
        {
            float3 param_4 = o * 70.0f;
            float3 param_5 = (o * 70.0f) + 9.0f.xxx;
            float3 param_6 = (o * 70.0f) + 5.0f.xxx;
            N = normalize(N + (((float3(fxN(param_4), fxN(param_5), fxN(param_6)) - 0.5f.xxx) * 0.3499999940395355224609375f) * st));
            base = lerp(c1, 1.0f.xxx, 0.25f.xxx);
            metal = 0.0f;
            rough = 0.5f;
            float param_7 = 0.60000002384185791015625f + (0.3499999940395355224609375f * rim);
            alpha = saturate(param_7);
        }
        else
        {
            if (id == 3)
            {
                float core = smoothstep(0.550000011920928955078125f, 1.0f, nv);
                float3 param_8 = float3(floor(t * 14.0f), 1.0f, 2.0f);
                float _3164 = fxH(param_8);
                float f = 1.0f - (0.550000011920928955078125f * step(0.964999973773956298828125f, _3164));
                glow = ((c1 * (0.89999997615814208984375f + (1.7000000476837158203125f * st))) + ((((1.0f.xxx * core) * core) * 0.89999997615814208984375f) * st)) * f;
                base = 0.0f.xxx;
                rough = 0.300000011920928955078125f;
                metal = 0.0f;
            }
            else
            {
                if (id == 4)
                {
                    float3 param_9 = float3(floor(t * 9.0f), floor((o.y * 7.0f) / k), 4.0f);
                    float _3202 = fxH(param_9);
                    float g = step(0.98500001430511474609375f, _3202);
                    float y = o.y + (g * 0.0500000007450580596923828125f);
                    float _line = 0.5f + (0.5f * sin(((y * 150.0f) / k) - (t * 7.0f)));
                    float band = smoothstep(0.87999999523162841796875f, 1.0f, frac(((y * 0.449999988079071044921875f) / k) - (t * 0.2199999988079071044921875f)));
                    float param_10 = ((0.1599999964237213134765625f + (0.300000011920928955078125f * _line)) + (0.449999988079071044921875f * rim)) + (0.25f * band);
                    alpha = saturate(param_10);
                    glow = (c1 * ((((0.14000000059604644775390625f + (0.550000011920928955078125f * _line)) + (2.0f * rim)) + (0.89999997615814208984375f * band)) + (0.800000011920928955078125f * g))) * st;
                    base = 0.0f.xxx;
                    rough = 0.60000002384185791015625f;
                    metal = 0.0f;
                }
                else
                {
                    if (id == 5)
                    {
                        float3 p = (o * 2.099999904632568359375f) / k.xxx;
                        p.y += (t * 0.0500000007450580596923828125f);
                        float3 param_11 = (p * 0.89999997615814208984375f) + (t * 0.100000001490116119384765625f).xxx;
                        float3 param_12 = ((p * 0.89999997615814208984375f) + 8.0f.xxx) - (t * 0.07999999821186065673828125f).xxx;
                        float3 param_13 = (p * 0.89999997615814208984375f) + 4.0f.xxx;
                        float3 w = float3(fxN(param_11), fxN(param_12), fxN(param_13));
                        float3 param_14 = p + (w * 1.2999999523162841796875f);
                        float n = fxF(param_14);
                        float3 param_15 = ((p * 2.2999999523162841796875f) - w) + 5.0f.xxx;
                        float m = fxF(param_15);
                        float crack = pow(1.0f - abs((2.0f * n) - 0.959999978542327880859375f), 16.0f);
                        float pool = smoothstep(0.660000026226043701171875f, 0.800000011920928955078125f, n + (0.14000000059604644775390625f * m));
                        float param_16 = (crack * 0.949999988079071044921875f) + (pool * 0.89999997615814208984375f);
                        float heat = saturate(param_16);
                        base = float3(0.0350000001490116119384765625f, 0.02999999932944774627685546875f, 0.02999999932944774627685546875f) * (0.5f + m);
                        rough = lerp(0.920000016689300537109375f, 0.449999988079071044921875f, heat);
                        metal = 0.0f;
                        float3 param_17 = P;
                        float3 param_18 = N;
                        float param_19 = ((n * 0.60000002384185791015625f) + (m * 0.4000000059604644775390625f)) - (heat * 0.4000000059604644775390625f);
                        float param_20 = 0.2199999988079071044921875f * k;
                        N = fxBump(param_17, param_18, param_19, param_20);
                        float param_21 = (heat * 1.5f) - 0.550000011920928955078125f;
                        glow = (((((lerp(c2, c1, saturate(param_21).xxx) * heat) * heat) * (0.800000011920928955078125f + (0.4000000059604644775390625f * sin((t * 1.2999999523162841796875f) + (n * 12.0f))))) * 3.599999904632568359375f) * st) + (((c2 * 0.100000001490116119384765625f) * smoothstep(0.3499999940395355224609375f, 0.60000002384185791015625f, n)) * st);
                    }
                    else
                    {
                        if (id == 6)
                        {
                            float3 w3 = pow(abs(on), 6.0f.xxx);
                            w3 /= ((w3.x + w3.y) + w3.z).xxx;
                            float2 param_22 = (o.zy * 5.0f) / k.xx;
                            float2 _3429 = fxHex(param_22);
                            float2 hx = _3429;
                            float2 param_23 = (o.xz * 5.0f) / k.xx;
                            float2 _3438 = fxHex(param_23);
                            float2 hy = _3438;
                            float2 param_24 = (o.xy * 5.0f) / k.xx;
                            float2 _3447 = fxHex(param_24);
                            float2 hz = _3447;
                            bool _3453 = w3.x > w3.y;
                            bool _3461;
                            if (_3453)
                            {
                                _3461 = w3.x > w3.z;
                            }
                            else
                            {
                                _3461 = _3453;
                            }
                            float2 _3462;
                            if (_3461)
                            {
                                _3462 = hx;
                            }
                            else
                            {
                                bool2 _3474 = (w3.y > w3.z).xx;
                                _3462 = float2(_3474.x ? hy.x : hz.x, _3474.y ? hy.y : hz.y);
                            }
                            float2 h = _3462;
                            float e = dot(w3, smoothstep(0.100000001490116119384765625f.xxx, 0.0199999995529651641845703125f.xxx, float3(hx.x, hy.x, hz.x)));
                            float wave = pow(0.5f + (0.5f * sin(((length(o) * 9.0f) / k) - (t * 3.400000095367431640625f))), 6.0f);
                            float on_ = step(0.800000011920928955078125f, frac(h.y + (t * 0.23000000417232513427734375f)));
                            float param_25 = (((0.02999999932944774627685546875f + (0.4199999868869781494140625f * e)) + (0.550000011920928955078125f * rim)) + (0.180000007152557373046875f * wave)) + (0.119999997317790985107421875f * on_);
                            alpha = saturate(param_25);
                            glow = (c1 * ((((e * (0.3499999940395355224609375f + (1.5f * wave))) + (1.89999997615814208984375f * rim)) + (0.25f * wave)) + (0.3499999940395355224609375f * on_))) * st;
                            base = 0.0f.xxx;
                            rough = 0.20000000298023223876953125f;
                            metal = 0.0f;
                        }
                        else
                        {
                            if (id == 7)
                            {
                                float3 in_ = o - (V * 0.0500000007450580596923828125f);
                                float3 param_26 = (o * 3.0f) / k.xxx;
                                float n_1 = fxF(param_26);
                                float3 param_27 = ((in_ * 4.0f) / k.xxx) + 3.0f.xxx;
                                float a = pow(1.0f - abs((2.0f * fxF(param_27)) - 1.0f), 14.0f);
                                float3 param_28 = (((o - (V * 0.14000000059604644775390625f)) * 2.400000095367431640625f) / k.xxx) + 9.0f.xxx;
                                float b = pow(1.0f - abs((2.0f * fxF(param_28)) - 1.0f), 18.0f);
                                float frost = smoothstep(0.519999980926513671875f, 0.800000011920928955078125f, n_1 + (0.3499999940395355224609375f * max(on.y, 0.0f)));
                                float param_29 = ((0.75f * a) + (0.449999988079071044921875f * b)) + (0.800000011920928955078125f * frost);
                                base = lerp(c1 * (0.550000011920928955078125f + (0.5f * n_1)), float3(0.920000016689300537109375f, 0.9700000286102294921875f, 1.0f), saturate(param_29).xxx);
                                rough = lerp(0.0599999986588954925537109375f, 0.64999997615814208984375f, frost);
                                metal = 0.0f;
                                glow = ((c2 * ((0.100000001490116119384765625f + (0.3499999940395355224609375f * rim)) + (0.20000000298023223876953125f * a))) * st) * 0.60000002384185791015625f;
                                float3 param_30 = P;
                                float3 param_31 = N;
                                float param_32 = n_1;
                                float param_33 = 0.0500000007450580596923828125f;
                                N = fxBump(param_30, param_31, param_32, param_33);
                            }
                            else
                            {
                                if (id == 8)
                                {
                                    float3 p_1 = (o * 1.89999997615814208984375f) / k.xxx;
                                    p_1.y -= (t * 0.89999997615814208984375f);
                                    float3 param_34 = (p_1 * 0.800000011920928955078125f) + 3.0f.xxx;
                                    float w_1 = fxF(param_34);
                                    float3 param_35 = p_1 + float3(w_1 * 1.60000002384185791015625f, w_1, -w_1);
                                    float n_2 = fxF(param_35);
                                    float param_36 = (n_2 - 0.3300000131130218505859375f) * 2.599999904632568359375f;
                                    float h_1 = saturate(param_36);
                                    glow = (((lerp(c2 * 0.3499999940395355224609375f, c1, smoothstep(0.1500000059604644775390625f, 0.60000002384185791015625f, h_1).xxx) * h_1) * 3.2000000476837158203125f) * st) + (((float3(1.0f, 0.949999988079071044921875f, 0.800000011920928955078125f) * pow(h_1, 5.0f)) * 2.400000095367431640625f) * st);
                                    base = 0.00999999977648258209228515625f.xxx;
                                    rough = 0.800000011920928955078125f;
                                    metal = 0.0f;
                                }
                                else
                                {
                                    if (id == 10)
                                    {
                                        float3 param_37 = ((o * 1.5f) / k.xxx) + float3(0.0f, (-t) * 0.119999997317790985107421875f, t * 0.070000000298023223876953125f);
                                        float d = fxF(param_37);
                                        float param_38 = ((1.0f - nv) * 1.2999999523162841796875f) + (d * 1.60000002384185791015625f);
                                        float3 h_2 = fxHue(param_38) * lerp(1.0f.xxx, c1, 0.449999988079071044921875f.xxx);
                                        float param_39 = 0.0500000007450580596923828125f + (0.5f * rim);
                                        alpha = saturate(param_39);
                                        base = h_2;
                                        rough = 0.0199999995529651641845703125f;
                                        metal = 0.0f;
                                        glow = ((h_2 * (0.100000001490116119384765625f + (0.75f * rim))) * st) * 0.699999988079071044921875f;
                                    }
                                    else
                                    {
                                        if (id == 11)
                                        {
                                            float3 param_40 = (o * 2.0f) / k.xxx;
                                            float param_41 = ((nv * 1.10000002384185791015625f) + (0.3499999940395355224609375f * fxF(param_40))) + (t * 0.0199999995529651641845703125f);
                                            base = ((fxHue(param_41) * lerp(1.0f.xxx, c1, 0.5f.xxx)) * 0.89999997615814208984375f) + 0.0500000007450580596923828125f.xxx;
                                            metal = 1.0f;
                                            rough = 0.1599999964237213134765625f;
                                        }
                                        else
                                        {
                                            if (id == 12)
                                            {
                                                float3 param_42 = (o * 4.19999980926513671875f) / k.xxx;
                                                float n_3 = fxF(param_42);
                                                float th = 0.5f - (0.4199999868869781494140625f * cos(t * 0.89999997615814208984375f));
                                                float d_1 = n_3 - (th * 0.920000016689300537109375f);
                                                alpha = float(d_1 > 0.0f);
                                                glow = ((c2 * smoothstep(0.054999999701976776123046875f, 0.0f, d_1)) * 6.0f) * st;
                                            }
                                            else
                                            {
                                                if (id == 13)
                                                {
                                                    float2 g_1 = q * 2.0f;
                                                    float2 w_2 = fwidth(g_1) * 1.2000000476837158203125f;
                                                    float2 a_1 = abs(frac(g_1 - 0.5f.xx) - 0.5f.xx);
                                                    float2 l = 1.0f.xx - smoothstep(0.017999999225139617919921875f.xx, 0.017999999225139617919921875f.xx + w_2, a_1);
                                                    float _line_1 = max(l.x, l.y);
                                                    float run = (pow(frac(((0.25f * g_1.x) + ((0.5f * floor(g_1.y + 0.5f)) * 0.37000000476837158203125f)) - (t * 0.3499999940395355224609375f)), 12.0f) * l.y) + (pow(frac(((0.25f * g_1.y) + ((0.5f * floor(g_1.x + 0.5f)) * 0.61000001430511474609375f)) - (t * 0.2800000011920928955078125f)), 12.0f) * l.x);
                                                    float soft = exp((-min(a_1.x, a_1.y)) * 14.0f);
                                                    base = c2 * 0.0599999986588954925537109375f;
                                                    rough = 0.180000007152557373046875f;
                                                    metal = 0.0f;
                                                    glow = (c1 * (((_line_1 * 0.89999997615814208984375f) + (soft * 0.100000001490116119384765625f)) + (run * 5.0f))) * st;
                                                }
                                                else
                                                {
                                                    if ((id == 14) || (id == 15))
                                                    {
                                                        bool moss = id == 15;
                                                        float3 param_43 = (o * (moss ? 5.0f : 3.0f)) / k.xxx;
                                                        float n_4 = fxF(param_43);
                                                        float3 param_44 = o * 90.0f;
                                                        float fine = fxN(param_44);
                                                        float up = N.y;
                                                        float3 gn = N;
                                                        float c = smoothstep(0.449999988079071044921875f, 0.62000000476837158203125f, ((((up * 0.550000011920928955078125f) + (n_4 * 0.89999997615814208984375f)) - 0.62000000476837158203125f) + (0.62000000476837158203125f * st)) + (moss ? 0.119999997317790985107421875f : 0.0f));
                                                        float _3971;
                                                        if (moss)
                                                        {
                                                            _3971 = (0.449999988079071044921875f + ((0.89999997615814208984375f * n_4) * fine)) + (0.3499999940395355224609375f * fine);
                                                        }
                                                        else
                                                        {
                                                            _3971 = 0.89999997615814208984375f + (0.100000001490116119384765625f * n_4);
                                                        }
                                                        float3 top = c2 * _3971;
                                                        base = lerp(base, top, c.xxx);
                                                        rough = lerp(rough, moss ? 0.949999988079071044921875f : 0.62000000476837158203125f, c);
                                                        metal *= (1.0f - c);
                                                        N = normalize(lerp(N, normalize(on + 9.9999997473787516355514526367188e-05f.xxx), (0.699999988079071044921875f * c).xxx));
                                                        float _4022;
                                                        if (moss)
                                                        {
                                                            _4022 = (fine * 0.100000001490116119384765625f) * c;
                                                        }
                                                        else
                                                        {
                                                            _4022 = 0.0f;
                                                        }
                                                        float3 param_45 = P;
                                                        float3 param_46 = N;
                                                        float param_47 = ((c * (moss ? 0.20000000298023223876953125f : 0.60000002384185791015625f)) + ((n_4 * 0.25f) * c)) + _4022;
                                                        float param_48 = 0.01400000043213367462158203125f;
                                                        N = fxBump(param_45, param_46, param_47, param_48);
                                                        if (!moss)
                                                        {
                                                            float3 param_49 = floor(o * 420.0f);
                                                            float _4050 = fxH(param_49);
                                                            float s = _4050;
                                                            float3 param_50 = floor(o * 420.0f) + floor(V * 24.0f);
                                                            float _4066 = fxH(param_50);
                                                            float param_51 = _4066;
                                                            glow = (((1.0f.xxx * c) * step(0.997500002384185791015625f, s)) * pow(saturate(param_51), 6.0f)) * 3.0f;
                                                        }
                                                    }
                                                    else
                                                    {
                                                        if (id == 16)
                                                        {
                                                            float3 param_52 = o;
                                                            float3 param_53 = on;
                                                            float2 d_2 = (fxFlat(param_52, param_53) * float2(16.0f, 5.0f)) / k.xx;
                                                            float side = 1.0f - smoothstep(0.550000011920928955078125f, 0.85000002384185791015625f, abs(on.y));
                                                            float3 param_54 = float3(floor(d_2.x), 1.0f, 1.0f);
                                                            float _4101 = fxH(param_54);
                                                            d_2.y += (t * (0.60000002384185791015625f + (0.800000011920928955078125f * _4101)));
                                                            float2 c_1 = floor(d_2);
                                                            float2 f_1 = frac(d_2) - 0.5f.xx;
                                                            float3 param_55 = float3(c_1, 5.0f);
                                                            float _4123 = fxH(param_55);
                                                            float has = step(0.449999988079071044921875f, _4123);
                                                            float3 param_56 = float3(c_1, 2.0f);
                                                            float _4134 = fxH(param_56);
                                                            float r0 = length((f_1 * float2(1.0f, 0.75f)) + float2(0.180000007152557373046875f * (_4134 - 0.5f), 0.0f));
                                                            float param_57 = 1.0f - ((r0 * r0) * 12.0f);
                                                            float drop = has * sqrt(saturate(param_57));
                                                            float trail = ((has * smoothstep(0.14000000059604644775390625f, 0.0f, abs(f_1.x))) * smoothstep(0.0f, 0.1500000059604644775390625f, f_1.y)) * smoothstep(0.5f, 0.100000001490116119384765625f, f_1.y);
                                                            float3 param_58 = (o * 1.39999997615814208984375f) / k.xxx;
                                                            float param_59 = on.y;
                                                            float pool_1 = smoothstep(0.4000000059604644775390625f, 0.62000000476837158203125f, fxF(param_58)) * saturate(param_59);
                                                            base *= lerp(0.7200000286102294921875f, 0.5f, st * 0.5f);
                                                            float param_60 = 0.550000011920928955078125f + (0.449999988079071044921875f * max(pool_1, drop * side));
                                                            rough = lerp(rough, 0.070000000298023223876953125f, saturate(param_60));
                                                            N = normalize(lerp(N, on, (pool_1 * 0.89999997615814208984375f).xxx));
                                                            float3 param_61 = P;
                                                            float3 param_62 = N;
                                                            float param_63 = (drop + (0.3499999940395355224609375f * trail)) * side;
                                                            float param_64 = (0.01200000010430812835693359375f * st) * k;
                                                            N = fxBump(param_61, param_62, param_63, param_64);
                                                        }
                                                        else
                                                        {
                                                            if (id == 17)
                                                            {
                                                                float3 r = normalize((-V) + (N * 0.3499999940395355224609375f));
                                                                float3 param_65 = ((r * 2.400000095367431640625f) / k.xxx) + (t * 0.0199999995529651641845703125f).xxx;
                                                                float neb = fxF(param_65);
                                                                float3 param_66 = (((r * 3.7000000476837158203125f) / k.xxx) + 11.0f.xxx) - (t * 0.014999999664723873138427734375f).xxx;
                                                                float neb2 = fxF(param_66);
                                                                float3 s_1 = 0.0f.xxx;
                                                                for (int i = 1; i <= 3; i++)
                                                                {
                                                                    float3 g_2 = ((r * (34.0f * float(i))) / k.xxx) + (float(i) * 13.0f).xxx;
                                                                    float3 c_2 = floor(g_2);
                                                                    float3 param_67 = c_2;
                                                                    float _4291 = fxH(param_67);
                                                                    float h_3 = _4291;
                                                                    float3 d_3 = frac(g_2) - 0.5f.xxx;
                                                                    float3 param_68 = c_2 + 3.0f.xxx;
                                                                    float _4303 = fxH(param_68);
                                                                    s_1 += (((lerp(float3(1.0f, 0.85000002384185791015625f, 0.699999988079071044921875f), float3(0.699999988079071044921875f, 0.85000002384185791015625f, 1.0f), _4303.xxx) * step(0.964999973773956298828125f, h_3)) * smoothstep(0.319999992847442626953125f, 0.0f, length(d_3))) * (0.550000011920928955078125f + (0.449999988079071044921875f * sin((t * 3.0f) + (h_3 * 900.0f)))));
                                                                }
                                                                glow = ((((c1 * pow(neb, 2.2000000476837158203125f)) * 1.7999999523162841796875f) + ((c2 * pow(neb2, 3.0f)) * 2.2000000476837158203125f)) + (s_1 * 2.400000095367431640625f)) * st;
                                                                base = 0.0f.xxx;
                                                                rough = 0.07999999821186065673828125f;
                                                                metal = 0.0f;
                                                            }
                                                            else
                                                            {
                                                                if (id == 18)
                                                                {
                                                                    float3 g_3 = (o * 170.0f) / k.xxx;
                                                                    float3 c_3 = floor(g_3);
                                                                    float3 param_69 = c_3;
                                                                    float _4362 = fxH(param_69);
                                                                    float3 param_70 = c_3 + 5.0f.xxx;
                                                                    float _4367 = fxH(param_70);
                                                                    float3 param_71 = c_3 + 9.0f.xxx;
                                                                    float _4372 = fxH(param_71);
                                                                    float3 d_4 = normalize(float3(_4362, _4367, _4372) - 0.5f.xxx);
                                                                    float3 h_4 = normalize(V + sun);
                                                                    float near = 1.0f - smoothstep(0.699999988079071044921875f, 2.2000000476837158203125f, length(fwidth(g_3)));
                                                                    float param_72 = abs(dot(d_4, h_4));
                                                                    float p_2 = pow(saturate(param_72), 40.0f);
                                                                    base = c1;
                                                                    metal = 0.3499999940395355224609375f;
                                                                    rough = 0.37999999523162841796875f;
                                                                    float3 param_73 = ((o * 40.0f) / k.xxx) + floor(V * 30.0f);
                                                                    glow = ((((lerp(c2, 1.0f.xxx, 0.5f.xxx) * p_2) * 6.0f) * st) * near) + ((((lerp(c2, c1, 0.5f.xxx) * (1.0f - near)) * 0.3499999940395355224609375f) * pow(fxN(param_73), 4.0f)) * st);
                                                                    N = normalize(N + ((d_4 * 0.100000001490116119384765625f) * near));
                                                                }
                                                                else
                                                                {
                                                                    if (id == 19)
                                                                    {
                                                                        float3 param_74 = ((on * 1.89999997615814208984375f) / k.xxx) + 3.0f.xxx;
                                                                        float4 c_4 = fxCell(param_74);
                                                                        N = normalize(N + ((c_4.xyz - 0.5f.xxx) * 0.85000002384185791015625f));
                                                                        float3 r_1 = refract(-V, N, 0.60000002384185791015625f);
                                                                        float3 h_5 = normalize(V + sun);
                                                                        float3 param_75 = ((r_1 * 2.599999904632568359375f) + (c_4.xyz * 2.0f)) + ((o * 0.800000011920928955078125f) / k.xxx);
                                                                        float4 a_2 = fxCell(param_75);
                                                                        float3 param_76 = (reflect(r_1, normalize(a_2.xyz - 0.5f.xxx)) * 2.0f) + 5.0f.xxx;
                                                                        float4 d_5 = fxCell(param_76);
                                                                        float lum = 0.0500000007450580596923828125f + ((0.949999988079071044921875f * pow(a_2.w, 2.5f)) * (0.3499999940395355224609375f + (0.64999997615814208984375f * d_5.w)));
                                                                        base = c1 * 0.100000001490116119384765625f;
                                                                        rough = 0.0199999995529651641845703125f;
                                                                        metal = 0.0f;
                                                                        float param_77 = dot(N, h_5);
                                                                        glow = ((((c1 * lum) * 1.35000002384185791015625f) + ((c2 * pow(d_5.w, 7.0f)) * 1.5f)) + ((1.0f.xxx * pow(saturate(param_77), 60.0f)) * 3.0f)) * st;
                                                                    }
                                                                    else
                                                                    {
                                                                        if (id == 20)
                                                                        {
                                                                            float2 g_4 = (uv * float2(120.0f, 68.0f)) / k.xx;
                                                                            float2 c_5 = floor(g_4) + 0.5f.xx;
                                                                            float2 f_2 = frac(g_4);
                                                                            float3 px = base;
                                                                            if (dot(abs(c1 - base), 1.0f.xxx) < 0.0199999995529651641845703125f)
                                                                            {
                                                                                float2 u = c_5 / (float2(120.0f, 68.0f) / k.xx);
                                                                                float param_78 = ((u.x * 0.800000011920928955078125f) - (t * 0.100000001490116119384765625f)) + (0.25f * sin((u.y * 9.0f) + t));
                                                                                px = fxHue(param_78) * c1;
                                                                            }
                                                                            float3 sub = (float3(smoothstep(0.0199999995529651641845703125f, 0.100000001490116119384765625f, f_2.x) * smoothstep(0.3499999940395355224609375f, 0.2700000107288360595703125f, f_2.x), smoothstep(0.3400000035762786865234375f, 0.4199999868869781494140625f, f_2.x) * smoothstep(0.670000016689300537109375f, 0.589999973773956298828125f, f_2.x), smoothstep(0.660000026226043701171875f, 0.7400000095367431640625f, f_2.x) * smoothstep(1.0f, 0.920000016689300537109375f, f_2.x)) * smoothstep(0.02999999932944774627685546875f, 0.119999997317790985107421875f, f_2.y)) * smoothstep(0.9700000286102294921875f, 0.87999999523162841796875f, f_2.y);
                                                                            float far = smoothstep(0.25f, 0.800000011920928955078125f, fwidth(g_4.x));
                                                                            glow = (((px * lerp(sub * 3.2000000476837158203125f, 0.85000002384185791015625f.xxx, far.xxx)) * (0.920000016689300537109375f + (0.07999999821186065673828125f * sin((uv.y * 40.0f) - (t * 5.0f))))) * st) * 1.60000002384185791015625f;
                                                                            base = 0.01200000010430812835693359375f.xxx;
                                                                            rough = 0.119999997317790985107421875f;
                                                                            metal = 0.0f;
                                                                        }
                                                                        else
                                                                        {
                                                                            if (id == 21)
                                                                            {
                                                                                float param_79 = 0.0199999995529651641845703125f + (0.85000002384185791015625f * rim);
                                                                                alpha = saturate(param_79);
                                                                                glow = ((c1 * ((rim * 2.7999999523162841796875f) + 0.0500000007450580596923828125f)) * st) + (((c2 * pow(1.0f - nv, 9.0f)) * 2.0f) * st);
                                                                                base = 0.0f.xxx;
                                                                                rough = 0.60000002384185791015625f;
                                                                                metal = 0.0f;
                                                                            }
                                                                            else
                                                                            {
                                                                                if (id == 22)
                                                                                {
                                                                                    float3 param_80 = ((o * 1.7000000476837158203125f) / k.xxx) + float3(0.0f, t * 0.119999997317790985107421875f, 0.0f);
                                                                                    float n_5 = fxF(param_80);
                                                                                    float3 param_81 = ((o * 9.0f) / k.xxx) + float3(0.0f, (-t) * 0.3499999940395355224609375f, 0.0f);
                                                                                    float b_1 = fxN(param_81);
                                                                                    float3 param_82 = P;
                                                                                    float3 param_83 = N;
                                                                                    float param_84 = n_5;
                                                                                    float param_85 = 0.1599999964237213134765625f;
                                                                                    N = fxBump(param_82, param_83, param_84, param_85);
                                                                                    base = c1 * (0.550000011920928955078125f + (0.449999988079071044921875f * n_5));
                                                                                    rough = 0.0599999986588954925537109375f;
                                                                                    metal = 0.0f;
                                                                                    float param_86 = (0.660000026226043701171875f + (0.300000011920928955078125f * rim)) + (0.20000000298023223876953125f * smoothstep(0.800000011920928955078125f, 0.86000001430511474609375f, b_1));
                                                                                    alpha = saturate(param_86);
                                                                                    glow = (c2 * ((0.100000001490116119384765625f + (0.300000011920928955078125f * pow(1.0f - nv, 1.60000002384185791015625f))) + (0.25f * smoothstep(0.800000011920928955078125f, 0.86000001430511474609375f, b_1)))) * st;
                                                                                }
                                                                                else
                                                                                {
                                                                                    if (id == 23)
                                                                                    {
                                                                                        float2 u_1 = uv - 0.5f.xx;
                                                                                        float r_2 = length(u_1) * 2.0f;
                                                                                        float a_3 = atan2(u_1.y, u_1.x);
                                                                                        float w_3 = (((a_3 / 6.283199787139892578125f) * 3.0f) + (log(max(r_2, 0.0199999995529651641845703125f)) * 1.5f)) + (t * 0.3499999940395355224609375f);
                                                                                        float3 param_87 = float3(cos(w_3 * 6.283199787139892578125f) * 1.2000000476837158203125f, sin(w_3 * 6.283199787139892578125f) * 1.2000000476837158203125f, (r_2 * 3.0f) - (t * 0.699999988079071044921875f)) / k.xxx;
                                                                                        float n_6 = fxF(param_87);
                                                                                        float ring = smoothstep(0.1599999964237213134765625f, 0.0f, abs((r_2 - 0.86000001430511474609375f) - (0.0500000007450580596923828125f * (n_6 - 0.5f))));
                                                                                        float in_1 = smoothstep(0.980000019073486328125f, 0.800000011920928955078125f, r_2);
                                                                                        glow = (((((lerp(c2, c1, n_6.xxx) * pow(n_6, 1.7000000476837158203125f)) * 3.0f) * in_1) + ((c1 * ring) * 3.2000000476837158203125f)) + (1.0f.xxx * pow(ring, 6.0f))) * st;
                                                                                        float param_88 = max(in_1 * 0.920000016689300537109375f, ring);
                                                                                        alpha = saturate(param_88);
                                                                                        base = 0.0f.xxx;
                                                                                        rough = 0.699999988079071044921875f;
                                                                                        metal = 0.0f;
                                                                                    }
                                                                                    else
                                                                                    {
                                                                                        if (id == 24)
                                                                                        {
                                                                                            float f_3 = floor(t * 11.0f);
                                                                                            float s_2 = 0.0f;
                                                                                            for (int i_1 = 0; i_1 < 3; i_1++)
                                                                                            {
                                                                                                float3 param_89 = (((o * (1.60000002384185791015625f + (float(i_1) * 0.89999997615814208984375f))) / k.xxx) + (float3(f_3 * 3.7000000476837158203125f, float(i_1) * 9.0f, f_3 * 1.2999999523162841796875f) * 0.3499999940395355224609375f)) + (t * 0.300000011920928955078125f).xxx;
                                                                                                float n_7 = fxF(param_89);
                                                                                                float param_90 = 1.0f - (abs(n_7 - 0.5f) * 24.0f);
                                                                                                float3 param_91 = float3(f_3, float(i_1), 2.0f);
                                                                                                float _4901 = fxH(param_91);
                                                                                                s_2 += (pow(saturate(param_90), 6.0f) * step(0.3499999940395355224609375f, _4901));
                                                                                            }
                                                                                            float param_92 = s_2;
                                                                                            glow = ((((c1 * s_2) * 3.599999904632568359375f) + ((1.0f.xxx * pow(saturate(param_92), 4.0f)) * 2.400000095367431640625f)) + (c2 * 0.0599999986588954925537109375f)) * st;
                                                                                            base = c2 * 0.0500000007450580596923828125f;
                                                                                            rough = 0.3499999940395355224609375f;
                                                                                            metal = 0.60000002384185791015625f;
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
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
    float _1942;
    if (ax)
    {
        _1942 = u.y;
    }
    else
    {
        _1942 = u.x;
    }
    float w = _1942 * 100.0f;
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
    float _2011;
    if (max(o.x, o.y) < 0.0f)
    {
        _2011 = 1.0f;
    }
    else
    {
        _2011 = exp((-dist) * 0.300000011920928955078125f);
    }
    float inner = _2011;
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
    float3 _4938 = float3(uv, ref);
    return tAtlas.SampleCmp(cmp, _4938.xy, _4938.z);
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
        float2 param_5 = clamp(uv + ((mul(_5094[i], rot) * texel) * radius), tileMin, tileMax);
        float param_6 = ref;
        s_1 += shadowTap(param_5, param_6);
    }
    return s_1 / 16.0f;
}

float viewShadow(ShadowViewGPU v, float3 P, float3 N, float normalBias, float2 pixel)
{
    float3 Pn = P + (N * (normalBias * v.params.x));
    float4 c = mul(float4(Pn, 1.0f), v.viewProj);
    float _5141 = c.w;
    float4 _5142 = c;
    float3 _5145 = _5142.xyz / _5141.xxx;
    c.x = _5145.x;
    c.y = _5145.y;
    c.z = _5145.z;
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    bool _5162 = any(bool2(uv.x < 0.0f.xx.x, uv.y < 0.0f.xx.y));
    bool _5169;
    if (!_5162)
    {
        _5169 = any(bool2(uv.x > 1.0f.xx.x, uv.y > 1.0f.xx.y));
    }
    else
    {
        _5169 = _5162;
    }
    bool _5176;
    if (!_5169)
    {
        _5176 = c.z > 1.0f;
    }
    else
    {
        _5176 = _5169;
    }
    bool _5183;
    if (!_5176)
    {
        _5183 = c.z < 0.0f;
    }
    else
    {
        _5183 = _5176;
    }
    if (_5183)
    {
        return 1.0f;
    }
    float texel = _2540_f.shadowParams.x;
    float2 auv = v.atlasRect.xy + (uv * v.atlasRect.zw);
    float2 tileMin = v.atlasRect.xy + texel.xx;
    float2 tileMax = (v.atlasRect.xy + v.atlasRect.zw) - texel.xx;
    float2 param = auv;
    float param_1 = c.z;
    float2 param_2 = tileMin;
    float2 param_3 = tileMax;
    uint param_4 = _2540_f.counts.z;
    float param_5 = _2540_f.shadowParams.y;
    float param_6 = texel;
    float2 param_7 = pixel;
    return pcf(param, param_1, param_2, param_3, param_4, param_5, param_6, param_7);
}

uint cubeFace(float3 d)
{
    float3 a = abs(d);
    bool _451 = a.x >= a.y;
    bool _460;
    if (_451)
    {
        _460 = a.x >= a.z;
    }
    else
    {
        _460 = _451;
    }
    if (_460)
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
    bool _5253 = (first < 0) || (count == 0u);
    bool _5260;
    if (!_5253)
    {
        _5260 = _2540_f.counts.z == 0u;
    }
    else
    {
        _5260 = _5253;
    }
    if (_5260)
    {
        return 1.0f;
    }
    uint type = uint(L.directionType.w);
    float s;
    if (type == 0u)
    {
        if (viewDepth > _2540_f.shadowParams.w)
        {
            return 1.0f;
        }
        uint ci = count - 1u;
        for (uint i = 0u; i < count; i++)
        {
            if (viewDepth < _2540_f.cascadeSplits[i])
            {
                ci = i;
                break;
            }
        }
        ShadowViewGPU _5315;
        _5315.viewProj = asfloat(uint4x4(_5307.Load4((uint(first) + ci) * 96 + 0), _5307.Load4((uint(first) + ci) * 96 + 16), _5307.Load4((uint(first) + ci) * 96 + 32), _5307.Load4((uint(first) + ci) * 96 + 48)));
        _5315.atlasRect = asfloat(_5307.Load4((uint(first) + ci) * 96 + 64));
        _5315.params = asfloat(_5307.Load4((uint(first) + ci) * 96 + 80));
        ShadowViewGPU param;
        param.viewProj = _5315.viewProj;
        param.atlasRect = _5315.atlasRect;
        param.params = _5315.params;
        float3 param_1 = P;
        float3 param_2 = N;
        float param_3 = L.shadow.x;
        float2 param_4 = pixel;
        s = viewShadow(param, param_1, param_2, param_3, param_4);
        float end = _2540_f.cascadeSplits[ci];
        float _5339;
        if (ci > 0u)
        {
            _5339 = _2540_f.cascadeSplits[ci - 1u];
        }
        else
        {
            _5339 = 0.0f;
        }
        float start = _5339;
        float band = (end - start) * _2540_f.shadowParams.z;
        float param_5 = (viewDepth - (end - band)) / max(band, 0.001000000047497451305389404296875f);
        float t = saturate(param_5);
        if (t > 0.0f)
        {
            float _5375;
            if ((ci + 1u) < count)
            {
                ShadowViewGPU _5385;
                _5385.viewProj = asfloat(uint4x4(_5307.Load4(((uint(first) + ci) + 1u) * 96 + 0), _5307.Load4(((uint(first) + ci) + 1u) * 96 + 16), _5307.Load4(((uint(first) + ci) + 1u) * 96 + 32), _5307.Load4(((uint(first) + ci) + 1u) * 96 + 48)));
                _5385.atlasRect = asfloat(_5307.Load4(((uint(first) + ci) + 1u) * 96 + 64));
                _5385.params = asfloat(_5307.Load4(((uint(first) + ci) + 1u) * 96 + 80));
                ShadowViewGPU param_6;
                param_6.viewProj = _5385.viewProj;
                param_6.atlasRect = _5385.atlasRect;
                param_6.params = _5385.params;
                float3 param_7 = P;
                float3 param_8 = N;
                float param_9 = L.shadow.x;
                float2 param_10 = pixel;
                _5375 = viewShadow(param_6, param_7, param_8, param_9, param_10);
            }
            else
            {
                _5375 = 1.0f;
            }
            s = lerp(s, _5375, t);
        }
    }
    else
    {
        if (type == 2u)
        {
            ShadowViewGPU _5414;
            _5414.viewProj = asfloat(uint4x4(_5307.Load4(first * 96 + 0), _5307.Load4(first * 96 + 16), _5307.Load4(first * 96 + 32), _5307.Load4(first * 96 + 48)));
            _5414.atlasRect = asfloat(_5307.Load4(first * 96 + 64));
            _5414.params = asfloat(_5307.Load4(first * 96 + 80));
            ShadowViewGPU param_11;
            param_11.viewProj = _5414.viewProj;
            param_11.atlasRect = _5414.atlasRect;
            param_11.params = _5414.params;
            float3 param_12 = P;
            float3 param_13 = N;
            float param_14 = L.shadow.x;
            float2 param_15 = pixel;
            s = viewShadow(param_11, param_12, param_13, param_14, param_15);
        }
        else
        {
            float3 param_16 = P - L.positionRange.xyz;
            ShadowViewGPU _5444;
            _5444.viewProj = asfloat(uint4x4(_5307.Load4((uint(first) + cubeFace(param_16)) * 96 + 0), _5307.Load4((uint(first) + cubeFace(param_16)) * 96 + 16), _5307.Load4((uint(first) + cubeFace(param_16)) * 96 + 32), _5307.Load4((uint(first) + cubeFace(param_16)) * 96 + 48)));
            _5444.atlasRect = asfloat(_5307.Load4((uint(first) + cubeFace(param_16)) * 96 + 64));
            _5444.params = asfloat(_5307.Load4((uint(first) + cubeFace(param_16)) * 96 + 80));
            ShadowViewGPU param_17;
            param_17.viewProj = _5444.viewProj;
            param_17.atlasRect = _5444.atlasRect;
            param_17.params = _5444.params;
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
    InstanceGPU _5751;
    _5751.model = asfloat(uint4x4(_5745.Load4(vInstance * 160 + 0), _5745.Load4(vInstance * 160 + 16), _5745.Load4(vInstance * 160 + 32), _5745.Load4(vInstance * 160 + 48)));
    _5751.normalMat = asfloat(uint4x4(_5745.Load4(vInstance * 160 + 64), _5745.Load4(vInstance * 160 + 80), _5745.Load4(vInstance * 160 + 96), _5745.Load4(vInstance * 160 + 112)));
    _5751.meta = _5745.Load4(vInstance * 160 + 128);
    _5751.lights = _5745.Load4(vInstance * 160 + 144);
    InstanceGPU I;
    I.model = _5751.model;
    I.normalMat = _5751.normalMat;
    I.meta = _5751.meta;
    I.lights = _5751.lights;
    MaterialParams _5773;
    _5773.baseColor = asfloat(_5768.Load4(I.meta.x * 96 + 0));
    _5773.emissive = asfloat(_5768.Load4(I.meta.x * 96 + 16));
    _5773.mrsn = asfloat(_5768.Load4(I.meta.x * 96 + 32));
    _5773.aoClip = asfloat(_5768.Load4(I.meta.x * 96 + 48));
    _5773.uvTransform = asfloat(_5768.Load4(I.meta.x * 96 + 64));
    _5773.flags = _5768.Load4(I.meta.x * 96 + 80);
    MaterialParams m;
    m.baseColor = _5773.baseColor;
    m.emissive = _5773.emissive;
    m.mrsn = _5773.mrsn;
    m.aoClip = _5773.aoClip;
    m.uvTransform = _5773.uvTransform;
    m.flags = _5773.flags;
    uint flags = m.flags.x;
    uint uvSets = m.flags.y;
    float2 _5816[2] = { (vUV * m.uvTransform.xy) + m.uvTransform.zw, (vUV1 * m.uvTransform.xy) + m.uvTransform.zw };
    float2 uvT[2] = _5816;
    float4 base;
    if ((flags & 512u) != 0u)
    {
        float4 wgt = tBase.Sample(clampSmp, vUV);
        wgt /= max(((wgt.x + wgt.y) + wgt.z) + wgt.w, 9.9999997473787516355514526367188e-05f).xxxx;
        float2 wq = vWorldPos.xz + _2540_f.worldOrigin.xz;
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
        float3 _6075;
        if (vUV1.y > 0.0f)
        {
            float3 param_16 = base.xyz;
            float3 param_17 = vTangent.xyz;
            float2 param_18 = vUV1;
            float param_19 = m.mrsn.y;
            float3 param_20 = vWorldPos;
            float3 param_21 = normalize(_2540_f.cameraPos.xyz - vWorldPos);
            float3 param_22 = lerp(_2540_f.groundColor.xyz, _2540_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2540_f.skyZenith.w;
            float3 _6112 = nxInterior(param_16, param_17, param_18, param_19, param_20, param_21, param_22);
            _6075 = _6112;
        }
        else
        {
            _6075 = base.xyz;
        }
        s.diffuse = _6075;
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
        float3 param_26 = normalize(_2540_f.cameraPos.xyz - vWorldPos);
        float param_27 = m.emissive.w;
        float3 param_28 = lerp(_2540_f.groundColor.xyz, _2540_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2540_f.skyZenith.w;
        float3 param_29 = m.baseColor.xyz;
        float2 param_30;
        float3 _6176 = nxRoom(tBase, smp, param_23, param_24, param_25, param_26, param_27, param_28, param_29, param_30);
        float2 tilt = param_30;
        emissive = _6176;
        base.x = 0.0f;
        base.y = 0.0f;
        base.z = 0.0f;
        N = normalize((W + (T * tilt.x)) + float3(0.0f, tilt.y, 0.0f));
    }
    if ((flags & 2048u) != 0u)
    {
        float2 fuv = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 toE = _2540_f.cameraPos.xyz - vWorldPos;
        float dist = length(toE);
        float3 V = toE / dist.xxx;
        float param_31 = m.emissive.w;
        float night = saturate(param_31);
        float y0 = max(vWorldPos.y - 5.0f, 0.0f);
        float3 T_1 = normalize(vTangent.xyz);
        float3 sky0 = lerp(_2540_f.groundColor.xyz, _2540_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2540_f.skyZenith.w;
        float2 param_32 = floor(asfloat(_5745.Load4(vInstance * 160 + 48)).xz * 0.100000001490116119384765625f);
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
        float3 li = lerp(_2540_f.groundColor.xyz, _2540_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2540_f.skyZenith.w;
        float3 R = reflect(-V, w.N);
        for (uint i = 0u; i < min(_2540_f.counts.x, 2u); i++)
        {
            float param_43 = -dot(N, asfloat(_6323.Load4(i * 80 + 16)).xyz);
            li += (asfloat(_6323.Load4(i * 80 + 32)).xyz * (saturate(param_43) * 0.3183098733425140380859375f));
        }
        float param_44 = dot(N, V);
        float NoV = saturate(param_44);
        float fr = 1.0f - NoV;
        fr = (((fr * fr) * fr) * fr) * fr;
        float F = w.f0 + ((1.0f - w.f0) * fr);
        float param_45 = R.y;
        float3 skyR = lerp(_2540_f.skyHorizon.xyz, _2540_f.skyZenith.xyz, saturate(param_45).xxx) * _2540_f.skyZenith.w;
        float param_46 = dot(R, _2540_f.sunDir.xyz);
        float sg = saturate(param_46);
        sg *= sg;
        sg *= sg;
        sg *= sg;
        skyR += (_2540_f.sunColor.xyz * ((0.0500000007450580596923828125f * sg) + (0.550000011920928955078125f * pow(sg, 40.0f))));
        float3 _6419;
        if (dist < 420.0f)
        {
            float3 param_47 = vWorldPos;
            float3 param_48 = R;
            float param_49 = night;
            float3 param_50 = skyR;
            float3 param_51 = sky0;
            float param_52 = smoothstep(30.0f, 200.0f, dist);
            _6419 = cityMirror(param_47, param_48, param_49, param_50, param_51, param_52);
        }
        else
        {
            float param_53 = 1.0f - (R.y * 2.0f);
            _6419 = lerp(skyR, sky0 * 0.4000000059604644775390625f, (0.449999988079071044921875f * saturate(param_53)).xxx);
        }
        float3 mirror = _6419;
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
        float near = 1.0f - smoothstep(12.0f, 70.0f, length(vWorldPos - _2540_f.cameraPos.xyz));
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
    if (_2540_f.aoParams.x > 0.5f)
    {
        ao *= tSSAO.Sample(clampSmp, gl_FragCoord.xy * _2540_f.renderParams.xy).x;
    }
    if ((flags & 256u) != 0u)
    {
        float tm = _2540_f.cameraParams.y;
        float2 wp = vWorldPos.xz;
        float camDist = length(vWorldPos - _2540_f.cameraPos.xyz);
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
            float4 rp = _2540_f.waterRipples[ri];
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
        float3 _6943 = nt;
        float2 _6945 = _6943.xy * m.mrsn.w;
        nt.x = _6945.x;
        nt.y = _6945.y;
        float3 T_2 = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        float3 B = cross(N, T_2) * vTangent.w;
        N = normalize(((T_2 * nt.x) + (B * nt.y)) + (N * nt.z));
    }
    int fx = 0;
    if ((flags & 8192u) != 0u)
    {
        fx = int((m.aoClip.z * 32.0f) + 0.5f);
        float4x4 M = I.model;
        float3 d_1 = vWorldPos - M[3].xyz;
        float3 l = float3(length(M[0].xyz), length(M[1].xyz), length(M[2].xyz));
        float3 Vv = normalize(_2540_f.cameraPos.xyz - vWorldPos);
        float3 Ng = normalize(vNormal);
        if (!frontFacing)
        {
            Ng = -Ng;
        }
        float3x3 A = float3x3(float3(M[0].xyz / l.x.xxx), float3(M[1].xyz / l.y.xxx), float3(M[2].xyz / l.z.xxx));
        float3 o = float3(dot(d_1, A[0]), dot(d_1, A[1]), dot(d_1, A[2]));
        float3 on = float3(dot(Ng, A[0]), dot(Ng, A[1]), dot(Ng, A[2]));
        bool lies = (fx >= 14) && (fx <= 16);
        bool3 _7109 = lies.xxx;
        int param_69 = fx;
        float3 param_70 = o;
        float3 param_71 = float3(_7109.x ? Ng.x : on.x, _7109.y ? Ng.y : on.y, _7109.z ? Ng.z : on.z);
        float3 param_72 = vWorldPos;
        float3 param_73 = Vv;
        float3 param_74 = _2540_f.sunDir.xyz;
        float2 param_75 = vUV;
        float3 param_76 = m.baseColor.xyz;
        float3 param_77 = m.emissive.xyz;
        float param_78 = (_2540_f.cameraParams.y * m.aoClip.w) * 2.0f;
        float param_79 = exp2((asfloat(m.flags.z) - 0.5f) * 4.0f);
        float param_80 = asfloat(m.flags.w) * 2.0f;
        float3 param_81 = N;
        float3 param_82 = base.xyz;
        float param_83 = metallic;
        float param_84 = roughness;
        float3 param_85 = emissive;
        float param_86 = s.alpha;
        nxEffect(param_69, param_70, param_71, param_72, param_73, param_74, param_75, param_76, param_77, param_78, param_79, param_80, param_81, param_82, param_83, param_84, param_85, param_86);
        N = param_81;
        base.x = param_82.x;
        base.y = param_82.y;
        base.z = param_82.z;
        metallic = param_83;
        roughness = param_84;
        emissive = param_85;
        s.alpha = param_86;
        roughness = max(roughness, 0.04500000178813934326171875f);
    }
    float cnight = 0.0f;
    float wet = 0.0f;
    float soaked = _2540_f.renderParams.z;
    float rain = _2540_f.renderParams.w;
    float2 rings = 0.0f.xx;
    float3 bounce = 0.0f.xxx;
    bool street = (flags & 4096u) != 0u;
    if (street)
    {
        float param_87 = (m.emissive.w - 0.60000002384185791015625f) * 2.5f;
        cnight = saturate(param_87);
        float dist_1 = length(_2540_f.cameraPos.xyz - vWorldPos);
        bool _7217 = dist_1 < 220.0f;
        bool _7223;
        if (_7217)
        {
            _7223 = vWorldPos.y < 9.0f;
        }
        else
        {
            _7223 = _7217;
        }
        bool _7229;
        if (_7223)
        {
            _7229 = vWorldPos.y > (-1.0f);
        }
        else
        {
            _7229 = _7223;
        }
        float4 _7230;
        if (_7229)
        {
            float3 param_88 = vWorldPos;
            float param_89 = cnight;
            _7230 = cityFoot(param_88, param_89);
        }
        else
        {
            _7230 = float4(0.0f, 0.0f, 0.0f, 1.0f);
        }
        float4 foot = _7230;
        if (vNormal.y > 0.699999988079071044921875f)
        {
            bounce = foot.xyz * 0.62000000476837158203125f;
            ao *= foot.w;
            float2 q = vWorldPos.xz;
            float2 param_90 = q * 0.12999999523162841796875f;
            float2 param_91 = (q * 0.4699999988079071044921875f) + 9.0f.xx;
            float2 param_92 = q * 1.89999997615814208984375f;
            float n = (cnoise(param_90) + (0.449999988079071044921875f * cnoise(param_91))) + (0.1599999964237213134765625f * cnoise(param_92));
            wet = (smoothstep(lerp(0.800000011920928955078125f, 0.5f, soaked), lerp(0.980000019073486328125f, 0.86000001430511474609375f, soaked), n) * max(lerp(0.550000011920928955078125f, 1.0f, cnight), soaked)) * (1.0f - smoothstep(160.0f, 260.0f, dist_1));
            N = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), (0.939999997615814208984375f * wet).xxx));
            float4 _7308 = base;
            float3 _7310 = _7308.xyz * (((1.0f - (0.449999988079071044921875f * wet)) - (0.119999997317790985107421875f * cnight)) * (1.0f - (0.300000011920928955078125f * soaked)));
            base.x = _7310.x;
            base.y = _7310.y;
            base.z = _7310.z;
            if ((rain > 0.0f) && (dist_1 < 30.0f))
            {
                float2 param_93 = q;
                float param_94 = _2540_f.cameraParams.y;
                float param_95 = 0.25f + (0.550000011920928955078125f * rain);
                rings = cityDrops(param_93, param_94, param_95) * ((0.3499999940395355224609375f + (0.64999997615814208984375f * wet)) * (1.0f - (dist_1 / 30.0f)));
                N = normalize(N + (float3(rings.x, 0.0f, rings.y) * 0.449999988079071044921875f));
            }
        }
        else
        {
            float2 param_96 = floor(vWorldPos.xz * 0.0199999995529651641845703125f) + 3.0f.xx;
            float param_97 = ch1(param_96);
            bounce = cityNeon(param_97) * ((cnight * 0.20000000298023223876953125f) * exp((-abs(vWorldPos.y - 5.0f)) * 0.2199999988079071044921875f));
        }
    }
    float2 suv0 = uvT[(uvSets >> 5u) & 1u];
    s.N = N;
    s.roughness = roughness;
    float3 P = vWorldPos;
    float3 V_1 = normalize(_2540_f.cameraPos.xyz - P);
    float NoV_1 = max(dot(N, V_1), 9.9999997473787516355514526367188e-05f);
    float a = roughness * roughness;
    float3 f0 = lerp((0.07999999821186065673828125f * m.mrsn.z).xxx, base.xyz, metallic.xxx);
    float3 diffuseColor = base.xyz * (1.0f - metallic);
    float2 dfg = tDFG.SampleLevel(clampSmp, float2(NoV_1, roughness), 0.0f).xy;
    float3 energyComp = 1.0f.xxx + (f0 * ((1.0f / max(dfg.x + dfg.y, 0.001000000047497451305389404296875f)) - 1.0f));
    float3 param_98 = (f0 * dfg.x) + dfg.y.xxx;
    float param_99 = luminance(param_98) * (1.0f - roughness);
    s.reflectivity = saturate(param_99);
    if ((flags & 256u) != 0u)
    {
        float fr_1 = pow(1.0f - NoV_1, 4.0f);
        float param_100 = lerp(s.alpha, 1.0f, fr_1);
        s.alpha = saturate(param_100);
        s.reflectivity = max(s.reflectivity, lerp(0.25f, 0.89999997615814208984375f, fr_1));
    }
    float3 dif = 0.0f.xxx;
    float3 spe = 0.0f.xxx;
    float2 pixel = gl_FragCoord.xy;
    LightGPU L;
    for (uint i_1 = 0u; i_1 < _2540_f.counts.x; i_1++)
    {
        LightGPU _7497;
        _7497.positionRange = asfloat(_6323.Load4(i_1 * 80 + 0));
        _7497.directionType = asfloat(_6323.Load4(i_1 * 80 + 16));
        _7497.color = asfloat(_6323.Load4(i_1 * 80 + 32));
        _7497.spot = asfloat(_6323.Load4(i_1 * 80 + 48));
        _7497.shadow = asfloat(_6323.Load4(i_1 * 80 + 64));
        L.positionRange = _7497.positionRange;
        L.directionType = _7497.directionType;
        L.color = _7497.color;
        L.spot = _7497.spot;
        L.shadow = _7497.shadow;
        LightGPU param_101 = L;
        float3 param_102 = P;
        float3 param_103 = N;
        float param_104 = vViewDepth;
        float2 param_105 = pixel;
        float sh = lightShadow(param_101, param_102, param_103, param_104, param_105);
        if (sh > 0.0f)
        {
            float3 Ls = -L.directionType.xyz;
            bool _7532 = _2540_f.sunDir.w > 0.0f;
            bool _7542;
            if (_7532)
            {
                _7542 = dot(Ls, _2540_f.sunDir.xyz) > 0.99989998340606689453125f;
            }
            else
            {
                _7542 = _7532;
            }
            if (_7542)
            {
                float sr = 0.0046999999321997165679931640625f * max(_2540_f.sunDir.w, 0.100000001490116119384765625f);
                float3 Rr = reflect(-V_1, N);
                float3 cr = (Rr * dot(Ls, Rr)) - Ls;
                float param_106 = sr / max(length(cr), 9.9999997473787516355514526367188e-06f);
                float3 Lc = normalize(Ls + (cr * saturate(param_106)));
                float param_107 = a + sr;
                float ap = saturate(param_107);
                float norm = (a / ap) * (a / ap);
                float3 sp = 0.0f.xxx;
                float3 d0 = 0.0f.xxx;
                float3 s1 = 0.0f.xxx;
                float3 param_108 = Ls;
                float3 param_109 = L.color.xyz * sh;
                float3 param_110 = N;
                float3 param_111 = V_1;
                float param_112 = NoV_1;
                float param_113 = a;
                float3 param_114 = f0;
                float3 param_115 = diffuseColor;
                float3 param_116 = dif;
                float3 param_117 = sp;
                addLight(param_108, param_109, param_110, param_111, param_112, param_113, param_114, param_115, param_116, param_117);
                dif = param_116;
                sp = param_117;
                float3 param_118 = Lc;
                float3 param_119 = L.color.xyz * sh;
                float3 param_120 = N;
                float3 param_121 = V_1;
                float param_122 = NoV_1;
                float param_123 = a;
                float3 param_124 = f0;
                float3 param_125 = diffuseColor;
                float3 param_126 = d0;
                float3 param_127 = s1;
                addLight(param_118, param_119, param_120, param_121, param_122, param_123, param_124, param_125, param_126, param_127);
                d0 = param_126;
                s1 = param_127;
                spe += (s1 * norm);
            }
            else
            {
                float3 param_128 = Ls;
                float3 param_129 = L.color.xyz * sh;
                float3 param_130 = N;
                float3 param_131 = V_1;
                float param_132 = NoV_1;
                float param_133 = a;
                float3 param_134 = f0;
                float3 param_135 = diffuseColor;
                float3 param_136 = dif;
                float3 param_137 = spe;
                addLight(param_128, param_129, param_130, param_131, param_132, param_133, param_134, param_135, param_136, param_137);
                dif = param_136;
                spe = param_137;
            }
        }
    }
    uint localCount = I.meta.z & 255u;
    LightGPU L_1;
    for (uint k_1 = 0u; k_1 < localCount; k_1++)
    {
        uint idx = (I.lights[k_1 >> uint(2)] >> ((k_1 & 3u) * 8u)) & 255u;
        LightGPU _7710;
        _7710.positionRange = asfloat(_6323.Load4(idx * 80 + 0));
        _7710.directionType = asfloat(_6323.Load4(idx * 80 + 16));
        _7710.color = asfloat(_6323.Load4(idx * 80 + 32));
        _7710.spot = asfloat(_6323.Load4(idx * 80 + 48));
        _7710.shadow = asfloat(_6323.Load4(idx * 80 + 64));
        L_1.positionRange = _7710.positionRange;
        L_1.directionType = _7710.directionType;
        L_1.color = _7710.color;
        L_1.spot = _7710.spot;
        L_1.shadow = _7710.shadow;
        float3 toL = L_1.positionRange.xyz - P;
        float d_2 = length(toL);
        float3 Ld = toL / max(d_2, 9.9999997473787516355514526367188e-05f).xxx;
        float param_138 = d_2;
        float param_139 = L_1.positionRange.w;
        float att = distanceAttenuation(param_138, param_139);
        if (uint(L_1.directionType.w) == 2u)
        {
            float param_140 = dot(-Ld, L_1.directionType.xyz);
            float param_141 = L_1.spot.x;
            float param_142 = L_1.spot.y;
            att *= spotAttenuation(param_140, param_141, param_142);
        }
        if (att <= 0.0f)
        {
            continue;
        }
        LightGPU param_143 = L_1;
        float3 param_144 = P;
        float3 param_145 = N;
        float param_146 = vViewDepth;
        float2 param_147 = pixel;
        float sh_1 = lightShadow(param_143, param_144, param_145, param_146, param_147);
        float3 param_148 = Ld;
        float3 param_149 = (L_1.color.xyz * att) * sh_1;
        float3 param_150 = N;
        float3 param_151 = V_1;
        float param_152 = NoV_1;
        float param_153 = a;
        float3 param_154 = f0;
        float3 param_155 = diffuseColor;
        float3 param_156 = dif;
        float3 param_157 = spe;
        addLight(param_148, param_149, param_150, param_151, param_152, param_153, param_154, param_155, param_156, param_157);
        dif = param_156;
        spe = param_157;
    }
    spe *= energyComp;
    if (fx == 9)
    {
        float3 _7824;
        if (_2540_f.counts.x > 0u)
        {
            _7824 = asfloat(_6323.Load4(32)).xyz;
        }
        else
        {
            _7824 = 1.0f.xxx;
        }
        float3 sunRad = _7824;
        float3 param_158 = dif;
        float3 param_159 = diffuseColor * sunRad;
        float lit = luminance(param_158) / max(luminance(param_159) / 3.1415927410125732421875f, 9.9999997473787516355514526367188e-05f);
        float w_1 = 0.02999999932944774627685546875f;
        float tone = (0.300000011920928955078125f + (0.319999992847442626953125f * smoothstep(0.119999997317790985107421875f - w_1, 0.119999997317790985107421875f + w_1, lit))) + (0.37999999523162841796875f * smoothstep(0.519999980926513671875f - w_1, 0.519999980926513671875f + w_1, lit));
        dif = (diffuseColor * sunRad) * (tone / 3.1415927410125732421875f);
        float param_160 = dot(N, normalize(V_1 + _2540_f.sunDir.xyz));
        spe = ((1.0f.xxx * smoothstep(0.959999978542327880859375f, 0.97500002384185791015625f, pow(saturate(param_160), 6.0f))) * 0.5f) * step(0.5f, lit);
        float ink = smoothstep(0.23999999463558197021484375f, 0.300000011920928955078125f, NoV_1);
        dif *= ink;
        diffuseColor *= lerp(0.1500000059604644775390625f, 0.3499999940395355224609375f, ink);
    }
    float3 R_1 = reflect(-V_1, N);
    float probeMips = _2540_f.groundColor.w;
    float3 prefiltered;
    float3 irradiance;
    if (probeMips > 0.0f)
    {
        uint probe = (I.meta.z >> uint(8)) & 255u;
        float intensity = _2540_f.aoParams.z;
        if (probe != 255u)
        {
            ProbeGPU _7929;
            _7929.position = asfloat(_7925.Load4(probe * 48 + 0));
            _7929.boxMin = asfloat(_7925.Load4(probe * 48 + 16));
            _7929.boxMax = asfloat(_7925.Load4(probe * 48 + 32));
            ProbeGPU p;
            p.position = _7929.position;
            p.boxMin = _7929.boxMin;
            p.boxMax = _7929.boxMax;
            float mips = p.boxMin.w;
            float3 param_161 = P;
            float3 param_162 = R_1;
            ProbeGPU param_163 = p;
            prefiltered = tLocalProbe.SampleLevel(clampSmp, boxProject(param_161, param_162, param_163), roughness * (mips - 1.0f)).xyz * p.position.w;
            float3 param_164 = P;
            float3 param_165 = N;
            ProbeGPU param_166 = p;
            irradiance = tLocalProbe.SampleLevel(clampSmp, boxProject(param_164, param_165, param_166), mips - 1.0f).xyz * p.position.w;
        }
        else
        {
            prefiltered = tSkyProbe.SampleLevel(clampSmp, R_1, roughness * (probeMips - 1.0f)).xyz;
            irradiance = tSkyProbe.SampleLevel(clampSmp, N, probeMips - 1.0f).xyz;
        }
        prefiltered *= (intensity * _2540_f.skyZenith.w);
        irradiance *= (intensity * _2540_f.skyZenith.w);
    }
    else
    {
        irradiance = lerp(_2540_f.groundColor.xyz, _2540_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _2540_f.skyZenith.w;
        float param_167 = R_1.y;
        float param_168 = 0.5f + (R_1.y * 2.0f);
        prefiltered = lerp(_2540_f.groundColor.xyz, lerp(_2540_f.skyHorizon.xyz, _2540_f.skyZenith.xyz, saturate(param_167).xxx), saturate(param_168).xxx) * _2540_f.skyZenith.w;
    }
    float param_169 = (pow(NoV_1 + ao, exp2(((-16.0f) * a) - 1.0f)) - 1.0f) + ao;
    float specAO = lerp(1.0f, saturate(param_169), _2540_f.aoParams.y);
    s.diffuse = dif + ((diffuseColor * irradiance) * ao);
    s.specular = (spe + (((prefiltered * ((f0 * dfg.x) + dfg.y.xxx)) * energyComp) * specAO)) + emissive;
    if (((((fx == 3) || (fx == 4)) || (fx == 8)) || (fx == 21)) || (fx == 23))
    {
        s.specular = emissive;
        s.diffuse *= 0.0f;
    }
    if (street)
    {
        bool ground = vNormal.y > 0.699999988079071044921875f;
        bool _8131 = !ground;
        bool _8137;
        if (_8131)
        {
            _8137 = m.emissive.x > 0.0f;
        }
        else
        {
            _8137 = _8131;
        }
        bool _8191;
        if (_8137)
        {
            bool _8143 = suv0.y < 0.3125f;
            bool _8163;
            if (!_8143)
            {
                bool _8150 = suv0.y < 0.625f;
                bool _8156;
                if (_8150)
                {
                    _8156 = suv0.x > 0.5f;
                }
                else
                {
                    _8156 = _8150;
                }
                bool _8162;
                if (_8156)
                {
                    _8162 = suv0.x < 0.75f;
                }
                else
                {
                    _8162 = _8156;
                }
                _8163 = _8162;
            }
            else
            {
                _8163 = _8143;
            }
            bool _8190;
            if (!_8163)
            {
                bool _8169 = suv0.y > 0.75f;
                bool _8176;
                if (_8169)
                {
                    _8176 = suv0.y < 0.875f;
                }
                else
                {
                    _8176 = _8169;
                }
                bool _8183;
                if (_8176)
                {
                    _8183 = suv0.x > 0.4375f;
                }
                else
                {
                    _8183 = _8176;
                }
                bool _8189;
                if (_8183)
                {
                    _8189 = suv0.x < 0.625f;
                }
                else
                {
                    _8189 = _8183;
                }
                _8190 = _8189;
            }
            else
            {
                _8190 = _8163;
            }
            _8191 = _8190;
        }
        else
        {
            _8191 = _8137;
        }
        bool pane = _8191;
        float _8194;
        if (ground)
        {
            _8194 = max(wet, max(0.300000011920928955078125f * cnight, 0.519999980926513671875f * soaked));
        }
        else
        {
            _8194 = 0.0f;
        }
        float film = _8194;
        s.diffuse += (diffuseColor * bounce);
        if (pane || (film > 0.0199999995529651641845703125f))
        {
            float3 _8221;
            if (ground)
            {
                _8221 = normalize(lerp(N, float3(0.0f, 1.0f, 0.0f), 0.75f.xxx) + (float3(rings.x, 0.0f, rings.y) * 0.100000001490116119384765625f));
            }
            else
            {
                _8221 = normalize(vNormal);
            }
            float3 M_1 = _8221;
            float3 Q = reflect(-V_1, M_1);
            float _8245;
            if (ground)
            {
                _8245 = max(Q.y, 0.0199999995529651641845703125f);
            }
            else
            {
                _8245 = Q.y;
            }
            Q.y = _8245;
            float param_170 = dot(M_1, V_1);
            float c = 1.0f - saturate(param_170);
            float c2 = c * c;
            float F_1 = (ground ? 0.02999999932944774627685546875f : 0.04500000178813934326171875f) + (((0.949999988079071044921875f * c2) * c2) * c);
            float3 param_171 = Q;
            float _8297;
            if (ground)
            {
                _8297 = lerp(1.0f, 0.25f, wet);
            }
            else
            {
                _8297 = 0.0f;
            }
            float3 param_172 = P + (M_1 * 0.0500000007450580596923828125f);
            float3 param_173 = Q;
            float param_174 = cnight;
            float3 param_175 = nxSky(param_171);
            float3 param_176 = lerp(_2540_f.groundColor.xyz, _2540_f.skyHorizon.xyz, 0.699999988079071044921875f.xxx) * _2540_f.skyZenith.w;
            float param_177 = _8297;
            float3 seen = cityMirror(param_172, param_173, param_174, param_175, param_176, param_177);
            F_1 *= (ground ? film : 1.0f);
            s.diffuse *= (1.0f - F_1);
            s.specular = (s.specular * (1.0f - F_1)) + (seen * F_1);
        }
    }
    bool _8336 = (flags & 256u) == 0u;
    bool _8343;
    if (_8336)
    {
        _8343 = _2540_f.waterCaustics.x > 0.5f;
    }
    else
    {
        _8343 = _8336;
    }
    bool _8351;
    if (_8343)
    {
        _8351 = P.y < _2540_f.waterCaustics.y;
    }
    else
    {
        _8351 = _8343;
    }
    if (_8351)
    {
        float wd = _2540_f.waterCaustics.y - P.y;
        float tc = _2540_f.cameraParams.y * 0.60000002384185791015625f;
        float2 cp = P.xz * 0.699999988079071044921875f;
        float2 param_178 = ((P.xz * 0.800000011920928955078125f) + (_2540_f.worldOrigin.xz * 0.800000011920928955078125f)) + (float2(0.5f, 0.3499999940395355224609375f) * tc);
        float c1 = cnoise(param_178);
        float2 param_179 = ((P.xz * 1.25f) + (_2540_f.worldOrigin.xz * 1.25f)) - (float2(0.4000000059604644775390625f, 0.60000002384185791015625f) * tc);
        float c2_1 = cnoise(param_179);
        float param_180 = N.y;
        float param_181 = _2540_f.sunDir.y * 2.0f;
        float caus = ((((pow(1.0f - abs((c1 + c2_1) - 1.0f), 14.0f) * 1.7999999523162841796875f) * exp((-wd) * 0.300000011920928955078125f)) * smoothstep(0.0f, 0.25f, wd)) * saturate(param_180)) * saturate(param_181);
        s.diffuse += (((((diffuseColor * _2540_f.sunColor.xyz) * caus) * _2540_f.waterCaustics.z) * ao) * (1.0f - smoothstep(25.0f, 110.0f, length(P - _2540_f.cameraPos.xyz))));
    }
    if ((flags & 256u) != 0u)
    {
        float2 suv = gl_FragCoord.xy * _2540_f.renderParams.xy;
        float2 dN = N.xz - normalize(vNormal).xz;
        float fr_2 = pow(1.0f - NoV_1, 4.0f);
        float F_2 = lerp(0.0199999995529651641845703125f, 0.85000002384185791015625f, fr_2);
        float3 refl = prefiltered;
        if (_2540_f.waterParams.x > 0.5f)
        {
            float2 param_182 = suv + (dN * 0.5f);
            float param_183 = _2540_f.waterParams.z;
            refl = lerp(refl, tPlanar.Sample(clampSmp, saturate(param_182)).xyz, saturate(param_183).xxx);
        }
        s.specular = (spe + (((refl * F_2) * energyComp) * specAO)) + emissive;
        if (_2540_f.waterParams.y > 0.5f)
        {
            float2 param_184 = suv + ((dN * _2540_f.waterParams.w) * 10.0f);
            float3 seen_1 = tRefract.Sample(clampSmp, saturate(param_184)).xyz;
            float param_185 = s.alpha;
            s.diffuse = lerp(seen_1, s.diffuse, saturate(param_185).xxx) * (1.0f - F_2);
            s.alpha = 1.0f;
        }
        float steep = 1.0f - normalize(vNormal).y;
        float2 fp = (vWorldPos.xz * 3.099999904632568359375f) + (float2(0.4000000059604644775390625f, 0.300000011920928955078125f) * _2540_f.cameraParams.y);
        float breakup = 0.550000011920928955078125f + ((0.449999988079071044921875f * sin(fp.x)) * sin((fp.y * 1.2999999523162841796875f) + (fp.x * 0.5f)));
        float param_186 = (length(vWorldPos - _2540_f.cameraPos.xyz) - 40.0f) / 120.0f;
        float foam = (smoothstep(0.2199999988079071044921875f, 0.449999988079071044921875f, steep) * breakup) * (1.0f - saturate(param_186));
        float3 shore = tAO.Sample(clampSmp, vUV).xyz;
        bool _8609 = shore.z < 0.980000019073486328125f;
        bool _8616;
        if (_8609)
        {
            _8616 = shore.x < 0.9900000095367431640625f;
        }
        else
        {
            _8616 = _8609;
        }
        if (_8616)
        {
            float deep = shore.x * 8.0f;
            float wide = max(shore.z * 8.0f, 0.0500000007450580596923828125f);
            float tm_1 = _2540_f.cameraParams.y;
            float far = smoothstep(60.0f, 420.0f, length(vWorldPos - _2540_f.cameraPos.xyz));
            float2 q_1 = vWorldPos.xz + _2540_f.worldOrigin.xz;
            float2 param_187 = (q_1 * 0.550000011920928955078125f) + (float2(0.100000001490116119384765625f, 0.0599999986588954925537109375f) * tm_1);
            float n1 = lerp(cnoise(param_187), 0.5f, far);
            float2 param_188 = (q_1 * 1.35000002384185791015625f) - (float2(0.119999997317790985107421875f, 0.17000000178813934326171875f) * tm_1);
            float n2 = cnoise(param_188);
            float2 param_189 = ((q_1 * 0.20999999344348907470703125f) + 11.0f.xx) + (tm_1 * 0.0500000007450580596923828125f).xx;
            float n3 = cnoise(param_189);
            float web = lerp(smoothstep(0.0500000007450580596923828125f + (0.2199999988079071044921875f * n3), 0.0f, abs((n1 + n2) - 1.0f)), 0.3499999940395355224609375f, far);
            float rim = smoothstep(wide * 0.449999988079071044921875f, 0.0f, deep + (((n1 - 0.5f) * wide) * 0.3499999940395355224609375f));
            float roll = (smoothstep(0.7200000286102294921875f, 1.0f, sin((((deep / wide) * 7.0f) + (tm_1 * 0.800000011920928955078125f)) + ((n1 - 0.5f) * 3.0f))) * smoothstep(wide * 1.7000000476837158203125f, wide * 0.300000011920928955078125f, deep)) * lerp(smoothstep(0.3499999940395355224609375f, 0.64999997615814208984375f, n2), 0.5f, far);
            float param_190 = ((rim * (0.449999988079071044921875f + (0.550000011920928955078125f * web))) + (roll * 0.699999988079071044921875f)) + ((smoothstep(wide * 1.39999997615814208984375f, 0.0f, deep) * web) * 0.3499999940395355224609375f);
            foam = max(foam, shore.y * saturate(param_190));
            float param_191 = foam;
            s.alpha = max(s.alpha, saturate(param_191));
        }
        float3 white = irradiance;
        for (uint i_2 = 0u; i_2 < min(_2540_f.counts.x, 2u); i_2++)
        {
            float param_192 = -asfloat(_6323.Load(i_2 * 80 + 20));
            white += (asfloat(_6323.Load4(i_2 * 80 + 32)).xyz * (saturate(param_192) / 3.1415927410125732421875f));
        }
        float param_193 = foam;
        s.diffuse = lerp(s.diffuse, float3(0.86000001430511474609375f, 0.89999997615814208984375f, 0.920000016689300537109375f) * white, (saturate(param_193) * 0.920000016689300537109375f).xxx);
        float param_194 = foam;
        s.specular *= (1.0f - (0.800000011920928955078125f * saturate(param_194)));
    }
    return s;
}

float3 applyFog(float3 color, float3 P, float alpha)
{
    float density = _2540_f.fogColor.w;
    if (density <= 0.0f)
    {
        return color;
    }
    float3 V = P - _2540_f.cameraPos.xyz;
    float dist = length(V);
    float d = max(0.0f, dist - _2540_f.fogParams.z);
    if (d <= 0.0f)
    {
        return color;
    }
    float k = max(_2540_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
    float h0 = _2540_f.cameraPos.y - _2540_f.fogParams.y;
    float h1 = P.y - _2540_f.fogParams.y;
    float dh = k * (h1 - h0);
    float _2601;
    if (abs(dh) > 9.9999997473787516355514526367188e-05f)
    {
        _2601 = (exp((-k) * h0) - exp((-k) * h1)) / dh;
    }
    else
    {
        _2601 = exp((-k) * h0);
    }
    float fh = _2601;
    float amount = min(1.0f - exp(((-density) * d) * max(fh, 0.0f)), _2540_f.fogParams.w);
    float param = dot(V / max(dist, 9.9999997473787516355514526367188e-05f).xxx, _2540_f.sunDir.xyz);
    float3 fogC = _2540_f.fogColor.xyz + ((_2540_f.sunColor.xyz * pow(saturate(param), 8.0f)) * 0.1500000059604644775390625f);
    return lerp(color, fogC * alpha, amount.xxx);
}

float2 octEncode(inout float3 n)
{
    n /= ((abs(n.x) + abs(n.y)) + abs(n.z)).xxx;
    float2 _507;
    if (n.z >= 0.0f)
    {
        _507 = n.xy;
    }
    else
    {
        bool2 _523 = bool2(n.xy.x >= 0.0f.xx.x, n.xy.y >= 0.0f.xx.y);
        _507 = (1.0f.xx - abs(n.yx)) * float2(_523.x ? 1.0f.xx.x : (-1.0f).xx.x, _523.y ? 1.0f.xx.y : (-1.0f).xx.y);
    }
    float2 e = _507;
    return (e * 0.5f) + 0.5f.xx;
}

void frag_main()
{
    nxFadeDiscard();
    bool param = gl_FrontFacing;
    Shaded s = shadeSurface(param);
    if (s.alpha < asfloat(_5768.Load(_5745.Load(vInstance * 160 + 128) * 96 + 52)))
    {
        discard;
    }
    float3 param_1 = s.diffuse + s.specular;
    float3 param_2 = vWorldPos;
    float param_3 = 1.0f;
    outColor = float4(applyFog(param_1, param_2, param_3), 1.0f);
    float3 param_4 = s.N;
    float2 _8889 = octEncode(param_4);
    outGBuffer = float4(_8889, s.roughness, s.reflectivity);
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
