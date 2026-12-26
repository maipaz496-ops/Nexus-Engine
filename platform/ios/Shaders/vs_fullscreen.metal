// Made by tools/shaders/build_metal.py from shaders/glsl/fullscreen.vert . Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct vs_fullscreen_out
{
    float2 vUV [[user(locn0)]];
    float4 gl_Position [[position]];
};

vertex vs_fullscreen_out vs_fullscreen(uint gl_VertexIndex [[vertex_id]])
{
    vs_fullscreen_out out = {};
    uint vid = uint(int(gl_VertexIndex));
    float2 p = (float2(float((vid << uint(1)) & 2u), float(vid & 2u)) * 2.0) - float2(1.0);
    out.gl_Position = float4(p, 0.0, 1.0);
    out.vUV = float2((p.x * 0.5) + 0.5, 0.5 - (p.y * 0.5));
    return out;
}

