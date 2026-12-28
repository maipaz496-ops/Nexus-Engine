#include "ixa.h"
#include "shader.h"
#include <GLES3/gl3.h>
#include <cstdio>
namespace ixa {
namespace {
constexpr const char* kVert=R"(#version 300 es
precision highp float;
layout(location=0) in vec4 aBox; layout(location=1) in vec4 aUv; layout(location=2) in vec4 aP; layout(location=3) in vec4 aClip; layout(location=4) in vec4 aC0; layout(location=5) in vec4 aC1; layout(location=6) in vec4 aM;
uniform vec2 uSize; out vec2 vP, vUv, vPos; flat out vec2 vH; flat out vec4 vA, vClip, vC0, vC1, vM;
void main() { vec2 k = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1)), h = aBox.zw * 0.5; float pad = 1.0 + aP.w; vec2 p = (k * 2.0 - 1.0) * (h + pad); vP = p; vH = h; vec2 s = aBox.xy + h + p; s.x -= aM.z * p.y; vPos = s;
  vUv = mix(aUv.xy, aUv.zw, (p + h) / max(aBox.zw, vec2(1e-3))); vA = aP; vClip = aClip; vC0 = aC0; vC1 = aC1; vM = aM; gl_Position = vec4(s.x / uSize.x * 2.0 - 1.0, 1.0 - s.y / uSize.y * 2.0, 0.0, 1.0); })";
constexpr const char* kFrag="#version 300 es\nprecision highp float;\nuniform sampler2D uPhoto, uLetters; in vec2 vP, vUv, vPos; flat in vec2 vH; flat in vec4 vA, vClip, vC0, vC1, vM; out vec4 o;\n" IXA_SHADER_BODY R"(
void main() {
  vec2 cd = max(vClip.xy - vPos, vPos - vClip.zw); if (max(cd.x, cd.y) > 0.0) discard; int m = int(vM.x + 0.5);
  float t = vM.y < 0.5 ? (vP.y / vH.y) * 0.5 + 0.5 : vM.y < 1.5 ? (vP.x / vH.x) * 0.5 + 0.5 : ((vP.x / vH.x) + (vP.y / vH.y)) * 0.25 + 0.5; vec4 c = mix(vC0, vC1, clamp(t, 0.0, 1.0));
  if (m == 2) { float d = texture(uLetters, vUv).r, w = max(fwidth(d) * 0.75, 0.004); c.a *= smoothstep(0.5 - w - vM.w, 0.5 + w - vM.w, d); if (vA.z > 0.0) c.a *= 1.0 - smoothstep(0.5 + vA.z - w, 0.5 + vA.z + w, d); }
  else if (m == 4) { float r = length(vP), d = abs(r - vH.x + vA.z * 0.5) - vA.z * 0.5, a = atan(vP.x, -vP.y) / 6.2831853; if (a < 0.0) a += 1.0; c = a <= vM.w ? vC0 : vC1; c.a *= clamp(0.5 - d, 0.0, 1.0); }
  else { float d = boxSd(vP, vH, vA.x, vA.y); if (vA.z > 0.0) d = abs(d + vA.z * 0.5) - vA.z * 0.5; c.a *= vA.w > 0.0 ? pow(1.0 - smoothstep(-vA.w, vA.w, d), 1.4) : clamp(0.5 - d, 0.0, 1.0);
    if (m == 1) c *= texture(uPhoto, vUv); else if (m == 3) { float s = vM.w; vec2 g = mat2(0.7071, 0.7071, -0.7071, 0.7071) * vP / s; g = fract(g) - 0.5; float r = clamp(t, 0.0, 1.0) * 0.62; c.a = vC0.a * clamp((r - length(g)) * s + 0.5, 0.0, 1.0) * clamp(0.5 - d, 0.0, 1.0); c.rgb = vC0.rgb; } }
  o = vec4(c.rgb * c.a, c.a); })";
struct Gl final : Backend {
  GLuint prog=0,vao=0,vbo=0; GLint size=0; size_t room=0;
  static GLuint compile(GLenum k,const char* s){ const GLuint o=glCreateShader(k); glShaderSource(o,1,&s,nullptr); glCompileShader(o); GLint ok=0; glGetShaderiv(o,GL_COMPILE_STATUS,&ok); if(!ok){ char l[2000]; glGetShaderInfoLog(o,2000,nullptr,l); std::fprintf(stderr,"ixa shader: %s\n",l); } return o; }
  Gl(){ prog=glCreateProgram(); glAttachShader(prog,compile(GL_VERTEX_SHADER,kVert)); glAttachShader(prog,compile(GL_FRAGMENT_SHADER,kFrag)); glLinkProgram(prog); size=glGetUniformLocation(prog,"uSize"); glUseProgram(prog); glUniform1i(glGetUniformLocation(prog,"uPhoto"),0); glUniform1i(glGetUniformLocation(prog,"uLetters"),1);
    glGenVertexArrays(1,&vao); glBindVertexArray(vao); glGenBuffers(1,&vbo); glPixelStorei(GL_UNPACK_ALIGNMENT,1); }
  uint32_t texture(int w,int h,int ch,const uint8_t* px) override { GLuint t; glGenTextures(1,&t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D,t); glTexImage2D(GL_TEXTURE_2D,0,ch==1?GL_R8:GL_RGBA8,w,h,0,ch==1?GL_RED:GL_RGBA,GL_UNSIGNED_BYTE,px); if(ch==4) glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,ch==4?GL_LINEAR_MIPMAP_LINEAR:GL_LINEAR); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE); return t; }
  void update(uint32_t t,int x,int y,int w,int h,const uint8_t* px) override { glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D,t); glTexSubImage2D(GL_TEXTURE_2D,0,x,y,w,h,GL_RED,GL_UNSIGNED_BYTE,px); }
  void drop(uint32_t t) override { glDeleteTextures(1,&t); }
  void begin(int w,int h,const float c[4]) override { glViewport(0,0,w,h); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_SCISSOR_TEST); glClearColor(c[0]*c[3],c[1]*c[3],c[2]*c[3],c[3]); glClear(GL_COLOR_BUFFER_BIT); glEnable(GL_BLEND); glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA); glUseProgram(prog); glUniform2f(size,(float)w,(float)h); glBindVertexArray(vao); glBindBuffer(GL_ARRAY_BUFFER,vbo); }
  void draw(std::span<const Quad> q,uint32_t photo,uint32_t letters) override { if(q.empty()) return; glActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D,letters); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D,photo?photo:letters); glBufferData(GL_ARRAY_BUFFER,(GLsizeiptr)q.size_bytes(),q.data(),GL_STREAM_DRAW);
    const auto at=[&](GLuint i,int n,GLenum t,bool norm,size_t off){ glEnableVertexAttribArray(i); glVertexAttribPointer(i,n,t,norm,sizeof(Quad),(void*)off); glVertexAttribDivisor(i,1); }; at(0,4,GL_FLOAT,false,0); at(1,4,GL_FLOAT,false,16); at(2,4,GL_FLOAT,false,32); at(3,4,GL_FLOAT,false,48); at(4,4,GL_UNSIGNED_BYTE,true,64); at(5,4,GL_UNSIGNED_BYTE,true,68); at(6,4,GL_FLOAT,false,72); glDrawArraysInstanced(GL_TRIANGLE_STRIP,0,4,(GLsizei)q.size()); }
  void end() override {}
};
}
std::unique_ptr<Backend> makeGl(){ return std::make_unique<Gl>(); }
}
