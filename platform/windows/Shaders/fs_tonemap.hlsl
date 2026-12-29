// Made by tools/shaders/build_hlsl.py from shaders/glsl/tonemap.frag . Do not edit.
cbuffer NxToneMapParams : register(b0, space1)
{
    float p_exposure : packoffset(c0);
    float p_brightness : packoffset(c0.y);
    float p_contrast : packoffset(c0.z);
    float p_saturation : packoffset(c0.w);
    float p_gamma : packoffset(c1);
    float p_vignette : packoffset(c1.y);
    float p_bloomIntensity : packoffset(c1.z);
    uint p_toneMapper : packoffset(c1.w);
    float4 p_whiteBalance : packoffset(c2);
    float4 p_colorFilter : packoffset(c3);
    float4 p_texel : packoffset(c4);
    uint p_outputLinear : packoffset(c5);
    uint p_writeLuma : packoffset(c5.y);
    uint2 p_pad : packoffset(c5.z);
};

Texture2D<float4> tHdr : register(t0, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tBloom : register(t1, space2);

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

float3 aces(float3 x)
{
    float3 param = (x * ((x * 2.5099999904632568359375f) + 0.02999999932944774627685546875f.xxx)) / ((x * ((x * 2.4300000667572021484375f) + 0.589999973773956298828125f.xxx)) + 0.14000000059604644775390625f.xxx);
    return saturate(param);
}

float luminance(float3 c)
{
    return dot(c, float3(0.2125999927520751953125f, 0.715200006961822509765625f, 0.072200000286102294921875f));
}

float3 linearToSRGB(float3 c)
{
    float3 _51 = (pow(max(c, 0.0f.xxx), 0.4166666567325592041015625f.xxx) * 1.05499994754791259765625f) - 0.054999999701976776123046875f.xxx;
    float3 _54 = c * 12.9200000762939453125f;
    bool3 _60 = bool3(c.x <= 0.003130800090730190277099609375f.xxx.x, c.y <= 0.003130800090730190277099609375f.xxx.y, c.z <= 0.003130800090730190277099609375f.xxx.z);
    return float3(_60.x ? _54.x : _51.x, _60.y ? _54.y : _51.y, _60.z ? _54.z : _51.z);
}

float3 srgbToLinear(float3 c)
{
    float3 _71 = pow((c + 0.054999999701976776123046875f.xxx) / 1.05499994754791259765625f.xxx, 2.400000095367431640625f.xxx);
    float3 _74 = c / 12.9200000762939453125f.xxx;
    bool3 _78 = bool3(c.x <= 0.040449999272823333740234375f.xxx.x, c.y <= 0.040449999272823333740234375f.xxx.y, c.z <= 0.040449999272823333740234375f.xxx.z);
    return float3(_78.x ? _74.x : _71.x, _78.y ? _74.y : _71.y, _78.z ? _74.z : _71.z);
}

void frag_main()
{
    float3 c = tHdr.Sample(smp, vUV).xyz + (tBloom.Sample(smp, vUV).xyz * p_bloomIntensity);
    c = (max(c * p_exposure, 0.0f.xxx) * p_whiteBalance.xyz) * p_colorFilter.xyz;
    if (p_toneMapper == 0u)
    {
        float3 param = c;
        c = aces(param);
    }
    else
    {
        if (p_toneMapper == 1u)
        {
            float3 param_1 = c;
            c /= (1.0f + luminance(param_1)).xxx;
        }
        else
        {
            float3 param_2 = c;
            c = saturate(param_2);
        }
    }
    c *= p_brightness;
    float3 param_3 = c;
    float3 param_4 = saturate(param_3);
    float3 e = linearToSRGB(param_4);
    float3 param_5 = ((e - 0.5f.xxx) * p_contrast) + 0.5f.xxx;
    e = saturate(param_5);
    float3 param_6 = e;
    float3 param_7 = lerp(luminance(param_6).xxx, e, p_saturation.xxx);
    e = saturate(param_7);
    float2 v = vUV - 0.5f.xx;
    e *= (1.0f - ((p_vignette * dot(v, v)) * 1.60000002384185791015625f));
    e = pow(e, (1.0f / p_gamma).xxx);
    float _254;
    if (p_writeLuma != 0u)
    {
        _254 = dot(e, float3(0.2989999949932098388671875f, 0.58700001239776611328125f, 0.114000000059604644775390625f));
    }
    else
    {
        _254 = 1.0f;
    }
    float luma = _254;
    float3 _271;
    if (p_outputLinear != 0u)
    {
        float3 param_8 = e;
        _271 = srgbToLinear(param_8);
    }
    else
    {
        _271 = e;
    }
    outColor = float4(_271, luma);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
