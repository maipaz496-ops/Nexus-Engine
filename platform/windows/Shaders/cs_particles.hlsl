// Made by tools/shaders/build_hlsl.py from shaders/glsl/particles.comp . Do not edit.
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

struct ParticleInstance
{
    float3 pos;
    float size;
    float4 color;
    float rotation;
    float frame;
    float pad0;
    float pad1;
};

#ifndef SPIRV_CROSS_CONSTANT_ID_0
#define SPIRV_CROSS_CONSTANT_ID_0 1u
#endif
static const uint _1060 = SPIRV_CROSS_CONSTANT_ID_0;
static const uint3 gl_WorkGroupSize = uint3(_1060, 1u, 1u);

static const ParticleInstance _376 = { 0.0f.xxx, 0.0f, 0.0f.xxxx, 0.0f, 0.0f, 0.0f, 0.0f };

cbuffer NxGpuParams : register(b2, space0)
{
    row_major float4x4 P_world : packoffset(c0);
    float4 P_gravity : packoffset(c4);
    float4 P_force : packoffset(c5);
    float4 P_shape : packoffset(c6);
    float4 P_speedLife : packoffset(c7);
    float4 P_sizeCurve : packoffset(c8);
    float4 P_colorStart : packoffset(c9);
    float4 P_colorEnd : packoffset(c10);
    float4 P_misc : packoffset(c11);
    float4 P_sheet : packoffset(c12);
    uint4 P_u : packoffset(c13);
    uint4 P_flags : packoffset(c14);
};

RWByteAddressBuffer _302 : register(u0, space0);
RWByteAddressBuffer _372 : register(u1, space0);

static uint3 gl_GlobalInvocationID;
struct SPIRV_Cross_Input
{
    uint3 gl_GlobalInvocationID : SV_DispatchThreadID;
};

static uint gH;
static int gK;

uint pcg(uint v)
{
    uint s = (v * 747796405u) + 2891336453u;
    uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u;
    return (w >> 22u) ^ w;
}

float u01(uint h)
{
    return float(h >> uint(8)) * 5.9604644775390625e-08f;
}

float rnd()
{
    int _257 = gK;
    int _258 = _257 + 1;
    gK = _258;
    uint param = gH + (uint(_258) * 2654435769u);
    gH = pcg(param);
    uint param_1 = gH;
    return u01(param_1);
}

float lat(int x, int y, int z)
{
    uint param = ((uint(x) * 73856093u) ^ (uint(y) * 19349663u)) ^ (uint(z) * 83492791u);
    uint param_1 = pcg(param);
    return u01(param_1);
}

float vnoise3(float3 p)
{
    float3 fl = floor(p);
    float3 t = p - fl;
    t = (t * t) * (3.0f.xxx - (t * 2.0f));
    int3 i = int3(fl);
    int param = i.x;
    int param_1 = i.y;
    int param_2 = i.z;
    int param_3 = i.x + 1;
    int param_4 = i.y;
    int param_5 = i.z;
    float a = lerp(lat(param, param_1, param_2), lat(param_3, param_4, param_5), t.x);
    int param_6 = i.x;
    int param_7 = i.y + 1;
    int param_8 = i.z;
    int param_9 = i.x + 1;
    int param_10 = i.y + 1;
    int param_11 = i.z;
    float b = lerp(lat(param_6, param_7, param_8), lat(param_9, param_10, param_11), t.x);
    int param_12 = i.x;
    int param_13 = i.y;
    int param_14 = i.z + 1;
    int param_15 = i.x + 1;
    int param_16 = i.y;
    int param_17 = i.z + 1;
    float c = lerp(lat(param_12, param_13, param_14), lat(param_15, param_16, param_17), t.x);
    int param_18 = i.x;
    int param_19 = i.y + 1;
    int param_20 = i.z + 1;
    int param_21 = i.x + 1;
    int param_22 = i.y + 1;
    int param_23 = i.z + 1;
    float d = lerp(lat(param_18, param_19, param_20), lat(param_21, param_22, param_23), t.x);
    return lerp(lerp(a, b, t.y), lerp(c, d, t.y), t.z);
}

float fmodf(float x, float y)
{
    return x - (y * trunc(x / y));
}

