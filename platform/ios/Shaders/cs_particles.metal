// Made by tools/shaders/build_metal.py from shaders/glsl/particles.comp . Do not edit.
#pragma clang diagnostic ignored "-Wmissing-prototypes"

#include <metal_stdlib>
#include <simd/simd.h>

using namespace metal;

struct NxGpuParams
{
    float4x4 world;
    float4 gravity;
    float4 force;
    float4 shape;
    float4 speedLife;
    float4 sizeCurve;
    float4 colorStart;
    float4 colorEnd;
    float4 misc;
    float4 sheet;
    uint4 u;
    uint4 flags;
};

struct GpuParticle
{
    float3 pos;
    float age;
    float3 vel;
    float life;
    float size;
    float rot;
    float rotv;
    float seed;
};

struct GpuParticle_1
{
    packed_float3 pos;
    float age;
    packed_float3 vel;
    float life;
    float size;
    float rot;
    float rotv;
    float seed;
};

struct NxState
{
    GpuParticle_1 st[1];
};

struct ParticleInstance
{
    packed_float3 pos;
    float size;
    float4 color;
    float rotation;
    float frame;
    float pad0;
    float pad1;
};

struct NxOut
{
    ParticleInstance outp[1];
};

struct ParticleInstance_1
{
    float3 pos;
    float size;
    float4 color;
    float rotation;
    float frame;
    float pad0;
    float pad1;
};

constant uint _1060_tmp [[function_constant(0)]];
constant uint _1060 = is_function_constant_defined(_1060_tmp) ? _1060_tmp : 1u;
constant uint3 gl_WorkGroupSize [[maybe_unused]] = uint3(_1060, 1u, 1u);

static inline __attribute__((always_inline))
uint pcg(thread const uint& v)
{
    uint s = (v * 747796405u) + 2891336453u;
    uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u;
    return (w >> 22u) ^ w;
}

static inline __attribute__((always_inline))
float u01(thread const uint& h)
{
    return float(h >> uint(8)) * 5.9604644775390625e-08;
}

static inline __attribute__((always_inline))
float rnd(thread uint& gH, thread int& gK)
{
    int _257 = gK;
    int _258 = _257 + 1;
    gK = _258;
    uint param = gH + (uint(_258) * 2654435769u);
    gH = pcg(param);
    uint param_1 = gH;
    return u01(param_1);
}

static inline __attribute__((always_inline))
float lat(thread const int& x, thread const int& y, thread const int& z)
{
    uint param = ((uint(x) * 73856093u) ^ (uint(y) * 19349663u)) ^ (uint(z) * 83492791u);
    uint param_1 = pcg(param);
    return u01(param_1);
}

static inline __attribute__((always_inline))
float vnoise3(thread const float3& p)
{
    float3 fl = floor(p);
    float3 t = p - fl;
    t = (t * t) * (float3(3.0) - (t * 2.0));
    int3 i = int3(fl);
    int param = i.x;
    int param_1 = i.y;
    int param_2 = i.z;
    int param_3 = i.x + 1;
    int param_4 = i.y;
    int param_5 = i.z;
    float a = mix(lat(param, param_1, param_2), lat(param_3, param_4, param_5), t.x);
    int param_6 = i.x;
    int param_7 = i.y + 1;
    int param_8 = i.z;
    int param_9 = i.x + 1;
    int param_10 = i.y + 1;
    int param_11 = i.z;
    float b = mix(lat(param_6, param_7, param_8), lat(param_9, param_10, param_11), t.x);
    int param_12 = i.x;
    int param_13 = i.y;
    int param_14 = i.z + 1;
    int param_15 = i.x + 1;
    int param_16 = i.y;
    int param_17 = i.z + 1;
    float c = mix(lat(param_12, param_13, param_14), lat(param_15, param_16, param_17), t.x);
    int param_18 = i.x;
    int param_19 = i.y + 1;
    int param_20 = i.z + 1;
    int param_21 = i.x + 1;
    int param_22 = i.y + 1;
    int param_23 = i.z + 1;
    float d = mix(lat(param_18, param_19, param_20), lat(param_21, param_22, param_23), t.x);
    return mix(mix(a, b, t.y), mix(c, d, t.y), t.z);
}

static inline __attribute__((always_inline))
float fmodf(thread const float& x, thread const float& y)
{
    return x - (y * trunc(x / y));
}

