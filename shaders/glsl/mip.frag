#version 450
// fs_mip: one face of a picture at half its size (rhi/d3d12: DirectX has no command for it). The view shows one slice and one level.
layout(location = 0) in vec2 vUV;
layout(location = 0) out vec4 outColor;
layout(set = 2, binding = 0) uniform texture2DArray tSrc;
layout(set = 3, binding = 0) uniform sampler smp;
void main() { outColor = textureLod(sampler2DArray(tSrc, smp), vec3(vUV, 0.0), 0.0); }
