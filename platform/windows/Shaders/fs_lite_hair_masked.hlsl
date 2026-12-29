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
    FrameUniforms _77_f : packoffset(c0);
};

ByteAddressBuffer _205 : register(t5, space1);
ByteAddressBuffer _322 : register(t6, space1);
ByteAddressBuffer _778 : register(t2, space1);
ByteAddressBuffer _790 : register(t3, space1);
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
    if (_77_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_77_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _77_f.aoParams.z) + 0.5f.xx;
    float2 _118 = abs(uv - 0.5f.xx);
    if (any(bool2(_118.x > 0.499000012874603271484375f.xx.x, _118.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _154 = m;
    float3 _156 = _154.xyz * 40.0f;
    m.x = _156.x;
    m.y = _156.y;
    m.z = _156.z;
    float _195 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _195;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_205.Load(li * 80 + 44)));
    uint count = uint(asfloat(_205.Load(li * 80 + 72)));
    float _221;
    if (li == 0u)
    {
        float3 param = N;
        _221 = sunFar(param);
    }
    else
    {
        _221 = 1.0f;
    }
    float wide = _221;
    bool _233 = (first < 0) || (count == 0u);
    bool _242;
    if (!_233)
    {
        _242 = _77_f.counts.z == 0u;
    }
    else
    {
        _242 = _233;
    }
    if (_242)
    {
        return wide;
    }
    float param_1 = (_77_f.shadowParams.w - vViewDepth) / (_77_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _285 = count > 1u;
    bool _293;
    if (_285)
    {
        _293 = zd > _77_f.cascadeSplits.x;
    }
    else
    {
        _293 = _285;
    }
    if (_293)
    {
        vi++;
    }
    bool _300 = count > 2u;
    bool _307;
    if (_300)
    {
        _307 = zd > _77_f.cascadeSplits.y;
    }
    else
    {
        _307 = _300;
    }
    if (_307)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_205.Load(li * 80 + 64)) * asfloat(_322.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _334 = asfloat(uint4x4(_322.Load4(vi * 96 + 0), _322.Load4(vi * 96 + 16), _322.Load4(vi * 96 + 32), _322.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _334);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _352 = abs(uv - 0.5f.xx);
    bool _355 = any(bool2(_352.x > 0.5f.xx.x, _352.y > 0.5f.xx.y));
    bool _362;
    if (!_355)
    {
        _362 = c.z > 1.0f;
    }
    else
    {
        _362 = _355;
    }
    if (_362)
    {
        return wide;
    }
    float4 r = asfloat(_322.Load4(vi * 96 + 64));
    float t = _77_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_77_f.aoParams.y > 0.75f)
    {
        float3 _419 = float3(uv, c.z);
        float _430 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _419.xy, _419.z), fade * asfloat(_205.Load(li * 80 + 60))));
        return _430;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_322.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_322.Load(vi * 96 + 8)), asfloat(_322.Load(vi * 96 + 24)), asfloat(_322.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _673 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _673.xy, _673.z);
    }
    float _690 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_205.Load(li * 80 + 60))));
    return _690;
}

float spotAttenuation(float cosAngle, float cosOuter, float invDelta)
{
    float param = (cosAngle - cosOuter) * invDelta;
    float t = saturate(param);
    return t * t;
}

