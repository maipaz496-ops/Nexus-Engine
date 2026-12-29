// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_CHAR NX_EYE. Do not edit.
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
    FrameUniforms _81_f : packoffset(c0);
};

ByteAddressBuffer _209 : register(t5, space1);
ByteAddressBuffer _326 : register(t6, space1);
ByteAddressBuffer _814 : register(t2, space1);
ByteAddressBuffer _826 : register(t3, space1);
Texture2D<float4> tSunMap : register(t14, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
Texture2D<float4> tBase : register(t0, space2);
Texture2D<float4> tEmissive : register(t5, space2);
Texture2D<float4> tNormal : register(t1, space2);
Texture2D<float4> tMetal : register(t2, space2);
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
    if (_81_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_81_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _81_f.aoParams.z) + 0.5f.xx;
    float2 _122 = abs(uv - 0.5f.xx);
    if (any(bool2(_122.x > 0.499000012874603271484375f.xx.x, _122.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _158 = m;
    float3 _160 = _158.xyz * 40.0f;
    m.x = _160.x;
    m.y = _160.y;
    m.z = _160.z;
    float _199 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _199;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_209.Load(li * 80 + 44)));
    uint count = uint(asfloat(_209.Load(li * 80 + 72)));
    float _225;
    if (li == 0u)
    {
        float3 param = N;
        _225 = sunFar(param);
    }
    else
    {
        _225 = 1.0f;
    }
    float wide = _225;
    bool _237 = (first < 0) || (count == 0u);
    bool _246;
    if (!_237)
    {
        _246 = _81_f.counts.z == 0u;
    }
    else
    {
        _246 = _237;
    }
    if (_246)
    {
        return wide;
    }
    float param_1 = (_81_f.shadowParams.w - vViewDepth) / (_81_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _289 = count > 1u;
    bool _297;
    if (_289)
    {
        _297 = zd > _81_f.cascadeSplits.x;
    }
    else
    {
        _297 = _289;
    }
    if (_297)
    {
        vi++;
    }
    bool _304 = count > 2u;
    bool _311;
    if (_304)
    {
        _311 = zd > _81_f.cascadeSplits.y;
    }
    else
    {
        _311 = _304;
    }
    if (_311)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_209.Load(li * 80 + 64)) * asfloat(_326.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _338 = asfloat(uint4x4(_326.Load4(vi * 96 + 0), _326.Load4(vi * 96 + 16), _326.Load4(vi * 96 + 32), _326.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _338);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _356 = abs(uv - 0.5f.xx);
    bool _359 = any(bool2(_356.x > 0.5f.xx.x, _356.y > 0.5f.xx.y));
    bool _366;
    if (!_359)
    {
        _366 = c.z > 1.0f;
    }
    else
    {
        _366 = _359;
    }
    if (_366)
    {
        return wide;
    }
    float4 r = asfloat(_326.Load4(vi * 96 + 64));
    float t = _81_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_81_f.aoParams.y > 0.75f)
    {
        float3 _423 = float3(uv, c.z);
        float _434 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _423.xy, _423.z), fade * asfloat(_209.Load(li * 80 + 60))));
        return _434;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_326.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_326.Load(vi * 96 + 8)), asfloat(_326.Load(vi * 96 + 24)), asfloat(_326.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _677 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _677.xy, _677.z);
    }
    float _694 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_209.Load(li * 80 + 60))));
    return _694;
}

float spotAttenuation(float cosAngle, float cosOuter, float invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate(param);
    return t * t;
}

