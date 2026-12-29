// Made by tools/shaders/build_hlsl.py from shaders/glsl/studio.frag . Do not edit.
cbuffer NxClip : register(b0, space1)
{
    float4 P_clip : packoffset(c0);
};

Texture2D<float4> tTex : register(t0, space2);
SamplerState smp : register(s0, space3);

static float4 gl_FragCoord;
static float4 vColor;
static float2 vUV;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
    float4 vColor : TEXCOORD1;
    float4 gl_FragCoord : SV_Position;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

void frag_main()
{
    bool _24 = gl_FragCoord.x < P_clip.x;
    bool _34;
    if (!_24)
    {
        _34 = gl_FragCoord.y < P_clip.y;
    }
    else
    {
        _34 = _24;
    }
    bool _44;
    if (!_34)
    {
        _44 = gl_FragCoord.x > P_clip.z;
    }
    else
    {
        _44 = _34;
    }
    bool _54;
    if (!_44)
    {
        _54 = gl_FragCoord.y > P_clip.w;
    }
    else
    {
        _54 = _44;
    }
    if (_54)
    {
        discard;
    }
    float4 c = vColor * tTex.SampleLevel(smp, vUV, 0.0f);
    outColor = float4(c.xyz * c.w, c.w);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_FragCoord = stage_input.gl_FragCoord;
    gl_FragCoord.w = 1.0 / gl_FragCoord.w;
    vColor = stage_input.vColor;
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
