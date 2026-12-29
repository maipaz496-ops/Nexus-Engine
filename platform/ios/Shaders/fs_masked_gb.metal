// Made by tools/shaders/build_metal.py from shaders/glsl/scene.frag NX_MASKED NX_GB. Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"
#pragma clang diagnostic ignored "-Wmissing-braces"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

template<typename T, size_t Num>
struct spvUnsafeArray
{
    T elements[Num ? Num : 1];
    
    thread T& operator [] (size_t pos) thread
    {
        return elements[pos];
    }
    constexpr const thread T& operator [] (size_t pos) const thread
    {
        return elements[pos];
    }
    
    device T& operator [] (size_t pos) device
    {
        return elements[pos];
    }
    constexpr const device T& operator [] (size_t pos) const device
    {
        return elements[pos];
    }
    
    constexpr const constant T& operator [] (size_t pos) const constant
    {
        return elements[pos];
    }
    
    threadgroup T& operator [] (size_t pos) threadgroup
    {
        return elements[pos];
    }
    constexpr const threadgroup T& operator [] (size_t pos) const threadgroup
    {
        return elements[pos];
    }
};

struct Facade
{
    float3 color;
    float glass;
    float3 N;
    float f0;
};

struct ShadowViewGPU
{
    float4x4 viewProj;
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

struct ShadowViewGPU_1
{
    float4x4 viewProj;
    float4 atlasRect;
    float4 params;
};

struct NxShadowViews
{
    ShadowViewGPU_1 views[1];
};

struct InstanceGPU
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct InstanceGPU_1
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct NxInstances
{
    InstanceGPU_1 inst[1];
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

struct MaterialParams_1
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
    MaterialParams_1 materials[1];
};

struct LightGPU_1
{
    float4 positionRange;
    float4 directionType;
    float4 color;
    float4 spot;
    float4 shadow;
};

struct NxLights
{
    LightGPU_1 lights[1];
};

struct ProbeGPU_1
{
    float4 position;
    float4 boxMin;
    float4 boxMax;
};

struct NxProbes
{
    ProbeGPU_1 probes[1];
};

constant spvUnsafeArray<float2, 16> _2788 = spvUnsafeArray<float2, 16>({ float2(-0.94201624393463134765625, -0.39906215667724609375), float2(0.94558608531951904296875, -0.768907248973846435546875), float2(-0.094184100627899169921875, -0.929388701915740966796875), float2(0.34495937824249267578125, 0.29387760162353515625), float2(-0.91588580608367919921875, 0.4577143192291259765625), float2(-0.8154423236846923828125, -0.87912464141845703125), float2(-0.38277542591094970703125, 0.2767684459686279296875), float2(0.9748439788818359375, 0.7564837932586669921875), float2(0.4432332515716552734375, -0.9751155376434326171875), float2(0.5374298095703125, -0.473734200000762939453125), float2(-0.2649691104888916015625, -0.418930232524871826171875), float2(0.79197514057159423828125, 0.19090187549591064453125), float2(-0.24188840389251708984375, 0.997065067291259765625), float2(-0.8140995502471923828125, 0.91437590122222900390625), float2(0.1998412609100341796875, 0.786413669586181640625), float2(0.14383161067962646484375, -0.141007900238037109375) });

struct fs_masked_gb_out
{
    float4 outColor [[color(0)]];
    float4 outGBuffer [[color(1)]];
};

struct fs_masked_gb_in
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
void nxFadeDiscard(const device NxInstances& v_3448, thread uint& vInstance, thread float4& gl_FragCoord)
{
    uint fw = ((device uint*)&v_3448.inst[vInstance].meta)[3u];
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125;
        float n = fract(52.98291778564453125 * fract(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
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
            discard_fragment();
        }
    }
}

static inline __attribute__((always_inline))
float ch1(thread const float2& p)
{
    float3 q = fract(p.xyx * 0.103100001811981201171875);
    q += float3(dot(q, q.yzx + float3(33.3300018310546875)));
    return fract((q.x + q.y) * q.z);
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
float3 nxGround(texture2d<float> t, thread const float2& uv, thread const float& k, sampler smp)
{
    float2 r = (float2((uv.x * 0.8090000152587890625) - (uv.y * 0.587999999523162841796875), (uv.x * 0.587999999523162841796875) + (uv.y * 0.8090000152587890625)) * 0.430000007152557373046875) + float2(0.37000000476837158203125);
    return mix(t.sample(smp, uv).xyz, t.sample(smp, r).xyz, float3(k));
}

static inline __attribute__((always_inline))
float luminance(thread const float3& c)
{
    return dot(c, float3(0.2125999927520751953125, 0.715200006961822509765625, 0.072200000286102294921875));
}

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
    float _720 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0;
    float _724 = roomHash(param_2, param_3);
    tilt = (float2(_720, _724) - float2(0.5)) * 0.02199999988079071044921875;
    float2 param_4 = key;
    float param_5 = 3.0;
    float _735 = roomHash(param_4, param_5);
    float r1 = _735;
    float2 param_6 = key;
    float param_7 = 4.0;
    float _740 = roomHash(param_6, param_7);
    float r2 = _740;
    float2 param_8 = key;
    float param_9 = 5.0;
    float _745 = roomHash(param_8, param_9);
    float r3 = _745;
    float2 param_10 = key;
    float param_11 = 6.0;
    float _751 = roomHash(param_10, param_11);
    float r4 = _751;
    float3 d = float3((-dot(V, T)) / 3.0, V.y / 3.400000095367431640625, fast::max(dot(V, N), 0.02999999932944774627685546875) / 4.5);
    if (r3 > 0.5)
    {
        p.x = 1.0 - p.x;
        d.x = -d.x;
    }
    float3 _781 = d;
    float3 _784 = d;
    float2 _788 = select(_781.xy, float2(9.9999997473787516355514526367188e-06), abs(_784.xy) < float2(9.9999997473787516355514526367188e-06));
    d.x = _788.x;
    d.y = _788.y;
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
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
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
    float3 _1097;
    if (h < 0.3400000035762786865234375)
    {
        _1097 = float3(0.07999999821186065673828125, 0.800000011920928955078125, 1.0);
    }
    else
    {
        float3 _1106;
        if (h < 0.680000007152557373046875)
        {
            _1106 = float3(1.0, 0.070000000298023223876953125, 0.4799999892711639404296875);
        }
        else
        {
            _1106 = select(float3(0.4199999868869781494140625, 0.1599999964237213134765625, 1.0), float3(1.0, 0.449999988079071044921875, 0.07999999821186065673828125), bool3(h < 0.85000002384185791015625));
        }
        _1097 = _1106;
    }
    return _1097;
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
    float3 _2142;
    if (flat_)
    {
        _2142 = mix(float3(1.0, 0.550000011920928955078125, 0.2199999988079071044921875), float3(1.0, 0.7599999904632568359375, 0.4600000083446502685546875), float3(hp.x));
    }
    else
    {
        _2142 = mix(float3(0.4199999868869781494140625, 0.800000011920928955078125, 1.0), float3(0.86000001430511474609375, 0.949999988079071044921875, 1.0), float3(hp.x));
    }
    float3 col = _2142;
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
        float3 _2219 = d;
        float3 _2221 = d;
        float2 _2225 = select(_2219.xy, float2(9.9999997473787516355514526367188e-06), abs(_2221.xy) < float2(9.9999997473787516355514526367188e-06));
        d.x = _2225.x;
        d.y = _2225.y;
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
    bool _1174 = b.x < 0.0;
    bool _1181;
    if (!_1174)
    {
        _1181 = b.y < 0.0;
    }
    else
    {
        _1181 = _1174;
    }
    bool _1189;
    if (!_1181)
    {
        _1189 = b.x > 18.0;
    }
    else
    {
        _1189 = _1181;
    }
    bool _1197;
    if (!_1189)
    {
        _1197 = b.y > 13.0;
    }
    else
    {
        _1197 = _1189;
    }
    bool _1226;
    if (!_1197)
    {
        bool _1204 = b.x > 8.5;
        bool _1211;
        if (_1204)
        {
            _1211 = b.x < 13.5;
        }
        else
        {
            _1211 = _1204;
        }
        bool _1218;
        if (_1211)
        {
            _1218 = b.y > 6.5;
        }
        else
        {
            _1218 = _1211;
        }
        bool _1225;
        if (_1218)
        {
            _1225 = b.y < 10.5;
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
        return 0.0;
    }
    float2 c = b - float2(6.30000019073486328125, 6.650000095367431640625);
    float e = length(float2(c.x / 1.35000002384185791015625, c.y));
    float2 param = b + float2(7.0);
    float h = ch1(param);
    float _1254;
    if (e < 3.2999999523162841796875)
    {
        _1254 = 210.0;
    }
    else
    {
        _1254 = (e < 5.19999980926513671875) ? 140.0 : 58.0;
    }
    return _1254 * (0.550000011920928955078125 + (0.75 * h));
}

static inline __attribute__((always_inline))
float3 cityShop(thread const float& m, thread const float& b)
{
    float2 param = float2(m, (b * 57.0) + 3.0);
    float h = ch1(param);
    float3 _1137;
    if (h < 0.36000001430511474609375)
    {
        _1137 = float3(0.02999999932944774627685546875, 0.0199999995529651641845703125, 0.0500000007450580596923828125);
    }
    else
    {
        float3 _1145;
        if (h < 0.519999980926513671875)
        {
            _1145 = float3(1.0, 0.519999980926513671875, 0.180000007152557373046875);
        }
        else
        {
            float3 _1153;
            if (h < 0.680000007152557373046875)
            {
                _1153 = float3(0.550000011920928955078125, 0.20000000298023223876953125, 1.0);
            }
            else
            {
                _1153 = select(float3(0.3499999940395355224609375, 1.0, 0.680000007152557373046875), float3(0.62000000476837158203125, 0.89999997615814208984375, 1.0), bool3(h < 0.839999973773956298828125));
            }
            _1145 = _1153;
        }
        _1137 = _1145;
    }
    return _1137;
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
                    _1509 = float3(1.0, 0.660000026226043701171875, 0.36000001430511474609375);
                }
                else
                {
                    _1509 = select(float3(1.0, 0.25, 0.64999997615814208984375), float3(0.449999988079071044921875, 0.819999992847442626953125, 1.0), bool3(r.y < 0.87999999523162841796875));
                }
                float3 win = _1509 * ((step(0.660000026226043701171875, r.x) * pane) * (0.3499999940395355224609375 + r.x));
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
float3 nxSky(thread const float3& d, constant NxFrameBlock& v_2488)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    return mix(v_2488.f.groundColor.xyz, mix(v_2488.f.skyHorizon.xyz, v_2488.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_2488.f.skyZenith.w;
}

static inline __attribute__((always_inline))
float2 nxWaterRipple(thread const float2& wp, thread const float& tm, thread const float& nearF)
{
    float2 w1 = (wp * 0.89999997615814208984375) + (float2(0.699999988079071044921875, 0.4000000059604644775390625) * tm);
    float2 w2 = (wp * 2.099999904632568359375) - (float2(0.5, -0.800000011920928955078125) * tm);
    float2 w3 = (wp * 4.69999980926513671875) + (float2(-1.10000002384185791015625, 0.60000002384185791015625) * tm);
    return float2(((cos(w1.x + (w1.y * 0.60000002384185791015625)) * 0.60000002384185791015625) + (cos((w2.x * 1.2999999523162841796875) - w2.y) * 0.3499999940395355224609375)) + ((cos(w3.x + (w3.y * 0.4000000059604644775390625)) * 0.20000000298023223876953125) * nearF), ((cos(w1.y - (w1.x * 0.5)) * 0.60000002384185791015625) + (cos((w2.y * 1.10000002384185791015625) + (w2.x * 0.699999988079071044921875)) * 0.3499999940395355224609375)) + ((cos(w3.y - (w3.x * 0.300000011920928955078125)) * 0.20000000298023223876953125) * nearF));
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
    float _1890;
    if (ax)
    {
        _1890 = u.y;
    }
    else
    {
        _1890 = u.x;
    }
    float w = _1890 * 100.0;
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
    float _1959;
    if (fast::max(o.x, o.y) < 0.0)
    {
        _1959 = 1.0;
    }
    else
    {
        _1959 = exp((-dist) * 0.300000011920928955078125);
    }
    float inner = _1959;
    return float4(((mix(shop, float3(0.449999988079071044921875, 0.4000000059604644775390625, 0.4600000083446502685546875), float3(0.3499999940395355224609375)) * (0.60000002384185791015625 * inner)) + (tube * (0.3400000035762786865234375 * exp((-dist) * 0.1599999964237213134765625)))) * night, 1.0 - (0.550000011920928955078125 * exp((-dist) * 0.89999997615814208984375)));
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
float shadowTap(thread const float2& uv, thread const float& ref, depth2d<float> tAtlas, sampler cmp)
{
    float3 _2630 = float3(uv, ref);
    return tAtlas.sample_compare(cmp, _2630.xy, _2630.z);
}

static inline __attribute__((always_inline))
float ign(thread const float2& pixel)
{
    return fract(52.98291778564453125 * fract(dot(pixel, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
}

static inline __attribute__((always_inline))
float pcf(thread const float2& uv, thread const float& ref, thread const float2& tileMin, thread const float2& tileMax, thread const uint& mode, thread const float& radius, thread const float& texel, thread const float2& pixel, depth2d<float> tAtlas, sampler cmp)
{
    if (mode == 1u)
    {
        float2 param = fast::clamp(uv, tileMin, tileMax);
        float param_1 = ref;
        return shadowTap(param, param_1, tAtlas, cmp);
    }
    if (mode == 2u)
    {
        float s = 0.0;
        for (int y = -1; y <= 1; y++)
        {
            for (int x = -1; x <= 1; x++)
            {
                float2 param_2 = fast::clamp(uv + (((float2(float(x), float(y)) * texel) * radius) * 0.66670000553131103515625), tileMin, tileMax);
                float param_3 = ref;
                s += shadowTap(param_2, param_3, tAtlas, cmp);
            }
        }
        return s / 9.0;
    }
    float2 param_4 = pixel;
    float ang = (ign(param_4) * 2.0) * 3.1415927410125732421875;
    float2x2 rot = float2x2(float2(float2(cos(ang), sin(ang))), float2(float2(-sin(ang), cos(ang))));
    float s_1 = 0.0;
    for (int i = 0; i < 16; i++)
    {
        float2 param_5 = fast::clamp(uv + (((rot * _2788[i]) * texel) * radius), tileMin, tileMax);
        float param_6 = ref;
        s_1 += shadowTap(param_5, param_6, tAtlas, cmp);
    }
    return s_1 / 16.0;
}

static inline __attribute__((always_inline))
float viewShadow(thread const ShadowViewGPU& v, thread const float3& P, thread const float3& N, thread const float& normalBias, thread const float2& pixel, constant NxFrameBlock& v_2488, depth2d<float> tAtlas, sampler cmp)
{
    float3 Pn = P + (N * (normalBias * v.params.x));
    float4 c = v.viewProj * float4(Pn, 1.0);
    float _2836 = c.w;
    float4 _2837 = c;
    float3 _2840 = _2837.xyz / float3(_2836);
    c.x = _2840.x;
    c.y = _2840.y;
    c.z = _2840.z;
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _2857 = any(uv < float2(0.0));
    bool _2864;
    if (!_2857)
    {
        _2864 = any(uv > float2(1.0));
    }
    else
    {
        _2864 = _2857;
    }
    bool _2871;
    if (!_2864)
    {
        _2871 = c.z > 1.0;
    }
    else
    {
        _2871 = _2864;
    }
    bool _2878;
    if (!_2871)
    {
        _2878 = c.z < 0.0;
    }
    else
    {
        _2878 = _2871;
    }
    if (_2878)
    {
        return 1.0;
    }
    float texel = v_2488.f.shadowParams.x;
    float2 auv = v.atlasRect.xy + (uv * v.atlasRect.zw);
    float2 tileMin = v.atlasRect.xy + float2(texel);
    float2 tileMax = (v.atlasRect.xy + v.atlasRect.zw) - float2(texel);
    float2 param = auv;
    float param_1 = c.z;
    float2 param_2 = tileMin;
    float2 param_3 = tileMax;
    uint param_4 = v_2488.f.counts.z;
    float param_5 = v_2488.f.shadowParams.y;
    float param_6 = texel;
    float2 param_7 = pixel;
    return pcf(param, param_1, param_2, param_3, param_4, param_5, param_6, param_7, tAtlas, cmp);
}

static inline __attribute__((always_inline))
uint cubeFace(thread const float3& d)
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
        return (d.x >= 0.0) ? 0u : 1u;
    }
    if (a.y >= a.z)
    {
        return (d.y >= 0.0) ? 2u : 3u;
    }
    return (d.z >= 0.0) ? 4u : 5u;
}

static inline __attribute__((always_inline))
float lightShadow(thread const LightGPU& L, thread const float3& P, thread const float3& N, thread const float& viewDepth, thread const float2& pixel, constant NxFrameBlock& v_2488, depth2d<float> tAtlas, sampler cmp, const device NxShadowViews& v_3005)
{
    int first = int(L.color.w);
    uint count = uint(L.shadow.z);
    bool _2951 = (first < 0) || (count == 0u);
    bool _2958;
    if (!_2951)
    {
        _2958 = v_2488.f.counts.z == 0u;
    }
    else
    {
        _2958 = _2951;
    }
    if (_2958)
    {
        return 1.0;
    }
    uint type = uint(L.directionType.w);
    float s;
    if (type == 0u)
    {
        if (viewDepth > v_2488.f.shadowParams.w)
        {
            return 1.0;
        }
        uint ci = count - 1u;
        for (uint i = 0u; i < count; i++)
        {
            if (viewDepth < v_2488.f.cascadeSplits[i])
            {
                ci = i;
                break;
            }
        }
        uint _3009 = uint(first) + ci;
        ShadowViewGPU param;
        param.viewProj = v_3005.views[_3009].viewProj;
        param.atlasRect = v_3005.views[_3009].atlasRect;
        param.params = v_3005.views[_3009].params;
        float3 param_1 = P;
        float3 param_2 = N;
        float param_3 = L.shadow.x;
        float2 param_4 = pixel;
        s = viewShadow(param, param_1, param_2, param_3, param_4, v_2488, tAtlas, cmp);
        float end = v_2488.f.cascadeSplits[ci];
        float _3037;
        if (ci > 0u)
        {
            _3037 = v_2488.f.cascadeSplits[ci - 1u];
        }
        else
        {
            _3037 = 0.0;
        }
        float start = _3037;
        float band = (end - start) * v_2488.f.shadowParams.z;
        float param_5 = (viewDepth - (end - band)) / fast::max(band, 0.001000000047497451305389404296875);
        float t = saturate0(param_5);
        if (t > 0.0)
        {
            float _3073;
            if ((ci + 1u) < count)
            {
                uint _3080 = (uint(first) + ci) + 1u;
                ShadowViewGPU param_6;
                param_6.viewProj = v_3005.views[_3080].viewProj;
                param_6.atlasRect = v_3005.views[_3080].atlasRect;
                param_6.params = v_3005.views[_3080].params;
                float3 param_7 = P;
                float3 param_8 = N;
                float param_9 = L.shadow.x;
                float2 param_10 = pixel;
                _3073 = viewShadow(param_6, param_7, param_8, param_9, param_10, v_2488, tAtlas, cmp);
            }
            else
            {
                _3073 = 1.0;
            }
            s = mix(s, _3073, t);
        }
    }
    else
    {
        if (type == 2u)
        {
            ShadowViewGPU param_11;
            param_11.viewProj = v_3005.views[first].viewProj;
            param_11.atlasRect = v_3005.views[first].atlasRect;
            param_11.params = v_3005.views[first].params;
            float3 param_12 = P;
            float3 param_13 = N;
            float param_14 = L.shadow.x;
            float2 param_15 = pixel;
            s = viewShadow(param_11, param_12, param_13, param_14, param_15, v_2488, tAtlas, cmp);
        }
        else
        {
            float3 param_16 = P - L.positionRange.xyz;
            uint _3139 = uint(first) + cubeFace(param_16);
            ShadowViewGPU param_17;
            param_17.viewProj = v_3005.views[_3139].viewProj;
            param_17.atlasRect = v_3005.views[_3139].atlasRect;
            param_17.params = v_3005.views[_3139].params;
            float3 param_18 = P;
            float3 param_19 = N;
            float param_20 = L.shadow.x;
            float2 param_21 = pixel;
            s = viewShadow(param_17, param_18, param_19, param_20, param_21, v_2488, tAtlas, cmp);
        }
    }
    return mix(1.0, s, L.spot.w);
}

static inline __attribute__((always_inline))
float3 F_Schlick(thread const float3& f0, thread const float& VoH)
{
    float p = pow(1.0 - VoH, 5.0);
    return f0 + ((float3(1.0) - f0) * p);
}

static inline __attribute__((always_inline))
float D_GGX(thread const float& NoH, thread const float& a)
{
    float a2 = a * a;
    float d = (((NoH * a2) - NoH) * NoH) + 1.0;
    return a2 / ((3.1415927410125732421875 * d) * d);
}

static inline __attribute__((always_inline))
float V_SmithGGXCorrelated(thread const float& NoV, thread const float& NoL, thread const float& a)
{
    float a2 = a * a;
    float gv = NoL * sqrt(((NoV * NoV) * (1.0 - a2)) + a2);
    float gl = NoV * sqrt(((NoL * NoL) * (1.0 - a2)) + a2);
    return 0.5 / fast::max(gv + gl, 9.9999997473787516355514526367188e-06);
}

static inline __attribute__((always_inline))
void addLight(thread const float3& L, thread const float3& radiance, thread const float3& N, thread const float3& V, thread const float& NoV, thread const float& a, thread const float3& f0, thread const float3& diffuseColor, thread float3& dif, thread float3& spe)
{
    float param = dot(N, L);
    float NoL = saturate0(param);
    if (NoL <= 0.0)
    {
        return;
    }
    float3 H = fast::normalize(V + L);
    float param_1 = dot(N, H);
    float NoH = saturate0(param_1);
    float param_2 = dot(V, H);
    float VoH = saturate0(param_2);
    dif += (diffuseColor * ((radiance * NoL) / float3(3.1415927410125732421875)));
    float3 param_3 = f0;
    float param_4 = VoH;
    float param_5 = NoH;
    float param_6 = a;
    float param_7 = NoV;
    float param_8 = NoL;
    float param_9 = a;
    spe += (((F_Schlick(param_3, param_4) * (D_GGX(param_5, param_6) * V_SmithGGXCorrelated(param_7, param_8, param_9))) * radiance) * NoL);
}

static inline __attribute__((always_inline))
float distanceAttenuation(thread const float& d, thread const float& range)
{
    if (d >= range)
    {
        return 0.0;
    }
    float x = d / range;
    float param = 1.0 - (((x * x) * x) * x);
    float w = saturate0(param);
    return (w * w) / ((d * d) + 1.0);
}

static inline __attribute__((always_inline))
float spotAttenuation(thread const float& cosAngle, thread const float& cosOuter, thread const float& invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate0(param);
    return t * t;
}

static inline __attribute__((always_inline))
float3 boxProject(thread const float3& P, thread const float3& R, thread const ProbeGPU& p)
{
    if (p.boxMax.w < 0.5)
    {
        return R;
    }
    float3 inv = float3(1.0) / R;
    float3 a = (p.boxMax.xyz - P) * inv;
    float3 b = (p.boxMin.xyz - P) * inv;
    float t = fast::min(fast::min(fast::max(a.x, b.x), fast::max(a.y, b.y)), fast::max(a.z, b.z));
    return (P + (R * fast::max(t, 0.0))) - p.position.xyz;
}

static inline __attribute__((always_inline))
float2 saturate0(thread const float2& x)
{
    return fast::clamp(x, float2(0.0), float2(1.0));
}

static inline __attribute__((always_inline))
Shaded shadeSurface(thread const bool& frontFacing, constant NxFrameBlock& v_2488, depth2d<float> tAtlas, sampler cmp, const device NxShadowViews& v_3005, sampler smp, const device NxInstances& v_3448, thread uint& vInstance, const device NxMaterials& v_3471, thread float2& vUV, thread float2& vUV1, texture2d<float> tBase, sampler clampSmp, thread float3& vWorldPos, texture2d<float> tNormal, texture2d<float> tMetal, texture2d<float> tRough, texture2d<float> tAO, texture2d<float> tEmissive, thread float3& vNormal, thread float4& vTangent, const device NxLights& v_4030, texture2d<float> tSSAO, thread float4& gl_FragCoord, texture2d<float> tDFG, thread float& vViewDepth, const device NxProbes& v_5366, texturecube<float> tLocalProbe, texturecube<float> tSkyProbe, texture2d<float> tPlanar, texture2d<float> tRefract)
{
    InstanceGPU I;
    I.model = v_3448.inst[vInstance].model;
    I.normalMat = v_3448.inst[vInstance].normalMat;
    I.meta = v_3448.inst[vInstance].meta;
    I.lights = v_3448.inst[vInstance].lights;
    MaterialParams m;
    m.baseColor = v_3471.materials[I.meta.x].baseColor;
    m.emissive = v_3471.materials[I.meta.x].emissive;
    m.mrsn = v_3471.materials[I.meta.x].mrsn;
    m.aoClip = v_3471.materials[I.meta.x].aoClip;
    m.uvTransform = v_3471.materials[I.meta.x].uvTransform;
    m.flags = v_3471.materials[I.meta.x].flags;
    uint flags = m.flags.x;
    uint uvSets = m.flags.y;
    spvUnsafeArray<float2, 2> _3520 = spvUnsafeArray<float2, 2>({ (vUV * m.uvTransform.xy) + m.uvTransform.zw, (vUV1 * m.uvTransform.xy) + m.uvTransform.zw });
    spvUnsafeArray<float2, 2> uvT;
    uvT = _3520;
    float4 base;
    if ((flags & 512u) != 0u)
    {
        float4 wgt = tBase.sample(clampSmp, vUV);
        wgt /= float4(fast::max(((wgt.x + wgt.y) + wgt.z) + wgt.w, 9.9999997473787516355514526367188e-05));
        float2 wq = vWorldPos.xz + v_2488.f.worldOrigin.xz;
        float2 tuv = wq * m.uvTransform.xy;
        float2 param = wq * 0.10999999940395355224609375;
        float2 param_1 = (wq * 0.310000002384185791015625) + float2(7.0);
        float turn = smoothstep(0.37999999523162841796875, 0.62000000476837158203125, (cnoise(param) * 0.60000002384185791015625) + (cnoise(param_1) * 0.4000000059604644775390625));
        float2 param_2 = wq * 0.0170000009238719940185546875;
        float2 param_3 = (wq * 0.05200000107288360595703125) + float2(31.0);
        float broad = (cnoise(param_2) * 0.60000002384185791015625) + (cnoise(param_3) * 0.4000000059604644775390625);
        float2 param_4 = tuv;
        float param_5 = turn;
        float3 g0 = nxGround(tNormal, param_4, param_5, smp);
        float2 param_6 = tuv;
        float param_7 = turn;
        float3 g1 = nxGround(tMetal, param_6, param_7, smp);
        float2 param_8 = tuv;
        float param_9 = turn;
        float3 g2 = nxGround(tRough, param_8, param_9, smp);
        float2 param_10 = tuv;
        float param_11 = turn;
        float3 g3 = nxGround(tAO, param_10, param_11, smp);
        float3 param_12 = g0;
        float3 param_13 = g1;
        float3 param_14 = g2;
        float3 param_15 = g3;
        float4 hi = wgt + ((float4(luminance(param_12), luminance(param_13), luminance(param_14), luminance(param_15)) * 0.550000011920928955078125) * step(float4(0.0040000001899898052215576171875), wgt));
        hi = fast::max(hi - float4(fast::max(fast::max(hi.x, hi.y), fast::max(hi.z, hi.w)) - 0.2199999988079071044921875), float4(0.0)) * step(float4(0.0040000001899898052215576171875), wgt);
        hi /= float4(fast::max(((hi.x + hi.y) + hi.z) + hi.w, 9.9999997473787516355514526367188e-05));
        base = float4(((((g0 * hi.x) + (g1 * hi.y)) + (g2 * hi.z)) + (g3 * hi.w)) * mix(float3(0.800000011920928955078125, 0.839999973773956298828125, 0.86000001430511474609375), float3(1.15999996662139892578125, 1.12000000476837158203125, 1.03999996185302734375), float3(broad)), 1.0) * m.baseColor;
    }
    else
    {
        base = tBase.sample(smp, uvT[(uvSets >> 0u) & 1u]) * m.baseColor;
    }
    float3 emissive = (tEmissive.sample(smp, uvT[(uvSets >> 5u) & 1u]).xyz * m.emissive.xyz) * m.emissive.w;
    Shaded s;
    s.alpha = base.w;
    s.roughness = 1.0;
    s.reflectivity = 0.0;
    float3 N = fast::normalize(vNormal);
    if (!frontFacing)
    {
        N = -N;
    }
    s.N = N;
    if ((flags & 4u) != 0u)
    {
        float3 _3781;
        if (vUV1.y > 0.0)
        {
            float3 param_16 = base.xyz;
            float3 param_17 = vTangent.xyz;
            float2 param_18 = vUV1;
            float param_19 = m.mrsn.y;
            float3 param_20 = vWorldPos;
            float3 param_21 = fast::normalize(v_2488.f.cameraPos.xyz - vWorldPos);
            float3 param_22 = mix(v_2488.f.groundColor.xyz, v_2488.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2488.f.skyZenith.w;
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
        float3 T = fast::normalize(vTangent.xyz);
        float3 W = N;
        float2 param_23 = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 param_24 = W;
        float3 param_25 = T;
        float3 param_26 = fast::normalize(v_2488.f.cameraPos.xyz - vWorldPos);
        float param_27 = m.emissive.w;
        float3 param_28 = mix(v_2488.f.groundColor.xyz, v_2488.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2488.f.skyZenith.w;
        float3 param_29 = m.baseColor.xyz;
        float2 param_30;
        float3 _3882 = nxRoom(tBase, smp, param_23, param_24, param_25, param_26, param_27, param_28, param_29, param_30);
        float2 tilt = param_30;
        emissive = _3882;
        base.x = 0.0;
        base.y = 0.0;
        base.z = 0.0;
        N = fast::normalize((W + (T * tilt.x)) + float3(0.0, tilt.y, 0.0));
    }
    if ((flags & 2048u) != 0u)
    {
        float2 fuv = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 toE = v_2488.f.cameraPos.xyz - vWorldPos;
        float dist = length(toE);
        float3 V = toE / float3(dist);
        float param_31 = m.emissive.w;
        float night = saturate0(param_31);
        float y0 = fast::max(vWorldPos.y - 5.0, 0.0);
        float3 T_1 = fast::normalize(vTangent.xyz);
        float3 sky0 = mix(v_2488.f.groundColor.xyz, v_2488.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2488.f.skyZenith.w;
        float2 param_32 = floor(v_3448.inst[vInstance].model[3].xz * 0.100000001490116119384765625);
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
        float glint = 0.0;
        float3 li = mix(v_2488.f.groundColor.xyz, v_2488.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_2488.f.skyZenith.w;
        float3 R = reflect(-V, w.N);
        for (uint i = 0u; i < min(v_2488.f.counts.x, 2u); i++)
        {
            float param_43 = -dot(N, v_4030.lights[i].directionType.xyz);
            li += (v_4030.lights[i].color.xyz * (saturate0(param_43) * 0.3183098733425140380859375));
        }
        float param_44 = dot(N, V);
        float NoV = saturate0(param_44);
        float fr = 1.0 - NoV;
        fr = (((fr * fr) * fr) * fr) * fr;
        float F = w.f0 + ((1.0 - w.f0) * fr);
        float param_45 = R.y;
        float3 skyR = mix(v_2488.f.skyHorizon.xyz, v_2488.f.skyZenith.xyz, float3(saturate0(param_45))) * v_2488.f.skyZenith.w;
        float param_46 = dot(R, v_2488.f.sunDir.xyz);
        float sg = saturate0(param_46);
        sg *= sg;
        sg *= sg;
        sg *= sg;
        skyR += (v_2488.f.sunColor.xyz * ((0.0500000007450580596923828125 * sg) + (0.550000011920928955078125 * pow(sg, 40.0))));
        float3 _4128;
        if (dist < 420.0)
        {
            float3 param_47 = vWorldPos;
            float3 param_48 = R;
            float param_49 = night;
            float3 param_50 = skyR;
            float3 param_51 = sky0;
            float param_52 = smoothstep(30.0, 200.0, dist);
            _4128 = cityMirror(param_47, param_48, param_49, param_50, param_51, param_52);
        }
        else
        {
            float param_53 = 1.0 - (R.y * 2.0);
            _4128 = mix(skyR, sky0 * 0.4000000059604644775390625, float3(0.449999988079071044921875 * saturate0(param_53)));
        }
        float3 mirror = _4128;
        float2 param_54 = float2(seed * 31.0, 4.0);
        float param_55 = ch1(param_54);
        float3 tube = cityNeon(param_55);
        float3 param_56 = R;
        float3 wall = (base.xyz * (li + (tube * ((night * 0.4199999868869781494140625) * exp((-y0) * 0.085000000894069671630859375))))) + ((nxSky(param_56, v_2488) * (0.039999999105930328369140625 + (0.5 * fr))) * 0.3499999940395355224609375);
        float strip = tEmissive.sample(smp, fuv).z;
        float3 col = mix(wall, (w.color * (1.0 - F)) + ((mirror * F) * mix(float3(0.800000011920928955078125, 0.930000007152557373046875, 1.0), float3(1.0), float3(fr))), float3(w.glass)) + ((tube * strip) * mix(0.0599999986588954925537109375, 0.85000002384185791015625, night));
        s.diffuse = col;
        s.specular = float3(0.0);
        s.roughness = mix(0.800000011920928955078125, 0.100000001490116119384765625, w.glass);
        return s;
    }
    float metallic;
    float roughness;
    float ao;
    if ((flags & 512u) != 0u)
    {
        metallic = 1.0;
        roughness = 1.0;
        ao = 1.0;
        float near = 1.0 - smoothstep(12.0, 70.0, length(vWorldPos - v_2488.f.cameraPos.xyz));
        float3 param_57 = base.xyz;
        float hl = luminance(param_57);
        float3 sx = dfdx(vWorldPos);
        float3 sy = dfdy(vWorldPos);
        float3 r1 = cross(sy, N);
        float3 r2 = cross(N, sx);
        float det = dot(sx, r1);
        float3 slope = (((r1 * dfdx(hl)) + (r2 * dfdy(hl))) * sign(det)) * (0.300000011920928955078125 * near);
        N = fast::normalize((N * abs(det)) - slope);
    }
    else
    {
        if ((flags & 1u) != 0u)
        {
            float3 orm = tMetal.sample(smp, uvT[(uvSets >> 2u) & 1u]).xyz;
            ao = orm.x;
            roughness = orm.y;
            metallic = orm.z;
        }
        else
        {
            if ((flags & 128u) != 0u)
            {
                float2 mr = tMetal.sample(smp, uvT[(uvSets >> 2u) & 1u]).yz;
                roughness = mr.x;
                metallic = mr.y;
                ao = tAO.sample(smp, uvT[(uvSets >> 4u) & 1u]).x;
            }
            else
            {
                metallic = tMetal.sample(smp, uvT[(uvSets >> 2u) & 1u]).x;
                roughness = tRough.sample(smp, uvT[(uvSets >> 3u) & 1u]).x;
                ao = tAO.sample(smp, uvT[(uvSets >> 4u) & 1u]).x;
            }
        }
    }
    if ((flags & 256u) != 0u)
    {
        ao = 1.0;
    }
    float param_58 = metallic * m.mrsn.x;
    metallic = saturate0(param_58);
    roughness = fast::clamp(roughness * m.mrsn.y, 0.04500000178813934326171875, 1.0);
    ao = mix(1.0, ao, m.aoClip.x);
    if (v_2488.f.aoParams.x > 0.5)
    {
        ao *= tSSAO.sample(clampSmp, (gl_FragCoord.xy * v_2488.f.renderParams.xy)).x;
    }
    if ((flags & 256u) != 0u)
    {
        float tm = v_2488.f.cameraParams.y;
        float2 wp = vWorldPos.xz;
        float camDist = length(vWorldPos - v_2488.f.cameraPos.xyz);
        float param_59 = (camDist - 8.0) / 80.0;
        float nearF = 1.0 - saturate0(param_59);
        float2 flow = vTangent.xz;
        float2 rip;
        if (dot(flow, flow) > 9.9999997473787516355514526367188e-05)
        {
            float p0 = fract(tm * 0.25);
            float p1 = fract((tm * 0.25) + 0.5);
            float k = abs((2.0 * p0) - 1.0);
            float2 param_60 = wp - (flow * (p0 * 4.0));
            float param_61 = tm;
            float param_62 = nearF;
            float2 param_63 = wp - (flow * (p1 * 4.0));
            float param_64 = tm;
            float param_65 = nearF;
            rip = mix(nxWaterRipple(param_60, param_61, param_62), nxWaterRipple(param_63, param_64, param_65), float2(k));
        }
        else
        {
            float2 param_66 = wp;
            float param_67 = tm;
            float param_68 = nearF;
            rip = nxWaterRipple(param_66, param_67, param_68);
        }
        float2 push = float2(0.0);
        for (uint ri = 0u; ri < 8u; ri++)
        {
            float4 rp = v_2488.f.waterRipples[ri];
            if (rp.w <= 0.001000000047497451305389404296875)
            {
                continue;
            }
            float2 dv = vWorldPos.xz - rp.xy;
            float r = length(dv);
            float d = r - (rp.z * 2.400000095367431640625);
            if (abs(d) > 3.0)
            {
                continue;
            }
            float env = exp(((-d) * d) * 1.2999999523162841796875);
            float amp = (rp.w * exp((-rp.z) * 0.800000011920928955078125)) / (1.0 + (r * 0.5));
            push += ((dv / float2(r + 0.001000000047497451305389404296875)) * ((env * ((7.0 * cos(d * 7.0)) - ((2.599999904632568359375 * d) * sin(d * 7.0)))) * amp));
        }
        N = fast::normalize((N + (float3(rip.x, 0.0, rip.y) * (0.02500000037252902984619140625 + (0.054999999701976776123046875 * nearF)))) + (float3(push.x, 0.0, push.y) * 0.0500000007450580596923828125));
        roughness = fast::clamp(roughness, mix(0.039999999105930328369140625, 0.100000001490116119384765625, nearF), 0.5);
    }
    if ((flags & 8u) != 0u)
    {
        float3 nt = (tNormal.sample(smp, uvT[(uvSets >> 1u) & 1u]).xyz * 2.0) - float3(1.0);
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _4662 = nt;
        float2 _4664 = _4662.xy * m.mrsn.w;
        nt.x = _4664.x;
        nt.y = _4664.y;
        float3 T_2 = fast::normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        float3 B = cross(N, T_2) * vTangent.w;
        N = fast::normalize(((T_2 * nt.x) + (B * nt.y)) + (N * nt.z));
    }
    float cnight = 0.0;
    float wet = 0.0;
    float soaked = v_2488.f.renderParams.z;
    float rain = v_2488.f.renderParams.w;
    float2 rings = float2(0.0);
    float3 bounce = float3(0.0);
    bool street = (flags & 4096u) != 0u;
    if (street)
    {
        float param_69 = (m.emissive.w - 0.60000002384185791015625) * 2.5;
        cnight = saturate0(param_69);
        float dist_1 = length(v_2488.f.cameraPos.xyz - vWorldPos);
        bool _4737 = dist_1 < 220.0;
        bool _4743;
        if (_4737)
        {
            _4743 = vWorldPos.y < 9.0;
        }
        else
        {
            _4743 = _4737;
        }
        bool _4749;
        if (_4743)
        {
            _4749 = vWorldPos.y > (-1.0);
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
            _4750 = float4(0.0, 0.0, 0.0, 1.0);
        }
        float4 foot = _4750;
        if (vNormal.y > 0.699999988079071044921875)
        {
            bounce = foot.xyz * 0.62000000476837158203125;
            ao *= foot.w;
            float2 q = vWorldPos.xz;
            float2 param_72 = q * 0.12999999523162841796875;
            float2 param_73 = (q * 0.4699999988079071044921875) + float2(9.0);
            float2 param_74 = q * 1.89999997615814208984375;
            float n = (cnoise(param_72) + (0.449999988079071044921875 * cnoise(param_73))) + (0.1599999964237213134765625 * cnoise(param_74));
            wet = (smoothstep(mix(0.800000011920928955078125, 0.5, soaked), mix(0.980000019073486328125, 0.86000001430511474609375, soaked), n) * fast::max(mix(0.550000011920928955078125, 1.0, cnight), soaked)) * (1.0 - smoothstep(160.0, 260.0, dist_1));
            N = fast::normalize(mix(N, float3(0.0, 1.0, 0.0), float3(0.939999997615814208984375 * wet)));
            float4 _4829 = base;
            float3 _4831 = _4829.xyz * (((1.0 - (0.449999988079071044921875 * wet)) - (0.119999997317790985107421875 * cnight)) * (1.0 - (0.300000011920928955078125 * soaked)));
            base.x = _4831.x;
            base.y = _4831.y;
            base.z = _4831.z;
            if ((rain > 0.0) && (dist_1 < 30.0))
            {
                float2 param_75 = q;
                float param_76 = v_2488.f.cameraParams.y;
                float param_77 = 0.25 + (0.550000011920928955078125 * rain);
                rings = cityDrops(param_75, param_76, param_77) * ((0.3499999940395355224609375 + (0.64999997615814208984375 * wet)) * (1.0 - (dist_1 / 30.0)));
                N = fast::normalize(N + (float3(rings.x, 0.0, rings.y) * 0.449999988079071044921875));
            }
        }
        else
        {
            float2 param_78 = floor(vWorldPos.xz * 0.0199999995529651641845703125) + float2(3.0);
            float param_79 = ch1(param_78);
            bounce = cityNeon(param_79) * ((cnight * 0.20000000298023223876953125) * exp((-abs(vWorldPos.y - 5.0)) * 0.2199999988079071044921875));
        }
    }
    float2 suv0 = uvT[(uvSets >> 5u) & 1u];
    s.N = N;
    s.roughness = roughness;
    float3 P = vWorldPos;
    float3 V_1 = fast::normalize(v_2488.f.cameraPos.xyz - P);
    float NoV_1 = fast::max(dot(N, V_1), 9.9999997473787516355514526367188e-05);
    float a = roughness * roughness;
    float3 f0 = mix(float3(0.07999999821186065673828125 * m.mrsn.z), base.xyz, float3(metallic));
    float3 diffuseColor = base.xyz * (1.0 - metallic);
    float2 dfg = tDFG.sample(clampSmp, float2(NoV_1, roughness), level(0.0)).xy;
    float3 energyComp = float3(1.0) + (f0 * ((1.0 / fast::max(dfg.x + dfg.y, 0.001000000047497451305389404296875)) - 1.0));
    float3 param_80 = (f0 * dfg.x) + float3(dfg.y);
    float param_81 = luminance(param_80) * (1.0 - roughness);
    s.reflectivity = saturate0(param_81);
    if ((flags & 256u) != 0u)
    {
        float fr_1 = pow(1.0 - NoV_1, 4.0);
        float param_82 = mix(s.alpha, 1.0, fr_1);
        s.alpha = saturate0(param_82);
        s.reflectivity = fast::max(s.reflectivity, mix(0.25, 0.89999997615814208984375, fr_1));
    }
    float3 dif = float3(0.0);
    float3 spe = float3(0.0);
    float2 pixel = gl_FragCoord.xy;
    LightGPU L;
    for (uint i_1 = 0u; i_1 < v_2488.f.counts.x; i_1++)
    {
        L.positionRange = v_4030.lights[i_1].positionRange;
        L.directionType = v_4030.lights[i_1].directionType;
        L.color = v_4030.lights[i_1].color;
        L.spot = v_4030.lights[i_1].spot;
        L.shadow = v_4030.lights[i_1].shadow;
        LightGPU param_83 = L;
        float3 param_84 = P;
        float3 param_85 = N;
        float param_86 = vViewDepth;
        float2 param_87 = pixel;
        float sh = lightShadow(param_83, param_84, param_85, param_86, param_87, v_2488, tAtlas, cmp, v_3005);
        if (sh > 0.0)
        {
            float3 Ls = -L.directionType.xyz;
            bool _5053 = v_2488.f.sunDir.w > 0.0;
            bool _5063;
            if (_5053)
            {
                _5063 = dot(Ls, v_2488.f.sunDir.xyz) > 0.99989998340606689453125;
            }
            else
            {
                _5063 = _5053;
            }
            if (_5063)
            {
                float sr = 0.0046999999321997165679931640625 * fast::max(v_2488.f.sunDir.w, 0.100000001490116119384765625);
                float3 Rr = reflect(-V_1, N);
                float3 cr = (Rr * dot(Ls, Rr)) - Ls;
                float param_88 = sr / fast::max(length(cr), 9.9999997473787516355514526367188e-06);
                float3 Lc = fast::normalize(Ls + (cr * saturate0(param_88)));
                float param_89 = a + sr;
                float ap = saturate0(param_89);
                float norm = (a / ap) * (a / ap);
                float3 sp = float3(0.0);
                float3 d0 = float3(0.0);
                float3 s1 = float3(0.0);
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
        L_1.positionRange = v_4030.lights[idx].positionRange;
        L_1.directionType = v_4030.lights[idx].directionType;
        L_1.color = v_4030.lights[idx].color;
        L_1.spot = v_4030.lights[idx].spot;
        L_1.shadow = v_4030.lights[idx].shadow;
        float3 toL = L_1.positionRange.xyz - P;
        float d_1 = length(toL);
        float3 Ld = toL / float3(fast::max(d_1, 9.9999997473787516355514526367188e-05));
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
        if (att <= 0.0)
        {
            continue;
        }
        LightGPU param_125 = L_1;
        float3 param_126 = P;
        float3 param_127 = N;
        float param_128 = vViewDepth;
        float2 param_129 = pixel;
        float sh_1 = lightShadow(param_125, param_126, param_127, param_128, param_129, v_2488, tAtlas, cmp, v_3005);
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
    float probeMips = v_2488.f.groundColor.w;
    float3 prefiltered;
    float3 irradiance;
    if (probeMips > 0.0)
    {
        uint probe = (I.meta.z >> uint(8)) & 255u;
        float intensity = v_2488.f.aoParams.z;
        if (probe != 255u)
        {
            ProbeGPU p;
            p.position = v_5366.probes[probe].position;
            p.boxMin = v_5366.probes[probe].boxMin;
            p.boxMax = v_5366.probes[probe].boxMax;
            float mips = p.boxMin.w;
            float3 param_140 = P;
            float3 param_141 = R_1;
            ProbeGPU param_142 = p;
            prefiltered = tLocalProbe.sample(clampSmp, boxProject(param_140, param_141, param_142), level(roughness * (mips - 1.0))).xyz * p.position.w;
            float3 param_143 = P;
            float3 param_144 = N;
            ProbeGPU param_145 = p;
            irradiance = tLocalProbe.sample(clampSmp, boxProject(param_143, param_144, param_145), level(mips - 1.0)).xyz * p.position.w;
        }
        else
        {
            prefiltered = tSkyProbe.sample(clampSmp, R_1, level(roughness * (probeMips - 1.0))).xyz;
            irradiance = tSkyProbe.sample(clampSmp, N, level(probeMips - 1.0)).xyz;
        }
        prefiltered *= (intensity * v_2488.f.skyZenith.w);
        irradiance *= (intensity * v_2488.f.skyZenith.w);
    }
    else
    {
        irradiance = mix(v_2488.f.groundColor.xyz, v_2488.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_2488.f.skyZenith.w;
        float param_146 = R_1.y;
        float param_147 = 0.5 + (R_1.y * 2.0);
        prefiltered = mix(v_2488.f.groundColor.xyz, mix(v_2488.f.skyHorizon.xyz, v_2488.f.skyZenith.xyz, float3(saturate0(param_146))), float3(saturate0(param_147))) * v_2488.f.skyZenith.w;
    }
    float param_148 = (pow(NoV_1 + ao, exp2(((-16.0) * a) - 1.0)) - 1.0) + ao;
    float specAO = mix(1.0, saturate0(param_148), v_2488.f.aoParams.y);
    s.diffuse = dif + ((diffuseColor * irradiance) * ao);
    s.specular = (spe + (((prefiltered * ((f0 * dfg.x) + float3(dfg.y))) * energyComp) * specAO)) + emissive;
    if (street)
    {
        bool ground = vNormal.y > 0.699999988079071044921875;
        bool _5550 = !ground;
        bool _5556;
        if (_5550)
        {
            _5556 = m.emissive.x > 0.0;
        }
        else
        {
            _5556 = _5550;
        }
        bool _5610;
        if (_5556)
        {
            bool _5562 = suv0.y < 0.3125;
            bool _5582;
            if (!_5562)
            {
                bool _5569 = suv0.y < 0.625;
                bool _5575;
                if (_5569)
                {
                    _5575 = suv0.x > 0.5;
                }
                else
                {
                    _5575 = _5569;
                }
                bool _5581;
                if (_5575)
                {
                    _5581 = suv0.x < 0.75;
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
                bool _5588 = suv0.y > 0.75;
                bool _5595;
                if (_5588)
                {
                    _5595 = suv0.y < 0.875;
                }
                else
                {
                    _5595 = _5588;
                }
                bool _5602;
                if (_5595)
                {
                    _5602 = suv0.x > 0.4375;
                }
                else
                {
                    _5602 = _5595;
                }
                bool _5608;
                if (_5602)
                {
                    _5608 = suv0.x < 0.625;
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
            _5613 = fast::max(wet, fast::max(0.300000011920928955078125 * cnight, 0.519999980926513671875 * soaked));
        }
        else
        {
            _5613 = 0.0;
        }
        float film = _5613;
        s.diffuse += (diffuseColor * bounce);
        if (pane || (film > 0.0199999995529651641845703125))
        {
            float3 _5640;
            if (ground)
            {
                _5640 = fast::normalize(mix(N, float3(0.0, 1.0, 0.0), float3(0.75)) + (float3(rings.x, 0.0, rings.y) * 0.100000001490116119384765625));
            }
            else
            {
                _5640 = fast::normalize(vNormal);
            }
            float3 M = _5640;
            float3 Q = reflect(-V_1, M);
            float _5664;
            if (ground)
            {
                _5664 = fast::max(Q.y, 0.0199999995529651641845703125);
            }
            else
            {
                _5664 = Q.y;
            }
            Q.y = _5664;
            float param_149 = dot(M, V_1);
            float c = 1.0 - saturate0(param_149);
            float c2 = c * c;
            float F_1 = (ground ? 0.02999999932944774627685546875 : 0.04500000178813934326171875) + (((0.949999988079071044921875 * c2) * c2) * c);
            float3 param_150 = Q;
            float _5716;
            if (ground)
            {
                _5716 = mix(1.0, 0.25, wet);
            }
            else
            {
                _5716 = 0.0;
            }
            float3 param_151 = P + (M * 0.0500000007450580596923828125);
            float3 param_152 = Q;
            float param_153 = cnight;
            float3 param_154 = nxSky(param_150, v_2488);
            float3 param_155 = mix(v_2488.f.groundColor.xyz, v_2488.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2488.f.skyZenith.w;
            float param_156 = _5716;
            float3 seen = cityMirror(param_151, param_152, param_153, param_154, param_155, param_156);
            F_1 *= (ground ? film : 1.0);
            s.diffuse *= (1.0 - F_1);
            s.specular = (s.specular * (1.0 - F_1)) + (seen * F_1);
        }
    }
    bool _5755 = (flags & 256u) == 0u;
    bool _5762;
    if (_5755)
    {
        _5762 = v_2488.f.waterCaustics.x > 0.5;
    }
    else
    {
        _5762 = _5755;
    }
    bool _5770;
    if (_5762)
    {
        _5770 = P.y < v_2488.f.waterCaustics.y;
    }
    else
    {
        _5770 = _5762;
    }
    if (_5770)
    {
        float wd = v_2488.f.waterCaustics.y - P.y;
        float tc = v_2488.f.cameraParams.y * 0.60000002384185791015625;
        float2 cp = P.xz * 0.699999988079071044921875;
        float2 param_157 = ((P.xz * 0.800000011920928955078125) + (v_2488.f.worldOrigin.xz * 0.800000011920928955078125)) + (float2(0.5, 0.3499999940395355224609375) * tc);
        float c1 = cnoise(param_157);
        float2 param_158 = ((P.xz * 1.25) + (v_2488.f.worldOrigin.xz * 1.25)) - (float2(0.4000000059604644775390625, 0.60000002384185791015625) * tc);
        float c2_1 = cnoise(param_158);
        float param_159 = N.y;
        float param_160 = v_2488.f.sunDir.y * 2.0;
        float caus = ((((pow(1.0 - abs((c1 + c2_1) - 1.0), 14.0) * 1.7999999523162841796875) * exp((-wd) * 0.300000011920928955078125)) * smoothstep(0.0, 0.25, wd)) * saturate0(param_159)) * saturate0(param_160);
        s.diffuse += (((((diffuseColor * v_2488.f.sunColor.xyz) * caus) * v_2488.f.waterCaustics.z) * ao) * (1.0 - smoothstep(25.0, 110.0, length(P - v_2488.f.cameraPos.xyz))));
    }
    if ((flags & 256u) != 0u)
    {
        float2 suv = gl_FragCoord.xy * v_2488.f.renderParams.xy;
        float2 dN = N.xz - fast::normalize(vNormal).xz;
        float fr_2 = pow(1.0 - NoV_1, 4.0);
        float F_2 = mix(0.0199999995529651641845703125, 0.85000002384185791015625, fr_2);
        float3 refl = prefiltered;
        if (v_2488.f.waterParams.x > 0.5)
        {
            float2 param_161 = suv + (dN * 0.5);
            float param_162 = v_2488.f.waterParams.z;
            refl = mix(refl, tPlanar.sample(clampSmp, saturate0(param_161)).xyz, float3(saturate0(param_162)));
        }
        s.specular = (spe + (((refl * F_2) * energyComp) * specAO)) + emissive;
        if (v_2488.f.waterParams.y > 0.5)
        {
            float2 param_163 = suv + ((dN * v_2488.f.waterParams.w) * 10.0);
            float3 seen_1 = tRefract.sample(clampSmp, saturate0(param_163)).xyz;
            float param_164 = s.alpha;
            s.diffuse = mix(seen_1, s.diffuse, float3(saturate0(param_164))) * (1.0 - F_2);
            s.alpha = 1.0;
        }
        float steep = 1.0 - fast::normalize(vNormal).y;
        float2 fp = (vWorldPos.xz * 3.099999904632568359375) + (float2(0.4000000059604644775390625, 0.300000011920928955078125) * v_2488.f.cameraParams.y);
        float breakup = 0.550000011920928955078125 + ((0.449999988079071044921875 * sin(fp.x)) * sin((fp.y * 1.2999999523162841796875) + (fp.x * 0.5)));
        float param_165 = (length(vWorldPos - v_2488.f.cameraPos.xyz) - 40.0) / 120.0;
        float foam = (smoothstep(0.2199999988079071044921875, 0.449999988079071044921875, steep) * breakup) * (1.0 - saturate0(param_165));
        float3 shore = tAO.sample(clampSmp, vUV).xyz;
        bool _6032 = shore.z < 0.980000019073486328125;
        bool _6039;
        if (_6032)
        {
            _6039 = shore.x < 0.9900000095367431640625;
        }
        else
        {
            _6039 = _6032;
        }
        if (_6039)
        {
            float deep = shore.x * 8.0;
            float wide = fast::max(shore.z * 8.0, 0.0500000007450580596923828125);
            float tm_1 = v_2488.f.cameraParams.y;
            float far = smoothstep(60.0, 420.0, length(vWorldPos - v_2488.f.cameraPos.xyz));
            float2 q_1 = vWorldPos.xz + v_2488.f.worldOrigin.xz;
            float2 param_166 = (q_1 * 0.550000011920928955078125) + (float2(0.100000001490116119384765625, 0.0599999986588954925537109375) * tm_1);
            float n1 = mix(cnoise(param_166), 0.5, far);
            float2 param_167 = (q_1 * 1.35000002384185791015625) - (float2(0.119999997317790985107421875, 0.17000000178813934326171875) * tm_1);
            float n2 = cnoise(param_167);
            float2 param_168 = ((q_1 * 0.20999999344348907470703125) + float2(11.0)) + float2(tm_1 * 0.0500000007450580596923828125);
            float n3 = cnoise(param_168);
            float web = mix(smoothstep(0.0500000007450580596923828125 + (0.2199999988079071044921875 * n3), 0.0, abs((n1 + n2) - 1.0)), 0.3499999940395355224609375, far);
            float rim = smoothstep(wide * 0.449999988079071044921875, 0.0, deep + (((n1 - 0.5) * wide) * 0.3499999940395355224609375));
            float roll = (smoothstep(0.7200000286102294921875, 1.0, sin((((deep / wide) * 7.0) + (tm_1 * 0.800000011920928955078125)) + ((n1 - 0.5) * 3.0))) * smoothstep(wide * 1.7000000476837158203125, wide * 0.300000011920928955078125, deep)) * mix(smoothstep(0.3499999940395355224609375, 0.64999997615814208984375, n2), 0.5, far);
            float param_169 = ((rim * (0.449999988079071044921875 + (0.550000011920928955078125 * web))) + (roll * 0.699999988079071044921875)) + ((smoothstep(wide * 1.39999997615814208984375, 0.0, deep) * web) * 0.3499999940395355224609375);
            foam = fast::max(foam, shore.y * saturate0(param_169));
            float param_170 = foam;
            s.alpha = fast::max(s.alpha, saturate0(param_170));
        }
        float3 white = irradiance;
        for (uint i_2 = 0u; i_2 < min(v_2488.f.counts.x, 2u); i_2++)
        {
            float param_171 = -((device float*)&v_4030.lights[i_2].directionType)[1u];
            white += (v_4030.lights[i_2].color.xyz * (saturate0(param_171) / 3.1415927410125732421875));
        }
        float param_172 = foam;
        s.diffuse = mix(s.diffuse, float3(0.86000001430511474609375, 0.89999997615814208984375, 0.920000016689300537109375) * white, float3(saturate0(param_172) * 0.920000016689300537109375));
        float param_173 = foam;
        s.specular *= (1.0 - (0.800000011920928955078125 * saturate0(param_173)));
    }
    return s;
}

static inline __attribute__((always_inline))
float3 applyFog(thread const float3& color, thread const float3& P, thread const float& alpha, constant NxFrameBlock& v_2488)
{
    float density = v_2488.f.fogColor.w;
    if (density <= 0.0)
    {
        return color;
    }
    float3 V = P - v_2488.f.cameraPos.xyz;
    float dist = length(V);
    float d = fast::max(0.0, dist - v_2488.f.fogParams.z);
    if (d <= 0.0)
    {
        return color;
    }
    float k = fast::max(v_2488.f.fogParams.x, 9.9999997473787516355514526367188e-05);
    float h0 = v_2488.f.cameraPos.y - v_2488.f.fogParams.y;
    float h1 = P.y - v_2488.f.fogParams.y;
    float dh = k * (h1 - h0);
    float _2549;
    if (abs(dh) > 9.9999997473787516355514526367188e-05)
    {
        _2549 = (exp((-k) * h0) - exp((-k) * h1)) / dh;
    }
    else
    {
        _2549 = exp((-k) * h0);
    }
    float fh = _2549;
    float amount = fast::min(1.0 - exp(((-density) * d) * fast::max(fh, 0.0)), v_2488.f.fogParams.w);
    float param = dot(V / float3(fast::max(dist, 9.9999997473787516355514526367188e-05)), v_2488.f.sunDir.xyz);
    float3 fogC = v_2488.f.fogColor.xyz + ((v_2488.f.sunColor.xyz * pow(saturate0(param), 8.0)) * 0.1500000059604644775390625);
    return mix(color, fogC * alpha, float3(amount));
}

static inline __attribute__((always_inline))
float2 octEncode(thread float3& n)
{
    n /= float3((abs(n.x) + abs(n.y)) + abs(n.z));
    float2 _453;
    if (n.z >= 0.0)
    {
        _453 = n.xy;
    }
    else
    {
        _453 = (float2(1.0) - abs(n.yx)) * select(float2(-1.0), float2(1.0), n.xy >= float2(0.0));
    }
    float2 e = _453;
    return (e * 0.5) + float2(0.5);
}

fragment fs_masked_gb_out fs_masked_gb(fs_masked_gb_in in [[stage_in]], constant NxFrameBlock& v_2488 [[buffer(1)]], const device NxInstances& v_3448 [[buffer(2)]], const device NxMaterials& v_3471 [[buffer(3)]], const device NxProbes& v_5366 [[buffer(4)]], const device NxLights& v_4030 [[buffer(5)]], const device NxShadowViews& v_3005 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tRough [[texture(3)]], texture2d<float> tAO [[texture(4)]], texture2d<float> tEmissive [[texture(5)]], texture2d<float> tDFG [[texture(6)]], depth2d<float> tAtlas [[texture(7)]], texturecube<float> tLocalProbe [[texture(8)]], texturecube<float> tSkyProbe [[texture(9)]], texture2d<float> tSSAO [[texture(10)]], texture2d<float> tPlanar [[texture(12)]], texture2d<float> tRefract [[texture(13)]], sampler smp [[sampler(0)]], sampler clampSmp [[sampler(1)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_masked_gb_out out = {};
    nxFadeDiscard(v_3448, in.vInstance, gl_FragCoord);
    bool param = gl_FrontFacing;
    Shaded s = shadeSurface(param, v_2488, tAtlas, cmp, v_3005, smp, v_3448, in.vInstance, v_3471, in.vUV, in.vUV1, tBase, clampSmp, in.vWorldPos, tNormal, tMetal, tRough, tAO, tEmissive, in.vNormal, in.vTangent, v_4030, tSSAO, gl_FragCoord, tDFG, in.vViewDepth, v_5366, tLocalProbe, tSkyProbe, tPlanar, tRefract);
    if (s.alpha < ((device float*)&v_3471.materials[((device uint*)&v_3448.inst[in.vInstance].meta)[0u]].aoClip)[1u])
    {
        discard_fragment();
    }
    float3 param_1 = s.diffuse + s.specular;
    float3 param_2 = in.vWorldPos;
    float param_3 = 1.0;
    out.outColor = float4(applyFog(param_1, param_2, param_3, v_2488), 1.0);
    float3 param_4 = s.N;
    float2 _6315 = octEncode(param_4);
    out.outGBuffer = float4(_6315, s.roughness, s.reflectivity);
    return out;
}

