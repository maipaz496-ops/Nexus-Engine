// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_CHAR NX_SKIN. Do not edit.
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
    FrameUniforms _91_f : packoffset(c0);
};

ByteAddressBuffer _219 : register(t5, space1);
ByteAddressBuffer _336 : register(t6, space1);
ByteAddressBuffer _664 : register(t2, space1);
ByteAddressBuffer _676 : register(t3, space1);
Texture2D<float4> tSunMap : register(t14, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
Texture2D<float4> tBase : register(t0, space2);
Texture2D<float4> tMetal : register(t2, space2);
Texture2D<float4> tEmissive : register(t5, space2);
Texture2D<float4> tNormal : register(t1, space2);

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
    if (_91_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_91_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _91_f.aoParams.z) + 0.5f.xx;
    float2 _132 = abs(uv - 0.5f.xx);
    if (any(bool2(_132.x > 0.499000012874603271484375f.xx.x, _132.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _168 = m;
    float3 _170 = _168.xyz * 40.0f;
    m.x = _170.x;
    m.y = _170.y;
    m.z = _170.z;
    float _209 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _209;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_219.Load(li * 80 + 44)));
    uint count = uint(asfloat(_219.Load(li * 80 + 72)));
    float _235;
    if (li == 0u)
    {
        float3 param = N;
        _235 = sunFar(param);
    }
    else
    {
        _235 = 1.0f;
    }
    float wide = _235;
    bool _247 = (first < 0) || (count == 0u);
    bool _256;
    if (!_247)
    {
        _256 = _91_f.counts.z == 0u;
    }
    else
    {
        _256 = _247;
    }
    if (_256)
    {
        return wide;
    }
    float param_1 = (_91_f.shadowParams.w - vViewDepth) / (_91_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _299 = count > 1u;
    bool _307;
    if (_299)
    {
        _307 = zd > _91_f.cascadeSplits.x;
    }
    else
    {
        _307 = _299;
    }
    if (_307)
    {
        vi++;
    }
    bool _314 = count > 2u;
    bool _321;
    if (_314)
    {
        _321 = zd > _91_f.cascadeSplits.y;
    }
    else
    {
        _321 = _314;
    }
    if (_321)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_219.Load(li * 80 + 64)) * asfloat(_336.Load(vi * 96 + 80))) * 2.400000095367431640625f));
    float4x4 _349 = asfloat(uint4x4(_336.Load4(vi * 96 + 0), _336.Load4(vi * 96 + 16), _336.Load4(vi * 96 + 32), _336.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _349);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _367 = abs(uv - 0.5f.xx);
    bool _370 = any(bool2(_367.x > 0.5f.xx.x, _367.y > 0.5f.xx.y));
    bool _377;
    if (!_370)
    {
        _377 = c.z > 1.0f;
    }
    else
    {
        _377 = _370;
    }
    if (_377)
    {
        return wide;
    }
    float4 r = asfloat(_336.Load4(vi * 96 + 64));
    float t = _91_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_91_f.aoParams.y > 0.75f)
    {
        float3 _434 = float3(uv, c.z);
        float _445 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _434.xy, _434.z), fade * asfloat(_219.Load(li * 80 + 60))));
        return _445;
    }
    float s = 0.0f;
    float3 _462 = float3(uv + ((-1.10000002384185791015625f).xx * t), c.z);
    s += tAtlas.SampleCmp(cmp, _462.xy, _462.z);
    float3 _479 = float3(uv + (float2(1.10000002384185791015625f, -1.10000002384185791015625f) * t), c.z);
    s += tAtlas.SampleCmp(cmp, _479.xy, _479.z);
    float3 _496 = float3(uv + (float2(-1.10000002384185791015625f, 1.10000002384185791015625f) * t), c.z);
    s += tAtlas.SampleCmp(cmp, _496.xy, _496.z);
    float3 _513 = float3(uv + (1.10000002384185791015625f.xx * t), c.z);
    s += tAtlas.SampleCmp(cmp, _513.xy, _513.z);
    float _527 = lerp(wide, s * 0.25f, fade * asfloat(_219.Load(li * 80 + 60)));
    return _527;
}

