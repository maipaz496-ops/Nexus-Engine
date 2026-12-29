// Made by tools/shaders/build_hlsl.py from shaders/glsl/scene.vert NX_MAIN. Do not edit.
struct FrameUniforms
{
    row_major float4x4 viewProj;
    row_major float4x4 view;
    row_major float4x4 proj;
    row_major float4x4 invViewProj;
    row_major float4x4 prevViewProj;
    row_major float4x4 invProj;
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

struct InstanceGPU
{
    row_major float4x4 model;
    row_major float4x4 normalMat;
    uint4 meta;
    uint4 lights;
};

cbuffer NxFrameBlock : register(b1, space0)
{
    FrameUniforms _37_f : packoffset(c0);
};

ByteAddressBuffer _194 : register(t2, space0);

static float4 gl_Position;
static int gl_InstanceIndex;
cbuffer SPIRV_Cross_VertexInfo : register(b15, space9)
{
    int SPIRV_Cross_BaseVertex;
    int SPIRV_Cross_BaseInstance;
};

static float3 inPos;
static float4 inTangent;
static float2 vUV;
static float2 inUV;
static uint vInstance;
static float3 inNormal;
static float3 vWorldPos;
static float3 vNormal;
static float4 vTangent;
static float2 vUV1;
static float2 inUV1;
static float vViewDepth;

struct SPIRV_Cross_Input
{
    float3 inPos : TEXCOORD0;
    float3 inNormal : TEXCOORD1;
    float2 inUV : TEXCOORD2;
    float4 inTangent : TEXCOORD3;
    float2 inUV1 : TEXCOORD4;
    uint gl_InstanceIndex : SV_InstanceID;
};

struct SPIRV_Cross_Output
{
    float3 vWorldPos : TEXCOORD0;
    float3 vNormal : TEXCOORD1;
    float4 vTangent : TEXCOORD2;
    float2 vUV : TEXCOORD3;
    float2 vUV1 : TEXCOORD4;
    float vViewDepth : TEXCOORD5;
    nointerpolation uint vInstance : TEXCOORD6;
    float4 gl_Position : SV_Position;
};

float3 nxWindOffset(float3 localPos, float4x4 model, uint metaW)
{
    bool _25 = (metaW & 2u) == 0u;
    bool _46;
    if (!_25)
    {
        _46 = _37_f.windParams.z <= 0.0f;
    }
    else
    {
        _46 = _25;
    }
    if (_46)
    {
        return 0.0f.xxx;
    }
    float amount = float((metaW >> uint(16)) & 255u) * 0.015625f;
    float h = max(localPos.y, 0.0f) * length(model[1].xyz);
    float3 root = model[3].xyz;
    float t = _37_f.cameraParams.y * _37_f.windParams.w;
    float gust = (sin((t * 1.7000000476837158203125f) + dot(root.xz, float2(0.3499999940395355224609375f, 0.20999999344348907470703125f))) * 0.60000002384185791015625f) + (sin(((t * 3.099999904632568359375f) + (root.x * 0.89999997615814208984375f)) + (root.z * 0.699999988079071044921875f)) * 0.4000000059604644775390625f);
    float bend = ((min((h * h) * 0.01200000010430812835693359375f, 0.25f * h) * _37_f.windParams.z) * amount) * (0.60000002384185791015625f + (0.4000000059604644775390625f * gust));
    float flutter = (((sin(((t * 7.0f) + (localPos.x * 5.0f)) + (localPos.z * 4.0f)) * 0.014999999664723873138427734375f) * h) * _37_f.windParams.z) * amount;
    return float3((_37_f.windParams.x * bend) - (_37_f.windParams.y * flutter), 0.0f, (_37_f.windParams.y * bend) + (_37_f.windParams.x * flutter));
}

void vert_main()
{
    uint iid = uint(gl_InstanceIndex);
    InstanceGPU _198;
    _198.model = asfloat(uint4x4(_194.Load4(iid * 160 + 0), _194.Load4(iid * 160 + 16), _194.Load4(iid * 160 + 32), _194.Load4(iid * 160 + 48)));
    _198.normalMat = asfloat(uint4x4(_194.Load4(iid * 160 + 64), _194.Load4(iid * 160 + 80), _194.Load4(iid * 160 + 96), _194.Load4(iid * 160 + 112)));
    _198.meta = _194.Load4(iid * 160 + 128);
    _198.lights = _194.Load4(iid * 160 + 144);
    InstanceGPU I;
    I.model = _198.model;
    I.normalMat = _198.normalMat;
    I.meta = _198.meta;
    I.lights = _198.lights;
    float4 lp = float4(inPos, 1.0f);
    float4 wp = mul(lp, I.model);
    if (inTangent.w > 1.5f)
    {
        float h = inTangent.w - 2.0f;
        float t = _37_f.cameraParams.y * _37_f.windParams.w;
        float2 d = _37_f.windParams.xy;
        float2 wq = wp.xz + _37_f.worldOrigin.xz;
        float s = dot(wq, d);
        float wave = (sin(((s * 0.1599999964237213134765625f) - (t * 1.89999997615814208984375f)) + (0.800000011920928955078125f * sin(dot(wq, float2(-d.y, d.x)) * 0.10999999940395355224609375f))) * 0.5f) + 0.5f;
        float k = (h * _37_f.windParams.z) * ((0.100000001490116119384765625f + ((0.4199999868869781494140625f * wave) * wave)) + (0.070000000298023223876953125f * sin(((t * 6.0f) + (wp.x * 2.2999999523162841796875f)) + (wp.z * 1.7000000476837158203125f))));
        float4 _319 = wp;
        float2 _321 = _319.xz + (d * k);
        wp.x = _321.x;
        wp.z = _321.y;
        wp.y -= ((k * k) * 0.5f);
        if (h < 1.60000002384185791015625f)
        {
            float2 _399;
            for (int i = 0; i < 4; i++)
            {
                float4 a = _37_f.walkers[i];
                if (a.w <= 0.0f)
                {
                    continue;
                }
                float2 e = wp.xz - a.xz;
                float r = length(e);
                float q = 1.0f - smoothstep(0.119999997317790985107421875f * a.w, a.w, r);
                q *= step(abs((wp.y - h) - a.y), 1.2000000476837158203125f);
                if (q <= 0.0f)
                {
                    continue;
                }
                if (r > 0.00999999977648258209228515625f)
                {
                    _399 = e / r.xx;
                }
                else
                {
                    _399 = d;
                }
                float4 _415 = wp;
                float2 _417 = _415.xz + (_399 * ((h * q) * 0.75f));
                wp.x = _417.x;
                wp.z = _417.y;
                wp.y -= ((h * q) * 0.62000000476837158203125f);
            }
        }
    }
    else
    {
        float3 param = inPos;
        float4x4 param_1 = I.model;
        uint param_2 = I.meta.w;
        float4 _443 = wp;
        float3 _445 = _443.xyz + nxWindOffset(param, param_1, param_2);
        wp.x = _445.x;
        wp.y = _445.y;
        wp.z = _445.z;
    }
    gl_Position = mul(wp, _37_f.viewProj);
    vUV = inUV;
    vInstance = iid;
    float3 sn = inNormal;
    float3 st = inTangent.xyz;
    vWorldPos = wp.xyz;
    vNormal = mul(float4(sn, 0.0f), I.normalMat).xyz;
    vTangent = float4(mul(float4(st, 0.0f), I.model).xyz, inTangent.w * asfloat(I.meta.y));
    vUV1 = inUV1;
    vViewDepth = -mul(wp, _37_f.view).z;
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_InstanceIndex = int(stage_input.gl_InstanceIndex) + SPIRV_Cross_BaseInstance;
    inPos = stage_input.inPos;
    inTangent = stage_input.inTangent;
    inUV = stage_input.inUV;
    inNormal = stage_input.inNormal;
    inUV1 = stage_input.inUV1;
    vert_main();
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vUV = vUV;
    stage_output.vInstance = vInstance;
    stage_output.vWorldPos = vWorldPos;
    stage_output.vNormal = vNormal;
    stage_output.vTangent = vTangent;
    stage_output.vUV1 = vUV1;
    stage_output.vViewDepth = vViewDepth;
    return stage_output;
}
