// Made by tools/shaders/build_metal.py from shaders/glsl/fullscreen.vert NX_SKY. Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct vs_sky_out
{
    float2 vUV [[user(locn0)]];
    float4 gl_Position [[position]];
};

vertex vs_sky_out vs_sky(uint gl_VertexIndex [[vertex_id]])
{
    vs_sky_out out = {};
    uint vid = uint(int(gl_VertexIndex));
    float2 p = (float2(float((vid << uint(1)) & 2u), float(vid & 2u)) * 2.0) - float2(1.0);
    out.gl_Position = float4(p, 1.0, 1.0);
    out.vUV = float2((p.x * 0.5) + 0.5, 0.5 - (p.y * 0.5));
    return out;
}

