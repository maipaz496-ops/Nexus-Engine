// Made by tools/shaders/build_hlsl.py from shaders/glsl/particle.vert . Do not edit.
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

static const float2 _83[6] = { (-1.0f).xx, float2(1.0f, -1.0f), float2(-1.0f, 1.0f), float2(-1.0f, 1.0f), float2(1.0f, -1.0f), 1.0f.xx };

ByteAddressBuffer _44 : register(t0, space0);
cbuffer NxParticleParams : register(b1, space0)
{
    row_major float4x4 P_viewProj : packoffset(c0);
    float4 P_right : packoffset(c4);
    float4 P_up : packoffset(c5);
    float4 P_sheet : packoffset(c6);
};


static float4 gl_Position;
static int gl_VertexIndex;
static int gl_InstanceIndex;
cbuffer SPIRV_Cross_VertexInfo : register(b15, space9)
{
    int SPIRV_Cross_BaseVertex;
    int SPIRV_Cross_BaseInstance;
};

static float2 vUV;
static float4 vColor;

struct SPIRV_Cross_Input
{
    uint gl_VertexIndex : SV_VertexID;
    uint gl_InstanceIndex : SV_InstanceID;
};

struct SPIRV_Cross_Output
{
    float2 vUV : TEXCOORD0;
    float4 vColor : TEXCOORD1;
    float4 gl_Position : SV_Position;
};

float fmodf(float x, float y)
{
    return x - (y * trunc(x / y));
}

void vert_main()
{
    uint vid = uint(gl_VertexIndex);
    uint iid = uint(gl_InstanceIndex);
    ParticleInstance _49;
    _49.pos = asfloat(_44.Load3(iid * 48 + 0));
    _49.size = asfloat(_44.Load(iid * 48 + 12));
    _49.color = asfloat(_44.Load4(iid * 48 + 16));
    _49.rotation = asfloat(_44.Load(iid * 48 + 32));
    _49.frame = asfloat(_44.Load(iid * 48 + 36));
    _49.pad0 = asfloat(_44.Load(iid * 48 + 40));
    _49.pad1 = asfloat(_44.Load(iid * 48 + 44));
    ParticleInstance I;
    I.pos = _49.pos;
    I.size = _49.size;
    I.color = _49.color;
    I.rotation = _49.rotation;
    I.frame = _49.frame;
    I.pad0 = _49.pad0;
    I.pad1 = _49.pad1;
    float2 c = _83[vid];
    if (I.pad0 > 0.0f)
    {
        float3 a = normalize(float3(I.rotation, -1.0f, I.pad1));
        float3 b = normalize(cross(a, cross(P_right.xyz, P_up.xyz)) + 9.9999997473787516355514526367188e-06f.xxx);
        gl_Position = mul(float4((I.pos + (b * ((c.x * 0.5f) * I.size))) + (a * ((c.y * 0.5f) * I.pad0)), 1.0f), P_viewProj);
        vUV = (float2(I.frame, 0.0f) + float2((c.x * 0.5f) + 0.5f, (c.y * 0.5f) + 0.5f)) * float2(P_sheet.z, P_sheet.w);
        vColor = I.color;
        return;
    }
    float s = sin(I.rotation);
    float co = cos(I.rotation);
    float2 r = float2((c.x * co) - (c.y * s), (c.x * s) + (c.y * co)) * (0.5f * I.size);
    float3 world = (I.pos + (P_right.xyz * r.x)) + (P_up.xyz * r.y);
    gl_Position = mul(float4(world, 1.0f), P_viewProj);
    float2 uv = (c * 0.5f) + 0.5f.xx;
    uv.y = 1.0f - uv.y;
    float cols = P_sheet.x;
    float fr = floor(I.frame);
    float param = fr;
    float param_1 = cols;
    float cx = fmodf(param, param_1);
    float cy = floor(fr / cols);
    vUV = (float2(cx, cy) + uv) * float2(P_sheet.z, P_sheet.w);
    vColor = I.color;
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_VertexIndex = int(stage_input.gl_VertexIndex) + SPIRV_Cross_BaseVertex;
    gl_InstanceIndex = int(stage_input.gl_InstanceIndex) + SPIRV_Cross_BaseInstance;
    vert_main();
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vUV = vUV;
    stage_output.vColor = vColor;
    return stage_output;
}
