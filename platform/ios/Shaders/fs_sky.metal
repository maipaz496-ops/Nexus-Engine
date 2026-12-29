// Made by tools/shaders/build_metal.py from shaders/glsl/sky.frag . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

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

struct fs_sky_out
{
    float4 outColor [[color(0)]];
};

struct fs_sky_in
{
    float2 vUV [[user(locn0)]];
};

static inline __attribute__((always_inline))
float3 viewRay(thread const float2& uv, constant NxFrameBlock& v_608)
{
    float4 w = v_608.f.invViewProj * float4((uv.x * 2.0) - 1.0, 1.0 - (uv.y * 2.0), 1.0, 1.0);
    return fast::normalize((w.xyz / float3(w.w)) - v_608.f.cameraPos.xyz);
}

static inline __attribute__((always_inline))
float3 equirect(thread const float3& d, texture2d<float> tSkyMap, sampler sSky)
{
    float u = (precise::atan2(d.x, -d.z) / 6.283185482025146484375) + 0.5;
    float v = acos(fast::clamp(d.y, -1.0, 1.0)) / 3.1415927410125732421875;
    return tSkyMap.sample(sSky, float2(u, v), level(0.0)).xyz;
}

static inline __attribute__((always_inline))
float saturate0(thread const float& x)
{
    return fast::clamp(x, 0.0, 1.0);
}

static inline __attribute__((always_inline))
float3 saturate0(thread const float3& x)
{
    return fast::clamp(x, float3(0.0), float3(1.0));
}

static inline __attribute__((always_inline))
float3 sunLayer(thread const float3& d, thread const float& t, thread const bool& withDisc, constant NxFrameBlock& v_608)
{
    float cosT = dot(d, v_608.f.sunDir.xyz);
    if (cosT <= 0.0)
    {
        return float3(0.0);
    }
    float R = 0.0046999999321997165679931640625 * fast::max(v_608.f.sunDir.w, 0.100000001490116119384765625);
    float x = length(cross(d, v_608.f.sunDir.xyz)) / R;
    float aa = fast::max(fwidth(x), 0.001000000047497451305389404296875);
    float wide = smoothstep(0.0, 0.449999988079071044921875, cosT);
    float cloud = v_608.f.cloudParams.x;
    float3 warm = float3(1.0, 0.800000011920928955078125, 0.579999983310699462890625);
    float3 sun = float3(0.0);
    float glow = (exp((-x) * 0.89999997615814208984375) * 0.550000011920928955078125) + (exp((-x) * 0.180000007152557373046875) * 0.1599999964237213134765625);
    float halo = (0.300000011920928955078125 / (1.0 + ((x * x) * 0.0350000001490116119384765625))) * wide;
    float param = x * 0.1500000059604644775390625;
    sun += ((mix(float3(1.0), warm, float3(saturate0(param))) * (glow + halo)) * (1.0 - (0.60000002384185791015625 * cloud)));
    if (withDisc)
    {
        float edge = 1.0 - smoothstep(1.0 - aa, 1.0 + aa, x);
        float param_1 = 1.0 - (x * x);
        float mu = sqrt(saturate0(param_1));
        float3 param_2 = float3(1.0) - (float3(0.4199999868869781494140625, 0.680000007152557373046875, 0.89999997615814208984375) * (1.0 - mu));
        float3 limb = saturate0(param_2);
        sun += (((limb * edge) * 60.0) * (1.0 - (0.949999988079071044921875 * cloud)));
    }
    float _1369;
    if (withDisc)
    {
        _1369 = smoothstep(-0.00150000001303851604461669921875, 0.00150000001303851604461669921875, t);
    }
    else
    {
        float param_3 = (t * 8.0) + 1.0;
        _1369 = saturate0(param_3);
    }
    float horizon = _1369;
    return (v_608.f.sunColor.xyz * sun) * horizon;
}

static inline __attribute__((always_inline))
float hash21(thread float2& p)
{
    p = fract(p * float2(123.339996337890625, 456.209991455078125));
    p += float2(dot(p, p + float2(45.31999969482421875)));
    return fract(p.x * p.y);
}

static inline __attribute__((always_inline))
float vnoise2(thread const float2& p)
{
    float2 i = floor(p);
    float2 fr = fract(p);
    fr = (fr * fr) * (float2(3.0) - (fr * 2.0));
    float2 param = i;
    float _176 = hash21(param);
    float2 param_1 = i + float2(1.0, 0.0);
    float _181 = hash21(param_1);
    float2 param_2 = i + float2(0.0, 1.0);
    float _189 = hash21(param_2);
    float2 param_3 = i + float2(1.0);
    float _194 = hash21(param_3);
    return mix(mix(_176, _181, fr.x), mix(_189, _194, fr.x), fr.y);
}

