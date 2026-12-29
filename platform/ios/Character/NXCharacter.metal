// NEXUS ENGINE - skin, cloth, accessories, hair and eyes of the character. Forward, one pass, one sun with a soft shadow, sky from three colours (no cube map to read).
// Cost per pixel: skin / cloth 4 pictures + 4 shadow taps, hair 3 + 1, eye 1 + 1. half wherever 16 bits are enough: on A14 it is twice as fast and saves registers.
#include "NXCharacterShared.h"
using namespace metal;

struct VOut { float4 position [[position]]; float3 world; half3 normal; half4 tangent; float2 uv; half2 uv1; };
constexpr sampler kPic(filter::linear, mip_filter::linear, address::repeat, max_anisotropy(4));
constexpr sampler kSun(filter::linear, address::clamp_to_edge, compare_func::less_equal);
constant half kInvPi = 0.31831h;

vertex VOut nx_character_vs(uint id [[vertex_id]], const device NXVertex* v [[buffer(NX_BUF_VERTEX)]], constant NXFrame& f [[buffer(NX_BUF_FRAME)]], constant NXMaterial& m [[buffer(NX_BUF_MATERIAL)]], const device float4x4* bones [[buffer(NX_BUF_BONES)]]) {
  const device NXVertex& a = v[id]; const float4 w = float4(a.weights) / 255.0; const uint4 j = uint4(a.joints);
  const float4x4 skin = m.model * (bones[j.x] * w.x + bones[j.y] * w.y + bones[j.z] * w.z + bones[j.w] * w.w); const float3x3 turn(skin[0].xyz, skin[1].xyz, skin[2].xyz);
  VOut o; const float4 p = skin * float4(float3(a.position), 1.0); o.world = p.xyz; o.position = f.viewProj * p; o.normal = half3(normalize(turn * float3(a.normal))); const float4 t = float4(a.tangent); o.tangent = half4(half3(normalize(turn * t.xyz)), half(t.w)); o.uv = float2(a.uv); o.uv1 = half2(float2(a.uv1)); return o;
}

// ---------------------------------------------------------------- shared
static half sunShadow(constant NXFrame& f, depth2d<float> map, float3 world, half3 n, bool wide) {      // 0 in shadow .. 1; four bilinear taps, or one
  const float4 c = f.sunViewProj * float4(world + float3(n) * 0.006, 1.0); const float2 uv = c.xy; const float z = c.z - f.toSun.w; if (any(uv < 0.0) || any(uv > 1.0)) return 1.0h;
  if (!wide) return half(map.sample_compare(kSun, uv, z));
  const float r = 1.1 / float(map.get_width()); return half(0.25 * (map.sample_compare(kSun, uv + float2(-r, -r), z) + map.sample_compare(kSun, uv + float2(r, -r), z) + map.sample_compare(kSun, uv + float2(-r, r), z) + map.sample_compare(kSun, uv + float2(r, r), z)));
}
static half3 bump(half3 n, half4 t, half3 pic, half k) { const half3 T = normalize(t.xyz - n * dot(n, t.xyz)), B = cross(n, T) * t.w; half2 q = (pic.xy * 2.0h - 1.0h) * k; return normalize(n + T * q.x - B * q.y); }
static half3 skyLight(constant NXFrame& f, half3 n) { return half3(mix(f.ground.rgb, f.sky.rgb, float3(0.5 + 0.5 * float(n.y)))); }
static half3 skyMirror(constant NXFrame& f, half3 r) { const half up = r.y; return up > 0.0h ? half3(mix(f.sky.rgb, f.zenith.rgb, float3(up))) : half3(mix(f.sky.rgb, f.ground.rgb, float3(saturate(-float(up) * 2.0)))); }
static half ggx(float NoH, half rough) { const float a = max(float(rough) * float(rough), 0.012), d = (NoH * a * a - NoH) * NoH + 1.0; return half(min(a * a / (M_PI_F * d * d) * 0.25, 64.0)); }      // Karis: the visibility term folded into the constant
static half pow5(half x) { const half y = x * x; return y * y * x; }
// A thin line of sun where the surface turns away: it lifts her off the background. Strongest with the sun behind her.
static half3 sunRim(constant NXFrame& f, half3 N, half3 V, half3 L, half shadow, half k) { half e = 1.0h - saturate(dot(N, V)); e *= e; e *= e; return half3(f.sun.rgb) * (e * saturate(0.35h + dot(N, L)) * (0.35h + 0.65h * saturate(0.6h - dot(V, L))) * (0.4h + 0.6h * shadow) * k); }

