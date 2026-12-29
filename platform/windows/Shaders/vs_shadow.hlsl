// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene.vert NX_SHADOW. Do not edit.
struct InstanceGPU
{
    row_major float4x4 model;
    row_major float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

ByteAddressBuffer _25 : register(t2, space0);
cbuffer NxShadowView : register(b7, space0)
{
    row_major float4x4 _67_lightViewProj : packoffset(c0);
};


static float4 gl_Position;
static int gl_InstanceIndex;
cbuffer SPIRV_Cross_VertexInfo : register(b15, space9)
{
    int SPIRV_Cross_BaseVertex;
    int SPIRV_Cross_BaseInstance;
};

static float3 inPos;
static float2 vUV;
static float2 inUV;
static uint vInstance;
static float3 inNormal;
static float4 inTangent;
static float2 inUV1;

struct SPIRV_Cross_Input
{
    float3 inPos : TEXCOORD0;
    float3 inNormal : TEXCOORD1;
    float2 inUV : TEXCOORD2;
    float4 inTangent : TEXCOORD3;
    float2 inUV1 : TEXCOORD4;
    uint gl_InstanceIndex : SV_InstanceID;
};

struct SPIRV_Cross_Output
{
    float2 vUV : TEXCOORD0;
    nointerpolation uint vInstance : TEXCOORD1;
    float4 gl_Position : SV_Position;
};

void vert_main()
{
    uint iid = uint(gl_InstanceIndex);
    InstanceGPU _30;
    _30.model = asfloat(uint4x4(_25.Load4(iid * 160 + 0), _25.Load4(iid * 160 + 16), _25.Load4(iid * 160 + 32), _25.Load4(iid * 160 + 48)));
    _30.normalMat = asfloat(uint4x4(_25.Load4(iid * 160 + 64), _25.Load4(iid * 160 + 80), _25.Load4(iid * 160 + 96), _25.Load4(iid * 160 + 112)));
    _30.meta = _25.Load4(iid * 160 + 128);
    _30.lights = _25.Load4(iid * 160 + 144);
    InstanceGPU I;
    I.model = _30.model;
    I.normalMat = _30.normalMat;
    I.meta = _30.meta;
    I.lights = _30.lights;
    float4 lp = float4(inPos, 1.0f);
    float4 wp = mul(lp, I.model);
    gl_Position = mul(wp, _67_lightViewProj);
    vUV = inUV;
    vInstance = iid;
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_InstanceIndex = int(stage_input.gl_InstanceIndex) + SPIRV_Cross_BaseInstance;
    inPos = stage_input.inPos;
    inUV = stage_input.inUV;
    inNormal = stage_input.inNormal;
    inTangent = stage_input.inTangent;
    inUV1 = stage_input.inUV1;
    vert_main();
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vUV = vUV;
    stage_output.vInstance = vInstance;
    return stage_output;
}
