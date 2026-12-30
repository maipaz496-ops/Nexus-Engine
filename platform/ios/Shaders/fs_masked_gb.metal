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

// Implementation of the GLSL mod() function, which is slightly different than Metal fmod()
template<typename Tx, typename Ty>
inline Tx mod(Tx x, Ty y)
{
    return x - y * floor(x / y);
}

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

constant spvUnsafeArray<float2, 16> _5094 = spvUnsafeArray<float2, 16>({ float2(-0.94201624393463134765625, -0.39906215667724609375), float2(0.94558608531951904296875, -0.768907248973846435546875), float2(-0.094184100627899169921875, -0.929388701915740966796875), float2(0.34495937824249267578125, 0.29387760162353515625), float2(-0.91588580608367919921875, 0.4577143192291259765625), float2(-0.8154423236846923828125, -0.87912464141845703125), float2(-0.38277542591094970703125, 0.2767684459686279296875), float2(0.9748439788818359375, 0.7564837932586669921875), float2(0.4432332515716552734375, -0.9751155376434326171875), float2(0.5374298095703125, -0.473734200000762939453125), float2(-0.2649691104888916015625, -0.418930232524871826171875), float2(0.79197514057159423828125, 0.19090187549591064453125), float2(-0.24188840389251708984375, 0.997065067291259765625), float2(-0.8140995502471923828125, 0.91437590122222900390625), float2(0.1998412609100341796875, 0.786413669586181640625), float2(0.14383161067962646484375, -0.141007900238037109375) });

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
void nxFadeDiscard(const device NxInstances& v_5745, thread uint& vInstance, thread float4& gl_FragCoord)
{
    uint fw = ((device uint*)&v_5745.inst[vInstance].meta)[3u];
    if ((fw & 4u) != 0u)
    {
        float t = float(fw >> uint(24)) * 0.0039215688593685626983642578125;
        float n = fract(52.98291778564453125 * fract(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375, 0.005837149918079376220703125))));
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
    float _774 = roomHash(param, param_1);
    float2 param_2 = pane;
    float param_3 = 2.0;
    float _778 = roomHash(param_2, param_3);
    tilt = (float2(_774, _778) - float2(0.5)) * 0.02199999988079071044921875;
    float2 param_4 = key;
    float param_5 = 3.0;
    float _789 = roomHash(param_4, param_5);
    float r1 = _789;
    float2 param_6 = key;
    float param_7 = 4.0;
    float _794 = roomHash(param_6, param_7);
    float r2 = _794;
    float2 param_8 = key;
    float param_9 = 5.0;
    float _799 = roomHash(param_8, param_9);
    float r3 = _799;
    float2 param_10 = key;
    float param_11 = 6.0;
    float _805 = roomHash(param_10, param_11);
    float r4 = _805;
    float3 d = float3((-dot(V, T)) / 3.0, V.y / 3.400000095367431640625, fast::max(dot(V, N), 0.02999999932944774627685546875) / 4.5);
    if (r3 > 0.5)
    {
        p.x = 1.0 - p.x;
        d.x = -d.x;
    }
    float3 _835 = d;
    float3 _838 = d;
    float2 _842 = select(_835.xy, float2(9.9999997473787516355514526367188e-06), abs(_838.xy) < float2(9.9999997473787516355514526367188e-06));
    d.x = _842.x;
    d.y = _842.y;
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
    float3 _1151;
    if (h < 0.3400000035762786865234375)
    {
        _1151 = float3(0.07999999821186065673828125, 0.800000011920928955078125, 1.0);
    }
    else
    {
        float3 _1160;
        if (h < 0.680000007152557373046875)
        {
            _1160 = float3(1.0, 0.070000000298023223876953125, 0.4799999892711639404296875);
        }
        else
        {
            _1160 = select(float3(0.4199999868869781494140625, 0.1599999964237213134765625, 1.0), float3(1.0, 0.449999988079071044921875, 0.07999999821186065673828125), bool3(h < 0.85000002384185791015625));
        }
        _1151 = _1160;
    }
    return _1151;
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
    float3 _2194;
    if (flat_)
    {
        _2194 = mix(float3(1.0, 0.550000011920928955078125, 0.2199999988079071044921875), float3(1.0, 0.7599999904632568359375, 0.4600000083446502685546875), float3(hp.x));
    }
    else
    {
        _2194 = mix(float3(0.4199999868869781494140625, 0.800000011920928955078125, 1.0), float3(0.86000001430511474609375, 0.949999988079071044921875, 1.0), float3(hp.x));
    }
    float3 col = _2194;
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
        float3 _2271 = d;
        float3 _2273 = d;
        float2 _2277 = select(_2271.xy, float2(9.9999997473787516355514526367188e-06), abs(_2273.xy) < float2(9.9999997473787516355514526367188e-06));
        d.x = _2277.x;
        d.y = _2277.y;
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
    bool _1228 = b.x < 0.0;
    bool _1235;
    if (!_1228)
    {
        _1235 = b.y < 0.0;
    }
    else
    {
        _1235 = _1228;
    }
    bool _1243;
    if (!_1235)
    {
        _1243 = b.x > 18.0;
    }
    else
    {
        _1243 = _1235;
    }
    bool _1251;
    if (!_1243)
    {
        _1251 = b.y > 13.0;
    }
    else
    {
        _1251 = _1243;
    }
    bool _1280;
    if (!_1251)
    {
        bool _1258 = b.x > 8.5;
        bool _1265;
        if (_1258)
        {
            _1265 = b.x < 13.5;
        }
        else
        {
            _1265 = _1258;
        }
        bool _1272;
        if (_1265)
        {
            _1272 = b.y > 6.5;
        }
        else
        {
            _1272 = _1265;
        }
        bool _1279;
        if (_1272)
        {
            _1279 = b.y < 10.5;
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
        return 0.0;
    }
    float2 c = b - float2(6.30000019073486328125, 6.650000095367431640625);
    float e = length(float2(c.x / 1.35000002384185791015625, c.y));
    float2 param = b + float2(7.0);
    float h = ch1(param);
    float _1308;
    if (e < 3.2999999523162841796875)
    {
        _1308 = 210.0;
    }
    else
    {
        _1308 = (e < 5.19999980926513671875) ? 140.0 : 58.0;
    }
    return _1308 * (0.550000011920928955078125 + (0.75 * h));
}

