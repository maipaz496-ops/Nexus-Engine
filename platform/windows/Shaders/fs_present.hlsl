// Made by tools/shaders/build_hlsl.py from shaders/glsl/present.frag . Do not edit.
Texture2D<float4> tTex : register(t0, space2);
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

float3 srgbToLinear(float3 c)
{
    float3 _22 = pow((c + 0.054999999701976776123046875f.xxx) / 1.05499994754791259765625f.xxx, 2.400000095367431640625f.xxx);
    float3 _26 = c / 12.9200000762939453125f.xxx;
    bool3 _32 = bool3(c.x <= 0.040449999272823333740234375f.xxx.x, c.y <= 0.040449999272823333740234375f.xxx.y, c.z <= 0.040449999272823333740234375f.xxx.z);
    return float3(_32.x ? _26.x : _22.x, _32.y ? _26.y : _22.y, _32.z ? _26.z : _22.z);
}

void frag_main()
{
    float3 param = tTex.Sample(smp, vUV).xyz;
    outColor = float4(srgbToLinear(param), 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
