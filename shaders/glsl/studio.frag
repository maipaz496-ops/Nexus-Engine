#version 450
// fs_studio: letters, icons and pictures of RAGON Studio; what lies outside the clip rectangle (pixels) is left out.
layout(location = 0) in vec2 vUV;
layout(location = 1) in vec4 vColor;
layout(location = 0) out vec4 outColor;
layout(std140, set = 1, binding = 0) uniform NxClip { vec4 clip; } P;
layout(set = 2, binding = 0) uniform texture2D tTex;
layout(set = 3, binding = 0) uniform sampler smp;
void main() {
  if (gl_FragCoord.x < P.clip.x || gl_FragCoord.y < P.clip.y || gl_FragCoord.x > P.clip.z || gl_FragCoord.y > P.clip.w) discard;
  vec4 t = textureLod(sampler2D(tTex, smp), vUV, 0.0); t.rgb = mix(t.rgb / 12.92, pow((t.rgb + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), t.rgb)); vec4 c = vColor * t; outColor = vec4(c.rgb * c.a, c.a);
}