// ---------------------------------------------------------------- skin: matt satin over a warm, soft body
fragment half4 nx_skin_fs(VOut in [[stage_in]], constant NXFrame& f [[buffer(NX_BUF_FRAME)]], constant NXMaterial& m [[buffer(NX_BUF_MATERIAL)]],
    texture2d<half> tBase [[texture(NX_TEX_BASE)]], texture2d<half> tNormal [[texture(NX_TEX_NORMAL)]], texture2d<half> tOrm [[texture(NX_TEX_ORM)]], texture2d<half> tGrain [[texture(NX_TEX_GRAIN)]], depth2d<float> tSun [[texture(NX_TEX_SHADOW)]]) {
  const float3 toEye = f.eye.xyz - in.world; const float dist = length(toEye); const half3 V = half3(toEye / dist), L = half3(f.toSun.xyz), G = normalize(in.normal); const half3 base = tBase.sample(kPic, in.uv).rgb * half3(m.tint.rgb), orm = tOrm.sample(kPic, in.uv).rgb;
  half3 N = bump(G, in.tangent, tNormal.sample(kPic, in.uv).rgb, half(m.surface.w)); if (dist < 4.0) N = bump(N, in.tangent, tGrain.sample(kPic, in.uv * m.detail.y).rgb, half(m.detail.x * saturate(1.6 - dist * 0.4)));
  const half rough = clamp(orm.g * half(m.surface.x), 0.30h, 1.0h), thin = 1.0h - orm.r, shut = orm.b * half(m.detail.z), NoL = dot(N, L), NoV = saturate(dot(N, V)), sh = sunShadow(f, tSun, in.world, G, true) * smoothstep(-0.12h, 0.30h, dot(G, L)); const half3 sun = half3(f.sun.rgb);
  // light spreads under the skin before it leaves: the edge of the shade turns warm, red furthest (wrap by colour), and the shadow map edge as well
  const half3 wrap = half3(m.tint2.rgb), soft = half3(mix(sh, sqrt(sh), 0.5h), sh, sh); half3 lit = sun * (saturate((NoL + wrap) / (1.0h + wrap)) * soft * (1.0h - 0.45h * shut) * kInvPi) * half3(0.84h, 0.92h, 1.05h);
  if (thin > 0.02h) lit += sun * half3(0.95h, 0.16h, 0.06h) * (saturate(0.35h - dot(V, L)) * thin * 0.55h);      // ears and nostrils against the sun
  half3 amb = skyLight(f, N) * (1.0h - shut * half3(0.52h, 0.70h, 0.76h)) * half3(1.15h, 1.05h, 1.05h);      // where skin faces skin the light that is left is red
  const half3 H = normalize(V + L); const half F = 0.04h + 0.96h * pow5(1.0h - saturate(dot(V, H))); half3 spec = sun * (F * ggx(saturate(float(dot(N, H))), rough) * saturate(NoL) * sh);
  half e = 1.0h - NoV; e *= e; spec += skyMirror(f, reflect(-V, N)) * (half(m.detail.w) * saturate(1.45h - 1.75h * rough) * (0.035h + 0.35h * e * e)) * (1.0h - shut);      // the oil of the skin
  return half4(base * (lit + amb) + spec * (1.0h - 0.9h * shut * shut) + sunRim(f, N, V, L, sh, half(m.tint2.w)) * (0.35h + 0.65h * base), 1.0h);
}

