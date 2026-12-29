// Made by tools/shaders/build_hlsl.py from shaders/glsl/dof.frag . Do not edit.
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
    FrameUniforms _40_f : packoffset(c0);
};

cbuffer NxDofParams : register(b0, space1)
{
    float p_focusDistance : packoffset(c0);
    float p_focusRange : packoffset(c0.y);
    float p_maxBlurPixels : packoffset(c0.z);
    float p_pad : packoffset(c0.w);
    float4 p_texel : packoffset(c1);
};

Texture2D<float4> tDepth : register(t1, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tColor : register(t0, space2);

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

float linearDepth(float depth)
{
    float4 v = mul(float4(0.0f, 0.0f, depth, 1.0f), _40_f.invProj);
    return (-v.z) / v.w;
}

float cocAt(float2 uv)
{
    float param = tDepth.Sample(smp, uv).x;
    return clamp((linearDepth(param) - p_focusDistance) / p_focusRange, -1.0f, 1.0f) * p_maxBlurPixels;
}

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

void frag_main()
{
    float2 param = vUV;
    float c0 = abs(cocAt(param));
    float3 sum = tColor.Sample(smp, vUV).xyz;
    float w = 1.0f;
    for (uint i = 0u; i < 24u; i++)
    {
        float r = sqrt((float(i) + 0.5f) / 24.0f) * p_maxBlurPixels;
        float a = float(i) * 2.3999631404876708984375f;
        float2 uv = vUV + ((float2(cos(a), sin(a)) * r) * p_texel.xy);
        float2 param_1 = uv;
        float cs = abs(cocAt(param_1));
        float param_2 = (min(cs, max(c0, cs * 0.5f)) - r) + 1.0f;
        float wt = saturate(param_2);
        sum += (tColor.Sample(smp, uv).xyz * wt);
        w += wt;
    }
    outColor = float4(sum / w.xxx, 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
