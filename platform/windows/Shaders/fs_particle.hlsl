// Made by tools/shaders/build_hlsl.py from shaders/glsl/particle.frag . Do not edit.
cbuffer NxParticleFragParams : register(b0, space1)
{
    float F_hasTexture : packoffset(c0);
    float F_pad0 : packoffset(c0.y);
    float F_pad1 : packoffset(c0.z);
    float F_pad2 : packoffset(c0.w);
};

Texture2D<float4> tex : register(t0, space2);
SamplerState smp : register(s0, space3);

static float2 vUV;
static float4 vColor;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
    float4 vColor : TEXCOORD1;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

void frag_main()
{
    float4 t;
    if (F_hasTexture > 0.5f)
    {
        t = tex.Sample(smp, vUV);
    }
    else
    {
        float2 p = (vUV - 0.5f.xx) * 2.0f;
        float d = clamp(1.0f - dot(p, p), 0.0f, 1.0f);
        t = float4(1.0f, 1.0f, 1.0f, d * d);
    }
    float a = t.w * vColor.w;
    outColor = float4((t.xyz * vColor.xyz) * a, a);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    vColor = stage_input.vColor;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
