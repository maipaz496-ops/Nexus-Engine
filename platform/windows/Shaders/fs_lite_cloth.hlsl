// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_CHAR NX_CLOTH. Do not edit.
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
    FrameUniforms _84_f : packoffset(c0);
};

ByteAddressBuffer _212 : register(t5, space1);
ByteAddressBuffer _329 : register(t6, space1);
ByteAddressBuffer _911 : register(t2, space1);
ByteAddressBuffer _923 : register(t3, space1);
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

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

float sunFar(float3 N)
{
    if (_84_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_84_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _84_f.aoParams.z) + 0.5f.xx;
    float2 _125 = abs(uv - 0.5f.xx);
    if (any(bool2(_125.x > 0.499000012874603271484375f.xx.x, _125.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _161 = m;
    float3 _163 = _161.xyz * 40.0f;
    m.x = _163.x;
    m.y = _163.y;
    m.z = _163.z;
    float _202 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _202;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_212.Load(li * 80 + 44)));
    uint count = uint(asfloat(_212.Load(li * 80 + 72)));
    float _228;
    if (li == 0u)
    {
        float3 param = N;
        _228 = sunFar(param);
    }
    else
    {
        _228 = 1.0f;
    }
    float wide = _228;
    bool _240 = (first < 0) || (count == 0u);
    bool _249;
    if (!_240)
    {
        _249 = _84_f.counts.z == 0u;
    }
    else
    {
        _249 = _240;
    }
    if (_249)
    {
        return wide;
    }
    float param_1 = (_84_f.shadowParams.w - vViewDepth) / (_84_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _292 = count > 1u;
    bool _300;
    if (_292)
    {
        _300 = zd > _84_f.cascadeSplits.x;
    }
    else
    {
        _300 = _292;
    }
    if (_300)
    {
        vi++;
    }
    bool _307 = count > 2u;
    bool _314;
    if (_307)
    {
        _314 = zd > _84_f.cascadeSplits.y;
    }
    else
    {
        _314 = _307;
    }
    if (_314)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_212.Load(li * 80 + 64)) * asfloat(_329.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _341 = asfloat(uint4x4(_329.Load4(vi * 96 + 0), _329.Load4(vi * 96 + 16), _329.Load4(vi * 96 + 32), _329.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _341);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _359 = abs(uv - 0.5f.xx);
    bool _362 = any(bool2(_359.x > 0.5f.xx.x, _359.y > 0.5f.xx.y));
    bool _369;
    if (!_362)
    {
        _369 = c.z > 1.0f;
    }
    else
    {
        _369 = _362;
    }
    if (_369)
    {
        return wide;
    }
    float4 r = asfloat(_329.Load4(vi * 96 + 64));
    float t = _84_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_84_f.aoParams.y > 0.75f)
    {
        float3 _426 = float3(uv, c.z);
        float _437 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _426.xy, _426.z), fade * asfloat(_212.Load(li * 80 + 60))));
        return _437;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_329.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_329.Load(vi * 96 + 8)), asfloat(_329.Load(vi * 96 + 24)), asfloat(_329.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _680 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _680.xy, _680.z);
    }
    float _697 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_212.Load(li * 80 + 60))));
    return _697;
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
    float3 s = lerp(_84_f.skyHorizon.xyz, _84_f.skyZenith.xyz, saturate(param).xxx) * _84_f.skyZenith.w;
    float param_1 = dot(R, _84_f.sunDir.xyz);
    float g = saturate(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (_84_f.sunColor.xyz * ((0.100000001490116119384765625f * g) + (0.449999988079071044921875f * pow(g, 24.0f))));
    return lerp(s * 0.2199999988079071044921875f, s, smoothstep(h - 0.0500000007450580596923828125f, h + 0.0500000007450580596923828125f, R.y).xxx);
}

