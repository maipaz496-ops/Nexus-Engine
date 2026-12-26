// Made by tools/shaders/build_metal.py from shaders/glsl/scene.vert NX_SHADOW. Do not edit.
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

struct NxShadowView
{
    float4x4 lightViewProj;
};

struct vs_shadow_out
{
    float2 vUV [[user(locn0)]];
    uint vInstance [[user(locn1)]];
    float4 gl_Position [[position]];
};

struct vs_shadow_in
{
    float3 inPos [[attribute(0)]];
    float2 inUV [[attribute(2)]];
};

vertex vs_shadow_out vs_shadow(vs_shadow_in in [[stage_in]], const device NxInstances& _25 [[buffer(2)]], constant NxShadowView& _67 [[buffer(7)]], uint gl_InstanceIndex [[instance_id]])
{
    vs_shadow_out out = {};
    uint iid = uint(int(gl_InstanceIndex));
    InstanceGPU I;
    I.model = _25.inst[iid].model;
    I.normalMat = _25.inst[iid].normalMat;
    I.meta = _25.inst[iid].meta;
    I.lights = _25.inst[iid].lights;
    float4 lp = float4(in.inPos, 1.0);
    float4 wp = I.model * lp;
    out.gl_Position = _67.lightViewProj * wp;
    out.vUV = in.inUV;
    out.vInstance = iid;
    return out;
}

