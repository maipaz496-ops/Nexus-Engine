// NEXUS ENGINE - last pass: exposure, micro contrast, ACES filmic curve, grade. One full-screen triangle, 5 reads (6 with bloom).
#include "NXCharacterShared.h"
using namespace metal;
struct TOut { float4 position [[position]]; float2 uv; };
vertex TOut nx_tone_vs(uint id [[vertex_id]]) { const float2 p = float2((id << 1) & 2, id & 2); return { float4(p * float2(2.0, -2.0) + float2(-1.0, 1.0), 0.0, 1.0), p }; }
constexpr sampler kScreen(filter::linear, address::clamp_to_edge);
static float3 aces(float3 x) { return saturate((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)); }      // Narkowicz' fit of ACES filmic: whites bend over instead of clipping
static float3 toSrgb(float3 c) { const float3 a = sqrt(c), b = sqrt(a), d = sqrt(b); return saturate(0.662002687 * a + 0.684122060 * b - 0.323583601 * d - 0.0225411470 * c); }
// `srgbTarget`: true when the drawable is *_srgb and the GPU encodes by itself.
constant bool srgbTarget [[function_constant(0)]];
fragment half4 nx_tone_fs(TOut in [[stage_in]], constant NXToneParams& p [[buffer(0)]], texture2d<float> tHdr [[texture(0)]], texture2d<float> tBloom [[texture(1)]]) {
  float3 x = tHdr.sample(kScreen, in.uv).rgb; const float2 t = p.clarity.yz * 1.5;
  if (p.clarity.x > 0.0) {      // folds of a white dress in the sun differ by a few per cent: open that difference before the curve presses it together
    const float3 k = float3(0.2126, 0.7152, 0.0722); const float l = dot(x, k), around = 0.25 * (dot(tHdr.sample(kScreen, in.uv + float2(t.x, t.y)).rgb, k) + dot(tHdr.sample(kScreen, in.uv + float2(-t.x, t.y)).rgb, k) + dot(tHdr.sample(kScreen, in.uv + float2(t.x, -t.y)).rgb, k) + dot(tHdr.sample(kScreen, in.uv - float2(t.x, t.y)).rgb, k));
    x *= clamp(1.0 + p.clarity.x * (l - around) / (l + around + 0.02), 0.80, 1.20); }
  if (p.filter.w > 0.0) x += tBloom.sample(kScreen, in.uv).rgb * p.filter.w;
  float3 c = toSrgb(aces(max(x, 0.0) * p.filter.rgb * p.grade.x)); c = saturate((c - 0.5) * p.grade.y + 0.5); c = saturate(mix(float3(dot(c, float3(0.2126, 0.7152, 0.0722))), c, float3(p.grade.z))); const float2 v = in.uv - 0.5; c *= 1.0 - p.grade.w * dot(v, v) * 1.6;
  if (srgbTarget) c = c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); return half4(half3(c), 1.0h);
}
