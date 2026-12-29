// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_CHAR NX_HAIR NX_MASKED. Do not edit.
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
    FrameUniforms _75_f : packoffset(c0);
};

ByteAddressBuffer _203 : register(t5, space1);
ByteAddressBuffer _320 : register(t6, space1);
ByteAddressBuffer _516 : register(t2, space1);
ByteAddressBuffer _528 : register(t3, space1);
Texture2D<float4> tSunMap : register(t14, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tAtlas : register(t7, space2);
SamplerComparisonState cmp : register(s2, space3);
Texture2D<float4> tBase : register(t0, space2);
Texture2D<float4> tEmissive : register(t5, space2);
Texture2D<float4> tNormal : register(t1, space2);
Texture2D<float4> tMetal : register(t2, space2);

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
    if (_75_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_75_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _75_f.aoParams.z) + 0.5f.xx;
    float2 _116 = abs(uv - 0.5f.xx);
    if (any(bool2(_116.x > 0.499000012874603271484375f.xx.x, _116.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _152 = m;
    float3 _154 = _152.xyz * 40.0f;
    m.x = _154.x;
    m.y = _154.y;
    m.z = _154.z;
    float _193 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _193;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_203.Load(li * 80 + 44)));
    uint count = uint(asfloat(_203.Load(li * 80 + 72)));
    float _219;
    if (li == 0u)
    {
        float3 param = N;
        _219 = sunFar(param);
    }
    else
    {
        _219 = 1.0f;
    }
    float wide = _219;
    bool _231 = (first < 0) || (count == 0u);
    bool _240;
    if (!_231)
    {
        _240 = _75_f.counts.z == 0u;
    }
    else
    {
        _240 = _231;
    }
    if (_240)
    {
        return wide;
    }
    float param_1 = (_75_f.shadowParams.w - vViewDepth) / (_75_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _283 = count > 1u;
    bool _291;
    if (_283)
    {
        _291 = zd > _75_f.cascadeSplits.x;
    }
    else
    {
        _291 = _283;
    }
    if (_291)
    {
        vi++;
    }
    bool _298 = count > 2u;
    bool _305;
    if (_298)
    {
        _305 = zd > _75_f.cascadeSplits.y;
    }
    else
    {
        _305 = _298;
    }
    if (_305)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_203.Load(li * 80 + 64)) * asfloat(_320.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _332 = asfloat(uint4x4(_320.Load4(vi * 96 + 0), _320.Load4(vi * 96 + 16), _320.Load4(vi * 96 + 32), _320.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _332);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _350 = abs(uv - 0.5f.xx);
    bool _353 = any(bool2(_350.x > 0.5f.xx.x, _350.y > 0.5f.xx.y));
    bool _360;
    if (!_353)
    {
        _360 = c.z > 1.0f;
    }
    else
    {
        _360 = _353;
    }
    if (_360)
    {
        return wide;
    }
    float4 r = asfloat(_320.Load4(vi * 96 + 64));
    float t = _75_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_75_f.aoParams.y > 0.75f)
    {
        float3 _417 = float3(uv, c.z);
        float _428 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _417.xy, _417.z), fade * asfloat(_203.Load(li * 80 + 60))));
        return _428;
    }
    float s = 0.0f;
    float3 _444 = float3(uv + ((-0.5f).xx * t), c.z);
    s += tAtlas.SampleCmp(cmp, _444.xy, _444.z);
    float3 _460 = float3(uv + (float2(0.5f, -0.5f) * t), c.z);
    s += tAtlas.SampleCmp(cmp, _460.xy, _460.z);
    float3 _477 = float3(uv + (float2(-0.5f, 0.5f) * t), c.z);
    s += tAtlas.SampleCmp(cmp, _477.xy, _477.z);
    float3 _493 = float3(uv + (0.5f.xx * t), c.z);
    s += tAtlas.SampleCmp(cmp, _493.xy, _493.z);
    float _507 = lerp(wide, s * 0.25f, fade * asfloat(_203.Load(li * 80 + 60)));
    return _507;
}

float spotAttenuation(float cosAngle, float cosOuter, float invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate(param);
    return t * t;
}

