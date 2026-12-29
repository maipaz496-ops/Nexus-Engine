// Made by tools/shaders/build_hlsl.py from shaders/glsl/fullscreen.vert NX_SKY. Do not edit.
static float4 gl_Position;
static int gl_VertexIndex;
cbuffer SPIRV_Cross_VertexInfo : register(b15, space9)
{
    int SPIRV_Cross_BaseVertex;
    int SPIRV_Cross_BaseInstance;
};

static float2 vUV;

struct SPIRV_Cross_Input
{
    uint gl_VertexIndex : SV_VertexID;
};

struct SPIRV_Cross_Output
{
    float2 vUV : TEXCOORD0;
    float4 gl_Position : SV_Position;
};

void vert_main()
{
    uint vid = uint(gl_VertexIndex);
    float2 p = (float2(float((vid << uint(1)) & 2u), float(vid & 2u)) * 2.0f) - 1.0f.xx;
    gl_Position = float4(p, 1.0f, 1.0f);
    vUV = float2((p.x * 0.5f) + 0.5f, 0.5f - (p.y * 0.5f));
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_VertexIndex = int(stage_input.gl_VertexIndex) + SPIRV_Cross_BaseVertex;
    vert_main();
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vUV = vUV;
    return stage_output;
}