// ---------------------------------------------------------------- cloth: the dress (0.85), the elastic top and wrist band (0.65)
fragment half4 nx_cloth_fs(VOut in [[stage_in]], constant NXFrame& f [[buffer(NX_BUF_FRAME)]], constant NXMaterial& m [[buffer(NX_BUF_MATERIAL)]],
    texture2d<half> tBase [[texture(NX_TEX_BASE)]], texture2d<half> tNormal [[texture(NX_TEX_NORMAL)]], texture2d<half> tOrm [[texture(NX_TEX_ORM)]], texture2d<half> tGrain [[texture(NX_TEX_GRAIN)]], depth2d<float> tSun [[texture(NX_TEX_SHADOW)]]) {
  const float3 toEye = f.eye.xyz - in.world; const float dist = length(toEye); const half3 V = half3(toEye / dist), L = half3(f.toSun.xyz), G = normalize(in.normal); const half3 base = tBase.sample(kPic, in.uv).rgb * half3(m.tint.rgb), orm = tOrm.sample(kPic, in.uv).rgb;
  half3 N = bump(G, in.tangent, tNormal.sample(kPic, in.uv).rgb, half(m.surface.w)); if (dist < 4.0) N = bump(N, in.tangent, tGrain.sample(kPic, in.uv * m.detail.y).rgb, half(m.detail.x * saturate(1.6 - dist * 0.4)));
  const half rough = clamp(orm.g * half(m.surface.x), 0.30h, 1.0h), open = mix(1.0h, orm.r, half(m.detail.z)), NoL = dot(N, L), NoV = saturate(dot(N, V)), sh = sunShadow(f, tSun, in.world, G, true); const half3 sun = half3(f.sun.rgb);
  const half3 lit = sun * (mix(saturate(NoL), saturate((NoL + 0.25h) * 0.8h), 0.3h) * sh * (0.45h + 0.55h * open) * kInvPi), amb = skyLight(f, N) * mix(half3(0.80h, 0.86h, 0.96h) * open, half3(1.0h), half3(open));      // a fold sees less sky, and what is left is a little blue
  const half3 H = normalize(V + L); half3 spec = sun * ((0.08h * half(m.surface.z) + 0.92h * pow5(1.0h - saturate(dot(V, H)))) * ggx(saturate(float(dot(N, H))), rough) * saturate(NoL) * sh * open);
  half fuzz = 1.0h - NoV; fuzz *= fuzz * half(m.detail.w); spec += (sun * (saturate(NoL) * sh * 0.7h) + amb) * (fuzz * (0.10h + 0.6h * base));      // the down of the thread on the outline
  return half4(base * (lit + amb) + spec + sunRim(f, N, V, L, sh, half(m.tint2.w)) * (0.35h + 0.65h * base), 1.0h);
}

// ---------------------------------------------------------------- accessories: glass and metal of the watch (0.18), buckles
fragment half4 nx_accessory_fs(VOut in [[stage_in]], constant NXFrame& f [[buffer(NX_BUF_FRAME)]], constant NXMaterial& m [[buffer(NX_BUF_MATERIAL)]],
    texture2d<half> tBase [[texture(NX_TEX_BASE)]], texture2d<half> tNormal [[texture(NX_TEX_NORMAL)]], texture2d<half> tOrm [[texture(NX_TEX_ORM)]], depth2d<float> tSun [[texture(NX_TEX_SHADOW)]]) {
  const half3 V = half3(normalize(f.eye.xyz - in.world)), L = half3(f.toSun.xyz), G = normalize(in.normal), base = tBase.sample(kPic, in.uv).rgb * half3(m.tint.rgb), orm = tOrm.sample(kPic, in.uv).rgb, N = bump(G, in.tangent, tNormal.sample(kPic, in.uv).rgb, half(m.surface.w));
  const half rough = clamp(orm.g * half(m.surface.x), 0.10h, 1.0h), metal = saturate(orm.b * half(m.surface.y)), NoL = saturate(dot(N, L)), NoV = saturate(dot(N, V)), sh = sunShadow(f, tSun, in.world, G, false); const half3 sun = half3(f.sun.rgb), f0 = mix(half3(0.08h * half(m.surface.z)), base, half3(metal)), H = normalize(V + L);
  const half3 spec = sun * ((f0 + (1.0h - f0) * pow5(1.0h - saturate(dot(V, H)))) * (ggx(saturate(float(dot(N, H))), rough) * NoL * sh)), env = skyMirror(f, reflect(-V, N)) * ((f0 + (1.0h - f0) * pow5(1.0h - NoV)) * (1.0h - 0.7h * rough));
  return half4(base * (1.0h - metal) * (sun * (NoL * sh * kInvPi) + skyLight(f, N)) + spec + env, 1.0h);
}

