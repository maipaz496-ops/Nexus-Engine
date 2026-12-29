// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene_lite.frag NX_CHAR NX_FOLK. Do not edit.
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
    FrameUniforms _90_f : packoffset(c0);
};

ByteAddressBuffer _218 : register(t5, space1);
ByteAddressBuffer _335 : register(t6, space1);
ByteAddressBuffer _823 : register(t2, space1);
ByteAddressBuffer _835 : register(t3, space1);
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
    if (_90_f.aoParams.z <= 0.0f)
    {
        return 1.0f;
    }
    float3 p = (vWorldPos + (_90_f.sunDir.xyz * 1.10000002384185791015625f)) + (N * 0.25f);
    float2 uv = (p.xz * _90_f.aoParams.z) + 0.5f.xx;
    float2 _131 = abs(uv - 0.5f.xx);
    if (any(bool2(_131.x > 0.499000012874603271484375f.xx.x, _131.y > 0.499000012874603271484375f.xx.y)))
    {
        return 1.0f;
    }
    float4 m = tSunMap.SampleLevel(smp, uv, 0.0f);
    float y = p.y - ((m.w * 128.0f) - 16.0f);
    float4 _167 = m;
    float3 _169 = _167.xyz * 40.0f;
    m.x = _169.x;
    m.y = _169.y;
    m.z = _169.z;
    float _208 = smoothstep(m.x - 0.5f, m.x + 0.100000001490116119384765625f, y) * (1.0f - ((0.819999992847442626953125f * smoothstep(m.y - 0.60000002384185791015625f, m.y + 0.5f, y)) * smoothstep(m.z + 0.60000002384185791015625f, m.z - 0.5f, y)));
    return _208;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float sunShadow(uint li, float3 N)
{
    int first = int(asfloat(_218.Load(li * 80 + 44)));
    uint count = uint(asfloat(_218.Load(li * 80 + 72)));
    float _234;
    if (li == 0u)
    {
        float3 param = N;
        _234 = sunFar(param);
    }
    else
    {
        _234 = 1.0f;
    }
    float wide = _234;
    bool _246 = (first < 0) || (count == 0u);
    bool _255;
    if (!_246)
    {
        _255 = _90_f.counts.z == 0u;
    }
    else
    {
        _255 = _246;
    }
    if (_255)
    {
        return wide;
    }
    float param_1 = (_90_f.shadowParams.w - vViewDepth) / (_90_f.shadowParams.w * 0.300000011920928955078125f);
    float fade = saturate(param_1);
    if (fade <= 0.0f)
    {
        return wide;
    }
    float2 param_2 = gl_FragCoord.xy;
    float zd = vViewDepth * (0.930000007152557373046875f + (0.14000000059604644775390625f * ign(param_2)));
    uint vi = uint(first);
    bool _298 = count > 1u;
    bool _306;
    if (_298)
    {
        _306 = zd > _90_f.cascadeSplits.x;
    }
    else
    {
        _306 = _298;
    }
    if (_306)
    {
        vi++;
    }
    bool _313 = count > 2u;
    bool _320;
    if (_313)
    {
        _320 = zd > _90_f.cascadeSplits.y;
    }
    else
    {
        _320 = _313;
    }
    if (_320)
    {
        vi++;
    }
    float3 P = vWorldPos + (N * ((asfloat(_218.Load(li * 80 + 64)) * asfloat(_335.Load(vi * 96 + 80))) * 1.0f));
    float4x4 _347 = asfloat(uint4x4(_335.Load4(vi * 96 + 0), _335.Load4(vi * 96 + 16), _335.Load4(vi * 96 + 32), _335.Load4(vi * 96 + 48)));
    float4 c = mul(float4(P, 1.0f), _347);
    float2 uv = (c.xy * float2(0.5f, -0.5f)) + 0.5f.xx;
    float2 _365 = abs(uv - 0.5f.xx);
    bool _368 = any(bool2(_365.x > 0.5f.xx.x, _365.y > 0.5f.xx.y));
    bool _375;
    if (!_368)
    {
        _375 = c.z > 1.0f;
    }
    else
    {
        _375 = _368;
    }
    if (_375)
    {
        return wide;
    }
    float4 r = asfloat(_335.Load4(vi * 96 + 64));
    float t = _90_f.shadowParams.x;
    uv = clamp(r.xy + (uv * r.zw), r.xy + (2.0f * t).xx, (r.xy + r.zw) - (2.0f * t).xx);
    if (_90_f.aoParams.y > 0.75f)
    {
        float3 _432 = float3(uv, c.z);
        float _443 = min(wide, lerp(1.0f, tAtlas.SampleCmp(cmp, _432.xy, _432.z), fade * asfloat(_218.Load(li * 80 + 60))));
        return _443;
    }
    float2 param_3 = gl_FragCoord.xy;
    float turn = 6.283185482025146484375f * ign(param_3);
    float ct = cos(turn);
    float st = sin(turn);
    float far_ = 0.0f;
    float hits = 0.0f;
    float texelW = max(asfloat(_335.Load(vi * 96 + 80)), 9.9999997473787516355514526367188e-05f);
    float range = 1.0f / max(length(float3(asfloat(_335.Load(vi * 96 + 8)), asfloat(_335.Load(vi * 96 + 24)), asfloat(_335.Load(vi * 96 + 40)))), 9.9999999747524270787835121154785e-07f);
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
        float3 _686 = float3(clamp(uv + (o_1 * soft), lo, hi), c.z);
        s2 += tAtlas.SampleCmp(cmp, _686.xy, _686.z);
    }
    float _703 = min(wide, lerp(1.0f, s2 / 24.0f, fade * asfloat(_218.Load(li * 80 + 60))));
    return _703;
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
    float3 _814 = lerp(_90_f.groundColor.xyz, lerp(_90_f.skyHorizon.xyz, _90_f.skyZenith.xyz, saturate(param).xxx), saturate(param_1).xxx) * _90_f.skyZenith.w;
    return _814;
}

