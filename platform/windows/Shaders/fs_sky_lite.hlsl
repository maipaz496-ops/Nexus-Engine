// Made by tools/shaders/build_hlsl.py from shaders/glsl/sky.frag NX_LITE. Do not edit.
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

cbuffer NxFrameBlock : register(b1, space1)
{
    FrameUniforms _597_f : packoffset(c0);
};

Texture2D<float4> tSkyMap : register(t11, space2);
SamplerState sSky : register(s0, space3);

static float4 gl_FragCoord;
static float2 vUV;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
    float4 gl_FragCoord : SV_Position;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

float3 viewRay(float2 uv)
{
    float4 w = mul(float4((uv.x * 2.0f) - 1.0f, 1.0f - (uv.y * 2.0f), 1.0f, 1.0f), _597_f.invViewProj);
    return normalize((w.xyz / w.w.xxx) - _597_f.cameraPos.xyz);
}

float3 equirect(float3 d)
{
    float u = (atan2(d.x, -d.z) / 6.283185482025146484375f) + 0.5f;
    float v = acos(clamp(d.y, -1.0f, 1.0f)) / 3.1415927410125732421875f;
    return tSkyMap.SampleLevel(sSky, float2(u, v), 0.0f).xyz;
}

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

float3 saturate(float3 x)
{
    return clamp(x, 0.0f.xxx, 1.0f.xxx);
}

float3 sunLayer(float3 d, float t, bool withDisc)
{
    float cosT = dot(d, _597_f.sunDir.xyz);
    if (cosT <= 0.0f)
    {
        return 0.0f.xxx;
    }
    float R = 0.0046999999321997165679931640625f * max(_597_f.sunDir.w, 0.100000001490116119384765625f);
    float x = length(cross(d, _597_f.sunDir.xyz)) / R;
    float aa = max(fwidth(x), 0.001000000047497451305389404296875f);
    float wide = smoothstep(0.0f, 0.449999988079071044921875f, cosT);
    float cloud = _597_f.cloudParams.x;
    float3 warm = float3(1.0f, 0.800000011920928955078125f, 0.579999983310699462890625f);
    if (x > 30.0f)
    {
        return (_597_f.sunColor.xyz * warm) * ((((wide * 0.300000011920928955078125f) / (1.0f + ((x * x) * 0.0350000001490116119384765625f))) * (1.0f - (0.60000002384185791015625f * cloud))) * smoothstep(-0.00150000001303851604461669921875f, 0.00150000001303851604461669921875f, t));
    }
    float3 sun = 0.0f.xxx;
    float glow = (exp((-x) * 0.89999997615814208984375f) * 0.550000011920928955078125f) + (exp((-x) * 0.180000007152557373046875f) * 0.1599999964237213134765625f);
    float halo = (0.300000011920928955078125f / (1.0f + ((x * x) * 0.0350000001490116119384765625f))) * wide;
    float param = x * 0.1500000059604644775390625f;
    sun += ((lerp(1.0f.xxx, warm, saturate(param).xxx) * (glow + halo)) * (1.0f - (0.60000002384185791015625f * cloud)));
    if (withDisc)
    {
        float edge = 1.0f - smoothstep(1.0f - aa, 1.0f + aa, x);
        float param_1 = 1.0f - (x * x);
        float mu = sqrt(saturate(param_1));
        float3 param_2 = 1.0f.xxx - (float3(0.4199999868869781494140625f, 0.680000007152557373046875f, 0.89999997615814208984375f) * (1.0f - mu));
        float3 limb = saturate(param_2);
        sun += (((limb * edge) * 60.0f) * (1.0f - (0.949999988079071044921875f * cloud)));
    }
    float _1388;
    if (withDisc)
    {
        _1388 = smoothstep(-0.00150000001303851604461669921875f, 0.00150000001303851604461669921875f, t);
    }
    else
    {
        float param_3 = (t * 8.0f) + 1.0f;
        _1388 = saturate(param_3);
    }
    float horizon = _1388;
    return (_597_f.sunColor.xyz * sun) * horizon;
}

float hash21(inout float2 p)
{
    p = frac(p * float2(123.339996337890625f, 456.209991455078125f));
    p += dot(p, p + 45.31999969482421875f.xx).xx;
    return frac(p.x * p.y);
}

