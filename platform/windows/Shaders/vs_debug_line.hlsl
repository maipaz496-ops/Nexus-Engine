// Made by tools/shaders/build_hlsl.py from shaders/glsl/debug_line.vert . Do not edit.
struct DebugLineGPU
{
    float4 p0;
    float4 p1;
    float4 color;
};

static const uint _206[6] = { 0u, 1u, 2u, 2u, 1u, 3u };

ByteAddressBuffer _27 : register(t0, space0);
cbuffer NxDebugParams : register(b1, space0)
{
    row_major float4x4 P_viewProj : packoffset(c0);
    float4 P_viewport : packoffset(c4);
};


static float4 gl_Position;
static int gl_VertexIndex;
static int gl_InstanceIndex;
cbuffer SPIRV_Cross_VertexInfo : register(b15, space9)
{
    int SPIRV_Cross_BaseVertex;
    int SPIRV_Cross_BaseInstance;
};

static float4 vColor;

struct SPIRV_Cross_Input
{
    uint gl_VertexIndex : SV_VertexID;
    uint gl_InstanceIndex : SV_InstanceID;
};

struct SPIRV_Cross_Output
{
    float4 vColor : TEXCOORD0;
    float4 gl_Position : SV_Position;
};

void vert_main()
{
    uint vid = uint(gl_VertexIndex);
    uint iid = uint(gl_InstanceIndex);
    DebugLineGPU _32;
    _32.p0 = asfloat(_27.Load4(iid * 48 + 0));
    _32.p1 = asfloat(_27.Load4(iid * 48 + 16));
    _32.color = asfloat(_27.Load4(iid * 48 + 32));
    DebugLineGPU L;
    L.p0 = _32.p0;
    L.p1 = _32.p1;
    L.color = _32.color;
    float4 c0 = mul(float4(L.p0.xyz, 1.0f), P_viewProj);
    float4 c1 = mul(float4(L.p1.xyz, 1.0f), P_viewProj);
    bool _77 = c0.w < 9.9999997473787516355514526367188e-05f;
    bool _83;
    if (_77)
    {
        _83 = c1.w < 9.9999997473787516355514526367188e-05f;
    }
    else
    {
        _83 = _77;
    }
    if (_83)
    {
        gl_Position = float4(2.0f, 2.0f, 2.0f, 1.0f);
        vColor = 0.0f.xxxx;
        return;
    }
    if (c0.w < 9.9999997473787516355514526367188e-05f)
    {
        float t = (9.9999997473787516355514526367188e-05f - c0.w) / (c1.w - c0.w);
        c0 = lerp(c0, c1, t.xxxx);
    }
    else
    {
        if (c1.w < 9.9999997473787516355514526367188e-05f)
        {
            float t_1 = (9.9999997473787516355514526367188e-05f - c1.w) / (c0.w - c1.w);
            c1 = lerp(c1, c0, t_1.xxxx);
        }
    }
    float2 s0 = ((c0.xy / c0.w.xx) * P_viewport.xy) * 0.5f;
    float2 s1 = ((c1.xy / c1.w.xx) * P_viewport.xy) * 0.5f;
    float2 d = s1 - s0;
    float len = length(d);
    float2 _179;
    if (len > 9.9999997473787516355514526367188e-06f)
    {
        _179 = d / len.xx;
    }
    else
    {
        _179 = float2(1.0f, 0.0f);
    }
    float2 dir = _179;
    float2 nrm = (float2(-dir.y, dir.x) * max(L.p0.w, 1.0f)) * 0.5f;
    uint k = _206[vid];
    bool isB = (k & 2u) != 0u;
    float side = ((k & 1u) != 0u) ? 1.0f : (-1.0f);
    bool4 _228 = isB.xxxx;
    float4 c = float4(_228.x ? c1.x : c0.x, _228.y ? c1.y : c0.y, _228.z ? c1.z : c0.z, _228.w ? c1.w : c0.w);
    bool2 _235 = isB.xx;
    float2 s = float2(_235.x ? s1.x : s0.x, _235.y ? s1.y : s0.y) + (nrm * side);
    gl_Position = float4((s / (P_viewport.xy * 0.5f)) * c.w, c.z, c.w);
    vColor = float4(L.color.xyz * L.color.w, L.color.w);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_VertexIndex = int(stage_input.gl_VertexIndex) + SPIRV_Cross_BaseVertex;
    gl_InstanceIndex = int(stage_input.gl_InstanceIndex) + SPIRV_Cross_BaseInstance;
    vert_main();
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vColor = vColor;
    return stage_output;
}