// ---------------------------------------------------------------- hair: two bands of light across the strands (Kajiya-Kay with the shift of Marschner), sun through the tips, a fine rim
fragment half4 nx_hair_fs(VOut in [[stage_in]], bool front [[front_facing]], constant NXFrame& f [[buffer(NX_BUF_FRAME)]], constant NXMaterial& m [[buffer(NX_BUF_MATERIAL)]],
    texture2d<half> tBase [[texture(NX_TEX_BASE)]], texture2d<half> tNormal [[texture(NX_TEX_NORMAL)]], texture2d<half> tOrm [[texture(NX_TEX_ORM)]], depth2d<float> tSun [[texture(NX_TEX_SHADOW)]]) {
  const half4 pic = tBase.sample(kPic, in.uv); const half cover = saturate((pic.a - half(m.tint.w)) / max(fwidth(pic.a), 0.30h) + 0.5h); if (cover < 0.02h) discard_fragment();      // alpha to coverage: with 4x MSAA the strands keep soft edges
  half3 G = normalize(in.normal); if (!front) G = -G; const half3 N = bump(G, in.tangent, tNormal.sample(kPic, in.uv, bias(0.9)).rgb, half(m.surface.w * 0.75 * saturate(1.5 - tNormal.calculate_unclamped_lod(kPic, in.uv)))), V = half3(normalize(f.eye.xyz - in.world)), L = half3(f.toSun.xyz), q = tOrm.sample(kPic, in.uv, bias(0.7)).rgb, S = normalize(cross(N, in.tangent.xyz)) * in.tangent.w;      // S runs along the strand
  const half along = in.uv1.x, deep = in.uv1.y, rnd = (q.r - 0.5h) * half(m.detail.x), shine = half(m.detail.w), r = clamp(q.g * half(m.surface.x), 0.15h, 1.0h);
  half3 hair = pic.rgb * mix(half3(m.tint2.rgb), half3(m.tint.rgb), half3(saturate(along + rnd * 0.12h))); hair *= (1.0h + 0.55h * rnd) * mix(half3(1.0h), half3(1.07h, 0.95h, 0.96h), half3(rnd));      // dark roots, tips bleached by the sun, every strand a little different
  const half shade = 1.0h - half(m.detail.z) * max(max(q.b * 0.85h, deep * 0.42h), 0.18h * (1.0h - smoothstep(0.02h, 0.22h, along)));
  const half w1 = 0.045h + 0.10h * r, w2 = 0.11h + 0.24h * r, NoL = dot(N, L), NoV = saturate(dot(N, V)), VoL = dot(V, L), SoL = dot(S, L), SoV = dot(S, V), sh = sunShadow(f, tSun, in.world, G, false); const float il = rsqrt(max(2.0 + 2.0 * float(VoL), 0.02));
  const half SoH = half((SoL + SoV) * il), NoH = half((NoL + dot(N, V)) * il), a = SoH - NoH * (0.10h + rnd * 0.30h), b = SoH + NoH * (0.15h - rnd * 0.30h);
  const half band1 = half(exp2(-float(a * a) / float(w1 * w1))) * (0.030h + 0.095h * shine) * smoothstep(0.04h, 0.26h, along), band2 = half(exp2(-float(b * b) / float(w2 * w2))) * (0.7h + 0.6h * q.r) * (0.060h + 0.120h * shine);
  const half3 own = hair / max(max(hair.r, hair.g), max(hair.b, 0.05h)), sun = half3(f.sun.rgb) * sh; const half round = saturate(NoL * 0.65h + 0.35h) * (0.55h + 0.45h * sqrt(saturate(1.0h - SoL * SoL))); half back = saturate(-VoL); back *= back;
  half3 lit = sun * (round * mix(1.0h, shade, 0.65h) * kInvPi) + half3(f.sun.rgb) * (0.4h + 0.9h * hair) * (back * sh * smoothstep(0.35h, 1.0h, along) * (1.0h - 0.8h * max(deep, q.b)) * 0.45h);
  const half3 spec = sun * (round * shade) * (mix(half3(1.0h), own, half3(0.62h)) * band1 + hair * (0.75h + 0.9h * hair) * band2), amb = skyLight(f, N); half e = 1.0h - NoV; e *= e; e *= e;
  const half3 rim = amb * (0.35h * e * (0.6h + 0.4h * N.y) * shade) + half3(f.sun.rgb) * (e * saturate(0.45h + NoL) * (0.4h + 0.6h * saturate(0.6h - VoL)) * half(m.tint2.w));
  const float iu = rsqrt(2.0 + 2.0 * abs(float(V.y))); half ring = half((S.y + SoV) * iu + (N.y + NoV) * iu * (0.10 - float(rnd) * 0.30)); ring = half(exp2(-float(ring * ring) / float(w2 * w2) * 0.7));      // the soft ring that the sky leaves round the head
  return half4(hair * (lit + amb * shade) + spec + (amb * (ring * shade * (0.16h + 0.34h * shine)) + rim) * hair, cover);
}