float vnoise2(float2 p)
{
    float2 i = floor(p);
    float2 fr = frac(p);
    fr = (fr * fr) * (3.0f.xx - (fr * 2.0f));
    float2 param = i;
    float _176 = hash21(param);
    float2 param_1 = i + float2(1.0f, 0.0f);
    float _181 = hash21(param_1);
    float2 param_2 = i + float2(0.0f, 1.0f);
    float _189 = hash21(param_2);
    float2 param_3 = i + 1.0f.xx;
    float _194 = hash21(param_3);
    return lerp(lerp(_176, _181, fr.x), lerp(_189, _194, fr.x), fr.y);
}

float moonCraters(float2 p, float scale, float seed)
{
    float2 g = p * scale;
    float2 c = floor(g);
    float o = 0.0f;
    for (int y = -1; y <= 1; y++)
    {
        for (int x = -1; x <= 1; x++)
        {
            float2 k = c + float2(float(x), float(y));
            float2 param = k + seed.xx;
            float _275 = hash21(param);
            float h = _275;
            if (h < 0.449999988079071044921875f)
            {
                continue;
            }
            float2 param_1 = (k + seed.xx) + 4.69999980926513671875f.xx;
            float _293 = hash21(param_1);
            float rad = 0.1599999964237213134765625f + (0.2599999904632568359375f * _293);
            float2 param_2 = (k + seed.xx) + 1.2999999523162841796875f.xx;
            float _311 = hash21(param_2);
            float2 param_3 = (k + seed.xx) + 2.900000095367431640625f.xx;
            float _320 = hash21(param_3);
            float q = length(((g - k) - 0.25f.xx) - (float2(_311, _320) * 0.5f)) / rad;
            o += ((smoothstep(0.3499999940395355224609375f, 0.0f, abs(q - 1.0f)) * 0.60000002384185791015625f) - (smoothstep(1.0f, 0.550000011920928955078125f, q) * 0.5f));
        }
    }
    return o;
}

float3 moonLayer(float3 d, inout float3 col, float3 m, float3 sunD, float intensity)
{
    float cm = dot(d, m);
    float3 rt = normalize(cross(float3(0.0f, 1.0f, 0.0f), m) + float3(9.9999997473787516355514526367188e-06f, 0.0f, 0.0f));
    float3 up = cross(m, rt);
    float2 p = float2(dot(d, rt), dot(d, up)) / 0.02999999932944774627685546875f.xx;
    float r = length(p);
    float aa = max(fwidth(r), 0.001000000047497451305389404296875f);
    if (cm < 0.9700000286102294921875f)
    {
        return col;
    }
    col += ((float3(0.550000011920928955078125f, 0.64999997615814208984375f, 0.85000002384185791015625f) * intensity) * ((0.10999999940395355224609375f * exp((-max(r - 1.0f, 0.0f)) * 1.60000002384185791015625f)) + (0.0350000001490116119384765625f * exp((-max(r - 1.0f, 0.0f)) * 0.449999988079071044921875f))));
    float edge = 1.0f - smoothstep(1.0f - aa, 1.0f + (aa * 0.5f), r);
    if (edge <= 0.0f)
    {
        return col;
    }
    float z = sqrt(max(0.0f, 1.0f - min(r * r, 1.0f)));
    float2 s = p / (0.62000000476837158203125f + (0.37999999523162841796875f * z)).xx;
    float sea = 0.0f;
    float a = 0.5f;
    float2 q = (s * 1.7000000476837158203125f) + float2(3.7000000476837158203125f, 8.19999980926513671875f);
    for (int i = 0; i < 4; i++)
    {
        float2 param = q;
        sea += (a * vnoise2(param));
        q = (q * 2.0699999332427978515625f) + 11.30000019073486328125f.xx;
        a *= 0.5f;
    }
    float2 param_1 = (s * 14.0f) + 2.0f.xx;
    float albedo = lerp(0.949999988079071044921875f, 0.4000000059604644775390625f, smoothstep(0.4000000059604644775390625f, 0.60000002384185791015625f, sea)) * (0.89999997615814208984375f + (0.20000000298023223876953125f * vnoise2(param_1)));
    float2 param_2 = s;
    float param_3 = 3.2000000476837158203125f;
    float param_4 = 7.0f;
    float2 param_5 = s;
    float param_6 = 7.5f;
    float param_7 = 31.0f;
    albedo += ((0.20000000298023223876953125f * moonCraters(param_2, param_3, param_4)) + (0.14000000059604644775390625f * moonCraters(param_5, param_6, param_7)));
    float3 L = float3(dot(sunD, rt), dot(sunD, up), -dot(sunD, m));
    L = normalize(L + float3(0.0f, 0.0f, 0.85000002384185791015625f));
    float lit = smoothstep(-0.0599999986588954925537109375f, 0.300000011920928955078125f, dot(float3(p, z), L));
    float param_8 = albedo;
    float3 surf = ((((float3(1.0f, 0.9700000286102294921875f, 0.89999997615814208984375f) * saturate(param_8)) * (0.7200000286102294921875f + (0.2800000011920928955078125f * z))) * (0.0199999995529651641845703125f + (0.980000019073486328125f * lit))) * intensity) * 0.7799999713897705078125f;
    return lerp(col, surf + col, edge.xxx);
}

