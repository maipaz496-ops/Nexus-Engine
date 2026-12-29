// Made by tools/shaders/build_hlsl.py from shaders/glsl/depth_masked.frag NX_SHADOW. Do not edit.
struct MaterialParams
{
    float4 baseColor;
    float4 emissive;
    float4 mrsn;
    float4 aoClip;
    float4 uvTransform;
    uint4 flags;
};

struct InstanceGPU
{
    row_major float4x4 model;
    row_major float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

ByteAddressBuffer _17 : register(t3, space1);
ByteAddressBuffer _25 : register(t2, space1);
Texture2D<float4> tBase : register(t0, space2);
SamplerState smp : register(s0, space3);

static uint vInstance;
static float2 vUV;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
    nointerpolation uint vInstance : TEXCOORD1;
};

void frag_main()
{
    MaterialParams _36;
    _36.baseColor = asfloat(_17.Load4(_25.Load(vInstance * 160 + 128) * 96 + 0));
    _36.emissive = asfloat(_17.Load4(_25.Load(vInstance * 160 + 128) * 96 + 16));
    _36.mrsn = asfloat(_17.Load4(_25.Load(vInstance * 160 + 128) * 96 + 32));
    _36.aoClip = asfloat(_17.Load4(_25.Load(vInstance * 160 + 128) * 96 + 48));
    _36.uvTransform = asfloat(_17.Load4(_25.Load(vInstance * 160 + 128) * 96 + 64));
    _36.flags = _17.Load4(_25.Load(vInstance * 160 + 128) * 96 + 80);
    MaterialParams m;
    m.baseColor = _36.baseColor;
    m.emissive = _36.emissive;
    m.mrsn = _36.mrsn;
    m.aoClip = _36.aoClip;
    m.uvTransform = _36.uvTransform;
    m.flags = _36.flags;
    float a = tBase.Sample(smp, (vUV * m.uvTransform.xy) + m.uvTransform.zw).w * m.baseColor.w;
    float _100_tmp = tBase.CalculateLevelOfDetail(smp, (vUV * m.uvTransform.xy) + m.uvTransform.zw);
    float2 _100 = _100_tmp.xx;
    a *= (1.0f + (0.449999988079071044921875f * max(0.0f, _100.x)));
    if (a < m.aoClip.y)
    {
        discard;
    }
}

void main(SPIRV_Cross_Input stage_input)
{
    vInstance = stage_input.vInstance;
    vUV = stage_input.vUV;
    frag_main();
}
