// Sky / fog / atmosphere (platform/ios/App/ShaderCommon.h skyRadiance etc.). Fragment stage only; needs nx_types.glsl and the sky map at (set 2, binding 11) + sampler 0.
#ifndef NX_SKY_GLSL
#define NX_SKY_GLSL
layout(set = NX_SET_TEX, binding = 11) uniform texture2D tSkyMap;
layout(set = NX_SET_SMP, binding = 0) uniform sampler sSky;

vec3 equirect(vec3 d) {
  float u = atan(d.x, -d.z) / (2.0 * kPI) + 0.5, v = acos(clamp(d.y, -1.0, 1.0)) / kPI;
  return textureLod(sampler2D(tSkyMap, sSky), vec2(u, v), 0.0).rgb;
}
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise2(vec2 p) { vec2 i = floor(p), fr = fract(p); fr = fr * fr * (3.0 - 2.0 * fr);
  return mix(mix(hash21(i), hash21(i + vec2(1, 0)), fr.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), fr.x), fr.y); }
float cloudDensity(vec2 p, float coverage) {
#ifdef NX_LITE   // two octaves with the weight of four
  float m = 0.62 * vnoise2(p) + 0.3175 * vnoise2(p * 2.03 + 17.0), th = 1.0 - coverage; return smoothstep(th - 0.08, th + 0.22, m);
#else
  float n = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { n += a * vnoise2(p); p = p * 2.03 + 17.0; a *= 0.5; }
  float thr = 1.0 - coverage; return smoothstep(thr - 0.08, thr + 0.22, n);
#endif
}
// Moon disc: orthographic view of a sphere lit by the sun (phase from the real sun direction, nudged towards full so it lights the night), with dark seas, two sizes of craters and a soft glow.
float moonCraters(vec2 p, float scale, float seed) {   // > 0 bright rim, < 0 darker floor
  vec2 g = p * scale, c = floor(g); float o = 0.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 k = c + vec2(float(x), float(y)); float h = hash21(k + seed); if (h < 0.45) continue;
    float rad = 0.16 + 0.26 * hash21(k + seed + 4.7), q = length(g - k - 0.25 - 0.5 * vec2(hash21(k + seed + 1.3), hash21(k + seed + 2.9))) / rad;
    o += smoothstep(0.35, 0.0, abs(q - 1.0)) * 0.6 - smoothstep(1.0, 0.55, q) * 0.5; }
  return o;
}
vec3 moonLayer(vec3 d, vec3 col, vec3 m, vec3 sunD, float intensity) {
  float cm = dot(d, m);
  const float R = 0.030;                                  // radius in radians: larger than life, like the sun of the presets
  vec3 rt = normalize(cross(vec3(0.0, 1.0, 0.0), m) + vec3(1e-5, 0.0, 0.0)), up = cross(m, rt);
  vec2 p = vec2(dot(d, rt), dot(d, up)) / R; float r = length(p), aa = max(fwidth(r), 1e-3); if (cm < 0.97) return col;
  col += vec3(0.55, 0.65, 0.85) * intensity * (0.11 * exp(-max(r - 1.0, 0.0) * 1.6) + 0.035 * exp(-max(r - 1.0, 0.0) * 0.45));
  float edge = 1.0 - smoothstep(1.0 - aa, 1.0 + aa * 0.5, r); if (edge <= 0.0) return col;
  float z = sqrt(max(0.0, 1.0 - min(r * r, 1.0))); vec2 s = p / (0.62 + 0.38 * z);   // stretch towards the limb: reads as a ball
  float sea = 0.0, a = 0.5; vec2 q = s * 1.7 + vec2(3.7, 8.2); for (int i = 0; i < 4; i++) { sea += a * vnoise2(q); q = q * 2.07 + 11.3; a *= 0.5; }
  float albedo = mix(0.95, 0.40, smoothstep(0.40, 0.60, sea)) * (0.90 + 0.20 * vnoise2(s * 14.0 + 2.0));
  albedo += 0.20 * moonCraters(s, 3.2, 7.0) + 0.14 * moonCraters(s, 7.5, 31.0);
  vec3 L = vec3(dot(sunD, rt), dot(sunD, up), -dot(sunD, m)); L = normalize(L + vec3(0.0, 0.0, 0.85)); float lit = smoothstep(-0.06, 0.30, dot(vec3(p, z), L));
  vec3 surf = vec3(1.0, 0.97, 0.90) * saturate(albedo) * (0.72 + 0.28 * z) * (0.02 + 0.98 * lit) * intensity * 0.78;
  return mix(col, surf + col, edge);
}
// Clouds with body, for skies that come with a noise picture (Renderer::setCloudTexture, f.skyHorizon.w = 0.25): a slab of cloud above the city, crossed in a few steps. Its floor is flat and dark, the tops
// are heaped; light is what a second look towards the sun lets through, with a bright seam against it. Behind it a veil of cirrus. At night the city lights the bellies.
vec4 cloudTex(vec2 p) { return textureLod(sampler2D(tSkyMap, sSky), p, 0.0); }
vec3 cloudSlab(vec3 d, vec3 col, float day) {
  float cov = f.cloudParams.x, dark = f.cloudParams.y, tm = f.cloudParams.z; float inv = 1.0 / (d.y + 0.14); vec2 p = d.xz * inv, w = vec2(tm * 0.0011, tm * 0.00045); float low = smoothstep(0.015, 0.16, d.y);
  vec3 Ld = f.sunDir.y > -0.06 ? f.sunDir.xyz : normalize(f.moonDir.xyz); vec3 beam = f.sunDir.y > -0.06 ? f.sunColor.rgb * 0.34 : vec3(0.30, 0.36, 0.52) * f.moonDir.w * 0.30;
  float mu = saturate(dot(d, Ld)), seam = mu * mu; seam *= seam; seam *= seam; float s4 = seam * seam; s4 *= s4; vec3 up = f.skyZenith.rgb, side = f.skyHorizon.rgb;
  float ci = textureLod(sampler2D(tSkyMap, sSky), p * vec2(0.055, 0.075) + w * 0.6 + 0.3, 1.0).b; ci = smoothstep(0.50, 1.0, ci) * 0.05 * low; col = mix(col, side * 0.85 + beam * (0.75 + 1.6 * seam), ci);
  float th = 1.02 - cov * 1.02, T = 1.0; vec3 sum = vec3(0.0); vec2 toSun = Ld.xz * (0.030 / (0.25 + abs(Ld.y))); float jit = 0.5 + 0.09 * (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5);
#ifdef NX_PC
  const int n = 24;
#elif defined(NX_LITE)
  const int n = 4;
#else
  const int n = 6;
#endif
  vec3 glow = f.fogColor.rgb * (1.0 - day) * 1.35;
  for (int i = 0; i < n; i++) {
    float h = (float(i) + jit) / float(n); vec2 q = p * (1.0 + 0.16 * h) * 0.105 + w; vec4 a = cloudTex(q); float shape = a.r - th - 0.34 * h * h - 0.05 * (1.0 - h); if (shape < -0.10) continue;
    float e = cloudTex(q * 3.7 + w * 1.3).g; float r = saturate((shape - (1.0 - e) * 0.13 * (0.4 + h)) * 4.2); if (r <= 0.0) continue;
    float b = cloudTex(q + toSun).r - th - 0.34 * (h + 0.35) * (h + 0.35), lit = exp(-max(b, 0.0) * mix(5.5, 9.0, dark)); lit = mix(lit, 1.0, 0.10) * (0.45 + 0.55 * h);
    vec3 c = beam * lit * (1.0 + 1.5 * seam + 5.0 * s4 * (1.0 - r)) + mix(side * 0.42, up * 0.75 + side * 0.25, h) * (0.62 + 0.38 * h) * (1.0 - 0.62 * dark) + glow * (1.0 - h);
    float o = 1.0 - exp(-r * (9.0 / float(n))); sum += c * o * T; T *= 1.0 - o; if (T < 0.03) break; }
  return mix(col, col * T + sum, low); }
