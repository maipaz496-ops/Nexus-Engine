// The neon city of Nexus Park (materials with MaterialSwitch::Facade or ::Street), without render passes or extra textures. What glass and wet asphalt mirror is worked out from the plan of the
// city: streets every 100 m, a block of buildings between them. A ray walks from block to block and finds shop fronts, neon and lit windows where they really stand, so the reflections move as they should.
#ifndef NX_CITY_GLSL
#define NX_CITY_GLSL
const vec2 kCityOrigin = vec2(1250.0, -500.0);   // middle of the first crossing
float ch1(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 ch2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float cnoise(vec2 p) { vec2 i = floor(p), u = fract(p); u = u * u * (3.0 - 2.0 * u); return mix(mix(ch1(i), ch1(i + vec2(1, 0)), u.x), mix(ch1(i + vec2(0, 1)), ch1(i + vec2(1, 1)), u.x), u.y); }
mediump vec3 cityNeon(float h) { return h < 0.34 ? vec3(0.08, 0.80, 1.00) : h < 0.68 ? vec3(1.00, 0.07, 0.48) : h < 0.85 ? vec3(1.00, 0.45, 0.08) : vec3(0.42, 0.16, 1.00); }
mediump vec3 cityShop(float m, float b) { float h = ch1(vec2(m, b * 57.0 + 3.0)); return h < 0.36 ? vec3(0.03, 0.02, 0.05) : h < 0.52 ? vec3(1.0, 0.52, 0.18) : h < 0.68 ? vec3(0.55, 0.20, 1.0) : h < 0.84 ? vec3(0.62, 0.90, 1.0) : vec3(0.35, 1.0, 0.68); }
float cityHeight(vec2 b) {   // of the block between the streets b and b + 1
  if (b.x < 0.0 || b.y < 0.0 || b.x > 18.0 || b.y > 13.0 || (b.x > 8.5 && b.x < 13.5 && b.y > 6.5 && b.y < 10.5)) return 0.0;
  vec2 c = b - vec2(6.3, 6.65); float e = length(vec2(c.x / 1.35, c.y)), h = ch1(b + 7.0); return (e < 3.3 ? 210.0 : e < 5.2 ? 140.0 : 58.0) * (0.55 + 0.75 * h); }
// sky: what the ray finds where no building stands; blur 0..1 melts the windows into their mean colour
vec3 cityMirror(vec3 P, vec3 R, float night, vec3 sky, vec3 amb, float blur) {
  vec2 g = (P.xz - kCityOrigin) * 0.01, d = R.xz * 0.01; d = mix(d, vec2(1e-6), lessThan(abs(d), vec2(1e-6))); vec2 up = step(vec2(0.0), d), e = mix(vec2(0.84), vec2(0.16), up);
  vec2 n = mix(ceil(g - e - 0.002) - 1.0, floor(g - e + 0.002) + 1.0, up) + e, t = (n - g) / d, dt = 1.0 / abs(d);
  for (int k = 0; k < 3; k++) {
    bool ax = t.x < t.y; float s = ax ? t.x : t.y; vec2 q = g + d * s; float w = ax ? q.y : q.x, u = fract(w), y = P.y + R.y * s;
    if (u > 0.16 && u < 0.84) {
      vec2 b = floor(q + d * 1e-3 / max(length(d), 1e-6)); float H = cityHeight(b);
      if (y < H) {
        float id = b.x * 3.0 + b.y * 41.0 + (ax ? 0.5 : 0.0), hb = ch1(vec2(id, 5.0)); u *= 100.0; y = abs(y);
        vec3 wall = mix(sky * (0.30 + 0.25 * hb), amb * (0.10 + 0.10 * hb), 0.55);                 // glass and concrete by day
        float soft = saturate(blur + s * 0.004); vec2 c = vec2(u / 3.2, y / 3.6), i = floor(c), r = ch2(i + id), f2 = abs(fract(c) - 0.5); float pane = smoothstep(0.50, mix(0.40, 0.05, soft), f2.x) * smoothstep(0.50, mix(0.36, 0.0, soft), f2.y); wall *= mix(1.0, 0.72 + 0.5 * pane, 1.0 - blur);
        vec3 win = (r.y < 0.45 ? vec3(1.0, 0.66, 0.36) : r.y < 0.88 ? vec3(0.45, 0.82, 1.0) : vec3(1.0, 0.25, 0.65)) * (step(0.66, r.x) * pane * (0.35 + r.x)); win = mix(win, vec3(0.16, 0.15, 0.17), saturate(blur * 0.8 + s * 0.003));
        float m = u / 4.3 - 0.5, mk = floor(m), ms = smoothstep(0.5 - 0.5 * max(soft, 0.12), 0.5 + 0.5 * max(soft, 0.12), m - mk); vec3 shop = mix(cityShop(mk, id), cityShop(mk + 1.0, id), ms); shop = mix(shop, vec3(0.42, 0.36, 0.44), 0.45);
        float ty = (y - 4.85) / (0.22 + 1.1 * soft), low = 1.0 - smoothstep(3.6, 4.6 + soft, y); vec3 tube = cityNeon(ch1(vec2(id, 9.0)));
        vec3 glow = win * (0.62 * smoothstep(5.0, 6.5, y)) + shop * (0.36 * low * (0.55 + 0.45 * y / 4.0)) + tube * (exp(-ty * ty) * (1.7 / (1.0 + 2.2 * soft)) + 0.10 * exp(-abs(y - 4.85) * 0.4));
        float edge = min(u - 16.0, 84.0 - u); if (hb > 0.4 && y > 5.4) glow += cityNeon(hb) * (exp(-edge * edge * 2.0) * 0.9);
        return wall * (1.0 - 0.75 * night) + glow * mix(0.18, 1.0, night) * (1.0 - 0.6 * smoothstep(80.0, 260.0, s)); } }
    if (ax) t.x += dt.x; else t.y += dt.y; }
  return sky; }
// rings that rain drops leave on standing water: slope of the surface at p (metres), t seconds
vec2 cityDrops(vec2 p, float t, float amount) {
  vec2 o = vec2(0.0);
  for (int k = 0; k < 2; k++) { vec2 q = p * (k == 0 ? 2.6 : 3.7) + float(k) * 17.3, i = floor(q); vec2 h = ch2(i + float(k) * 7.0); float s = t * 1.35 + h.x * 9.0, n = floor(s), a = s - n; vec2 e = ch2(i + n * 3.1 + 0.5) * 0.5 + 0.25; if (h.y > amount) continue;
    vec2 v = q - i - e; float r = length(v) + 1e-4, x = (r - a * 0.42) * 26.0; o += v / r * (sin(x) * exp(-x * x * 0.10) * (1.0 - a) * (1.0 - a) * step(r, 0.48)); }
  return o; }
// light that the shops throw on the pavement and the shade at the foot of the walls: rgb, a = ambient occlusion
vec4 cityFoot(vec3 P, float night) {
  vec2 g = (P.xz - kCityOrigin) * 0.01, b = floor(g), u = fract(g); vec2 o = max(vec2(0.16) - u, u - vec2(0.84)); vec2 q = b + step(vec2(0.84), u) * 0.0;
  vec2 from = max(o, vec2(0.0)) * 100.0; float dist = length(from); if (dist > 17.0) return vec4(0.0, 0.0, 0.0, 1.0);
  if (cityHeight(b) <= 0.0) return vec4(0.0, 0.0, 0.0, 1.0);
  bool ax = o.x > o.y; float w = (ax ? u.y : u.x) * 100.0, id = b.x * 3.0 + b.y * 41.0 + (ax ? 0.5 : 0.0), m = w / 4.3 - 0.5, k = floor(m), s = smoothstep(0.25, 0.75, m - k), spread = saturate(dist / 9.0);
  vec3 shop = mix(cityShop(k, id), cityShop(k + 1.0, id), mix(s, 0.5, spread)), tube = cityNeon(ch1(vec2(id, 9.0)));
  float inner = max(o.x, o.y) < 0.0 ? 1.0 : exp(-dist * 0.30);
  return vec4((mix(shop, vec3(0.45, 0.40, 0.46), 0.35) * (0.60 * inner) + tube * (0.34 * exp(-dist * 0.16))) * night, 1.0 - 0.55 * exp(-dist * 0.9)); }
// One wall of a tower. uv: 8 windows x 16 storeys per unit; mask: r glass, g what stands in the room, b bands of light. warm: share of flats against offices; coat: mirror coating of the glass.
struct Facade { vec3 color; float glass; vec3 N; float f0; };
Facade cityFacade(texture2D maskT, sampler smp, vec2 uv, vec3 P, vec3 N, vec3 T, vec3 V, float seed, float warm, float coat, float night, vec3 sky) {
  Facade o; vec2 c = uv * vec2(8.0, 16.0), cell = floor(c), p = c - cell; float fw = max(length(dFdx(c)), length(dFdy(c))), melt = smoothstep(0.45, 1.3, fw); vec3 mk = texture(sampler2D(maskT, smp), uv).rgb;
  float face = floor(dot(N.xz, vec2(3.0, 7.0)) + 0.5); vec2 key = vec2(cell.y + seed * 91.0, face * 13.0 + seed * 37.0); float hr = ch1(key), run = 1.0 + floor(hr * 3.99), grp = floor((cell.x + floor(hr * 7.0)) / run);
  vec2 h = ch2(vec2(grp * 7.0 + face, cell.y) + seed * 211.0), hp = ch2(cell * vec2(1.0, 3.0) + seed * 97.0 + face); float share = mix(0.34, 0.42, warm) * (0.55 + 0.9 * ch1(vec2(floor(cell.y / 6.0), seed * 53.0 + face)));
  float lit = step(1.0 - share, h.x) * (0.45 + 0.75 * h.y) * step(0.10, hp.x); bool flat_ = hp.y * 0.35 + h.y * 0.65 < warm;
  vec3 col = flat_ ? mix(vec3(1.0, 0.55, 0.22), vec3(1.0, 0.76, 0.46), hp.x) : mix(vec3(0.42, 0.80, 1.0), vec3(0.86, 0.95, 1.0), hp.x); float party = P.y < 46.0 ? 0.16 : 0.035; if (hp.y > 1.0 - party) col = cityNeon(hp.x);
  o.glass = mk.r; o.N = N + T * ((hp.x - 0.5) * 0.030) + vec3(0.0, (hp.y - 0.5) * 0.024, 0.0); o.f0 = coat;
  vec3 room;
  if (fw < 0.30) {                                                                               // close: a real room behind the pane, 3.2 x 3.6 x 4.6 m
    vec3 d = vec3(-dot(V, T) / 3.2, V.y / 3.6, max(dot(V, N), 0.05) / 4.6); d.xy = mix(d.xy, vec2(1e-5), lessThan(abs(d.xy), vec2(1e-5))); vec2 q = (step(vec2(0.0), d.xy) - p) / d.xy; float k = min(min(q.x, q.y), 1.0 / d.z); vec3 hit = vec3(p, 0.0) + d * k;
    bool back = 1.0 / d.z <= min(q.x, q.y), vert = q.y < q.x; float up = step(d.y, 0.0);         // v grows downwards
    vec3 paint = mix(vec3(0.72, 0.68, 0.62), vec3(0.50, 0.56, 0.64), hp.y) * (0.75 + 0.35 * h.y); float lamp = 0.0;
    if (back) { float thing = texture(sampler2D(maskT, smp), (cell + clamp(hit.xy, 0.06, 0.94)) / vec2(8.0, 16.0)).g; paint *= mix(0.32, 1.0, thing); }
    else if (vert && up > 0.5) { lamp = smoothstep(0.17, 0.12, abs(hit.x - 0.5)) * smoothstep(0.34, 0.28, abs(fract(hit.z * 2.0) - 0.5)); paint *= 0.9; }
    else if (vert) paint *= vec3(0.42, 0.36, 0.32); else paint *= 0.72;
    float deep = hit.z; vec3 light = col * lit * (0.30 + 0.55 * (1.0 - hit.y)) * mix(0.30, 1.0, night) + sky * (0.34 * (1.0 - deep) * (1.0 - deep) + 0.03); room = paint * light + col * lit * lamp * 1.9 * mix(0.45, 1.0, night);
    if (h.y > 0.62) { float b = 0.15 + 0.6 * hp.x; if (p.y < b) room = mix(vec3(0.55, 0.53, 0.50), vec3(0.36, 0.40, 0.46), hp.y) * (0.82 + 0.18 * sin(p.y * 170.0)) * (col * lit * 0.34 * night + sky * 0.30); }   // blinds
    room = mix(room, col * lit * mk.g * 0.42 * mix(0.25, 1.0, night) + sky * 0.07, smoothstep(0.20, 0.30, fw));
  } else room = mix(col * lit * mk.g * 0.42, mix(vec3(0.55, 0.78, 1.0), vec3(1.0, 0.70, 0.42), warm) * share * 0.24, melt) * mix(0.25, 1.0, night) + sky * 0.07;
  o.color = room; return o; }
#endif