static inline __attribute__((always_inline))
float3 cityShop(thread const float& m, thread const float& b)
{
    float2 param = float2(m, (b * 57.0) + 3.0);
    float h = ch1(param);
    float3 _1191;
    if (h < 0.36000001430511474609375)
    {
        _1191 = float3(0.02999999932944774627685546875, 0.0199999995529651641845703125, 0.0500000007450580596923828125);
    }
    else
    {
        float3 _1199;
        if (h < 0.519999980926513671875)
        {
            _1199 = float3(1.0, 0.519999980926513671875, 0.180000007152557373046875);
        }
        else
        {
            float3 _1207;
            if (h < 0.680000007152557373046875)
            {
                _1207 = float3(0.550000011920928955078125, 0.20000000298023223876953125, 1.0);
            }
            else
            {
                _1207 = select(float3(0.3499999940395355224609375, 1.0, 0.680000007152557373046875), float3(0.62000000476837158203125, 0.89999997615814208984375, 1.0), bool3(h < 0.839999973773956298828125));
            }
            _1199 = _1207;
        }
        _1191 = _1199;
    }
    return _1191;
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
                    _1561 = float3(1.0, 0.660000026226043701171875, 0.36000001430511474609375);
                }
                else
                {
                    _1561 = select(float3(1.0, 0.25, 0.64999997615814208984375), float3(0.449999988079071044921875, 0.819999992847442626953125, 1.0), bool3(r.y < 0.87999999523162841796875));
                }
                float3 win = _1561 * ((step(0.660000026226043701171875, r.x) * pane) * (0.3499999940395355224609375 + r.x));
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
float3 nxSky(thread const float3& d, constant NxFrameBlock& v_2540)
{
    float param = d.y;
    float param_1 = 0.5 + (d.y * 2.0);
    return mix(v_2540.f.groundColor.xyz, mix(v_2540.f.skyHorizon.xyz, v_2540.f.skyZenith.xyz, float3(saturate0(param))), float3(saturate0(param_1))) * v_2540.f.skyZenith.w;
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
float2 fxFlat(thread const float3& o, thread const float3& n)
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

static inline __attribute__((always_inline))
float fxH(thread float3& p)
{
    p = fract(p * float3(0.103100001811981201171875, 0.10300000011920928955078125, 0.097300000488758087158203125));
    p += float3(dot(p, p.yxz + float3(33.3300018310546875)));
    return fract((p.x + p.y) * p.z);
}

static inline __attribute__((always_inline))
float fxN(thread const float3& p)
{
    float3 i = floor(p);
    float3 u = fract(p);
    u = (u * u) * (float3(3.0) - (u * 2.0));
    float3 param = i;
    float _2709 = fxH(param);
    float3 param_1 = i + float3(1.0, 0.0, 0.0);
    float _2714 = fxH(param_1);
    float3 param_2 = i + float3(0.0, 1.0, 0.0);
    float _2722 = fxH(param_2);
    float3 param_3 = i + float3(1.0, 1.0, 0.0);
    float _2727 = fxH(param_3);
    float3 param_4 = i + float3(0.0, 0.0, 1.0);
    float _2738 = fxH(param_4);
    float3 param_5 = i + float3(1.0, 0.0, 1.0);
    float _2743 = fxH(param_5);
    float3 param_6 = i + float3(0.0, 1.0, 1.0);
    float _2751 = fxH(param_6);
    float3 param_7 = i + float3(1.0);
    float _2756 = fxH(param_7);
    return mix(mix(mix(_2709, _2714, u.x), mix(_2722, _2727, u.x), u.y), mix(mix(_2738, _2743, u.x), mix(_2751, _2756, u.x), u.y), u.z);
}

static inline __attribute__((always_inline))
float fxF(thread const float3& p)
{
    float3 param = p;
    float3 param_1 = (p * 2.0299999713897705078125) + float3(7.099999904632568359375);
    float3 param_2 = (p * 4.090000152587890625) + float3(3.7000000476837158203125);
    float3 param_3 = (p * 8.19999980926513671875) + float3(1.89999997615814208984375);
    return (((fxN(param) * 0.519999980926513671875) + (fxN(param_1) * 0.2700000107288360595703125)) + (fxN(param_2) * 0.14000000059604644775390625)) + (fxN(param_3) * 0.070000000298023223876953125);
}

static inline __attribute__((always_inline))
float3 fxBump(thread const float3& P, thread const float3& N, thread const float& h, thread const float& k)
{
    float3 sx = dfdx(P);
    float3 sy = dfdy(P);
    float3 r1 = cross(sy, N);
    float3 r2 = cross(N, sx);
    float det = dot(sx, r1);
    return fast::normalize((N * abs(det)) - ((((r1 * dfdx(h)) + (r2 * dfdy(h))) * sign(det)) * k));
}

static inline __attribute__((always_inline))
float2 fxHex(thread float2& p)
{
    p.x *= 1.1547000408172607421875;
    p.y += (0.5 * mod(floor(p.x), 2.0));
    float2 q = abs(fract(p) - float2(0.5));
    float3 param = float3(floor(p), 3.0);
    float _2895 = fxH(param);
    return float2(abs(fast::max((q.x * 1.5) + q.y, q.y * 2.0) - 1.0), _2895);
}

static inline __attribute__((always_inline))
float3 fxHue(thread const float& x)
{
    return float3(0.5) + (cos((float3(x) + float3(0.0, 0.3300000131130218505859375, 0.670000016689300537109375)) * 6.283199787139892578125) * 0.5);
}

static inline __attribute__((always_inline))
float4 fxCell(thread const float3& p)
{
    float3 i = floor(p);
    float3 f = fract(p);
    float best = 9.0;
    float3 id = float3(0.0);
    for (int z = -1; z <= 1; z++)
    {
        for (int y = -1; y <= 1; y++)
        {
            for (int x = -1; x <= 1; x++)
            {
                float3 g = float3(float(x), float(y), float(z));
                float3 param = i + g;
                float _2987 = fxH(param);
                float3 param_1 = (i + g) + float3(17.0);
                float _2994 = fxH(param_1);
                float3 param_2 = (i + g) + float3(31.0);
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
    float3 param_3 = id + float3(3.0);
    float _3030 = fxH(param_3);
    float3 param_4 = id + float3(7.0);
    float _3035 = fxH(param_4);
    float3 param_5 = id + float3(11.0);
    float _3041 = fxH(param_5);
    float3 param_6 = id + float3(19.0);
    float _3047 = fxH(param_6);
    return float4(_3030, _3035, _3041, _3047);
}

static inline __attribute__((always_inline))
void nxEffect(thread const int& id, thread const float3& o, thread const float3& on, thread const float3& P, thread const float3& V, thread const float3& sun, thread const float2& uv, thread const float3& c1, thread const float3& c2, thread const float& t, thread const float& k, thread const float& st, thread float3& N, thread float3& base, thread float& metal, thread float& rough, thread float3& glow, thread float& alpha)
{
    float param = dot(N, V);
    float nv = saturate0(param);
    float rim = pow(1.0 - nv, 3.0);
    glow = float3(0.0);
    float3 param_1 = o;
    float3 param_2 = on;
    float2 q = fxFlat(param_1, param_2) / float2(k);
    if (id == 1)
    {
        float dye = 1.0 - fast::min(c1.x, fast::min(c1.y, c1.z));
        base = c1 * mix(0.100000001490116119384765625, 0.800000011920928955078125, dye);
        metal = 0.0;
        rough = 0.02999999932944774627685546875;
        float param_3 = (0.070000000298023223876953125 + ((0.0599999986588954925537109375 + (0.37999999523162841796875 * dye)) * st)) + ((0.7200000286102294921875 * rim) * (1.0 - nv));
        alpha = saturate0(param_3);
        glow = ((c1 * dye) * 0.1599999964237213134765625) * st;
    }
    else
    {
        if (id == 2)
        {
            float3 param_4 = o * 70.0;
            float3 param_5 = (o * 70.0) + float3(9.0);
            float3 param_6 = (o * 70.0) + float3(5.0);
            N = fast::normalize(N + (((float3(fxN(param_4), fxN(param_5), fxN(param_6)) - float3(0.5)) * 0.3499999940395355224609375) * st));
            base = mix(c1, float3(1.0), float3(0.25));
            metal = 0.0;
            rough = 0.5;
            float param_7 = 0.60000002384185791015625 + (0.3499999940395355224609375 * rim);
            alpha = saturate0(param_7);
        }
        else
        {
            if (id == 3)
            {
                float core = smoothstep(0.550000011920928955078125, 1.0, nv);
                float3 param_8 = float3(floor(t * 14.0), 1.0, 2.0);
                float _3164 = fxH(param_8);
                float f = 1.0 - (0.550000011920928955078125 * step(0.964999973773956298828125, _3164));
                glow = ((c1 * (0.89999997615814208984375 + (1.7000000476837158203125 * st))) + ((((float3(1.0) * core) * core) * 0.89999997615814208984375) * st)) * f;
                base = float3(0.0);
                rough = 0.300000011920928955078125;
                metal = 0.0;
            }
            else
            {
                if (id == 4)
                {
                    float3 param_9 = float3(floor(t * 9.0), floor((o.y * 7.0) / k), 4.0);
                    float _3202 = fxH(param_9);
                    float g = step(0.98500001430511474609375, _3202);
                    float y = o.y + (g * 0.0500000007450580596923828125);
                    float line = 0.5 + (0.5 * sin(((y * 150.0) / k) - (t * 7.0)));
                    float band = smoothstep(0.87999999523162841796875, 1.0, fract(((y * 0.449999988079071044921875) / k) - (t * 0.2199999988079071044921875)));
                    float param_10 = ((0.1599999964237213134765625 + (0.300000011920928955078125 * line)) + (0.449999988079071044921875 * rim)) + (0.25 * band);
                    alpha = saturate0(param_10);
                    glow = (c1 * ((((0.14000000059604644775390625 + (0.550000011920928955078125 * line)) + (2.0 * rim)) + (0.89999997615814208984375 * band)) + (0.800000011920928955078125 * g))) * st;
                    base = float3(0.0);
                    rough = 0.60000002384185791015625;
                    metal = 0.0;
                }
                else
                {
                    if (id == 5)
                    {
                        float3 p = (o * 2.099999904632568359375) / float3(k);
                        p.y += (t * 0.0500000007450580596923828125);
                        float3 param_11 = (p * 0.89999997615814208984375) + float3(t * 0.100000001490116119384765625);
                        float3 param_12 = ((p * 0.89999997615814208984375) + float3(8.0)) - float3(t * 0.07999999821186065673828125);
                        float3 param_13 = (p * 0.89999997615814208984375) + float3(4.0);
                        float3 w = float3(fxN(param_11), fxN(param_12), fxN(param_13));
                        float3 param_14 = p + (w * 1.2999999523162841796875);
                        float n = fxF(param_14);
                        float3 param_15 = ((p * 2.2999999523162841796875) - w) + float3(5.0);
                        float m = fxF(param_15);
                        float crack = pow(1.0 - abs((2.0 * n) - 0.959999978542327880859375), 16.0);
                        float pool = smoothstep(0.660000026226043701171875, 0.800000011920928955078125, n + (0.14000000059604644775390625 * m));
                        float param_16 = (crack * 0.949999988079071044921875) + (pool * 0.89999997615814208984375);
                        float heat = saturate0(param_16);
                        base = float3(0.0350000001490116119384765625, 0.02999999932944774627685546875, 0.02999999932944774627685546875) * (0.5 + m);
                        rough = mix(0.920000016689300537109375, 0.449999988079071044921875, heat);
                        metal = 0.0;
                        float3 param_17 = P;
                        float3 param_18 = N;
                        float param_19 = ((n * 0.60000002384185791015625) + (m * 0.4000000059604644775390625)) - (heat * 0.4000000059604644775390625);
                        float param_20 = 0.2199999988079071044921875 * k;
                        N = fxBump(param_17, param_18, param_19, param_20);
                        float param_21 = (heat * 1.5) - 0.550000011920928955078125;
                        glow = (((((mix(c2, c1, float3(saturate0(param_21))) * heat) * heat) * (0.800000011920928955078125 + (0.4000000059604644775390625 * sin((t * 1.2999999523162841796875) + (n * 12.0))))) * 3.599999904632568359375) * st) + (((c2 * 0.100000001490116119384765625) * smoothstep(0.3499999940395355224609375, 0.60000002384185791015625, n)) * st);
                    }
                    else
                    {
                        if (id == 6)
                        {
                            float3 w3 = pow(abs(on), float3(6.0));
                            w3 /= float3((w3.x + w3.y) + w3.z);
                            float2 param_22 = (o.zy * 5.0) / float2(k);
                            float2 _3429 = fxHex(param_22);
                            float2 hx = _3429;
                            float2 param_23 = (o.xz * 5.0) / float2(k);
                            float2 _3438 = fxHex(param_23);
                            float2 hy = _3438;
                            float2 param_24 = (o.xy * 5.0) / float2(k);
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
                                _3462 = select(hz, hy, bool2(w3.y > w3.z));
                            }
                            float2 h = _3462;
                            float e = dot(w3, smoothstep(float3(0.100000001490116119384765625), float3(0.0199999995529651641845703125), float3(hx.x, hy.x, hz.x)));
                            float wave = pow(0.5 + (0.5 * sin(((length(o) * 9.0) / k) - (t * 3.400000095367431640625))), 6.0);
                            float on_ = step(0.800000011920928955078125, fract(h.y + (t * 0.23000000417232513427734375)));
                            float param_25 = (((0.02999999932944774627685546875 + (0.4199999868869781494140625 * e)) + (0.550000011920928955078125 * rim)) + (0.180000007152557373046875 * wave)) + (0.119999997317790985107421875 * on_);
                            alpha = saturate0(param_25);
                            glow = (c1 * ((((e * (0.3499999940395355224609375 + (1.5 * wave))) + (1.89999997615814208984375 * rim)) + (0.25 * wave)) + (0.3499999940395355224609375 * on_))) * st;
                            base = float3(0.0);
                            rough = 0.20000000298023223876953125;
                            metal = 0.0;
                        }
                        else
                        {
                            if (id == 7)
                            {
                                float3 in_ = o - (V * 0.0500000007450580596923828125);
                                float3 param_26 = (o * 3.0) / float3(k);
                                float n_1 = fxF(param_26);
                                float3 param_27 = ((in_ * 4.0) / float3(k)) + float3(3.0);
                                float a = pow(1.0 - abs((2.0 * fxF(param_27)) - 1.0), 14.0);
                                float3 param_28 = (((o - (V * 0.14000000059604644775390625)) * 2.400000095367431640625) / float3(k)) + float3(9.0);
                                float b = pow(1.0 - abs((2.0 * fxF(param_28)) - 1.0), 18.0);
                                float frost = smoothstep(0.519999980926513671875, 0.800000011920928955078125, n_1 + (0.3499999940395355224609375 * fast::max(on.y, 0.0)));
                                float param_29 = ((0.75 * a) + (0.449999988079071044921875 * b)) + (0.800000011920928955078125 * frost);
                                base = mix(c1 * (0.550000011920928955078125 + (0.5 * n_1)), float3(0.920000016689300537109375, 0.9700000286102294921875, 1.0), float3(saturate0(param_29)));
                                rough = mix(0.0599999986588954925537109375, 0.64999997615814208984375, frost);
                                metal = 0.0;
                                glow = ((c2 * ((0.100000001490116119384765625 + (0.3499999940395355224609375 * rim)) + (0.20000000298023223876953125 * a))) * st) * 0.60000002384185791015625;
                                float3 param_30 = P;
                                float3 param_31 = N;
                                float param_32 = n_1;
                                float param_33 = 0.0500000007450580596923828125;
                                N = fxBump(param_30, param_31, param_32, param_33);
                            }
                            else
                            {
                                if (id == 8)
                                {
                                    float3 p_1 = (o * 1.89999997615814208984375) / float3(k);
                                    p_1.y -= (t * 0.89999997615814208984375);
                                    float3 param_34 = (p_1 * 0.800000011920928955078125) + float3(3.0);
                                    float w_1 = fxF(param_34);
                                    float3 param_35 = p_1 + float3(w_1 * 1.60000002384185791015625, w_1, -w_1);
                                    float n_2 = fxF(param_35);
                                    float param_36 = (n_2 - 0.3300000131130218505859375) * 2.599999904632568359375;
                                    float h_1 = saturate0(param_36);
                                    glow = (((mix(c2 * 0.3499999940395355224609375, c1, float3(smoothstep(0.1500000059604644775390625, 0.60000002384185791015625, h_1))) * h_1) * 3.2000000476837158203125) * st) + (((float3(1.0, 0.949999988079071044921875, 0.800000011920928955078125) * pow(h_1, 5.0)) * 2.400000095367431640625) * st);
                                    base = float3(0.00999999977648258209228515625);
                                    rough = 0.800000011920928955078125;
                                    metal = 0.0;
                                }
                                else
                                {
                                    if (id == 10)
                                    {
                                        float3 param_37 = ((o * 1.5) / float3(k)) + float3(0.0, (-t) * 0.119999997317790985107421875, t * 0.070000000298023223876953125);
                                        float d = fxF(param_37);
                                        float param_38 = ((1.0 - nv) * 1.2999999523162841796875) + (d * 1.60000002384185791015625);
                                        float3 h_2 = fxHue(param_38) * mix(float3(1.0), c1, float3(0.449999988079071044921875));
                                        float param_39 = 0.0500000007450580596923828125 + (0.5 * rim);
                                        alpha = saturate0(param_39);
                                        base = h_2;
                                        rough = 0.0199999995529651641845703125;
                                        metal = 0.0;
                                        glow = ((h_2 * (0.100000001490116119384765625 + (0.75 * rim))) * st) * 0.699999988079071044921875;
                                    }
                                    else
                                    {
                                        if (id == 11)
                                        {
                                            float3 param_40 = (o * 2.0) / float3(k);
                                            float param_41 = ((nv * 1.10000002384185791015625) + (0.3499999940395355224609375 * fxF(param_40))) + (t * 0.0199999995529651641845703125);
                                            base = ((fxHue(param_41) * mix(float3(1.0), c1, float3(0.5))) * 0.89999997615814208984375) + float3(0.0500000007450580596923828125);
                                            metal = 1.0;
                                            rough = 0.1599999964237213134765625;
                                        }
                                        else
                                        {
                                            if (id == 12)
                                            {
                                                float3 param_42 = (o * 4.19999980926513671875) / float3(k);
                                                float n_3 = fxF(param_42);
                                                float th = 0.5 - (0.4199999868869781494140625 * cos(t * 0.89999997615814208984375));
                                                float d_1 = n_3 - (th * 0.920000016689300537109375);
                                                alpha = float(d_1 > 0.0);
                                                glow = ((c2 * smoothstep(0.054999999701976776123046875, 0.0, d_1)) * 6.0) * st;
                                            }
                                            else
                                            {
                                                if (id == 13)
                                                {
                                                    float2 g_1 = q * 2.0;
                                                    float2 w_2 = fwidth(g_1) * 1.2000000476837158203125;
                                                    float2 a_1 = abs(fract(g_1 - float2(0.5)) - float2(0.5));
                                                    float2 l = float2(1.0) - smoothstep(float2(0.017999999225139617919921875), float2(0.017999999225139617919921875) + w_2, a_1);
                                                    float line_1 = fast::max(l.x, l.y);
                                                    float run = (pow(fract(((0.25 * g_1.x) + ((0.5 * floor(g_1.y + 0.5)) * 0.37000000476837158203125)) - (t * 0.3499999940395355224609375)), 12.0) * l.y) + (pow(fract(((0.25 * g_1.y) + ((0.5 * floor(g_1.x + 0.5)) * 0.61000001430511474609375)) - (t * 0.2800000011920928955078125)), 12.0) * l.x);
                                                    float soft = exp((-fast::min(a_1.x, a_1.y)) * 14.0);
                                                    base = c2 * 0.0599999986588954925537109375;
                                                    rough = 0.180000007152557373046875;
                                                    metal = 0.0;
                                                    glow = (c1 * (((line_1 * 0.89999997615814208984375) + (soft * 0.100000001490116119384765625)) + (run * 5.0))) * st;
                                                }
                                                else
                                                {
                                                    if ((id == 14) || (id == 15))
                                                    {
                                                        bool moss = id == 15;
                                                        float3 param_43 = (o * (moss ? 5.0 : 3.0)) / float3(k);
                                                        float n_4 = fxF(param_43);
                                                        float3 param_44 = o * 90.0;
                                                        float fine = fxN(param_44);
                                                        float up = N.y;
                                                        float3 gn = N;
                                                        float c = smoothstep(0.449999988079071044921875, 0.62000000476837158203125, ((((up * 0.550000011920928955078125) + (n_4 * 0.89999997615814208984375)) - 0.62000000476837158203125) + (0.62000000476837158203125 * st)) + (moss ? 0.119999997317790985107421875 : 0.0));
                                                        float _3971;
                                                        if (moss)
                                                        {
                                                            _3971 = (0.449999988079071044921875 + ((0.89999997615814208984375 * n_4) * fine)) + (0.3499999940395355224609375 * fine);
                                                        }
                                                        else
                                                        {
                                                            _3971 = 0.89999997615814208984375 + (0.100000001490116119384765625 * n_4);
                                                        }
                                                        float3 top = c2 * _3971;
                                                        base = mix(base, top, float3(c));
                                                        rough = mix(rough, moss ? 0.949999988079071044921875 : 0.62000000476837158203125, c);
                                                        metal *= (1.0 - c);
                                                        N = fast::normalize(mix(N, fast::normalize(on + float3(9.9999997473787516355514526367188e-05)), float3(0.699999988079071044921875 * c)));
                                                        float _4022;
                                                        if (moss)
                                                        {
                                                            _4022 = (fine * 0.100000001490116119384765625) * c;
                                                        }
                                                        else
                                                        {
                                                            _4022 = 0.0;
                                                        }
                                                        float3 param_45 = P;
                                                        float3 param_46 = N;
                                                        float param_47 = ((c * (moss ? 0.20000000298023223876953125 : 0.60000002384185791015625)) + ((n_4 * 0.25) * c)) + _4022;
                                                        float param_48 = 0.01400000043213367462158203125;
                                                        N = fxBump(param_45, param_46, param_47, param_48);
                                                        if (!moss)
                                                        {
                                                            float3 param_49 = floor(o * 420.0);
                                                            float _4050 = fxH(param_49);
                                                            float s = _4050;
                                                            float3 param_50 = floor(o * 420.0) + floor(V * 24.0);
                                                            float _4066 = fxH(param_50);
                                                            float param_51 = _4066;
                                                            glow = (((float3(1.0) * c) * step(0.997500002384185791015625, s)) * pow(saturate0(param_51), 6.0)) * 3.0;
                                                        }
                                                    }
                                                    else
                                                    {
                                                        if (id == 16)
                                                        {
                                                            float3 param_52 = o;
                                                            float3 param_53 = on;
                                                            float2 d_2 = (fxFlat(param_52, param_53) * float2(16.0, 5.0)) / float2(k);
                                                            float side = 1.0 - smoothstep(0.550000011920928955078125, 0.85000002384185791015625, abs(on.y));
                                                            float3 param_54 = float3(floor(d_2.x), 1.0, 1.0);
                                                            float _4101 = fxH(param_54);
                                                            d_2.y += (t * (0.60000002384185791015625 + (0.800000011920928955078125 * _4101)));
                                                            float2 c_1 = floor(d_2);
                                                            float2 f_1 = fract(d_2) - float2(0.5);
                                                            float3 param_55 = float3(c_1, 5.0);
                                                            float _4123 = fxH(param_55);
                                                            float has = step(0.449999988079071044921875, _4123);
                                                            float3 param_56 = float3(c_1, 2.0);
                                                            float _4134 = fxH(param_56);
                                                            float r0 = length((f_1 * float2(1.0, 0.75)) + float2(0.180000007152557373046875 * (_4134 - 0.5), 0.0));
                                                            float param_57 = 1.0 - ((r0 * r0) * 12.0);
                                                            float drop = has * sqrt(saturate0(param_57));
                                                            float trail = ((has * smoothstep(0.14000000059604644775390625, 0.0, abs(f_1.x))) * smoothstep(0.0, 0.1500000059604644775390625, f_1.y)) * smoothstep(0.5, 0.100000001490116119384765625, f_1.y);
                                                            float3 param_58 = (o * 1.39999997615814208984375) / float3(k);
                                                            float param_59 = on.y;
                                                            float pool_1 = smoothstep(0.4000000059604644775390625, 0.62000000476837158203125, fxF(param_58)) * saturate0(param_59);
                                                            base *= mix(0.7200000286102294921875, 0.5, st * 0.5);
                                                            float param_60 = 0.550000011920928955078125 + (0.449999988079071044921875 * fast::max(pool_1, drop * side));
                                                            rough = mix(rough, 0.070000000298023223876953125, saturate0(param_60));
                                                            N = fast::normalize(mix(N, on, float3(pool_1 * 0.89999997615814208984375)));
                                                            float3 param_61 = P;
                                                            float3 param_62 = N;
                                                            float param_63 = (drop + (0.3499999940395355224609375 * trail)) * side;
                                                            float param_64 = (0.01200000010430812835693359375 * st) * k;
                                                            N = fxBump(param_61, param_62, param_63, param_64);
                                                        }
                                                        else
                                                        {
                                                            if (id == 17)
                                                            {
                                                                float3 r = fast::normalize((-V) + (N * 0.3499999940395355224609375));
                                                                float3 param_65 = ((r * 2.400000095367431640625) / float3(k)) + float3(t * 0.0199999995529651641845703125);
                                                                float neb = fxF(param_65);
                                                                float3 param_66 = (((r * 3.7000000476837158203125) / float3(k)) + float3(11.0)) - float3(t * 0.014999999664723873138427734375);
                                                                float neb2 = fxF(param_66);
                                                                float3 s_1 = float3(0.0);
                                                                for (int i = 1; i <= 3; i++)
                                                                {
                                                                    float3 g_2 = ((r * (34.0 * float(i))) / float3(k)) + float3(float(i) * 13.0);
                                                                    float3 c_2 = floor(g_2);
                                                                    float3 param_67 = c_2;
                                                                    float _4291 = fxH(param_67);
                                                                    float h_3 = _4291;
                                                                    float3 d_3 = fract(g_2) - float3(0.5);
                                                                    float3 param_68 = c_2 + float3(3.0);
                                                                    float _4303 = fxH(param_68);
                                                                    s_1 += (((mix(float3(1.0, 0.85000002384185791015625, 0.699999988079071044921875), float3(0.699999988079071044921875, 0.85000002384185791015625, 1.0), float3(_4303)) * step(0.964999973773956298828125, h_3)) * smoothstep(0.319999992847442626953125, 0.0, length(d_3))) * (0.550000011920928955078125 + (0.449999988079071044921875 * sin((t * 3.0) + (h_3 * 900.0)))));
                                                                }
                                                                glow = ((((c1 * pow(neb, 2.2000000476837158203125)) * 1.7999999523162841796875) + ((c2 * pow(neb2, 3.0)) * 2.2000000476837158203125)) + (s_1 * 2.400000095367431640625)) * st;
                                                                base = float3(0.0);
                                                                rough = 0.07999999821186065673828125;
                                                                metal = 0.0;
                                                            }
                                                            else
                                                            {
                                                                if (id == 18)
                                                                {
                                                                    float3 g_3 = (o * 170.0) / float3(k);
                                                                    float3 c_3 = floor(g_3);
                                                                    float3 param_69 = c_3;
                                                                    float _4362 = fxH(param_69);
                                                                    float3 param_70 = c_3 + float3(5.0);
                                                                    float _4367 = fxH(param_70);
                                                                    float3 param_71 = c_3 + float3(9.0);
                                                                    float _4372 = fxH(param_71);
                                                                    float3 d_4 = fast::normalize(float3(_4362, _4367, _4372) - float3(0.5));
                                                                    float3 h_4 = fast::normalize(V + sun);
                                                                    float near = 1.0 - smoothstep(0.699999988079071044921875, 2.2000000476837158203125, length(fwidth(g_3)));
                                                                    float param_72 = abs(dot(d_4, h_4));
                                                                    float p_2 = pow(saturate0(param_72), 40.0);
                                                                    base = c1;
                                                                    metal = 0.3499999940395355224609375;
                                                                    rough = 0.37999999523162841796875;
                                                                    float3 param_73 = ((o * 40.0) / float3(k)) + floor(V * 30.0);
                                                                    glow = ((((mix(c2, float3(1.0), float3(0.5)) * p_2) * 6.0) * st) * near) + ((((mix(c2, c1, float3(0.5)) * (1.0 - near)) * 0.3499999940395355224609375) * pow(fxN(param_73), 4.0)) * st);
                                                                    N = fast::normalize(N + ((d_4 * 0.100000001490116119384765625) * near));
                                                                }
                                                                else
                                                                {
                                                                    if (id == 19)
                                                                    {
                                                                        float3 param_74 = ((on * 1.89999997615814208984375) / float3(k)) + float3(3.0);
                                                                        float4 c_4 = fxCell(param_74);
                                                                        N = fast::normalize(N + ((c_4.xyz - float3(0.5)) * 0.85000002384185791015625));
                                                                        float3 r_1 = refract(-V, N, 0.60000002384185791015625);
                                                                        float3 h_5 = fast::normalize(V + sun);
                                                                        float3 param_75 = ((r_1 * 2.599999904632568359375) + (c_4.xyz * 2.0)) + ((o * 0.800000011920928955078125) / float3(k));
                                                                        float4 a_2 = fxCell(param_75);
                                                                        float3 param_76 = (reflect(r_1, fast::normalize(a_2.xyz - float3(0.5))) * 2.0) + float3(5.0);
                                                                        float4 d_5 = fxCell(param_76);
                                                                        float lum = 0.0500000007450580596923828125 + ((0.949999988079071044921875 * pow(a_2.w, 2.5)) * (0.3499999940395355224609375 + (0.64999997615814208984375 * d_5.w)));
                                                                        base = c1 * 0.100000001490116119384765625;
                                                                        rough = 0.0199999995529651641845703125;
                                                                        metal = 0.0;
                                                                        float param_77 = dot(N, h_5);
                                                                        glow = ((((c1 * lum) * 1.35000002384185791015625) + ((c2 * pow(d_5.w, 7.0)) * 1.5)) + ((float3(1.0) * pow(saturate0(param_77), 60.0)) * 3.0)) * st;
                                                                    }
                                                                    else
                                                                    {
                                                                        if (id == 20)
                                                                        {
                                                                            float2 g_4 = (uv * float2(120.0, 68.0)) / float2(k);
                                                                            float2 c_5 = floor(g_4) + float2(0.5);
                                                                            float2 f_2 = fract(g_4);
                                                                            float3 px = base;
                                                                            if (dot(abs(c1 - base), float3(1.0)) < 0.0199999995529651641845703125)
                                                                            {
                                                                                float2 u = c_5 / (float2(120.0, 68.0) / float2(k));
                                                                                float param_78 = ((u.x * 0.800000011920928955078125) - (t * 0.100000001490116119384765625)) + (0.25 * sin((u.y * 9.0) + t));
                                                                                px = fxHue(param_78) * c1;
                                                                            }
                                                                            float3 sub = (float3(smoothstep(0.0199999995529651641845703125, 0.100000001490116119384765625, f_2.x) * smoothstep(0.3499999940395355224609375, 0.2700000107288360595703125, f_2.x), smoothstep(0.3400000035762786865234375, 0.4199999868869781494140625, f_2.x) * smoothstep(0.670000016689300537109375, 0.589999973773956298828125, f_2.x), smoothstep(0.660000026226043701171875, 0.7400000095367431640625, f_2.x) * smoothstep(1.0, 0.920000016689300537109375, f_2.x)) * smoothstep(0.02999999932944774627685546875, 0.119999997317790985107421875, f_2.y)) * smoothstep(0.9700000286102294921875, 0.87999999523162841796875, f_2.y);
                                                                            float far = smoothstep(0.25, 0.800000011920928955078125, fwidth(g_4.x));
                                                                            glow = (((px * mix(sub * 3.2000000476837158203125, float3(0.85000002384185791015625), float3(far))) * (0.920000016689300537109375 + (0.07999999821186065673828125 * sin((uv.y * 40.0) - (t * 5.0))))) * st) * 1.60000002384185791015625;
                                                                            base = float3(0.01200000010430812835693359375);
                                                                            rough = 0.119999997317790985107421875;
                                                                            metal = 0.0;
                                                                        }
                                                                        else
                                                                        {
                                                                            if (id == 21)
                                                                            {
                                                                                float param_79 = 0.0199999995529651641845703125 + (0.85000002384185791015625 * rim);
                                                                                alpha = saturate0(param_79);
                                                                                glow = ((c1 * ((rim * 2.7999999523162841796875) + 0.0500000007450580596923828125)) * st) + (((c2 * pow(1.0 - nv, 9.0)) * 2.0) * st);
                                                                                base = float3(0.0);
                                                                                rough = 0.60000002384185791015625;
                                                                                metal = 0.0;
                                                                            }
                                                                            else
                                                                            {
                                                                                if (id == 22)
                                                                                {
                                                                                    float3 param_80 = ((o * 1.7000000476837158203125) / float3(k)) + float3(0.0, t * 0.119999997317790985107421875, 0.0);
                                                                                    float n_5 = fxF(param_80);
                                                                                    float3 param_81 = ((o * 9.0) / float3(k)) + float3(0.0, (-t) * 0.3499999940395355224609375, 0.0);
                                                                                    float b_1 = fxN(param_81);
                                                                                    float3 param_82 = P;
                                                                                    float3 param_83 = N;
                                                                                    float param_84 = n_5;
                                                                                    float param_85 = 0.1599999964237213134765625;
                                                                                    N = fxBump(param_82, param_83, param_84, param_85);
                                                                                    base = c1 * (0.550000011920928955078125 + (0.449999988079071044921875 * n_5));
                                                                                    rough = 0.0599999986588954925537109375;
                                                                                    metal = 0.0;
                                                                                    float param_86 = (0.660000026226043701171875 + (0.300000011920928955078125 * rim)) + (0.20000000298023223876953125 * smoothstep(0.800000011920928955078125, 0.86000001430511474609375, b_1));
                                                                                    alpha = saturate0(param_86);
                                                                                    glow = (c2 * ((0.100000001490116119384765625 + (0.300000011920928955078125 * pow(1.0 - nv, 1.60000002384185791015625))) + (0.25 * smoothstep(0.800000011920928955078125, 0.86000001430511474609375, b_1)))) * st;
                                                                                }
                                                                                else
                                                                                {
                                                                                    if (id == 23)
                                                                                    {
                                                                                        float2 u_1 = uv - float2(0.5);
                                                                                        float r_2 = length(u_1) * 2.0;
                                                                                        float a_3 = precise::atan2(u_1.y, u_1.x);
                                                                                        float w_3 = (((a_3 / 6.283199787139892578125) * 3.0) + (log(fast::max(r_2, 0.0199999995529651641845703125)) * 1.5)) + (t * 0.3499999940395355224609375);
                                                                                        float3 param_87 = float3(cos(w_3 * 6.283199787139892578125) * 1.2000000476837158203125, sin(w_3 * 6.283199787139892578125) * 1.2000000476837158203125, (r_2 * 3.0) - (t * 0.699999988079071044921875)) / float3(k);
                                                                                        float n_6 = fxF(param_87);
                                                                                        float ring = smoothstep(0.1599999964237213134765625, 0.0, abs((r_2 - 0.86000001430511474609375) - (0.0500000007450580596923828125 * (n_6 - 0.5))));
                                                                                        float in_1 = smoothstep(0.980000019073486328125, 0.800000011920928955078125, r_2);
                                                                                        glow = (((((mix(c2, c1, float3(n_6)) * pow(n_6, 1.7000000476837158203125)) * 3.0) * in_1) + ((c1 * ring) * 3.2000000476837158203125)) + (float3(1.0) * pow(ring, 6.0))) * st;
                                                                                        float param_88 = fast::max(in_1 * 0.920000016689300537109375, ring);
                                                                                        alpha = saturate0(param_88);
                                                                                        base = float3(0.0);
                                                                                        rough = 0.699999988079071044921875;
                                                                                        metal = 0.0;
                                                                                    }
                                                                                    else
                                                                                    {
                                                                                        if (id == 24)
                                                                                        {
                                                                                            float f_3 = floor(t * 11.0);
                                                                                            float s_2 = 0.0;
                                                                                            for (int i_1 = 0; i_1 < 3; i_1++)
                                                                                            {
                                                                                                float3 param_89 = (((o * (1.60000002384185791015625 + (float(i_1) * 0.89999997615814208984375))) / float3(k)) + (float3(f_3 * 3.7000000476837158203125, float(i_1) * 9.0, f_3 * 1.2999999523162841796875) * 0.3499999940395355224609375)) + float3(t * 0.300000011920928955078125);
                                                                                                float n_7 = fxF(param_89);
                                                                                                float param_90 = 1.0 - (abs(n_7 - 0.5) * 24.0);
                                                                                                float3 param_91 = float3(f_3, float(i_1), 2.0);
                                                                                                float _4901 = fxH(param_91);
                                                                                                s_2 += (pow(saturate0(param_90), 6.0) * step(0.3499999940395355224609375, _4901));
                                                                                            }
                                                                                            float param_92 = s_2;
                                                                                            glow = ((((c1 * s_2) * 3.599999904632568359375) + ((float3(1.0) * pow(saturate0(param_92), 4.0)) * 2.400000095367431640625)) + (c2 * 0.0599999986588954925537109375)) * st;
                                                                                            base = c2 * 0.0500000007450580596923828125;
                                                                                            rough = 0.3499999940395355224609375;
                                                                                            metal = 0.60000002384185791015625;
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
    float _1942;
    if (ax)
    {
        _1942 = u.y;
    }
    else
    {
        _1942 = u.x;
    }
    float w = _1942 * 100.0;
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
    float _2011;
    if (fast::max(o.x, o.y) < 0.0)
    {
        _2011 = 1.0;
    }
    else
    {
        _2011 = exp((-dist) * 0.300000011920928955078125);
    }
    float inner = _2011;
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
    float3 _4938 = float3(uv, ref);
    return tAtlas.sample_compare(cmp, _4938.xy, _4938.z);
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
        float2 param_5 = fast::clamp(uv + (((rot * _5094[i]) * texel) * radius), tileMin, tileMax);
        float param_6 = ref;
        s_1 += shadowTap(param_5, param_6, tAtlas, cmp);
    }
    return s_1 / 16.0;
}

static inline __attribute__((always_inline))
float viewShadow(thread const ShadowViewGPU& v, thread const float3& P, thread const float3& N, thread const float& normalBias, thread const float2& pixel, constant NxFrameBlock& v_2540, depth2d<float> tAtlas, sampler cmp)
{
    float3 Pn = P + (N * (normalBias * v.params.x));
    float4 c = v.viewProj * float4(Pn, 1.0);
    float _5141 = c.w;
    float4 _5142 = c;
    float3 _5145 = _5142.xyz / float3(_5141);
    c.x = _5145.x;
    c.y = _5145.y;
    c.z = _5145.z;
    float2 uv = (c.xy * float2(0.5, -0.5)) + float2(0.5);
    bool _5162 = any(uv < float2(0.0));
    bool _5169;
    if (!_5162)
    {
        _5169 = any(uv > float2(1.0));
    }
    else
    {
        _5169 = _5162;
    }
    bool _5176;
    if (!_5169)
    {
        _5176 = c.z > 1.0;
    }
    else
    {
        _5176 = _5169;
    }
    bool _5183;
    if (!_5176)
    {
        _5183 = c.z < 0.0;
    }
    else
    {
        _5183 = _5176;
    }
    if (_5183)
    {
        return 1.0;
    }
    float texel = v_2540.f.shadowParams.x;
    float2 auv = v.atlasRect.xy + (uv * v.atlasRect.zw);
    float2 tileMin = v.atlasRect.xy + float2(texel);
    float2 tileMax = (v.atlasRect.xy + v.atlasRect.zw) - float2(texel);
    float2 param = auv;
    float param_1 = c.z;
    float2 param_2 = tileMin;
    float2 param_3 = tileMax;
    uint param_4 = v_2540.f.counts.z;
    float param_5 = v_2540.f.shadowParams.y;
    float param_6 = texel;
    float2 param_7 = pixel;
    return pcf(param, param_1, param_2, param_3, param_4, param_5, param_6, param_7, tAtlas, cmp);
}

static inline __attribute__((always_inline))
uint cubeFace(thread const float3& d)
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
        return (d.x >= 0.0) ? 0u : 1u;
    }
    if (a.y >= a.z)
    {
        return (d.y >= 0.0) ? 2u : 3u;
    }
    return (d.z >= 0.0) ? 4u : 5u;
}

static inline __attribute__((always_inline))
float lightShadow(thread const LightGPU& L, thread const float3& P, thread const float3& N, thread const float& viewDepth, thread const float2& pixel, constant NxFrameBlock& v_2540, depth2d<float> tAtlas, sampler cmp, const device NxShadowViews& v_5307)
{
    int first = int(L.color.w);
    uint count = uint(L.shadow.z);
    bool _5253 = (first < 0) || (count == 0u);
    bool _5260;
    if (!_5253)
    {
        _5260 = v_2540.f.counts.z == 0u;
    }
    else
    {
        _5260 = _5253;
    }
    if (_5260)
    {
        return 1.0;
    }
    uint type = uint(L.directionType.w);
    float s;
    if (type == 0u)
    {
        if (viewDepth > v_2540.f.shadowParams.w)
        {
            return 1.0;
        }
        uint ci = count - 1u;
        for (uint i = 0u; i < count; i++)
        {
            if (viewDepth < v_2540.f.cascadeSplits[i])
            {
                ci = i;
                break;
            }
        }
        uint _5311 = uint(first) + ci;
        ShadowViewGPU param;
        param.viewProj = v_5307.views[_5311].viewProj;
        param.atlasRect = v_5307.views[_5311].atlasRect;
        param.params = v_5307.views[_5311].params;
        float3 param_1 = P;
        float3 param_2 = N;
        float param_3 = L.shadow.x;
        float2 param_4 = pixel;
        s = viewShadow(param, param_1, param_2, param_3, param_4, v_2540, tAtlas, cmp);
        float end = v_2540.f.cascadeSplits[ci];
        float _5339;
        if (ci > 0u)
        {
            _5339 = v_2540.f.cascadeSplits[ci - 1u];
        }
        else
        {
            _5339 = 0.0;
        }
        float start = _5339;
        float band = (end - start) * v_2540.f.shadowParams.z;
        float param_5 = (viewDepth - (end - band)) / fast::max(band, 0.001000000047497451305389404296875);
        float t = saturate0(param_5);
        if (t > 0.0)
        {
            float _5375;
            if ((ci + 1u) < count)
            {
                uint _5382 = (uint(first) + ci) + 1u;
                ShadowViewGPU param_6;
                param_6.viewProj = v_5307.views[_5382].viewProj;
                param_6.atlasRect = v_5307.views[_5382].atlasRect;
                param_6.params = v_5307.views[_5382].params;
                float3 param_7 = P;
                float3 param_8 = N;
                float param_9 = L.shadow.x;
                float2 param_10 = pixel;
                _5375 = viewShadow(param_6, param_7, param_8, param_9, param_10, v_2540, tAtlas, cmp);
            }
            else
            {
                _5375 = 1.0;
            }
            s = mix(s, _5375, t);
        }
    }
    else
    {
        if (type == 2u)
        {
            ShadowViewGPU param_11;
            param_11.viewProj = v_5307.views[first].viewProj;
            param_11.atlasRect = v_5307.views[first].atlasRect;
            param_11.params = v_5307.views[first].params;
            float3 param_12 = P;
            float3 param_13 = N;
            float param_14 = L.shadow.x;
            float2 param_15 = pixel;
            s = viewShadow(param_11, param_12, param_13, param_14, param_15, v_2540, tAtlas, cmp);
        }
        else
        {
            float3 param_16 = P - L.positionRange.xyz;
            uint _5441 = uint(first) + cubeFace(param_16);
            ShadowViewGPU param_17;
            param_17.viewProj = v_5307.views[_5441].viewProj;
            param_17.atlasRect = v_5307.views[_5441].atlasRect;
            param_17.params = v_5307.views[_5441].params;
            float3 param_18 = P;
            float3 param_19 = N;
            float param_20 = L.shadow.x;
            float2 param_21 = pixel;
            s = viewShadow(param_17, param_18, param_19, param_20, param_21, v_2540, tAtlas, cmp);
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
Shaded shadeSurface(thread const bool& frontFacing, constant NxFrameBlock& v_2540, depth2d<float> tAtlas, sampler cmp, const device NxShadowViews& v_5307, sampler smp, const device NxInstances& v_5745, thread uint& vInstance, const device NxMaterials& v_5768, thread float2& vUV, thread float2& vUV1, texture2d<float> tBase, sampler clampSmp, thread float3& vWorldPos, texture2d<float> tNormal, texture2d<float> tMetal, texture2d<float> tRough, texture2d<float> tAO, texture2d<float> tEmissive, thread float3& vNormal, thread float4& vTangent, const device NxLights& v_6323, texture2d<float> tSSAO, thread float4& gl_FragCoord, texture2d<float> tDFG, thread float& vViewDepth, const device NxProbes& v_7925, texturecube<float> tLocalProbe, texturecube<float> tSkyProbe, texture2d<float> tPlanar, texture2d<float> tRefract)
{
    InstanceGPU I;
    I.model = v_5745.inst[vInstance].model;
    I.normalMat = v_5745.inst[vInstance].normalMat;
    I.meta = v_5745.inst[vInstance].meta;
    I.lights = v_5745.inst[vInstance].lights;
    MaterialParams m;
    m.baseColor = v_5768.materials[I.meta.x].baseColor;
    m.emissive = v_5768.materials[I.meta.x].emissive;
    m.mrsn = v_5768.materials[I.meta.x].mrsn;
    m.aoClip = v_5768.materials[I.meta.x].aoClip;
    m.uvTransform = v_5768.materials[I.meta.x].uvTransform;
    m.flags = v_5768.materials[I.meta.x].flags;
    uint flags = m.flags.x;
    uint uvSets = m.flags.y;
    spvUnsafeArray<float2, 2> _5816 = spvUnsafeArray<float2, 2>({ (vUV * m.uvTransform.xy) + m.uvTransform.zw, (vUV1 * m.uvTransform.xy) + m.uvTransform.zw });
    spvUnsafeArray<float2, 2> uvT;
    uvT = _5816;
    float4 base;
    if ((flags & 512u) != 0u)
    {
        float4 wgt = tBase.sample(clampSmp, vUV);
        wgt /= float4(fast::max(((wgt.x + wgt.y) + wgt.z) + wgt.w, 9.9999997473787516355514526367188e-05));
        float2 wq = vWorldPos.xz + v_2540.f.worldOrigin.xz;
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
        float3 _6075;
        if (vUV1.y > 0.0)
        {
            float3 param_16 = base.xyz;
            float3 param_17 = vTangent.xyz;
            float2 param_18 = vUV1;
            float param_19 = m.mrsn.y;
            float3 param_20 = vWorldPos;
            float3 param_21 = fast::normalize(v_2540.f.cameraPos.xyz - vWorldPos);
            float3 param_22 = mix(v_2540.f.groundColor.xyz, v_2540.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2540.f.skyZenith.w;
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
        float3 T = fast::normalize(vTangent.xyz);
        float3 W = N;
        float2 param_23 = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 param_24 = W;
        float3 param_25 = T;
        float3 param_26 = fast::normalize(v_2540.f.cameraPos.xyz - vWorldPos);
        float param_27 = m.emissive.w;
        float3 param_28 = mix(v_2540.f.groundColor.xyz, v_2540.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2540.f.skyZenith.w;
        float3 param_29 = m.baseColor.xyz;
        float2 param_30;
        float3 _6176 = nxRoom(tBase, smp, param_23, param_24, param_25, param_26, param_27, param_28, param_29, param_30);
        float2 tilt = param_30;
        emissive = _6176;
        base.x = 0.0;
        base.y = 0.0;
        base.z = 0.0;
        N = fast::normalize((W + (T * tilt.x)) + float3(0.0, tilt.y, 0.0));
    }
    if ((flags & 2048u) != 0u)
    {
        float2 fuv = (vUV * m.uvTransform.xy) + m.uvTransform.zw;
        float3 toE = v_2540.f.cameraPos.xyz - vWorldPos;
        float dist = length(toE);
        float3 V = toE / float3(dist);
        float param_31 = m.emissive.w;
        float night = saturate0(param_31);
        float y0 = fast::max(vWorldPos.y - 5.0, 0.0);
        float3 T_1 = fast::normalize(vTangent.xyz);
        float3 sky0 = mix(v_2540.f.groundColor.xyz, v_2540.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2540.f.skyZenith.w;
        float2 param_32 = floor(v_5745.inst[vInstance].model[3].xz * 0.100000001490116119384765625);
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
        float3 li = mix(v_2540.f.groundColor.xyz, v_2540.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_2540.f.skyZenith.w;
        float3 R = reflect(-V, w.N);
        for (uint i = 0u; i < min(v_2540.f.counts.x, 2u); i++)
        {
            float param_43 = -dot(N, v_6323.lights[i].directionType.xyz);
            li += (v_6323.lights[i].color.xyz * (saturate0(param_43) * 0.3183098733425140380859375));
        }
        float param_44 = dot(N, V);
        float NoV = saturate0(param_44);
        float fr = 1.0 - NoV;
        fr = (((fr * fr) * fr) * fr) * fr;
        float F = w.f0 + ((1.0 - w.f0) * fr);
        float param_45 = R.y;
        float3 skyR = mix(v_2540.f.skyHorizon.xyz, v_2540.f.skyZenith.xyz, float3(saturate0(param_45))) * v_2540.f.skyZenith.w;
        float param_46 = dot(R, v_2540.f.sunDir.xyz);
        float sg = saturate0(param_46);
        sg *= sg;
        sg *= sg;
        sg *= sg;
        skyR += (v_2540.f.sunColor.xyz * ((0.0500000007450580596923828125 * sg) + (0.550000011920928955078125 * pow(sg, 40.0))));
        float3 _6419;
        if (dist < 420.0)
        {
            float3 param_47 = vWorldPos;
            float3 param_48 = R;
            float param_49 = night;
            float3 param_50 = skyR;
            float3 param_51 = sky0;
            float param_52 = smoothstep(30.0, 200.0, dist);
            _6419 = cityMirror(param_47, param_48, param_49, param_50, param_51, param_52);
        }
        else
        {
            float param_53 = 1.0 - (R.y * 2.0);
            _6419 = mix(skyR, sky0 * 0.4000000059604644775390625, float3(0.449999988079071044921875 * saturate0(param_53)));
        }
        float3 mirror = _6419;
        float2 param_54 = float2(seed * 31.0, 4.0);
        float param_55 = ch1(param_54);
        float3 tube = cityNeon(param_55);
        float3 param_56 = R;
        float3 wall = (base.xyz * (li + (tube * ((night * 0.4199999868869781494140625) * exp((-y0) * 0.085000000894069671630859375))))) + ((nxSky(param_56, v_2540) * (0.039999999105930328369140625 + (0.5 * fr))) * 0.3499999940395355224609375);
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
        float near = 1.0 - smoothstep(12.0, 70.0, length(vWorldPos - v_2540.f.cameraPos.xyz));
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
    if (v_2540.f.aoParams.x > 0.5)
    {
        ao *= tSSAO.sample(clampSmp, (gl_FragCoord.xy * v_2540.f.renderParams.xy)).x;
    }
    if ((flags & 256u) != 0u)
    {
        float tm = v_2540.f.cameraParams.y;
        float2 wp = vWorldPos.xz;
        float camDist = length(vWorldPos - v_2540.f.cameraPos.xyz);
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
            float4 rp = v_2540.f.waterRipples[ri];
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
        float3 _6943 = nt;
        float2 _6945 = _6943.xy * m.mrsn.w;
        nt.x = _6945.x;
        nt.y = _6945.y;
        float3 T_2 = fast::normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        float3 B = cross(N, T_2) * vTangent.w;
        N = fast::normalize(((T_2 * nt.x) + (B * nt.y)) + (N * nt.z));
    }
    int fx = 0;
    if ((flags & 8192u) != 0u)
    {
        fx = int((m.aoClip.z * 32.0) + 0.5);
        float4x4 M = I.model;
        float3 d_1 = vWorldPos - M[3].xyz;
        float3 l = float3(length(M[0].xyz), length(M[1].xyz), length(M[2].xyz));
        float3 Vv = fast::normalize(v_2540.f.cameraPos.xyz - vWorldPos);
        float3 Ng = fast::normalize(vNormal);
        if (!frontFacing)
        {
            Ng = -Ng;
        }
        float3x3 A = float3x3(float3(M[0].xyz / float3(l.x)), float3(M[1].xyz / float3(l.y)), float3(M[2].xyz / float3(l.z)));
        float3 o = float3(dot(d_1, A[0]), dot(d_1, A[1]), dot(d_1, A[2]));
        float3 on = float3(dot(Ng, A[0]), dot(Ng, A[1]), dot(Ng, A[2]));
        bool lies = (fx >= 14) && (fx <= 16);
        int param_69 = fx;
        float3 param_70 = o;
        float3 param_71 = select(on, Ng, bool3(lies));
        float3 param_72 = vWorldPos;
        float3 param_73 = Vv;
        float3 param_74 = v_2540.f.sunDir.xyz;
        float2 param_75 = vUV;
        float3 param_76 = m.baseColor.xyz;
        float3 param_77 = m.emissive.xyz;
        float param_78 = (v_2540.f.cameraParams.y * m.aoClip.w) * 2.0;
        float param_79 = exp2((as_type<float>(m.flags.z) - 0.5) * 4.0);
        float param_80 = as_type<float>(m.flags.w) * 2.0;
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
        roughness = fast::max(roughness, 0.04500000178813934326171875);
    }
    float cnight = 0.0;
    float wet = 0.0;
    float soaked = v_2540.f.renderParams.z;
    float rain = v_2540.f.renderParams.w;
    float2 rings = float2(0.0);
    float3 bounce = float3(0.0);
    bool street = (flags & 4096u) != 0u;
    if (street)
    {
        float param_87 = (m.emissive.w - 0.60000002384185791015625) * 2.5;
        cnight = saturate0(param_87);
        float dist_1 = length(v_2540.f.cameraPos.xyz - vWorldPos);
        bool _7217 = dist_1 < 220.0;
        bool _7223;
        if (_7217)
        {
            _7223 = vWorldPos.y < 9.0;
        }
        else
        {
            _7223 = _7217;
        }
        bool _7229;
        if (_7223)
        {
            _7229 = vWorldPos.y > (-1.0);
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
            _7230 = float4(0.0, 0.0, 0.0, 1.0);
        }
        float4 foot = _7230;
        if (vNormal.y > 0.699999988079071044921875)
        {
            bounce = foot.xyz * 0.62000000476837158203125;
            ao *= foot.w;
            float2 q = vWorldPos.xz;
            float2 param_90 = q * 0.12999999523162841796875;
            float2 param_91 = (q * 0.4699999988079071044921875) + float2(9.0);
            float2 param_92 = q * 1.89999997615814208984375;
            float n = (cnoise(param_90) + (0.449999988079071044921875 * cnoise(param_91))) + (0.1599999964237213134765625 * cnoise(param_92));
            wet = (smoothstep(mix(0.800000011920928955078125, 0.5, soaked), mix(0.980000019073486328125, 0.86000001430511474609375, soaked), n) * fast::max(mix(0.550000011920928955078125, 1.0, cnight), soaked)) * (1.0 - smoothstep(160.0, 260.0, dist_1));
            N = fast::normalize(mix(N, float3(0.0, 1.0, 0.0), float3(0.939999997615814208984375 * wet)));
            float4 _7308 = base;
            float3 _7310 = _7308.xyz * (((1.0 - (0.449999988079071044921875 * wet)) - (0.119999997317790985107421875 * cnight)) * (1.0 - (0.300000011920928955078125 * soaked)));
            base.x = _7310.x;
            base.y = _7310.y;
            base.z = _7310.z;
            if ((rain > 0.0) && (dist_1 < 30.0))
            {
                float2 param_93 = q;
                float param_94 = v_2540.f.cameraParams.y;
                float param_95 = 0.25 + (0.550000011920928955078125 * rain);
                rings = cityDrops(param_93, param_94, param_95) * ((0.3499999940395355224609375 + (0.64999997615814208984375 * wet)) * (1.0 - (dist_1 / 30.0)));
                N = fast::normalize(N + (float3(rings.x, 0.0, rings.y) * 0.449999988079071044921875));
            }
        }
        else
        {
            float2 param_96 = floor(vWorldPos.xz * 0.0199999995529651641845703125) + float2(3.0);
            float param_97 = ch1(param_96);
            bounce = cityNeon(param_97) * ((cnight * 0.20000000298023223876953125) * exp((-abs(vWorldPos.y - 5.0)) * 0.2199999988079071044921875));
        }
    }
    float2 suv0 = uvT[(uvSets >> 5u) & 1u];
    s.N = N;
    s.roughness = roughness;
    float3 P = vWorldPos;
    float3 V_1 = fast::normalize(v_2540.f.cameraPos.xyz - P);
    float NoV_1 = fast::max(dot(N, V_1), 9.9999997473787516355514526367188e-05);
    float a = roughness * roughness;
    float3 f0 = mix(float3(0.07999999821186065673828125 * m.mrsn.z), base.xyz, float3(metallic));
    float3 diffuseColor = base.xyz * (1.0 - metallic);
    float2 dfg = tDFG.sample(clampSmp, float2(NoV_1, roughness), level(0.0)).xy;
    float3 energyComp = float3(1.0) + (f0 * ((1.0 / fast::max(dfg.x + dfg.y, 0.001000000047497451305389404296875)) - 1.0));
    float3 param_98 = (f0 * dfg.x) + float3(dfg.y);
    float param_99 = luminance(param_98) * (1.0 - roughness);
    s.reflectivity = saturate0(param_99);
    if ((flags & 256u) != 0u)
    {
        float fr_1 = pow(1.0 - NoV_1, 4.0);
        float param_100 = mix(s.alpha, 1.0, fr_1);
        s.alpha = saturate0(param_100);
        s.reflectivity = fast::max(s.reflectivity, mix(0.25, 0.89999997615814208984375, fr_1));
    }
    float3 dif = float3(0.0);
    float3 spe = float3(0.0);
    float2 pixel = gl_FragCoord.xy;
    LightGPU L;
    for (uint i_1 = 0u; i_1 < v_2540.f.counts.x; i_1++)
    {
        L.positionRange = v_6323.lights[i_1].positionRange;
        L.directionType = v_6323.lights[i_1].directionType;
        L.color = v_6323.lights[i_1].color;
        L.spot = v_6323.lights[i_1].spot;
        L.shadow = v_6323.lights[i_1].shadow;
        LightGPU param_101 = L;
        float3 param_102 = P;
        float3 param_103 = N;
        float param_104 = vViewDepth;
        float2 param_105 = pixel;
        float sh = lightShadow(param_101, param_102, param_103, param_104, param_105, v_2540, tAtlas, cmp, v_5307);
        if (sh > 0.0)
        {
            float3 Ls = -L.directionType.xyz;
            bool _7532 = v_2540.f.sunDir.w > 0.0;
            bool _7542;
            if (_7532)
            {
                _7542 = dot(Ls, v_2540.f.sunDir.xyz) > 0.99989998340606689453125;
            }
            else
            {
                _7542 = _7532;
            }
            if (_7542)
            {
                float sr = 0.0046999999321997165679931640625 * fast::max(v_2540.f.sunDir.w, 0.100000001490116119384765625);
                float3 Rr = reflect(-V_1, N);
                float3 cr = (Rr * dot(Ls, Rr)) - Ls;
                float param_106 = sr / fast::max(length(cr), 9.9999997473787516355514526367188e-06);
                float3 Lc = fast::normalize(Ls + (cr * saturate0(param_106)));
                float param_107 = a + sr;
                float ap = saturate0(param_107);
                float norm = (a / ap) * (a / ap);
                float3 sp = float3(0.0);
                float3 d0 = float3(0.0);
                float3 s1 = float3(0.0);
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
        L_1.positionRange = v_6323.lights[idx].positionRange;
        L_1.directionType = v_6323.lights[idx].directionType;
        L_1.color = v_6323.lights[idx].color;
        L_1.spot = v_6323.lights[idx].spot;
        L_1.shadow = v_6323.lights[idx].shadow;
        float3 toL = L_1.positionRange.xyz - P;
        float d_2 = length(toL);
        float3 Ld = toL / float3(fast::max(d_2, 9.9999997473787516355514526367188e-05));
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
        if (att <= 0.0)
        {
            continue;
        }
        LightGPU param_143 = L_1;
        float3 param_144 = P;
        float3 param_145 = N;
        float param_146 = vViewDepth;
        float2 param_147 = pixel;
        float sh_1 = lightShadow(param_143, param_144, param_145, param_146, param_147, v_2540, tAtlas, cmp, v_5307);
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
        if (v_2540.f.counts.x > 0u)
        {
            _7824 = v_6323.lights[0].color.xyz;
        }
        else
        {
            _7824 = float3(1.0);
        }
        float3 sunRad = _7824;
        float3 param_158 = dif;
        float3 param_159 = diffuseColor * sunRad;
        float lit = luminance(param_158) / fast::max(luminance(param_159) / 3.1415927410125732421875, 9.9999997473787516355514526367188e-05);
        float w_1 = 0.02999999932944774627685546875;
        float tone = (0.300000011920928955078125 + (0.319999992847442626953125 * smoothstep(0.119999997317790985107421875 - w_1, 0.119999997317790985107421875 + w_1, lit))) + (0.37999999523162841796875 * smoothstep(0.519999980926513671875 - w_1, 0.519999980926513671875 + w_1, lit));
        dif = (diffuseColor * sunRad) * (tone / 3.1415927410125732421875);
        float param_160 = dot(N, fast::normalize(V_1 + v_2540.f.sunDir.xyz));
        spe = ((float3(1.0) * smoothstep(0.959999978542327880859375, 0.97500002384185791015625, pow(saturate0(param_160), 6.0))) * 0.5) * step(0.5, lit);
        float ink = smoothstep(0.23999999463558197021484375, 0.300000011920928955078125, NoV_1);
        dif *= ink;
        diffuseColor *= mix(0.1500000059604644775390625, 0.3499999940395355224609375, ink);
    }
    float3 R_1 = reflect(-V_1, N);
    float probeMips = v_2540.f.groundColor.w;
    float3 prefiltered;
    float3 irradiance;
    if (probeMips > 0.0)
    {
        uint probe = (I.meta.z >> uint(8)) & 255u;
        float intensity = v_2540.f.aoParams.z;
        if (probe != 255u)
        {
            ProbeGPU p;
            p.position = v_7925.probes[probe].position;
            p.boxMin = v_7925.probes[probe].boxMin;
            p.boxMax = v_7925.probes[probe].boxMax;
            float mips = p.boxMin.w;
            float3 param_161 = P;
            float3 param_162 = R_1;
            ProbeGPU param_163 = p;
            prefiltered = tLocalProbe.sample(clampSmp, boxProject(param_161, param_162, param_163), level(roughness * (mips - 1.0))).xyz * p.position.w;
            float3 param_164 = P;
            float3 param_165 = N;
            ProbeGPU param_166 = p;
            irradiance = tLocalProbe.sample(clampSmp, boxProject(param_164, param_165, param_166), level(mips - 1.0)).xyz * p.position.w;
        }
        else
        {
            prefiltered = tSkyProbe.sample(clampSmp, R_1, level(roughness * (probeMips - 1.0))).xyz;
            irradiance = tSkyProbe.sample(clampSmp, N, level(probeMips - 1.0)).xyz;
        }
        prefiltered *= (intensity * v_2540.f.skyZenith.w);
        irradiance *= (intensity * v_2540.f.skyZenith.w);
    }
    else
    {
        irradiance = mix(v_2540.f.groundColor.xyz, v_2540.f.skyHorizon.xyz, float3(0.5 + (0.5 * N.y))) * v_2540.f.skyZenith.w;
        float param_167 = R_1.y;
        float param_168 = 0.5 + (R_1.y * 2.0);
        prefiltered = mix(v_2540.f.groundColor.xyz, mix(v_2540.f.skyHorizon.xyz, v_2540.f.skyZenith.xyz, float3(saturate0(param_167))), float3(saturate0(param_168))) * v_2540.f.skyZenith.w;
    }
    float param_169 = (pow(NoV_1 + ao, exp2(((-16.0) * a) - 1.0)) - 1.0) + ao;
    float specAO = mix(1.0, saturate0(param_169), v_2540.f.aoParams.y);
    s.diffuse = dif + ((diffuseColor * irradiance) * ao);
    s.specular = (spe + (((prefiltered * ((f0 * dfg.x) + float3(dfg.y))) * energyComp) * specAO)) + emissive;
    if (((((fx == 3) || (fx == 4)) || (fx == 8)) || (fx == 21)) || (fx == 23))
    {
        s.specular = emissive;
        s.diffuse *= 0.0;
    }
    if (street)
    {
        bool ground = vNormal.y > 0.699999988079071044921875;
        bool _8131 = !ground;
        bool _8137;
        if (_8131)
        {
            _8137 = m.emissive.x > 0.0;
        }
        else
        {
            _8137 = _8131;
        }
        bool _8191;
        if (_8137)
        {
            bool _8143 = suv0.y < 0.3125;
            bool _8163;
            if (!_8143)
            {
                bool _8150 = suv0.y < 0.625;
                bool _8156;
                if (_8150)
                {
                    _8156 = suv0.x > 0.5;
                }
                else
                {
                    _8156 = _8150;
                }
                bool _8162;
                if (_8156)
                {
                    _8162 = suv0.x < 0.75;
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
                bool _8169 = suv0.y > 0.75;
                bool _8176;
                if (_8169)
                {
                    _8176 = suv0.y < 0.875;
                }
                else
                {
                    _8176 = _8169;
                }
                bool _8183;
                if (_8176)
                {
                    _8183 = suv0.x > 0.4375;
                }
                else
                {
                    _8183 = _8176;
                }
                bool _8189;
                if (_8183)
                {
                    _8189 = suv0.x < 0.625;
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
            _8194 = fast::max(wet, fast::max(0.300000011920928955078125 * cnight, 0.519999980926513671875 * soaked));
        }
        else
        {
            _8194 = 0.0;
        }
        float film = _8194;
        s.diffuse += (diffuseColor * bounce);
        if (pane || (film > 0.0199999995529651641845703125))
        {
            float3 _8221;
            if (ground)
            {
                _8221 = fast::normalize(mix(N, float3(0.0, 1.0, 0.0), float3(0.75)) + (float3(rings.x, 0.0, rings.y) * 0.100000001490116119384765625));
            }
            else
            {
                _8221 = fast::normalize(vNormal);
            }
            float3 M_1 = _8221;
            float3 Q = reflect(-V_1, M_1);
            float _8245;
            if (ground)
            {
                _8245 = fast::max(Q.y, 0.0199999995529651641845703125);
            }
            else
            {
                _8245 = Q.y;
            }
            Q.y = _8245;
            float param_170 = dot(M_1, V_1);
            float c = 1.0 - saturate0(param_170);
            float c2 = c * c;
            float F_1 = (ground ? 0.02999999932944774627685546875 : 0.04500000178813934326171875) + (((0.949999988079071044921875 * c2) * c2) * c);
            float3 param_171 = Q;
            float _8297;
            if (ground)
            {
                _8297 = mix(1.0, 0.25, wet);
            }
            else
            {
                _8297 = 0.0;
            }
            float3 param_172 = P + (M_1 * 0.0500000007450580596923828125);
            float3 param_173 = Q;
            float param_174 = cnight;
            float3 param_175 = nxSky(param_171, v_2540);
            float3 param_176 = mix(v_2540.f.groundColor.xyz, v_2540.f.skyHorizon.xyz, float3(0.699999988079071044921875)) * v_2540.f.skyZenith.w;
            float param_177 = _8297;
            float3 seen = cityMirror(param_172, param_173, param_174, param_175, param_176, param_177);
            F_1 *= (ground ? film : 1.0);
            s.diffuse *= (1.0 - F_1);
            s.specular = (s.specular * (1.0 - F_1)) + (seen * F_1);
        }
    }
    bool _8336 = (flags & 256u) == 0u;
    bool _8343;
    if (_8336)
    {
        _8343 = v_2540.f.waterCaustics.x > 0.5;
    }
    else
    {
        _8343 = _8336;
    }
    bool _8351;
    if (_8343)
    {
        _8351 = P.y < v_2540.f.waterCaustics.y;
    }
    else
    {
        _8351 = _8343;
    }
    if (_8351)
    {
        float wd = v_2540.f.waterCaustics.y - P.y;
        float tc = v_2540.f.cameraParams.y * 0.60000002384185791015625;
        float2 cp = P.xz * 0.699999988079071044921875;
        float2 param_178 = ((P.xz * 0.800000011920928955078125) + (v_2540.f.worldOrigin.xz * 0.800000011920928955078125)) + (float2(0.5, 0.3499999940395355224609375) * tc);
        float c1 = cnoise(param_178);
        float2 param_179 = ((P.xz * 1.25) + (v_2540.f.worldOrigin.xz * 1.25)) - (float2(0.4000000059604644775390625, 0.60000002384185791015625) * tc);
        float c2_1 = cnoise(param_179);
        float param_180 = N.y;
        float param_181 = v_2540.f.sunDir.y * 2.0;
        float caus = ((((pow(1.0 - abs((c1 + c2_1) - 1.0), 14.0) * 1.7999999523162841796875) * exp((-wd) * 0.300000011920928955078125)) * smoothstep(0.0, 0.25, wd)) * saturate0(param_180)) * saturate0(param_181);
        s.diffuse += (((((diffuseColor * v_2540.f.sunColor.xyz) * caus) * v_2540.f.waterCaustics.z) * ao) * (1.0 - smoothstep(25.0, 110.0, length(P - v_2540.f.cameraPos.xyz))));
    }
    if ((flags & 256u) != 0u)
    {
        float2 suv = gl_FragCoord.xy * v_2540.f.renderParams.xy;
        float2 dN = N.xz - fast::normalize(vNormal).xz;
        float fr_2 = pow(1.0 - NoV_1, 4.0);
        float F_2 = mix(0.0199999995529651641845703125, 0.85000002384185791015625, fr_2);
        float3 refl = prefiltered;
        if (v_2540.f.waterParams.x > 0.5)
        {
            float2 param_182 = suv + (dN * 0.5);
            float param_183 = v_2540.f.waterParams.z;
            refl = mix(refl, tPlanar.sample(clampSmp, saturate0(param_182)).xyz, float3(saturate0(param_183)));
        }
        s.specular = (spe + (((refl * F_2) * energyComp) * specAO)) + emissive;
        if (v_2540.f.waterParams.y > 0.5)
        {
            float2 param_184 = suv + ((dN * v_2540.f.waterParams.w) * 10.0);
            float3 seen_1 = tRefract.sample(clampSmp, saturate0(param_184)).xyz;
            float param_185 = s.alpha;
            s.diffuse = mix(seen_1, s.diffuse, float3(saturate0(param_185))) * (1.0 - F_2);
            s.alpha = 1.0;
        }
        float steep = 1.0 - fast::normalize(vNormal).y;
        float2 fp = (vWorldPos.xz * 3.099999904632568359375) + (float2(0.4000000059604644775390625, 0.300000011920928955078125) * v_2540.f.cameraParams.y);
        float breakup = 0.550000011920928955078125 + ((0.449999988079071044921875 * sin(fp.x)) * sin((fp.y * 1.2999999523162841796875) + (fp.x * 0.5)));
        float param_186 = (length(vWorldPos - v_2540.f.cameraPos.xyz) - 40.0) / 120.0;
        float foam = (smoothstep(0.2199999988079071044921875, 0.449999988079071044921875, steep) * breakup) * (1.0 - saturate0(param_186));
        float3 shore = tAO.sample(clampSmp, vUV).xyz;
        bool _8609 = shore.z < 0.980000019073486328125;
        bool _8616;
        if (_8609)
        {
            _8616 = shore.x < 0.9900000095367431640625;
        }
        else
        {
            _8616 = _8609;
        }
        if (_8616)
        {
            float deep = shore.x * 8.0;
            float wide = fast::max(shore.z * 8.0, 0.0500000007450580596923828125);
            float tm_1 = v_2540.f.cameraParams.y;
            float far = smoothstep(60.0, 420.0, length(vWorldPos - v_2540.f.cameraPos.xyz));
            float2 q_1 = vWorldPos.xz + v_2540.f.worldOrigin.xz;
            float2 param_187 = (q_1 * 0.550000011920928955078125) + (float2(0.100000001490116119384765625, 0.0599999986588954925537109375) * tm_1);
            float n1 = mix(cnoise(param_187), 0.5, far);
            float2 param_188 = (q_1 * 1.35000002384185791015625) - (float2(0.119999997317790985107421875, 0.17000000178813934326171875) * tm_1);
            float n2 = cnoise(param_188);
            float2 param_189 = ((q_1 * 0.20999999344348907470703125) + float2(11.0)) + float2(tm_1 * 0.0500000007450580596923828125);
            float n3 = cnoise(param_189);
            float web = mix(smoothstep(0.0500000007450580596923828125 + (0.2199999988079071044921875 * n3), 0.0, abs((n1 + n2) - 1.0)), 0.3499999940395355224609375, far);
            float rim = smoothstep(wide * 0.449999988079071044921875, 0.0, deep + (((n1 - 0.5) * wide) * 0.3499999940395355224609375));
            float roll = (smoothstep(0.7200000286102294921875, 1.0, sin((((deep / wide) * 7.0) + (tm_1 * 0.800000011920928955078125)) + ((n1 - 0.5) * 3.0))) * smoothstep(wide * 1.7000000476837158203125, wide * 0.300000011920928955078125, deep)) * mix(smoothstep(0.3499999940395355224609375, 0.64999997615814208984375, n2), 0.5, far);
            float param_190 = ((rim * (0.449999988079071044921875 + (0.550000011920928955078125 * web))) + (roll * 0.699999988079071044921875)) + ((smoothstep(wide * 1.39999997615814208984375, 0.0, deep) * web) * 0.3499999940395355224609375);
            foam = fast::max(foam, shore.y * saturate0(param_190));
            float param_191 = foam;
            s.alpha = fast::max(s.alpha, saturate0(param_191));
        }
        float3 white = irradiance;
        for (uint i_2 = 0u; i_2 < min(v_2540.f.counts.x, 2u); i_2++)
        {
            float param_192 = -((device float*)&v_6323.lights[i_2].directionType)[1u];
            white += (v_6323.lights[i_2].color.xyz * (saturate0(param_192) / 3.1415927410125732421875));
        }
        float param_193 = foam;
        s.diffuse = mix(s.diffuse, float3(0.86000001430511474609375, 0.89999997615814208984375, 0.920000016689300537109375) * white, float3(saturate0(param_193) * 0.920000016689300537109375));
        float param_194 = foam;
        s.specular *= (1.0 - (0.800000011920928955078125 * saturate0(param_194)));
    }
    return s;
}

static inline __attribute__((always_inline))
float3 applyFog(thread const float3& color, thread const float3& P, thread const float& alpha, constant NxFrameBlock& v_2540)
{
    float density = v_2540.f.fogColor.w;
    if (density <= 0.0)
    {
        return color;
    }
    float3 V = P - v_2540.f.cameraPos.xyz;
    float dist = length(V);
    float d = fast::max(0.0, dist - v_2540.f.fogParams.z);
    if (d <= 0.0)
    {
        return color;
    }
    float k = fast::max(v_2540.f.fogParams.x, 9.9999997473787516355514526367188e-05);
    float h0 = v_2540.f.cameraPos.y - v_2540.f.fogParams.y;
    float h1 = P.y - v_2540.f.fogParams.y;
    float dh = k * (h1 - h0);
    float _2601;
    if (abs(dh) > 9.9999997473787516355514526367188e-05)
    {
        _2601 = (exp((-k) * h0) - exp((-k) * h1)) / dh;
    }
    else
    {
        _2601 = exp((-k) * h0);
    }
    float fh = _2601;
    float amount = fast::min(1.0 - exp(((-density) * d) * fast::max(fh, 0.0)), v_2540.f.fogParams.w);
    float param = dot(V / float3(fast::max(dist, 9.9999997473787516355514526367188e-05)), v_2540.f.sunDir.xyz);
    float3 fogC = v_2540.f.fogColor.xyz + ((v_2540.f.sunColor.xyz * pow(saturate0(param), 8.0)) * 0.1500000059604644775390625);
    return mix(color, fogC * alpha, float3(amount));
}

static inline __attribute__((always_inline))
float2 octEncode(thread float3& n)
{
    n /= float3((abs(n.x) + abs(n.y)) + abs(n.z));
    float2 _507;
    if (n.z >= 0.0)
    {
        _507 = n.xy;
    }
    else
    {
        _507 = (float2(1.0) - abs(n.yx)) * select(float2(-1.0), float2(1.0), n.xy >= float2(0.0));
    }
    float2 e = _507;
    return (e * 0.5) + float2(0.5);
}

fragment fs_masked_gb_out fs_masked_gb(fs_masked_gb_in in [[stage_in]], constant NxFrameBlock& v_2540 [[buffer(1)]], const device NxInstances& v_5745 [[buffer(2)]], const device NxMaterials& v_5768 [[buffer(3)]], const device NxProbes& v_7925 [[buffer(4)]], const device NxLights& v_6323 [[buffer(5)]], const device NxShadowViews& v_5307 [[buffer(6)]], texture2d<float> tBase [[texture(0)]], texture2d<float> tNormal [[texture(1)]], texture2d<float> tMetal [[texture(2)]], texture2d<float> tRough [[texture(3)]], texture2d<float> tAO [[texture(4)]], texture2d<float> tEmissive [[texture(5)]], texture2d<float> tDFG [[texture(6)]], depth2d<float> tAtlas [[texture(7)]], texturecube<float> tLocalProbe [[texture(8)]], texturecube<float> tSkyProbe [[texture(9)]], texture2d<float> tSSAO [[texture(10)]], texture2d<float> tPlanar [[texture(12)]], texture2d<float> tRefract [[texture(13)]], sampler smp [[sampler(0)]], sampler clampSmp [[sampler(1)]], sampler cmp [[sampler(2)]], float4 gl_FragCoord [[position]], bool gl_FrontFacing [[front_facing]])
{
    fs_masked_gb_out out = {};
    nxFadeDiscard(v_5745, in.vInstance, gl_FragCoord);
    bool param = gl_FrontFacing;
    Shaded s = shadeSurface(param, v_2540, tAtlas, cmp, v_5307, smp, v_5745, in.vInstance, v_5768, in.vUV, in.vUV1, tBase, clampSmp, in.vWorldPos, tNormal, tMetal, tRough, tAO, tEmissive, in.vNormal, in.vTangent, v_6323, tSSAO, gl_FragCoord, tDFG, in.vViewDepth, v_7925, tLocalProbe, tSkyProbe, tPlanar, tRefract);
    if (s.alpha < ((device float*)&v_5768.materials[((device uint*)&v_5745.inst[in.vInstance].meta)[0u]].aoClip)[1u])
    {
        discard_fragment();
    }
    float3 param_1 = s.diffuse + s.specular;
    float3 param_2 = in.vWorldPos;
    float param_3 = 1.0;
    out.outColor = float4(applyFog(param_1, param_2, param_3, v_2540), 1.0);
    float3 param_4 = s.N;
    float2 _8889 = octEncode(param_4);
    out.outGBuffer = float4(_8889, s.roughness, s.reflectivity);
    return out;
}