static inline __attribute__((always_inline))
float moonCraters(thread const float2& p, thread const float& scale, thread const float& seed)
{
    float2 g = p * scale;
    float2 c = floor(g);
    float o = 0.0;
    for (int y = -1; y <= 1; y++)
    {
        for (int x = -1; x <= 1; x++)
        {
            float2 k = c + float2(float(x), float(y));
            float2 param = k + float2(seed);
            float _287 = hash21(param);
            float h = _287;
            if (h < 0.449999988079071044921875)
            {
                continue;
            }
            float2 param_1 = (k + float2(seed)) + float2(4.69999980926513671875);
            float _305 = hash21(param_1);
            float rad = 0.1599999964237213134765625 + (0.2599999904632568359375 * _305);
            float2 param_2 = (k + float2(seed)) + float2(1.2999999523162841796875);
            float _323 = hash21(param_2);
            float2 param_3 = (k + float2(seed)) + float2(2.900000095367431640625);
            float _332 = hash21(param_3);
            float q = length(((g - k) - float2(0.25)) - (float2(_323, _332) * 0.5)) / rad;
            o += ((smoothstep(0.3499999940395355224609375, 0.0, abs(q - 1.0)) * 0.60000002384185791015625) - (smoothstep(1.0, 0.550000011920928955078125, q) * 0.5));
        }
    }
    return o;
}

static inline __attribute__((always_inline))
float3 moonLayer(thread const float3& d, thread float3& col, thread const float3& m, thread const float3& sunD, thread const float& intensity)
{
    float cm = dot(d, m);
    float3 rt = fast::normalize(cross(float3(0.0, 1.0, 0.0), m) + float3(9.9999997473787516355514526367188e-06, 0.0, 0.0));
    float3 up = cross(m, rt);
    float2 p = float2(dot(d, rt), dot(d, up)) / float2(0.02999999932944774627685546875);
    float r = length(p);
    float aa = fast::max(fwidth(r), 0.001000000047497451305389404296875);
    if (cm < 0.9700000286102294921875)
    {
        return col;
    }
    col += ((float3(0.550000011920928955078125, 0.64999997615814208984375, 0.85000002384185791015625) * intensity) * ((0.10999999940395355224609375 * exp((-fast::max(r - 1.0, 0.0)) * 1.60000002384185791015625)) + (0.0350000001490116119384765625 * exp((-fast::max(r - 1.0, 0.0)) * 0.449999988079071044921875))));
    float edge = 1.0 - smoothstep(1.0 - aa, 1.0 + (aa * 0.5), r);
    if (edge <= 0.0)
    {
        return col;
    }
    float z = sqrt(fast::max(0.0, 1.0 - fast::min(r * r, 1.0)));
    float2 s = p / float2(0.62000000476837158203125 + (0.37999999523162841796875 * z));
    float sea = 0.0;
    float a = 0.5;
    float2 q = (s * 1.7000000476837158203125) + float2(3.7000000476837158203125, 8.19999980926513671875);
    for (int i = 0; i < 4; i++)
    {
        float2 param = q;
        sea += (a * vnoise2(param));
        q = (q * 2.0699999332427978515625) + float2(11.30000019073486328125);
        a *= 0.5;
    }
    float2 param_1 = (s * 14.0) + float2(2.0);
    float albedo = mix(0.949999988079071044921875, 0.4000000059604644775390625, smoothstep(0.4000000059604644775390625, 0.60000002384185791015625, sea)) * (0.89999997615814208984375 + (0.20000000298023223876953125 * vnoise2(param_1)));
    float2 param_2 = s;
    float param_3 = 3.2000000476837158203125;
    float param_4 = 7.0;
    float2 param_5 = s;
    float param_6 = 7.5;
    float param_7 = 31.0;
    albedo += ((0.20000000298023223876953125 * moonCraters(param_2, param_3, param_4)) + (0.14000000059604644775390625 * moonCraters(param_5, param_6, param_7)));
    float3 L = float3(dot(sunD, rt), dot(sunD, up), -dot(sunD, m));
    L = fast::normalize(L + float3(0.0, 0.0, 0.85000002384185791015625));
    float lit = smoothstep(-0.0599999986588954925537109375, 0.300000011920928955078125, dot(float3(p, z), L));
    float param_8 = albedo;
    float3 surf = ((((float3(1.0, 0.9700000286102294921875, 0.89999997615814208984375) * saturate0(param_8)) * (0.7200000286102294921875 + (0.2800000011920928955078125 * z))) * (0.0199999995529651641845703125 + (0.980000019073486328125 * lit))) * intensity) * 0.7799999713897705078125;
    return mix(col, surf + col, float3(edge));
}

