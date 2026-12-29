// Made by tools/shaders/build_metal.py from shaders/glsl/scene_lite.frag NX_CITY. Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct Facade
{
    float3 color;
    float glass;
    float3 N;
    float f0;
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
    float4 worldOrigin;
    float4 walkers[4];
};

struct NxFrameBlock
{
    FrameUniforms f;
};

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

struct fs_lite_city_out
{
    float4 outColor [[color(0)]];
};

struct fs_lite_city_in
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
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

static inline __attribute__((always_inline))
float ch1(thread const float2& p)
{
    float3 q = fract(p.xyx * 0.103100001811981201171875);
    q += float3(dot(q, q.yzx + float3(33.3300018310546875)));
    return fract((q.x + q.y) * q.z);
}

static inline __attribute__((always_inline))
float2 ch2(thread const float2& p)
{
    float3 q = fract(p.xyx * float3(0.103100001811981201171875, 0.10300000011920928955078125, 0.097300000488758087158203125));
    q += float3(dot(q, q.yzx + float3(33.3300018310546875)));
    return fract((q.xx + q.yz) * q.zy);
}

static inline __attribute__((always_inline))
float3 cityNeon(thread const float& h)
{
    float3 _793;
    if (h < 0.3400000035762786865234375)
    {
        _793 = float3(0.07999999821186065673828125, 0.800000011920928955078125, 1.0);
    }
    else
    {
        float3 _802;
        if (h < 0.680000007152557373046875)
        {
            _802 = float3(1.0, 0.070000000298023223876953125, 0.4799999892711639404296875);
        }
        else
        {
            _802 = select(float3(0.4199999868869781494140625, 0.1599999964237213134765625, 1.0), float3(1.0, 0.449999988079071044921875, 0.07999999821186065673828125), bool3(h < 0.85000002384185791015625));
        }
        _793 = _802;
    }
    return _793;
}

static inline __attribute__((always_inline))
Facade cityFacade(texture2d<float> maskT, sampler smp, thread const float2& uv, thread const float3& P, thread const float3& N, thread const float3& T, thread const float3& V, thread const float& seed, thread const float& warm, thread const float& coat, thread const float& night, thread const float3& sky)
{
    float2 c = uv * float2(8.0, 16.0);
    float2 cell = floor(c);
    float2 p = c - cell;
    float fw = fast::max(length(dfdx(c)), length(dfdy(c)));
    float melt = smoothstep(0.449999988079071044921875, 1.2999999523162841796875, fw);
    float3 mk = maskT.sample(smp, uv).xyz;
    float face = floor(dot(N.xz, float2(3.0, 7.0)) + 0.5);
    float2 key = float2(cell.y + (seed * 91.0), (face * 13.0) + (seed * 37.0));
    float2 param = key;
    float hr = ch1(param);
    float run = 1.0 + floor(hr * 3.9900000095367431640625);
    float grp = floor((cell.x + floor(hr * 7.0)) / run);
    float2 param_1 = float2((grp * 7.0) + face, cell.y) + float2(seed * 211.0);
    float2 h = ch2(param_1);
    float2 param_2 = ((cell * float2(1.0, 3.0)) + float2(seed * 97.0)) + float2(face);
    float2 hp = ch2(param_2);
    float2 param_3 = float2(floor(cell.y / 6.0), (seed * 53.0) + face);
    float share = mix(0.3400000035762786865234375, 0.4199999868869781494140625, warm) * (0.550000011920928955078125 + (0.89999997615814208984375 * ch1(param_3)));
    float lit = (step(1.0 - share, h.x) * (0.449999988079071044921875 + (0.75 * h.y))) * step(0.100000001490116119384765625, hp.x);
    bool flat_ = ((hp.y * 0.3499999940395355224609375) + (h.y * 0.64999997615814208984375)) < warm;
    float3 _1839;
    if (flat_)
    {
        _1839 = mix(float3(1.0, 0.550000011920928955078125, 0.2199999988079071044921875), float3(1.0, 0.7599999904632568359375, 0.4600000083446502685546875), float3(hp.x));
    }
    else
    {
        _1839 = mix(float3(0.4199999868869781494140625, 0.800000011920928955078125, 1.0), float3(0.86000001430511474609375, 0.949999988079071044921875, 1.0), float3(hp.x));
    }
    float3 col = _1839;
    float party = (P.y < 46.0) ? 0.1599999964237213134765625 : 0.0350000001490116119384765625;
    if (hp.y > (1.0 - party))
    {
        float param_4 = hp.x;
        col = cityNeon(param_4);
    }
    Facade o;
    o.glass = mk.x;
    o.N = (N + (T * ((hp.x - 0.5) * 0.02999999932944774627685546875))) + float3(0.0, (hp.y - 0.5) * 0.0240000002086162567138671875, 0.0);
    o.f0 = coat;
    float3 room;
    if (fw < 0.300000011920928955078125)
    {
        float3 d = float3((-dot(V, T)) / 3.2000000476837158203125, V.y / 3.599999904632568359375, fast::max(dot(V, N), 0.0500000007450580596923828125) / 4.599999904632568359375);
        float3 _1916 = d;
        float3 _1918 = d;
        float2 _1922 = select(_1916.xy, float2(9.9999997473787516355514526367188e-06), abs(_1918.xy) < float2(9.9999997473787516355514526367188e-06));
        d.x = _1922.x;
        d.y = _1922.y;
        float2 q = (step(float2(0.0), d.xy) - p) / d.xy;
        float k = fast::min(fast::min(q.x, q.y), 1.0 / d.z);
        float3 hit = float3(p, 0.0) + (d * k);
        bool back = (1.0 / d.z) <= fast::min(q.x, q.y);
        bool vert = q.y < q.x;
        float up = step(d.y, 0.0);
        float3 paint = mix(float3(0.7200000286102294921875, 0.680000007152557373046875, 0.62000000476837158203125), float3(0.5, 0.560000002384185791015625, 0.63999998569488525390625), float3(hp.y)) * (0.75 + (0.3499999940395355224609375 * h.y));
        float lamp = 0.0;
        if (back)
        {
            float thing = maskT.sample(smp, ((cell + fast::clamp(hit.xy, float2(0.0599999986588954925537109375), float2(0.939999997615814208984375))) / float2(8.0, 16.0))).y;
            paint *= mix(0.319999992847442626953125, 1.0, thing);
        }
        else
        {
            if (vert && (up > 0.5))
            {
                lamp = smoothstep(0.17000000178813934326171875, 0.119999997317790985107421875, abs(hit.x - 0.5)) * smoothstep(0.3400000035762786865234375, 0.2800000011920928955078125, abs(fract(hit.z * 2.0) - 0.5));
                paint *= 0.89999997615814208984375;
            }
            else
            {
                if (vert)
                {
                    paint *= float3(0.4199999868869781494140625, 0.36000001430511474609375, 0.319999992847442626953125);
                }
                else
                {
                    paint *= 0.7200000286102294921875;
                }
            }
        }
        float deep = hit.z;
        float3 light = (((col * lit) * (0.300000011920928955078125 + (0.550000011920928955078125 * (1.0 - hit.y)))) * mix(0.300000011920928955078125, 1.0, night)) + (sky * (((0.3400000035762786865234375 * (1.0 - deep)) * (1.0 - deep)) + 0.02999999932944774627685546875));
        room = (paint * light) + ((((col * lit) * lamp) * 1.89999997615814208984375) * mix(0.449999988079071044921875, 1.0, night));
        if (h.y > 0.62000000476837158203125)
        {
            float b = 0.1500000059604644775390625 + (0.60000002384185791015625 * hp.x);
            if (p.y < b)
            {
                room = (mix(float3(0.550000011920928955078125, 0.5299999713897705078125, 0.5), float3(0.36000001430511474609375, 0.4000000059604644775390625, 0.4600000083446502685546875), float3(hp.y)) * (0.819999992847442626953125 + (0.180000007152557373046875 * sin(p.y * 170.0)))) * ((((col * lit) * 0.3400000035762786865234375) * night) + (sky * 0.300000011920928955078125));
            }
        }
        room = mix(room, ((((col * lit) * mk.y) * 0.4199999868869781494140625) * mix(0.25, 1.0, night)) + (sky * 0.070000000298023223876953125), float3(smoothstep(0.20000000298023223876953125, 0.300000011920928955078125, fw)));
    }
    else
    {
        room = (mix(((col * lit) * mk.y) * 0.4199999868869781494140625, (mix(float3(0.550000011920928955078125, 0.7799999713897705078125, 1.0), float3(1.0, 0.699999988079071044921875, 0.4199999868869781494140625), float3(warm)) * share) * 0.23999999463558197021484375, float3(melt)) * mix(0.25, 1.0, night)) + (sky * 0.070000000298023223876953125);
    }
    o.color = room;
    return o;
}

