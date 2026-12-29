// Made by tools/shaders/build_metal.py from shaders/glsl/scene.vert NX_MAIN. Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct FrameUniforms
{
    float4x4 viewProj;
    float4x4 view;
    float4x4 proj;
    float4x4 invViewProj;
    float4x4 prevViewProj;
    float4x4 invProj;
    float4 cameraPos;
    float4 cameraParams;
    float4 sunDir;
    float4 sunColor;
    float4 skyZenith;
    float4 skyHorizon;
    float4 groundColor;
    float4 fogColor;
    float4 fogParams;
    uint4 counts;
    float4 cascadeSplits;
    float4 shadowParams;
    float4 aoParams;
    float4 renderParams;
    float4 cloudParams;
    float4 moonDir;
    float4 windParams;
    float4 waterParams;
    float4 waterRipples[8];
    float4 waterCaustics;
    float4 worldOrigin;
    float4 walkers[4];
};

struct NxFrameBlock
{
    FrameUniforms f;
};

struct InstanceGPU
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct InstanceGPU_1
{
    float4x4 model;
    float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

struct NxInstances
{
    InstanceGPU_1 inst[1];
};

struct vs_main_out
{
    float3 vWorldPos [[user(locn0)]];
    float3 vNormal [[user(locn1)]];
    float4 vTangent [[user(locn2)]];
    float2 vUV [[user(locn3)]];
    float2 vUV1 [[user(locn4)]];
    float vViewDepth [[user(locn5)]];
    uint vInstance [[user(locn6)]];
    float4 gl_Position [[position]];
};

struct vs_main_in
{
    float3 inPos [[attribute(0)]];
    float3 inNormal [[attribute(1)]];
    float2 inUV [[attribute(2)]];
    float4 inTangent [[attribute(3)]];
    float2 inUV1 [[attribute(4)]];
};

static inline __attribute__((always_inline))
float3 nxWindOffset(thread const float3& localPos, thread const float4x4& model, thread const uint& metaW, constant NxFrameBlock& v_37)
{
    bool _25 = (metaW & 2u) == 0u;
    bool _46;
    if (!_25)
    {
        _46 = v_37.f.windParams.z <= 0.0;
    }
    else
    {
        _46 = _25;
    }
    if (_46)
    {
        return float3(0.0);
    }
    float amount = float((metaW >> uint(16)) & 255u) * 0.015625;
    float h = fast::max(localPos.y, 0.0) * length(model[1].xyz);
    float3 root = model[3].xyz;
    float t = v_37.f.cameraParams.y * v_37.f.windParams.w;
    float gust = (sin((t * 1.7000000476837158203125) + dot(root.xz, float2(0.3499999940395355224609375, 0.20999999344348907470703125))) * 0.60000002384185791015625) + (sin(((t * 3.099999904632568359375) + (root.x * 0.89999997615814208984375)) + (root.z * 0.699999988079071044921875)) * 0.4000000059604644775390625);
    float bend = ((fast::min((h * h) * 0.01200000010430812835693359375, 0.25 * h) * v_37.f.windParams.z) * amount) * (0.60000002384185791015625 + (0.4000000059604644775390625 * gust));
    float flutter = (((sin(((t * 7.0) + (localPos.x * 5.0)) + (localPos.z * 4.0)) * 0.014999999664723873138427734375) * h) * v_37.f.windParams.z) * amount;
    return float3((v_37.f.windParams.x * bend) - (v_37.f.windParams.y * flutter), 0.0, (v_37.f.windParams.y * bend) + (v_37.f.windParams.x * flutter));
}

vertex vs_main_out vs_main(vs_main_in in [[stage_in]], constant NxFrameBlock& v_37 [[buffer(1)]], const device NxInstances& _194 [[buffer(2)]], uint gl_InstanceIndex [[instance_id]])
{
    vs_main_out out = {};
    uint iid = uint(int(gl_InstanceIndex));
    InstanceGPU I;
    I.model = _194.inst[iid].model;
    I.normalMat = _194.inst[iid].normalMat;
    I.meta = _194.inst[iid].meta;
    I.lights = _194.inst[iid].lights;
    float4 lp = float4(in.inPos, 1.0);
    float4 wp = I.model * lp;
    if (in.inTangent.w > 1.5)
    {
        float h = in.inTangent.w - 2.0;
        float t = v_37.f.cameraParams.y * v_37.f.windParams.w;
        float2 d = v_37.f.windParams.xy;
        float2 wq = wp.xz + v_37.f.worldOrigin.xz;
        float s = dot(wq, d);
        float wave = (sin(((s * 0.1599999964237213134765625) - (t * 1.89999997615814208984375)) + (0.800000011920928955078125 * sin(dot(wq, float2(-d.y, d.x)) * 0.10999999940395355224609375))) * 0.5) + 0.5;
        float k = (h * v_37.f.windParams.z) * ((0.100000001490116119384765625 + ((0.4199999868869781494140625 * wave) * wave)) + (0.070000000298023223876953125 * sin(((t * 6.0) + (wp.x * 2.2999999523162841796875)) + (wp.z * 1.7000000476837158203125))));
        float4 _319 = wp;
        float2 _321 = _319.xz + (d * k);
        wp.x = _321.x;
        wp.z = _321.y;
        wp.y -= ((k * k) * 0.5);
        if (h < 1.60000002384185791015625)
        {
            float2 _399;
            for (int i = 0; i < 4; i++)
            {
                float4 a = v_37.f.walkers[i];
                if (a.w <= 0.0)
                {
                    continue;
                }
                float2 e = wp.xz - a.xz;
                float r = length(e);
                float q = 1.0 - smoothstep(0.119999997317790985107421875 * a.w, a.w, r);
                q *= step(abs((wp.y - h) - a.y), 1.2000000476837158203125);
                if (q <= 0.0)
                {
                    continue;
                }
                if (r > 0.00999999977648258209228515625)
                {
                    _399 = e / float2(r);
                }
                else
                {
                    _399 = d;
                }
                float4 _415 = wp;
                float2 _417 = _415.xz + (_399 * ((h * q) * 0.75));
                wp.x = _417.x;
                wp.z = _417.y;
                wp.y -= ((h * q) * 0.62000000476837158203125);
            }
        }
    }
    else
    {
        float3 param = in.inPos;
        float4x4 param_1 = I.model;
        uint param_2 = I.meta.w;
        float4 _443 = wp;
        float3 _445 = _443.xyz + nxWindOffset(param, param_1, param_2, v_37);
        wp.x = _445.x;
        wp.y = _445.y;
        wp.z = _445.z;
    }
    out.gl_Position = v_37.f.viewProj * wp;
    out.vUV = in.inUV;
    out.vInstance = iid;
    float3 sn = in.inNormal;
    float3 st = in.inTangent.xyz;
    out.vWorldPos = wp.xyz;
    out.vNormal = (I.normalMat * float4(sn, 0.0)).xyz;
    out.vTangent = float4((I.model * float4(st, 0.0)).xyz, in.inTangent.w * as_type<float>(I.meta.y));
    out.vUV1 = in.inUV1;
    out.vViewDepth = -(v_37.f.view * wp).z;
    return out;
}

