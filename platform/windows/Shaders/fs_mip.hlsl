// Made by tools/shaders/build_hlsl.py from shaders/glsl/mip.frag . Do not edit.
Texture2DArray<float4> tSrc : register(t0, space2);
SamplerState smp : register(s0, space3);

static float4 outColor;
static float2 vUV;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

void frag_main()
{
    outColor = tSrc.SampleLevel(smp, float3(vUV, 0.0f), 0.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
