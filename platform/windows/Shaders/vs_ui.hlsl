// Made by tools/shaders/build_hlsl.py from shaders/glsl/ui.vert . Do not edit.
struct UiQuad
{
    float4 rect;
    float4 uv;
    float4 color;
    float4 shape;
};

static const float2 _49[6] = { 0.0f.xx, float2(1.0f, 0.0f), float2(0.0f, 1.0f), float2(0.0f, 1.0f), float2(1.0f, 0.0f), 1.0f.xx };

ByteAddressBuffer _15 : register(t0, space0);
cbuffer NxScreen : register(b1, space0)
{
    float4 P_size : packoffset(c0);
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
static float2 vHalf;
static float2 vAt;
static float4 vColor;
static float4 vShape;

struct SPIRV_Cross_Input
{
    uint gl_VertexIndex : SV_VertexID;
    uint gl_InstanceIndex : SV_InstanceID;
};

struct SPIRV_Cross_Output
{
    float2 vUV : TEXCOORD0;
    float2 vAt : TEXCOORD1;
    nointerpolation float4 vColor : TEXCOORD2;
    nointerpolation float4 vShape : TEXCOORD3;
    nointerpolation float2 vHalf : TEXCOORD4;
    float4 gl_Position : SV_Position;
};

void vert_main()
{
    UiQuad _25;
    _25.rect = asfloat(_15.Load4(uint(gl_InstanceIndex) * 64 + 0));
    _25.uv = asfloat(_15.Load4(uint(gl_InstanceIndex) * 64 + 16));
    _25.color = asfloat(_15.Load4(uint(gl_InstanceIndex) * 64 + 32));
    _25.shape = asfloat(_15.Load4(uint(gl_InstanceIndex) * 64 + 48));
    UiQuad q;
    q.rect = _25.rect;
    q.uv = _25.uv;
    q.color = _25.color;
    q.shape = _25.shape;
    float2 c = _49[uint(gl_VertexIndex)];
    float2 p = q.rect.xy + (c * q.rect.zw);
    vUV = lerp(q.uv.xy, q.uv.zw, c);
    vHalf = q.rect.zw * 0.5f;
    vAt = (c - 0.5f.xx) * q.rect.zw;
    vColor = q.color;
    vShape = q.shape;
    gl_Position = float4(((p.x / P_size.x) * 2.0f) - 1.0f, 1.0f - ((p.y / P_size.y) * 2.0f), 0.0f, 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_VertexIndex = int(stage_input.gl_VertexIndex) + SPIRV_Cross_BaseVertex;
    gl_InstanceIndex = int(stage_input.gl_InstanceIndex) + SPIRV_Cross_BaseInstance;
    vert_main();
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vUV = vUV;
    stage_output.vHalf = vHalf;
    stage_output.vAt = vAt;
    stage_output.vColor = vColor;
    stage_output.vShape = vShape;
    return stage_output;
}
