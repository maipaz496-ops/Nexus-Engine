#version 450
#extension GL_GOOGLE_include_directive : require
precision highp float; precision highp int;
// Scene shading for small mobile GPUs (RenderSettings::lite). Same inputs and look as scene.frag at a fraction of the cost:
//   one or two directional lights (sun / moon) with a single 4-tap shadow lookup, Lambert street lamps, analytic sky ambient (no probes, DFG table, SSAO, planar copy),
//   textures only when the material really has them, 16-bit maths (mediump) for colours, and no `discard` in the opaque variant so tile GPUs can reject hidden pixels.
//   Characters (-DNX_CHAR, picked by MaterialSwitch, the city never pays for it): fs_lite_char (clothes) | fs_lite_skin (+NX_SKIN) | fs_lite_hair (+NX_HAIR) | fs_lite_hair_masked (+NX_HAIR NX_MASKED).
//   fs_lite_cloth (+NX_CLOTH, fabrics and leather) | fs_lite_eye (+NX_EYE, eyeballs). Knobs (0 = off): aoClip.z Detail, aoClip.w Sheen, flags.z Aniso, flags.w Soft, see MaterialKinds.h
//   fs_lite_folk (+NX_FOLK): people of one picture, the crowd (nx_folk.glsl)
//   fs_lite_toon (+NX_TOON): drawn faces, hair and skin (nx_toon.glsl)
//   fs_lite_paint (-DNX_PAINT): car paint, flakes under clear lacquer (nx_paint.glsl)
//   They add a camera-side fill and a rim (f.aoParams.w, follows the time of day) and drop windows, rooms and unlit.
//   fs_lite_city (-DNX_CITY): walls, glass and streets of the neon city (nx_city.glsl)
//   fs_lite_baked (-DNX_BAKED): buildings with their light worked out beforehand in UV set 1
//   fs_lite_ground (-DNX_GROUND): the land of a big map
//   fs_lite (opaque) | fs_lite_masked (-DNX_MASKED, also LOD cross-fades) | fs_lite_blend (-DNX_TRANSLUCENT, water included)
#if defined(NX_MASKED) && !defined(NX_HAIR)
#define NX_LEAVES
#endif
#include "nx_types.glsl"
#include "nx_rooms.glsl"
#ifdef NX_CITY
#include "nx_city.glsl"
#endif
layout(location = 0) in vec3 vWorldPos;
layout(location = 1) in mediump vec3 vNormal;
layout(location = 2) in mediump vec4 vTangent;
layout(location = 3) in vec2 vUV;
layout(location = 4) in vec2 vUV1;
layout(location = 5) in float vViewDepth;
layout(location = 6) flat in uint vInstance;
layout(location = 0) out vec4 outColor;
layout(std430, set = 1, binding = 2) readonly buffer NxInstances { InstanceGPU inst[]; };
layout(std430, set = 1, binding = 3) readonly buffer NxMaterials { MaterialParams materials[]; };
layout(std430, set = 1, binding = 5) readonly buffer NxLights { LightGPU lights[]; };
layout(std430, set = 1, binding = 6) readonly buffer NxShadowViews { ShadowViewGPU views[]; };
layout(set = 2, binding = 0) uniform mediump texture2D tBase;
layout(set = 2, binding = 1) uniform mediump texture2D tNormal;
#ifdef NX_GROUND
const bool kGround = true;      // its normal slot holds the picture of the lawn
layout(set = 2, binding = 3) uniform mediump texture2D tRough;
layout(set = 2, binding = 4) uniform mediump texture2D tAO;
#else
const bool kGround = false;
#endif
layout(set = 2, binding = 2) uniform mediump texture2D tMetal;
layout(set = 2, binding = 5) uniform mediump texture2D tEmissive;
layout(set = 2, binding = 7) uniform texture2D tAtlas;
#ifdef NX_PC      // computers with a card of their own (tools/shaders/build_hlsl.py): what corners keep of the light, worked out from the picture itself
layout(set = 2, binding = 10) uniform mediump texture2D tCorner;
#endif
layout(set = 2, binding = 14) uniform mediump texture2D tSunMap;
layout(set = 3, binding = 0) uniform sampler smp;
layout(set = 3, binding = 2) uniform samplerShadow cmp;
#define TEX(t, uv) texture(sampler2D(t, smp), uv)
#define THRIFT (f.aoParams.y > 0.75)      // the weakest phones: no relief, no shine, one shadow tap (RenderSettings::economy)

// the sun over the whole map, worked out when the game starts (Renderer::setSunMap): a column of shade over every half metre of ground, for walls, trees and people as well as for the land
mediump float sunFar(vec3 N) {
  if (f.aoParams.z <= 0.0) return 1.0; vec3 p = vWorldPos + f.sunDir.xyz * 1.1 + N * 0.25; vec2 uv = p.xz * f.aoParams.z + 0.5; if (any(greaterThan(abs(uv - 0.5), vec2(0.499)))) return 1.0;
  vec4 m = textureLod(sampler2D(tSunMap, smp), uv, 0.0); float y = p.y - (m.a * 128.0 - 16.0); m.rgb *= 40.0;
  return smoothstep(m.r - 0.50, m.r + 0.10, y) * (1.0 - 0.82 * smoothstep(m.g - 0.6, m.g + 0.5, y) * smoothstep(m.b + 0.6, m.b - 0.5, y)); }
mediump float sunShadow(uint li, vec3 N) {
  int first = int(lights[li].color.w); uint count = uint(lights[li].shadow.z);
  mediump float wide = li == 0u ? sunFar(N) : 1.0; if (first < 0 || count == 0u || f.counts.z == 0u) return wide;
  float fade = saturate((f.shadowParams.w - vViewDepth) / (f.shadowParams.w * 0.3)); if (fade <= 0.0) return wide;   // soft end of the shadow range
  float zd = vViewDepth * (0.93 + 0.14 * ign(gl_FragCoord.xy)); uint vi = uint(first); if (count > 1u && zd > f.cascadeSplits.x) vi++; if (count > 2u && zd > f.cascadeSplits.y) vi++;   // neighbours blend over a noisy strip, no line on the ground
  #ifdef NX_SKIN      // straps and collars lie a few millimetres over the skin: a wider step and a wider kernel, or the edge of their shadow breaks into stairs
  const float kNear = 2.4, kTap = 1.1;
#else
  const float kNear = 1.0, kTap = 0.5;
#endif
  vec3 P = vWorldPos + N * (lights[li].shadow.x * views[vi].params.x * kNear); vec4 c = views[vi].viewProj * vec4(P, 1.0);
  vec2 uv = c.xy * vec2(0.5, -0.5) + 0.5; if (any(greaterThan(abs(uv - 0.5), vec2(0.5))) || c.z > 1.0) return wide;
  vec4 r = views[vi].atlasRect; float t = f.shadowParams.x; uv = clamp(r.xy + uv * r.zw, r.xy + 2.0 * t, r.xy + r.zw - 2.0 * t);
  if (THRIFT) return min(wide, mix(1.0, texture(sampler2DShadow(tAtlas, cmp), vec3(uv, c.z)), fade * lights[li].spot.w));
#ifdef NX_PC   // sharp where a thing touches the ground, softer the further the shadow falls: looks for what is in the way, then opens the kernel by how far it stands
  { float turn = 6.2831853 * ign(gl_FragCoord.xy), ct = cos(turn), st = sin(turn), far_ = 0.0, hits = 0.0, texelW = max(views[vi].params.x, 1e-4), range = 1.0 / max(length(vec3(views[vi].viewProj[0].z, views[vi].viewProj[1].z, views[vi].viewProj[2].z)), 1e-6), gap = 0.03 / range, reach = clamp(0.34 / texelW, 2.0, 26.0) * t; vec2 lo = r.xy + 1.5 * t, hi = r.xy + r.zw - 1.5 * t, sz = vec2(1.0 / t);
    for (int i = 0; i < 12; i++) { float q = sqrt((float(i) + 0.5) / 12.0), w = float(i) * 2.3999632; vec2 o = vec2(cos(w), sin(w)) * q; o = vec2(o.x * ct - o.y * st, o.x * st + o.y * ct); float z = texelFetch(sampler2D(tAtlas, smp), ivec2(clamp(uv + o * reach, lo, hi) * sz), 0).r; if (z < c.z - gap) { far_ += z; hits += 1.0; } }
    if (hits < 0.5) return wide; float metres = (c.z - far_ / hits) * range, soft = clamp(metres * 0.030 / texelW, max(kTap * 1.6, 0.9), 22.0) * t; float s2 = 0.0;
    for (int i = 0; i < 24; i++) { float q = sqrt((float(i) + 0.5) / 24.0), w = float(i) * 2.3999632; vec2 o = vec2(cos(w), sin(w)) * q; o = vec2(o.x * ct - o.y * st, o.x * st + o.y * ct); s2 += texture(sampler2DShadow(tAtlas, cmp), vec3(clamp(uv + o * soft, lo, hi), c.z)); }
    return min(wide, mix(1.0, s2 / 24.0, fade * lights[li].spot.w)); }
#endif
  mediump float s = 0.0;                                   // 4 bilinear comparisons = a smooth 3x3 texel kernel
  s += texture(sampler2DShadow(tAtlas, cmp), vec3(uv + vec2(-kTap, -kTap) * t, c.z)); s += texture(sampler2DShadow(tAtlas, cmp), vec3(uv + vec2(kTap, -kTap) * t, c.z));
  s += texture(sampler2DShadow(tAtlas, cmp), vec3(uv + vec2(-kTap, kTap) * t, c.z)); s += texture(sampler2DShadow(tAtlas, cmp), vec3(uv + vec2(kTap, kTap) * t, c.z));
  return mix(wide, s * 0.25, fade * lights[li].spot.w);
}
mediump vec3 skyAt(mediump vec3 d) { return mix(f.groundColor.rgb, mix(f.skyHorizon.rgb, f.skyZenith.rgb, saturate(d.y)), saturate(0.5 + d.y * 2.0)) * f.skyZenith.w; }