void frag_main()
{
    uint mi = _823.Load(vInstance * 160 + 128);
    uint flags = _835.Load(mi * 96 + 80);
    uint uvSets = _835.Load(mi * 96 + 84);
    float4 xf = asfloat(_835.Load4(mi * 96 + 64));
    float2 uv0 = (vUV * xf.xy) + xf.zw;
    float2 uv1 = (vUV1 * xf.xy) + xf.zw;
    bool2 _878 = (((uvSets >> 0u) & 1u) != 0u).xx;
    float4 base = tBase.Sample(smp, float2(_878.x ? uv1.x : uv0.x, _878.y ? uv1.y : uv0.y)) * asfloat(_835.Load4(mi * 96 + 0));
    float4 mr = asfloat(_835.Load4(mi * 96 + 32));
    float metallic = mr.x;
    float rough = mr.y;
    float3 emissive = 0.0f.xxx;
    float4 em = asfloat(_835.Load4(mi * 96 + 16));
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
    float3 toEye = _90_f.cameraPos.xyz - vWorldPos;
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
    bool2 _1080 = (((uvSets >> 2u) & 1u) != 0u).xx;
    float3 mk = tMetal.Sample(smp, float2(_1080.x ? uv1.x : uv0.x, _1080.y ? uv1.y : uv0.y)).xyz;
    float param = (min(mk.x, mk.z) - 0.3499999940395355224609375f) * 3.0f;
    float eye = saturate(param);
    float skin = mk.x * (1.0f - eye);
    float strand = mk.z * (1.0f - eye);
    float param_1 = (1.0f - mk.x) - mk.z;
    float cloth = saturate(param_1);
    rough = clamp((mk.y + turn) + (0.070000000298023223876953125f * skin), 0.100000001490116119384765625f, 1.0f);
    bool close_ = dist < 7.0f;
    if (eye > 0.5f)
    {
        N = Ng;
    }
    if ((cloth > 0.5f) && (dist < 5.0f))
    {
        float param_2 = 1.39999997615814208984375f - (dist * 0.300000011920928955078125f);
        float2 w = ((tEmissive.Sample(smp, vUV * 72.0f).xy * 2.0f) - 1.0f.xx) * (0.3400000035762786865234375f * saturate(param_2));
        float3 Tg = normalize(vTangent.xyz - (N * dot(N, vTangent.xyz)));
        N = normalize((N + (Tg * w.x)) + (cross(N, Tg) * (vTangent.w * w.y)));
    }
    float param_3 = dot(N, V);
    float NoV = saturate(param_3);
    float fr = 1.0f - NoV;
    float edge = fr * fr;
    fr = edge * edge;
    float3 S = (normalize(cross(Ng, vTangent.xyz)) * vTangent.w) + (N * 0.0f);
    float3 lit = 0.0f.xxx;
    float3 spec = 0.0f.xxx;
    float3 f0 = lerp(0.039999999105930328369140625f, 0.02999999932944774627685546875f, skin).xxx;
    float SoV = dot(S, V);
    float jit = (base.y - 0.300000011920928955078125f) * 0.2199999988079071044921875f;
    float3 w_1 = (float3(0.2599999904632568359375f, 0.100000001490116119384765625f, 0.0599999986588954925537109375f) * skin) + ((0.180000007152557373046875f * cloth) + (0.3499999940395355224609375f * strand)).xxx;
    float3 tone = base.xyz * (1.0f / max(max(base.x, base.y), max(base.z, 0.0599999986588954925537109375f)));
    for (uint i = 0u; i < min(_90_f.counts.x, 2u); i++)
    {
        float3 L = -asfloat(_218.Load4(i * 80 + 16)).xyz;
        float NoL = dot(N, L);
        if (NoL <= (-0.36000001430511474609375f))
        {
            continue;
        }
        uint param_4 = i;
        float3 param_5 = Ng;
        float sh = sunShadow(param_4, param_5) * lerp(1.0f, smoothstep(-0.14000000059604644775390625f, 0.300000011920928955078125f, dot(Ng, L)), skin);
        float3 c = asfloat(_218.Load4(i * 80 + 32)).xyz;
        float3 param_6 = (NoL.xxx + w_1) / (1.0f.xxx + w_1);
        lit += (((c * saturate(param_6)) * float3(lerp(sh, sqrt(sh), 0.5f * skin), sh, sh)) * 0.3183098733425140380859375f);
        float param_7 = -dot(V, L);
        float back = saturate(param_7);
        spec += (c * (((sh * back) * fr) * 0.300000011920928955078125f));
        float3 H = normalize(V + L);
        float param_8 = dot(N, H);
        float NoH = saturate(param_8);
        float param_9 = dot(V, H);
        float VoH = saturate(param_9);
        float q = 1.0f - VoH;
        float q2 = q * q;
        if (strand > 0.5f)
        {
            float SoH = dot(S, H);
            float a = SoH - (NoH * (0.0900000035762786865234375f + jit));
            float b = SoH + (NoH * (0.14000000059604644775390625f - jit));
            float param_10 = (NoL * 0.64999997615814208984375f) + 0.3499999940395355224609375f;
            spec += ((c * (sh * saturate(param_10))) * ((lerp(1.0f.xxx, tone, 0.60000002384185791015625f.xxx) * (0.085000000894069671630859375f * exp2(((-a) * a) * 85.0f))) + (base.xyz * (0.1599999964237213134765625f * exp2(((-b) * b) * 22.0f)))));
            continue;
        }
        if (NoL <= 0.0f)
        {
            continue;
        }
        float3 rad = c * (NoL * sh);
        float a_1 = max(rough * rough, 0.00999999977648258209228515625f);
        float d = ((((NoH * a_1) * a_1) - NoH) * NoH) + 1.0f;
        spec += (((f0 + ((1.0f.xxx - f0) * ((q2 * q2) * q))) * min((((a_1 * a_1) / ((3.1415927410125732421875f * d) * d)) * 0.25f) / lerp(NoL * NoV, 1.0f, 0.25f + (0.75f * rough)), 48.0f)) * rad);
        if ((skin > 0.5f) && close_)
        {
            a_1 = 0.085000000894069671630859375f + turn;
            d = ((((NoH * a_1) * a_1) - NoH) * NoH) + 1.0f;
            float param_11 = 1.5f - (2.0f * rough);
            spec += (rad * ((0.008000000379979610443115234375f * saturate(param_11)) * min((a_1 * a_1) / ((3.1415927410125732421875f * d) * d), 10.0f)));
        }
        spec += (rad * ((0.0500000007450580596923828125f.xxx + (base.xyz * 0.300000011920928955078125f)) * (cloth * edge)));
    }
    uint n = _823.Load(vInstance * 160 + 136) & 255u;
    for (uint k = 0u; k < n; k++)
    {
        uint li = (_823.Load(vInstance * 160 + (k >> uint(2)) * 4 + 144) >> ((k & 3u) * 8u)) & 255u;
        float3 d_1 = asfloat(_218.Load4(li * 80 + 0)).xyz - vWorldPos;
        float d2 = dot(d_1, d_1);
        float rg = asfloat(_218.Load(li * 80 + 12));
        if (d2 >= (rg * rg))
        {
            continue;
        }
        float x = d2 / (rg * rg);
        float w2 = 1.0f - (x * x);
        float param_12 = 0.1500000059604644775390625f + ((0.85000002384185791015625f * dot(N, d_1)) * rsqrt(d2));
        float att = ((w2 * w2) / (d2 + 1.0f)) * saturate(param_12);
        if (uint(asfloat(_218.Load(li * 80 + 28))) == 2u)
        {
            float param_13 = dot((-d_1) * rsqrt(d2), asfloat(_218.Load4(li * 80 + 16)).xyz);
            float param_14 = asfloat(_218.Load(li * 80 + 48));
            float param_15 = asfloat(_218.Load(li * 80 + 52));
            att *= spotAttenuation(param_13, param_14, param_15);
        }
        lit += (asfloat(_218.Load4(li * 80 + 32)).xyz * (att * 0.3183098733425140380859375f));
    }
    float3 amb = lerp(_90_f.groundColor.xyz, _90_f.skyHorizon.xyz, (0.5f + (0.5f * N.y)).xxx) * _90_f.skyZenith.w;
    float3 R = reflect(-V, N);
    float3 rim = ((amb * 0.3499999940395355224609375f) + (_90_f.aoParams.w * 1.5f).xxx) * (fr * (0.60000002384185791015625f + (0.4000000059604644775390625f * N.y)));
    float param_16 = 1.0f - (2.0f * lit.y);
    amb += ((_90_f.aoParams.w * (0.3499999940395355224609375f + (0.64999997615814208984375f * NoV))) * saturate(param_16)).xxx;
    amb *= lerp(1.0f.xxx, float3(1.03999996185302734375f, 0.9900000095367431640625f, 0.9700000286102294921875f), skin.xxx);
    float3 col = (((base.xyz * (lit + amb)) + spec) + (amb * ((0.0500000007450580596923828125f.xxx + (base.xyz * 0.4000000059604644775390625f)) * (cloth * edge)))) + (rim * (0.3499999940395355224609375f.xxx + (base.xyz * 0.64999997615814208984375f)));
    if (strand > 0.5f)
    {
        float il = rsqrt(2.0f + (2.0f * abs(V.y)));
        float ring = ((S.y + SoV) * il) + (((N.y + NoV) * il) * (0.100000001490116119384765625f - jit));
        col += ((amb * base.xyz) * (0.449999988079071044921875f * exp2(((-ring) * ring) * 16.0f)));
    }
    else
    {
        if (eye > 0.5f)
        {
            float param_17 = dot(R, -_90_f.sunDir.xyz);
            float sun = saturate(param_17);
            sun *= sun;
            sun *= sun;
            sun *= sun;
            sun *= sun;
            float3 param_18 = R;
            col = ((col * 0.920000016689300537109375f) + (skyAt(param_18) * (0.0500000007450580596923828125f + (0.60000002384185791015625f * fr)))) + (_90_f.sunColor.xyz * ((0.3499999940395355224609375f * sun) * sun));
        }
        else
        {
            float3 param_19 = R;
            col += (skyAt(param_19) * (((f0.x + (((1.0f - f0.x) * fr) * 0.5f)) * (1.0f - rough)) * (0.699999988079071044921875f + (0.5f * skin))));
        }
    }
    float dens = _90_f.fogColor.w;
    float fd = dist - _90_f.fogParams.z;
    if ((dens > 0.0f) && (fd > 0.0f))
    {
        float k_1 = max(_90_f.fogParams.x, 9.9999997473787516355514526367188e-05f);
        float h0 = _90_f.cameraPos.y - _90_f.fogParams.y;
        float dh = k_1 * (vWorldPos.y - _90_f.cameraPos.y);
        float e0 = exp((-k_1) * h0);
        float _1930;
        if (abs(dh) > 0.001000000047497451305389404296875f)
        {
            _1930 = (e0 * (1.0f - exp(-dh))) / dh;
        }
        else
        {
            _1930 = e0;
        }
        float fh = _1930;
        float amount = min(1.0f - exp(((-dens) * fd) * max(fh, 0.0f)), _90_f.fogParams.w);
        float param_20 = -dot(V, _90_f.sunDir.xyz);
        float s = saturate(param_20);
        s *= s;
        s *= s;
        s *= s;
        col = lerp(col, (_90_f.fogColor.xyz + ((_90_f.sunColor.xyz * s) * 0.1500000059604644775390625f)) * alpha, amount.xxx);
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