float3 skyAt(float3 d)
{
    float param = d.y;
    float param_1 = 0.5f + (d.y * 2.0f);
    float3 _805 = lerp(_81_f.groundColor.xyz, lerp(_81_f.skyHorizon.xyz, _81_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _81_f.skyZenith.w;
    return _805;
}

void frag_main()
{
    uint mi = _814.Load(vInstance * 160 + 128);
    uint flags = _826.Load(mi * 96 + 80);
    uint uvSets = _826.Load(mi * 96 + 84);
    uint2 flagsZW = _826.Load4(mi * 96 + 80).zw;
    float4 xf = asfloat(_826.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _877 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_877.x ? uv1.x : uv0.x, _877.y ? uv1.y : uv0.y)) * asfloat(_826.Load4(mi * 96 + 0));
    float4 mr = asfloat(_826.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_826.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _925 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_925.x ? uv1.x : uv0.x, _925.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 Ng = N;
    float3 toEye = _81_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    if (((flags & 8u) != 0u) && true)
    {
        bool2 _982 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_982.x ? uv1.x : uv0.x, _982.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1000 = nt;
        float2 _1002 = _1000.xy * mr.w;
        nt.x = _1002.x;
        nt.y = _1002.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    float3 nx = ddx(N);
    float3 ny = ddy(N);
    float turn = min(0.300000011920928955078125f * (dot(nx, nx) + dot(ny, ny)), 0.300000011920928955078125f);
    float r4 = rough * rough;
    r4 = (r4 * r4) + turn;
    rough = sqrt(sqrt(min(r4, 1.0f)));
    float alpha = 1.0f;
    float kDepth = asfloat(_826.Load(mi * 96 + 56));
    float kWet = asfloat(_826.Load(mi * 96 + 60));
    float kPupil = asfloat(flagsZW.x);
    float kLid = asfloat(flagsZW.y);
    float2 q = uv0 - 0.5f.xx;
    float r2 = dot(q, q) / 0.041616000235080718994140625f;
    float param = 1.0f - r2;
    float flat_ = saturate(param);
    float3 T_1 = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
    float3 B = cross(N, T_1) * vTangent.w;
    float3 amb = lerp(_81_f.groundColor.xyz, _81_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _81_f.skyZenith.w;
    float around = dot(amb, float3(0.300000011920928955078125f, 0.5f, 0.20000000298023223876953125f));
    float seen = around * 3.0f;
    float iris = smoothstep(1.059999942779541015625f, 0.939999997615814208984375f, r2);
    float bulge = 1.14999997615814208984375f * smoothstep(1.35000002384185791015625f, 0.75f, r2);
    float3 Nc = normalize(N + (((T_1 * q.x) + (B * q.y)) * bulge));
    float3 R = reflect(-V, Nc);
    float param_1 = dot(Nc, V);
    float NoV = saturate(param_1);
    float rough2 = lerp(0.04500000178813934326171875f, 0.01200000010430812835693359375f, kWet);
    float lid = 1.0f - (kLid * (1.14999997615814208984375f * smoothstep(0.119999997317790985107421875f, -0.12999999523162841796875f, q.y)));
    float corner = 1.0f - ((0.449999988079071044921875f * kLid) * smoothstep(0.23999999463558197021484375f, 0.4199999868869781494140625f, abs(q.x)));
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    float2 slope = q * 7.352941036224365234375f;
    for (uint i = 0u; i < min(_81_f.counts.x, 2u); i++)
    {
        float3 L = -asfloat(_209.Load4(i * 80 + 16)).xyz;
        float3 c = asfloat(_209.Load4(i * 80 + 32)).xyz;
        float NoL = dot(N, L);
        float sh = 0.0f;
        if (NoL > (-0.300000011920928955078125f))
        {
            uint param_2 = i;
            float3 param_3 = Ng;
            uint param_4 = i;
            float3 param_5 = Ng + (T_1 * 3.0f);
            uint param_6 = i;
            float3 param_7 = Ng - (T_1 * 3.0f);
            sh = (0.4000000059604644775390625f * sunShadow(param_2, param_3)) + (0.300000011920928955078125f * (sunShadow(param_4, param_5) + sunShadow(param_6, param_7)));
            sh = lerp(sh, 0.180000007152557373046875f + (0.63999998569488525390625f * sh), iris);
        }
        seen += (dot(c, float3(0.100000001490116119384765625f, 0.1599999964237213134765625f, 0.0599999986588954925537109375f)) * (0.3499999940395355224609375f + (0.64999997615814208984375f * sh)));
        float param_8 = ((0.75f * NoL) + 0.25f) - (0.550000011920928955078125f * dot(slope, float2(dot(L, T_1), dot(L, B))));
        float side = saturate(param_8);
        float param_9 = (NoL + 0.300000011920928955078125f) / 1.2999999523162841796875f;
        lit += ((c * (lerp(saturate(param_9), side, iris) * 0.3183098733425140380859375f)) * float3(sqrt(sh), sh, sh));
        float3 H = normalize(V + L);
        float param_10 = dot(Nc, H);
        float NoH = saturate(param_10);
        float d = ((((NoH * rough2) * rough2) - NoH) * NoH) + 1.0f;
        float param_11 = dot(Nc, L) * 4.0f;
        spec += (c * (((saturate(param_11) * sh) * (0.0199999995529651641845703125f + (0.02999999932944774627685546875f * kWet))) * min(((rough2 * rough2) / ((3.1415927410125732421875f * d) * d)) * 0.25f, 90.0f)));
    }
    uint n = _814.Load(vInstance * 160 + 136) & 255u;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (_814.Load(vInstance * 160 + (k >> uint(2)) * 4 + 144) >> ((k & 3u) * 8u)) & 255u;
        float3 d_1 = asfloat(_209.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = asfloat(_209.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        d_1 *= rsqrt(d2);
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float att = (w * w) / (d2 + 1.0f);
        if (uint(asfloat(_209.Load(li * 80 + 28))) == 2u)
        {
            float param_12 = dot(-d_1, asfloat(_209.Load4(li * 80 + 16)).xyz);
            float param_13 = asfloat(_209.Load(li * 80 + 48));
            float param_14 = asfloat(_209.Load(li * 80 + 52));
            att *= spotAttenuation(param_12, param_13, param_14);
        }
        float3 c_1 = asfloat(_209.Load4(li * 80 + 32)).xyz * att;
        seen += dot(c_1, float3(0.100000001490116119384765625f, 0.1599999964237213134765625f, 0.0599999986588954925537109375f));
        float param_15 = dot(N, d_1) - ((0.4000000059604644775390625f * iris) * dot(slope, float2(dot(d_1, T_1), dot(d_1, B))));
        lit += (c_1 * ((0.20000000298023223876953125f + (0.800000011920928955078125f * saturate(param_15))) * 0.3183098733425140380859375f));
        float a = max(dot(R, d_1), 0.0f);
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        a *= a;
        spec += (asfloat(_209.Load4(li * 80 + 32)).xyz * ((((((w * w) / ((d2 * 0.1500000059604644775390625f) + 1.0f)) * a) * a) * 0.0500000007450580596923828125f) * (0.4000000059604644775390625f + (0.60000002384185791015625f * kWet))));
    }
    float param_16 = 1.0f - (2.0f * lit.y);
    float3 fill = amb + ((_81_f.aoParams.w * (0.3499999940395355224609375f + (0.64999997615814208984375f * NoV))) * saturate(param_16)).xxx;
    float3 Vt = float3(dot(V, T_1), dot(V, B), max(dot(V, N), 0.25f));
    float2 p = q - (Vt.xy * (((kDepth * 0.07500000298023223876953125f) * flat_) / Vt.z));
    float pr = length(p) / 0.203999996185302734375f;
    float open_ = lerp(0.60000002384185791015625f, 0.3400000035762786865234375f, seen / (seen + 0.550000011920928955078125f)) * (0.4000000059604644775390625f + (1.2000000476837158203125f * kPupil));
    if (pr < 1.0f)
    {
        float _1636;
        if (pr < open_)
        {
            _1636 = (pr / open_) * 0.37999999523162841796875f;
        }
        else
        {
            _1636 = 0.37999999523162841796875f + (((pr - open_) / (1.0f - open_)) * 0.62000000476837158203125f);
        }
        float t = _1636;
        p *= (t / max(pr, 0.001000000047497451305389404296875f));
    }
    float3 eye = tBase.Sample(smp, p + 0.5f.xx).xyz * asfloat(_826.Load4(mi * 96 + 0)).xyz;
    eye *= (1.0f - (((0.62000000476837158203125f * iris) * kDepth) * smoothstep(0.5f, 1.0f, r2)));
    float strong = dot(lit, float3(0.300000011920928955078125f, 0.5f, 0.20000000298023223876953125f));
    lit /= (1.0f + ((0.75f * iris) * strong)).xxx;
    float3 col = (eye * ((lit * lerp(1.0f, 1.25f, iris)) + fill)) * (lid * corner);
    float fr = 1.0f - NoV;
    fr *= fr;
    fr *= fr;
    float F = (0.02999999932944774627685546875f + (0.02999999932944774627685546875f * kWet)) + (0.800000011920928955078125f * fr);
    float3 H_1 = normalize(((V * 2.0f) + float3(0.0f, 0.62000000476837158203125f, 0.0f)) + (cross(float3(0.0f, 1.0f, 0.0f), V) * 0.4000000059604644775390625f));
    float2 at = clamp(q + (float2(dot(H_1 - Nc, T_1), dot(H_1 - Nc, B)) * 0.319999992847442626953125f), float2(-0.085000000894069671630859375f, -0.104999996721744537353515625f), float2(0.085000000894069671630859375f, -0.064999997615814208984375f));
    float window = smoothstep(0.0309999994933605194091796875f, 0.02500000037252902984619140625f, length((q - at) * float2(1.0f, 0.819999992847442626953125f)));
    float3 param_17 = R;
    col += ((((skyAt(param_17) * (F * 1.60000002384185791015625f)) + ((max(amb, 0.100000001490116119384765625f.xxx) + _81_f.aoParams.w.xxx) * ((window * 4.19999980926513671875f) * kWet))) * lerp(1.0f, lid, 0.4000000059604644775390625f)) + (spec * lerp(1.0f, lid, 0.5f)));
    float tear = ((q.y - 0.18600000441074371337890625f) + ((0.550000011920928955078125f * q.x) * q.x)) * 70.0f;
    col += (((amb * 0.550000011920928955078125f) + (lit * 0.5f)) * ((kWet * 0.5f) * exp((-tear) * tear)));
    float dens = _81_f.fogColor.w;
    float fd = dist - _81_f.fogParams.z;
    if ((dens > 0.0f) && (fd > 0.0f))
    {
        float k_1 = max(_81_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _81_f.cameraPos.y - _81_f.fogParams.y;
        float dh = k_1 * (vWorldPos.y - _81_f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1877;
        if (abs(dh) > 0.001000000047497451305389404296875f)
        {
            _1877 = (e0 * (1.0f - exp(-dh))) / dh;
        }
        else
        {
            _1877 = e0;
        }
        float fh = _1877;
        float amount = min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _81_f.fogParams.w);
        float param_18 = -dot(V, _81_f.sunDir.xyz);
        float s = saturate(param_18);
        s *= s;
        s *= s;
        s *= s;
        col = lerp(col, (_81_f.fogColor.xyz + ((_81_f.sunColor.xyz * s) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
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