float3 skyAt(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    float3 _808 = lerp(_84_f.groundColor.xyz, lerp(_84_f.skyHorizon.xyz, _84_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _84_f.skyZenith.w;
    return _808;
}

void frag_main()
{
    uint mi = _911.Load(vInstance * 160 + 128);
    uint flags = _923.Load(mi * 96 + 80);
    uint uvSets = _923.Load(mi * 96 + 84);
    uint2 flagsZW = _923.Load4(mi * 96 + 80).zw;
    float4 xf = asfloat(_923.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _974 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_974.x ? uv1.x : uv0.x, _974.y ? uv1.y : uv0.y)) * asfloat(_923.Load4(mi * 96 + 0));
    float4 mr = asfloat(_923.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    float open1 = 1.0f;
    if ((flags & 129u) != 0u)
    {
        bool2 _1009 = (((uvSets >> 2u) & 1u) != 0u).xx;
        float3 rgb = tMetal.Sample(smp, float2(_1009.x ? uv1.x : uv0.x, _1009.y ? uv1.y : uv0.y)).xyz;
        rough *= rgb.y;
        metallic *= rgb.z;
        open1 = lerp(1.0f, rgb.x, asfloat(_923.Load(mi * 96 + 48)));
    }
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_923.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _1058 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_1058.x ? uv1.x : uv0.x, _1058.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 Ng = N;
    float3 toEye = _84_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    if (((flags & 8u) != 0u) && true)
    {
        bool2 _1115 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_1115.x ? uv1.x : uv0.x, _1115.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1133 = nt;
        float2 _1135 = _1133.xy * mr.w;
        nt.x = _1135.x;
        nt.y = _1135.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    float3 nx = ddx(N);
    float3 ny = ddy(N);
    float turn = min(0.300000011920928955078125f * (dot(nx, nx) + dot(ny, ny)), 0.300000011920928955078125f);
    float r4 = rough * rough;
    r4 = (r4 * r4) + turn;
    rough = sqrt(sqrt(min(r4, 1.0f)));
    float kDetail = asfloat(_923.Load(mi * 96 + 56));
    float kSheen = asfloat(_923.Load(mi * 96 + 60));
    float kAniso = asfloat(flagsZW.x);
    float grain = 1.0f;
    float3 Tg = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
    if ((kDetail > 0.0f) && (dist < 4.0f))
    {
        float3 nd = (tEmissive.Sample(smp, vUV * (asfloat(flagsZW.y) * 256.0f)).xyz * 2.0f) - 1.0f.xxx;
        float param = 1.60000002384185791015625f - (dist * 0.4000000059604644775390625f);
        float3 _1258 = nd;
        float2 _1260 = _1258.xy * (kDetail * saturate(param));
        nd.x = _1260.x;
        nd.y = _1260.y;
        float param_1 = dot(nd.xy, nd.xy);
        grain = 1.0f - (saturate(param_1) * 0.5f);
        N = normalize((N + (Tg * nd.x)) - (cross(N, Tg) * (vTangent.w * nd.y)));
    }
    float alpha = 1.0f;
    rough = clamp(rough, 0.07999999821186065673828125f, 1.0f);
    float param_2 = metallic;
    metallic = saturate(param_2);
    float3 diffuse = base.xyz * (1.0f - metallic);
    float3 f0 = lerp((0.07999999821186065673828125f * mr.z).xxx, base.xyz, metallic.xxx);
    float param_3 = dot(N, V);
    float NoV = saturate(param_3);
    float fr = 1.0f - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    float3 across = float3(N.z, 0.0f, -N.x) * rsqrt(max((N.x * N.x) + (N.z * N.z), 0.00999999977648258209228515625f));
    float edge = (kSheen * (1.0f - NoV)) * (1.0f - NoV);
    float param_4 = (kSheen * 2.0f) - 1.2000000476837158203125f;
    diffuse *= (1.0f - (((saturate(param_4) * 0.75f) * NoV) * NoV));
    uint dirs = min(_84_f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -asfloat(_212.Load4(i * 80 + 16)).xyz;
        float NoL = dot(N, L);
        if (NoL <= (-0.25f))
        {
            continue;
        }
        float param_5 = (NoL + 0.25f) * 0.800000011920928955078125f;
        float wrap = saturate(param_5);
        uint param_6 = i;
        float3 param_7 = Ng;
        float sh = sunShadow(param_6, param_7);
        float3 rad = asfloat(_212.Load4(i * 80 + 32)).xyz * sh;
        float param_8 = NoL;
        lit += (rad * ((lerp(saturate(param_8), wrap, 0.300000011920928955078125f + (0.5f * kSheen)) * grain) * 0.3183098733425140380859375f));
        if (NoL <= 0.0f)
        {
            continue;
        }
        rad *= NoL;
        spec += (rad * (((0.100000001490116119384765625f.xxx + (base.xyz * 0.550000011920928955078125f)) * edge) * 0.699999988079071044921875f));
        float3 H = normalize(V + L);
        float param_9 = dot(N, H);
        float NoH = saturate(param_9);
        float param_10 = dot(V, H);
        float VoH = saturate(param_10);
        float q = 1.0f - VoH;
        float q2 = q * q;
        float3 Fr = f0 + ((1.0f.xxx - f0) * ((q2 * q2) * q));
        if (rough < 0.800000011920928955078125f)
        {
            float a = max(rough * rough, 0.01200000010430812835693359375f);
            float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0f;
            spec += (((Fr * min((((a * a) / ((3.1415927410125732421875f * d) * d)) * 0.25f) / lerp(NoL * NoV, 1.0f, 0.25f + (0.75f * rough)), 64.0f)) * rad) * (1.0f - (0.60000002384185791015625f * kAniso)));
        }
        if (kAniso > 0.0f)
        {
            float t = dot(across, H);
            float param_11 = 1.0f - ((t * t) * 1.60000002384185791015625f);
            float s = saturate(param_11);
            s *= s;
            s *= s;
            s *= s;
            s *= s;
            float param_12 = 1.0f - ((0.300000011920928955078125f * (1.0f - NoH)) * 8.0f);
            float b = saturate(param_12);
            spec += ((rad * ((kAniso * s) * (0.25f + (0.75f * b)))) * (0.0350000001490116119384765625f.xxx + (base.xyz * 0.300000011920928955078125f)));
        }
    }
    uint n = _911.Load(vInstance * 160 + 136) & 255u;
    float3 before = lit;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (_911.Load(vInstance * 160 + (k >> uint(2)) * 4 + 144) >> ((k & 3u) * 8u)) & 255u;
        float3 d_2 = asfloat(_212.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_2, d_2);
        float rg = asfloat(_212.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float param_18 = dot(N, d_2) * rsqrt(d2);
        float att = ((w * w) / (d2 + 1.0f)) * saturate(param_18);
        if (uint(asfloat(_212.Load(li * 80 + 28))) == 2u)
        {
            float param_19 = dot((-d_2) * rsqrt(d2), asfloat(_212.Load4(li * 80 + 16)).xyz);
            float param_20 = asfloat(_212.Load(li * 80 + 48));
            float param_21 = asfloat(_212.Load(li * 80 + 52));
            att *= spotAttenuation(param_19, param_20, param_21);
        }
        lit += (asfloat(_212.Load4(li * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 q_1 = lit - before;
    lit = before + (q_1 / (1.0f + (0.89999997615814208984375f * max(q_1.x, max(q_1.y, q_1.z)))).xxx);
    float3 amb = lerp(_84_f.groundColor.xyz, _84_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _84_f.skyZenith.w;
    if (_84_f.aoParams.x > 0.5f)
    {
        float corner = tCorner.SampleLevel(smp, gl_FragCoord.xy / _84_f.cameraParams.zw, 0.0f).x;
        amb *= lerp(float3(corner * corner, corner, corner), corner.xxx, (0.60000002384185791015625f + (0.4000000059604644775390625f * corner)).xxx);
        lit *= (0.550000011920928955078125f + (0.449999988079071044921875f * corner));
    }
    float3 rim = ((amb * 0.3499999940395355224609375f) + (_84_f.aoParams.w * 1.5f).xxx) * (fr * (0.60000002384185791015625f + (0.4000000059604644775390625f * N.y)));
    if (dirs > 0u)
    {
        float param_22 = 0.3499999940395355224609375f - dot(asfloat(_212.Load4(16)).xyz, N);
        float param_23 = dot(V, asfloat(_212.Load4(16)).xyz) + 0.60000002384185791015625f;
        rim += (asfloat(_212.Load4(32)).xyz * (((fr * saturate(param_22)) * (0.3499999940395355224609375f + (0.64999997615814208984375f * saturate(param_23)))) * 0.085000000894069671630859375f));
    }
    float param_24 = 1.0f - (2.0f * lit.y);
    amb += ((_84_f.aoParams.w * (0.3499999940395355224609375f + (0.64999997615814208984375f * NoV))) * saturate(param_24)).xxx;
    amb *= lerp(float3(0.800000011920928955078125f, 0.86000001430511474609375f, 0.959999978542327880859375f) * open1, 1.0f.xxx, open1.xxx);
    lit *= (0.449999988079071044921875f + (0.550000011920928955078125f * open1));
    spec += (amb * ((0.119999997317790985107421875f.xxx + (base.xyz * 0.75f)) * edge));
    if (kAniso > 0.0f)
    {
        float t_1 = dot(across, V);
        float param_25 = 1.0f - (t_1 * t_1);
        float s_1 = saturate(param_25);
        s_1 *= s_1;
        spec += ((amb * (((kAniso * s_1) * s_1) * 0.2199999988079071044921875f)) * (0.100000001490116119384765625f.xxx + base.xyz));
    }
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    col += (rim * (0.3499999940395355224609375f.xxx + (base.xyz * 0.64999997615814208984375f)));
    if (rough >= 0.60000002384185791015625f)
    {
        col += (amb * ((f0 * 0.800000011920928955078125f) + ((1.0f.xxx - f0) * ((fr * (1.0f - rough)) * 0.5f))));
    }
    else
    {
        float3 R = reflect(-V, N);
        float3 _2075;
        if (false)
        {
            float3 param_26 = R;
            _2075 = glassSky(param_26);
        }
        else
        {
            float3 param_27 = R;
            _2075 = skyAt(param_27);
        }
        col += (_2075 * (f0 + (((1.0f.xxx - f0) * fr) * (1.0f - rough))));
    }
    float dens = _84_f.fogColor.w;
    float fd = dist - _84_f.fogParams.z;
    if ((dens > 0.0f) && (fd > 0.0f))
    {
        float k_1 = max(_84_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _84_f.cameraPos.y - _84_f.fogParams.y;
        float dh = k_1 * (vWorldPos.y - _84_f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _2145;
        if (abs(dh) > 0.001000000047497451305389404296875f)
        {
            _2145 = (e0 * (1.0f - exp(-dh))) / dh;
        }
        else
        {
            _2145 = e0;
        }
        float fh = _2145;
        float amount = min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _84_f.fogParams.w);
        float param_28 = -dot(V, _84_f.sunDir.xyz);
        float s_2 = saturate(param_28);
        s_2 *= s_2;
        s_2 *= s_2;
        s_2 *= s_2;
        col = lerp(col, (_84_f.fogColor.xyz + ((_84_f.sunColor.xyz * s_2) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
    }
    outColor = float4(col, alpha);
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
