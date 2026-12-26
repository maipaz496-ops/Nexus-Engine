// Made by tools/shaders/build_metal.py from shaders/glsl/particle.frag . Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxParticleFragParams
{
    float hasTexture;
    float pad0;
    float pad1;
    float pad2;
};

struct fs_particle_out
{
    float4 outColor [[color(0)]];
};

struct fs_particle_in
{
    float2 vUV [[user(locn0)]];
    float4 vColor [[user(locn1)]];
};

fragment fs_particle_out fs_particle(fs_particle_in in [[stage_in]], constant NxParticleFragParams& F [[buffer(0)]], texture2d<float> tex [[texture(0)]], sampler smp [[sampler(0)]])
{
    fs_particle_out out = {};
    float4 t;
    if (F.hasTexture > 0.5)
    {
        t = tex.sample(smp, in.vUV);
    }
    else
    {
        float2 p = (in.vUV - float2(0.5)) * 2.0;
        float d = fast::clamp(1.0 - dot(p, p), 0.0, 1.0);
        t = float4(1.0, 1.0, 1.0, d * d);
    }
    float a = t.w * in.vColor.w;
    out.outColor = float4((t.xyz * in.vColor.xyz) * a, a);
    return out;
}