float4 cloudTex(float2 p)
{
    return tSkyMap.SampleLevel(sSky, p, 0.0f);
}

float3 cloudSlab(float3 d, inout float3 col, float day)
{
    float cov = _597_f.cloudParams.x;
    float dark = _597_f.cloudParams.y;
    float tm = _597_f.cloudParams.z;
    float inv = 1.0f / (d.y + 0.14000000059604644775390625f);
    float2 p = d.xz * inv;
    float2 w = float2(tm * 0.0010999999940395355224609375f, tm * 0.0004499999922700226306915283203125f);
    float low = smoothstep(0.014999999664723873138427734375f, 0.1599999964237213134765625f, d.y);
    float3 _636;
    if (_597_f.sunDir.y > (-0.0599999986588954925537109375f))
    {
        _636 = _597_f.sunDir.xyz;
    }
    else
    {
        _636 = normalize(_597_f.moonDir.xyz);
    }
    float3 Ld = _636;
    float3 _654;
    if (_597_f.sunDir.y > (-0.0599999986588954925537109375f))
    {
        _654 = _597_f.sunColor.xyz * 0.3400000035762786865234375f;
    }
    else
    {
        _654 = (float3(0.300000011920928955078125f, 0.36000001430511474609375f, 0.519999980926513671875f) * _597_f.moonDir.w) * 0.300000011920928955078125f;
    }
    float3 beam = _654;
    float param = dot(d, Ld);
    float mu = saturate(param);
    float seam = mu * mu;
    seam *= seam;
    seam *= seam;
    float s4 = seam * seam;
    s4 *= s4;
    float3 up = _597_f.skyZenith.xyz;
    float3 side = _597_f.skyHorizon.xyz;
    float ci = tSkyMap.SampleLevel(sSky, ((p * float2(0.054999999701976776123046875f, 0.07500000298023223876953125f)) + (w * 0.60000002384185791015625f)) + 0.300000011920928955078125f.xx, 1.0f).z;
    ci = (smoothstep(0.5f, 1.0f, ci) * 0.0500000007450580596923828125f) * low;
    col = lerp(col, (side * 0.85000002384185791015625f) + (beam * (0.75f + (1.60000002384185791015625f * seam))), ci.xxx);
    float th = 1.019999980926513671875f - (cov * 1.019999980926513671875f);
    float T = 1.0f;
    float3 sum = 0.0f.xxx;
    float2 toSun = Ld.xz * (0.02999999932944774627685546875f / (0.25f + abs(Ld.y)));
    float jit = 0.5f + (0.0900000035762786865234375f * (frac(52.98291778564453125f * frac(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f)))) - 0.5f));
    float3 glow = (_597_f.fogColor.xyz * (1.0f - day)) * 1.35000002384185791015625f;
    for (int i = 0; i < 24; i++)
    {
        float h = (float(i) + jit) / 24.0f;
        float2 q = ((p * (1.0f + (0.1599999964237213134765625f * h))) * 0.104999996721744537353515625f) + w;
        float2 param_1 = q;
        float4 a = cloudTex(param_1);
        float shape = ((a.x - th) - ((0.3400000035762786865234375f * h) * h)) - (0.0500000007450580596923828125f * (1.0f - h));
        if (shape < (-0.100000001490116119384765625f))
        {
            continue;
        }
        float2 param_2 = (q * 3.7000000476837158203125f) + (w * 1.2999999523162841796875f);
        float e = cloudTex(param_2).y;
        float param_3 = (shape - (((1.0f - e) * 0.12999999523162841796875f) * (0.4000000059604644775390625f + h))) * 4.19999980926513671875f;
        float r = saturate(param_3);
        if (r <= 0.0f)
        {
            continue;
        }
        float2 param_4 = q + toSun;
        float b = (cloudTex(param_4).x - th) - ((0.3400000035762786865234375f * (h + 0.3499999940395355224609375f)) * (h + 0.3499999940395355224609375f));
        float lit = exp((-max(b, 0.0f)) * lerp(5.5f, 9.0f, dark));
        lit = lerp(lit, 1.0f, 0.100000001490116119384765625f) * (0.449999988079071044921875f + (0.550000011920928955078125f * h));
        float3 c = (((beam * lit) * ((1.0f + (1.5f * seam)) + ((5.0f * s4) * (1.0f - r)))) + ((lerp(side * 0.4199999868869781494140625f, (up * 0.75f) + (side * 0.25f), h.xxx) * (0.62000000476837158203125f + (0.37999999523162841796875f * h))) * (1.0f - (0.62000000476837158203125f * dark)))) + (glow * (1.0f - h));
        float o = 1.0f - exp((-r) * 0.375f);
        sum += ((c * o) * T);
        T *= (1.0f - o);
        if (T < 0.02999999932944774627685546875f)
        {
            break;
        }
    }
    return lerp(col, (col * T) + sum, low.xxx);
}

