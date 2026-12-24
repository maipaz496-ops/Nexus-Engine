#version 450
#extension GL_GOOGLE_include_directive : require
// fs_depth_masked / fs_shadow_masked: alpha-tested depth for Masked materials (the same bodies are in Shaders.metal; NX_SHADOW = the shadow variant).
#define NX_NO_FRAME
#include "nx_types.glsl"
layout(location = 0) in vec2 vUV;
layout(location = 1) flat in uint vInstance;
layout(std430, set = 1, binding = 2) readonly buffer NxInstances { InstanceGPU inst[]; };
layout(std430, set = 1, binding = 3) readonly buffer NxMaterials { MaterialParams materials[]; };
layout(set = 2, binding = 0) uniform texture2D tBase;
layout(set = 3, binding = 0) uniform sampler smp;
void main() {
  MaterialParams m = materials[inst[vInstance].meta.x];
  float a = texture(sampler2D(tBase, smp), vUV * m.uvTransform.xy + m.uvTransform.zw).a * m.baseColor.a;
#ifdef NX_SHADOW   // in a far cascade a leaf card is a few texels: without this its averaged alpha drops under the clip value and the shadow of a tree thins out with distance
  a *= 1.0 + 0.45 * max(0.0, textureQueryLod(sampler2D(tBase, smp), vUV * m.uvTransform.xy + m.uvTransform.zw).x);
#endif
  if (a < m.aoClip.y) discard;
}