void frag_main()
{
    uint mi = _778.Load(vInstance * 160 + 128);
    uint flags = _790.Load(mi * 96 + 80);
    uint uvSets = _790.Load(mi * 96 + 84);
    uint2 flagsZW = _790.Load4(mi * 96 + 80).zw;
    float4 xf = asfloat(_790.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _841 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_841.x ? uv1.x : uv0.x, _841.y ? uv1.y : uv0.y)) * asfloat(_790.Load4(mi * 96 + 0));
    float _853_tmp = tBase.CalculateLevelOfDetail(smp, uv0);
    float2 _853 = _853_tmp.xx;
    base.w *= (1.0f + (0.0599999986588954925537109375f * max(0.0f, _853.x)));
    float _877_tmp = tBase.CalculateLevelOfDetail(smp, uv0);
    float2 _877 = _877_tmp.xx;
    float param = _877.x * 0.5f;
    float param_1 = ((base.w - asfloat(_790.Load(mi * 96 + 52))) / max(fwidth(base.w), 0.300000011920928955078125f + (0.550000011920928955078125f * saturate(param)))) + 0.5f;
    float cover = saturate(param_1);
    if (cover < 0.0199999995529651641845703125f)
    {
        discard;
    }
    float4 mr = asfloat(_790.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_790.Load4(mi * 96 + 16));
    if ((em.w * ((em.x + em.y) + em.z)) > 0.0f)
    {
        bool2 _936 = (((uvSets >> 5u) & 1u) != 0u).xx;
        emissive = (tEmissive.Sample(smp, float2(_936.x ? uv1.x : uv0.x, _936.y ? uv1.y : uv0.y)).xyz * em.xyz) * em.w;
    }
    float3 N = normalize(vNormal);
    if (!gl_FrontFacing)
    {
        N = -N;
    }
    float3 Ng = N;
    float3 toEye = _77_f.cameraPos.xyz - vWorldPos;
    float dist = length(toEye);
    float3 V = toEye / dist.xxx;
    if (((flags & 8u) != 0u) && true)
    {
        bool2 _993 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float3 nt = (tNormal.SampleBias(smp, float2(_993.x ? uv1.x : uv0.x, _993.y ? uv1.y : uv0.y), 0.89999997615814208984375f).xyz * 2.0f) - 1.0f.xxx;
        bool2 _1009 = (((uvSets >> 1u) & 1u) != 0u).xx;
        float _1011_tmp = tNormal.CalculateLevelOfDetail(smp, float2(_1009.x ? uv1.x : uv0.x, _1009.y ? uv1.y : uv0.y));
        float2 _1011 = _1011_tmp.xx;
        float param_2 = 1.5f - _1011.x;
        float3 _1017 = nt;
        float2 _1019 = _1017.xy * (0.75f * saturate(param_2));
        nt.x = _1019.x;
        nt.y = _1019.y;
        if ((flags & 2u) == 0u)
        {
            nt.y = -nt.y;
        }
        float3 _1035 = nt;
        float2 _1037 = _1035.xy * mr.w;
        nt.x = _1037.x;
        nt.y = _1037.y;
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
    float kVar = asfloat(_790.Load(mi * 96 + 56));
    float kShine = asfloat(_790.Load(mi * 96 + 60));
    float kTips = asfloat(flagsZW.x);
    float kDeep = asfloat(flagsZW.y);
    float id = 0.5f;
    float gap = 0.0f;
    float r = mr.y;
    bool close_ = dist < 5.0f;
    bool _1137;
    if (close_)
    {
        _1137 = (flags & 129u) != 0u;
    }
    else
    {
        _1137 = close_;
    }
    if (_1137)
    {
        bool2 _1151 = (((uvSets >> 2u) & 1u) != 0u).xx;
        float3 q = tMetal.SampleBias(smp, float2(_1151.x ? uv1.x : uv0.x, _1151.y ? uv1.y : uv0.y), 0.699999988079071044921875f).xyz;
        id = q.x;
        r *= q.y;
        gap = q.z;
    }
    bool known = (vUV1.x + vUV1.y) > 0.001000000047497451305389404296875f;
    float _1174;
    if (known)
    {
        _1174 = vUV1.x;
    }
    else
    {
        _1174 = 0.5f;
    }
    float along = _1174;
    float _1183;
    if (known)
    {
        _1183 = vUV1.y;
    }
    else
    {
        _1183 = 0.0f;
    }
    float deep = _1183;
    float rnd = (id - 0.5f) * kVar;
    float3 _1199;
    if (known)
    {
        float param_3 = along + (rnd * 0.119999997317790985107421875f);
        _1199 = lerp(em.xyz / max(asfloat(_790.Load4(mi * 96 + 0)).xyz, 0.0500000007450580596923828125f.xxx), float3(1.85000002384185791015625f, 1.940000057220458984375f, 2.019999980926513671875f), saturate(param_3).xxx);
    }
    else
    {
        _1199 = 1.0f.xxx;
    }
    float3 hair = base.xyz * _1199;
    hair *= (lerp(1.0f.xxx, float3(1.07000005245208740234375f, 0.949999988079071044921875f, 0.959999978542327880859375f), rnd.xxx) * (1.0f + (0.550000011920928955078125f * rnd)));
    float _1251;
    if (known)
    {
        _1251 = 0.180000007152557373046875f * (1.0f - smoothstep(0.0199999995529651641845703125f, 0.2199999988079071044921875f, along));
    }
    else
    {
        _1251 = 0.0f;
    }
    float shade = 1.0f - (kDeep * max(max(gap * 0.85000002384185791015625f, deep * 0.300000011920928955078125f), _1251));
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
    float _1359;
    if (known)
    {
        _1359 = smoothstep(0.039999999105930328369140625f, 0.2599999904632568359375f, along);
    }
    else
    {
        _1359 = 1.0f;
    }
    float g1 = (0.02999999932944774627685546875f + (0.0949999988079071044921875f * kShine)) * _1359;
    float g2 = 0.0599999986588954925537109375f + (0.119999997317790985107421875f * kShine);
    for (uint i = 0u; i < min(_77_f.counts.x, 2u); i++)
    {
        float3 L = -asfloat(_205.Load4(i * 80 + 16)).xyz;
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
        float3 rad = asfloat(_205.Load4(i * 80 + 32)).xyz * sh;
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
                lit += ((asfloat(_205.Load4(i * 80 + 32)).xyz * (0.4000000059604644775390625f.xxx + (hair * 0.89999997615814208984375f))) * (((sunShadow(param_10, param_11) * back) * thin_) * 0.75f));
            }
        }
    }
    uint n = _778.Load(vInstance * 160 + 136) & 255u;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (_778.Load(vInstance * 160 + (k >> uint(2)) * 4 + 144) >> ((k & 3u) * 8u)) & 255u;
        float3 d = asfloat(_205.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d, d);
        float rg = asfloat(_205.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        d *= rsqrt(d2);
        float x = d2 / (rg * rg);
        float w = 1.0f - (x * x);
        float att = (w * w) / (d2 + 1.0f);
        if (uint(asfloat(_205.Load(li * 80 + 28))) == 2u)
        {
            float param_12 = dot(-d, asfloat(_205.Load4(li * 80 + 16)).xyz);
            float param_13 = asfloat(_205.Load(li * 80 + 48));
            float param_14 = asfloat(_205.Load(li * 80 + 52));
            att *= spotAttenuation(param_12, param_13, param_14);
        }
        float3 c = asfloat(_205.Load4(li * 80 + 32)).xyz * att;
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
    float3 amb = lerp(_77_f.groundColor.xyz, _77_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _77_f.skyZenith.w;
    if (!gl_FrontFacing)
    {
        float param_17 = ((-1.39999997615814208984375f) * N.y) - 0.100000001490116119384765625f;
        amb = lerp(amb, _77_f.skyHorizon.xyz * (1.7999999523162841796875f * _77_f.skyZenith.w), saturate(param_17).xxx);
    }
    float3 rim = ((amb * 0.3499999940395355224609375f) + (_77_f.aoParams.w * 1.5f).xxx) * ((fr * (0.60000002384185791015625f + (0.4000000059604644775390625f * N.y))) * shade);
    if (_77_f.counts.x > 0u)
    {
        float3 toSun = -asfloat(_205.Load4(16)).xyz;
        float param_18 = 0.449999988079071044921875f + dot(N, toSun);
        float param_19 = 0.60000002384185791015625f - dot(V, toSun);
        rim += (asfloat(_205.Load4(32)).xyz * (((fr * saturate(param_18)) * (0.4000000059604644775390625f + (0.60000002384185791015625f * saturate(param_19)))) * 0.300000011920928955078125f));
    }
    float il_2 = rsqrt(2.0f + (2.0f * abs(V.y)));
    float ring = ((S.y + SoV) * il_2) + (((N.y + NoV) * il_2) * (0.100000001490116119384765625f - jit));
    ring = exp2((((-ring) * ring) * k2) * 0.699999988079071044921875f);
    float3 col = ((hair * (lit + (amb * (0.300000011920928955078125f + (0.699999988079071044921875f * shade))))) + spec) + (((amb * ((ring * shade) * (0.1599999964237213134765625f + (0.3400000035762786865234375f * kShine)))) + rim) * hair);
    float dens = _77_f.fogColor.w;
    float fd = dist - _77_f.fogParams.z;
    if ((dens > 0.0f) && (fd > 0.0f))
    {
        float k_1 = max(_77_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _77_f.cameraPos.y - _77_f.fogParams.y;
        float dh = k_1 * (vWorldPos.y - _77_f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1950;
        if (abs(dh) > 0.001000000047497451305389404296875f)
        {
            _1950 = (e0 * (1.0f - exp(-dh))) / dh;
        }
        else
        {
            _1950 = e0;
        }
        float fh = _1950;
        float amount = min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _77_f.fogParams.w);
        float param_20 = -dot(V, _77_f.sunDir.xyz);
        float s = saturate(param_20);
        s *= s;
        s *= s;
        s *= s;
        col = lerp(col, (_77_f.fogColor.xyz + ((_77_f.sunColor.xyz * s) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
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
