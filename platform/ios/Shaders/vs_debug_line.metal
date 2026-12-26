// Made by tools/shaders/build_metal.py from shaders/glsl/debug_line.vert . Do not edit.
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

struct DebugLineGPU
{
    float4 p0;
    float4 p1;
    float4 color;
};

struct DebugLineGPU_1
{
    float4 p0;
    float4 p1;
    float4 color;
};

struct NxLines
{
    DebugLineGPU_1 lines[1];
};

struct NxDebugParams
{
    float4x4 viewProj;
    float4 viewport;
};

constant spvUnsafeArray<uint, 6> _206 = spvUnsafeArray<uint, 6>({ 0u, 1u, 2u, 2u, 1u, 3u });

struct vs_debug_line_out
{
    float4 vColor [[user(locn0)]];
    float4 gl_Position [[position]];
};

vertex vs_debug_line_out vs_debug_line(const device NxLines& _27 [[buffer(0)]], constant NxDebugParams& P [[buffer(1)]], uint gl_VertexIndex [[vertex_id]], uint gl_InstanceIndex [[instance_id]])
{
    vs_debug_line_out out = {};
    uint vid = uint(int(gl_VertexIndex));
    uint iid = uint(int(gl_InstanceIndex));
    DebugLineGPU L;
    L.p0 = _27.lines[iid].p0;
    L.p1 = _27.lines[iid].p1;
    L.color = _27.lines[iid].color;
    float4 c0 = P.viewProj * float4(L.p0.xyz, 1.0);
    float4 c1 = P.viewProj * float4(L.p1.xyz, 1.0);
    bool _77 = c0.w < 9.9999997473787516355514526367188e-05;
    bool _83;
    if (_77)
    {
        _83 = c1.w < 9.9999997473787516355514526367188e-05;
    }
    else
    {
        _83 = _77;
    }
    if (_83)
    {
        out.gl_Position = float4(2.0, 2.0, 2.0, 1.0);
        out.vColor = float4(0.0);
        return out;
    }
    if (c0.w < 9.9999997473787516355514526367188e-05)
    {
        float t = (9.9999997473787516355514526367188e-05 - c0.w) / (c1.w - c0.w);
        c0 = mix(c0, c1, float4(t));
    }
    else
    {
        if (c1.w < 9.9999997473787516355514526367188e-05)
        {
            float t_1 = (9.9999997473787516355514526367188e-05 - c1.w) / (c0.w - c1.w);
            c1 = mix(c1, c0, float4(t_1));
        }
    }
    float2 s0 = ((c0.xy / float2(c0.w)) * P.viewport.xy) * 0.5;
    float2 s1 = ((c1.xy / float2(c1.w)) * P.viewport.xy) * 0.5;
    float2 d = s1 - s0;
    float len = length(d);
    float2 _179;
    if (len > 9.9999997473787516355514526367188e-06)
    {
        _179 = d / float2(len);
    }
    else
    {
        _179 = float2(1.0, 0.0);
    }
    float2 dir = _179;
    float2 nrm = (float2(-dir.y, dir.x) * fast::max(L.p0.w, 1.0)) * 0.5;
    uint k = _206[vid];
    bool isB = (k & 2u) != 0u;
    float side = ((k & 1u) != 0u) ? 1.0 : (-1.0);
    float4 c = select(c0, c1, bool4(isB));
    float2 s = select(s0, s1, bool2(isB)) + (nrm * side);
    out.gl_Position = float4((s / (P.viewport.xy * 0.5)) * c.w, c.z, c.w);
    out.vColor = float4(L.color.xyz * L.color.w, L.color.w);
    return out;
}

