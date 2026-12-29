// Made by tools/shaders/build_metal.py from shaders/glsl/studio.frag . Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxClip
{
    float4 clip;
};

struct fs_studio_out
{
    float4 outColor [[color(0)]];
};

struct fs_studio_in
{
    float2 vUV [[user(locn0)]];
    float4 vColor [[user(locn1)]];
};

fragment fs_studio_out fs_studio(fs_studio_in in [[stage_in]], constant NxClip& P [[buffer(0)]], texture2d<float> tTex [[texture(0)]], sampler smp [[sampler(0)]], float4 gl_FragCoord [[position]])
{
    fs_studio_out out = {};
    bool _24 = gl_FragCoord.x < P.clip.x;
    bool _34;
    if (!_24)
    {
        _34 = gl_FragCoord.y < P.clip.y;
    }
    else
    {
        _34 = _24;
    }
    bool _44;
    if (!_34)
    {
        _44 = gl_FragCoord.x > P.clip.z;
    }
    else
    {
        _44 = _34;
    }
    bool _54;
    if (!_44)
    {
        _54 = gl_FragCoord.y > P.clip.w;
    }
    else
    {
        _54 = _44;
    }
    if (_54)
    {
        discard_fragment();
    }
    float4 t = tTex.sample(smp, in.vUV, level(0.0));
    float4 _77 = t;
    float4 _82 = t;
    float4 _95 = t;
    float3 _98 = mix(_77.xyz / float3(12.9200000762939453125), pow((_82.xyz + float3(0.054999999701976776123046875)) / float3(1.05499994754791259765625), float3(2.400000095367431640625)), step(float3(0.040449999272823333740234375), _95.xyz));
    t.x = _98.x;
    t.y = _98.y;
    t.z = _98.z;
    float4 c = in.vColor * t;
    out.outColor = float4(c.xyz * c.w, c.w);
    return out;
}

