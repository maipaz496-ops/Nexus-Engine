// Made by tools/shaders/build_hlsl.py from shaders/glsl/post_lite.frag NX_TONE. Do not edit.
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

float3 saturate(float3 x)
{
    return clamp(x, 0.0f.xxx, 1.0f.xxx);
}

float3 toSrgb(float3 c)
{
    float3 a = sqrt(c);
    float3 b = sqrt(a);
    float3 d = sqrt(b);
    float3 param = (((a * 0.66200268268585205078125f) + (b * 0.6841220855712890625f)) - (d * 0.3235836029052734375f)) - (c * 0.0225411467254161834716796875f);
    float3 _53 = saturate(param);
    return _53;
}

float3 toLinear(float3 c)
{
    return c * ((c * ((c * 0.305306017398834228515625f) + 0.6821711063385009765625f.xxx)) + 0.01252287812530994415283203125f.xxx);
}

void frag_main()
{
    float3 x = tHdr.Sample(smp, vUV).xyz;
    if (p_bloomIntensity > 0.0f)
    {
        x += (tBloom.Sample(smp, vUV).xyz * p_bloomIntensity);
    }
    if (p_texel.z > 0.0f)
    {
        float2 way = p_texel.xy - vUV;
        float far = length(way * float2(p_texel.w, 1.0f));
        float reach = min(far, 0.75f);
        float2 st = (way * (reach / max(far, 0.001000000047497451305389404296875f))) * 0.100000001490116119384765625f;
        float j = frac(52.98291778564453125f * frac(dot(gl_FragCoord.xy, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
        float3 r = 0.0f.xxx;
        float w = 1.0f;
        float2 q = vUV + (st * j);
        for (int i = 0; i < 10; i++)
        {
            r += (min(tBloom.Sample(smp, clamp(q, 0.0f.xx, 1.0f.xx)).xyz, 3.0f.xxx) * w);
            w *= 0.930000007152557373046875f;
            q += st;
        }
        x += (((r * (p_texel.z * 0.07500000298023223876953125f)) * smoothstep(1.5f, 0.100000001490116119384765625f, far)) * smoothstep(0.0199999995529651641845703125f, 0.300000011920928955078125f, far));
    }
    x *= ((p_whiteBalance.xyz * p_exposure) * p_colorFilter.xyz);
    x = max(x, 0.0f.xxx);
    float3 param = (x * ((x * 2.5099999904632568359375f) + 0.02999999932944774627685546875f.xxx)) / ((x * ((x * 2.4300000667572021484375f) + 0.589999973773956298828125f.xxx)) + 0.14000000059604644775390625f.xxx);
    float3 c = saturate(param) * p_brightness;
    float3 param_1 = c;
    float3 param_2 = saturate(param_1);
    float3 e = toSrgb(param_2);
    float3 param_3 = ((e - 0.5f.xxx) * p_contrast) + 0.5f.xxx;
    e = saturate(param_3);
    float l = dot(e, float3(0.2125999927520751953125f, 0.715200006961822509765625f, 0.072200000286102294921875f));
    float3 param_4 = lerp(l.xxx, e, p_saturation.xxx);
    e = saturate(param_4);
    float2 v = vUV - 0.5f.xx;
    e *= (1.0f - ((p_vignette * dot(v, v)) * 1.60000002384185791015625f));
    float3 _328;
    if (p_outputLinear != 0u)
    {
        float3 param_5 = e;
        _328 = toLinear(param_5);
    }
    else
    {
        _328 = e;
    }
    outColor = float4(_328, dot(e, float3(0.2989999949932098388671875f, 0.58700001239776611328125f, 0.114000000059604644775390625f)));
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
