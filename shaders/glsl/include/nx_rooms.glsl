// Rooms behind the upper windows ("interior mapping"): the flat pane looks into a box 3 m wide, one storey high and 4.5 m deep that shifts with the view angle.
// The material's base texture is an atlas of 4 x 4 rooms painted in perspective (tools/park_interiors.py); uv: 8 panes and 4 storeys per unit, two panes per room.
#ifndef NX_ROOMS_GLSL
#define NX_ROOMS_GLSL
// Walk-in ground floors: everything is unlit with its light computed at build time (tools/park_interiors.py). light.x = daylight through the glass, light.y = lamps; tint = TANGENT (a model turned by half a turn only flips its signs; quarter turns have to be modelled).
// Floors (rough < 0.5, tint.x = height of the ceiling) also mirror the grid of ceiling lamps (4.5 x 3.6 m) and the bright windows, with no extra pass.
vec3 nxInterior(vec3 albedo, vec3 tint, vec2 light, float rough, vec3 P, vec3 V, vec3 sky) {
  light *= 2.0; vec3 lum = sky * light.x * 1.7 + vec3(1.0, 0.90, 0.77) * light.y;
  if (rough >= 0.5) return albedo * tint * tint * lum;   // stored as square roots
  vec3 R = vec3(-V.x, V.y, -V.z); float up = max(R.y, 0.02), t = abs(tint.x) / up, fr = 1.0 - up; fr *= fr; fr *= fr; vec2 h = P.xz + R.xz * t, g = vec2(4.5, 3.6), q = abs((fract(h / g + 0.5) - 0.5) * g);
  float b = rough * (0.35 + 0.16 * t), lamp = (1.0 - smoothstep(1.5 - b, 1.5 + b, q.x)) * (1.0 - smoothstep(0.0, 0.05 + b, q.y)) * 0.10 / (0.05 + b) * clamp(1.5 - t * 0.06, 0.0, 1.0);
  float k = (0.05 + 0.75 * fr) * (1.0 - 0.45 * rough); vec3 room = lum * 0.42 + vec3(1.0, 0.92, 0.80) * lamp * 2.6 + sky * light.x * smoothstep(0.42, 0.06, up) * 1.5;
  return albedo * lum * (1.0 - k) + room * k; }
float roomHash(vec2 p, float s) { p = fract(p * vec2(0.1031, 0.1130) + s * 0.071); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); }
// N, T: wall normal and direction of +u; V: towards the eye; night 0..1; sky: daylight colour. tilt: tiny lean of each pane, so reflections break from pane to pane.
vec3 nxRoom(texture2D atlas, sampler smp, vec2 uv, vec3 N, vec3 T, vec3 V, float night, vec3 sky, vec3 tint, out vec2 tilt) {
  float lod = log2(max(max(length(dFdx(uv)), length(dFdy(uv))) * 1024.0, 1.0)); vec2 g = uv * 4.0, cell = floor(g), p = g - cell, key = cell + floor(N.xz * 7.0 + 0.5) * 17.0;
  vec2 pane = floor(uv * vec2(8.0, 4.0)); tilt = (vec2(roomHash(pane, 1.0), roomHash(pane, 2.0)) - 0.5) * 0.022;
  float r1 = roomHash(key, 3.0), r2 = roomHash(key, 4.0), r3 = roomHash(key, 5.0), r4 = roomHash(key, 6.0);
  vec3 d = vec3(-dot(V, T) / 3.0, V.y / 3.4, max(dot(V, N), 0.03) / 4.5); if (r3 > 0.5) { p.x = 1.0 - p.x; d.x = -d.x; }
  d.xy = mix(d.xy, vec2(1e-5), lessThan(abs(d.xy), vec2(1e-5))); vec2 t = (step(vec2(0.0), d.xy) - p) / d.xy; float k = min(min(t.x, t.y), 1.0 / d.z); vec3 hit = vec3(p, 0.0) + d * k;
  vec2 q = clamp(0.5 + (hit.xy - 0.5) / (1.0 + hit.z), 0.008, 0.992); vec3 c = textureLod(sampler2D(atlas, smp), (floor(vec2(r1, r2) * 3.999) + q) * 0.25, min(lod, 5.0)).rgb;
  float lamp = r4 < 0.46 ? 1.0 : 0.0; vec3 warm = mix(vec3(1.0, 0.72, 0.42), vec3(0.95, 0.98, 1.0), r1 * r1);
  vec3 light = sky * mix(0.95, 0.34, hit.z) + warm * lamp * mix(0.30, 1.0, night) + vec3(0.015, 0.02, 0.035) * night; c *= light;
  if (r2 < 0.42) { float w = 0.10 + 0.34 * r1, e = min(p.x, 1.0 - p.x); if (e < w) c = mix(vec3(0.62, 0.60, 0.56), vec3(0.45, 0.50, 0.54), r3) * (0.78 + 0.22 * sin(e * 95.0)) * (sky * 0.75 + warm * lamp * mix(0.12, 0.42, night)); }   // curtains
  vec2 f = fract(uv * vec2(8.0, 4.0)), aa = max(fwidth(uv * vec2(8.0, 4.0)), vec2(1e-4)), m = min(f, 1.0 - f) * vec2(1.5, 3.4), a2 = aa * vec2(1.5, 3.4); float fr = min(smoothstep(0.035 - a2.x, 0.035 + a2.x, m.x), smoothstep(0.06 - a2.y, 0.06 + a2.y, m.y));
  return mix(sky * 0.035, c * tint * 0.86, fr);
}
#endif
