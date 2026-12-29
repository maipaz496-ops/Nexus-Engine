// Body of main() for what is drawn, not photographed (scene_lite.frag, -DNX_TOON): two tones with a clean edge between them, the darker one deeper in its own colour; no pores, no shine but the ring on the hair.
//   metal slot: r = takes the ring of light (hair), g = flat (a face, an eye: shaded by a few large planes, and hair does not throw its broken shade on it), b = shade put there by hand
{
  mediump vec3 mk = TEX(tMetal, UV(kSlotMetal)).rgb; mediump float NoV = saturate(dot(N, V)), fr = 1.0 - NoV, plain = mk.g; mediump float top = max(max(base.r, base.g), max(base.b, 0.02));
  mediump vec3 deep = base.rgb * mix(vec3(0.80, 0.67, 0.72), base.rgb / top, 0.35), sum = vec3(0.0), shine = vec3(0.0); mediump vec3 S = normalize(cross(N, vTangent.xyz)) * vTangent.w; mediump float day = 0.0;
  for (uint i = 0u; i < min(f.counts.x, 2u); i++) {
    mediump vec3 L = -lights[i].directionType.xyz, c = lights[i].color.rgb * (1.0 / kPI); c = mix(c, vec3(dot(c, vec3(0.30, 0.52, 0.18))), 0.55); mediump float NoL = dot(N, L), place = sunShadow(i, L * (6.0 + 12.0 * plain)), near = plain > 0.5 ? 1.0 : sunShadow(i, Ng), aa = 0.035 + 0.10 * plain;      // place: does the sun reach where she stands; near: does something of her own stand in the way
    mediump float t = smoothstep(-aa, aa, NoL + 0.16 * plain - 0.05) * smoothstep(0.12, 0.88, near) * (1.0 - mk.b); day = max(day, place);
    sum += c * place * mix(deep * 0.20, base.rgb * 0.40, t);
    if (mk.r > 0.02) { vec3 H = normalize(V + L); mediump float x = dot(S, H) + 0.10 + (mk.r - 0.62) * 0.30, band = smoothstep(0.110, 0.080, abs(x)); shine += c * (place * t * band * smoothstep(0.02, 0.3, mk.r) * 0.15); }
    shine += c * (place * smoothstep(0.62, 0.78, fr) * saturate(NoL + 0.35) * 0.07); }      // the thin light on the outline
  uint n = inst[vInstance].meta.z & 255u;
  for (uint k = 0u; k < n; k++) {
    uint li = (inst[vInstance].lights[k >> 2] >> ((k & 3u) * 8u)) & 255u; vec3 d = lights[li].positionRange.xyz - vWorldPos; float d2 = dot(d, d), rg = lights[li].positionRange.w; if (d2 >= rg * rg) continue; float x = d2 / (rg * rg), w2 = 1.0 - x * x, near = w2 * w2 / (d2 + 1.0);
    if (uint(lights[li].directionType.w) == 2u) near *= spotAttenuation(dot(-d * inversesqrt(d2), lights[li].directionType.xyz), lights[li].spot.x, lights[li].spot.y); sum += lights[li].color.rgb * (near * (1.0 / kPI)) * mix(deep * 0.5, base.rgb, smoothstep(-0.10, 0.12, dot(N, d) * inversesqrt(d2) + 0.2 * plain)); }
  mediump vec3 amb = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.62 + 0.25 * N.y) * f.skyZenith.w; amb += f.aoParams.w * 0.7 * (1.0 - day);
  col = sum + amb * 0.66 * mix(base.rgb, deep, 0.35 + 0.5 * mk.b) + shine * mix(vec3(1.0), base.rgb / top, 0.45);
}
