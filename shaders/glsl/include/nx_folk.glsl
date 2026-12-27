// Body of main() for people who wear a single picture (scene_lite.frag, -DNX_FOLK): skin, hair, eyes and cloth told apart by a second one, everything in one pass so that a crowd stays cheap.
//   metal slot: r skin, g roughness, b hair (r and b together: an eye); normal slot: folds, seams, threads, strands; emissive slot: a small weave seen from close by. Strands run along +v.
{
  mediump vec3 mk = TEX(tMetal, UV(kSlotMetal)).rgb; mediump float eye = saturate((min(mk.r, mk.b) - 0.35) * 3.0), skin = mk.r * (1.0 - eye), strand = mk.b * (1.0 - eye), cloth = saturate(1.0 - mk.r - mk.b); rough = clamp(mk.g + turn + 0.07 * skin, 0.10, 1.0); bool close_ = dist < 7.0;
  if (eye > 0.5) N = Ng;
  if (cloth > 0.5 && dist < 5.0) { mediump vec2 w = (TEX(tEmissive, vUV * 72.0).xy * 2.0 - 1.0) * (0.34 * saturate(1.4 - dist * 0.3)); mediump vec3 Tg = normalize(vTangent.xyz - N * dot(N, vTangent.xyz)); N = normalize(N + Tg * w.x + cross(N, Tg) * (vTangent.w * w.y)); }
  mediump float NoV = saturate(dot(N, V)), fr = 1.0 - NoV, edge = fr * fr; fr = edge * edge; mediump vec3 S = normalize(cross(Ng, vTangent.xyz)) * vTangent.w + N * 0.0, lit = vec3(0.0), spec = vec3(0.0), f0 = vec3(mix(0.040, 0.030, skin)); mediump float SoV = dot(S, V), jit = (base.g - 0.3) * 0.22;
  const mediump vec3 bleed = vec3(0.26, 0.10, 0.06); mediump vec3 w = bleed * skin + vec3(0.18 * cloth + 0.35 * strand), tone = base.rgb * (1.0 / max(max(base.r, base.g), max(base.b, 0.06)));
  for (uint i = 0u; i < min(f.counts.x, 2u); i++) {
    mediump vec3 L = -lights[i].directionType.xyz; mediump float NoL = dot(N, L); if (NoL <= -0.36) continue; mediump float sh = sunShadow(i, Ng) * mix(1.0, smoothstep(-0.14, 0.30, dot(Ng, L)), skin); mediump vec3 c = lights[i].color.rgb;
    lit += c * saturate((NoL + w) / (1.0 + w)) * vec3(mix(sh, sqrt(sh), 0.5 * skin), sh, sh) * (1.0 / kPI); mediump float back = saturate(-dot(V, L)); spec += c * (sh * back * fr * 0.30);                         // light bleeds past the edge of the shade in red on skin, softly on cloth
    vec3 H = normalize(V + L); float NoH = saturate(dot(N, H)), VoH = saturate(dot(V, H)), q = 1.0 - VoH, q2 = q * q;
    if (strand > 0.5) { mediump float SoH = dot(S, H), a = SoH - NoH * (0.09 + jit), b = SoH + NoH * (0.14 - jit); spec += c * (sh * saturate(NoL * 0.65 + 0.35)) * (mix(vec3(1.0), tone, 0.60) * (0.085 * exp2(-a * a * 85.0)) + base.rgb * (0.16 * exp2(-b * b * 22.0))); continue; }      // the ring of light across the strands, and a wider one in their own colour
    if (NoL <= 0.0) continue; mediump vec3 rad = c * (NoL * sh); float a = max(rough * rough, 0.010), d = (NoH * a * a - NoH) * NoH + 1.0; spec += (f0 + (1.0 - f0) * (q2 * q2 * q)) * min(a * a / (kPI * d * d) * 0.25 / mix(NoL * NoV, 1.0, 0.25 + 0.75 * rough), 48.0) * rad;
    if (skin > 0.5 && close_) { a = 0.085 + turn; d = (NoH * a * a - NoH) * NoH + 1.0; spec += rad * (0.008 * saturate(1.5 - 2.0 * rough) * min(a * a / (kPI * d * d), 10.0)); }                           // a thin film of oil
    spec += rad * (cloth * edge * (0.05 + 0.30 * base.rgb)); }                                                                                                                                                       // fuzz
  uint n = inst[vInstance].meta.z & 255u;
  for (uint k = 0u; k < n; k++) {
    uint li = (inst[vInstance].lights[k >> 2] >> ((k & 3u) * 8u)) & 255u; vec3 d = lights[li].positionRange.xyz - vWorldPos; float d2 = dot(d, d), rg = lights[li].positionRange.w; if (d2 >= rg * rg) continue; float x = d2 / (rg * rg), w2 = 1.0 - x * x, att = w2 * w2 / (d2 + 1.0) * saturate(0.15 + 0.85 * dot(N, d) * inversesqrt(d2));
    if (uint(lights[li].directionType.w) == 2u) att *= spotAttenuation(dot(-d * inversesqrt(d2), lights[li].directionType.xyz), lights[li].spot.x, lights[li].spot.y); lit += lights[li].color.rgb * (att * (1.0 / kPI)); }
  mediump vec3 amb = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.5 + 0.5 * N.y) * f.skyZenith.w, R = reflect(-V, N), rim = (amb * 0.35 + f.aoParams.w * 1.5) * (fr * (0.6 + 0.4 * N.y)); amb += f.aoParams.w * (0.35 + 0.65 * NoV) * saturate(1.0 - 2.0 * lit.g); amb *= mix(vec3(1.0), vec3(1.04, 0.99, 0.97), skin);
  col = base.rgb * (lit + amb) + spec + amb * (cloth * edge * (0.05 + 0.40 * base.rgb)) + rim * (0.35 + 0.65 * base.rgb);
  if (strand > 0.5) { mediump float il = inversesqrt(2.0 + 2.0 * abs(V.y)), ring = (S.y + SoV) * il + (N.y + NoV) * il * (0.10 - jit); col += amb * base.rgb * (0.45 * exp2(-ring * ring * 16.0)); }                    // the sky's own soft ring
  else if (eye > 0.5) { mediump float sun = saturate(dot(R, -f.sunDir.xyz)); sun *= sun; sun *= sun; sun *= sun; sun *= sun; col = col * 0.92 + skyAt(R) * (0.05 + 0.60 * fr) + f.sunColor.rgb * (0.35 * sun * sun); }          // wet
  else col += skyAt(R) * ((f0.x + (1.0 - f0.x) * fr * 0.5) * (1.0 - rough) * (0.7 + 0.5 * skin));
}