// what a window pane mirrors: the sky gradient with the glow around the sun, over a dark uneven line of roofs and trees
vec3 glassSky(vec3 R) {
  float h = 0.09 + 0.018 * sin(R.x * 9.0 + 1.3) + 0.012 * sin(R.z * 14.0) + 0.006 * sin((R.x - R.z) * 41.0); vec3 s = mix(f.skyHorizon.rgb, f.skyZenith.rgb, saturate(R.y)) * f.skyZenith.w; float g = saturate(dot(R, f.sunDir.xyz)); g *= g; g *= g; g *= g;
  s += f.sunColor.rgb * (0.10 * g + 0.45 * pow(g, 24.0)); return mix(s * 0.22, s, smoothstep(h - 0.05, h + 0.05, R.y)); }
void main() {
  uint mi = inst[vInstance].meta.x, flags = materials[mi].flags.x, uvSets = materials[mi].flags.y;
#if defined(NX_SKIN) || defined(NX_CLOTH) || defined(NX_EYE) || defined(NX_HAIR) || defined(NX_PAINT)
  uvec2 flagsZW = materials[mi].flags.zw;
#endif
#ifdef NX_LEAVES
  uint fw = inst[vInstance].meta.w;
  if ((fw & 4u) != 0u) { float t = float(fw >> 24) * (1.0 / 255.0), n = ign(gl_FragCoord.xy); if (((fw & 8u) != 0u) ? (n < t) : (n >= t)) discard; }
#endif
  vec4 xf = materials[mi].uvTransform; vec2 uv0 = vUV * xf.xy + xf.zw, uv1 = vUV1 * xf.xy + xf.zw;
  #define UV(slot) (((uvSets >> (slot)) & 1u) != 0u ? uv1 : uv0)
#ifdef NX_GROUND   // base = colour of the whole map (alpha: grain 0 grass, 1/3 earth, 2/3 rock, 1 concrete), metal slot = roads (r metres to the edge, g metres across, b kind, a lines), emissive slot = the four grains
  mediump vec4 base = TEX(tBase, uv1); vec4 road = TEX(tMetal, uv1); vec2 gq = vWorldPos.xz; float bump = 0.0;
  { mediump vec4 g1 = TEX(tEmissive, gq * 0.21), g2 = TEX(tEmissive, gq * 0.031 + 0.37); float steep = smoothstep(0.95, 0.84, vNormal.y); { vec3 gx = dFdx(vWorldPos) * 0.13, gy = dFdy(vWorldPos) * 0.13, gp = vWorldPos * 0.13; if (steep > 0.0) { mediump float e = smoothstep(0.35, 0.65, abs(vNormal.x) / (abs(vNormal.x) + abs(vNormal.z) + 1e-4)); g1 = mix(g1, mix(textureGrad(sampler2D(tEmissive, smp), gp.xy, gx.xy, gy.xy), textureGrad(sampler2D(tEmissive, smp), gp.zy, gx.zy, gy.zy), e), steep); } }      // walls of rock get their grain from the side
    // the broken rock of the hills (alpha of the street picture), laid on from the side the slope looks at, once large and once small. Which side it is changes along a rough line, never as a mist of two pictures
    mediump float stony = 0.5; { vec3 an = abs(normalize(vNormal)); float n0 = (g2.r - 0.5) * 0.9; vec3 q = vWorldPos, qx = dFdx(q), qy = dFdy(q); bool flat_ = an.y + n0 * 0.35 > 0.86, east = an.x + n0 > an.z; vec2 rp = flat_ ? q.xz : east ? q.zy * vec2(1.0, -1.0) : q.xy * vec2(1.0, -1.0), rx = flat_ ? qx.xz : east ? qx.zy * vec2(1.0, -1.0) : qx.xy * vec2(1.0, -1.0), ry = flat_ ? qy.xz : east ? qy.zy * vec2(1.0, -1.0) : qy.xy * vec2(1.0, -1.0);
      if (base.a > 0.36 || base.g > 0.5) { mediump float r1 = textureGrad(sampler2D(tAO, smp), rp * 0.060, rx * 0.060, ry * 0.060).a, r2 = textureGrad(sampler2D(tAO, smp), rp * 0.29 + 0.31, rx * 0.29, ry * 0.29).a; stony = mix(r1, 0.5 * r1 + 0.5 * r2 + 0.5 * (r2 - 0.5), smoothstep(70.0, 18.0, length(f.cameraPos.xyz - vWorldPos)) * 0.8); } }
    mediump vec4 w = max(vec4(0.0), 1.0 - abs(base.a * 3.0 - vec4(0.0, 1.0, 2.0, 3.0))); float away = smoothstep(25.0, 110.0, length(f.cameraPos.xyz - vWorldPos));
    mediump float powder = 0.0; { mediump float t = saturate((base.g - 0.22) * 1.7); if (t > 0.0 && base.a < 0.8 && base.b > base.r * 0.86) { t = smoothstep(0.24, 0.44, t + 0.55 * smoothstep(0.93, 0.985, vNormal.y) + (g2.b - 0.5) * 0.7 + clamp(stony - 0.5, -0.30, 0.30) * 1.3 - 0.50 * smoothstep(0.86, 0.66, vNormal.y)); base.rgb = mix(base.rgb, mix(vec3(0.190, 0.165, 0.140), vec3(0.43, 0.49, 0.58) * (0.55 + 0.35 * g2.a + 0.55 * g2.r), t), smoothstep(0.86, 0.95, base.b / base.r)); powder = t * smoothstep(0.86, 0.95, base.b / base.r); if (t < 0.5) w = vec4(0.0, 0.0, 1.0, 0.0); } }      // snow lies in patches with an edge, it does not fade into the rock
    mediump float white = max(powder, smoothstep(0.50, 0.72, base.g));      // snow keeps little of the grain
    // seen from close by: a lawn blade by blade, earth with its stones, tar and concrete (tools/arte/suelos.py). Where lawn meets earth the higher of the two shows, so the edge is made of blades, not of mist
    vec2 dx = dFdx(gq) * 0.38, dy = dFdy(gq) * 0.38, sq = gq * 0.38; bool dirt = road.b < 0.25 && road.r < 0.9; mediump vec4 lawn = vec4(0.25), soil = vec4(0.25, 0.25, 0.25, 0.4); mediump vec3 street = vec3(0.25);
    if (w.x > 0.0) lawn = textureGrad(sampler2D(tNormal, smp), sq, dx, dy); if (w.y > 0.0 || dirt) soil = textureGrad(sampler2D(tRough, smp), sq * 0.92 + 0.3, dx * 0.92, dy * 0.92); if (w.w > 0.0 || road.r < 0.9 || base.r > 0.45) street = textureGrad(sampler2D(tAO, smp), sq, dx, dy).rgb;
    if (w.x > 0.0 && w.y > 0.0) { mediump float t = smoothstep(0.30, 0.70, w.x + (lawn.a - soil.a) * 0.9 * (1.0 - 0.7 * away) + (g2.r - 0.5) * 0.8), d = 4.0 * w.x * w.y; base.rgb *= mix(vec3(1.0), mix(vec3(1.22, 0.96, 0.92), vec3(0.80, 1.05, 0.72), t), d); w.x = t; w.y = 1.0 - t; }
    mediump float dune = smoothstep(0.38, 0.55, base.r) * w.y * (1.0 - smoothstep(0.80, 0.95, base.b / max(base.r, 0.01)));
    mediump vec3 near = lawn.rgb * vec3(3.35, 3.55, 3.7) * w.x + mix(soil.rgb * 4.0, vec3(street.b * 4.0), 0.8 * dune) * w.y + vec3((0.22 + 3.1 * stony * stony) * w.z + 4.0 * street.g * w.w);
    mediump float large = mix(1.0, 2.0 * dot(g2, w), 0.34 + 0.20 * w.x); base.rgb *= mix(vec3(1.0), mix(vec3(0.84, 0.96, 1.10), vec3(1.14, 1.04, 0.84), saturate(large * 0.5)), 0.8 * (1.0 - white) * (w.x + 0.5 * w.y));
    bump = (g1.b * 0.10 * w.z + soil.a * 0.045 * w.y * (1.0 - dune)) * (1.0 - away) * (1.0 - 0.8 * white);
    base.rgb *= mix(near * large, vec3(1.0), 0.86 * white); base.rgb = mix(base.rgb, base.rgb * vec3(0.94, 0.98, 1.06), white);
    base.rgb *= mix(vec3(1.0), vec3(0.60, 0.68, 0.80), w.z * (1.0 - white));      // stone is grey, not mud
    if (w.w > 0.8) { vec2 t = abs(fract(gq * 0.5) - 0.5); vec2 a2 = fwidth(gq) * 0.6, j = clamp(1.0 - (0.5 - t - 0.004) / (0.004 + a2), 0.0, 1.0) * min(vec2(1.0), 0.016 / (0.004 + a2)); base.rgb *= (1.0 - 0.45 * max(j.x, j.y) * (1.0 - away) * smoothstep(0.8, 0.95, w.w)) * (0.94 + 0.12 * fract(dot(floor(gq * 0.5), vec2(0.37, 0.61)))); }      // slabs of two metres
    if (road.r < 0.56) bump *= 0.35;
    if (road.r < 0.9) { float e = (road.r - 0.5) * 16.0, x = (road.g - 0.5) * 16.0, aa = max(fwidth(e), 0.05), h = soil.a - 0.5;
      if (road.b < 0.25) { float k = smoothstep(0.7, -0.5, e + h * 2.2); base.rgb = mix(base.rgb, vec3(0.215, 0.150, 0.092) * (soil.rgb * 4.0) * (0.75 + 0.5 * g2.g) * (1.0 - 0.22 * smoothstep(0.35, 0.0, abs(abs(x) - 0.75))), k); }
      else { mediump vec3 stone = vec3(0.36, 0.35, 0.325) * (4.0 * street.g) * (0.85 + 0.3 * g2.a); if (road.b > 0.75) { base.rgb = mix(base.rgb, stone * (e < 0.16 ? 1.25 : 1.0), smoothstep(aa, -aa, e - 2.3)); vec2 t = abs(fract(gq * 0.8333) - 0.5); if (e > 0.18) base.rgb *= 1.0 - 0.30 * smoothstep(0.482, 0.496, max(t.x, t.y)) * (1.0 - away); }
        else base.rgb = mix(base.rgb, vec3(0.20, 0.165, 0.12) * (0.6 + 0.8 * g2.g), 0.75 * smoothstep(0.9, 0.0, e + h));
        mediump vec3 tar = vec3(0.068, 0.068, 0.071) * (4.0 * street.r) * (0.75 + 0.5 * g2.a); tar *= 1.0 - (0.42 * smoothstep(0.022, 0.004, abs(g2.g - 0.47)) + 0.30 * smoothstep(0.62, 0.70, g2.r)) * (1.0 - away); float s = 0.055 + 0.5 * aa, line = road.b > 0.75 ? 0.0 : smoothstep(s + aa * 0.5, s - aa * 0.5, abs(e + 0.32)), dash = smoothstep(s + aa * 0.5, s - aa * 0.5, abs(x)) * step(fract(dot(vWorldPos.xz, vec2(0.16))), 0.5);
        tar = mix(tar, vec3(0.55, 0.53, 0.47), max(line, dash) * road.a * min(1.0, 0.11 / s) * 0.85); base.rgb = mix(base.rgb, tar, smoothstep(aa, -aa, e)); } } }
  base.a = 1.0;
#else
  mediump vec4 base = TEX(tBase, UV(kSlotBase)) * materials[mi].baseColor;
#if !defined(NX_BAKED) && !defined(NX_LEAVES) && !defined(NX_CHAR) && !defined(NX_CITY) && !defined(NX_TRANSLUCENT) && !defined(NX_PAINT)      // a building from afar: one colour for each part, so its stains, runs and courses are laid over it here
  if (materials[mi].aoClip.z > 0.5) { vec2 q = vUV1; mediump float a = TEX(tEmissive, q * 0.043 + 0.13).a, b = TEX(tEmissive, q * vec2(0.19, 0.012)).a, c = THRIFT ? 0.5 : TEX(tEmissive, q * 0.31).r; base.rgb *= clamp(1.0 + (a - 0.5) * 0.9 + (b - 0.5) * 0.8 + (c - 0.5) * 0.4, 0.62, 1.28); if (abs(vNormal.y) < 0.5) base.rgb *= 0.80 + 0.20 * smoothstep(0.0, 2.2, -q.y); else if (vNormal.y > 0.3 && vNormal.y < 0.97) base.rgb *= mix(0.86, 1.08, smoothstep(0.1, 0.5, abs(fract(q.y * 2.6) - 0.5))); }
#endif
#ifdef NX_BAKED      // the picture once more, very large and drawn out downwards: stains and runs that differ from wall to wall, no repeat to be seen
  if (!THRIFT && (flags & kHasNormalMap) != 0u) { mediump vec3 k = vec3(0.3, 0.55, 0.15); mediump float mean = max(dot(textureLod(sampler2D(tBase, smp), uv0, 8.0).rgb, k), 0.02), big = dot(textureLod(sampler2D(tBase, smp), uv0 * 0.113 + vWorldPos.xz * 0.003, 3.0).rgb, k) / mean; base.rgb *= clamp(1.0 + (big - 1.0) * 1.25, 0.66, 1.18); if (abs(vNormal.y) < 0.5) { mediump float run = dot(textureLod(sampler2D(tBase, smp), uv0 * vec2(0.71, 0.035) + 0.37, 2.0).rgb, k) / mean; base.rgb *= clamp(1.0 + (run - 1.0) * 0.95, 0.72, 1.10); } }
#endif
#ifdef NX_LEAVES
  if (vUV1.y < -0.9) base.rgb *= saturate(2.0 + vUV1.y);      // shade inside a crown, at the foot of the grass
#endif
#ifdef NX_LEAVES      // once a leaf is about a pixel the crown is painted from a smaller picture: it stops sparkling
  if (!THRIFT) { float ql = textureQueryLod(sampler2D(tBase, smp), uv0).x; if (ql > -0.5) base.rgb = mix(base.rgb, textureLod(sampler2D(tBase, smp), uv0, max(ql, 0.0) + 1.2).rgb * materials[mi].baseColor.rgb, 0.40 * saturate(ql * 0.7 - 0.35)); }
#endif
#endif
#ifdef NX_MASKED
#ifdef NX_HAIR
  base.a *= 1.0 + 0.06 * max(0.0, textureQueryLod(sampler2D(tBase, smp), uv0).x);   // measured: the strands keep their share in the small mips
#else
  base.a *= 1.0 + 0.30 * max(0.0, textureQueryLod(sampler2D(tBase, smp), uv0).x);   // the averaged alpha of the small mips would eat distant leaves
#endif
#ifdef NX_LEAVES
  { vec3 gn = cross(dFdx(vWorldPos), dFdy(vWorldPos)); float e = dot(gn, f.cameraPos.xyz - vWorldPos); base.a *= smoothstep(0.004, 0.06, e * e / max(dot(gn, gn) * dot(f.cameraPos.xyz - vWorldPos, f.cameraPos.xyz - vWorldPos), 1e-20)); }   // cards seen edge-on would show as streaks
#endif
#ifdef NX_HAIR
  float cover = saturate((base.a - materials[mi].aoClip.y) / max(fwidth(base.a), 0.30 + 0.55 * saturate(textureQueryLod(sampler2D(tBase, smp), uv0).x * 0.5)) + 0.5);      // seen from close by a strand keeps a soft edge instead of breaking up; from afar the tips are an even veil, not loose dots
#else
  float cover = saturate((base.a - materials[mi].aoClip.y) / max(fwidth(base.a),
#ifdef NX_CHAR
    0.70 * saturate(textureQueryLod(sampler2D(tBase, smp), uv0).x * 0.5 + 0.15)      // lashes
#else
    1e-4
#endif
    ) + 0.5);
#endif
  if (cover < 0.02) discard;      // with several samples a pixel the edge of a leaf covers part of it
#endif
  mediump vec4 mr = materials[mi].mrsn; mediump float metallic = mr.x, rough = mr.y;
#ifdef NX_GROUND
  metallic = 0.0; rough = 0.95; mediump vec3 emissive = vec3(0.0); vec4 em = vec4(0.0);
#else
#ifdef NX_SKIN
  mediump float thin = 0.0, shut = 0.0;       // the metal-rough picture of skin: R 1 = thick, less = light comes through (ears, wings of the nose); B = how shut in (under the chin, behind the jaw, under the hair)
  if ((flags & (kPackedORM | kMetalRoughGB)) != 0u) { mediump vec3 rgb = TEX(tMetal, UV(kSlotMetal)).rgb; rough *= rgb.g; shut = rgb.b * materials[mi].aoClip.x; metallic = 0.0; thin = (1.0 - rgb.r) * uintBitsToFloat(flagsZW.x); }
#elif !defined(NX_EYE) && !defined(NX_HAIR) && !defined(NX_FOLK) && !defined(NX_TOON) && !defined(NX_MEADOW)
#ifdef NX_ARM
  mediump float shutIn; { mediump vec3 orm = TEX(tMetal, UV(kSlotMetal)).rgb; shutIn = 1.0 - orm.r; rough *= orm.g; metallic *= orm.b; }
#else
#ifdef NX_CLOTH
  mediump float open1 = 1.0;      // red of the picture: how much of the sky a fold sees
#endif
  if ((flags & (kPackedORM | kMetalRoughGB)) != 0u) { mediump vec3 rgb = TEX(tMetal, UV(kSlotMetal)).rgb; rough *= rgb.g; metallic *= rgb.b;
#ifdef NX_CLOTH
    open1 = mix(1.0, rgb.r, materials[mi].aoClip.x);
#endif
  }
#endif
#endif
  mediump vec3 emissive = vec3(0.0); vec4 em = materials[mi].emissive;
#ifdef NX_ARM   // a coat of paint keeps the light and shade of what is under it; bare edges stay bare
  if (em.w > 0.0) { mediump float g = dot(base.rgb, vec3(0.3, 0.55, 0.15)), on = 0.90 * smoothstep(0.62, 0.30, metallic * (1.0 - rough)); base.rgb = mix(base.rgb, em.rgb * (0.30 + 2.6 * sqrt(g)), on); metallic = mix(metallic, em.w - 1.0, on); rough = mix(rough, rough * 0.62, on); }
#else
  if (em.w * (em.x + em.y + em.z) > 0.0) emissive = TEX(tEmissive, UV(kSlotEmissive)).rgb * em.rgb * em.w;
#endif
#endif
  mediump vec3 N = normalize(vNormal); if (!gl_FrontFacing) N = -N;
#ifdef NX_GROUND      // the grain has height: stones and tufts catch the light on one side
  if (!THRIFT) { vec3 px = dFdx(vWorldPos), py = dFdy(vWorldPos), g0 = normalize(vNormal), r1 = cross(py, g0), r2 = cross(g0, px); float det = dot(px, r1), hx = dFdx(bump), hy = dFdy(bump); vec3 gr = (hx * r1 + hy * r2) / (abs(det) + 1e-7) * sign(det); float gl = length(gr); N = normalize(g0 - gr * min(1.0, 0.75 / max(gl, 1e-4))); }
#endif
#ifdef NX_CHAR
  mediump vec3 Ng = N;
#else
#define Ng vNormal
#endif
  vec3 toEye = f.cameraPos.xyz - vWorldPos; float dist = length(toEye); mediump vec3 V = toEye / dist;
  if ((flags & kHasNormalMap) != 0u && !kGround
#if !defined(NX_CHAR) && !defined(NX_CITY)
    && !THRIFT
#endif
    ) {
    
#ifdef NX_HAIR      // a strand is about a pixel wide: read a step smaller and let the relief go with distance, or it turns into dots
    mediump vec3 nt = texture(sampler2D(tNormal, smp), UV(kSlotNormal), 0.9).xyz * 2.0 - 1.0; nt.xy *= 0.75 * saturate(1.5 - textureQueryLod(sampler2D(tNormal, smp), UV(kSlotNormal)).x);
#else
    mediump vec3 nt = TEX(tNormal, UV(kSlotNormal)).xyz * 2.0 - 1.0;
#endif
    if ((flags & kNormalGreenDown) == 0u) nt.y = -nt.y; nt.xy *= mr.w;
#ifdef NX_SKIN
    nt.xy *= 1.0 - 0.75 * saturate(textureQueryLod(sampler2D(tNormal, smp), UV(kSlotNormal)).x * 0.4 - 0.2);      // pores and lip lines belong to the close view
#endif

    mediump vec3 T = normalize(vTangent.xyz - N * dot(N, vTangent.xyz)); N = normalize(T * nt.x + cross(N, T) * (vTangent.w * nt.y) + N * nt.z); }
#ifdef NX_CHAR   // where the shape turns a lot inside one pixel (lips, nose, folds from afar) the gloss gets softer instead of sparkling
  mediump float turn; { vec3 nx = dFdx(N), ny = dFdy(N); turn = min(0.30 * (dot(nx, nx) + dot(ny, ny)), 0.30); mediump float r4 = rough * rough; r4 = r4 * r4 + turn; rough = sqrt(sqrt(min(r4, 1.0))); }
#endif
#if defined(NX_SKIN) || defined(NX_CLOTH)   // grain seen from close by: pores, threads, leather. A small tiling normal map in the emissive slot, read only where it can be seen
  mediump float kDetail = materials[mi].aoClip.z, kSheen = materials[mi].aoClip.w, kAniso = uintBitsToFloat(flagsZW.x); mediump float grain = 1.0;
  mediump vec3 Tg = normalize(vTangent.xyz - N * dot(N, vTangent.xyz));
  if (kDetail > 0.0 && dist < 4.0) { mediump vec3 nd = TEX(tEmissive, vUV * (uintBitsToFloat(flagsZW.y) * 256.0)).xyz * 2.0 - 1.0; nd.xy *= kDetail * saturate(1.6 - dist * 0.4); grain = 1.0 - saturate(dot(nd.xy, nd.xy)) * 0.5; N = normalize(N + Tg * nd.x - cross(N, Tg) * (vTangent.w * nd.y)); }
#endif
#ifdef NX_TRANSLUCENT
  bool water = (flags & kWater) != 0u; float nearF = 1.0;
  if (water) {
    nearF = 1.0 - saturate((dist - 8.0) / 80.0); float tm = f.cameraParams.y; vec2 wq = vWorldPos.xz + f.worldOrigin.xz, w1 = wq * 0.9 + tm * vec2(0.7, 0.4), w2 = wq * 2.1 - tm * vec2(0.5, -0.8);
    mediump vec2 rip = vec2(cos(w1.x + w1.y * 0.6) * 0.6 + cos(w2.x * 1.3 - w2.y) * 0.35, cos(w1.y - w1.x * 0.5) * 0.6 + cos(w2.y * 1.1 + w2.x * 0.7) * 0.35);
    N = normalize(N + vec3(rip.x, 0.0, rip.y) * ((0.03 + 0.06 * nearF) * (uv1.x > 0.0 ? smoothstep(420.0, 90.0, dist) : 1.0))); rough = 0.12; metallic = 0.0;
    if (uv1.x > 0.0) {   // the sea of the island knows how deep it is: clear over the sand, dark further out, foam that comes and goes at the shore
      float deep = vUV.y > 0.5 ? vUV.x : TEX(tMetal, uv1).r * 8.0 - 1.0;      // its depth from a picture of the map, or from the corners of the sheet
      vec2 q = wq; mediump float n1 = saturate(0.5 + 3.0 * (texture(sampler2D(tEmissive, smp), q * 0.031 + tm * vec2(0.006, 0.004), 3.0).r - 0.5)), n2 = saturate(0.5 + 3.0 * (texture(sampler2D(tEmissive, smp), q * 0.067 - tm * vec2(0.007, -0.009), 2.5).b - 0.5)), clear = exp(-max(deep, 0.0) * 0.85);
      base.rgb = mix(vec3(0.010, 0.075, 0.105), vec3(0.075, 0.300, 0.275), clear) * (0.80 + 0.40 * TEX(tEmissive, q * 0.0045 + 0.2).r); base.a = mix(1.0, 0.30, clear);
      mediump float web = smoothstep(0.10, 0.02, abs(n1 + n2 - 1.0)), line = smoothstep(0.80, 1.0, sin(deep * 6.5 + tm * 0.9 + (n1 - 0.5) * 2.4)), foam = smoothstep(0.20, 0.03, deep + (n2 - 0.5) * 0.34) * (0.30 + 0.70 * smoothstep(0.30, 0.62, n1)) + line * smoothstep(1.30, 0.30, deep) * smoothstep(0.30, 0.65, n2) * 0.75;
      foam = saturate(foam) * step(-0.95, deep); base.rgb = mix(base.rgb, vec3(0.78, 0.82, 0.82), foam); base.a = max(base.a, 0.95 * foam); rough = mix(mix(0.12, 0.34, smoothstep(80.0, 420.0, dist)), 0.7, foam);
      { vec3 Ng = normalize(vec3(rip.x * 0.05 + (n1 - 0.5) * 0.16, 1.0, rip.y * 0.05 + (n2 - 0.5) * 0.16)); float s = saturate(dot(reflect(-V, Ng), f.sunDir.xyz)), s2 = s * s; s2 *= s2; s2 *= s2; s2 *= s2; s2 *= s2; s2 *= s2; emissive += f.sunColor.rgb * ((0.22 * s2 + 1.6 * s2 * s2 * s2 * s2) * (1.0 - foam) * saturate(f.sunDir.y * 12.0)); }      // the road of light under the sun, broken by the ripples
    } else {   // a pool or a fountain: a net of light moves over the tiles
      vec2 q = wq; mediump float n1 = texture(sampler2D(tEmissive, smp), q * 0.11 + tm * vec2(0.013, 0.009), 1.0).r, n2 = texture(sampler2D(tEmissive, smp), q * 0.13 - tm * vec2(0.011, -0.014), 1.0).b, web = smoothstep(0.075, 0.0, abs(n1 + n2 - 1.0)); base.rgb = mix(base.rgb, vec3(0.55, 0.85, 0.85), 0.6 * web); base.a = mix(base.a, 0.62, web); } }
#endif
#ifndef NX_CHAR
  if ((flags & kUnlit) != 0u) { outColor = vec4(base.rgb + emissive, 1.0); if (vUV1.y > 0.0) { vec3 sky0 = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.7) * f.skyZenith.w; outColor.rgb = nxInterior(base.rgb, vTangent.xyz, vUV1, rough, vWorldPos, toEye / dist, sky0) + (base.rgb * 0.3 + 0.02) * sky0 * smoothstep(10.0, 40.0, dist);   // seen from the street, daylight reaches the fittings by the glass
    { float dens = f.fogColor.w, fd = dist - f.fogParams.z; if (dens > 0.0 && fd > 0.0) { float k = max(f.fogParams.x, 1e-4), dh = k * (vWorldPos.y - f.cameraPos.y), e0 = exp(-k * (f.cameraPos.y - f.fogParams.y)), fh = abs(dh) > 1e-3 ? e0 * (1.0 - exp(-dh)) / dh : e0; outColor.rgb = mix(outColor.rgb, f.fogColor.rgb, min(1.0 - exp(-dens * fd * max(fh, 0.0)), f.fogParams.w)); } } } return; }   // furnished rooms carry their light
