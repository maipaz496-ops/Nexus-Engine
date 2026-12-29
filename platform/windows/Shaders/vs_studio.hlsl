// Made by tools/shaders/build_hlsl.py from shaders/glsl/studio.vert . Do not edit.
ByteAddressBuffer _40 : register(t1, space0);
cbuffer NxDraw : register(b2, space0)
{
    float4 P_place : packoffset(c0);
    uint4 P_first : packoffset(c1);
};

ByteAddressBuffer _73 : register(t0, space0);

static float4 gl_Position;
static int gl_VertexIndex;
cbuffer SPIRV_Cross_VertexInfo : register(b15, space9)
{
    int SPIRV_Cross_BaseVertex;
    int SPIRV_Cross_BaseInstance;
};

static float2 vUV;
static float4 vColor;

struct SPIRV_Cross_Input
{
    uint gl_VertexIndex : SV_VertexID;
};

struct SPIRV_Cross_Output
{
    float2 vUV : TEXCOORD0;
    float4 vColor : TEXCOORD1;
    float4 gl_Position : SV_Position;
};

uint spvPackUnorm4x8(float4 value)
{
    uint4 Packed = uint4(round(saturate(value) * 255.0));
    return Packed.x | (Packed.y << 8) | (Packed.z << 16) | (Packed.w << 24);
}

float4 spvUnpackUnorm4x8(uint value)
{
    uint4 Packed = uint4(value & 0xff, (value >> 8) & 0xff, (value >> 16) & 0xff, value >> 24);
    return float4(Packed) / 255.0;
}

float3 toLinear(float3 c)
{
    return lerp(c / 12.9200000762939453125f.xxx, pow((c + 0.054999999701976776123046875f.xxx) / 1.05499994754791259765625f.xxx, 2.400000095367431640625f.xxx), step(0.040449999272823333740234375f.xxx, c));
}

void vert_main()
{
    uint i = (_40.Load((P_first.x + uint(gl_VertexIndex)) * 4 + 0) + P_first.y) * 5u;
    float2 p = float2(asfloat(_73.Load(i * 4 + 0)), asfloat(_73.Load((i + 1u) * 4 + 0)));
    float4 c = spvUnpackUnorm4x8(_73.Load((i + 4u) * 4 + 0));
    vUV = float2(asfloat(_73.Load((i + 2u) * 4 + 0)), asfloat(_73.Load((i + 3u) * 4 + 0)));
    float3 param = c.xyz;
    vColor = float4(toLinear(param), c.w);
    p = (p - P_place.zw) / P_place.xy;
    gl_Position = float4((p.x * 2.0f) - 1.0f, 1.0f - (p.y * 2.0f), 0.0f, 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_VertexIndex = int(stage_input.gl_VertexIndex) + SPIRV_Cross_BaseVertex;
    vert_main();
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vUV = vUV;
    stage_output.vColor = vColor;
    return stage_output;
}