float3 saturate(float3 x)
{
    return clamp(x, 0.0f.xxx, 1.0f.xxx);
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
    float3 _560 = lerp(_91_f.groundColor.xyz, lerp(_91_f.skyHorizon.xyz, _91_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _91_f.skyZenith.w;
    return _560;
}

float3 glassSky(float3 R)
{
    float h = ((0.0900000035762786865234375f + (0.017999999225139617919921875f * sin((R.x * 9.0f) + 1.2999999523162841796875f))) + (0.01200000010430812835693359375f * sin(R.z * 14.0f))) + (0.006000000052154064178466796875f * sin((R.x - R.z) * 41.0f));
    float param = R.y;
    float3 s = lerp(_91_f.skyHorizon.xyz, _91_f.skyZenith.xyz, saturate(param).xxx) * _91_f.skyZenith.w;
    float param_1 = dot(R, _91_f.sunDir.xyz);
    float g = saturate(param_1);
    g *= g;
    g *= g;
    g *= g;
    s += (_91_f.sunColor.xyz * ((0.100000001490116119384765625f * g) + (0.449999988079071044921875f * pow(g, 24.0f))));
    return lerp(s * 0.2199999988079071044921875f, s, smoothstep(h - 0.0500000007450580596923828125f, h + 0.0500000007450580596923828125f, R.y).xxx);
}

void frag_main()
{
    uint mi = _664.Load(vInstance * 160 + 128);
    uint flags = _676.Load(mi * 96 + 80);
    uint uvSets = _676.Load(mi * 96 + 84);
    uint2 flagsZW = _676.Load4(mi * 96 + 80).zw;
    float4 xf = asfloat(_676.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _727 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_727.x ? uv1.x : uv0.x, _727.y ? uv1.y : uv0.y)) * asfloat(_676.Load4(mi * 96 + 0));
    float4 mr = asfloat(_676.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    float thin = 0.0f;
    float shut = 0.0f;
    if ((flags & 129u) != 0u)
    {
        bool2 _763 = (((uvSets >> 2u) & 1u) != 0u).xx;
        float3 rgb = tMetal.Sample(smp, float2(_763.x ? uv1.x : uv0.x, _763.y ? uv1.y : uv0.y)).xyz;
        rough *= rgb.y;
        shut = rgb.z * asfloat(_676.Load(mi * 96 + 48));
        metallic = 0.0f;
        thin = (1.0f - rgb.x) * asfloat(flagsZW.x);
    }
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_676.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _814 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_814.x ? uv1.x : uv0.x, _814.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 Ng = N;
    float3 toEye = _91_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    if (((flags & 8u) != 0u) && true)
    {
        bool2 _871 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.Sample(smp, float2(_871.x ? uv1.x : uv0.x, _871.y ? uv1.y : uv0.y)).xyz * 2.0f) - 1.0f.xxx;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _889 = nt;
        float2 _891 = _889.xy * mr.w;
        nt.x = _891.x;
        nt.y = _891.y;
        bool2 _905 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float _907_tmp = tNormal.CalculateLevelOfDetail(smp, float2(_905.x ? uv1.x : uv0.x, _905.y ? uv1.y : uv0.y));
        float2 _907 = _907_tmp.xx;
        float param = (_907.x * 0.4000000059604644775390625f) - 0.20000000298023223876953125f;
        float3 _917 = nt;
        float2 _919 = _917.xy * (1.0f - (0.75f * saturate(param)));
        nt.x = _919.x;
        nt.y = _919.y;
        float3 T = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize(((T * nt.x) + (cross(N, T) * (vTangent.w * nt.y))) + (N * nt.z));
    }
    float3 nx = ddx(N);
    float3 ny = ddy(N);
    float turn = min(0.300000011920928955078125f * (dot(nx, nx) + dot(ny, ny)), 0.300000011920928955078125f);
    float r4 = rough * rough;
    r4 = (r4 * r4) + turn;
    rough = sqrt(sqrt(min(r4, 1.0f)));
    float kDetail = asfloat(_676.Load(mi * 96 + 56));
    float kSheen = asfloat(_676.Load(mi * 96 + 60));
    float kAniso = asfloat(flagsZW.x);
    float grain = 1.0f;
    float3 Tg = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
    if ((kDetail > 0.0f) && (dist < 4.0f))
    {
        float3 nd = (tEmissive.Sample(smp, vUV * (asfloat(flagsZW.y) * 256.0f)).xyz * 2.0f) - 1.0f.xxx;
        float param_1 = 1.60000002384185791015625f - (dist * 0.4000000059604644775390625f);
        float3 _1041 = nd;
        float2 _1043 = _1041.xy * (kDetail * saturate(param_1));
        nd.x = _1043.x;
        nd.y = _1043.y;
        float param_2 = dot(nd.xy, nd.xy);
        grain = 1.0f - (saturate(param_2) * 0.5f);
        N = normalize((N + (Tg * nd.x)) - (cross(N, Tg) * (vTangent.w * nd.y)));
    }
    float alpha = 1.0f;
    rough = clamp(rough, 0.07999999821186065673828125f, 1.0f);
    float param_3 = metallic;
    metallic = saturate(param_3);
    float3 diffuse = base.xyz * (1.0f - metallic);
    float3 f0 = lerp((0.07999999821186065673828125f * mr.z).xxx, base.xyz, metallic.xxx);
    float param_4 = dot(N, V);
    float NoV = saturate(param_4);
    float fr = 1.0f - NoV;
    fr *= fr;
    fr *= fr;
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    float param_5 = 1.4500000476837158203125f - (1.75f * rough);
    float param_6 = 1.0f - (3.0f * turn);
    float oil = ((kSheen * saturate(param_5)) * (1.0f - (0.60000002384185791015625f * smoothstep(1.5f, 4.5f, dist)))) * saturate(param_6);
    uint dirs = min(_91_f.counts.x, 2u);
    for (uint i = 0u; i < dirs; i++)
    {
        float3 L = -asfloat(_219.Load4(i * 80 + 16)).xyz;
        float NoL = dot(N, L);
        bool _1163 = thin > 0.0199999995529651641845703125f;
        bool _1170;
        if (_1163)
        {
            _1170 = dot(Ng, L) < 0.100000001490116119384765625f;
        }
        else
        {
            _1170 = _1163;
        }
        if (_1170)
        {
            float param_7 = 0.3499999940395355224609375f - dot(V, L);
            uint param_8 = i;
            float3 param_9 = L * 7.0f;
            float through = (saturate(param_7) * thin) * sunShadow(param_8, param_9);
            lit += ((asfloat(_219.Load4(i * 80 + 32)).xyz * float3(0.949999988079071044921875f, 0.1599999964237213134765625f, 0.0599999986588954925537109375f)) * (through * 0.550000011920928955078125f));
        }
        if (NoL <= (-0.3400000035762786865234375f))
        {
            continue;
        }
        uint param_10 = i;
        float3 param_11 = Ng;
        float sh = sunShadow(param_10, param_11) * smoothstep(-0.119999997317790985107421875f, 0.300000011920928955078125f, dot(Ng, L));
        float3 param_12 = (NoL.xxx + float3(0.23999999463558197021484375f, 0.100000001490116119384765625f, 0.0599999986588954925537109375f)) / float3(1.2400000095367431640625f, 1.10000002384185791015625f, 1.059999942779541015625f);
        lit += ((((asfloat(_219.Load4(i * 80 + 32)).xyz * saturate(param_12)) * float3(lerp(sh, sqrt(sh), 0.5f), sh, sh)) * (1.0f - (0.449999988079071044921875f * shut))) * 0.3183098733425140380859375f);
        if (NoL <= 0.0f)
        {
            continue;
        }
        float3 rad = asfloat(_219.Load4(i * 80 + 32)).xyz * (NoL * sh);
        float param_13 = -dot(V, L);
        spec += (rad * ((fr * saturate(param_13)) * 0.3499999940395355224609375f));
        float3 H = normalize(V + L);
        float param_14 = dot(N, H);
        float NoH = saturate(param_14);
        float param_15 = dot(V, H);
        float VoH = saturate(param_15);
        float a = max(rough * rough, 0.01200000010430812835693359375f);
        float d = ((((NoH * a) * a) - NoH) * NoH) + 1.0f;
        float q = 1.0f - VoH;
        float q2 = q * q;
        spec += (((f0 + ((1.0f.xxx - f0) * ((q2 * q2) * q))) * min((((a * a) / ((3.1415927410125732421875f * d) * d)) * 0.25f) / lerp(NoL * NoV, 1.0f, 0.25f + (0.75f * rough)), 64.0f)) * rad);
        if (oil > 0.0f)
        {
            a = (0.054999999701976776123046875f + ((0.1599999964237213134765625f * rough) * rough)) + turn;
            d = ((((NoH * a) * a) - NoH) * NoH) + 1.0f;
            spec += (rad * (((oil * 0.0350000001490116119384765625f) * grain) * min((a * a) / ((3.1415927410125732421875f * d) * d), 12.0f)));
        }
    }
    uint n = _664.Load(vInstance * 160 + 136) & 255u;
    float3 before = lit;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (_664.Load(vInstance * 160 + (k >> uint(2)) * 4 + 144) >> ((k & 3u) * 8u)) & 255u;
        float3 d_2 = asfloat(_219.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_2, d_2);
        float rg = asfloat(_219.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float param_21 = 0.20000000298023223876953125f + ((0.800000011920928955078125f * dot(N, d_2)) * rsqrt(d2));
        float att = ((w * w) / (d2 + 1.0f)) * saturate(param_21);
        if (uint(asfloat(_219.Load(li * 80 + 28))) == 2u)
        {
            float param_22 = dot((-d_2) * rsqrt(d2), asfloat(_219.Load4(li * 80 + 16)).xyz);
            float param_23 = asfloat(_219.Load(li * 80 + 48));
            float param_24 = asfloat(_219.Load(li * 80 + 52));
            att *= spotAttenuation(param_22, param_23, param_24);
        }
        lit += (asfloat(_219.Load4(li * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 q_1 = lit - before;
    lit = before + (q_1 / (1.0f + (0.89999997615814208984375f * max(q_1.x, max(q_1.y, q_1.z)))).xxx);
    float3 amb = lerp(_91_f.groundColor.xyz, _91_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _91_f.skyZenith.w;
    float3 open_ = 1.0f.xxx - (float3(0.519999980926513671875f, 0.699999988079071044921875f, 0.7599999904632568359375f) * shut);
    amb *= (open_ * float3(1.14999997615814208984375f, 1.0499999523162841796875f, 1.0499999523162841796875f));
    lit *= float3(0.839999973773956298828125f, 0.920000016689300537109375f, 1.0499999523162841796875f);
    float fz = 1.0f - NoV;
    amb += (amb * (((fz * fz) * 0.2199999988079071044921875f) * step(0.001000000047497451305389404296875f, kSheen)));
    float3 rim = ((amb * 0.3499999940395355224609375f) + (_91_f.aoParams.w * 1.5f).xxx) * (fr * (0.60000002384185791015625f + (0.4000000059604644775390625f * N.y)));
    if (dirs > 0u)
    {
        float param_25 = 0.3499999940395355224609375f - dot(asfloat(_219.Load4(16)).xyz, N);
        float param_26 = dot(V, asfloat(_219.Load4(16)).xyz) + 0.60000002384185791015625f;
        rim += (asfloat(_219.Load4(32)).xyz * (((fr * saturate(param_25)) * (0.3499999940395355224609375f + (0.64999997615814208984375f * saturate(param_26)))) * 0.085000000894069671630859375f));
    }
    float param_27 = 1.0f - (2.0f * lit.y);
    amb += (((_91_f.aoParams.w * (0.3499999940395355224609375f + (0.64999997615814208984375f * NoV))) * saturate(param_27)) * (1.0f - (0.60000002384185791015625f * shut))).xxx;
    spec *= (1.0f - ((0.89999997615814208984375f * shut) * shut));
    float3 R = reflect(-V, N);
    float3 param_28 = R;
    spec += ((skyAt(param_28) * (1.0f - shut)) * ((oil * grain) * (0.0350000001490116119384765625f + (0.3499999940395355224609375f * fr))));
    float3 col = ((diffuse * (lit + amb)) + spec) + emissive;
    col += (rim * (0.3499999940395355224609375f.xxx + (base.xyz * 0.64999997615814208984375f)));
    if (rough >= 0.60000002384185791015625f)
    {
        col += (amb * ((f0 * 0.800000011920928955078125f) + ((1.0f.xxx - f0) * ((fr * (1.0f - rough)) * 0.5f))));
    }
    else
    {
        float3 R_1 = reflect(-V, N);
        float3 _1843;
        if (false)
        {
            float3 param_29 = R_1;
            _1843 = glassSky(param_29);
        }
        else
        {
            float3 param_30 = R_1;
            _1843 = skyAt(param_30);
        }
        col += (_1843 * (f0 + (((1.0f.xxx - f0) * fr) * (1.0f - rough))));
    }
    float dens = _91_f.fogColor.w;
    float fd = dist - _91_f.fogParams.z;
    if ((dens > 0.0f) && (fd > 0.0f))
    {
        float k_1 = max(_91_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _91_f.cameraPos.y - _91_f.fogParams.y;
        float dh = k_1 * (vWorldPos.y - _91_f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1913;
        if (abs(dh) > 0.001000000047497451305389404296875f)
        {
            _1913 = (e0 * (1.0f - exp(-dh))) / dh;
        }
        else
        {
            _1913 = e0;
        }
        float fh = _1913;
        float amount = min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _91_f.fogParams.w);
        float param_31 = -dot(V, _91_f.sunDir.xyz);
        float s = saturate(param_31);
        s *= s;
        s *= s;
        s *= s;
        col = lerp(col, (_91_f.fogColor.xyz + ((_91_f.sunColor.xyz * s) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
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
