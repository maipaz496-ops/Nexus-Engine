// Body of main() for eyeballs (scene_lite.frag, -DNX_EYE). The UV is flat, seen along the look: iris in the middle, v down, 45.4 mm wide (tools/animation/callejera/ojos.py).
//   Detail = depth of the iris under the cornea, Sheen = moisture, Aniso = size of the pupil (0.5 natural), Soft = shade of the lid
{
  const float IR = 0.204, PUPIL = 0.38; float kDepth = materials[mi].aoClip.z, kWet = materials[mi].aoClip.w, kPupil = uintBitsToFloat(flagsZW.x), kLid = uintBitsToFloat(flagsZW.y);
  vec2 q = uv0 - 0.5; float r2 = dot(q, q) / (IR * IR), flat_ = saturate(1.0 - r2); vec3 T = normalize(vTangent.xyz - N * dot(N, vTangent.xyz)), B = cross(N, T) * vTangent.w;   // B points down, towards the lower lid
  mediump vec3 amb = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.5 + 0.5 * N.y) * f.skyZenith.w; mediump float around = dot(amb, vec3(0.3, 0.5, 0.2)), seen = around * 3.0;   // how much light reaches the eye: it closes the pupil
  // light that comes in on one side of the cornea lands on the other side of the iris, and the bulge of the cornea turns the mirror
  mediump float iris = smoothstep(1.06, 0.94, r2), bulge = 1.15 * smoothstep(1.35, 0.75, r2); vec3 Nc = normalize(N + (T * q.x + B * q.y) * bulge), R = reflect(-V, Nc); float NoV = saturate(dot(Nc, V)), rough2 = mix(0.045, 0.012, kWet);
  mediump float lid = 1.0 - kLid * (1.15 * smoothstep(0.12, -0.13, q.y)), corner = 1.0 - 0.45 * kLid * smoothstep(0.24, 0.42, abs(q.x)); mediump vec3 lit = vec3(0.0), spec = vec3(0.0); mediump vec2 slope = q * (1.5 / IR);
  for (uint i = 0u; i < min(f.counts.x, 2u); i++) {
    mediump vec3 L = -lights[i].directionType.xyz, c = lights[i].color.rgb; mediump float NoL = dot(N, L), sh = 0.0;
    if (NoL > -0.3) { sh = 0.4 * sunShadow(i, Ng) + 0.3 * (sunShadow(i, Ng + T * 3.0) + sunShadow(i, Ng - T * 3.0)); sh = mix(sh, 0.18 + 0.64 * sh, iris); }      // the cornea spreads the light: no hard edge of a shadow across the iris
    seen += dot(c, vec3(0.1, 0.16, 0.06)) * (0.35 + 0.65 * sh);
    mediump float side = saturate(0.75 * NoL + 0.25 - 0.55 * dot(slope, vec2(dot(L, T), dot(L, B)))); lit += c * (mix(saturate((NoL + 0.3) / 1.3), side, iris) * (1.0 / kPI)) * vec3(sqrt(sh), sh, sh);
    vec3 H = normalize(V + L); float NoH = saturate(dot(Nc, H)), d = (NoH * rough2 * rough2 - NoH) * NoH + 1.0; spec += c * (saturate(dot(Nc, L) * 4.0) * sh * (0.02 + 0.03 * kWet) * min(rough2 * rough2 / (kPI * d * d) * 0.25, 90.0)); }
  uint n = inst[vInstance].meta.z & 255u;
  for (uint k = 0u; k < n; k++) {
    uint li = (inst[vInstance].lights[k >> 2] >> ((k & 3u) * 8u)) & 255u; vec3 d = lights[li].positionRange.xyz - vWorldPos; float d2 = dot(d, d), rg = lights[li].positionRange.w; if (d2 >= rg * rg) continue;
    d *= inversesqrt(d2); float x = d2 / (rg * rg), w = 1.0 - x * x, att = w * w / (d2 + 1.0); if (uint(lights[li].directionType.w) == 2u) att *= spotAttenuation(dot(-d, lights[li].directionType.xyz), lights[li].spot.x, lights[li].spot.y);
    mediump vec3 c = lights[li].color.rgb * att; seen += dot(c, vec3(0.1, 0.16, 0.06)); lit += c * ((0.2 + 0.8 * saturate(dot(N, d) - 0.4 * iris * dot(slope, vec2(dot(d, T), dot(d, B))))) * (1.0 / kPI));
    float a = max(dot(R, d), 0.0); a *= a; a *= a; a *= a; a *= a; a *= a; a *= a; spec += lights[li].color.rgb * (w * w / (d2 * 0.15 + 1.0) * a * a * 0.05 * (0.4 + 0.6 * kWet)); }
  mediump vec3 fill = amb + f.aoParams.w * (0.35 + 0.65 * NoV) * saturate(1.0 - 2.0 * lit.g);
  // the iris lies flat behind the cornea: the line of sight, bent by the water, meets it further away from the viewer
  vec3 Vt = vec3(dot(V, T), dot(V, B), max(dot(V, N), 0.25)); vec2 p = q - Vt.xy * (kDepth * 0.075 * flat_ / Vt.z); float pr = length(p) / IR, open_ = mix(0.60, 0.34, seen / (seen + 0.55)) * (0.4 + 1.2 * kPupil);
  if (pr < 1.0) { float t = pr < open_ ? pr / open_ * PUPIL : PUPIL + (pr - open_) / (1.0 - open_) * (1.0 - PUPIL); p *= t / max(pr, 1e-3); }
  mediump vec3 eye = TEX(tBase, p + 0.5).rgb * materials[mi].baseColor.rgb; eye *= 1.0 - 0.35 * iris * kDepth * smoothstep(0.55, 1.0, r2);   // the rim of the cornea shades the edge of the iris
  { mediump float strong = dot(lit, vec3(0.3, 0.5, 0.2)); lit /= 1.0 + 0.75 * iris * strong; }      // full sun does not wash the colour out of the iris
  col = eye * (lit * mix(1.0, 1.25, iris) + fill) * (lid * corner);
  // the wet surface: the sky, a soft window of light that makes the look alive in the shade too, and the line of tears on the lower lid
  mediump float fr = 1.0 - NoV; fr *= fr; fr *= fr; mediump float F = (0.03 + 0.03 * kWet) + 0.8 * fr; vec3 H = normalize(2.0 * V + vec3(0.0, 0.62, 0.0) + cross(vec3(0.0, 1.0, 0.0), V) * 0.40);
  vec2 at = clamp(q + vec2(dot(H - Nc, T), dot(H - Nc, B)) * 0.32, vec2(-0.085, -0.105), vec2(0.085, -0.065));   // it slides with the camera but never leaves the iris
  mediump float window = smoothstep(0.036, 0.024, length((q - at) * vec2(1.0, 0.82))); col += (skyAt(R) * (F * 1.6) + (max(amb, vec3(0.10)) + f.aoParams.w) * (window * 2.2 * kWet)) * mix(1.0, lid, 0.4) + spec * mix(1.0, lid, 0.5);
  mediump float tear = (q.y - 0.186 + 0.55 * q.x * q.x) * 70.0; col += (amb * 0.55 + lit * 0.5) * (kWet * 0.5 * exp(-tear * tear));
}
