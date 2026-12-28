#pragma once
// The one shader, in the common part of GLSL ES and Metal. Sizes in pixels, p = from the centre of the box.
#define IXA_SHADER_BODY R"(
float boxSd(vec2 p, vec2 h, float r, float cut) {
  vec2 q = abs(p) - h + r; float d = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - r;
  float c = abs(cut); if (c > 0.0) { d = max(d, (p.x + p.y - (h.x + h.y - c)) * 0.70711); if (cut < 0.0) d = max(d, (-p.x - p.y - (h.x + h.y - c)) * 0.70711); }
  return d; }
)"