static inline __attribute__((always_inline))
float4 cloudTex(thread const float2& p, texture2d<float> tSkyMap, sampler sSky)
{
    return tSkyMap.sample(sSky, p, level(0.0));
}

static inline __attribute__((always_inline))
float3 cloudSlab(thread const float3& d, thread float3& col, thread const float& day, texture2d<float> tSkyMap, sampler sSky, constant NxFrameBlock& v_608, thread float4& gl_FragCoord)
{
    float cov = v_608.f.cloudParams.x;
    float dark = v_608.f.cloudParams.y;
    float tm = v_608.f.cloudParams.z;
    float inv = 1.0 / (d.y + 0.14000000059604644775390625);
    float2 p = d.xz * inv;
    float2 w = float2(tm * 0.0010999999940395355224609375, tm * 0.0004499999922700226306915283203125);
    float low = smoothstep(0.014999999664723873138427734375, 0.1599999964237213134765625, d.y);
    float3 _647;
    if (v_608.f.sunDir.y > (-0.0599999986588954925537109375))
    {
        _647 = v_608.f.sunDir.xyz;
    }
    else
    {
        _647 = fast::normalize(v_608.f.moonDir.xyz);
    }
    float3 Ld = _647;
    float3 _665;
    if (v_608.f.sunDir.y > (-0.0599999986588954925537109375))
    {
        _665 = v_608.f.sunColor.xyz * 0.3400000035762786865234375;
    }
    else
    {
        _665 = (float3(0.300000011920928955078125, 0.36000001430511474609375, 0.519999980926513671875) * v_608.f.moonDir.w) * 0.300000011920928955078125;
    }
    float3 beam = _665;
    float param = dot(d, Ld);
    float mu = saturate0(param);
    float seam = mu * mu;
    seam *= seam;
    seam *= seam;
    float s4 = seam * seam;
    s4 *= s4;
    float3 up = v_608.f.skyZenith.xyz;
    float3 side = v_608.f.skyHorizon.xyz;
    float ci = tSkyMap.sample(sSky, (((p * float2(0.054999999701976776123046875, 0.07500000298023223876953125)) + (w * 0.60000002384185791015625)) + float2(0.300000011920928955078125)), level(1.0)).z;
    ci = (smoothstep(0.5, 1.0, ci) * 0.0500000007450580596923828125) * low;
    col = mix(col, (side * 0.85000002384185791015625) + (beam * (0.75 + (1.60000002384185791015625 * seam))), float3(ci));
    float th = 1.019999980926513671875 - (cov * 1.019999980926513671875);
    float T = 1.0;
    float3 sum = float3(0.0);
    float2 toSun = Ld.xz * (0.02999999932944774627685546875 / (0.25 + abs(Ld.y)));
    float jit = 0.5 + (0.0900000035762786865234375 * (fract(52.98291778564453125 * fract(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375, 0.005837149918079376220703125)))) - 0.5));
    float3 glow = (v_608.f.fogColor.xyz * (1.0 - day)) * 1.35000002384185791015625;
    for (int i = 0; i < 6; i++)
    {
        float h = (float(i) + jit) / 6.0;
        float2 q = ((p * (1.0 + (0.1599999964237213134765625 * h))) * 0.104999996721744537353515625) + w;
        float2 param_1 = q;
        float4 a = cloudTex(param_1, tSkyMap, sSky);
        float shape = ((a.x - th) - ((0.3400000035762786865234375 * h) * h)) - (0.0500000007450580596923828125 * (1.0 - h));
        if (shape < (-0.100000001490116119384765625))
        {
            continue;
        }
        float2 param_2 = (q * 3.7000000476837158203125) + (w * 1.2999999523162841796875);
        float e = cloudTex(param_2, tSkyMap, sSky).y;
        float param_3 = (shape - (((1.0 - e) * 0.12999999523162841796875) * (0.4000000059604644775390625 + h))) * 4.19999980926513671875;
        float r = saturate0(param_3);
        if (r <= 0.0)
        {
            continue;
        }
        float2 param_4 = q + toSun;
        float b = (cloudTex(param_4, tSkyMap, sSky).x - th) - ((0.3400000035762786865234375 * (h + 0.3499999940395355224609375)) * (h + 0.3499999940395355224609375));
        float lit = exp((-fast::max(b, 0.0)) * mix(5.5, 9.0, dark));
        lit = mix(lit, 1.0, 0.100000001490116119384765625) * (0.449999988079071044921875 + (0.550000011920928955078125 * h));
        float3 c = (((beam * lit) * ((1.0 + (1.5 * seam)) + ((5.0 * s4) * (1.0 - r)))) + ((mix(side * 0.4199999868869781494140625, (up * 0.75) + (side * 0.25), float3(h)) * (0.62000000476837158203125 + (0.37999999523162841796875 * h))) * (1.0 - (0.62000000476837158203125 * dark)))) + (glow * (1.0 - h));
        float o = 1.0 - exp((-r) * 1.5);
        sum += ((c * o) * T);
        T *= (1.0 - o);
        if (T < 0.02999999932944774627685546875)
        {
            break;
        }
    }
    return mix(col, (col * T) + sum, float3(low));
}

