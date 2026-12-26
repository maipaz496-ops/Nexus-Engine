// Made by tools/shaders/build_metal.py from shaders/glsl/ui.frag . Do not edit.
#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct fs_ui_out
{
    float4 outColor [[color(0)]];
};

struct fs_ui_in
{
    float2 vUV [[user(locn0)]];
    float2 vAt [[user(locn1)]];
    float4 vColor [[user(locn2), flat]];
    float4 vShape [[user(locn3), flat]];
    float2 vHalf [[user(locn4), flat]];
};

fragment fs_ui_out fs_ui(fs_ui_in in [[stage_in]], texture2d<float> tAtlas [[texture(0)]], texture2d<float> tPicture [[texture(1)]], sampler smp [[sampler(0)]])
{
    fs_ui_out out = {};
    float ink = tAtlas.sample(smp, in.vUV).x;
    bool _35 = in.vShape.x > 1.5;
    bool _42;
    if (_35)
    {
        _42 = in.vShape.x < 2.5;
    }
    else
    {
        _42 = _35;
    }
    float a;
    if (_42)
    {
        float d = length(in.vAt);
        a = fast::clamp(in.vHalf.x - d, 0.0, 1.0) * fast::clamp(d - in.vShape.y, 0.0, 1.0);
        float t = fract((precise::atan2(in.vAt.x, -in.vAt.y) / 6.283185482025146484375) + 1.0);
        bool _80 = t < in.vShape.z;
        bool _89;
        if (!_80)
        {
            _89 = t > in.vShape.w;
        }
        else
        {
            _89 = _80;
        }
        if (_89)
        {
            a = 0.0;
        }
        if (any(abs(in.vUV - float2(0.5)) > float2(0.5)))
        {
            a = 0.0;
        }
    }
    else
    {
        bool _106 = in.vShape.x > 0.5;
        bool _112;
        if (_106)
        {
            _112 = in.vShape.x < 1.5;
        }
        else
        {
            _112 = _106;
        }
        if (_112)
        {
            a = ink;
        }
        else
        {
            float2 q = (abs(in.vAt) - in.vHalf) + float2(in.vShape.y);
            float d_1 = (length(fast::max(q, float2(0.0))) + fast::min(fast::max(q.x, q.y), 0.0)) - in.vShape.y;
            a = fast::clamp(0.5 - d_1, 0.0, 1.0);
            if (in.vShape.z > 0.0)
            {
                a *= fast::clamp((d_1 + in.vShape.z) + 0.5, 0.0, 1.0);
            }
        }
    }
    float3 c = in.vColor.xyz;
    if (in.vShape.x > 2.5)
    {
        float4 p = tPicture.sample(smp, in.vUV);
        c *= p.xyz;
        a *= p.w;
    }
    a *= in.vColor.w;
    out.outColor = float4(c * a, a);
    return out;
}