#ifdef NX_CITY
  if ((flags & kFacade) != 0u) {
    float night = saturate(em.w), y0 = max(vWorldPos.y - 5.0, 0.0); vec3 T = normalize(vTangent.xyz), sky0 = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.7) * f.skyZenith.w; float seed = ch1(floor(inst[vInstance].model[3].xz * 0.1));
    Facade w = cityFacade(tEmissive, smp, uv0, vWorldPos, N, T, V, seed, mr.x, mr.z, night, sky0); float glint = 0.0;
    vec3 li = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.5 + 0.5 * N.y) * f.skyZenith.w, R = reflect(-V, w.N); for (uint i = 0u; i < min(f.counts.x, 2u); i++) li += lights[i].color.rgb * (saturate(-dot(N, lights[i].directionType.xyz)) * (1.0 / kPI));
    float NoV = saturate(dot(N, V)), fr = 1.0 - NoV; fr = fr * fr * fr * fr * fr; float F = w.f0 + (1.0 - w.f0) * fr; vec3 skyR = mix(f.skyHorizon.rgb, f.skyZenith.rgb, saturate(R.y)) * f.skyZenith.w; float sg = saturate(dot(R, f.sunDir.xyz)); sg *= sg; sg *= sg; sg *= sg; skyR += f.sunColor.rgb * (0.05 * sg + 0.55 * pow(sg, 40.0));
    vec3 mirror = dist < 420.0 - 330.0 * f.aoParams.y ? cityMirror(vWorldPos, R, night, skyR, sky0, smoothstep(30.0, 200.0, dist)) : mix(skyR, sky0 * 0.4, 0.45 * saturate(1.0 - R.y * 2.0));
    vec3 tube = cityNeon(ch1(vec2(seed * 31.0, 4.0))); vec3 wall = base.rgb * (li + tube * (night * 0.42 * exp(-y0 * 0.085))) + skyAt(R) * (0.04 + 0.5 * fr) * 0.35;
    float strip = TEX(tEmissive, uv0).b; vec3 col = mix(wall, w.color * (1.0 - F) + mirror * F * mix(vec3(0.80, 0.93, 1.0), vec3(1.0), fr), w.glass) + tube * strip * mix(0.06, 0.85, night);
    float dens = f.fogColor.w, fd = dist - f.fogParams.z;
    if (dens > 0.0 && fd > 0.0) { float k = max(f.fogParams.x, 1e-4), dh = k * (vWorldPos.y - f.cameraPos.y), e0 = exp(-k * (f.cameraPos.y - f.fogParams.y)), fh = abs(dh) > 1e-3 ? e0 * (1.0 - exp(-dh)) / dh : e0;
      mediump float s = saturate(-dot(V, f.sunDir.xyz)); s *= s; s *= s; s *= s; col = mix(col, f.fogColor.rgb + f.sunColor.rgb * s * 0.15, min(1.0 - exp(-dens * fd * max(fh, 0.0)), f.fogParams.w)); }
    outColor = vec4(col, 1.0); return; }
