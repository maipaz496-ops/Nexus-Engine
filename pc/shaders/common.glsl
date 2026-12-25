#version 460
#extension GL_EXT_ray_query : require
#extension GL_EXT_buffer_reference2 : require
#extension GL_EXT_scalar_block_layout : require
#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_shader_explicit_arithmetic_types_int64 : require
#extension GL_EXT_shader_image_load_formatted : enable
layout(local_size_x = 8, local_size_y = 8) in;
struct Vertex { vec3 p; uint n; uint t; vec2 uv; uint c; };
struct Geo { uint first, count, vertex, material; };
struct Material { vec4 base; vec4 emit; float rough, metal, bump, uvscale; int texA, texB, texE; uint flags; };
struct Light { vec3 p; float area; vec3 e1; float cell; vec3 e2; uint material; vec3 L; float power; };
struct Steam { vec3 p; float r; float h; float k; float s; float w; };
layout(buffer_reference, scalar) readonly buffer Vertices { Vertex v[]; };
layout(buffer_reference, scalar) readonly buffer Indices { uint i[]; };
layout(buffer_reference, scalar) readonly buffer Geos { Geo g[]; };
layout(buffer_reference, scalar) readonly buffer Materials { Material m[]; };
layout(buffer_reference, scalar) readonly buffer Lights { Light l[]; };
layout(buffer_reference, scalar) readonly buffer Grid { vec2 e[]; };            // light number, share of the cell's light
layout(buffer_reference, scalar) readonly buffer Uints { uint u[]; };
layout(buffer_reference, scalar) buffer Expo { float ev; float lum; uint hist[64]; };
layout(buffer_reference, scalar) readonly buffer Frame {
  mat4 view, viewPrev;                        // world to eye (x right, y up, -z ahead), rotation and position
  vec4 eye, eyePrev; vec2 tanHalf, jitter, jitterPrev; uvec2 size; uint n; uint still; float time, dt; uint mode, bounces;   // mode bit 0: path tracing (accumulates while still), bit 1: everything off but direct light ("before")
  vec4 sun; vec4 sunColor; vec4 skyUp, skyLow; float fog, wet, rain, expBias; vec4 gridMin; uvec4 gridN; uint lights, steams; float clampL; uint text;
  Vertices vertices; Indices indices; Geos geos; Materials materials; Lights light; Grid grid; Uints first; Expo expo; Uints glyph; Uints words; Steam steam[16]; };
layout(push_constant, scalar) uniform Push { Frame f; int a, b, c, d; } pc;
#define F pc.f
layout(set = 0, binding = 0) uniform accelerationStructureEXT tlas;
layout(set = 0, binding = 1, rgba16f) uniform image2D im[40];
layout(set = 0, binding = 2, rgba8) uniform writeonly image2D outIm;
layout(set = 0, binding = 3) uniform sampler2D tex[];
// pictures of a frame; the ones marked 2 keep last frame's next to it
const int N_ = 0, D_ = 2, ALB = 4, EMI = 5, DIF = 6, SPE = 7, DH = 8, SH = 10, MO = 12, P0 = 14, P1 = 15, P2 = 16, P3 = 17, VOL = 18, VH = 19, HDR = 21, TA = 22, BL = 24, GL = 30, RA = 34, RB = 36, PN = 31, PH = 38, ACC = 32, VT = 33;
int cur(int k) { return k + int(F.n & 1u); }
int old(int k) { return k + 1 - int(F.n & 1u); }
const float PI = 3.14159265;
uint rs; void seed(uvec2 p, uint k) { rs = p.x * 1973u + p.y * 9277u + F.n * 26699u + k * 7919u; rs = (rs ^ 61u) ^ (rs >> 16); rs *= 9u; rs ^= rs >> 4; rs *= 0x27d4eb2du; rs ^= rs >> 15; }
float rnd() { rs = rs * 747796405u + 2891336453u; uint w = ((rs >> ((rs >> 28u) + 4u)) ^ rs) * 277803737u; return float((w >> 22u) ^ w) * 2.3283064e-10; }
vec2 rnd2() { return vec2(rnd(), rnd()); }
float lum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
vec3 oct(uint u) { vec2 e = unpackSnorm2x16(u); vec3 n = vec3(e, 1. - abs(e.x) - abs(e.y)); float t = max(-n.z, 0.); n.xy += mix(vec2(t), vec2(-t), greaterThanEqual(n.xy, vec2(0))); return normalize(n); }
void frame3(vec3 n, out vec3 t, out vec3 b) { float s = n.z >= 0. ? 1. : -1., a = -1. / (s + n.z), k = n.x * n.y * a; t = vec3(1. + s * n.x * n.x * a, s * k, -s * n.x); b = vec3(k, s + n.y * n.y * a, -n.y); }
float h13(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float h12(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise2(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(h12(i), h12(i + vec2(1, 0)), f.x), mix(h12(i + vec2(0, 1)), h12(i + vec2(1, 1)), f.x), f.y); }
float noise3(vec3 p) { vec3 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); vec2 e = vec2(0, 1); return mix(mix(mix(h13(i), h13(i + e.yxx), f.x), mix(h13(i + e.xyx), h13(i + e.yyx), f.x), f.y), mix(mix(h13(i + e.xxy), h13(i + e.yxy), f.x), mix(h13(i + e.xyy), h13(i + e.yyy), f.x), f.y), f.z); }
vec3 ray(vec2 px) { vec2 q = (px / vec2(F.size) * 2. - 1.) * F.tanHalf; return normalize(transpose(mat3(F.view)) * vec3(q.x, -q.y, -1.)); }      // through a point of the picture
vec3 project(mat4 V, vec3 p) { vec3 e = (V * vec4(p, 1.)).xyz; float z = max(1e-4, -e.z); return vec3((vec2(e.x, -e.y) / (z * F.tanHalf) * .5 + .5) * vec2(F.size), -e.z); }
vec3 sky(vec3 d) {
  float u = clamp(d.y, -.1, 1.); vec3 c = mix(F.skyLow.rgb, F.skyUp.rgb, pow(max(u, 0.), .45)); float cl = noise3(vec3(d.xz / max(.12, d.y + .15) * 1.6 + F.time * .01, 3.)) * .6 + noise3(vec3(d.xz / max(.12, d.y + .15) * 4.1, 7.)) * .4; c *= mix(.75, 1.35, cl); return c; }
