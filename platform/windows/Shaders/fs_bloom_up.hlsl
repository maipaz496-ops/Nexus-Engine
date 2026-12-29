// Made by tools/shaders/build_hlsl.py from shaders/glsl/bloom.frag NX_UP. Do not edit.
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
Texture2D<float4> tCurrent : register(t1, space2);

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

void frag_main()
{
    float2 t = p_texel.xy;
    float2 param = vUV + float2(-t.x, -t.y);
    float2 param_1 = vUV + float2(t.x, -t.y);
    float2 param_2 = vUV + float2(-t.x, t.y);
    float2 param_3 = vUV + float2(t.x, t.y);
    float2 param_4 = vUV + float2(0.0f, -t.y);
    float2 param_5 = vUV + float2(0.0f, t.y);
    float2 param_6 = vUV + float2(-t.x, 0.0f);
    float2 param_7 = vUV + float2(t.x, 0.0f);
    float2 param_8 = vUV;
    float3 u = ((((S(param) + S(param_1)) + S(param_2)) + S(param_3)) + ((((S(param_4) + S(param_5)) + S(param_6)) + S(param_7)) * 2.0f)) + (S(param_8) * 4.0f);
    outColor = float4(lerp(tCurrent.Sample(smp, vUV).xyz, u / 16.0f.xxx, p_scatter.xxx), 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
