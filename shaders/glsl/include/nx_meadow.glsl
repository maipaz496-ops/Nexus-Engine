// Body of main() for the open world drawn as a painting (scene_lite.frag, -DNX_MEADOW): one material for ground, grass, leaves and houses, so that a blade has the colour of the earth it grows from.
//   base slot (uv set 1) = colour of the whole world; metal slot = a row of 64 paints; emissive slot = four grains
//   uv: ground  x metres to the edge of the road, y = -1 - metres over the water / 8 | blade  y 0 root .. 1 tip, x its own shade | leaves  y 2..3 light in the crown, x paint | solid things  y 4..5 light, x paint
{
  mediump vec3 G = normalize(vNormal); float mode = vUV.y; vec2 q = vWorldPos.xz + f.worldOrigin.xz; mediump vec3 c = base.rgb, sum = vec3(0.0); mediump float trans = 0.0, wrap = 0.10, hard = 0.30;
  if (mode < 1.5) {
    mediump vec4 g1 = TEX(tEmissive, q * 0.021), g2 = TEX(tEmissive, q * 0.0047 + 0.3); mediump float p = TEX(tEmissive, q * 0.13).r, near = smoothstep(90.0, 20.0, dist);
    c *= 0.66 + 0.68 * smoothstep(0.38, 0.64, g2.r); c = mix(c, c * vec3(1.45, 1.12, 0.62), 0.42 * smoothstep(0.42, 0.72, g2.g)); c = mix(c, c * vec3(0.62, 0.90, 0.88), 0.45 * smoothstep(0.40, 0.75, g1.b)); c *= 1.0 + 0.22 * (smoothstep(0.40, 0.60, p) - 0.5) * near;
    if (mode < 0.0) {
      float up = (-mode - 1.0) * 8.0, e = vUV.x; mediump float steep = smoothstep(0.80, 0.64, G.y + (g1.r - 0.5) * 0.22), band = TEX(tEmissive, vec2(dot(q, vec2(0.011)), vWorldPos.y * 0.075)).r;
      mediump vec3 rock = mix(vec3(0.185, 0.165, 0.165), vec3(0.385, 0.340, 0.300), smoothstep(0.38, 0.62, band + 0.25 * (p - 0.5))); c = mix(c, rock, steep);
      mediump float shore = smoothstep(1.9, 0.7, up + 1.6 * (g1.g - 0.5)) * (1.0 - steep); c = mix(c, vec3(0.640, 0.535, 0.350) * (0.90 + 0.20 * p), shore); c *= 1.0 - 0.35 * smoothstep(0.35, 0.05, up);
      mediump float k = smoothstep(0.7, -0.4, e + (p - 0.5) * 2.2 + (g1.r - 0.5)); c = mix(c, vec3(0.520, 0.375, 0.225) * (0.82 + 0.36 * TEX(tEmissive, q * 0.31).r), k); c *= 1.0 - 0.10 * smoothstep(1.4, 0.2, abs(e - 0.4));
    } else { c *= mix(0.70, 1.22, mode) * (0.84 + 0.32 * vUV.x); c = mix(c, c * vec3(1.20, 1.08, 0.70), 0.55 * mode); trans = 0.55 * mode; wrap = 0.25; G = normalize(mix(G, vec3(0.0, 1.0, 0.0), 0.3)); }
  } else { mediump vec3 paint = textureLod(sampler2D(tMetal, smp), vec2(vUV.x, 0.5), 0.0).rgb; mediump float l = fract(mode); if (mode < 3.5) { c = paint * mix(vec3(0.42, 0.50, 0.62), vec3(1.22, 1.14, 0.92), l); trans = 0.35 * l; wrap = 0.22; hard = 0.22; } else { c = paint * (0.35 + 0.65 * l); hard = 0.12; wrap = 0.04; } }
  mediump vec3 cool = c * vec3(0.62, 0.74, 1.05);
  for (uint i = 0u; i < min(f.counts.x, 2u); i++) {
    mediump vec3 L = -lights[i].directionType.xyz, lc = lights[i].color.rgb * (1.0 / kPI); mediump float NoL = dot(G, L), place = sunShadow(i, normalize(vNormal)), t = smoothstep(-wrap, hard, NoL) * place;
    sum += lc * mix(cool * 0.13, c * 0.50, t); if (trans > 0.0) { mediump float b = saturate(-dot(V, L)); b *= b; sum += lc * c * vec3(1.15, 1.10, 0.45) * (trans * b * 0.55 * place); } }
  uint n = inst[vInstance].meta.z & 255u;
  for (uint k = 0u; k < n; k++) { uint li = (inst[vInstance].lights[k >> 2] >> ((k & 3u) * 8u)) & 255u; vec3 d = lights[li].positionRange.xyz - vWorldPos; float d2 = dot(d, d), rg = lights[li].positionRange.w; if (d2 >= rg * rg) continue; float x = d2 / (rg * rg), w2 = 1.0 - x * x; sum += lights[li].color.rgb * c * (w2 * w2 / (d2 + 1.0) * (1.0 / kPI) * saturate(dot(G, d) * inversesqrt(d2) * 0.6 + 0.4)); }
  col = sum + mix(f.groundColor.rgb, f.skyHorizon.rgb, 0.55 + 0.35 * G.y) * (f.skyZenith.w * 0.66) * mix(c, cool, 0.35);
}
