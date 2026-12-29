// Made by tools/shaders/build_metal.py from shaders/glsl/studio.vert . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxOrder
{
    uint order[1];
};

struct NxDraw
{
    float4 place;
    uint4 first;
};

struct NxCorners
{
    uint corners[1];
};

struct vs_studio_out
{
    float2 vUV [[user(locn0)]];
    float4 vColor [[user(locn1)]];
    float4 gl_Position [[position]];
};

static inline __attribute__((always_inline))
float3 toLinear(thread const float3& c)
{
    return mix(c / float3(12.9200000762939453125), pow((c + float3(0.054999999701976776123046875)) / float3(1.05499994754791259765625), float3(2.400000095367431640625)), step(float3(0.040449999272823333740234375), c));
}

vertex vs_studio_out vs_studio(const device NxCorners& _73 [[buffer(0)]], const device NxOrder& _40 [[buffer(1)]], constant NxDraw& P [[buffer(2)]], uint gl_VertexIndex [[vertex_id]])
{
    vs_studio_out out = {};
    uint i = (_40.order[P.first.x + uint(int(gl_VertexIndex))] + P.first.y) * 5u;
    float2 p = float2(as_type<float>(_73.corners[i]), as_type<float>(_73.corners[i + 1u]));
    float4 c = unpack_unorm4x8_to_float(_73.corners[i + 4u]);
    out.vUV = float2(as_type<float>(_73.corners[i + 2u]), as_type<float>(_73.corners[i + 3u]));
    float3 param = c.xyz;
    out.vColor = float4(toLinear(param), c.w);
    p = (p - P.place.zw) / P.place.xy;
    out.gl_Position = float4((p.x * 2.0) - 1.0, 1.0 - (p.y * 2.0), 0.0, 1.0);
    return out;
}

