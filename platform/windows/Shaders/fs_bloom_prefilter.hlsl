// Made by tools/shaders/build_hlsl.py from shaders/glsl/bloom.frag NX_PREFILTER. Do not edit.
cbuffer NxBloomParams : register(b0, space1)
{
    float p_threshold : packoffset(c0);
    float p_knee : packoffset(c0.y);
    float p_scatter : packoffset(c0.z);
    float p_intensity : packoffset(c0.w);
    float4 p_texel : packoffset(c1);
};

Texture2D<float4> tSrc : register(t0, space2);
SamplerState smp : register(s0, space3);

static float2 vUV;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

float3 S(float2 uv)
{
    return tSrc.Sample(smp, uv).xyz;
}

float luminance(float3 c)
{
    return dot(c, float3(0.2125999927520751953125f, 0.715200006961822509765625f, 0.072200000286102294921875f));
}

float3 down13(float2 uv, float2 tx, bool karis)
{
    float2 param = uv + (tx * (-2.0f).xx);
    float3 a = S(param);
    float2 param_1 = uv + (tx * float2(0.0f, -2.0f));
    float3 b = S(param_1);
    float2 param_2 = uv + (tx * float2(2.0f, -2.0f));
    float3 c = S(param_2);
    float2 param_3 = uv + (tx * (-1.0f).xx);
    float3 d = S(param_3);
    float2 param_4 = uv + (tx * float2(1.0f, -1.0f));
    float3 e = S(param_4);
    float2 param_5 = uv + (tx * float2(-2.0f, 0.0f));
    float3 g = S(param_5);
    float2 param_6 = uv;
    float3 h = S(param_6);
    float2 param_7 = uv + (tx * float2(2.0f, 0.0f));
    float3 i = S(param_7);
    float2 param_8 = uv + (tx * float2(-1.0f, 1.0f));
    float3 j = S(param_8);
    float2 param_9 = uv + (tx * 1.0f.xx);
    float3 k = S(param_9);
    float2 param_10 = uv + (tx * float2(-2.0f, 2.0f));
    float3 l = S(param_10);
    float2 param_11 = uv + (tx * float2(0.0f, 2.0f));
    float3 m = S(param_11);
    float2 param_12 = uv + (tx * 2.0f.xx);
    float3 n = S(param_12);
    if (!karis)
    {
        return (((((((d + e) + j) + k) * 0.125f) + ((((a + b) + g) + h) * 0.03125f)) + ((((b + c) + h) + i) * 0.03125f)) + ((((g + h) + l) + m) * 0.03125f)) + ((((h + i) + m) + n) * 0.03125f);
    }
    float3 g0 = (((d + e) + j) + k) * 0.25f;
    float3 g1 = (((a + b) + g) + h) * 0.25f;
    float3 g2 = (((b + c) + h) + i) * 0.25f;
    float3 g3 = (((g + h) + l) + m) * 0.25f;
    float3 g4 = (((h + i) + m) + n) * 0.25f;
    float3 param_13 = g0;
    float w0 = 0.5f / (1.0f + luminance(param_13));
    float3 param_14 = g1;
    float w1 = 0.125f / (1.0f + luminance(param_14));
    float3 param_15 = g2;
    float w2 = 0.125f / (1.0f + luminance(param_15));
    float3 param_16 = g3;
    float w3 = 0.125f / (1.0f + luminance(param_16));
    float3 param_17 = g4;
    float w4 = 0.125f / (1.0f + luminance(param_17));
    return (((((g0 * w0) + (g1 * w1)) + (g2 * w2)) + (g3 * w3)) + (g4 * w4)) / ((((w0 + w1) + w2) + w3) + w4).xxx;
}

void frag_main()
{
    float2 param = vUV;
    float2 param_1 = p_texel.xy;
    bool param_2 = true;
    float _340;
    if (p_scatter < 0.0f)
    {
        _340 = -p_scatter;
    }
    else
    {
        _340 = 60000.0f;
    }
    float3 c = min(down13(param, param_1, param_2), _340.xxx);
    float br = max(c.x, max(c.y, c.z));
    float rq = clamp((br - p_threshold) + p_knee, 0.0f, 2.0f * p_knee);
    rq = (rq * rq) / ((4.0f * p_knee) + 9.9999997473787516355514526367188e-06f);
    outColor = float4((c * max(rq, br - p_threshold)) / max(br, 9.9999997473787516355514526367188e-06f).xxx, 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