static inline __attribute__((always_inline))
float cloudDensity(thread float2& p, thread const float& coverage)
{
    float n = 0.0;
    float a = 0.5;
    for (int i = 0; i < 4; i++)
    {
        float2 param = p;
        n += (a * vnoise2(param));
        p = (p * 2.0299999713897705078125) + float2(17.0);
        a *= 0.5;
    }
    float thr = 1.0 - coverage;
    return smoothstep(thr - 0.07999999821186065673828125, thr + 0.2199999988079071044921875, n);
}

static inline __attribute__((always_inline))
float3 skyLayers(thread const float3& d, thread float3& col, thread const bool& withSun, texture2d<float> tSkyMap, sampler sSky, constant NxFrameBlock& v_608, thread float4& gl_FragCoord)
{
    float param = (v_608.f.sunDir.y * 4.0) + 0.300000011920928955078125;
    float day = saturate0(param);
    bool _997;
    if (withSun)
    {
        _997 = d.y > 0.0;
    }
    else
    {
        _997 = withSun;
    }
    if (_997)
    {
        float night = (1.0 - day) * v_608.f.cloudParams.w;
        if (night > 0.0)
        {
            float3 q = d * 260.0;
            float3 cell = floor(q);
            float2 param_1 = cell.xy + float2(cell.z * 7.0);
            float _1026 = hash21(param_1);
            float h = _1026;
            if (h > 0.995500028133392333984375)
            {
                float2 param_2 = cell.yz + float2(3.099999904632568359375);
                float _1039 = hash21(param_2);
                float2 param_3 = cell.zx + float2(5.69999980926513671875);
                float _1046 = hash21(param_3);
                float2 param_4 = cell.xy + float2(9.30000019073486328125);
                float _1053 = hash21(param_4);
                float3 jit = (float3(_1039, _1046, _1053) * 0.5) + float3(0.25);
                float r = length(q - (cell + jit));
                float2 param_5 = cell.xz + float2(1.7000000476837158203125);
                float _1071 = hash21(param_5);
                float rad = 0.100000001490116119384765625 + (0.1599999964237213134765625 * _1071);
                float tw = 0.75 + (0.25 * sin((v_608.f.cloudParams.z * (1.5 + (3.0 * h))) + (h * 200.0)));
                float2 param_6 = cell.yz;
                float _1098 = hash21(param_6);
                float param_7 = d.y * 4.0;
                col += float3((((smoothstep(rad, 0.0, r) * night) * tw) * (0.5 + (0.5 * _1098))) * saturate0(param_7));
            }
        }
        if (v_608.f.moonDir.w > 0.0)
        {
            float3 param_8 = d;
            float3 param_9 = col;
            float3 param_10 = fast::normalize(v_608.f.moonDir.xyz);
            float3 param_11 = v_608.f.sunDir.xyz;
            float param_12 = v_608.f.moonDir.w;
            float3 _1132 = moonLayer(param_8, param_9, param_10, param_11, param_12);
            col = mix(_1132, col, float3(0.89999997615814208984375 * v_608.f.cloudParams.x));
        }
    }
    float cov = v_608.f.cloudParams.x;
    if (v_608.f.skyHorizon.w > 0.100000001490116119384765625)
    {
        if (d.y > 0.014999999664723873138427734375)
        {
            float3 param_13 = d;
            float3 param_14 = col;
            float param_15 = day;
            float3 _1158 = cloudSlab(param_13, param_14, param_15, tSkyMap, sSky, v_608, gl_FragCoord);
            col = _1158;
        }
    }
    else
    {
        bool _1162 = cov > 0.00999999977648258209228515625;
        bool _1168;
        if (_1162)
        {
            _1168 = d.y > 0.0199999995529651641845703125;
        }
        else
        {
            _1168 = _1162;
        }
        if (_1168)
        {
            float2 uv = ((d.xz / float2(d.y + 0.20000000298023223876953125)) * 1.60000002384185791015625) + float2(v_608.f.cloudParams.z * 0.0199999995529651641845703125, v_608.f.cloudParams.z * 0.008000000379979610443115234375);
            float2 param_16 = uv;
            float param_17 = cov;
            float _1194 = cloudDensity(param_16, param_17);
            float param_18 = d.y * 5.0;
            float c = _1194 * saturate0(param_18);
            float param_19 = v_608.f.sunDir.y + 0.20000000298023223876953125;
            float param_20 = 0.3499999940395355224609375 + (0.64999997615814208984375 * saturate0(param_19));
            float lit = saturate0(param_20) * (1.0 - (0.699999988079071044921875 * v_608.f.cloudParams.y));
            float3 cc = (((v_608.f.skyZenith.xyz * 0.800000011920928955078125) + (v_608.f.sunColor.xyz * 0.1500000059604644775390625)) * lit) + (v_608.f.skyHorizon.xyz * 0.20000000298023223876953125);
            col = mix(col, cc, float3(c * (0.550000011920928955078125 + (0.4000000059604644775390625 * cov))));
        }
    }
    return col;
}

