#version 450
// vs_studio: the interface of RAGON Studio (Dear ImGui). Corners and indices are read from storage buffers, so no vertex layout is needed: 0 = corners (pos.xy, uv.xy as floats, colour RGBA8), 1 = indices, 2 = P.
layout(std430, set = 0, binding = 0) readonly buffer NxCorners { uint corners[]; };
layout(std430, set = 0, binding = 1) readonly buffer NxOrder { uint order[]; };
layout(std140, set = 0, binding = 2) uniform NxDraw { vec4 place; uvec4 first; } P;      // place: size of the window in units of the interface, its corner; first: index, corner
layout(location = 0) out vec2 vUV;
layout(location = 1) out vec4 vColor;
vec3 toLinear(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c)); }
void main() {
  uint i = (order[P.first.x + uint(gl_VertexIndex)] + P.first.y) * 5u; vec2 p = vec2(uintBitsToFloat(corners[i]), uintBitsToFloat(corners[i + 1u])); vec4 c = unpackUnorm4x8(corners[i + 4u]);
  vUV = vec2(uintBitsToFloat(corners[i + 2u]), uintBitsToFloat(corners[i + 3u])); vColor = vec4(toLinear(c.rgb), c.a); p = (p - P.place.zw) / P.place.xy; gl_Position = vec4(p.x * 2.0 - 1.0, 1.0 - p.y * 2.0, 0.0, 1.0);
}