// ---------------------------------------------------------------- eyes: the iris lies behind a lens of water, one crisp window of light on top
fragment half4 nx_eye_fs(VOut in [[stage_in]], constant NXFrame& f [[buffer(NX_BUF_FRAME)]], constant NXMaterial& m [[buffer(NX_BUF_MATERIAL)]], texture2d<half> tBase [[texture(NX_TEX_BASE)]], depth2d<float> tSun [[texture(NX_TEX_SHADOW)]]) {
  constexpr float IRIS = 0.204; const float2 q = in.uv - 0.5; const float r2 = dot(q, q) / (IRIS * IRIS); const float3 N = normalize(float3(in.normal)), V = normalize(f.eye.xyz - in.world), T = normalize(float3(in.tangent.xyz) - N * dot(N, float3(in.tangent.xyz))), B = cross(N, T) * float(in.tangent.w), L = f.toSun.xyz;      // B points down
  const float iris = smoothstep(1.06, 0.94, r2), wet = m.detail.w; const float3 C = normalize(N + (T * q.x + B * q.y) * (1.15 * smoothstep(1.35, 0.75, r2)));      // the bulge of the cornea turns the mirror
  const float3 Vt = float3(dot(V, T), dot(V, B), max(dot(V, N), 0.25)); const float2 p = q - Vt.xy * (m.detail.x * 0.075 * saturate(1.0 - r2) / Vt.z);      // parallax: the iris is 3 mm behind the water
  half3 eye = tBase.sample(kPic, p + 0.5).rgb * half3(m.tint.rgb); eye *= half(1.0 - 0.62 * iris * m.detail.x * smoothstep(0.50, 1.0, r2));      // dark ring at the edge of the iris
  const float lid = 1.0 - m.detail.z * 1.15 * smoothstep(0.12, -0.13, q.y), corner = 1.0 - 0.45 * m.detail.z * smoothstep(0.24, 0.42, abs(q.x)), sh = mix(1.0, 0.18 + 0.64 * float(sunShadow(f, tSun, in.world, half3(N), false)), 0.8), NoL = dot(N, L);
  half3 lit = half3(f.sun.rgb * (saturate((NoL + 0.3) / 1.3) * sh * (1.0 / M_PI_F))); lit /= 1.0h + half(0.75 * iris) * dot(lit, half3(0.3h, 0.5h, 0.2h)); const half3 amb = skyLight(f, half3(N));      // full sun does not wash the iris out
  const float fr = pow(1.0 - saturate(dot(C, V)), 5.0), F = 0.03 + 0.03 * wet + 0.8 * fr; const float3 H = normalize(2.0 * V + float3(0.0, 0.62, 0.0) + cross(float3(0.0, 1.0, 0.0), V) * 0.40); const float2 at = clamp(q + float2(dot(H - C, T), dot(H - C, B)) * 0.32, float2(-0.085, -0.105), float2(0.085, -0.065));      // slides with the camera, never leaves the iris
  const half window = half(smoothstep(0.031, 0.025, length((q - at) * float2(1.0, 0.82))) * 4.2 * wet); const float3 Hs = normalize(V + L); const half glint = ggx(saturate(dot(C, Hs)), half(mix(0.21, 0.11, wet))) * half((0.02 + 0.03 * wet) * saturate(dot(C, L) * 4.0) * sh);
  const float tear = (q.y - 0.186 + 0.55 * q.x * q.x) * 70.0; half3 col = eye * (lit * half(mix(1.0, 1.25, iris)) + amb) * half(lid * corner); col += (skyMirror(f, half3(reflect(-V, C))) * half(F * 1.6) + max(amb, half3(0.10h)) * window) * half(mix(1.0, lid, 0.4)) + half3(f.sun.rgb) * glint;
  return half4(col + (amb * 0.55h + lit * 0.5h) * half(wet * 0.5 * exp(-tear * tear)), 1.0h);      // the line of tears on the lower lid
}