static inline __attribute__((always_inline))
float3 skyRadiance(thread const float3& d, thread const bool& withSun, texture2d<float> tSkyMap, sampler sSky, constant NxFrameBlock& v_608, thread float4& gl_FragCoord)
{
    float3 col;
    if (v_608.f.skyHorizon.w > 0.5)
    {
        float3 param = d;
        col = equirect(param, tSkyMap, sSky) * v_608.f.sunColor.w;
    }
    else
    {
        float t = d.y;
        float3 _1411;
        if (t >= 0.0)
        {
            float param_1 = t;
            _1411 = mix(v_608.f.skyHorizon.xyz, v_608.f.skyZenith.xyz, float3(pow(saturate0(param_1), 0.449999988079071044921875)));
        }
        else
        {
            float param_2 = (-t) * 4.0;
            _1411 = mix(v_608.f.skyHorizon.xyz, v_608.f.groundColor.xyz, float3(saturate0(param_2)));
        }
        col = _1411;
        float cosT = dot(d, v_608.f.sunDir.xyz);
        float mb = fast::max(9.9999997473787516355514526367188e-05, 1.577600002288818359375 - (1.519999980926513671875 * cosT));
        float mie = 0.422399997711181640625 / ((12.56637096405029296875 * mb) * sqrt(mb));
        float param_3 = (t * 8.0) + 1.0;
        col += (((v_608.f.sunColor.xyz * mie) * 0.02500000037252902984619140625) * saturate0(param_3));
        float3 param_4 = d;
        float param_5 = t;
        bool param_6 = withSun;
        col += sunLayer(param_4, param_5, param_6, v_608);
        float3 param_7 = d;
        float3 param_8 = col;
        bool param_9 = withSun;
        float3 _1495 = skyLayers(param_7, param_8, param_9, tSkyMap, sSky, v_608, gl_FragCoord);
        col = _1495;
    }
    return col;
}

fragment fs_sky_out fs_sky(fs_sky_in in [[stage_in]], constant NxFrameBlock& v_608 [[buffer(1)]], texture2d<float> tSkyMap [[texture(11)]], sampler sSky [[sampler(0)]], float4 gl_FragCoord [[position]])
{
    fs_sky_out out = {};
    float2 param = in.vUV;
    float3 d = viewRay(param, v_608);
    float3 param_1 = d;
    bool param_2 = true;
    float3 col = skyRadiance(param_1, param_2, tSkyMap, sSky, v_608, gl_FragCoord);
    if (v_608.f.fogColor.w > 0.0)
    {
        float param_3 = abs(d.y) * 4.0;
        col = mix(col, v_608.f.fogColor.xyz, float3(v_608.f.fogParams.w * pow(1.0 - saturate0(param_3), 4.0)));
    }
    out.outColor = float4(col, 1.0);
    return out;
}

