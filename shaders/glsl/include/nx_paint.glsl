// Car paint (fs_lite_paint): coloured metal flakes under a coat of clear lacquer. Included inside main() of scene_lite.frag, writes `col`.
//   kDetail  flakes          kSheen  clear coat (0 = matt paint, 1 = mirror)     kAniso  second colour seen at a slant (pearl, colour change), it is EmissiveColor     kSoft  size of the flakes
//   the lacquer mirrors the sky, the sun, the street lamps and the neon of the street
{
  mediump float kDetail = materials[mi].aoClip.z, kSheen = materials[mi].aoClip.w, kAniso = uintBitsToFloat(flagsZW.x), kSoft = uintBitsToFloat(flagsZW.y);
  mediump float NoV = saturate(dot(N, V)), slant = 1.0 - NoV, s2 = slant * slant, coat = kSheen * (0.04 + 0.96 * s2 * s2 * slant);
  mediump vec3 other = materials[mi].emissive.rgb, tone = mix(base.rgb, other, kAniso * smoothstep(0.15, 0.85, slant)); mediump vec3 body = tone * mix(1.0, 1.15 - 0.45 * slant, 0.35 + 0.65 * metallic);      // metal under lacquer darkens towards the edge
  // flakes: little mirrors turned every way, fixed to the body; they melt into an even gloss before they get smaller than a pixel
  mediump vec3 Nf = N; mediump float spark = 0.0;
  if (kDetail > 0.0 && dist < 9.0) { vec3 p = vec3(vUV * 6.0, vUV1.x) ; mat4 M = inst[vInstance].model; vec3 q = vWorldPos - M[3].xyz; p = vec3(dot(q, M[0].xyz), dot(q, M[1].xyz), dot(q, M[2].xyz)) * (420.0 / (0.35 + 2.0 * kSoft));
    float seen = saturate(1.5 - 1.2 * length(fwidth(p))); if (seen > 0.0) { vec3 i = floor(p), h = fract(sin(vec3(dot(i, vec3(127.1, 311.7, 74.7)), dot(i, vec3(269.5, 183.3, 246.1)), dot(i, vec3(113.5, 271.9, 124.6)))) * 4375.85); Nf = normalize(N + (h - 0.5) * (0.55 * kDetail * seen)); spark = h.x * h.x * seen; } }
  mediump vec3 lit = vec3(0.0), gloss = vec3(0.0), film = vec3(0.0); mediump float ac = mix(0.45, 0.035, kSheen), a2 = ac * ac, af = max(0.10, rough * rough + 0.10), f2 = af * af;
  for (uint i = 0u; i < min(f.counts.x, 2u); i++) { mediump vec3 L = -lights[i].directionType.xyz; mediump float NoL = dot(N, L); if (NoL <= 0.0) continue; mediump float sh = sunShadow(i, Ng); mediump vec3 rad = lights[i].color.rgb * (NoL * sh); lit += rad * (1.0 / kPI);
    vec3 H = normalize(V + L); float n1 = saturate(dot(Nf, H)), n2 = saturate(dot(N, H)), d1 = n1 * n1 * (f2 - 1.0) + 1.0, d2 = n2 * n2 * (a2 - 1.0) + 1.0;
    gloss += rad * min(f2 / (kPI * d1 * d1) * 0.25, 10.0) * (1.0 + 5.0 * spark * kDetail); film += rad * min(a2 / (kPI * d2 * d2) * 0.25, 40.0); }
  uint n = inst[vInstance].meta.z & 255u;
  for (uint k = 0u; k < n; k++) { uint li = (inst[vInstance].lights[k >> 2] >> ((k & 3u) * 8u)) & 255u; vec3 d = lights[li].positionRange.xyz - vWorldPos; float dd = dot(d, d), rg = lights[li].positionRange.w; if (dd >= rg * rg) continue; float x = dd / (rg * rg), w = 1.0 - x * x, att = w * w / (dd + 1.0); vec3 L = d * inversesqrt(dd);
    if (uint(lights[li].directionType.w) == 2u) att *= spotAttenuation(dot(-L, lights[li].directionType.xyz), lights[li].spot.x, lights[li].spot.y); float NoL = saturate(dot(N, L)); if (NoL <= 0.0) continue; mediump vec3 rad = lights[li].color.rgb * (att * NoL); lit += rad * (1.0 / kPI);
    vec3 H = normalize(V + L); float n1 = saturate(dot(Nf, H)), n2 = saturate(dot(N, H)), d1 = n1 * n1 * (f2 - 1.0) + 1.0, d2 = n2 * n2 * (a2 - 1.0) + 1.0; gloss += rad * min(f2 / (kPI * d1 * d1) * 0.25, 6.0) * (1.0 + 5.0 * spark * kDetail); film += rad * min(a2 / (kPI * d2 * d2) * 0.25, 12.0); }
  mediump vec3 amb = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.5 + 0.5 * N.y) * f.skyZenith.w;
  vec3 R = reflect(-V, N), sky = skyAt(R), sky0 = mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.7) * f.skyZenith.w; float night = saturate(1.35 - 4.5 * max(sky0.g, sky0.b));
  mediump vec3 around = mix(vec3(1.0, 0.22, 0.62), vec3(0.18, 0.80, 1.0), 0.5 + 0.5 * sin(vWorldPos.x * 0.9 + vWorldPos.z * 0.7 + R.x * 0.5)) * (night * exp(-1.3 * abs(R.y - 0.15)) * (vWorldPos.x > 900.0 ? 0.38 : 0.10));      // the neon of the street, blurred by the flakes
  vec3 seen = sky + around * 1.2;
  mediump vec3 metalSky = mix(amb, sky * 0.7, 0.16) + around * 0.5; amb += around * 0.12;
  col = body * ((1.0 - 0.45 * metallic) * (lit + amb) + metallic * (gloss * 1.6 + metalSky * 1.1)) * (1.0 - coat) + body * gloss * (0.25 * (1.0 - metallic)) + film * (0.05 + 0.95 * s2 * s2 * slant) * kSheen + seen * (coat * mix(0.6, 1.0, kSheen) * (1.0 + 0.5 * night));
}
