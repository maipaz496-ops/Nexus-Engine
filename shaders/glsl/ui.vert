#version 450
// vs_ui: the game's own interface, one instance per quad (engine/render/Ui.h). Buffers (vertex stage, set 0): 0 = UiQuad[], 1 = size of the screen in pixels.
struct UiQuad { vec4 rect, uv, color, shape; };
layout(std430, set = 0, binding = 0) readonly buffer NxQuads { UiQuad quads[]; };
layout(std140, set = 0, binding = 1) uniform NxScreen { vec4 size; } P;
layout(location = 0) out vec2 vUV;
layout(location = 1) out vec2 vAt;
layout(location = 2) flat out vec4 vColor;
layout(location = 3) flat out vec4 vShape;
layout(location = 4) flat out vec2 vHalf;
void main() {
  UiQuad q = quads[uint(gl_InstanceIndex)];
  const vec2 corner[6] = vec2[6](vec2(0, 0), vec2(1, 0), vec2(0, 1), vec2(0, 1), vec2(1, 0), vec2(1, 1));
  vec2 c = corner[uint(gl_VertexIndex)], p = q.rect.xy + c * q.rect.zw;
  vUV = mix(q.uv.xy, q.uv.zw, c); vHalf = q.rect.zw * 0.5; vAt = (c - 0.5) * q.rect.zw; vColor = q.color; vShape = q.shape;
  gl_Position = vec4(p.x / P.size.x * 2.0 - 1.0, 1.0 - p.y / P.size.y * 2.0, 0.0, 1.0);
}
