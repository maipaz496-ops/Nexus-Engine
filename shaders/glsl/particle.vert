#version 450
#extension GL_GOOGLE_include_directive : require
// vs_particle: instanced camera-facing sprites (6 vertices per instance). Vertex buffers: 0 = ParticleInstance[] (storage), 1 = ParticleParams.
#define NX_NO_FRAME
#include "nx_types.glsl"
#include "nx_particle.glsl"
layout(std430, set = 0, binding = 0) readonly buffer NxParticles { ParticleInstance inst[]; };
layout(std140, set = 0, binding = 1) uniform NxParticleParams { mat4 viewProj; vec4 right; vec4 up; vec4 sheet; } P;   // sheet: cols, rows, 1/cols, 1/rows
layout(location = 0) out vec2 vUV;
layout(location = 1) out vec4 vColor;
void main() {
  uint vid = uint(gl_VertexIndex), iid = uint(gl_InstanceIndex);
  ParticleInstance I = inst[iid];
  const vec2 corner[6] = vec2[6](vec2(-1,-1), vec2(1,-1), vec2(-1,1), vec2(-1,1), vec2(1,-1), vec2(1,1));
  vec2 c = corner[vid];
  if (I.pad0 > 0.0) {   // a streak: size wide, pad0 long, along the way it falls (rotation, -1, pad1), its flat side to the camera
    vec3 a = normalize(vec3(I.rotation, -1.0, I.pad1)), b = normalize(cross(a, cross(P.right.xyz, P.up.xyz)) + 1e-5); gl_Position = P.viewProj * vec4(I.pos + b * (c.x * 0.5 * I.size) + a * (c.y * 0.5 * I.pad0), 1.0);
    vUV = (vec2(I.frame, 0.0) + vec2(c.x * 0.5 + 0.5, c.y * 0.5 + 0.5)) * vec2(P.sheet.z, P.sheet.w); vColor = I.color; return; }
  float s = sin(I.rotation), co = cos(I.rotation);
  vec2 r = vec2(c.x * co - c.y * s, c.x * s + c.y * co) * (0.5 * I.size);
  vec3 world = I.pos + P.right.xyz * r.x + P.up.xyz * r.y;
  gl_Position = P.viewProj * vec4(world, 1.0);
  vec2 uv = c * 0.5 + 0.5; uv.y = 1.0 - uv.y;
  float cols = P.sheet.x; float fr = floor(I.frame);
  float cx = fmodf(fr, cols), cy = floor(fr / cols);
  vUV = (vec2(cx, cy) + uv) * vec2(P.sheet.z, P.sheet.w);
  vColor = I.color;
}
