// Made by tools/shaders/build_hlsl.py from shaders/glsl/ssao.frag . Do not edit.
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
    FrameUniforms _54_f : packoffset(c0);
};

cbuffer NxSSAOParams : register(b0, space1)
{
    float p_radius : packoffset(c0);
    float p_intensity : packoffset(c0.y);
    float p_power : packoffset(c0.z);
    float p_bias : packoffset(c0.w);
    uint p_samples : packoffset(c1);
    uint p_pad0 : packoffset(c1.y);
    uint p_pad1 : packoffset(c1.z);
    uint p_pad2 : packoffset(c1.w);
    float4 p_texel : packoffset(c2);
    float4 p_kern[16] : packoffset(c3);
};

Texture2D<float4> tDepth : register(t0, space2);
SamplerState smp : register(s0, space3);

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

float3 viewPosFromDepth(float2 uv, float depth)
{
    float4 v = mul(float4((uv.x * 2.0f) - 1.0f, 1.0f - (uv.y * 2.0f), depth, 1.0f), _54_f.invProj);
    return v.xyz / v.w.xxx;
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

void frag_main()
{
    float2 uv = vUV;
    float d = tDepth.Sample(smp, uv).x;
    if (d >= 1.0f)
    {
        outColor = 1.0f.xxxx;
        return;
    }
    float2 param = uv;
    float param_1 = d;
    float3 P = viewPosFromDepth(param, param_1);
    float2 t = p_texel.xy;
    float2 param_2 = uv + float2(t.x, 0.0f);
    float param_3 = tDepth.Sample(smp, uv + float2(t.x, 0.0f)).x;
    float3 Pr = viewPosFromDepth(param_2, param_3) - P;
    float2 param_4 = uv - float2(t.x, 0.0f);
    float param_5 = tDepth.Sample(smp, uv - float2(t.x, 0.0f)).x;
    float3 Pl = P - viewPosFromDepth(param_4, param_5);
    float2 param_6 = uv + float2(0.0f, t.y);
    float param_7 = tDepth.Sample(smp, uv + float2(0.0f, t.y)).x;
    float3 Pd = viewPosFromDepth(param_6, param_7) - P;
    float2 param_8 = uv - float2(0.0f, t.y);
    float param_9 = tDepth.Sample(smp, uv - float2(0.0f, t.y)).x;
    float3 Pu = P - viewPosFromDepth(param_8, param_9);
    bool3 _225 = (abs(Pr.z) < abs(Pl.z)).xxx;
    float3 dx = float3(_225.x ? Pr.x : Pl.x, _225.y ? Pr.y : Pl.y, _225.z ? Pr.z : Pl.z);
    bool3 _237 = (abs(Pd.z) < abs(Pu.z)).xxx;
    float3 dy = float3(_237.x ? Pd.x : Pu.x, _237.y ? Pd.y : Pu.y, _237.z ? Pd.z : Pu.z);
    float3 N = normalize(cross(dy, dx));
    float2 param_10 = gl_FragCoord.xy;
    float ang = (ign(param_10) * 2.0f) * 3.1415927410125732421875f;
    float3 rnd = float3(cos(ang), sin(ang), 0.0f);
    float3 T = normalize(rnd - (N * dot(rnd, N)));
    float3 B = cross(N, T);
    float occ = 0.0f;
    for (uint i = 0u; i < p_samples; i++)
    {
        float3 S = P + ((((T * p_kern[i].x) + (B * p_kern[i].y)) + (N * p_kern[i].z)) * p_radius);
        float4 c = mul(float4(S, 1.0f), _54_f.proj);
        float2 suv = float2(((c.x / c.w) * 0.5f) + 0.5f, 0.5f - ((c.y / c.w) * 0.5f));
        bool _343 = any(bool2(suv.x < 0.0f.xx.x, suv.y < 0.0f.xx.y));
        bool _351;
        if (!_343)
        {
            _351 = any(bool2(suv.x > 1.0f.xx.x, suv.y > 1.0f.xx.y));
        }
        else
        {
            _351 = _343;
        }
        if (_351)
        {
            continue;
        }
        float2 param_11 = suv;
        float param_12 = tDepth.Sample(smp, suv).x;
        float sceneZ = viewPosFromDepth(param_11, param_12).z;
        float range = smoothstep(0.0f, 1.0f, p_radius / max(abs(P.z - sceneZ), 9.9999997473787516355514526367188e-05f));
        occ += (float(sceneZ >= (S.z + p_bias)) * range);
    }
    float ao = 1.0f - ((occ / float(max(p_samples, 1u))) * p_intensity);
    float param_13 = ao;
    outColor = pow(saturate(param_13), p_power).xxxx;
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
