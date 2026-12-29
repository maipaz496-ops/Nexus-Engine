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
};

cbuffer NxFrameBlock : register(b1, space1)
{
    FrameUniforms _181_f : packoffset(c0);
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

float vfHash(inout float3 q)
{
    q = frac((q * 0.31830990314483642578125f) + 0.100000001490116119384765625f.xxx);
    q *= 17.0f;
    return frac(((q.x * q.y) * q.z) * ((q.x + q.y) + q.z));
}

float vfNoise(float3 x)
{
    float3 i = floor(x);
    float3 fr = frac(x);
    fr = (fr * fr) * (3.0f.xxx - (fr * 2.0f));
    float3 param = i;
    float _86 = vfHash(param);
    float3 param_1 = i + float3(1.0f, 0.0f, 0.0f);
    float _93 = vfHash(param_1);
    float3 param_2 = i + float3(0.0f, 1.0f, 0.0f);
    float _101 = vfHash(param_2);
    float3 param_3 = i + float3(1.0f, 1.0f, 0.0f);
    float _106 = vfHash(param_3);
    float3 param_4 = i + float3(0.0f, 0.0f, 1.0f);
    float _117 = vfHash(param_4);
    float3 param_5 = i + float3(1.0f, 0.0f, 1.0f);
    float _122 = vfHash(param_5);
    float3 param_6 = i + float3(0.0f, 1.0f, 1.0f);
    float _130 = vfHash(param_6);
    float3 param_7 = i + 1.0f.xxx;
    float _135 = vfHash(param_7);
    return lerp(lerp(lerp(_86, _93, fr.x), lerp(_101, _106, fr.x), fr.y), lerp(lerp(_117, _122, fr.x), lerp(_130, _135, fr.x), fr.y), fr.z);
}

void frag_main()
{
    float3 scene = tColor.Sample(smp, vUV).xyz;
    float d = tDepth.Sample(smp, vUV).x;
    float4 w = mul(float4((vUV.x * 2.0f) - 1.0f, 1.0f - (vUV.y * 2.0f), d, 1.0f), _181_f.invViewProj);
    float3 P = w.xyz / w.w.xxx;
    float3 ro = _181_f.cameraPos.xyz;
    float3 rd = P - ro;
    float len = length(rd);
    if (len < 9.9999997473787516355514526367188e-05f)
    {
        outColor = float4(scene, 1.0f);
        return;
    }
    rd /= len.xxx;
    len = min(len, p_maxDistance);
    uint n = max(p_steps, 4u);
    float dt = len / float(n);
    float2 param = gl_FragCoord.xy + (float(_181_f.counts.w & 63u) * 5.587999820709228515625f).xx;
    float jitter = ign(param);
    float cosT = dot(rd, _181_f.sunDir.xyz);
    float g = p_anisotropy;
    float phase = (1.0f - (g * g)) / (12.56637096405029296875f * pow(max((1.0f + (g * g)) - ((2.0f * g) * cosT), 0.001000000047497451305389404296875f), 1.5f));
    float3 scatter = 0.0f.xxx;
    float trans = 1.0f;
    float k = max(p_heightFalloff, 9.9999997473787516355514526367188e-05f);
    for (uint i = 0u; i < n; i++)
    {
        float t = (float(i) + jitter) * dt;
        float3 q = ro + (rd * t);
        float dens = p_density * exp((-k) * max(q.y - p_heightOffset, 0.0f));
        if (p_noiseAmount > 0.0f)
        {
            float3 param_1 = (q * p_noiseScale) + float3(_181_f.cameraParams.y * 0.0199999995529651641845703125f, 0.0f, 0.0f);
            dens *= lerp(1.0f, vfNoise(param_1) * 2.0f, p_noiseAmount);
        }
        float ext = max(dens, 0.0f) * dt;
        float stepT = exp(-ext);
        float3 inscatter = ((((((_181_f.sunColor.xyz * phase) * 4.0f) * 3.1415927410125732421875f) * 0.25f) + ((_181_f.skyZenith.xyz * _181_f.skyZenith.w) * 0.25f)) * p_tint.xyz) * p_intensity;
        scatter += (inscatter * (trans * (1.0f - stepT)));
        trans *= stepT;
    }
    outColor = float4((scene * trans) + scatter, 1.0f);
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
