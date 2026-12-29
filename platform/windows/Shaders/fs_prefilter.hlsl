// Made by tools/shaders/build_hlsl.py from shaders/glsl/prefilter.frag . Do not edit.
cbuffer NxPrefilterParams : register(b0, space1)
{
    uint p_face : packoffset(c0);
    float p_roughness : packoffset(c0.y);
    float p_sourceResolution : packoffset(c0.z);
    uint p_samples : packoffset(c0.w);
};

TextureCube<float4> src : register(t0, space2);
SamplerState smp : register(s0, space3);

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

float3 cubeDir(uint face, float2 uv)
{
    float2 st = (uv * 2.0f) - 1.0f.xx;
    float3 fw;
    float3 r;
    float3 u;
    switch (face)
    {
        case 0u:
        {
            fw = float3(1.0f, 0.0f, 0.0f);
            r = float3(0.0f, 0.0f, -1.0f);
            u = float3(0.0f, 1.0f, 0.0f);
            break;
        }
        case 1u:
        {
            fw = float3(-1.0f, 0.0f, 0.0f);
            r = float3(0.0f, 0.0f, 1.0f);
            u = float3(0.0f, 1.0f, 0.0f);
            break;
        }
        case 2u:
        {
            fw = float3(0.0f, 1.0f, 0.0f);
            r = float3(1.0f, 0.0f, 0.0f);
            u = float3(0.0f, 0.0f, -1.0f);
            break;
        }
        case 3u:
        {
            fw = float3(0.0f, -1.0f, 0.0f);
            r = float3(1.0f, 0.0f, 0.0f);
            u = float3(0.0f, 0.0f, 1.0f);
            break;
        }
        case 4u:
        {
            fw = float3(0.0f, 0.0f, 1.0f);
            r = float3(1.0f, 0.0f, 0.0f);
            u = float3(0.0f, 1.0f, 0.0f);
            break;
        }
        default:
        {
            fw = float3(0.0f, 0.0f, -1.0f);
            r = float3(-1.0f, 0.0f, 0.0f);
            u = float3(0.0f, 1.0f, 0.0f);
            break;
        }
    }
    return normalize((fw + (r * st.x)) - (u * st.y));
}

float radicalInverse(inout uint b)
{
    b = (b << 16u) | (b >> 16u);
    b = ((b & 1431655765u) << 1u) | ((b & 2863311530u) >> 1u);
    b = ((b & 858993459u) << 2u) | ((b & 3435973836u) >> 2u);
    b = ((b & 252645135u) << 4u) | ((b & 4042322160u) >> 4u);
    b = ((b & 16711935u) << 8u) | ((b & 4278255360u) >> 8u);
    return float(b) * 2.3283064365386962890625e-10f;
}

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

float D_GGX(float NoH, float a)
{
    float a2 = a * a;
    float d = (((NoH * a2) - NoH) * NoH) + 1.0f;
    return a2 / ((3.1415927410125732421875f * d) * d);
}

void frag_main()
{
    uint param = p_face;
    float2 param_1 = vUV;
    float3 N = cubeDir(param, param_1);
    bool _178 = p_roughness <= 0.0f;
    bool _186;
    if (!_178)
    {
        _186 = p_samples <= 1u;
    }
    else
    {
        _186 = _178;
    }
    if (_186)
    {
        outColor = float4(src.SampleLevel(smp, N, 0.0f).xyz, 1.0f);
        return;
    }
    float a = max(p_roughness * p_roughness, 0.001000000047497451305389404296875f);
    bool3 _225 = (abs(N.z) < 0.999000012874603271484375f).xxx;
    float3 up = float3(_225.x ? float3(0.0f, 0.0f, 1.0f).x : float3(1.0f, 0.0f, 0.0f).x, _225.y ? float3(0.0f, 0.0f, 1.0f).y : float3(1.0f, 0.0f, 0.0f).y, _225.z ? float3(0.0f, 0.0f, 1.0f).z : float3(1.0f, 0.0f, 0.0f).z);
    float3 T = normalize(cross(up, N));
    float3 B = cross(N, T);
    float saTexel = 12.56637096405029296875f / ((6.0f * p_sourceResolution) * p_sourceResolution);
    float3 sum = 0.0f.xxx;
    float w = 0.0f;
    for (uint i = 0u; i < p_samples; i++)
    {
        float u1 = (float(i) + 0.5f) / float(p_samples);
        uint param_2 = i;
        float _272 = radicalInverse(param_2);
        float u2 = _272;
        float phi = 6.283185482025146484375f * u2;
        float cosT = sqrt((1.0f - u1) / (1.0f + (((a * a) - 1.0f) * u1)));
        float sinT = sqrt(1.0f - (cosT * cosT));
        float3 H = ((T * (sinT * cos(phi))) + (B * (sinT * sin(phi)))) + (N * cosT);
        float3 L = (H * (2.0f * dot(N, H))) - N;
        float NoL = dot(N, L);
        if (NoL <= 0.0f)
        {
            continue;
        }
        float param_3 = dot(N, H);
        float NoH = saturate(param_3);
        float param_4 = NoH;
        float param_5 = a;
        float pdf = D_GGX(param_4, param_5) * 0.25f;
        float saSample = 1.0f / ((float(p_samples) * pdf) + 9.9999997473787516355514526367188e-05f);
        float lod = max((0.5f * log2(saSample / saTexel)) + 1.0f, 0.0f);
        sum += (src.SampleLevel(smp, L, lod).xyz * NoL);
        w += NoL;
    }
    outColor = float4(sum / max(w, 9.9999997473787516355514526367188e-05f).xxx, 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
