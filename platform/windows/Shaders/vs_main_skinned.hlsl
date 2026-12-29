// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene.vert NX_MAIN NX_SKINNED. Do not edit.
struct InstanceGPU
{
    row_major float4x4 model;
    row_major float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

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

ByteAddressBuffer _25 : register(t2, space0);
ByteAddressBuffer _54 : register(t9, space0);
cbuffer NxFrameBlock : register(b1, space0)
{
    FrameUniforms _169_f : packoffset(c0);
};


static float4 gl_Position;
static int gl_InstanceIndex;
cbuffer SPIRV_Cross_VertexInfo : register(b15, space9)
{
    int SPIRV_Cross_BaseVertex;
    int SPIRV_Cross_BaseInstance;
};

static uint4 inJoints;
static float4 inWeights;
static float3 inPos;
static float2 vUV;
static float2 inUV;
static uint vInstance;
static float3 inNormal;
static float4 inTangent;
static float3 vWorldPos;
static float3 vNormal;
static float4 vTangent;
static float2 vUV1;
static float2 inUV1;
static float vViewDepth;

struct SPIRV_Cross_Input
{
    float3 inPos : TEXCOORD0;
    float3 inNormal : TEXCOORD1;
    float2 inUV : TEXCOORD2;
    float4 inTangent : TEXCOORD3;
    float2 inUV1 : TEXCOORD4;
    uint4 inJoints : TEXCOORD5;
    float4 inWeights : TEXCOORD6;
    uint gl_InstanceIndex : SV_InstanceID;
};

struct SPIRV_Cross_Output
{
    float3 vWorldPos : TEXCOORD0;
    float3 vNormal : TEXCOORD1;
    float4 vTangent : TEXCOORD2;
    float2 vUV : TEXCOORD3;
    float2 vUV1 : TEXCOORD4;
    float vViewDepth : TEXCOORD5;
    nointerpolation uint vInstance : TEXCOORD6;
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
    uint base = I.meta.w >> uint(8);
    float4x4 _65 = asfloat(uint4x4(_54.Load4((base + inJoints.x) * 64 + 0), _54.Load4((base + inJoints.x) * 64 + 16), _54.Load4((base + inJoints.x) * 64 + 32), _54.Load4((base + inJoints.x) * 64 + 48)));
    float4x4 _71 = _65 * inWeights.x;
    float4x4 _78 = asfloat(uint4x4(_54.Load4((base + inJoints.y) * 64 + 0), _54.Load4((base + inJoints.y) * 64 + 16), _54.Load4((base + inJoints.y) * 64 + 32), _54.Load4((base + inJoints.y) * 64 + 48)));
    float4x4 _81 = _78 * inWeights.y;
    float4x4 _94 = float4x4(_71[0] + _81[0], _71[1] + _81[1], _71[2] + _81[2], _71[3] + _81[3]);
    float4x4 _101 = asfloat(uint4x4(_54.Load4((base + inJoints.z) * 64 + 0), _54.Load4((base + inJoints.z) * 64 + 16), _54.Load4((base + inJoints.z) * 64 + 32), _54.Load4((base + inJoints.z) * 64 + 48)));
    float4x4 _104 = _101 * inWeights.z;
    float4x4 _117 = float4x4(_94[0] + _104[0], _94[1] + _104[1], _94[2] + _104[2], _94[3] + _104[3]);
    float4x4 _123 = asfloat(uint4x4(_54.Load4((base + inJoints.w) * 64 + 0), _54.Load4((base + inJoints.w) * 64 + 16), _54.Load4((base + inJoints.w) * 64 + 32), _54.Load4((base + inJoints.w) * 64 + 48)));
    float4x4 _126 = _123 * inWeights.w;
    float4x4 S = float4x4(_117[0] + _126[0], _117[1] + _126[1], _117[2] + _126[2], _117[3] + _126[3]);
    float4 lp = mul(float4(inPos, 1.0f), S);
    float4 wp = mul(lp, I.model);
    gl_Position = mul(wp, _169_f.viewProj);
    vUV = inUV;
    vInstance = iid;
    float3 sn = mul(float4(inNormal, 0.0f), S).xyz;
    float3 st = mul(float4(inTangent.xyz, 0.0f), S).xyz;
    vWorldPos = wp.xyz;
    vNormal = mul(float4(sn, 0.0f), I.normalMat).xyz;
    vTangent = float4(mul(float4(st, 0.0f), I.model).xyz, inTangent.w * asfloat(I.meta.y));
    vUV1 = inUV1;
    vViewDepth = -mul(wp, _169_f.view).z;
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_InstanceIndex = int(stage_input.gl_InstanceIndex) + SPIRV_Cross_BaseInstance;
    inJoints = stage_input.inJoints;
    inWeights = stage_input.inWeights;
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
    stage_output.vWorldPos = vWorldPos;
    stage_output.vNormal = vNormal;
    stage_output.vTangent = vTangent;
    stage_output.vUV1 = vUV1;
    stage_output.vViewDepth = vViewDepth;
    return stage_output;
}