#endif
  bool glass = rough < 0.1;
#ifndef NX_MASKED
#ifndef NX_TRANSLUCENT
  if (mr.z <= 0.0) {   // Specular 0 = distant architecture: towers fill the screen, so they get daylight without shadow lookups, no street lamps, a plain mirror of the sky and the fog
    mediump float NoV = saturate(dot(N, V)), fr = 1.0 - NoV; fr *= fr; fr *= fr; mediump vec3 li = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.5 + 0.5 * N.y) * f.skyZenith.w;
    for (uint i = 0u; i < min(f.counts.x, 2u); i++) li += lights[i].color.rgb * (saturate(-dot(N, lights[i].directionType.xyz)) * (1.0 / kPI));
    mediump vec3 col = base.rgb * li + emissive; if (rough < 0.6) col += skyAt(reflect(-V, N)) * ((0.07 + 0.93 * fr) * (1.0 - rough));
    float dens = f.fogColor.w, fd = dist - f.fogParams.z;
    if (dens > 0.0 && fd > 0.0) { float k = max(f.fogParams.x, 1e-4), dh = k * (vWorldPos.y - f.cameraPos.y), e0 = exp(-k * (f.cameraPos.y - f.fogParams.y)), fh = abs(dh) > 1e-3 ? e0 * (1.0 - exp(-dh)) / dh : e0;
      mediump float s = saturate(-dot(V, f.sunDir.xyz)); s *= s; s *= s; s *= s; col = mix(col, f.fogColor.rgb + f.sunColor.rgb * s * 0.15, min(1.0 - exp(-dens * fd * max(fh, 0.0)), f.fogParams.w)); }
    outColor = vec4(col, 1.0); return; }