kernel void cs_particles(device NxState& _302 [[buffer(0)]], device NxOut& _372 [[buffer(1)]], constant NxGpuParams& P [[buffer(2)]], uint3 gl_GlobalInvocationID [[thread_position_in_grid]])
{
    uint gid = gl_GlobalInvocationID.x;
    uint cap = P.u.x;
    uint gH;
    int gK;
    if (gid >= cap)
    {
        return;
    }
    GpuParticle s;
    s.pos = float3(_302.st[gid].pos);
    s.age = _302.st[gid].age;
    s.vel = float3(_302.st[gid].vel);
    s.life = _302.st[gid].life;
    s.size = _302.st[gid].size;
    s.rot = _302.st[gid].rot;
    s.rotv = _302.st[gid].rotv;
    s.seed = _302.st[gid].seed;
    if ((P.flags.x & 1u) != 0u)
    {
        s.pos = float3(0.0);
        s.age = 0.0;
        s.vel = float3(0.0);
        s.life = 0.0;
        s.size = 0.0;
        s.rot = 0.0;
        s.rotv = 0.0;
        s.seed = 0.0;
        _302.st[gid].pos = s.pos;
        _302.st[gid].age = s.age;
        _302.st[gid].vel = s.vel;
        _302.st[gid].life = s.life;
        _302.st[gid].size = s.size;
        _302.st[gid].rot = s.rot;
        _302.st[gid].rotv = s.rotv;
        _302.st[gid].seed = s.seed;
        _372.outp[gid].pos = (ParticleInstance_1{ float3(0.0), 0.0, float4(0.0), 0.0, 0.0, 0.0, 0.0 }).pos;
        _372.outp[gid].size = (ParticleInstance_1{ float3(0.0), 0.0, float4(0.0), 0.0, 0.0, 0.0, 0.0 }).size;
        _372.outp[gid].color = (ParticleInstance_1{ float3(0.0), 0.0, float4(0.0), 0.0, 0.0, 0.0, 0.0 }).color;
        _372.outp[gid].rotation = (ParticleInstance_1{ float3(0.0), 0.0, float4(0.0), 0.0, 0.0, 0.0, 0.0 }).rotation;
        _372.outp[gid].frame = (ParticleInstance_1{ float3(0.0), 0.0, float4(0.0), 0.0, 0.0, 0.0, 0.0 }).frame;
        _372.outp[gid].pad0 = (ParticleInstance_1{ float3(0.0), 0.0, float4(0.0), 0.0, 0.0, 0.0, 0.0 }).pad0;
        _372.outp[gid].pad1 = (ParticleInstance_1{ float3(0.0), 0.0, float4(0.0), 0.0, 0.0, 0.0, 0.0 }).pad1;
        return;
    }
    float dt = P.gravity.w;
    uint start = P.u.y % cap;
    uint count = P.u.z;
    uint rel = ((gid + cap) - start) % cap;
    if (rel < count)
    {
        uint param = P.u.w;
        uint param_1 = (gid * 2654435761u) ^ pcg(param);
        gH = pcg(param_1);
        gK = 0;
        int shp = int(P.shape.x);
        float sz = P.shape.y;
        float3 p = float3(0.0);
        if (shp == 1)
        {
            float _444 = rnd(gH, gK);
            float z = (_444 * 2.0) - 1.0;
            float _449 = rnd(gH, gK);
            float a = _449 * 6.283185482025146484375;
            float r = sqrt(fast::max(0.0, 1.0 - (z * z)));
            float _460 = rnd(gH, gK);
            float rr = pow(_460, 0.3333333432674407958984375);
            p = float3(((r * cos(a)) * sz) * rr, (z * sz) * rr, ((r * sin(a)) * sz) * rr);
        }
        else
        {
            if (shp == 2)
            {
                float _491 = rnd(gH, gK);
                float x = ((_491 * 2.0) - 1.0) * sz;
                float _497 = rnd(gH, gK);
                float y = (((_497 * 2.0) - 1.0) * sz) * 0.100000001490116119384765625;
                float _505 = rnd(gH, gK);
                float z_1 = ((_505 * 2.0) - 1.0) * sz;
                p = float3(x, y, z_1);
            }
            else
            {
                if ((shp == 3) || (shp == 4))
                {
                    float _523 = rnd(gH, gK);
                    float a_1 = _523 * 6.283185482025146484375;
                    float _526 = rnd(gH, gK);
                    float rr_1 = sqrt(_526) * sz;
                    p = float3(cos(a_1) * rr_1, 0.0, sin(a_1) * rr_1);
                }
            }
        }
        float3 d = float3(0.0, 1.0, 0.0);
        float cone = P.shape.z;
        if (shp == 1)
        {
            float l = length(p);
            float3 _554;
            if (l > 9.9999997473787516355514526367188e-06)
            {
                _554 = p / float3(l);
            }
            else
            {
                _554 = float3(0.0, 1.0, 0.0);
            }
            d = _554;
        }
        else
        {
            if (cone > 0.0)
            {
                float _570 = rnd(gH, gK);
                float ang = cone * sqrt(_570);
                float _574 = rnd(gH, gK);
                float az = _574 * 6.283185482025146484375;
                d = float3(sin(ang) * cos(az), cos(ang), sin(ang) * sin(az));
            }
        }
        float _597 = rnd(gH, gK);
        float speed = P.speedLife.x + ((P.speedLife.y - P.speedLife.x) * _597);
        float _609 = rnd(gH, gK);
        float life = fast::max(0.001000000047497451305389404296875, P.speedLife.z + ((P.speedLife.w - P.speedLife.z) * _609));
        float3 W = (P.world * float4(p, 1.0)).xyz;
        float3 V = (P.world * float4(d * speed, 0.0)).xyz;
        float _638 = rnd(gH, gK);
        float adv = fast::min(dt * _638, life * 0.9900000095367431640625);
        s.pos = W + (V * adv);
        s.vel = V;
        s.age = adv;
        s.life = life;
        float _656 = rnd(gH, gK);
        s.size = 1.0 + (((_656 * 2.0) - 1.0) * P.sizeCurve.z);
        float _671 = rnd(gH, gK);
        s.rot = P.misc.y + ((P.misc.z - P.misc.y) * _671);
        float _677 = rnd(gH, gK);
        s.rotv = P.misc.w * ((_677 > 0.5) ? 1.0 : (-1.0));
        float _684 = rnd(gH, gK);
        s.seed = _684;
    }
    else
    {
        bool _689 = s.life > 0.0;
        bool _697;
        if (_689)
        {
            _697 = s.age < s.life;
        }
        else
        {
            _697 = _689;
        }
        if (_697)
        {
            s.age += dt;
            if (s.age >= s.life)
            {
                s.life = 0.0;
            }
            else
            {
                float drag = exp((-P.force.w) * dt);
                float3 a_2 = P.gravity.xyz + P.force.xyz;
                float turb = P.shape.w;
                if (turb > 0.0)
                {
                    float t = (P.sheet.w * 0.699999988079071044921875) + (s.seed * 10.0);
                    float3 q = s.pos * 0.60000002384185791015625;
                    float3 param_2 = float3(q.x + t, q.y, q.z);
                    a_2.x += (((vnoise3(param_2) - 0.5) * 2.0) * turb);
                    float3 param_3 = float3(q.x, (q.y + t) + 17.0, q.z);
                    a_2.y += (((vnoise3(param_3) - 0.5) * 2.0) * turb);
                    float3 param_4 = float3(q.x, q.y, (q.z + t) + 41.0);
                    a_2.z += (((vnoise3(param_4) - 0.5) * 2.0) * turb);
                }
                s.vel = (s.vel + (a_2 * dt)) * drag;
                s.pos += (s.vel * dt);
                s.rot += (s.rotv * dt);
            }
        }
    }
    _302.st[gid].pos = s.pos;
    _302.st[gid].age = s.age;
    _302.st[gid].vel = s.vel;
    _302.st[gid].life = s.life;
    _302.st[gid].size = s.size;
    _302.st[gid].rot = s.rot;
    _302.st[gid].rotv = s.rotv;
    _302.st[gid].seed = s.seed;
    bool _862 = s.life > 0.0;
    bool _870;
    if (_862)
    {
        _870 = s.age < s.life;
    }
    else
    {
        _870 = _862;
    }
    bool alive = _870;
    ParticleInstance_1 o;
    if (!alive)
    {
        o.pos = float3(0.0);
        o.size = 0.0;
        o.color = float4(0.0);
        o.rotation = 0.0;
        o.frame = 0.0;
        o.pad0 = 0.0;
        o.pad1 = 0.0;
        _372.outp[gid].pos = o.pos;
        _372.outp[gid].size = o.size;
        _372.outp[gid].color = o.color;
        _372.outp[gid].rotation = o.rotation;
        _372.outp[gid].frame = o.frame;
        _372.outp[gid].pad0 = o.pad0;
        _372.outp[gid].pad1 = o.pad1;
        return;
    }
    float t_1 = s.age / s.life;
    o.pos = s.pos;
    o.size = (P.sizeCurve.x + ((P.sizeCurve.y - P.sizeCurve.x) * t_1)) * s.size;
    float al = P.colorStart.w + ((P.colorEnd.w - P.colorStart.w) * t_1);
    bool _939 = P.sizeCurve.w > 0.0;
    bool _946;
    if (_939)
    {
        _946 = t_1 < P.sizeCurve.w;
    }
    else
    {
        _946 = _939;
    }
    if (_946)
    {
        al *= (t_1 / P.sizeCurve.w);
    }
    o.color = float4((P.colorStart.xyz + ((P.colorEnd.xyz - P.colorStart.xyz) * t_1)) * P.misc.x, fast::clamp(al, 0.0, 1.0));
    o.rotation = s.rot;
    float cols = P.sheet.x;
    float rows = P.sheet.y;
    float frames = cols * rows;
    float _993;
    if (frames > 1.0)
    {
        float _999;
        if (P.sheet.z > 0.0)
        {
            float param_5 = s.age * P.sheet.z;
            float param_6 = frames;
            _999 = floor(fmodf(param_5, param_6));
        }
        else
        {
            _999 = fast::min(frames - 1.0, floor(t_1 * frames));
        }
        _993 = _999;
    }
    else
    {
        _993 = 0.0;
    }
    o.frame = _993;
    o.pad0 = 0.0;
    o.pad1 = 0.0;
    _372.outp[gid].pos = o.pos;
    _372.outp[gid].size = o.size;
    _372.outp[gid].color = o.color;
    _372.outp[gid].rotation = o.rotation;
    _372.outp[gid].frame = o.frame;
    _372.outp[gid].pad0 = o.pad0;
    _372.outp[gid].pad1 = o.pad1;
}

