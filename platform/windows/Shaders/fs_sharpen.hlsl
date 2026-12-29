// Made by tools/shaders/build_hlsl.py from shaders/glsl/sharpen.frag . Do not edit.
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
    FrameUniforms _35_f : packoffset(c0);
};

Texture2D<float4> tTex : register(t0, space2);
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

float3 saturate(float3 x)
{
    return clamp(x, 0.0f.xxx, 1.0f.xxx);
}

void frag_main()
{
    float2 t = _35_f.renderParams.xy;
    float4 c = tTex.Sample(smp, vUV);
    float3 n = ((tTex.Sample(smp, vUV + float2(0.0f, -t.y)).xyz + tTex.Sample(smp, vUV + float2(0.0f, t.y)).xyz) + tTex.Sample(smp, vUV + float2(-t.x, 0.0f)).xyz) + tTex.Sample(smp, vUV + float2(t.x, 0.0f)).xyz;
    float3 param = c.xyz + (((c.xyz * 4.0f) - n) * 0.1500000059604644775390625f);
    float3 s = saturate(param);
    outColor = float4(s, dot(s, float3(0.2989999949932098388671875f, 0.58700001239776611328125f, 0.114000000059604644775390625f)));
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
