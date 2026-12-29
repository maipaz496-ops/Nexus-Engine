// Made by tools/shaders/build_hlsl.py from shaders/glsl/motion_blur.frag . Do not edit.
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
    FrameUniforms _37_f : packoffset(c0);
};

cbuffer NxMotionBlurParams : register(b0, space1)
{
    float p_strength : packoffset(c0);
    uint p_samples : packoffset(c0.y);
    float2 p_pad : packoffset(c0.z);
    float4 p_texel : packoffset(c1);
};

Texture2D<float4> tDepth : register(t1, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tColor : register(t0, space2);

static float4 gl_FragCoord;
static float2 vUV;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
    float4 gl_FragCoord : SV_Position;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

void frag_main()
{
    float4 w = mul(float4((vUV.x * 2.0f) - 1.0f, 1.0f - (vUV.y * 2.0f), tDepth.Sample(smp, vUV).x, 1.0f), _37_f.invViewProj);
    w /= w.w.xxxx;
    float4 prev = mul(w, _37_f.prevViewProj);
    float2 puv = float2(((prev.x / prev.w) * 0.5f) + 0.5f, 0.5f - ((prev.y / prev.w) * 0.5f));
    float2 vel = (vUV - puv) * p_strength;
    float len = length(vel);
    if (len < (0.5f * p_texel.x))
    {
        outColor = tColor.Sample(smp, vUV);
        return;
    }
    vel *= min(1.0f, 0.0500000007450580596923828125f / len);
    float3 sum = 0.0f.xxx;
    for (uint i = 0u; i < p_samples; i++)
    {
        float2 param = gl_FragCoord.xy;
        float t = ((float(i) + ign(param)) / float(p_samples)) - 0.5f;
        sum += tColor.Sample(smp, vUV + (vel * t)).xyz;
    }
    outColor = float4(sum / float(p_samples).xxx, 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_FragCoord = stage_input.gl_FragCoord;
    gl_FragCoord.w = 1.0 / gl_FragCoord.w;
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
