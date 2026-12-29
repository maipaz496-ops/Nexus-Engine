// Made by tools/shaders/build_hlsl.py from shaders/glsl/studio.frag . Do not edit.
cbuffer NxClip : register(b0, space1)
{
    float4 P_clip : packoffset(c0);
};

Texture2D<float4> tTex : register(t0, space2);
SamplerState smp : register(s0, space3);

static float4 gl_FragCoord;
static float2 vUV;
static float4 vColor;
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
    float4 t = tTex.SampleLevel(smp, vUV, 0.0f);
    float4 _77 = t;
    float4 _82 = t;
    float4 _95 = t;
    float3 _98 = lerp(_77.xyz / 12.9200000762939453125f.xxx, pow((_82.xyz + 0.054999999701976776123046875f.xxx) / 1.05499994754791259765625f.xxx, 2.400000095367431640625f.xxx), step(0.040449999272823333740234375f.xxx, _95.xyz));
    t.x = _98.x;
    t.y = _98.y;
    t.z = _98.z;
    float4 c = vColor * t;
    outColor = float4(c.xyz * c.w, c.w);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_FragCoord = stage_input.gl_FragCoord;
    gl_FragCoord.w = 1.0 / gl_FragCoord.w;
    vUV = stage_input.vUV;
    vColor = stage_input.vColor;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
