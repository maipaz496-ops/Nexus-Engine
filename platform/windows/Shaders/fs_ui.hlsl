// Made by tools/shaders/build_hlsl.py from shaders/glsl/ui.frag . Do not edit.
Texture2D<float4> tAtlas : register(t0, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tPicture : register(t1, space2);

static float2 vUV;
static float4 vShape;
static float2 vAt;
static float2 vHalf;
static float4 vColor;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
    float2 vAt : TEXCOORD1;
    nointerpolation float4 vColor : TEXCOORD2;
    nointerpolation float4 vShape : TEXCOORD3;
    nointerpolation float2 vHalf : TEXCOORD4;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

void frag_main()
{
    float ink = tAtlas.Sample(smp, vUV).x;
    bool _35 = vShape.x > 1.5f;
    bool _42;
    if (_35)
    {
        _42 = vShape.x < 2.5f;
    }
    else
    {
        _42 = _35;
    }
    float a;
    if (_42)
    {
        float d = length(vAt);
        a = clamp(vHalf.x - d, 0.0f, 1.0f) * clamp(d - vShape.y, 0.0f, 1.0f);
        float t = frac((atan2(vAt.x, -vAt.y) / 6.283185482025146484375f) + 1.0f);
        bool _80 = t < vShape.z;
        bool _89;
        if (!_80)
        {
            _89 = t > vShape.w;
        }
        else
        {
            _89 = _80;
        }
        if (_89)
        {
            a = 0.0f;
        }
        float2 _96 = abs(vUV - 0.5f.xx);
        if (any(bool2(_96.x > 0.5f.xx.x, _96.y > 0.5f.xx.y)))
        {
            a = 0.0f;
        }
    }
    else
    {
        bool _106 = vShape.x > 0.5f;
        bool _112;
        if (_106)
        {
            _112 = vShape.x < 1.5f;
        }
        else
        {
            _112 = _106;
        }
        if (_112)
        {
            a = ink;
        }
        else
        {
            float2 q = (abs(vAt) - vHalf) + vShape.y.xx;
            float d_1 = (length(max(q, 0.0f.xx)) + min(max(q.x, q.y), 0.0f)) - vShape.y;
            a = clamp(0.5f - d_1, 0.0f, 1.0f);
            if (vShape.z > 0.0f)
            {
                a *= clamp((d_1 + vShape.z) + 0.5f, 0.0f, 1.0f);
            }
        }
    }
    float3 c = vColor.xyz;
    if (vShape.x > 2.5f)
    {
        float4 p = tPicture.Sample(smp, vUV);
        c *= p.xyz;
        a *= p.w;
    }
    a *= vColor.w;
    outColor = float4(c * a, a);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    vShape = stage_input.vShape;
    vAt = stage_input.vAt;
    vHalf = stage_input.vHalf;
    vColor = stage_input.vColor;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