float cloudDensity(float2 p, float coverage)
{
    float2 param = p;
    float2 param_1 = (p * 2.0299999713897705078125f) + 17.0f.xx;
    float m = (0.62000000476837158203125f * vnoise2(param)) + (0.31749999523162841796875f * vnoise2(param_1));
    float th = 1.0f - coverage;
    return smoothstep(th - 0.07999999821186065673828125f, th + 0.2199999988079071044921875f, m);
}

float3 skyLayers(float3 d, inout float3 col, bool withSun)
{
    float param = (_597_f.sunDir.y * 4.0f) + 0.300000011920928955078125f;
    float day = saturate(param);
    bool _987;
    if (withSun)
    {
        _987 = d.y > 0.0f;
    }
    else
    {
        _987 = withSun;
    }
    if (_987)
    {
        float night = (1.0f - day) * _597_f.cloudParams.w;
        if (night > 0.0f)
        {
            float3 q = d * 260.0f;
            float3 cell = floor(q);
            float2 param_1 = cell.xy + (cell.z * 7.0f).xx;
            float _1016 = hash21(param_1);
            float h = _1016;
            if (h > 0.995500028133392333984375f)
            {
                float2 param_2 = cell.yz + 3.099999904632568359375f.xx;
                float _1029 = hash21(param_2);
                float2 param_3 = cell.zx + 5.69999980926513671875f.xx;
                float _1036 = hash21(param_3);
                float2 param_4 = cell.xy + 9.30000019073486328125f.xx;
                float _1043 = hash21(param_4);
                float3 jit = (float3(_1029, _1036, _1043) * 0.5f) + 0.25f.xxx;
                float r = length(q - (cell + jit));
                float2 param_5 = cell.xz + 1.7000000476837158203125f.xx;
                float _1061 = hash21(param_5);
                float rad = 0.100000001490116119384765625f + (0.1599999964237213134765625f * _1061);
                float tw = 0.75f + (0.25f * sin((_597_f.cloudParams.z * (1.5f + (3.0f * h))) + (h * 200.0f)));
                float2 param_6 = cell.yz;
                float _1088 = hash21(param_6);
                float param_7 = d.y * 4.0f;
                col += ((((smoothstep(rad, 0.0f, r) * night) * tw) * (0.5f + (0.5f * _1088))) * saturate(param_7)).xxx;
            }
        }
        if (_597_f.moonDir.w > 0.0f)
        {
            float3 param_8 = d;
            float3 param_9 = col;
            float3 param_10 = normalize(_597_f.moonDir.xyz);
            float3 param_11 = _597_f.sunDir.xyz;
            float param_12 = _597_f.moonDir.w;
            float3 _1122 = moonLayer(param_8, param_9, param_10, param_11, param_12);
            col = lerp(_1122, col, (0.89999997615814208984375f * _597_f.cloudParams.x).xxx);
        }
    }
    float cov = _597_f.cloudParams.x;
    if (_597_f.skyHorizon.w > 0.100000001490116119384765625f)
    {
        if (d.y > 0.014999999664723873138427734375f)
        {
            float3 param_13 = d;
            float3 param_14 = col;
            float param_15 = day;
            float3 _1148 = cloudSlab(param_13, param_14, param_15);
            col = _1148;
        }
    }
    else
    {
        bool _1152 = cov > 0.00999999977648258209228515625f;
        bool _1158;
        if (_1152)
        {
            _1158 = d.y > 0.0199999995529651641845703125f;
        }
        else
        {
            _1158 = _1152;
        }
        if (_1158)
        {
            float2 uv = ((d.xz / (d.y + 0.20000000298023223876953125f).xx) * 1.60000002384185791015625f) + float2(_597_f.cloudParams.z * 0.0199999995529651641845703125f, _597_f.cloudParams.z * 0.008000000379979610443115234375f);
            float2 param_16 = uv;
            float param_17 = cov;
            float param_18 = d.y * 5.0f;
            float c = cloudDensity(param_16, param_17) * saturate(param_18);
            float param_19 = _597_f.sunDir.y + 0.20000000298023223876953125f;
            float param_20 = 0.3499999940395355224609375f + (0.64999997615814208984375f * saturate(param_19));
            float lit = saturate(param_20) * (1.0f - (0.699999988079071044921875f * _597_f.cloudParams.y));
            float3 cc = (((_597_f.skyZenith.xyz * 0.800000011920928955078125f) + (_597_f.sunColor.xyz * 0.1500000059604644775390625f)) * lit) + (_597_f.skyHorizon.xyz * 0.20000000298023223876953125f);
            col = lerp(col, cc, (c * (0.550000011920928955078125f + (0.4000000059604644775390625f * cov))).xxx);
        }
    }
    return col;
}

