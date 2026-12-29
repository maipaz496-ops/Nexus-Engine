// Made by tools/shaders/build_hlsl.py from shaders/glsl/fxaa.frag . Do not edit.
static const float _556[12] = { 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.5f, 2.0f, 2.0f, 2.0f, 2.0f, 4.0f, 8.0f };

cbuffer NxFXAAParams : register(b0, space1)
{
    float4 p_texel : packoffset(c0);
    float p_subpix : packoffset(c1);
    float p_edgeThreshold : packoffset(c1.y);
    float p_edgeThresholdMin : packoffset(c1.z);
    float p_pad : packoffset(c1.w);
};

Texture2D<float4> tTex : register(t0, space2);
SamplerState smp : register(s0, space3);

static float2 vUV;
static float4 outColor;

struct SPIRV_Cross_Input
{
    float2 vUV : TEXCOORD0;
};

struct SPIRV_Cross_Output
{
    float4 outColor : SV_Target0;
};

float3 saturate(float3 x)
{
    return clamp(x, 0.0f.xxx, 1.0f.xxx);
}

float3 sharpenCas(float3 c, float3 n, float3 s, float3 e, float3 w, float a)
{
    float3 mn = min(c, min(min(n, s), min(e, w)));
    float3 mx = max(c, max(max(n, s), max(e, w)));
    float3 param = min(mn, 1.0f.xxx - mx) / max(mx, 0.001000000047497451305389404296875f.xxx);
    float3 k = sqrt(saturate(param)) * ((-a) * 0.20000000298023223876953125f);
    float3 param_1 = (c + ((((n + s) + e) + w) * k)) / (1.0f.xxx + (k * 4.0f));
    return saturate(param_1);
}

float3 srgbToLinear(float3 c)
{
    float3 _51 = pow((c + 0.054999999701976776123046875f.xxx) / 1.05499994754791259765625f.xxx, 2.400000095367431640625f.xxx);
    float3 _55 = c / 12.9200000762939453125f.xxx;
    bool3 _61 = bool3(c.x <= 0.040449999272823333740234375f.xxx.x, c.y <= 0.040449999272823333740234375f.xxx.y, c.z <= 0.040449999272823333740234375f.xxx.z);
    return float3(_61.x ? _55.x : _51.x, _61.y ? _55.y : _51.y, _61.z ? _55.z : _51.z);
}

float saturate(float x)
{
    return clamp(x, 0.0f, 1.0f);
}

