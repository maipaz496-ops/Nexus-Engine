// Body of main() for hair (scene_lite.frag, -DNX_HAIR). Strands run along +v of the UV map, root first; the inputs are described in docs/HAIR.md.
//   Detail = change of tone and of highlight from strand to strand, Sheen = shine, Aniso = sun through the tips, Soft = shade between strands and layers;
//   baseColor tints the tips, the emissive colour tints the roots (nothing is emitted), Roughness widens the highlights.
{
  mediump float kVar = materials[mi].aoClip.z, kShine = materials[mi].aoClip.w, kTips = uintBitsToFloat(flagsZW.x), kDeep = uintBitsToFloat(flagsZW.y), id = 0.5, gap = 0.0, r = mr.y; bool close_ = dist < 5.0;
  if (close_ && (flags & (kPackedORM | kMetalRoughGB)) != 0u) { mediump vec3 q = texture(sampler2D(tMetal, smp), UV(kSlotMetal), 0.7).rgb; id = q.r; r *= q.g; gap = q.b; }      // red: one number per strand, blue: how deep between strands
  // the pictures hold the middle tone of the strands: dark roots, tips bleached by the sun
  bool known = vUV1.x + vUV1.y > 0.001; mediump float along = known ? vUV1.x : 0.5, deep = known ? vUV1.y : 0.0; mediump float rnd = (id - 0.5) * kVar;
  mediump vec3 hair = base.rgb * (known ? mix(em.rgb / max(materials[mi].baseColor.rgb, vec3(0.05)), vec3(1.85, 1.94, 2.02), saturate(along + rnd * 0.12)) : vec3(1.0)); hair *= (1.0 + 0.55 * rnd) * mix(vec3(1.0), vec3(1.07, 0.95, 0.96), rnd);
  mediump float shade = 1.0 - kDeep * max(max(gap * 0.85, deep * 0.30), known ? 0.18 * (1.0 - smoothstep(0.02, 0.22, along)) : 0.0);
  mediump vec3 S = normalize(cross(N, vTangent.xyz)) * vTangent.w; mediump float SoV = dot(S, V), NoV = saturate(dot(N, V)), fr = 1.0 - NoV, jit = rnd * 0.30 + (base.g - 0.3) * 0.18 * (1.0 - kVar); fr *= fr; fr *= fr;
  r = clamp(r, 0.15, 1.0); mediump float w1 = 0.045 + 0.10 * r, w2 = 0.11 + 0.24 * r, k1 = 1.0 / (w1 * w1), k2 = 1.0 / (w2 * w2);      // two lobes: light mirrored on the strand, more than half in the colour of the hair, moved to the root; none where the strands meet at the crown; light that went through it and back, in its own colour, wide, moved to the tip
  mediump vec3 lit = vec3(0.0), spec = vec3(0.0), tint1 = mix(vec3(1.0), hair * (1.0 / max(max(hair.r, hair.g), max(hair.b, 0.05))), 0.62), tint2 = hair * (0.75 + 0.9 * hair); mediump float g1 = (0.030 + 0.095 * kShine) * (known ? smoothstep(0.04, 0.26, along) : 1.0), g2 = 0.060 + 0.120 * kShine;
  for (uint i = 0u; i < min(f.counts.x, 2u); i++) {
    mediump vec3 L = -lights[i].directionType.xyz; mediump float NoL = dot(N, L), VoL = dot(V, L), SoL = dot(S, L), sh = sunShadow(i, Ng), wrap = saturate(NoL * 0.65 + 0.35) * (0.55 + 0.45 * sqrt(saturate(1.0 - SoL * SoL))), back = saturate(-VoL); back *= back;
    mediump float il = inversesqrt(max(2.0 + 2.0 * VoL, 0.02)), SoH = (SoL + SoV) * il, NoH = (NoL + dot(N, V)) * il, a = SoH - NoH * (0.10 + jit); a = exp2(-a * a * k1);
    mediump vec3 rad = lights[i].color.rgb * sh; mediump float b = 0.0; if (close_) { b = SoH + NoH * (0.15 - jit); b = exp2(-b * b * k2) * (0.7 + 0.6 * id); }
    spec += rad * (wrap * shade) * (tint1 * (a * g1) + tint2 * (b * g2)); lit += rad * ((wrap * mix(1.0, shade, 0.65) + back * (0.10 + 0.5 * fr)) * (1.0 / kPI));
    if (close_ && kTips > 0.0 && back > 0.02) { mediump float thin_ = kTips * smoothstep(0.35, 1.0, along) * (1.0 - 0.8 * max(deep, gap)); if (thin_ > 0.01) lit += lights[i].color.rgb * (0.4 + 0.9 * hair) * (sunShadow(i, L * 5.0) * back * thin_ * 0.75); } }      // the sun behind: thin tips light up in their own colour
  uint n = inst[vInstance].meta.z & 255u;
  for (uint k = 0u; k < n; k++) {
    uint li = (inst[vInstance].lights[k >> 2] >> ((k & 3u) * 8u)) & 255u; vec3 d = lights[li].positionRange.xyz - vWorldPos; float d2 = dot(d, d), rg = lights[li].positionRange.w; if (d2 >= rg * rg) continue;
    d *= inversesqrt(d2); float x = d2 / (rg * rg), w = 1.0 - x * x, att = w * w / (d2 + 1.0); if (uint(lights[li].directionType.w) == 2u) att *= spotAttenuation(dot(-d, lights[li].directionType.xyz), lights[li].spot.x, lights[li].spot.y);
    mediump vec3 c = lights[li].color.rgb * att; lit += c * ((0.25 + 0.75 * saturate(dot(N, d))) * mix(1.0, shade, 0.65) * (1.0 / kPI));
    if (close_) { mediump float il = inversesqrt(max(2.0 + 2.0 * dot(V, d), 0.02)), a = (dot(S, d) + SoV) * il - 0.10 - jit; spec += c * (exp2(-a * a * k1) * saturate(dot(N, d) + 0.3) * shade * (g1 * tint1 + g2 * tint2)); } }      // neon runs along the strands
  mediump vec3 amb = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.5 + 0.5 * N.y) * f.skyZenith.w; if (!gl_FrontFacing) amb = mix(amb, f.skyHorizon.rgb * (1.8 * f.skyZenith.w), saturate(-1.4 * N.y - 0.1));   // the underside of a lock is lit through the thin hair above it
  mediump vec3 rim = (amb * 0.35 + f.aoParams.w * 1.5) * (fr * (0.6 + 0.4 * N.y) * shade); if (f.counts.x > 0u) { mediump vec3 toSun = -lights[0].directionType.xyz; rim += lights[0].color.rgb * (fr * saturate(0.45 + dot(N, toSun)) * (0.4 + 0.6 * saturate(0.6 - dot(V, toSun))) * 0.30); }      // the sun draws a thin line round the head amb += f.aoParams.w * (0.35 + 0.65 * NoV) * saturate(1.0 - 2.0 * lit.g);
  mediump float il = inversesqrt(2.0 + 2.0 * abs(V.y)), ring = (S.y + SoV) * il + (N.y + NoV) * il * (0.10 - jit); ring = exp2(-ring * ring * k2 * 0.7);      // the sky's own soft ring
  col = hair * (lit + amb * (0.30 + 0.70 * shade)) + spec + (amb * (ring * shade * (0.16 + 0.34 * kShine)) + rim) * hair;
}