static inline __attribute__((always_inline))
float cityHeight(thread const float2& b)
{
    bool _870 = b.x < 0.0;
    bool _877;
    if (!_870)
    {
        _877 = b.y < 0.0;
    }
    else
    {
        _877 = _870;
    }
    bool _885;
    if (!_877)
    {
        _885 = b.x > 18.0;
    }
    else
    {
        _885 = _877;
    }
    bool _893;
    if (!_885)
    {
        _893 = b.y > 13.0;
    }
    else
    {
        _893 = _885;
    }
    bool _922;
    if (!_893)
    {
        bool _900 = b.x > 8.5;
        bool _907;
        if (_900)
        {
            _907 = b.x < 13.5;
        }
        else
        {
            _907 = _900;
        }
        bool _914;
        if (_907)
        {
            _914 = b.y > 6.5;
        }
        else
        {
            _914 = _907;
        }
        bool _921;
        if (_914)
        {
            _921 = b.y < 10.5;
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
        return 0.0;
    }
    float2 c = b - float2(6.30000019073486328125, 6.650000095367431640625);
    float e = length(float2(c.x / 1.35000002384185791015625, c.y));
    float2 param = b + float2(7.0);
    float h = ch1(param);
    float _950;
    if (e < 3.2999999523162841796875)
    {
        _950 = 210.0;
    }
    else
    {
        _950 = (e < 5.19999980926513671875) ? 140.0 : 58.0;
    }
    return _950 * (0.550000011920928955078125 + (0.75 * h));
}

static inline __attribute__((always_inline))
float3 cityShop(thread const float& m, thread const float& b)
{
    float2 param = float2(m, (b * 57.0) + 3.0);
    float h = ch1(param);
    float3 _833;
    if (h < 0.36000001430511474609375)
    {
        _833 = float3(0.02999999932944774627685546875, 0.0199999995529651641845703125, 0.0500000007450580596923828125);
    }
    else
    {
        float3 _841;
        if (h < 0.519999980926513671875)
        {
            _841 = float3(1.0, 0.519999980926513671875, 0.180000007152557373046875);
        }
        else
        {
            float3 _849;
            if (h < 0.680000007152557373046875)
            {
                _849 = float3(0.550000011920928955078125, 0.20000000298023223876953125, 1.0);
            }
            else
            {
                _849 = select(float3(0.3499999940395355224609375, 1.0, 0.680000007152557373046875), float3(0.62000000476837158203125, 0.89999997615814208984375, 1.0), bool3(h < 0.839999973773956298828125));
            }
            _841 = _849;
        }
        _833 = _841;
    }
    return _833;
}

static inline __attribute__((always_inline))
float3 cityMirror(thread const float3& P, thread const float3& R, thread const float& night, thread const float3& sky, thread const float3& amb, thread const float& blur)
{
    float2 g = (P.xz - float2(1250.0, -500.0)) * 0.00999999977648258209228515625;
    float2 d = R.xz * 0.00999999977648258209228515625;
    d = select(d, float2(9.9999999747524270787835121154785e-07), abs(d) < float2(9.9999999747524270787835121154785e-07));
    float2 up = step(float2(0.0), d);
    float2 e = mix(float2(0.839999973773956298828125), float2(0.1599999964237213134765625), up);
    float2 n = mix(ceil((g - e) - float2(0.00200000009499490261077880859375)) - float2(1.0), floor((g - e) + float2(0.00200000009499490261077880859375)) + float2(1.0), up) + e;
    float2 t = (n - g) / d;
    float2 dt = float2(1.0) / abs(d);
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
        float u = fract(w);
        float y = P.y + (R.y * s);
        if ((u > 0.1599999964237213134765625) && (u < 0.839999973773956298828125))
        {
            float2 b = floor(q + ((d * 0.001000000047497451305389404296875) / float2(fast::max(length(d), 9.9999999747524270787835121154785e-07))));
            float2 param = b;
            float H = cityHeight(param);
            if (y < H)
            {
                float id = ((b.x * 3.0) + (b.y * 41.0)) + (ax ? 0.5 : 0.0);
                float2 param_1 = float2(id, 5.0);
                float hb = ch1(param_1);
                u *= 100.0;
                y = abs(y);
                float3 wall = mix(sky * (0.300000011920928955078125 + (0.25 * hb)), amb * (0.100000001490116119384765625 + (0.100000001490116119384765625 * hb)), float3(0.550000011920928955078125));
                float param_2 = blur + (s * 0.0040000001899898052215576171875);
                float soft = saturate0(param_2);
                float2 c = float2(u / 3.2000000476837158203125, y / 3.599999904632568359375);
                float2 i = floor(c);
                float2 param_3 = i + float2(id);
                float2 r = ch2(param_3);
                float2 f2 = abs(fract(c) - float2(0.5));
                float pane = smoothstep(0.5, mix(0.4000000059604644775390625, 0.0500000007450580596923828125, soft), f2.x) * smoothstep(0.5, mix(0.36000001430511474609375, 0.0, soft), f2.y);
                wall *= mix(1.0, 0.7200000286102294921875 + (0.5 * pane), 1.0 - blur);
                if (r.y < 0.449999988079071044921875)
                {
                    _1206 = float3(1.0, 0.660000026226043701171875, 0.36000001430511474609375);
                }
                else
                {
                    _1206 = select(float3(1.0, 0.25, 0.64999997615814208984375), float3(0.449999988079071044921875, 0.819999992847442626953125, 1.0), bool3(r.y < 0.87999999523162841796875));
                }
                float3 win = _1206 * ((step(0.660000026226043701171875, r.x) * pane) * (0.3499999940395355224609375 + r.x));
                float param_4 = (blur * 0.800000011920928955078125) + (s * 0.0030000000260770320892333984375);
                win = mix(win, float3(0.1599999964237213134765625, 0.1500000059604644775390625, 0.17000000178813934326171875), float3(saturate0(param_4)));
                float m = (u / 4.30000019073486328125) - 0.5;
                float mk = floor(m);
                float ms = smoothstep(0.5 - (0.5 * fast::max(soft, 0.119999997317790985107421875)), 0.5 + (0.5 * fast::max(soft, 0.119999997317790985107421875)), m - mk);
                float param_5 = mk;
                float param_6 = id;
                float param_7 = mk + 1.0;
                float param_8 = id;
                float3 shop = mix(cityShop(param_5, param_6), cityShop(param_7, param_8), float3(ms));
                shop = mix(shop, float3(0.4199999868869781494140625, 0.36000001430511474609375, 0.439999997615814208984375), float3(0.449999988079071044921875));
                float ty = (y - 4.849999904632568359375) / (0.2199999988079071044921875 + (1.10000002384185791015625 * soft));
                float low = 1.0 - smoothstep(3.599999904632568359375, 4.599999904632568359375 + soft, y);
                float2 param_9 = float2(id, 9.0);
                float param_10 = ch1(param_9);
                float3 tube = cityNeon(param_10);
                float3 glow = ((win * (0.62000000476837158203125 * smoothstep(5.0, 6.5, y))) + (shop * ((0.36000001430511474609375 * low) * (0.550000011920928955078125 + ((0.449999988079071044921875 * y) / 4.0))))) + (tube * ((exp((-ty) * ty) * (1.7000000476837158203125 / (1.0 + (2.2000000476837158203125 * soft)))) + (0.100000001490116119384765625 * exp((-abs(y - 4.849999904632568359375)) * 0.4000000059604644775390625))));
                float edge = fast::min(u - 16.0, 84.0 - u);
                if ((hb > 0.4000000059604644775390625) && (y > 5.400000095367431640625))
                {
                    float param_11 = hb;
                    glow += (cityNeon(param_11) * (exp(((-edge) * edge) * 2.0) * 0.89999997615814208984375));
                }
                return (wall * (1.0 - (0.75 * night))) + ((glow * mix(0.180000007152557373046875, 1.0, night)) * (1.0 - (0.60000002384185791015625 * smoothstep(80.0, 260.0, s))));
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

static inline __attribute__((always_inline))
float3 skyAt(thread const float3& d, constant NxFrameBlock& v_2186)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    float3 _2625 = mix(v_2186.f.groundColor.xyz, mix(v_2186.f.skyHorizon.xyz, v_2186.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_2186.f.skyZenith.w;
    return _2625;
}

static inline __attribute__((always_inline))
float roomHash(thread float2& p, thread const float& s)
{
    p = fract((p * float2(0.103100001811981201171875, 0.112999998033046722412109375)) + float2(s * 0.071000002324581146240234375));
    p += float2(dot(p, p.yx + float2(33.3300018310546875)));
    return fract(((p.x + p.y) * p.x) * 7.13000011444091796875);
}

static inline __attribute__((always_inline))
float3 nxRoom(texture2d<float> atlas, sampler smp, thread const float2& uv, thread const float3& N, thread const float3& T, thread const float3& V, thread const float& night, thread const float3& sky, thread const float3& tint, thread float2& tilt)
{
    float lod = log2(fast::max(fast::max(length(dfdx(uv)), length(dfdy(uv))) * 1024.0, 1.0));
    float2 g = uv * 4.0;
    float2 cell = floor(g);
    float2 p = g - cell;
    float2 key = cell + (floor((N.xz * 7.0) + float2(0.5)) * 17.0);
    float2 pane = floor(uv * float2(8.0, 4.0));
    float2 param = pane;
    float param_1 = 1.0;
    float _411 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0;
    float _415 = roomHash(param_2, param_3);
    tilt = (float2(_411, _415) - float2(0.5)) * 0.02199999988079071044921875;
    float2 param_4 = key;
    float param_5 = 3.0;
    float _426 = roomHash(param_4, param_5);
    float r1 = _426;
    float2 param_6 = key;
    float param_7 = 4.0;
    float _431 = roomHash(param_6, param_7);
    float r2 = _431;
    float2 param_8 = key;
    float param_9 = 5.0;
    float _437 = roomHash(param_8, param_9);
    float r3 = _437;
    float2 param_10 = key;
    float param_11 = 6.0;
    float _443 = roomHash(param_10, param_11);
    float r4 = _443;
    float3 d = float3((-dot(V, T)) / 3.0, V.y / 3.400000095367431640625, fast::max(dot(V, N), 0.02999999932944774627685546875) / 4.5);
    if (r3 > 0.5)
    {
        p.x = 1.0 - p.x;
        d.x = -d.x;
    }
    float3 _473 = d;
    float3 _477 = d;
    float2 _482 = select(_473.xy, float2(9.9999997473787516355514526367188e-06), abs(_477.xy) < float2(9.9999997473787516355514526367188e-06));
    d.x = _482.x;
    d.y = _482.y;
    float2 t = (step(float2(0.0), d.xy) - p) / d.xy;
    float k = fast::min(fast::min(t.x, t.y), 1.0 / d.z);
    float3 hit = float3(p, 0.0) + (d * k);
    float2 q = fast::clamp(float2(0.5) + ((hit.xy - float2(0.5)) / float2(1.0 + hit.z)), float2(0.008000000379979610443115234375), float2(0.99199998378753662109375));
    float3 c = atlas.sample(smp, ((floor(float2(r1, r2) * 3.999000072479248046875) + q) * 0.25), level(fast::min(lod, 5.0))).xyz;
    float lamp = float(r4 < 0.4600000083446502685546875);
    float3 warm = mix(float3(1.0, 0.7200000286102294921875, 0.4199999868869781494140625), float3(0.949999988079071044921875, 0.980000019073486328125, 1.0), float3(r1 * r1));
    float3 light = ((sky * mix(0.949999988079071044921875, 0.3400000035762786865234375, hit.z)) + ((warm * lamp) * mix(0.300000011920928955078125, 1.0, night))) + (float3(0.014999999664723873138427734375, 0.0199999995529651641845703125, 0.0350000001490116119384765625) * night);
    c *= light;
    if (r2 < 0.4199999868869781494140625)
    {
        float w = 0.100000001490116119384765625 + (0.3400000035762786865234375 * r1);
        float e = fast::min(p.x, 1.0 - p.x);
        if (e < w)
        {
            c = (mix(float3(0.62000000476837158203125, 0.60000002384185791015625, 0.560000002384185791015625), float3(0.449999988079071044921875, 0.5, 0.540000021457672119140625), float3(r3)) * (0.7799999713897705078125 + (0.2199999988079071044921875 * sin(e * 95.0)))) * ((sky * 0.75) + ((warm * lamp) * mix(0.119999997317790985107421875, 0.4199999868869781494140625, night)));
        }
    }
    float2 f = fract(uv * float2(8.0, 4.0));
    float2 aa = fast::max(fwidth(uv * float2(8.0, 4.0)), float2(9.9999997473787516355514526367188e-05));
    float2 m = fast::min(f, float2(1.0) - f) * float2(1.5, 3.400000095367431640625);
    float2 a2 = aa * float2(1.5, 3.400000095367431640625);
    float fr = fast::min(smoothstep(0.0350000001490116119384765625 - a2.x, 0.0350000001490116119384765625 + a2.x, m.x), smoothstep(0.0599999986588954925537109375 - a2.y, 0.0599999986588954925537109375 + a2.y, m.y));
    return mix(sky * 0.0350000001490116119384765625, (c * tint) * 0.86000001430511474609375, float3(fr));
}

static inline __attribute__((always_inline))
float4 cityFoot(thread const float3& P, thread const float& night)
{
    float2 g = (P.xz - float2(1250.0, -500.0)) * 0.00999999977648258209228515625;
    float2 b = floor(g);
    float2 u = fract(g);
    float2 o = fast::max(float2(0.1599999964237213134765625) - u, u - float2(0.839999973773956298828125));
    float2 q = b + (step(float2(0.839999973773956298828125), u) * 0.0);
    float2 from = fast::max(o, float2(0.0)) * 100.0;
    float dist = length(from);
    if (dist > 17.0)
    {
        return float4(0.0, 0.0, 0.0, 1.0);
    }
    float2 param = b;
    if (cityHeight(param) <= 0.0)
    {
        return float4(0.0, 0.0, 0.0, 1.0);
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
    float w = _1587 * 100.0;
    float id = ((b.x * 3.0) + (b.y * 41.0)) + (ax ? 0.5 : 0.0);
    float m = (w / 4.30000019073486328125) - 0.5;
    float k = floor(m);
    float s = smoothstep(0.25, 0.75, m - k);
    float param_1 = dist / 9.0;
    float spread = saturate0(param_1);
    float param_2 = k;
    float param_3 = id;
    float param_4 = k + 1.0;
    float param_5 = id;
    float3 shop = mix(cityShop(param_2, param_3), cityShop(param_4, param_5), float3(mix(s, 0.5, spread)));
    float2 param_6 = float2(id, 9.0);
    float param_7 = ch1(param_6);
    float3 tube = cityNeon(param_7);
    float _1656;
    if (fast::max(o.x, o.y) < 0.0)
    {
        _1656 = 1.0;
    }
    else
    {
        _1656 = exp((-dist) * 0.300000011920928955078125);
    }
    float inner = _1656;
    return float4(((mix(shop, float3(0.449999988079071044921875, 0.4000000059604644775390625, 0.4600000083446502685546875), float3(0.3499999940395355224609375)) * (0.60000002384185791015625 * inner)) + (tube * (0.3400000035762786865234375 * exp((-dist) * 0.1599999964237213134765625)))) * night, 1.0 - (0.550000011920928955078125 * exp((-dist) * 0.89999997615814208984375)));
}

static inline __attribute__((always_inline))
float cnoise(thread const float2& p)
{
    float2 i = floor(p);
    float2 u = fract(p);
    u = (u * u) * (float2(3.0) - (u * 2.0));
    float2 param = i;
    float2 param_1 = i + float2(1.0, 0.0);
    float2 param_2 = i + float2(0.0, 1.0);
    float2 param_3 = i + float2(1.0);
    return mix(mix(ch1(param), ch1(param_1), u.x), mix(ch1(param_2), ch1(param_3), u.x), u.y);
}

static inline __attribute__((always_inline))
float2 cityDrops(thread const float2& p, thread const float& t, thread const float& amount)
{
    float2 o = float2(0.0);
    for (int k = 0; k < 2; k++)
    {
        float2 q = (p * ((k == 0) ? 2.599999904632568359375 : 3.7000000476837158203125)) + float2(float(k) * 17.299999237060546875);
        float2 i = floor(q);
        float2 param = i + float2(float(k) * 7.0);
        float2 h = ch2(param);
        float s = (t * 1.35000002384185791015625) + (h.x * 9.0);
        float n = floor(s);
        float a = s - n;
        float2 param_1 = (i + float2(n * 3.099999904632568359375)) + float2(0.5);
        float2 e = (ch2(param_1) * 0.5) + float2(0.25);
        if (h.y > amount)
        {
            continue;
        }
        float2 v = (q - i) - e;
        float r = length(v) + 9.9999997473787516355514526367188e-05;
        float x = (r - (a * 0.4199999868869781494140625)) * 26.0;
        o += ((v / float2(r)) * ((((sin(x) * exp(((-x) * x) * 0.100000001490116119384765625)) * (1.0 - a)) * (1.0 - a)) * step(r, 0.4799999892711639404296875)));
    }
    return o;
}

static inline __attribute__((always_inline))
float sunFar(thread const float3& N, constant NxFrameBlock& v_2186, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp)
{
    if (v_2186.f.aoParams.z <= 0.0)
    {
        return 1.0;
    }
    float3 p = (vWorldPos + (v_2186.f.sunDir.xyz * 1.10000002384185791015625)) + (N * 0.25);
    float2 uv = (p.xz * v_2186.f.aoParams.z) + float2(0.5);
    if (any(abs(uv - float2(0.5)) > float2(0.499000012874603271484375)))
    {
        return 1.0;
    }
    float4 m = tSunMap.sample(smp, uv, level(0.0));
    float y = p.y - ((m.w * 128.0) - 16.0);
    float4 _2248 = m;
    float3 _2250 = _2248.xyz * 40.0;
    m.x = _2250.x;
    m.y = _2250.y;
    m.z = _2250.z;
    float _2285 = smoothstep(m.x - 0.5, m.x + 0.100000001490116119384765625, y) * (1.0 - ((0.819999992847442626953125 * smoothstep(m.y - 0.60000002384185791015625, m.y + 0.5, y)) * smoothstep(m.z + 0.60000002384185791015625, m.z - 0.5, y)));
    return _2285;
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float sunShadow(thread const uint& li, thread const float3& N, constant NxFrameBlock& v_2186, thread float3& vWorldPos, texture2d<float> tSunMap, sampler smp, const device NxLights& v_2294, thread float& vViewDepth, thread float4& gl_FragCoord, const device NxShadowViews& v_2408, depth2d<float> tAtlas, sampler cmp)
{
    int first = int(((device float*)&v_2294.lights[li].color)[3u]);
    uint count = uint(((device float*)&v_2294.lights[li].shadow)[2u]);
    float _2309;
    if (li == 0u)
    {
        float3 param = N;
        _2309 = sunFar(param, v_2186, vWorldPos, tSunMap, smp);
    }
    else
    {
        _2309 = 1.0;
    }
    float wide = _2309;
    bool _2321 = (first < 0) || (count == 0u);
    bool _2330;
    if (!_2321)
    {
        _2330 = v_2186.f.counts.z == 0u;
    }
    else
    {
        _2330 = _2321;
    }
    if (_2330)
    {
        return wide;
    }
    float param_1 = (v_2186.f.shadowParams.w - vViewDepth) / (v_2186.f.shadowParams.w * 0.300000011920928955078125);
    float fade = saturate0(param_1);
    if (fade <= 0.0)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875 + (0.14000000059604644775390625 * ign(param_2)));
    uint vi = uint(first);
    bool _2372 = count > 1u;
    bool _2380;
    if (_2372)
    {
        _2380 = zd > v_2186.f.cascadeSplits.x;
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
        _2393 = zd > v_2186.f.cascadeSplits.y;
    }
    else
    {
        _2393 = _2386;
    }
    if (_2393)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((((device float*)&v_2294.lights[li].shadow)[0u] * ((device float*)&v_2408.views[vi].params)[0u]) * 1.0));
    float4 c = v_2408.views[vi].viewProj * float4(P, 1.0);
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _2441 = any(abs(uv - float2(0.5)) > float2(0.5));
    bool _2448;
    if (!_2441)
    {
        _2448 = c.z > 1.0;
    }
    else
    {
        _2448 = _2441;
    }
    if (_2448)
    {
        return wide;
    }
    float4 r = v_2408.views[vi].atlasRect;
    float t = v_2186.f.shadowParams.x;
    uv = fast::clamp(r.xy + (uv * r.zw), r.xy + float2(2.0 * t), (r.xy + r.zw) - float2(2.0 * t));
    if (v_2186.f.aoParams.y > 0.75)
    {
        float3 _2503 = float3(uv, c.z);
        float _2513 = fast::min(wide, mix(1.0, tAtlas.sample_compare(cmp, _2503.xy, _2503.z), fade * ((device float*)&v_2294.lights[li].spot)[3u]));
        return _2513;
    }
    float s = 0.0;
    float3 _2529 = float3(uv + (float2(-0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _2529.xy, _2529.z);
    float3 _2545 = float3(uv + (float2(0.5, -0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _2545.xy, _2545.z);
    float3 _2562 = float3(uv + (float2(-0.5, 0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _2562.xy, _2562.z);
    float3 _2578 = float3(uv + (float2(0.5) * t), c.z);
    s += tAtlas.sample_compare(cmp, _2578.xy, _2578.z);
    float _2592 = mix(wide, s * 0.25, fade * ((device float*)&v_2294.lights[li].spot)[3u]);
    return _2592;
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 glassSky(thread const float3& R, constant NxFrameBlock& v_2186)
{
    float h = ((0.0900000035762786865234375 + (0.017999999225139617919921875 * sin((R.x * 9.0) + 1.2999999523162841796875))) + (0.01200000010430812835693359375 * sin(R.z * 14.0))) + (0.006000000052154064178466796875 * sin((R.x - R.z) * 41.0));
    float param = R.y;
    float3 s = mix(v_2186.f.skyHorizon.xyz, v_2186.f.skyZenith.xyz, float3(saturate0(param))) * v_2186.f.skyZenith.w;
    float param_1 = dot(R, v_2186.f.sunDir.xyz);
    float g = saturate0(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (v_2186.f.sunColor.xyz * ((0.100000001490116119384765625 * g) + (0.449999988079071044921875 * pow(g, 24.0))));
    return mix(s * 0.2199999988079071044921875, s, float3(smoothstep(h - 0.0500000007450580596923828125, h + 0.0500000007450580596923828125, R.y)));
}

fragment fs_lite_city_out fs_lite_city(fs_lite_city_in in [[stage_in]], constant NxFrameBlock& v_2186 [[buffer(1)]], const device NxInstances& _2723 [[buffer(2)]], const device NxMaterials& _2735 [[buffer(3)]], const device NxLights& v_2294 [[buffer(5)]], const device NxShadowViews& v_2408 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tEmissive [[texture(5)]], depth2d<float> tAtlas [[texture(7)]], texture2d<float> tSunMap [[texture(14)]], sampler smp [[sampler(0)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_lite_city_out out = {};
    uint mi = ((device uint*)&_2723.inst[in.vInstance].meta)[0u];
    uint flags = ((device uint*)&_2735.materials[mi].flags)[0u];
    uint uvSets = ((device uint*)&_2735.materials[mi].flags)[1u];
    float4 xf = _2735.materials[mi].uvTransform;
    float2 uv0 = (in.vUV * xf.xy) + xf.zw;
    float2 uv1 = (in.vUV1 * xf.xy) + xf.zw;
    float4 base = tBase.sample(smp, select(uv0, uv1, bool2(((uvSets >> 0u) & 1u) != 0u))) * _2735.materials[mi].baseColor;
    float4 mr = _2735.materials[mi].mrsn;
    float metallic = mr.x;
    float rough = mr.y;
    if ((flags & 129u) != 0u)
    {
        float3 rgb = tMetal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 2u) & 1u) != 0u))).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
    }
    float3 emissive = float3(0.0);
    float4 em = _2735.materials[mi].emissive;
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0)
    {
        emissive = (tEmissive.sample(smp, select(uv0, uv1, bool2(((uvSets >> 5u) & 1u) != 0u))).xyz * em.xyz) * em.w;
    }
    float3 N = fast::normalize(in.vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 toEye = v_2186.f.cameraPos.xyz - in.vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / float3(dist);
    if (((flags & 8u) != 0u) && true)
    {
        float3 nt = (tNormal.sample(smp, select(uv0, uv1, bool2(((uvSets >> 1u) & 1u) != 0u))).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _2928 = nt;
        float2 _2930 = _2928.xy * mr.w;
        nt.x = _2930.x;
        nt.y = _2930.y;
        float3 T = fast::normalize(in.vTangent.xyz - (N * dot(N, in.vTangent.xyz)));
        N = fast::normalize(((T * nt.x) + (cross(N, T) * (in.vTangent.w * nt.y))) + (N * nt.z));
    }
    if ((flags & 4u) != 0u)
    {
        out.outColor = float4(base.xyz + emissive, 1.0);
        if (in.vUV1.y > 0.0)
        {
            float3 sky0 = mix(v_2186.f.groundColor.xyz, v_2186.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2186.f.skyZenith.w;
            float3 param = base.xyz;
            float3 param_1 = in.vTangent.xyz;
            float2 param_2 = in.vUV1;
            float param_3 = rough;
            float3 param_4 = in.vWorldPos;
            float3 param_5 = toEye / float3(dist);
            float3 param_6 = sky0;
            float3 _3018 = nxInterior(param, param_1, param_2, param_3, param_4, param_5, param_6);
            float3 _3030 = _3018 + ((((base.xyz * 0.300000011920928955078125) + float3(0.0199999995529651641845703125)) * sky0) * smoothstep(10.0, 40.0, dist));
            out.outColor.x = _3030.x;
            out.outColor.y = _3030.y;
            out.outColor.z = _3030.z;
            float dens = v_2186.f.fogColor.w;
            float fd = dist - v_2186.f.fogParams.z;
            if ((dens > 0.0) && (fd > 0.0))
            {
                float k = fast::max(v_2186.f.fogParams.x, 9.9999997473787516355514526367188e-05);
                float dh = k * (in.vWorldPos.y - v_2186.f.cameraPos.y);
                float e0 = exp((-k) * (v_2186.f.cameraPos.y - v_2186.f.fogParams.y));
                float _3081;
                if (abs(dh) > 0.001000000047497451305389404296875)
                {
                    _3081 = (e0 * (1.0 - exp(-dh))) / dh;
                }
                else
                {
                    _3081 = e0;
                }
                float fh = _3081;
                float4 _3095 = out.outColor;
                float3 _3113 = mix(_3095.xyz, v_2186.f.fogColor.xyz, float3(fast::min(1.0 - exp(((-dens) * fd) * fast::max(fh, 0.0)), v_2186.f.fogParams.w)));
                out.outColor.x = _3113.x;
                out.outColor.y = _3113.y;
                out.outColor.z = _3113.z;
            }
        }
        return out;
    }
    if ((flags & 2048u) != 0u)
    {
        float param_7 = em.w;
        float night = saturate0(param_7);
        float y0 = fast::max(in.vWorldPos.y - 5.0, 0.0);
        float3 T_1 = fast::normalize(in.vTangent.xyz);
        float3 sky0_1 = mix(v_2186.f.groundColor.xyz, v_2186.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2186.f.skyZenith.w;
        float2 param_8 = floor(_2723.inst[in.vInstance].model[3].xz * 0.100000001490116119384765625);
        float seed = ch1(param_8);
        float2 param_9 = uv0;
        float3 param_10 = in.vWorldPos;
        float3 param_11 = N;
        float3 param_12 = T_1;
        float3 param_13 = V;
        float param_14 = seed;
        float param_15 = mr.x;
        float param_16 = mr.z;
        float param_17 = night;
        float3 param_18 = sky0_1;
        Facade w = cityFacade(tEmissive, smp, param_9, param_10, param_11, param_12, param_13, param_14, param_15, param_16, param_17, param_18);
        float glint = 0.0;
        float3 li = mix(v_2186.f.groundColor.xyz, v_2186.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_2186.f.skyZenith.w;
        float3 R = reflect(-V, w.N);
        for (uint i = 0u; i < min(v_2186.f.counts.x, 2u); i++)
        {
            float param_19 = -dot(N, v_2294.lights[i].directionType.xyz);
            li += (v_2294.lights[i].color.xyz * (saturate0(param_19) * 0.3183098733425140380859375));
        }
        float param_20 = dot(N, V);
        float NoV = saturate0(param_20);
        float fr = 1.0 - NoV;
        fr = (((fr * fr) * fr) * fr) * fr;
        float F = w.f0 + ((1.0 - w.f0) * fr);
        float param_21 = R.y;
        float3 skyR = mix(v_2186.f.skyHorizon.xyz, v_2186.f.skyZenith.xyz, float3(saturate0(param_21))) * v_2186.f.skyZenith.w;
        float param_22 = dot(R, v_2186.f.sunDir.xyz);
        float sg = saturate0(param_22);
        sg *= sg;
        sg *= sg;
        sg *= sg;
        skyR += (v_2186.f.sunColor.xyz * ((0.0500000007450580596923828125 * sg) + (0.550000011920928955078125 * pow(sg, 40.0))));
        float3 _3321;
        if (dist < (420.0 - (330.0 * v_2186.f.aoParams.y)))
        {
            float3 param_23 = in.vWorldPos;
            float3 param_24 = R;
            float param_25 = night;
            float3 param_26 = skyR;
            float3 param_27 = sky0_1;
            float param_28 = smoothstep(30.0, 200.0, dist);
            _3321 = cityMirror(param_23, param_24, param_25, param_26, param_27, param_28);
        }
        else
        {
            float param_29 = 1.0 - (R.y * 2.0);
            _3321 = mix(skyR, sky0_1 * 0.4000000059604644775390625, float3(0.449999988079071044921875 * saturate0(param_29)));
        }
        float3 mirror = _3321;
        float2 param_30 = float2(seed * 31.0, 4.0);
        float param_31 = ch1(param_30);
        float3 tube = cityNeon(param_31);
        float3 param_32 = R;
        float3 wall = (base.xyz * (li + (tube * ((night * 0.4199999868869781494140625) * exp((-y0) * 0.085000000894069671630859375))))) + ((skyAt(param_32, v_2186) * (0.039999999105930328369140625 + (0.5 * fr))) * 0.3499999940395355224609375);
        float strip = tEmissive.sample(smp, uv0).z;
        float3 col = mix(wall, (w.color * (1.0 - F)) + ((mirror * F) * mix(float3(0.800000011920928955078125, 0.930000007152557373046875, 1.0), float3(1.0), float3(fr))), float3(w.glass)) + ((tube * strip) * mix(0.0599999986588954925537109375, 0.85000002384185791015625, night));
        float dens_1 = v_2186.f.fogColor.w;
        float fd_1 = dist - v_2186.f.fogParams.z;
        if ((dens_1 > 0.0) && (fd_1 > 0.0))
        {
            float k_1 = fast::max(v_2186.f.fogParams.x, 9.9999997473787516355514526367188e-05);
            float dh_1 = k_1 * (in.vWorldPos.y - v_2186.f.cameraPos.y);
            float e0_1 = exp((-k_1) * (v_2186.f.cameraPos.y - v_2186.f.fogParams.y));
            float _3465;
            if (abs(dh_1) > 0.001000000047497451305389404296875)
            {
                _3465 = (e0_1 * (1.0 - exp(-dh_1))) / dh_1;
            }
            else
            {
                _3465 = e0_1;
            }
            float fh_1 = _3465;
            float param_33 = -dot(V, v_2186.f.sunDir.xyz);
            float s = saturate0(param_33);
            s *= s;
            s *= s;
            s *= s;
            col = mix(col, v_2186.f.fogColor.xyz + ((v_2186.f.sunColor.xyz * s) * 0.1500000059604644775390625), float3(fast::min(1.0 - exp(((-dens_1) * fd_1) * fast::max(fh_1, 0.0)), v_2186.f.fogParams.w)));
        }
        out.outColor = float4(col, 1.0);
        return out;
    }
    bool glass = rough < 0.100000001490116119384765625;
    if (mr.z <= 0.0)
    {
        float param_34 = dot(N, V);
        float NoV_1 = saturate0(param_34);
        float fr_1 = 1.0 - NoV_1;
        fr_1 *= fr_1;
        fr_1 *= fr_1;
        float3 li_1 = mix(v_2186.f.groundColor.xyz, v_2186.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_2186.f.skyZenith.w;
        for (uint i_1 = 0u; i_1 < min(v_2186.f.counts.x, 2u); i_1++)
        {
            float param_35 = -dot(N, v_2294.lights[i_1].directionType.xyz);
            li_1 += (v_2294.lights[i_1].color.xyz * (saturate0(param_35) * 0.3183098733425140380859375));
        }
        float3 col_1 = (base.xyz * li_1) + emissive;
        if (rough < 0.60000002384185791015625)
        {
            float3 param_36 = reflect(-V, N);
            col_1 += (skyAt(param_36, v_2186) * ((0.070000000298023223876953125 + (0.930000007152557373046875 * fr_1)) * (1.0 - rough)));
        }
        float dens_2 = v_2186.f.fogColor.w;
        float fd_2 = dist - v_2186.f.fogParams.z;
        if ((dens_2 > 0.0) && (fd_2 > 0.0))
        {
            float k_2 = fast::max(v_2186.f.fogParams.x, 9.9999997473787516355514526367188e-05);
            float dh_2 = k_2 * (in.vWorldPos.y - v_2186.f.cameraPos.y);
            float e0_2 = exp((-k_2) * (v_2186.f.cameraPos.y - v_2186.f.fogParams.y));
            float _3664;
            if (abs(dh_2) > 0.001000000047497451305389404296875)
            {
                _3664 = (e0_2 * (1.0 - exp(-dh_2))) / dh_2;
            }
            else
            {
                _3664 = e0_2;
            }
            float fh_2 = _3664;
            float param_37 = -dot(V, v_2186.f.sunDir.xyz);
            float s_1 = saturate0(param_37);
            s_1 *= s_1;
            s_1 *= s_1;
            s_1 *= s_1;
            col_1 = mix(col_1, v_2186.f.fogColor.xyz + ((v_2186.f.sunColor.xyz * s_1) * 0.1500000059604644775390625), float3(fast::min(1.0 - exp(((-dens_2) * fd_2) * fast::max(fh_2, 0.0)), v_2186.f.fogParams.w)));
        }
        out.outColor = float4(col_1, 1.0);
        return out;
    }
    if ((flags & 1024u) != 0u)
    {
        float3 T_2 = fast::normalize(in.vTangent.xyz);
        float3 W = fast::normalize(in.vNormal);
        float2 param_38 = uv0;
        float3 param_39 = W;
        float3 param_40 = T_2;
        float3 param_41 = toEye / float3(dist);
        float param_42 = em.w;
        float3 param_43 = mix(v_2186.f.groundColor.xyz, v_2186.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2186.f.skyZenith.w;
        float3 param_44 = _2735.materials[mi].baseColor.xyz;
        float2 param_45;
        float3 _3773 = nxRoom(tBase, smp, param_38, param_39, param_40, param_41, param_42, param_43, param_44, param_45);
        float2 tilt = param_45;
        emissive = _3773;
        base.x = 0.0;
        base.y = 0.0;
        base.z = 0.0;
        N = fast::normalize((W + (T_2 * tilt.x)) + float3(0.0, tilt.y, 0.0));
    }
    float param_46 = (em.w - 0.60000002384185791015625) * 2.5;
    float cnight = saturate0(param_46);
    float wet = 0.0;
    float soaked = v_2186.f.renderParams.z;
    float rain = v_2186.f.renderParams.w;
    float2 rings = float2(0.0);
    float3 bounce = float3(0.0);
    bool _3818 = dist < (160.0 - (90.0 * v_2186.f.aoParams.y));
    bool _3824;
    if (_3818)
    {
        _3824 = in.vWorldPos.y < 9.0;
    }
    else
    {
        _3824 = _3818;
    }
    bool _3831;
    if (_3824)
    {
        _3831 = in.vWorldPos.y > (-1.0);
    }
    else
    {
        _3831 = _3824;
    }
    float4 _3832;
    if (_3831)
    {
        float3 param_47 = in.vWorldPos;
        float param_48 = cnight;
        _3832 = cityFoot(param_47, param_48);
    }
    else
    {
        _3832 = float4(0.0, 0.0, 0.0, 1.0);
    }
    float4 foot = _3832;
    bool flat_ = in.vNormal.y > 0.699999988079071044921875;
    if (flat_)
    {
        bounce = foot.xyz * 0.62000000476837158203125;
        float4 _3855 = base;
        float3 _3857 = _3855.xyz * mix(1.0, foot.w, 0.75);
        base.x = _3857.x;
        base.y = _3857.y;
        base.z = _3857.z;
        if (dist < 200.0)
        {
            float2 q = in.vWorldPos.xz;
            float2 param_49 = q * 0.12999999523162841796875;
            float2 param_50 = (q * 0.4699999988079071044921875) + float2(9.0);
            float _3893;
            if (dist < (45.0 - (40.0 * v_2186.f.aoParams.y)))
            {
                float2 param_51 = q * 1.89999997615814208984375;
                _3893 = 0.1599999964237213134765625 * cnoise(param_51);
            }
            else
            {
                _3893 = 0.07999999821186065673828125;
            }
            float n = (cnoise(param_49) + (0.449999988079071044921875 * cnoise(param_50))) + _3893;
            wet = (smoothstep(mix(0.800000011920928955078125, 0.5, soaked), mix(0.980000019073486328125, 0.86000001430511474609375, soaked), n) * fast::max(mix(0.550000011920928955078125, 1.0, cnight), soaked)) * (1.0 - smoothstep(120.0, 200.0, dist));
            N = fast::normalize(mix(N, float3(0.0, 1.0, 0.0), float3(0.939999997615814208984375 * wet)));
            float4 _3937 = base;
            float3 _3939 = _3937.xyz * (((1.0 - (0.449999988079071044921875 * wet)) - (0.119999997317790985107421875 * cnight)) * (1.0 - (0.4199999868869781494140625 * soaked)));
            base.x = _3939.x;
            base.y = _3939.y;
            base.z = _3939.z;
            float far = 24.0 - (15.0 * v_2186.f.aoParams.y);
            if ((rain > 0.0) && (dist < far))
            {
                float2 param_52 = q;
                float param_53 = v_2186.f.cameraParams.y;
                float param_54 = 0.25 + (0.550000011920928955078125 * rain);
                rings = cityDrops(param_52, param_53, param_54) * ((0.3499999940395355224609375 + (0.64999997615814208984375 * wet)) * (1.0 - (dist / far)));
                N = fast::normalize(N + (float3(rings.x, 0.0, rings.y) * 0.449999988079071044921875));
            }
        }
    }
    else
    {
        float2 param_55 = floor(in.vWorldPos.xz * 0.0199999995529651641845703125) + float2(3.0);
        float param_56 = ch1(param_55);
        bounce = cityNeon(param_56) * ((cnight * 0.20000000298023223876953125) * exp((-abs(in.vWorldPos.y - 5.0)) * 0.2199999988079071044921875));
    }
    float alpha = 1.0;
    rough = fast::clamp(rough, 0.07999999821186065673828125, 1.0);
    float param_57 = metallic;
    metallic = saturate0(param_57);
    float3 diffuse = base.xyz * (1.0 - metallic);
    float3 f0 = mix(float3(0.07999999821186065673828125 * mr.z), base.xyz, float3(metallic));
    float param_58 = dot(N, V);
    float NoV_2 = saturate0(param_58);
    float fr_2 = 1.0 - NoV_2;
    fr_2 *= fr_2;
    fr_2 *= fr_2;
    float3 lit = float3(0.0);
    float3 spec = float3(0.0);
    uint dirs = min(v_2186.f.counts.x, 2u);
    for (uint i_2 = 0u; i_2 < dirs; i_2++)
    {
        float3 L = -v_2294.lights[i_2].directionType.xyz;
        float NoL = dot(N, L);
        if (NoL <= 0.0)
        {
            continue;
        }
        uint param_59 = i_2;
        float3 param_60 = in.vNormal;
        float3 rad = v_2294.lights[i_2].color.xyz * (NoL * sunShadow(param_59, param_60, v_2186, in.vWorldPos, tSunMap, smp, v_2294, in.vViewDepth, gl_FragCoord, v_2408, tAtlas, cmp));
        lit += (rad * 0.3183098733425140380859375);
        if (rough < 0.800000011920928955078125)
        {
            float3 H = fast::normalize(V + L);
            float param_61 = dot(N, H);
            float NoH = saturate0(param_61);
            float param_62 = dot(V, H);
            float VoH = saturate0(param_62);
            float a = fast::max(rough * rough, 0.01200000010430812835693359375);
            float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0;
            spec += (((f0 + ((float3(1.0) - f0) * pow(1.0 - VoH, 5.0))) * fast::min((((a * a) / ((3.1415927410125732421875 * d) * d)) * 0.25) / mix(NoL * NoV_2, 1.0, 0.25 + (0.75 * rough)), 64.0)) * rad);
        }
    }
    uint n_1 = ((device uint*)&_2723.inst[in.vInstance].meta)[2u] & 255u;
    for (uint k_3 = 0u; k_3 < n_1; k_3++)
    {
        uint li_2 = (((device uint*)&_2723.inst[in.vInstance].lights)[k_3 >> uint(2)] >> ((k_3 & 3u) * 8u)) & 255u;
        float3 d_1 = v_2294.lights[li_2].positionRange.xyz - in.vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = ((device float*)&v_2294.lights[li_2].positionRange)[3u];
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w_1 = 1.0 - (x * x);
        float param_63 = dot(N, d_1) * rsqrt(d2);
        float att = ((w_1 * w_1) / (d2 + 1.0)) * saturate0(param_63);
        if (uint(((device float*)&v_2294.lights[li_2].directionType)[3u]) == 2u)
        {
            float param_64 = dot((-d_1) * rsqrt(d2), v_2294.lights[li_2].directionType.xyz);
            float param_65 = ((device float*)&v_2294.lights[li_2].spot)[0u];
            float param_66 = ((device float*)&v_2294.lights[li_2].spot)[1u];
            att *= spotAttenuation(param_64, param_65, param_66);
        }
        if (glass && (rg > 20.0))
        {
            float a_1 = fast::max(dot(reflect(-V, N), d_1) * rsqrt(d2), 0.0);
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            a_1 *= a_1;
            spec += (v_2294.lights[li_2].color.xyz * ((((((0.0500000007450580596923828125 * w_1) * w_1) / ((d2 * 0.0500000007450580596923828125) + 1.0)) * a_1) * a_1) * a_1));
        }
        if (in.vNormal.y > 0.699999988079071044921875)
        {
            float3 R_1 = reflect(-V, N);
            float3 Ld = d_1 * rsqrt(d2);
            float a_2 = fast::max(dot(fast::normalize(float3(R_1.x, R_1.y * 0.3499999940395355224609375, R_1.z)), fast::normalize(float3(Ld.x, Ld.y * 0.3499999940395355224609375, Ld.z))), 0.0);
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            a_2 *= a_2;
            spec += (v_2294.lights[li_2].color.xyz * (((((0.002199999988079071044921875 * w_1) * w_1) / (1.0 + (d2 * 0.0199999995529651641845703125))) * a_2) * ((0.25 * cnight) + wet)));
        }
        lit += (v_2294.lights[li_2].color.xyz * (att * 0.3183098733425140380859375));
    }
    float3 amb = mix(v_2186.f.groundColor.xyz, v_2186.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_2186.f.skyZenith.w;
    lit += bounce;
    float3 col_2 = ((diffuse * (lit + amb)) + spec) + emissive;
    bool ground = in.vNormal.y > 0.699999988079071044921875;
    bool _4456 = !ground;
    bool _4462;
    if (_4456)
    {
        _4462 = em.x > 0.0;
    }
    else
    {
        _4462 = _4456;
    }
    bool _4516;
    if (_4462)
    {
        bool _4468 = uv0.y < 0.3125;
        bool _4488;
        if (!_4468)
        {
            bool _4475 = uv0.y < 0.625;
            bool _4481;
            if (_4475)
            {
                _4481 = uv0.x > 0.5;
            }
            else
            {
                _4481 = _4475;
            }
            bool _4487;
            if (_4481)
            {
                _4487 = uv0.x < 0.75;
            }
            else
            {
                _4487 = _4481;
            }
            _4488 = _4487;
        }
        else
        {
            _4488 = _4468;
        }
        bool _4515;
        if (!_4488)
        {
            bool _4494 = uv0.y > 0.75;
            bool _4501;
            if (_4494)
            {
                _4501 = uv0.y < 0.875;
            }
            else
            {
                _4501 = _4494;
            }
            bool _4508;
            if (_4501)
            {
                _4508 = uv0.x > 0.4375;
            }
            else
            {
                _4508 = _4501;
            }
            bool _4514;
            if (_4508)
            {
                _4514 = uv0.x < 0.625;
            }
            else
            {
                _4514 = _4508;
            }
            _4515 = _4514;
        }
        else
        {
            _4515 = _4488;
        }
        _4516 = _4515;
    }
    else
    {
        _4516 = _4462;
    }
    bool _4527;
    if (_4516)
    {
        _4527 = dist < (70.0 - (50.0 * v_2186.f.aoParams.y));
    }
    else
    {
        _4527 = _4516;
    }
    bool pane = _4527;
    float _4530;
    if (ground)
    {
        _4530 = fast::max(wet, fast::max(0.300000011920928955078125 * cnight, 0.519999980926513671875 * soaked));
    }
    else
    {
        _4530 = 0.0;
    }
    float film = _4530;
    bool _4561;
    if (!pane)
    {
        bool _4551 = film > (0.0199999995529651641845703125 + (0.100000001490116119384765625 * v_2186.f.aoParams.y));
        bool _4560;
        if (_4551)
        {
            _4560 = dist < (170.0 - (100.0 * v_2186.f.aoParams.y));
        }
        else
        {
            _4560 = _4551;
        }
        _4561 = _4560;
    }
    else
    {
        _4561 = pane;
    }
    if (_4561)
    {
        float3 _4566;
        if (ground)
        {
            _4566 = fast::normalize(mix(N, float3(0.0, 1.0, 0.0), float3(0.75)) + (float3(rings.x, 0.0, rings.y) * 0.100000001490116119384765625));
        }
        else
        {
            _4566 = fast::normalize(in.vNormal);
        }
        float3 M = _4566;
        float3 R_2 = reflect(-V, M);
        float _4590;
        if (ground)
        {
            _4590 = fast::max(R_2.y, 0.0199999995529651641845703125);
        }
        else
        {
            _4590 = R_2.y;
        }
        R_2.y = _4590;
        float param_67 = dot(M, V);
        float c = 1.0 - saturate0(param_67);
        float c2 = c * c;
        float F_1 = (ground ? 0.02999999932944774627685546875 : 0.04500000178813934326171875) + (((0.949999988079071044921875 * c2) * c2) * c);
        float3 sky0_2 = mix(v_2186.f.groundColor.xyz, v_2186.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2186.f.skyZenith.w;
        float3 param_68 = R_2;
        float _4644;
        if (ground)
        {
            _4644 = mix(1.0, 0.25, wet);
        }
        else
        {
            _4644 = 0.0;
        }
        float3 param_69 = in.vWorldPos + (M * 0.0500000007450580596923828125);
        float3 param_70 = R_2;
        float param_71 = cnight;
        float3 param_72 = skyAt(param_68, v_2186);
        float3 param_73 = sky0_2;
        float param_74 = _4644;
        float3 seen = cityMirror(param_69, param_70, param_71, param_72, param_73, param_74);
        F_1 *= (ground ? film : 1.0);
        col_2 = (col_2 * (1.0 - F_1)) + (seen * F_1);
    }
    if (rough >= 0.60000002384185791015625)
    {
        col_2 += (amb * ((f0 * 0.800000011920928955078125) + ((float3(1.0) - f0) * ((fr_2 * (1.0 - rough)) * 0.5))));
    }
    else
    {
        float3 R_3 = reflect(-V, N);
        float3 _4701;
        if (glass)
        {
            float3 param_75 = R_3;
            _4701 = glassSky(param_75, v_2186);
        }
        else
        {
            float3 param_76 = R_3;
            _4701 = skyAt(param_76, v_2186);
        }
        col_2 += (_4701 * (f0 + (((float3(1.0) - f0) * fr_2) * (1.0 - rough))));
    }
    float dens_3 = v_2186.f.fogColor.w;
    float fd_3 = dist - v_2186.f.fogParams.z;
    if ((dens_3 > 0.0) && (fd_3 > 0.0))
    {
        float k_4 = fast::max(v_2186.f.fogParams.x, 9.9999997473787516355514526367188e-05);
        float h0 = v_2186.f.cameraPos.y - v_2186.f.fogParams.y;
        float dh_3 = k_4 * (in.vWorldPos.y - v_2186.f.cameraPos.y);
        float e0_3 = exp((-k_4) * h0);
        float _4768;
        if (abs(dh_3) > 0.001000000047497451305389404296875)
        {
            _4768 = (e0_3 * (1.0 - exp(-dh_3))) / dh_3;
        }
        else
        {
            _4768 = e0_3;
        }
        float fh_3 = _4768;
        float amount = fast::min(1.0 - exp(((-dens_3) * fd_3) * fast::max(fh_3, 0.0)), v_2186.f.fogParams.w);
        float param_77 = -dot(V, v_2186.f.sunDir.xyz);
        float s_2 = saturate0(param_77);
        s_2 *= s_2;
        s_2 *= s_2;
        s_2 *= s_2;
        col_2 = mix(col_2, (v_2186.f.fogColor.xyz + ((v_2186.f.sunColor.xyz * s_2) * 0.1500000059604644775390625)) * alpha, float3(amount));
    }
    out.outColor = float4(col_2, alpha);
    return out;
}