#endif
#endif
#else
  const bool glass = false;
#endif
#if !defined(NX_MASKED) && !defined(NX_CHAR)
  if ((flags & kRooms) != 0u) { vec2 tilt; vec3 T = normalize(vTangent.xyz), W = normalize(vNormal); emissive = nxRoom(tBase, smp, uv0, W, T, toEye / dist, em.w, mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.7) * f.skyZenith.w, materials[mi].baseColor.rgb, tilt); base.rgb = vec3(0.0); N = normalize(W + T * tilt.x + vec3(0.0, tilt.y, 0.0)); }
#endif
#ifdef NX_CITY
  float cnight = saturate((em.w - 0.6) * 2.5), wet = 0.0, soaked = f.renderParams.z, rain = f.renderParams.w; vec2 rings = vec2(0.0); vec3 bounce = vec3(0.0);
  { vec4 foot = dist < 160.0 - 90.0 * f.aoParams.y && vWorldPos.y < 9.0 && vWorldPos.y > -1.0 ? cityFoot(vWorldPos, cnight) : vec4(0.0, 0.0, 0.0, 1.0); bool flat_ = vNormal.y > 0.7;
    if (flat_) { bounce = foot.rgb * 0.62; base.rgb *= mix(1.0, foot.a, 0.75);
      if (dist < 200.0) { vec2 q = vWorldPos.xz; float n = cnoise(q * 0.13) + 0.45 * cnoise(q * 0.47 + 9.0) + (dist < 45.0 - 40.0 * f.aoParams.y ? 0.16 * cnoise(q * 1.9) : 0.08); wet = smoothstep(mix(0.80, 0.50, soaked), mix(0.98, 0.86, soaked), n) * max(mix(0.55, 1.0, cnight), soaked) * (1.0 - smoothstep(120.0, 200.0, dist));   // puddles, on a film of water at night
        N = normalize(mix(N, vec3(0.0, 1.0, 0.0), 0.94 * wet)); base.rgb *= (1.0 - 0.45 * wet - 0.12 * cnight) * (1.0 - 0.42 * soaked);
        float far = 24.0 - 15.0 * f.aoParams.y; if (rain > 0.0 && dist < far) { rings = cityDrops(q, f.cameraParams.y, 0.25 + 0.55 * rain) * ((0.35 + 0.65 * wet) * (1.0 - dist / far)); N = normalize(N + vec3(rings.x, 0.0, rings.y) * 0.45); } } }
    else bounce = cityNeon(ch1(floor(vWorldPos.xz * 0.02) + 3.0)) * (cnight * 0.20 * exp(-abs(vWorldPos.y - 5.0) * 0.22)); }