void frag_main()
{
    uint mi = _516.Load(vInstance * 160 + 128);
    uint flags = _528.Load(mi * 96 + 80);
    uint uvSets = _528.Load(mi * 96 + 84);
    uint2 flagsZW = _528.Load4(mi * 96 + 80).zw;
    float4 xf = asfloat(_528.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _579 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_579.x ? uv1.x : uv0.x, _579.y ? uv1.y : uv0.y)) * asfloat(_528.Load4(mi * 96 + 0));
    float _591_tmp = tBase.CalculateLevelOfDetail(smp, uv0);
    float2 _591 = _591_tmp.xx;
    base.w *= (1.0f + (0.0599999986588954925537109375f * max(0.0f, _591.x)));
    float _615_tmp = tBase.CalculateLevelOfDetail(smp, uv0);
    float2 _615 = _615_tmp.xx;
    float param = _615.x * 0.5f;
    float param_1 = ((base.w - asfloat(_528.Load(mi * 96 + 52))) / max(fwidth(base.w), 0.300000011920928955078125f + (0.550000011920928955078125f * saturate(param)))) + 0.5f;
    float cover = saturate(param_1);
    if (cover < 0.0199999995529651641845703125f)
    {
        discard;
    }
    float4 mr = asfloat(_528.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_528.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _674 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_674.x ? uv1.x : uv0.x, _674.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 Ng = N;
    float3 toEye = _75_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    if (((flags & 8u) != 0u) && true)
    {
        bool2 _731 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.SampleBias(smp, float2(_731.x ? uv1.x : uv0.x, _731.y ? uv1.y : uv0.y), 0.89999997615814208984375f).xyz * 2.0f) - 1.0f.xxx;
        bool2 _749 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float _751_tmp = tNormal.CalculateLevelOfDetail(smp, float2(_749.x ? uv1.x : uv0.x, _749.y ? uv1.y : uv0.y));
        float2 _751 = _751_tmp.xx;
        float param_2 = 1.5f - _751.x;
        float3 _757 = nt;
        float2 _759 = _757.xy * (0.75f * saturate(param_2));
        nt.x = _759.x;
        nt.y = _759.y;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _775 = nt;
        float2 _777 = _775.xy * mr.w;
        nt.x = _777.x;
        nt.y = _777.y;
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
    float kVar = asfloat(_528.Load(mi * 96 + 56));
    float kShine = asfloat(_528.Load(mi * 96 + 60));
    float kTips = asfloat(flagsZW.x);
    float kDeep = asfloat(flagsZW.y);
    float id = 0.5f;
    float gap = 0.0f;
    float r = mr.y;
    bool close_ = dist < 5.0f;
    bool _877;
    if (close_)
    {
        _877 = (flags & 129u) != 0u;
    }
    else
    {
        _877 = close_;
    }
    if (_877)
    {
        bool2 _891 = (((uvSets >> 2u) & 1u) != 0u).xx;
        float3 q = tMetal.SampleBias(smp, float2(_891.x ? uv1.x : uv0.x, _891.y ? uv1.y : uv0.y), 0.699999988079071044921875f).xyz;
        id = q.x;
        r *= q.y;
        gap = q.z;
    }
    bool known = (vUV1.x + vUV1.y) > 0.001000000047497451305389404296875f;
    float _914;
    if (known)
    {
        _914 = vUV1.x;
    }
    else
    {
        _914 = 0.5f;
    }
    float along = _914;
    float _923;
    if (known)
    {
        _923 = vUV1.y;
    }
    else
    {
        _923 = 0.0f;
    }
    float deep = _923;
    float rnd = (id - 0.5f) * kVar;
    float3 _939;
    if (known)
    {
        float param_3 = along + (rnd * 0.119999997317790985107421875f);
        _939 = lerp(em.xyz / max(asfloat(_528.Load4(mi * 96 + 0)).xyz, 0.0500000007450580596923828125f.xxx), float3(1.85000002384185791015625f, 1.940000057220458984375f, 2.019999980926513671875f), saturate(param_3).xxx);
    }
    else
    {
        _939 = 1.0f.xxx;
    }
    float3 hair = base.xyz * _939;
    hair *= (lerp(1.0f.xxx, float3(1.07000005245208740234375f, 0.949999988079071044921875f, 0.959999978542327880859375f), rnd.xxx) * (1.0f + (0.550000011920928955078125f * rnd)));
    float _991;
    if (known)
    {
        _991 = 0.180000007152557373046875f * (1.0f - smoothstep(0.0199999995529651641845703125f, 0.2199999988079071044921875f, along));
    }
    else
    {
        _991 = 0.0f;
    }
    float shade = 1.0f - (kDeep * max(max(gap * 0.85000002384185791015625f, deep * 0.300000011920928955078125f), _991));
    float3 S = normalize(cross(N, vTangent.xyz)) * vTangent.w;
    float SoV = dot(S, V);
    float param_4 = dot(N, V);
    float NoV = saturate(param_4);
    float fr = 1.0f - NoV;
    float jit = (rnd * 0.300000011920928955078125f) + (((base.y - 0.300000011920928955078125f) * 0.180000007152557373046875f) * (1.0f - kVar));
    fr *= fr;
    fr *= fr;
    r = clamp(r, 0.1500000059604644775390625f, 1.0f);
    float w1 = 0.04500000178813934326171875f + (0.100000001490116119384765625f * r);
    float w2 = 0.10999999940395355224609375f + (0.23999999463558197021484375f * r);
    float k1 = 1.0f / (w1 * w1);
    float k2 = 1.0f / (w2 * w2);
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    float3 tint1 = lerp(1.0f.xxx, hair * (1.0f / max(max(hair.x, hair.y), max(hair.z, 0.0500000007450580596923828125f))), 0.62000000476837158203125f.xxx);
    float3 tint2 = hair * (0.75f.xxx + (hair * 0.89999997615814208984375f));
    float _1100;
    if (known)
    {
        _1100 = smoothstep(0.039999999105930328369140625f, 0.2599999904632568359375f, along);
    }
    else
    {
        _1100 = 1.0f;
    }
    float g1 = (0.02999999932944774627685546875f + (0.0949999988079071044921875f * kShine)) * _1100;
    float g2 = 0.0599999986588954925537109375f + (0.119999997317790985107421875f * kShine);
    for (uint i = 0u; i < min(_75_f.counts.x, 2u); i++)
    {
        float3 L = -asfloat(_203.Load4(i * 80 + 16)).xyz;
        float NoL = dot(N, L);
        float VoL = dot(V, L);
        float SoL = dot(S, L);
        uint param_5 = i;
        float3 param_6 = Ng;
        float sh = sunShadow(param_5, param_6);
        float param_7 = (NoL * 0.64999997615814208984375f) + 0.3499999940395355224609375f;
        float param_8 = 1.0f - (SoL * SoL);
        float wrap = saturate(param_7) * (0.550000011920928955078125f + (0.449999988079071044921875f * sqrt(saturate(param_8))));
        float param_9 = -VoL;
        float back = saturate(param_9);
        back *= back;
        float il = rsqrt(max(2.0f + (2.0f * VoL), 0.0199999995529651641845703125f));
        float SoH = (SoL + SoV) * il;
        float NoH = (NoL + dot(N, V)) * il;
        float a = SoH - (NoH * (0.100000001490116119384765625f + jit));
        a = exp2(((-a) * a) * k1);
        float3 rad = asfloat(_203.Load4(i * 80 + 32)).xyz * sh;
        float b = 0.0f;
        if (close_)
        {
            b = SoH + (NoH * (0.1500000059604644775390625f - jit));
            b = exp2(((-b) * b) * k2) * (0.699999988079071044921875f + (0.60000002384185791015625f * id));
        }
        spec += ((rad * (wrap * shade)) * ((tint1 * (a * g1)) + (tint2 * (b * g2))));
        lit += (rad * (((wrap * lerp(1.0f, shade, 0.64999997615814208984375f)) + (back * (0.100000001490116119384765625f + (0.5f * fr)))) * 0.3183098733425140380859375f));
        if ((close_ && (kTips > 0.0f)) && (back > 0.0199999995529651641845703125f))
        {
            float thin_ = (kTips * smoothstep(0.3499999940395355224609375f, 1.0f, along)) * (1.0f - (0.800000011920928955078125f * max(deep, gap)));
            if (thin_ > 0.00999999977648258209228515625f)
            {
                uint param_10 = i;
                float3 param_11 = L * 5.0f;
                lit += ((asfloat(_203.Load4(i * 80 + 32)).xyz * (0.4000000059604644775390625f.xxx + (hair * 0.89999997615814208984375f))) * (((sunShadow(param_10, param_11) * back) * thin_) * 0.75f));
            }
        }
    }
    uint n = _516.Load(vInstance * 160 + 136) & 255u;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (_516.Load(vInstance * 160 + (k >> uint(2)) * 4 + 144) >> ((k & 3u) * 8u)) & 255u;
        float3 d = asfloat(_203.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d, d);
        float rg = asfloat(_203.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        d *= rsqrt(d2);
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float att = (w * w) / (d2 + 1.0f);
        if (uint(asfloat(_203.Load(li * 80 + 28))) == 2u)
        {
            float param_12 = dot(-d, asfloat(_203.Load4(li * 80 + 16)).xyz);
            float param_13 = asfloat(_203.Load(li * 80 + 48));
            float param_14 = asfloat(_203.Load(li * 80 + 52));
            att *= spotAttenuation(param_12, param_13, param_14);
        }
        float3 c = asfloat(_203.Load4(li * 80 + 32)).xyz * att;
        float param_15 = dot(N, d);
        lit += (c * (((0.25f + (0.75f * saturate(param_15))) * lerp(1.0f, shade, 0.64999997615814208984375f)) * 0.3183098733425140380859375f));
        if (close_)
        {
            float il_1 = rsqrt(max(2.0f + (2.0f * dot(V, d)), 0.0199999995529651641845703125f));
            float a_1 = (((dot(S, d) + SoV) * il_1) - 0.100000001490116119384765625f) - jit;
            float param_16 = dot(N, d) + 0.300000011920928955078125f;
            spec += (c * (((tint1 * g1) + (tint2 * g2)) * ((exp2(((-a_1) * a_1) * k1) * saturate(param_16)) * shade)));
        }
    }
    float3 amb = lerp(_75_f.groundColor.xyz, _75_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _75_f.skyZenith.w;
    if (!gl_FrontFacing)
    {
        float param_17 = ((-1.39999997615814208984375f) * N.y) - 0.100000001490116119384765625f;
        amb = lerp(amb, _75_f.skyHorizon.xyz * (1.7999999523162841796875f * _75_f.skyZenith.w), saturate(param_17).xxx);
    }
    float3 rim = ((amb * 0.3499999940395355224609375f) + (_75_f.aoParams.w * 1.5f).xxx) * ((fr * (0.60000002384185791015625f + (0.4000000059604644775390625f * N.y))) * shade);
    if (_75_f.counts.x > 0u)
    {
        float3 toSun = -asfloat(_203.Load4(16)).xyz;
        float param_18 = 0.449999988079071044921875f + dot(N, toSun);
        float param_19 = 0.60000002384185791015625f - dot(V, toSun);
        rim += (asfloat(_203.Load4(32)).xyz * (((fr * saturate(param_18)) * (0.4000000059604644775390625f + (0.60000002384185791015625f * saturate(param_19)))) * 0.300000011920928955078125f));
    }
    float il_2 = rsqrt(2.0f + (2.0f * abs(V.y)));
    float ring = ((S.y + SoV) * il_2) + (((N.y + NoV) * il_2) * (0.100000001490116119384765625f - jit));
    ring = exp2((((-ring) * ring) * k2) * 0.699999988079071044921875f);
    float3 col = ((hair * (lit + (amb * (0.300000011920928955078125f + (0.699999988079071044921875f * shade))))) + spec) + (((amb * ((ring * shade) * (0.1599999964237213134765625f + (0.3400000035762786865234375f * kShine)))) + rim) * hair);
    float dens = _75_f.fogColor.w;
    float fd = dist - _75_f.fogParams.z;
    if ((dens > 0.0f) && (fd > 0.0f))
    {
        float k_1 = max(_75_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _75_f.cameraPos.y - _75_f.fogParams.y;
        float dh = k_1 * (vWorldPos.y - _75_f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1694;
        if (abs(dh) > 0.001000000047497451305389404296875f)
        {
            _1694 = (e0 * (1.0f - exp(-dh))) / dh;
        }
        else
        {
            _1694 = e0;
        }
        float fh = _1694;
        float amount = min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _75_f.fogParams.w);
        float param_20 = -dot(V, _75_f.sunDir.xyz);
        float s = saturate(param_20);
        s *= s;
        s *= s;
        s *= s;
        col = lerp(col, (_75_f.fogColor.xyz + ((_75_f.sunColor.xyz * s) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
    }
    alpha = cover;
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
