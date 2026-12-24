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
  x *= (p.exposure * p.whiteBalance.rgb * p.colorFilter.rgb); x = max(x, vec3(0.0));
  mediump vec3 c = saturate((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)) * p.brightness;
  mediump vec3 e = toSrgb(saturate(c)); e = saturate((e - 0.5) * p.contrast + 0.5); mediump float l = dot(e, vec3(0.2126, 0.7152, 0.0722)); e = saturate(mix(vec3(l), e, p.saturation));
  mediump vec2 v = vUV - 0.5; e *= 1.0 - p.vignette * dot(v, v) * 1.6;
  outColor = vec4(p.outputLinear != 0u ? toLinear(e) : e, dot(e, vec3(0.299, 0.587, 0.114)));
}
#else
layout(std140, set = 1, binding = 0) uniform NxFXAAParams { vec4 texel; float subpix, edgeThreshold, edgeThresholdMin, sharp; } p;
layout(set = 2, binding = 0) uniform mediump texture2D tTex;
void main() {
  vec2 t = p.texel.xy; mediump vec4 M = SAMP(tTex, vUV), N = SAMP(tTex, vUV + vec2(0, -t.y)), S = SAMP(tTex, vUV + vec2(0, t.y)), E = SAMP(tTex, vUV + vec2(t.x, 0)), W = SAMP(tTex, vUV + vec2(-t.x, 0));
  mediump float hi = max(M.a, max(max(N.a, S.a), max(E.a, W.a))), lo = min(M.a, min(min(N.a, S.a), min(E.a, W.a)));
  mediump vec3 c = M.rgb;
  if (hi - lo > max(0.09, hi * 0.20)) {                    // edge: average along its direction
    mediump vec2 g = vec2(S.a - N.a, W.a - E.a); mediump float m = max(abs(g.x), abs(g.y));
    if (m > 0.02) { vec2 d = g / m * t; mediump vec4 a = SAMP(tTex, vUV + d * 0.33), b = SAMP(tTex, vUV - d * 0.33), e = SAMP(tTex, vUV + d), h = SAMP(tTex, vUV - d);
      mediump vec4 near = (a + b) * 0.5, wide = near * 0.5 + (e + h) * 0.25; c = (wide.a < lo || wide.a > hi) ? near.rgb : wide.rgb; }
  } else {                                                 // contrast adaptive sharpening
    mediump vec3 mn = min(M.rgb, min(min(N.rgb, S.rgb), min(E.rgb, W.rgb))), mx = max(M.rgb, max(max(N.rgb, S.rgb), max(E.rgb, W.rgb)));
    mediump vec3 k = sqrt(saturate(min(mn, 1.0 - mx) / max(mx, vec3(0.004)))) * (-0.2 * p.sharp); c = saturate((c + (N.rgb + S.rgb + E.rgb + W.rgb) * k) / (1.0 + 4.0 * k)); }
  outColor = vec4(toLinear(c), 1.0);
}
#endif
