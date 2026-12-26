// Made by tools/shaders/build_metal.py from shaders/glsl/debug_line.frag . Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct fs_debug_line_out
{
    float4 outColor [[color(0)]];
};

struct fs_debug_line_in
{
    float4 vColor [[user(locn0)]];
};

fragment fs_debug_line_out fs_debug_line(fs_debug_line_in in [[stage_in]])
{
    fs_debug_line_out out = {};
    out.outColor = in.vColor;
    return out;
}