vec3 skyLayers(vec3 d, vec3 col, bool withSun) {
  float day = saturate(f.sunDir.y * 4.0 + 0.3);
  if (withSun && d.y > 0.0) {
    float night = (1.0 - day) * f.cloudParams.w;
    if (night > 0.0) {
      vec3 q = d * 260.0, cell = floor(q); float h = hash21(cell.xy + cell.z * 7.0);
      if (h > 0.9955) { vec3 jit = vec3(hash21(cell.yz + 3.1), hash21(cell.zx + 5.7), hash21(cell.xy + 9.3)) * 0.5 + 0.25;
        float r = length(q - (cell + jit)); float rad = 0.10 + 0.16 * hash21(cell.xz + 1.7);
        float tw = 0.75 + 0.25 * sin(f.cloudParams.z * (1.5 + 3.0 * h) + h * 200.0);
        col += smoothstep(rad, 0.0, r) * night * tw * (0.5 + 0.5 * hash21(cell.yz)) * saturate(d.y * 4.0); } }
    if (f.moonDir.w > 0.0) col = mix(moonLayer(d, col, normalize(f.moonDir.xyz), f.sunDir.xyz, f.moonDir.w), col, 0.9 * f.cloudParams.x);   // thick clouds hide it
  }
  float cov = f.cloudParams.x;
  if (f.skyHorizon.w > 0.1) { if (d.y > 0.015) col = cloudSlab(d, col, day); }
  else if (cov > 0.01 && d.y > 0.02) {
    vec2 uv = d.xz / (d.y + 0.2) * 1.6 + vec2(f.cloudParams.z * 0.02, f.cloudParams.z * 0.008);
    float c = cloudDensity(uv, cov) * saturate(d.y * 5.0);
    float lit = saturate(0.35 + 0.65 * saturate(f.sunDir.y + 0.2)) * (1.0 - 0.7 * f.cloudParams.y);
    vec3 cc = (f.skyZenith.rgb * 0.8 + f.sunColor.rgb * 0.15) * lit + f.skyHorizon.rgb * 0.2;
    col = mix(col, cc, c * (0.55 + 0.4 * cov));
  }
  return col;
}
vec3 sunLayer(vec3 d, float t, bool withDisc) {
  float cosT = dot(d, f.sunDir.xyz); if (cosT <= 0.0) return vec3(0.0);
  float R = 0.0047 * max(f.sunDir.w, 0.1);
  float x = length(cross(d, f.sunDir.xyz)) / R, aa = max(fwidth(x), 1e-3), wide = smoothstep(0.0, 0.45, cosT);   // the derivative before any way out: after one it is undefined (Metal drew a dotted ring there); the halo ends softly, not at a plane
  float cloud = f.cloudParams.x;
  vec3 warm = vec3(1.0, 0.80, 0.58);
#ifdef NX_LITE   // far from the disc only the wide halo is left
  if (x > 30.0) return f.sunColor.rgb * warm * (wide * 0.30 / (1.0 + (x * x) * 0.035) * (1.0 - 0.6 * cloud) * smoothstep(-0.0015, 0.0015, t));
#endif
  vec3 sun = vec3(0.0);
  float glow = exp(-x * 0.9) * 0.55 + exp(-x * 0.18) * 0.16;
  float halo = 0.30 / (1.0 + (x * x) * 0.035) * wide;
  sun += mix(vec3(1.0), warm, saturate(x * 0.15)) * (glow + halo) * (1.0 - 0.6 * cloud);
  if (withDisc) {
    float edge = 1.0 - smoothstep(1.0 - aa, 1.0 + aa, x);
    float mu = sqrt(saturate(1.0 - x * x));
    vec3 limb = saturate(1.0 - vec3(0.42, 0.68, 0.90) * (1.0 - mu));
    sun += limb * edge * 60.0 * (1.0 - 0.95 * cloud);
  }
  float horizon = withDisc ? smoothstep(-0.0015, 0.0015, t) : saturate(t * 8.0 + 1.0);
  return f.sunColor.rgb * sun * horizon;
}
vec3 skyRadiance(vec3 d, bool withSun) {
  vec3 col;
  if (f.skyHorizon.w > 0.5) col = equirect(d) * f.sunColor.w;
  else {
    float t = d.y;
    col = t >= 0.0 ? mix(f.skyHorizon.rgb, f.skyZenith.rgb, pow(saturate(t), 0.45))
                   : mix(f.skyHorizon.rgb, f.groundColor.rgb, saturate(-t * 4.0));
    float cosT = dot(d, f.sunDir.xyz);
    const float g = 0.76;
    float mb = max(1e-4, 1.0 + g * g - 2.0 * g * cosT), mie = (1.0 - g * g) / (4.0 * kPI * mb * sqrt(mb));
    col += f.sunColor.rgb * mie * 0.025 * saturate(t * 8.0 + 1.0);
    col += sunLayer(d, t, withSun);
    col = skyLayers(d, col, withSun);
  }
  return col;
}
#endif