#endif
  mediump vec3 col; mediump float alpha = 1.0;
#ifdef NX_EYE
#include "nx_eye.glsl"
#elif defined(NX_HAIR)
#include "nx_hair.glsl"
#elif defined(NX_PAINT)
#include "nx_paint.glsl"
#elif defined(NX_FOLK)
#include "nx_folk.glsl"
#elif defined(NX_TOON)
#include "nx_toon.glsl"
#elif defined(NX_MEADOW)
#include "nx_meadow.glsl"
#else
  rough = clamp(rough, 0.08, 1.0); metallic = saturate(metallic);
  mediump vec3 diffuse = base.rgb * (1.0 - metallic), f0 = mix(vec3(0.08 * mr.z), base.rgb, metallic);
  mediump float NoV = saturate(dot(N, V)), fr = 1.0 - NoV; fr *= fr; fr *= fr;
#ifdef NX_LEAVES
  fr = 0.0;   // the soft normals of foliage are not real surfaces: no rim reflection
#endif
  mediump vec3 lit = vec3(0.0), spec = vec3(0.0);
#ifdef NX_SKIN
  mediump float oil = kSheen * saturate(1.45 - 1.75 * rough) * (1.0 - 0.6 * smoothstep(1.5, 4.5, dist)) * saturate(1.0 - 3.0 * turn);
#endif
#ifdef NX_CLOTH
  mediump vec3 across = vec3(N.z, 0.0, -N.x) * inversesqrt(max(N.x * N.x + N.z * N.z, 0.01));   // threads run round the body: no seams between the pieces of the pattern
  mediump float edge = kSheen * (1.0 - NoV) * (1.0 - NoV); diffuse *= 1.0 - saturate(kSheen * 2.0 - 1.2) * 0.75 * NoV * NoV;   // velvet: the pile seen from the front swallows the light
