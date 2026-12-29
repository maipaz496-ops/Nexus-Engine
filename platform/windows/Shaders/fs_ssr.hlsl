// Made by tools/shaders/build_hlsl.py from shaders/glsl/ssr.frag . Do not edit.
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

cbuffer NxFrameBlock : register(b1, space1)
{
    FrameUniforms _109_f : packoffset(c0);
};

cbuffer NxSSRParams : register(b0, space1)
{
    float p_maxDistance : packoffset(c0);
    float p_thickness : packoffset(c0.y);
    float p_maxRoughness : packoffset(c0.z);
    float p_intensity : packoffset(c0.w);
    uint p_steps : packoffset(c1);
    uint p_pad0 : packoffset(c1.y);
    uint p_pad1 : packoffset(c1.z);
    uint p_pad2 : packoffset(c1.w);
    float4 p_texel : packoffset(c2);
};

Texture2D<float4> tColor : register(t0, space2);
SamplerState smp : register(s0, space3);
Texture2D<float4> tGBuffer : register(t2, space2);
Texture2D<float4> tDepth : register(t1, space2);

static float4 gl_FragCoord;
static float2 vUV;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
    float4 gl_FragCoord : SV_Position;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

float3 viewPosFromDepth(float2 uv, float depth)
{
    float4 v = mul(float4((uv.x * 2.0f) - 1.0f, 1.0f - (uv.y * 2.0f), depth, 1.0f), _109_f.invProj);
    return v.xyz / v.w.xxx;
}

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

float3 octDecode(inout float2 e)
{
    e = (e * 2.0f) - 1.0f.xx;
    float3 n = float3(e, (1.0f - abs(e.x)) - abs(e.y));
    float param = -n.z;
    float t = saturate(param);
    float2 _75 = t.xx;
    float2 _78 = (-t).xx;
    float3 _79 = n;
    bool2 _84 = bool2(_79.xy.x >= 0.0f.xx.x, _79.xy.y >= 0.0f.xx.y);
    float3 _86 = n;
    float2 _88 = _86.xy + float2(_84.x ? _78.x : _75.x, _84.y ? _78.y : _75.y);
    n.x = _88.x;
    n.y = _88.y;
    return normalize(n);
}

float ign(float2 pixel)
{
    return frac(52.98291778564453125f * frac(dot(pixel, float2(0.067110560834407806396484375f, 0.005837149918079376220703125f))));
}

void frag_main()
{
    float4 base = tColor.Sample(smp, vUV);
    float4 gb = tGBuffer.Sample(smp, vUV);
    float d = tDepth.Sample(smp, vUV).x;
    bool _167 = d >= 1.0f;
    bool _175;
    if (!_167)
    {
        _175 = gb.w <= 0.00999999977648258209228515625f;
    }
    else
    {
        _175 = _167;
    }
    bool _189;
    if (!_175)
    {
        _189 = gb.z > p_maxRoughness;
    }
    else
    {
        _189 = _175;
    }
    if (_189)
    {
        outColor = base;
        return;
    }
    float2 param = vUV;
    float param_1 = d;
    float3 P = viewPosFromDepth(param, param_1);
    float2 param_2 = gb.xy;
    float3 _206 = octDecode(param_2);
    float3 Nw = _206;
    float3 N = normalize(mul(float4(Nw, 0.0f), _109_f.view).xyz);
    float3 R = reflect(normalize(P), N);
    if (R.z > 0.60000002384185791015625f)
    {
        outColor = base;
        return;
    }
    float stepLen = p_maxDistance / float(p_steps);
    float3 pos = P;
    float2 hitUV = 0.0f.xx;
    bool hit = false;
    float tHit = 0.0f;
    for (uint i = 1u; i <= p_steps; i++)
    {
        float2 param_3 = gl_FragCoord.xy;
        pos = P + (R * ((stepLen * float(i)) * (0.5f + (0.5f * ign(param_3)))));
        float4 c = mul(float4(pos, 1.0f), _109_f.proj);
        float2 uv = float2(((c.x / c.w) * 0.5f) + 0.5f, 0.5f - ((c.y / c.w) * 0.5f));
        bool _304 = any(bool2(uv.x < 0.0f.xx.x, uv.y < 0.0f.xx.y));
        bool _312;
        if (!_304)
        {
            _312 = any(bool2(uv.x > 1.0f.xx.x, uv.y > 1.0f.xx.y));
        }
        else
        {
            _312 = _304;
        }
        if (_312)
        {
            break;
        }
        float2 param_4 = uv;
        float param_5 = tDepth.Sample(smp, uv).x;
        float sceneZ = viewPosFromDepth(param_4, param_5).z;
        float diff = sceneZ - pos.z;
        bool _334 = diff > 0.0f;
        bool _341;
        if (_334)
        {
            _341 = diff < p_thickness;
        }
        else
        {
            _341 = _334;
        }
        if (_341)
        {
            float3 lo = pos - (R * stepLen);
            float3 hi = pos;
            for (int k = 0; k < 4; k++)
            {
                float3 mid = (lo + hi) * 0.5f;
                float4 mc = mul(float4(mid, 1.0f), _109_f.proj);
                float2 muv = float2(((mc.x / mc.w) * 0.5f) + 0.5f, 0.5f - ((mc.y / mc.w) * 0.5f));
                float2 param_6 = muv;
                float param_7 = tDepth.Sample(smp, muv).x;
                if (viewPosFromDepth(param_6, param_7).z > mid.z)
                {
                    hi = mid;
                }
                else
                {
                    lo = mid;
                }
                hitUV = muv;
            }
            hit = true;
            tHit = float(i) / float(p_steps);
            break;
        }
    }
    if (!hit)
    {
        outColor = base;
        return;
    }
    float2 edge = smoothstep(0.0f.xx, 0.100000001490116119384765625f.xx, hitUV) * (1.0f.xx - smoothstep(0.89999997615814208984375f.xx, 1.0f.xx, hitUV));
    float param_8 = 1.0f - (R.z * 1.60000002384185791015625f);
    float fade = (((edge.x * edge.y) * (1.0f - tHit)) * (1.0f - (gb.z / p_maxRoughness))) * saturate(param_8);
    float3 refl = tColor.Sample(smp, hitUV).xyz;
    float param_9 = (gb.w * fade) * p_intensity;
    outColor = float4(lerp(base.xyz, refl, saturate(param_9).xxx), base.w);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    gl_FragCoord = stage_input.gl_FragCoord;
    gl_FragCoord.w = 1.0 / gl_FragCoord.w;
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
