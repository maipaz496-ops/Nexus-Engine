// Made by tools/shaders/build_metal.py from shaders/glsl/scene.vert NX_MAIN NX_SKINNED. Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct InstanceGPU
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct InstanceGPU_1
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct NxInstances
{
    InstanceGPU_1 inst[1];
};

struct NxBones
{
    float4x4 bones[1];
};

struct FrameUniforms
{
    float4x4 viewProj;
    float4x4 view;
    float4x4 proj;
    float4x4 invViewProj;
    float4x4 prevViewProj;
    float4x4 invProj;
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

struct NxFrameBlock
{
    FrameUniforms f;
};

struct vs_main_skinned_out
{
    float3 vWorldPos [[user(locn0)]];
    float3 vNormal [[user(locn1)]];
    float4 vTangent [[user(locn2)]];
    float2 vUV [[user(locn3)]];
    float2 vUV1 [[user(locn4)]];
    float vViewDepth [[user(locn5)]];
    uint vInstance [[user(locn6)]];
    float4 gl_Position [[position]];
};

struct vs_main_skinned_in
{
    float3 inPos [[attribute(0)]];
    float3 inNormal [[attribute(1)]];
    float2 inUV [[attribute(2)]];
    float4 inTangent [[attribute(3)]];
    float2 inUV1 [[attribute(4)]];
    uint4 inJoints [[attribute(5)]];
    float4 inWeights [[attribute(6)]];
};

vertex vs_main_skinned_out vs_main_skinned(vs_main_skinned_in in [[stage_in]], constant NxFrameBlock& _169 [[buffer(1)]], const device NxInstances& _25 [[buffer(2)]], const device NxBones& _54 [[buffer(9)]], uint gl_InstanceIndex [[instance_id]])
{
    vs_main_skinned_out out = {};
    uint iid = uint(int(gl_InstanceIndex));
    InstanceGPU I;
    I.model = _25.inst[iid].model;
    I.normalMat = _25.inst[iid].normalMat;
    I.meta = _25.inst[iid].meta;
    I.lights = _25.inst[iid].lights;
    uint base = I.meta.w >> uint(8);
    float4x4 _71 = _54.bones[base + in.inJoints.x] * in.inWeights.x;
    float4x4 _81 = _54.bones[base + in.inJoints.y] * in.inWeights.y;
    float4x4 _94 = float4x4(_71[0] + _81[0], _71[1] + _81[1], _71[2] + _81[2], _71[3] + _81[3]);
    float4x4 _104 = _54.bones[base + in.inJoints.z] * in.inWeights.z;
    float4x4 _117 = float4x4(_94[0] + _104[0], _94[1] + _104[1], _94[2] + _104[2], _94[3] + _104[3]);
    float4x4 _126 = _54.bones[base + in.inJoints.w] * in.inWeights.w;
    float4x4 S = float4x4(_117[0] + _126[0], _117[1] + _126[1], _117[2] + _126[2], _117[3] + _126[3]);
    float4 lp = S * float4(in.inPos, 1.0);
    float4 wp = I.model * lp;
    out.gl_Position = _169.f.viewProj * wp;
    out.vUV = in.inUV;
    out.vInstance = iid;
    float3 sn = (S * float4(in.inNormal, 0.0)).xyz;
    float3 st = (S * float4(in.inTangent.xyz, 0.0)).xyz;
    out.vWorldPos = wp.xyz;
    out.vNormal = (I.normalMat * float4(sn, 0.0)).xyz;
    out.vTangent = float4((I.model * float4(st, 0.0)).xyz, in.inTangent.w * as_type<float>(I.meta.y));
    out.vUV1 = in.inUV1;
    out.vViewDepth = -(_169.f.view * wp).z;
    return out;
}