void comp_main()
{
    uint gid = gl_GlobalInvocationID.x;
    uint cap = P_u.x;
    if (gid >= cap)
    {
        return;
    }
    GpuParticle _307;
    _307.pos = asfloat(_302.Load3(gid * 48 + 0));
    _307.age = asfloat(_302.Load(gid * 48 + 12));
    _307.vel = asfloat(_302.Load3(gid * 48 + 16));
    _307.life = asfloat(_302.Load(gid * 48 + 28));
    _307.size = asfloat(_302.Load(gid * 48 + 32));
    _307.rot = asfloat(_302.Load(gid * 48 + 36));
    _307.rotv = asfloat(_302.Load(gid * 48 + 40));
    _307.seed = asfloat(_302.Load(gid * 48 + 44));
    GpuParticle s;
    s.pos = _307.pos;
    s.age = _307.age;
    s.vel = _307.vel;
    s.life = _307.life;
    s.size = _307.size;
    s.rot = _307.rot;
    s.rotv = _307.rotv;
    s.seed = _307.seed;
    if ((P_flags.x & 1u) != 0u)
    {
        s.pos = 0.0f.xxx;
        s.age = 0.0f;
        s.vel = 0.0f.xxx;
        s.life = 0.0f;
        s.size = 0.0f;
        s.rot = 0.0f;
        s.rotv = 0.0f;
        s.seed = 0.0f;
        _302.Store3(gid * 48 + 0, asuint(s.pos));
        _302.Store(gid * 48 + 12, asuint(s.age));
        _302.Store3(gid * 48 + 16, asuint(s.vel));
        _302.Store(gid * 48 + 28, asuint(s.life));
        _302.Store(gid * 48 + 32, asuint(s.size));
        _302.Store(gid * 48 + 36, asuint(s.rot));
        _302.Store(gid * 48 + 40, asuint(s.rotv));
        _302.Store(gid * 48 + 44, asuint(s.seed));
        _372.Store3(gid * 48 + 0, asuint(_376.pos));
        _372.Store(gid * 48 + 12, asuint(_376.size));
        _372.Store4(gid * 48 + 16, asuint(_376.color));
        _372.Store(gid * 48 + 32, asuint(_376.rotation));
        _372.Store(gid * 48 + 36, asuint(_376.frame));
        _372.Store(gid * 48 + 40, asuint(_376.pad0));
        _372.Store(gid * 48 + 44, asuint(_376.pad1));
        return;
    }
    float dt = P_gravity.w;
    uint start = P_u.y % cap;
    uint count = P_u.z;
    uint rel = ((gid + cap) - start) % cap;
    if (rel < count)
    {
        uint param = P_u.w;
        uint param_1 = (gid * 2654435761u) ^ pcg(param);
        gH = pcg(param_1);
        gK = 0;
        int shp = int(P_shape.x);
        float sz = P_shape.y;
        float3 p = 0.0f.xxx;
        if (shp == 1)
        {
            float _444 = rnd();
            float z = (_444 * 2.0f) - 1.0f;
            float _449 = rnd();
            float a = _449 * 6.283185482025146484375f;
            float r = sqrt(max(0.0f, 1.0f - (z * z)));
            float _460 = rnd();
            float rr = pow(_460, 0.3333333432674407958984375f);
            p = float3(((r * cos(a)) * sz) * rr, (z * sz) * rr, ((r * sin(a)) * sz) * rr);
        }
        else
        {
            if (shp == 2)
            {
                float _491 = rnd();
                float x = ((_491 * 2.0f) - 1.0f) * sz;
                float _497 = rnd();
                float y = (((_497 * 2.0f) - 1.0f) * sz) * 0.100000001490116119384765625f;
                float _505 = rnd();
                float z_1 = ((_505 * 2.0f) - 1.0f) * sz;
                p = float3(x, y, z_1);
            }
            else
            {
                if ((shp == 3) || (shp == 4))
                {
                    float _523 = rnd();
                    float a_1 = _523 * 6.283185482025146484375f;
                    float _526 = rnd();
                    float rr_1 = sqrt(_526) * sz;
                    p = float3(cos(a_1) * rr_1, 0.0f, sin(a_1) * rr_1);
                }
            }
        }
        float3 d = float3(0.0f, 1.0f, 0.0f);
        float cone = P_shape.z;
        if (shp == 1)
        {
            float l = length(p);
            float3 _554;
            if (l > 9.9999997473787516355514526367188e-06f)
            {
                _554 = p / l.xxx;
            }
            else
            {
                _554 = float3(0.0f, 1.0f, 0.0f);
            }
            d = _554;
        }
        else
        {
            if (cone > 0.0f)
            {
                float _570 = rnd();
                float ang = cone * sqrt(_570);
                float _574 = rnd();
                float az = _574 * 6.283185482025146484375f;
                d = float3(sin(ang) * cos(az), cos(ang), sin(ang) * sin(az));
            }
        }
        float _597 = rnd();
        float speed = P_speedLife.x + ((P_speedLife.y - P_speedLife.x) * _597);
        float _609 = rnd();
        float life = max(0.001000000047497451305389404296875f, P_speedLife.z + ((P_speedLife.w - P_speedLife.z) * _609));
        float3 W = mul(float4(p, 1.0f), P_world).xyz;
        float3 V = mul(float4(d * speed, 0.0f), P_world).xyz;
        float _638 = rnd();
        float adv = min(dt * _638, life * 0.9900000095367431640625f);
        s.pos = W + (V * adv);
        s.vel = V;
        s.age = adv;
        s.life = life;
        float _656 = rnd();
        s.size = 1.0f + (((_656 * 2.0f) - 1.0f) * P_sizeCurve.z);
        float _671 = rnd();
        s.rot = P_misc.y + ((P_misc.z - P_misc.y) * _671);
        float _677 = rnd();
        s.rotv = P_misc.w * ((_677 > 0.5f) ? 1.0f : (-1.0f));
        float _684 = rnd();
        s.seed = _684;
    }
    else
    {
        bool _689 = s.life > 0.0f;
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
                s.life = 0.0f;
            }
            else
            {
                float drag = exp((-P_force.w) * dt);
                float3 a_2 = P_gravity.xyz + P_force.xyz;
                float turb = P_shape.w;
                if (turb > 0.0f)
                {
                    float t = (P_sheet.w * 0.699999988079071044921875f) + (s.seed * 10.0f);
                    float3 q = s.pos * 0.60000002384185791015625f;
                    float3 param_2 = float3(q.x + t, q.y, q.z);
                    a_2.x += (((vnoise3(param_2) - 0.5f) * 2.0f) * turb);
                    float3 param_3 = float3(q.x, (q.y + t) + 17.0f, q.z);
                    a_2.y += (((vnoise3(param_3) - 0.5f) * 2.0f) * turb);
                    float3 param_4 = float3(q.x, q.y, (q.z + t) + 41.0f);
                    a_2.z += (((vnoise3(param_4) - 0.5f) * 2.0f) * turb);
                }
                s.vel = (s.vel + (a_2 * dt)) * drag;
                s.pos += (s.vel * dt);
                s.rot += (s.rotv * dt);
            }
        }
    }
    _302.Store3(gid * 48 + 0, asuint(s.pos));
    _302.Store(gid * 48 + 12, asuint(s.age));
    _302.Store3(gid * 48 + 16, asuint(s.vel));
    _302.Store(gid * 48 + 28, asuint(s.life));
    _302.Store(gid * 48 + 32, asuint(s.size));
    _302.Store(gid * 48 + 36, asuint(s.rot));
    _302.Store(gid * 48 + 40, asuint(s.rotv));
    _302.Store(gid * 48 + 44, asuint(s.seed));
    bool _862 = s.life > 0.0f;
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
    ParticleInstance o;
    if (!alive)
    {
        o.pos = 0.0f.xxx;
        o.size = 0.0f;
        o.color = 0.0f.xxxx;
        o.rotation = 0.0f;
        o.frame = 0.0f;
        o.pad0 = 0.0f;
        o.pad1 = 0.0f;
        _372.Store3(gid * 48 + 0, asuint(o.pos));
        _372.Store(gid * 48 + 12, asuint(o.size));
        _372.Store4(gid * 48 + 16, asuint(o.color));
        _372.Store(gid * 48 + 32, asuint(o.rotation));
        _372.Store(gid * 48 + 36, asuint(o.frame));
        _372.Store(gid * 48 + 40, asuint(o.pad0));
        _372.Store(gid * 48 + 44, asuint(o.pad1));
        return;
    }
    float t_1 = s.age / s.life;
    o.pos = s.pos;
    o.size = (P_sizeCurve.x + ((P_sizeCurve.y - P_sizeCurve.x) * t_1)) * s.size;
    float al = P_colorStart.w + ((P_colorEnd.w - P_colorStart.w) * t_1);
    bool _939 = P_sizeCurve.w > 0.0f;
    bool _946;
    if (_939)
    {
        _946 = t_1 < P_sizeCurve.w;
    }
    else
    {
        _946 = _939;
    }
    if (_946)
    {
        al *= (t_1 / P_sizeCurve.w);
    }
    o.color = float4((P_colorStart.xyz + ((P_colorEnd.xyz - P_colorStart.xyz) * t_1)) * P_misc.x, clamp(al, 0.0f, 1.0f));
    o.rotation = s.rot;
    float cols = P_sheet.x;
    float rows = P_sheet.y;
    float frames = cols * rows;
    float _993;
    if (frames > 1.0f)
    {
        float _999;
        if (P_sheet.z > 0.0f)
        {
            float param_5 = s.age * P_sheet.z;
            float param_6 = frames;
            _999 = floor(fmodf(param_5, param_6));
        }
        else
        {
            _999 = min(frames - 1.0f, floor(t_1 * frames));
        }
        _993 = _999;
    }
    else
    {
        _993 = 0.0f;
    }
    o.frame = _993;
    o.pad0 = 0.0f;
    o.pad1 = 0.0f;
    _372.Store3(gid * 48 + 0, asuint(o.pos));
    _372.Store(gid * 48 + 12, asuint(o.size));
    _372.Store4(gid * 48 + 16, asuint(o.color));
    _372.Store(gid * 48 + 32, asuint(o.rotation));
    _372.Store(gid * 48 + 36, asuint(o.frame));
    _372.Store(gid * 48 + 40, asuint(o.pad0));
    _372.Store(gid * 48 + 44, asuint(o.pad1));
}

[numthreads(SPIRV_CROSS_CONSTANT_ID_0, 1, 1)]
void main(SPIRV_Cross_Input stage_input)
{
    gl_GlobalInvocationID = stage_input.gl_GlobalInvocationID;
    comp_main();
}