#endif
  uint dirs = min(f.counts.x, 2u);
  for (uint i = 0u; i < dirs; i++) {
    mediump vec3 L = -lights[i].directionType.xyz; mediump float NoL = dot(N, L);
#ifdef NX_SKIN   // light bleeds past the terminator and into the shadow edge, red furthest
    { const mediump vec3 w = vec3(0.24, 0.10, 0.06);
      if (thin > 0.02 && dot(Ng, L) < 0.1) { mediump float through = saturate(0.35 - dot(V, L)) * thin * sunShadow(i, L * 7.0); lit += lights[i].color.rgb * vec3(0.95, 0.16, 0.06) * (through * 0.55); }   // measured from the lit side of the ear
      if (NoL <= -0.34) continue; mediump float sh = sunShadow(i, Ng) * smoothstep(-0.12, 0.30, dot(Ng, L));      // the edge of the light is drawn by the shape, not by the grid of the shadow map
      lit += lights[i].color.rgb * saturate((NoL + w) / (1.0 + w)) * vec3(mix(sh, sqrt(sh), 0.5), sh, sh) * (1.0 - 0.45 * shut) * (1.0 / kPI); if (NoL <= 0.0) continue;
      mediump vec3 rad = lights[i].color.rgb * (NoL * sh); spec += rad * (fr * saturate(-dot(V, L)) * 0.35);
      vec3 H = normalize(V + L); float NoH = saturate(dot(N, H)), VoH = saturate(dot(V, H)), a = max(rough * rough, 0.012), d = (NoH * a * a - NoH) * NoH + 1.0, q = 1.0 - VoH, q2 = q * q;
      spec += (f0 + (1.0 - f0) * (q2 * q2 * q)) * min(a * a / (kPI * d * d) * 0.25 / mix(NoL * NoV, 1.0, 0.25 + 0.75 * rough), 64.0) * rad;
      if (oil > 0.0) { a = 0.055 + 0.16 * rough * rough + turn; d = (NoH * a * a - NoH) * NoH + 1.0; spec += rad * (oil * 0.035 * grain * min(a * a / (kPI * d * d), 12.0)); } continue; }   // a thin film of oil over the softer skin
#endif
#ifdef NX_CLOTH   // light wraps round the fuzz, edges catch it, and threads draw a highlight out across themselves
    { if (NoL <= -0.25) continue; mediump float wrap = saturate((NoL + 0.25) * 0.8), sh = sunShadow(i, Ng); mediump vec3 rad = lights[i].color.rgb * sh; lit += rad * (mix(saturate(NoL), wrap, 0.3 + 0.5 * kSheen) * grain * (1.0 / kPI)); if (NoL <= 0.0) continue; rad *= NoL;
      spec += rad * (edge * (0.10 + 0.55 * base.rgb) * 0.7); vec3 H = normalize(V + L); float NoH = saturate(dot(N, H)), VoH = saturate(dot(V, H)), q = 1.0 - VoH, q2 = q * q; mediump vec3 Fr = f0 + (1.0 - f0) * (q2 * q2 * q);
      if (rough < 0.8) { float a = max(rough * rough, 0.012), d = (NoH * a * a - NoH) * NoH + 1.0; spec += Fr * min(a * a / (kPI * d * d) * 0.25 / mix(NoL * NoV, 1.0, 0.25 + 0.75 * rough), 64.0) * rad * (1.0 - 0.6 * kAniso); }
      if (kAniso > 0.0) { float t = dot(across, H), s = saturate(1.0 - t * t * 1.6); s *= s; s *= s; s *= s; s *= s; float b = saturate(1.0 - 0.30 * (1.0 - NoH) * 8.0); spec += rad * (kAniso * s * (0.25 + 0.75 * b)) * (0.035 + 0.30 * base.rgb); } continue; }
#endif
#ifdef NX_LEAVES   // foliage: light wraps around the crown and glows through the leaves when the sun is behind them
    mediump float sh = 0.24 + 0.76 * sunShadow(i, vNormal), back = saturate(-dot(V, L)); back *= back; lit += lights[i].color.rgb * (sh * (saturate(NoL * 0.78 + 0.22) * 1.08 + 0.55 * back * back) * (1.0 / kPI)); continue;
#endif
    if (NoL <= 0.0) continue;
    mediump vec3 rad = lights[i].color.rgb * (NoL * sunShadow(i, Ng)); lit += rad * (1.0 / kPI);
#ifdef NX_CHAR
    spec += rad * (fr * saturate(-dot(V, L)) * 0.35);
#endif
    if (rough < 0.8
#ifdef NX_TRANSLUCENT
      && (water || !THRIFT)      // the path of the sun on the sea is for everyone
#elif !defined(NX_CHAR) && !defined(NX_CITY)
      && !THRIFT
#endif
      ) {   // GGX with the cheap visibility term of Karis (mobile); highp where the lobe is sharp
      vec3 H = normalize(V + L); float NoH = saturate(dot(N, H)), VoH = saturate(dot(V, H)), a = max(rough * rough, 0.012), d = (NoH * a * a - NoH) * NoH + 1.0;
      spec += (f0 + (1.0 - f0) * pow(1.0 - VoH, 5.0)) * min(a * a / (kPI * d * d) * 0.25 / mix(NoL * NoV, 1.0, 0.25 + 0.75 * rough), 64.0) * rad; }
  }
  uint n = inst[vInstance].meta.z & 255u;
#ifdef NX_CHAR
  mediump vec3 before = lit;
#endif
  for (uint k = 0u; k < n; k++) {
    uint li = (inst[vInstance].lights[k >> 2] >> ((k & 3u) * 8u)) & 255u; vec3 d = lights[li].positionRange.xyz - vWorldPos; float d2 = dot(d, d), rg = lights[li].positionRange.w;
    if (d2 >= rg * rg) continue; float x = d2 / (rg * rg), w = 1.0 - x * x, att = w * w / (d2 + 1.0) * saturate(
#ifdef NX_SKIN
      0.2 + 0.8 *
#endif
      dot(N, d) * inversesqrt(d2));
    if (uint(lights[li].directionType.w) == 2u) att *= spotAttenuation(dot(-d * inversesqrt(d2), lights[li].directionType.xyz), lights[li].spot.x, lights[li].spot.y);
#if !defined(NX_MASKED) && !defined(NX_CHAR)
    if (glass && rg > 20.0) { float a = max(dot(reflect(-V, N), d) * inversesqrt(d2), 0.0); a *= a; a *= a; a *= a; a *= a; a *= a; spec += lights[li].color.rgb * (0.05 * w * w / (d2 * 0.05 + 1.0) * a * a * a); }   // street lamps mirrored in the glass
#endif
#ifdef NX_LEAVES
    att *= 0.4;   // the lamp hangs among the leaves: at full strength the crown turns neon
#endif
#ifdef NX_CITY
    if (vNormal.y > 0.7) { vec3 R = reflect(-V, N), Ld = d * inversesqrt(d2); float a = max(dot(normalize(vec3(R.x, R.y * 0.35, R.z)), normalize(vec3(Ld.x, Ld.y * 0.35, Ld.z))), 0.0); a *= a; a *= a; a *= a; a *= a; a *= a; a *= a; a *= a; a *= a; spec += lights[li].color.rgb * (0.0022 * w * w / (1.0 + d2 * 0.02) * a * (0.25 * cnight + wet)); }   // lamps drawn out on wet ground
#endif
    lit += lights[li].color.rgb * (att * (1.0 / kPI)); }
#ifdef NX_CHAR   // right under a street lamp a white dress would burn out and glow: near lamps are eased in, far ones stay as they are
  { mediump vec3 q = lit - before; lit = before + q / (1.0 + 0.9 * max(q.r, max(q.g, q.b))); }
#endif
  mediump vec3 amb = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.5 + 0.5 * N.y) * f.skyZenith.w;
#ifdef NX_BAKED   // corners and rooms get less of the sky; lamps reach what is near them
  { mediump float open_ = 0.12 + 0.88 * vUV1.x; amb *= mix(vec3(0.92, 0.90, 0.86) * open_, vec3(open_), open_); lit += vec3(1.0, 0.80, 0.55) * (vUV1.y * 1.35); }
