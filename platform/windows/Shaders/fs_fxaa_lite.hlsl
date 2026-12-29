// Made by tools/shaders/build_hlsl.py from shaders/glsl/post_lite.frag . Do not edit.
cbuffer NxFXAAParams : register(b0, space1)
{
    float4 p_texel : packoffset(c0);
    float p_subpix : packoffset(c1);
    float p_edgeThreshold : packoffset(c1.y);
    float p_edgeThresholdMin : packoffset(c1.z);
    float p_sharp : packoffset(c1.w);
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

float lh(float2 q)
{
    float3 a = frac(q.xyx * 0.103100001811981201171875f);
    a += dot(a, a.yzx + 33.3300018310546875f.xxx).xxx;
    return frac((a.x + a.y) * a.z);
}

float3 lens(float2 uv, float tm, float amount)
{
    float3 o = 0.0f.xxx;
    float2 q = uv * float2(p_edgeThresholdMin, 1.0f);
    float2 g = q * float2(7.0f, 2.599999904632568359375f);
    float col = floor(g.x);
    float2 param = float2(col, 3.0f);
    float hc = lh(param);
    g.y -= ((tm * (0.0500000007450580596923828125f + (0.100000001490116119384765625f * hc))) + (hc * 7.0f));
    float2 i = floor(g);
    float2 v = g - i;
    float2 param_1 = i + 11.0f.xx;
    float h = lh(param_1);
    if (h < (0.1599999964237213134765625f * amount))
    {
        float w = frac((tm * 0.10999999940395355224609375f) + (h * 9.0f));
        float y = 0.5f + (0.3400000035762786865234375f * sin((w * 6.28299999237060546875f) + (sin(w * 6.28299999237060546875f) * 0.699999988079071044921875f)));
        float x = (0.5f + ((hc - 0.5f) * 0.4000000059604644775390625f)) + (0.0599999986588954925537109375f * sin((v.y * 11.0f) + (h * 40.0f)));
        float2 e = (v - float2(x, y)) / float2(7.0f, 2.599999904632568359375f);
        float r = 0.01400000043213367462158203125f + (0.01200000010430812835693359375f * frac(h * 57.0f));
        float k = 1.0f - (length(e) / r);
        if (k > 0.0f)
        {
            o = float3((-e) * 1.7000000476837158203125f, smoothstep(0.0f, 0.25f, k));
        }
    }
    if (o.z <= 0.0f)
    {
        float2 g_1 = q * 15.0f;
        float2 i_1 = floor(g_1);
        float2 v_1 = g_1 - i_1;
        float2 param_2 = i_1;
        float h_1 = lh(param_2);
        float s = (tm * 0.100000001490116119384765625f) + (h_1 * 13.0f);
        float n = floor(s);
        float a = s - n;
        float2 param_3 = (i_1 + (n * 1.7000000476837158203125f).xx) + 5.0f.xx;
        float h2 = lh(param_3);
        if (h2 < (0.100000001490116119384765625f * amount))
        {
            float2 param_4 = i_1 + n.xx;
            float2 param_5 = (i_1 - n.xx) + 9.0f.xx;
            float2 e_1 = ((v_1 - 0.300000011920928955078125f.xx) - (float2(lh(param_4), lh(param_5)) * 0.4000000059604644775390625f)) / 15.0f.xx;
            float r_1 = ((0.0030000000260770320892333984375f + (0.007000000216066837310791015625f * frac(h2 * 91.0f))) * smoothstep(0.0f, 0.0599999986588954925537109375f, a)) * (1.0f - smoothstep(0.699999988079071044921875f, 1.0f, a));
            float k_1 = 1.0f - (length(e_1) / max(r_1, 9.9999997473787516355514526367188e-05f));
            if (k_1 > 0.0f)
            {
                o = float3((-e_1) * 1.89999997615814208984375f, smoothstep(0.0f, 0.300000011920928955078125f, k_1));
            }
        }
    }
    o.x /= p_edgeThresholdMin;
    return o;
}

float3 saturate(float3 x)
{
    return clamp(x, 0.0f.xxx, 1.0f.xxx);
}

float3 toLinear(float3 c)
{
    return c * ((c * ((c * 0.305306017398834228515625f) + 0.6821711063385009765625f.xxx)) + 0.01252287812530994415283203125f.xxx);
}

void frag_main()
{
    if (p_subpix > 0.0f)
    {
        float2 param = vUV;
        float param_1 = p_edgeThreshold;
        float param_2 = p_subpix;
        float3 d = lens(param, param_1, param_2);
        if (d.z > 0.0199999995529651641845703125f)
        {
            float3 a = tTex.Sample(smp, clamp(vUV + (d.xy * 2.0f), 0.00200000009499490261077880859375f.xx, 0.99800002574920654296875f.xx)).xyz;
            float3 b = tTex.Sample(smp, vUV).xyz;
            float rim = 1.0f - d.z;
            float3 param_3 = lerp(b, (a * (1.03999996185302734375f - (0.300000011920928955078125f * rim))) + (0.0199999995529651641845703125f * d.z).xxx, d.z.xxx);
            float3 param_4 = saturate(param_3);
            outColor = float4(toLinear(param_4), 1.0f);
            return;
        }
    }
    float2 t = p_texel.xy;
    float4 M = tTex.Sample(smp, vUV);
    float4 N = tTex.Sample(smp, vUV + float2(0.0f, -t.y));
    float4 S = tTex.Sample(smp, vUV + float2(0.0f, t.y));
    float4 E = tTex.Sample(smp, vUV + float2(t.x, 0.0f));
    float4 W = tTex.Sample(smp, vUV + float2(-t.x, 0.0f));
    float hi = max(M.w, max(max(N.w, S.w), max(E.w, W.w)));
    float lo = min(M.w, min(min(N.w, S.w), min(E.w, W.w)));
    float3 c = M.xyz;
    if ((hi - lo) > max(0.0900000035762786865234375f, hi * 0.20000000298023223876953125f))
    {
        float2 g = float2(S.w - N.w, W.w - E.w);
        float m = max(abs(g.x), abs(g.y));
        if (m > 0.0199999995529651641845703125f)
        {
            float2 d_1 = (g / m.xx) * t;
            float4 a_1 = tTex.Sample(smp, vUV + (d_1 * 0.3300000131130218505859375f));
            float4 b_1 = tTex.Sample(smp, vUV - (d_1 * 0.3300000131130218505859375f));
            float4 e = tTex.Sample(smp, vUV + d_1);
            float4 h = tTex.Sample(smp, vUV - d_1);
            float4 near = (a_1 + b_1) * 0.5f;
            float4 wide = (near * 0.5f) + ((e + h) * 0.25f);
            bool _616 = wide.w < lo;
            bool _624;
            if (!_616)
            {
                _624 = wide.w > hi;
            }
            else
            {
                _624 = _616;
            }
            float3 _625;
            if (_624)
            {
                _625 = near.xyz;
            }
            else
            {
                _625 = wide.xyz;
            }
            c = _625;
        }
    }
    else
    {
        float3 mn = min(M.xyz, min(min(N.xyz, S.xyz), min(E.xyz, W.xyz)));
        float3 mx = max(M.xyz, max(max(N.xyz, S.xyz), max(E.xyz, W.xyz)));
        float3 param_5 = min(mn, 1.0f.xxx - mx) / max(mx, 0.0040000001899898052215576171875f.xxx);
        float3 k = sqrt(saturate(param_5)) * ((-0.1599999964237213134765625f) * p_sharp);
        c = clamp((c + ((((N.xyz + S.xyz) + E.xyz) + W.xyz) * k)) / (1.0f.xxx + (k * 4.0f)), mn, mx);
    }
    float3 param_6 = c;
    outColor = float4(toLinear(param_6), 1.0f);
}

SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    vUV = stage_input.vUV;
    frag_main();
    SPIRV_Cross_Output stage_output;
    stage_output.outColor = outColor;
    return stage_output;
}
