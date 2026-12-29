#version 450
#extension GL_GOOGLE_include_directive : require
precision highp float; precision highp int;
// Post chain for small mobile GPUs: -DNX_TONE = fs_tonemap_lite (tonemap.frag without bloom / gamma / filter terms, fitted sRGB curve),
// otherwise fs_fxaa_lite (5 + 4 taps: edge blend along the contour, contrast adaptive sharpening elsewhere, upscale to the screen).
#define NX_NO_FRAME
#include "nx_types.glsl"
#include "nx_post.glsl"
mediump vec3 toSrgb(mediump vec3 c) { mediump vec3 a = sqrt(c), b = sqrt(a), d = sqrt(b); return saturate(0.662002687 * a + 0.684122060 * b - 0.323583601 * d - 0.0225411470 * c); }
vec3 toLinear(vec3 c) { return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }
#ifdef NX_TONE
layout(std140, set = 1, binding = 0) uniform NxToneMapParams { float exposure, brightness, contrast, saturation; float gamma, vignette, bloomIntensity; uint toneMapper; vec4 whiteBalance; vec4 colorFilter; vec4 texel; uint outputLinear, writeLuma; uvec2 pad; } p;
layout(set = 2, binding = 0) uniform texture2D tHdr;
layout(set = 2, binding = 1) uniform mediump texture2D tBloom;
void main() {
  vec3 x = SAMP(tHdr, vUV).rgb; if (p.bloomIntensity > 0.0) x += SAMP(tBloom, vUV).rgb * p.bloomIntensity;
  if (p.texel.z > 0.0) {      // texel: sun on the screen, strength, width / height. What is bright towards the sun is drawn out away from it; trees and houses in between leave shade
    vec2 way = p.texel.xy - vUV; float far = length(way * vec2(p.texel.w, 1.0)), reach = min(far, 0.75); vec2 st = way * (reach / max(far, 1e-3)) * 0.1; float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    mediump vec3 r = vec3(0.0); mediump float w = 1.0; vec2 q = vUV + st * j; for (int i = 0; i < 10; i++) { r += min(SAMP(tBloom, clamp(q, 0.0, 1.0)).rgb, vec3(3.0)) * w; w *= 0.93; q += st; }
    x += r * (p.texel.z * 0.075) * smoothstep(1.5, 0.1, far) * smoothstep(0.02, 0.30, far); }
  x *= (p.exposure * p.whiteBalance.rgb * p.colorFilter.rgb); x = max(x, vec3(0.0));
  mediump vec3 c = saturate((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)) * p.brightness;
  mediump vec3 e = toSrgb(saturate(c)); e = saturate((e - 0.5) * p.contrast + 0.5); mediump float l = dot(e, vec3(0.2126, 0.7152, 0.0722)); e = saturate(mix(vec3(l), e, p.saturation));
  mediump vec2 v = vUV - 0.5; e *= 1.0 - p.vignette * dot(v, v) * 1.6;
  outColor = vec4(p.outputLinear != 0u ? toLinear(e) : e, dot(e, vec3(0.299, 0.587, 0.114)));
}
#else
layout(std140, set = 1, binding = 0) uniform NxFXAAParams { vec4 texel; float subpix, edgeThreshold, edgeThresholdMin, sharp; } p;
layout(set = 2, binding = 0) uniform mediump texture2D tTex;
// drops on the lens while it rains (p.subpix = how much, p.edgeThreshold = time, p.edgeThresholdMin = width / height): round beads that show the picture behind them upside down, some run down and leave smaller ones
float lh(vec2 q) { vec3 a = fract(vec3(q.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
vec3 lens(vec2 uv, float tm, float amount) {   // xy = offset, z = coverage
  vec3 o = vec3(0.0); vec2 q = uv * vec2(p.edgeThresholdMin, 1.0);
  { vec2 g = q * vec2(7.0, 2.6); float col = floor(g.x), hc = lh(vec2(col, 3.0)); g.y -= tm * (0.05 + 0.10 * hc) + hc * 7.0; vec2 i = floor(g), v = g - i; float h = lh(i + 11.0); if (h < 0.16 * amount) { float w = fract(tm * 0.11 + h * 9.0), y = 0.5 + 0.34 * sin(w * 6.283 + sin(w * 6.283) * 0.7), x = 0.5 + (hc - 0.5) * 0.4 + 0.06 * sin(v.y * 11.0 + h * 40.0); vec2 e = (v - vec2(x, y)) / vec2(7.0, 2.6); float r = 0.014 + 0.012 * fract(h * 57.0), k = 1.0 - length(e) / r; if (k > 0.0) o = vec3(-e * 1.7, smoothstep(0.0, 0.25, k)); } }
  if (o.z <= 0.0) { vec2 g = q * 15.0, i = floor(g), v = g - i; float h = lh(i), s = tm * 0.10 + h * 13.0, n = floor(s), a = s - n; float h2 = lh(i + n * 1.7 + 5.0); if (h2 < 0.10 * amount) { vec2 e = (v - 0.3 - 0.4 * vec2(lh(i + n), lh(i - n + 9.0))) / 15.0; float r = (0.003 + 0.007 * fract(h2 * 91.0)) * smoothstep(0.0, 0.06, a) * (1.0 - smoothstep(0.7, 1.0, a)), k = 1.0 - length(e) / max(r, 1e-4); if (k > 0.0) o = vec3(-e * 1.9, smoothstep(0.0, 0.3, k)); } }
  o.x /= p.edgeThresholdMin; return o; }
void main() {
  if (p.subpix > 0.0) { vec3 d = lens(vUV, p.edgeThreshold, p.subpix); if (d.z > 0.02) { mediump vec3 a = SAMP(tTex, clamp(vUV + d.xy * 2.0, 0.002, 0.998)).rgb, b = SAMP(tTex, vUV).rgb; mediump float rim = 1.0 - d.z; outColor = vec4(toLinear(saturate(mix(b, a * (1.04 - 0.30 * rim) + 0.02 * d.z, d.z))), 1.0); return; } }
  vec2 t = p.texel.xy; mediump vec4 M = SAMP(tTex, vUV), N = SAMP(tTex, vUV + vec2(0, -t.y)), S = SAMP(tTex, vUV + vec2(0, t.y)), E = SAMP(tTex, vUV + vec2(t.x, 0)), W = SAMP(tTex, vUV + vec2(-t.x, 0));
  mediump float hi = max(M.a, max(max(N.a, S.a), max(E.a, W.a))), lo = min(M.a, min(min(N.a, S.a), min(E.a, W.a)));
  mediump vec3 c = M.rgb;
  if (hi - lo > max(0.09, hi * 0.20)) {                    // edge: average along its direction
    mediump vec2 g = vec2(S.a - N.a, W.a - E.a); mediump float m = max(abs(g.x), abs(g.y));
    if (m > 0.02) { vec2 d = g / m * t; mediump vec4 a = SAMP(tTex, vUV + d * 0.33), b = SAMP(tTex, vUV - d * 0.33), e = SAMP(tTex, vUV + d), h = SAMP(tTex, vUV - d);
      mediump vec4 near = (a + b) * 0.5, wide = near * 0.5 + (e + h) * 0.25; c = (wide.a < lo || wide.a > hi) ? near.rgb : wide.rgb; }
  } else {                                                 // contrast adaptive sharpening
    mediump vec3 mn = min(M.rgb, min(min(N.rgb, S.rgb), min(E.rgb, W.rgb))), mx = max(M.rgb, max(max(N.rgb, S.rgb), max(E.rgb, W.rgb)));
    mediump vec3 k = sqrt(saturate(min(mn, 1.0 - mx) / max(mx, vec3(0.004)))) * (-0.16 * p.sharp);
    c = clamp((c + (N.rgb + S.rgb + E.rgb + W.rgb) * k) / (1.0 + 4.0 * k), mn, mx); }      // never past its neighbours: no white rims round things, no dots in hair and leaves, no lines on a face
  outColor = vec4(toLinear(c), 1.0);
}
#endif
