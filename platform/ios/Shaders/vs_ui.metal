// Made by tools/shaders/build_metal.py from shaders/glsl/ui.vert . Do not edit.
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

struct UiQuad
{
    float4 rect;
    float4 uv;
    float4 color;
    float4 shape;
};

struct UiQuad_1
{
    float4 rect;
    float4 uv;
    float4 color;
    float4 shape;
};

struct NxQuads
{
    UiQuad_1 quads[1];
};

struct NxScreen
{
    float4 size;
};

constant spvUnsafeArray<float2, 6> _49 = spvUnsafeArray<float2, 6>({ float2(0.0), float2(1.0, 0.0), float2(0.0, 1.0), float2(0.0, 1.0), float2(1.0, 0.0), float2(1.0) });

struct vs_ui_out
{
    float2 vUV [[user(locn0)]];
    float2 vAt [[user(locn1)]];
    float4 vColor [[user(locn2)]];
    float4 vShape [[user(locn3)]];
    float2 vHalf [[user(locn4)]];
    float4 gl_Position [[position]];
};

vertex vs_ui_out vs_ui(const device NxQuads& _15 [[buffer(0)]], constant NxScreen& P [[buffer(1)]], uint gl_InstanceIndex [[instance_id]], uint gl_VertexIndex [[vertex_id]])
{
    vs_ui_out out = {};
    uint _22 = uint(int(gl_InstanceIndex));
    UiQuad q;
    q.rect = _15.quads[_22].rect;
    q.uv = _15.quads[_22].uv;
    q.color = _15.quads[_22].color;
    q.shape = _15.quads[_22].shape;
    float2 c = _49[uint(int(gl_VertexIndex))];
    float2 p = q.rect.xy + (c * q.rect.zw);
    out.vUV = mix(q.uv.xy, q.uv.zw, c);
    out.vHalf = q.rect.zw * 0.5;
    out.vAt = (c - float2(0.5)) * q.rect.zw;
    out.vColor = q.color;
    out.vShape = q.shape;
    out.gl_Position = float4(((p.x / P.size.x) * 2.0) - 1.0, 1.0 - ((p.y / P.size.y) * 2.0), 0.0, 1.0);
    return out;
}

