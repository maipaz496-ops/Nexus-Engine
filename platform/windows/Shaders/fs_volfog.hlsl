// Made by tools/shaders/build_hlsl.py from shaders/glsl/volfog.frag . Do not edit.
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
    FrameUniforms _55_f : packoffset(c0);
};

cbuffer NxVolFogParams : register(b0, space1)
{
    float p_density : packoffset(c0);
    float p_anisotropy : packoffset(c0.y);
    float p_maxDistance : packoffset(c0.z);
    float p_heightFalloff : packoffset(c0.w);
    float p_heightOffset : packoffset(c1);
    float p_intensity : packoffset(c1.y);
    float p_noiseAmount : packoffset(c1.z);
    float p_noiseScale : packoffset(c1.w);
    float4 p_tint : packoffset(c2);
    uint p_steps : packoffset(c3);
    uint p_pad0 : packoffset(c3.y);
    uint p_pad1 : packoffset(c3.z);
    uint p_pad2 : packoffset(c3.w);
    float4 p_texel : packoffset(c4);
};

Texture2D<float4> tColor : register(t0, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tDepth : register(t1, space2);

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
    float3 scene = tColor.Sample(smp, vUV).xyz;
    float4 c = mul(float4(_55_f.cameraPos.xyz + (_55_f.sunDir.xyz * 1000.0f), 1.0f), _55_f.viewProj);
    bool _85 = c.w <= 0.0f;
    bool _95;
    if (!_85)
    {
        _95 = _55_f.sunDir.y < 0.00999999977648258209228515625f;
    }
    else
    {
        _95 = _85;
    }
    if (_95)
    {
        outColor = float4(scene, 1.0f);
        return;
    }
    float2 sun = float2(((c.x / c.w) * 0.5f) + 0.5f, 0.5f - ((c.y / c.w) * 0.5f));
    float2 way = sun - vUV;
    float aspect = _55_f.cameraParams.z / _55_f.cameraParams.w;
    float apart = length(way * float2(aspect, 1.0f));
    float2 off = max(abs(sun - 0.5f.xx) - 0.5f.xx, 0.0f.xx);
    float seen = 1.0f - smoothstep(0.0f, 0.449999988079071044921875f, max(off.x, off.y));
    if (seen <= 0.0f)
    {
        outColor = float4(scene, 1.0f);
        return;
    }
    way *= min(1.0f, 0.550000011920928955078125f / max(apart, 0.001000000047497451305389404296875f));
    float2 param = gl_FragCoord.xy;
    float jitter = ign(param);
    float sky = 0.0f;
    float total = 0.0f;
    for (int i = 0; i < 40; i++)
    {
        float t = (float(i) + jitter) / 40.0f;
        float2 q = vUV + (way * t);
        bool _214 = any(bool2(q.x < 0.0f.xx.x, q.y < 0.0f.xx.y));
        bool _222;
        if (!_214)
        {
            _222 = any(bool2(q.x > 1.0f.xx.x, q.y > 1.0f.xx.y));
        }
        else
        {
            _222 = _214;
        }
        if (_222)
        {
            break;
        }
        float w = 1.0f - (0.75f * t);
        total += w;
        sky += ((tDepth.Sample(smp, q).x >= 1.0f) ? w : 0.0f);
    }
    float _251;
    if (total > 0.0f)
    {
        _251 = sky / total;
    }
    else
    {
        _251 = 0.0f;
    }
    sky = _251;
    float glow = exp((-apart) * 2.599999904632568359375f);
    outColor = float4(scene + ((_55_f.sunColor.xyz * float3(1.0f, 0.86000001430511474609375f, 0.660000026226043701171875f)) * (((((sky * sky) * glow) * seen) * p_intensity) * 0.02999999932944774627685546875f)), 1.0f);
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
