// Made by tools/shaders/build_metal.py from shaders/glsl/particle.vert . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"
#pragma clang diagnostic ignored "-Wmissing-braces"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

template<typename T, size_t Num>
struct spvUnsafeArray
{
    T elements[Num ? Num : 1];
    
    thread T& operator [] (size_t pos) thread
    {
        return elements[pos];
    }
    constexpr const thread T& operator [] (size_t pos) const thread
    {
        return elements[pos];
    }
    
    device T& operator [] (size_t pos) device
    {
        return elements[pos];
    }
    constexpr const device T& operator [] (size_t pos) const device
    {
        return elements[pos];
    }
    
    constexpr const constant T& operator [] (size_t pos) const constant
    {
        return elements[pos];
    }
    
    threadgroup T& operator [] (size_t pos) threadgroup
    {
        return elements[pos];
    }
    constexpr const threadgroup T& operator [] (size_t pos) const threadgroup
    {
        return elements[pos];
    }
};

struct ParticleInstance
{
    float3 pos;
    float size;
    float4 color;
    float rotation;
    float frame;
    float pad0;
    float pad1;
};

struct ParticleInstance_1
{
    packed_float3 pos;
    float size;
    float4 color;
    float rotation;
    float frame;
    float pad0;
    float pad1;
};

struct NxParticles
{
    ParticleInstance_1 inst[1];
};

struct NxParticleParams
{
    float4x4 viewProj;
    float4 right;
    float4 up;
    float4 sheet;
};

constant spvUnsafeArray<float2, 6> _83 = spvUnsafeArray<float2, 6>({ float2(-1.0), float2(1.0, -1.0), float2(-1.0, 1.0), float2(-1.0, 1.0), float2(1.0, -1.0), float2(1.0) });

struct vs_particle_out
{
    float2 vUV [[user(locn0)]];
    float4 vColor [[user(locn1)]];
    float4 gl_Position [[position]];
};

static inline __attribute__((always_inline))
float fmodf(thread const float& x, thread const float& y)
{
    return x - (y * trunc(x / y));
}

vertex vs_particle_out vs_particle(const device NxParticles& _44 [[buffer(0)]], constant NxParticleParams& P [[buffer(1)]], uint gl_VertexIndex [[vertex_id]], uint gl_InstanceIndex [[instance_id]])
{
    vs_particle_out out = {};
    uint vid = uint(int(gl_VertexIndex));
    uint iid = uint(int(gl_InstanceIndex));
    ParticleInstance I;
    I.pos = float3(_44.inst[iid].pos);
    I.size = _44.inst[iid].size;
    I.color = _44.inst[iid].color;
    I.rotation = _44.inst[iid].rotation;
    I.frame = _44.inst[iid].frame;
    I.pad0 = _44.inst[iid].pad0;
    I.pad1 = _44.inst[iid].pad1;
    float2 c = _83[vid];
    if (I.pad0 > 0.0)
    {
        float3 a = fast::normalize(float3(I.rotation, -1.0, I.pad1));
        float3 b = fast::normalize(cross(a, cross(P.right.xyz, P.up.xyz)) + float3(9.9999997473787516355514526367188e-06));
        out.gl_Position = P.viewProj * float4((I.pos + (b * ((c.x * 0.5) * I.size))) + (a * ((c.y * 0.5) * I.pad0)), 1.0);
        out.vUV = (float2(I.frame, 0.0) + float2((c.x * 0.5) + 0.5, (c.y * 0.5) + 0.5)) * float2(P.sheet.z, P.sheet.w);
        out.vColor = I.color;
        return out;
    }
    float s = sin(I.rotation);
    float co = cos(I.rotation);
    float2 r = float2((c.x * co) - (c.y * s), (c.x * s) + (c.y * co)) * (0.5 * I.size);
    float3 world = (I.pos + (P.right.xyz * r.x)) + (P.up.xyz * r.y);
    out.gl_Position = P.viewProj * float4(world, 1.0);
    float2 uv = (c * 0.5) + float2(0.5);
    uv.y = 1.0 - uv.y;
    float cols = P.sheet.x;
    float fr = floor(I.frame);
    float param = fr;
    float param_1 = cols;
    float cx = fmodf(param, param_1);
    float cy = floor(fr / cols);
    out.vUV = (float2(cx, cy) + uv) * float2(P.sheet.z, P.sheet.w);
    out.vColor = I.color;
    return out;
}

