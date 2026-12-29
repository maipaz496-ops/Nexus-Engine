// Made by tools/shaders/build_hlsl.py from shaders/glsl/ssao_blur.frag . Do not edit.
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
    FrameUniforms _25_f : packoffset(c0);
};

cbuffer NxSSAOParams : register(b0, space1)
{
    float p_radius : packoffset(c0);
    float p_intensity : packoffset(c0.y);
    float p_power : packoffset(c0.z);
    float p_bias : packoffset(c0.w);
    uint p_samples : packoffset(c1);
    uint p_pad0 : packoffset(c1.y);
    uint p_pad1 : packoffset(c1.z);
    uint p_pad2 : packoffset(c1.w);
    float4 p_texel : packoffset(c2);
    float4 p_kern[16] : packoffset(c3);
};

Texture2D<float4> tDepth : register(t1, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tAO : register(t0, space2);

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
    float4 v = mul(float4(0.0f, 0.0f, depth, 1.0f), _25_f.invProj);
    return (-v.z) / v.w;
}

void frag_main()
{
    float param = tDepth.Sample(smp, vUV).x;
    float zc = linearDepth(param);
    float sum = 0.0f;
    float w = 0.0f;
    for (int y = -2; y < 2; y++)
    {
        for (int x = -2; x < 2; x++)
        {
            float2 uv = vUV + ((float2(float(x), float(y)) + 0.5f.xx) * p_texel.zw);
            float param_1 = tDepth.Sample(smp, uv).x;
            float z = linearDepth(param_1);
            float wt = 1.0f / (0.001000000047497451305389404296875f + ((abs(z - zc) / max(zc, 0.001000000047497451305389404296875f)) * 50.0f));
            sum += (tAO.Sample(smp, uv).x * wt);
            w += wt;
        }
    }
    outColor = (sum / max(w, 9.9999997473787516355514526367188e-05f)).xxxx;
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