void frag_main()
{
    float2 uv = vUV;
    float2 t = p_texel.xy;
    float4 cM = tTex.Sample(smp, uv);
    float4 cN = tTex.Sample(smp, uv + float2(0.0f, -t.y));
    float4 cS = tTex.Sample(smp, uv + float2(0.0f, t.y));
    float4 cE = tTex.Sample(smp, uv + float2(t.x, 0.0f));
    float4 cW = tTex.Sample(smp, uv + float2(-t.x, 0.0f));
    float lM = cM.w;
    float lN = cN.w;
    float lS = cS.w;
    float lE = cE.w;
    float lW = cW.w;
    float lMax = max(lM, max(max(lN, lS), max(lE, lW)));
    float lMin = min(lM, min(min(lN, lS), min(lE, lW)));
    float range = lMax - lMin;
    float3 _247;
    if (p_pad > 0.0f)
    {
        float3 param = cM.xyz;
        float3 param_1 = cN.xyz;
        float3 param_2 = cS.xyz;
        float3 param_3 = cE.xyz;
        float3 param_4 = cW.xyz;
        float param_5 = p_pad;
        _247 = sharpenCas(param, param_1, param_2, param_3, param_4, param_5);
    }
    else
    {
        _247 = cM.xyz;
    }
    float3 rgbM = _247;
    if (range < max(p_edgeThresholdMin, lMax * p_edgeThreshold))
    {
        float3 param_6 = rgbM;
        outColor = float4(srgbToLinear(param_6), 1.0f);
        return;
    }
    float lNW = tTex.Sample(smp, uv + float2(-t.x, -t.y)).w;
    float lNE = tTex.Sample(smp, uv + float2(t.x, -t.y)).w;
    float lSW = tTex.Sample(smp, uv + float2(-t.x, t.y)).w;
    float lSE = tTex.Sample(smp, uv + float2(t.x, t.y)).w;
    float edgeH = (abs((lNW + lNE) - (2.0f * lN)) + (2.0f * abs((lW + lE) - (2.0f * lM)))) + abs((lSW + lSE) - (2.0f * lS));
    float edgeV = (abs((lNW + lSW) - (2.0f * lW)) + (2.0f * abs((lN + lS) - (2.0f * lM)))) + abs((lNE + lSE) - (2.0f * lE));
    bool horizontal = edgeH >= edgeV;
    float l1 = horizontal ? lN : lW;
    float l2 = horizontal ? lS : lE;
    float g1 = abs(l1 - lM);
    float g2 = abs(l2 - lM);
    float _430;
    if (horizontal)
    {
        _430 = t.y;
    }
    else
    {
        _430 = t.x;
    }
    float stepLen = _430;
    float lLocal;
    if (g1 >= g2)
    {
        stepLen = -stepLen;
        lLocal = 0.5f * (l1 + lM);
    }
    else
    {
        lLocal = 0.5f * (l2 + lM);
    }
    float gScaled = 0.25f * max(g1, g2);
    float2 cuv = uv;
    if (horizontal)
    {
        cuv.y += (stepLen * 0.5f);
    }
    else
    {
        cuv.x += (stepLen * 0.5f);
    }
    float2 _483;
    if (horizontal)
    {
        _483 = float2(t.x, 0.0f);
    }
    else
    {
        _483 = float2(0.0f, t.y);
    }
    float2 off = _483;
    float2 uv1 = cuv - off;
    float2 uv2 = cuv + off;
    float e1 = tTex.Sample(smp, uv1).w - lLocal;
    float e2 = tTex.Sample(smp, uv2).w - lLocal;
    bool d1 = abs(e1) >= gScaled;
    bool d2 = abs(e2) >= gScaled;
    int i = 0;
    for (;;)
    {
        bool _539 = i < 12;
        bool _546;
        if (_539)
        {
            _546 = !(d1 && d2);
        }
        else
        {
            _546 = _539;
        }
        if (_546)
        {
            if (!d1)
            {
                uv1 -= (off * _556[i]);
                e1 = tTex.Sample(smp, uv1).w - lLocal;
                d1 = abs(e1) >= gScaled;
            }
            if (!d2)
            {
                uv2 += (off * _556[i]);
                e2 = tTex.Sample(smp, uv2).w - lLocal;
                d2 = abs(e2) >= gScaled;
            }
            i++;
            continue;
        }
        else
        {
            break;
        }
    }
    float _606;
    if (horizontal)
    {
        _606 = uv.x - uv1.x;
    }
    else
    {
        _606 = uv.y - uv1.y;
    }
    float dist1 = _606;
    float _623;
    if (horizontal)
    {
        _623 = uv2.x - uv.x;
    }
    else
    {
        _623 = uv2.y - uv.y;
    }
    float dist2 = _623;
    bool closer1 = dist1 < dist2;
    float dist = min(dist1, dist2);
    float span = dist1 + dist2;
    bool correct = ((closer1 ? e1 : e2) < 0.0f) != (lM < lLocal);
    float _662;
    if (correct)
    {
        _662 = ((-dist) / span) + 0.5f;
    }
    else
    {
        _662 = 0.0f;
    }
    float pixelOffset = _662;
    float avg = (((((2.0f * (((lN + lS) + lE) + lW)) + lNW) + lNE) + lSW) + lSE) / 12.0f;
    float param_7 = abs(avg - lM) / range;
    float sub = saturate(param_7);
    sub = ((((-2.0f) * sub) + 3.0f) * sub) * sub;
    float subOffset = (sub * sub) * p_subpix;
    float o = max(pixelOffset, subOffset);
    float2 fuv = uv;
    if (horizontal)
    {
        fuv.y += (o * stepLen);
    }
    else
    {
        fuv.x += (o * stepLen);
    }
    float3 res = tTex.Sample(smp, fuv).xyz;
    if (p_pad > 0.0f)
    {
        float3 param_8 = res;
        float3 param_9 = cN.xyz;
        float3 param_10 = cS.xyz;
        float3 param_11 = cE.xyz;
        float3 param_12 = cW.xyz;
        float param_13 = p_pad * 0.5f;
        res = sharpenCas(param_8, param_9, param_10, param_11, param_12, param_13);
    }
    float3 param_14 = res;
    outColor = float4(srgbToLinear(param_14), 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