float3 skyRadiance(float3 d, bool withSun)
{
    float3 col;
    if (_597_f.skyHorizon.w > 0.5f)
    {
        float3 param = d;
        col = equirect(param) * _597_f.sunColor.w;
    }
    else
    {
        float t = d.y;
        float3 _1428;
        if (t >= 0.0f)
        {
            float param_1 = t;
            _1428 = lerp(_597_f.skyHorizon.xyz, _597_f.skyZenith.xyz, pow(saturate(param_1), 0.449999988079071044921875f).xxx);
        }
        else
        {
            float param_2 = (-t) * 4.0f;
            _1428 = lerp(_597_f.skyHorizon.xyz, _597_f.groundColor.xyz, saturate(param_2).xxx);
        }
        col = _1428;
        float cosT = dot(d, _597_f.sunDir.xyz);
        float mb = max(9.9999997473787516355514526367188e-05f, 1.577600002288818359375f - (1.519999980926513671875f * cosT));
        float mie = 0.422399997711181640625f / ((12.56637096405029296875f * mb) * sqrt(mb));
        float param_3 = (t * 8.0f) + 1.0f;
        col += (((_597_f.sunColor.xyz * mie) * 0.02500000037252902984619140625f) * saturate(param_3));
        float3 param_4 = d;
        float param_5 = t;
        bool param_6 = withSun;
        col += sunLayer(param_4, param_5, param_6);
        float3 param_7 = d;
        float3 param_8 = col;
        bool param_9 = withSun;
        float3 _1512 = skyLayers(param_7, param_8, param_9);
        col = _1512;
    }
    return col;
}

void frag_main()
{
    float2 param = vUV;
    float3 d = viewRay(param);
    float3 param_1 = d;
    bool param_2 = true;
    float3 col = skyRadiance(param_1, param_2);
    if (_597_f.fogColor.w > 0.0f)
    {
        float param_3 = abs(d.y) * 4.0f;
        col = lerp(col, _597_f.fogColor.xyz, (_597_f.fogParams.w * pow(1.0f - saturate(param_3), 4.0f)).xxx);
    }
    outColor = float4(col, 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_FragCoord = stage_input.gl_FragCoord;
    gl_FragCoord.w = 1.0 / gl_FragCoord.w;
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
