#version 450
// shape.x 3 = the colour picture of the layer, with round corners (y radius).
// fs_ui: shape.x 0 = box with round corners (y radius, z border: 0 filled), 1 = picture or letter (ink in the red channel), 2 = part of a ring (y inner radius, z from, w to; turns, clockwise from the top).
layout(location = 0) in vec2 vUV;
layout(location = 1) in vec2 vAt;
layout(location = 2) flat in vec4 vColor;
layout(location = 3) flat in vec4 vShape;
layout(location = 4) flat in vec2 vHalf;
layout(location = 0) out vec4 outColor;
layout(set = 2, binding = 0) uniform texture2D tAtlas;
layout(set = 2, binding = 1) uniform texture2D tPicture;
layout(set = 3, binding = 0) uniform sampler smp;
void main() {
  float ink = texture(sampler2D(tAtlas, smp), vUV).r, a;
  if (vShape.x > 1.5 && vShape.x < 2.5) {
    float d = length(vAt); a = clamp(vHalf.x - d, 0.0, 1.0) * clamp(d - vShape.y, 0.0, 1.0);
    float t = fract(atan(vAt.x, -vAt.y) / 6.28318531 + 1.0); if (t < vShape.z || t > vShape.w) a = 0.0;
    if (any(greaterThan(abs(vUV - 0.5), vec2(0.5)))) a = 0.0;      // rings on the map stay inside its window (vUV 0..1 there; 0 for the others)
  } else if (vShape.x > 0.5 && vShape.x < 1.5) a = ink;
  else {
    vec2 q = abs(vAt) - vHalf + vShape.y; float d = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - vShape.y;
    a = clamp(0.5 - d, 0.0, 1.0); if (vShape.z > 0.0) a *= clamp(d + vShape.z + 0.5, 0.0, 1.0);
  }
  vec3 c = vColor.rgb; if (vShape.x > 2.5) { vec4 p = texture(sampler2D(tPicture, smp), vUV); c *= p.rgb; a *= p.a; }
  a *= vColor.a; outColor = vec4(c * a, a);
}