#endif
#if defined(NX_PC) && !defined(NX_TRANSLUCENT)
  if (f.aoParams.x > 0.5) { mediump float corner = textureLod(sampler2D(tCorner, smp), gl_FragCoord.xy / f.cameraParams.zw, 0.0).r; amb *= mix(vec3(corner * corner, corner, corner) , vec3(corner), 0.6 + 0.4 * corner); lit *= 0.55 + 0.45 * corner; }
#endif
#ifdef NX_CHAR   // never a black cut-out: a soft light from the camera where no other light falls, and a rim from the sky behind
#ifdef NX_SKIN   // shut-in places keep a warm rest of the light that bounces between skin and skin; the down of the skin shows as a breath of light on the outline
  { mediump vec3 open_ = vec3(1.0) - shut * vec3(0.52, 0.70, 0.76); amb *= open_ * vec3(1.15, 1.05, 1.05); lit *= vec3(0.84, 0.92, 1.05); float fz = 1.0 - NoV; amb += amb * (fz * fz * 0.22 * step(0.001, kSheen)); }
#endif
  mediump vec3 rim = (amb * 0.35 + f.aoParams.w * 1.5) * (fr * (0.6 + 0.4 * N.y));
#if defined(NX_SKIN) || defined(NX_CLOTH)
  if (dirs > 0u) rim += lights[0].color.rgb * (fr * saturate(0.35 - dot(lights[0].directionType.xyz, N)) * (0.35 + 0.65 * saturate(dot(V, lights[0].directionType.xyz) + 0.6)) * 0.085);
#endif
 amb += f.aoParams.w * (0.35 + 0.65 * NoV) * saturate(1.0 - 2.0 * lit.g)
#ifdef NX_SKIN
    * (1.0 - 0.6 * shut)
#endif
    ;
#endif
#ifdef NX_CITY
  lit += bounce;
#endif
#ifdef NX_SKIN
  spec *= 1.0 - 0.9 * shut * shut;
  { mediump vec3 R = reflect(-V, N); spec += (1.0 - shut) * skyAt(R) * (oil * grain * (0.035 + 0.35 * fr)); }
#endif
#ifdef NX_CLOTH
  amb *= mix(vec3(0.80, 0.86, 0.96) * open1, vec3(1.0), open1); lit *= 0.45 + 0.55 * open1;      // folds: less sky, and what is left is a little blue
  spec += amb * (edge * (0.12 + 0.75 * base.rgb)); if (kAniso > 0.0) { mediump float t = dot(across, V), s = saturate(1.0 - t * t); s *= s; spec += amb * (kAniso * s * s * 0.22) * (0.10 + base.rgb); }
#endif
  col = diffuse * (lit + amb) + spec + emissive;
#ifdef NX_CITY   // mirrors: puddles and the wet film; the panes of the shops (the lit pictures of the street atlas lie behind glass)
  { bool ground = vNormal.y > 0.7, pane = !ground && em.x > 0.0 && (uv0.y < 0.3125 || (uv0.y < 0.625 && uv0.x > 0.5 && uv0.x < 0.75) || (uv0.y > 0.75 && uv0.y < 0.875 && uv0.x > 0.4375 && uv0.x < 0.625)) && dist < 70.0 - 50.0 * f.aoParams.y;
    float film = ground ? max(wet, max(0.30 * cnight, 0.52 * soaked)) : 0.0; if (pane || (film > 0.02 + 0.10 * f.aoParams.y && dist < 170.0 - 100.0 * f.aoParams.y)) {
      vec3 M = ground ? normalize(mix(N, vec3(0.0, 1.0, 0.0), 0.75) + vec3(rings.x, 0.0, rings.y) * 0.10) : normalize(vNormal), R = reflect(-V, M); R.y = ground ? max(R.y, 0.02) : R.y; float c = 1.0 - saturate(dot(M, V)), c2 = c * c, F = (ground ? 0.03 : 0.045) + 0.95 * c2 * c2 * c; vec3 sky0 = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.7) * f.skyZenith.w;
      vec3 seen = cityMirror(vWorldPos + M * 0.05, R, cnight, skyAt(R), sky0, ground ? mix(1.0, 0.25, wet) : 0.0); F *= ground ? film : 1.0; col = col * (1.0 - F) + seen * F; } }
#endif
#ifdef NX_CHAR
  col += rim * (0.35 + 0.65 * base.rgb);
#endif
#ifdef NX_ARM   // weapons: the metal mirrors a whole landscape (sky, the dark line of trees and houses, the ground, the glow round the sun), blurred by its roughness; corners see little of it
  { vec3 R = reflect(-V, N); mediump float open_ = 1.0 - shutIn, so = saturate(open_ * open_ * 1.25 - 0.12 + 0.5 * NoV * open_); mediump vec4 q = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04); mediump float a4 = min(q.x * q.x, exp2(-9.28 * NoV)) * q.x + q.y; mediump vec2 ab = vec2(-1.04, 1.04) * a4 + q.zw; mediump vec3 F = f0 * ab.x + ab.y;
    mediump float soft = 0.03 + 0.55 * rough, line = 1.0 - smoothstep(0.02, 0.10 + soft, abs(R.y - 0.05)); mediump vec3 env = skyAt(R) * (1.0 - 0.62 * line * (1.0 - 0.6 * rough)); env += env * smoothstep(0.35 - soft, 0.55 + soft, R.y) * 0.55 * (1.0 - rough);
    mediump float sun = saturate(dot(R, -f.sunDir.xyz)); sun *= sun; sun *= sun; env += f.sunColor.rgb * (sun * (0.020 + 0.10 * (1.0 - rough) * sun)); env = mix(env, amb, rough * rough * 0.75);
    col -= diffuse * amb * (shutIn * 0.75); col += env * F * so; if (rough < 0.10) col += skyAt(R) * mix(vec3(0.10, 0.05, 0.30), vec3(0.05, 0.22, 0.20), saturate(NoV * 1.4 - 0.3)) * (0.35 + fr); }
#else
  if (rough >= 0.6) col += amb * (f0 * 0.8 + fr * (1.0 - rough) * 0.5 * (1.0 - f0));   // rough surfaces: blurred sky
  else { vec3 R = reflect(-V, N); col += (glass ? glassSky(R) : vec3(skyAt(R))) * (f0 + (1.0 - f0) * fr * (1.0 - rough)); }
#endif
#ifdef NX_TRANSLUCENT
  alpha = base.a;
  if (water) { alpha = mix(alpha, 1.0, fr); mediump vec3 R = reflect(-V, N); R.y = abs(R.y);
    col = diffuse * (lit + amb) * alpha * (1.0 - 0.85 * fr) + spec * mix(1.0, 0.22, smoothstep(80.0, 420.0, dist)) + skyAt(R) * mix(0.02, 0.85, fr); }
  else col = diffuse * (lit + amb) * alpha + (col - diffuse * (lit + amb));
#endif
#endif   // eyes, hair
  // fog: same height integral as nx_fog.glsl
  float dens = f.fogColor.w, fd = dist - f.fogParams.z;
  if (dens > 0.0 && fd > 0.0) { float k = max(f.fogParams.x, 1e-4), h0 = f.cameraPos.y - f.fogParams.y, dh = k * (vWorldPos.y - f.cameraPos.y), e0 = exp(-k * h0);
    float fh = abs(dh) > 1e-3 ? e0 * (1.0 - exp(-dh)) / dh : e0; mediump float amount = min(1.0 - exp(-dens * fd * max(fh, 0.0)), f.fogParams.w);
    mediump float s = saturate(-dot(V, f.sunDir.xyz)); s *= s; s *= s; s *= s; col = mix(col, (f.fogColor.rgb + f.sunColor.rgb * s * 0.15) * alpha, amount); }
#ifdef NX_MASKED
  alpha = cover;
#endif
  outColor = vec4(col, alpha);
}
