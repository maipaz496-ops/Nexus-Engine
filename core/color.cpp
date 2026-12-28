#include "ixa.h"
#include <algorithm>
#include <array>
#include <cmath>
namespace ixa {
std::vector<uint8_t> blur(const uint8_t* p,int w,int h,int r){      // three box passes are as good as a round one
  std::vector<uint8_t> a(p,p+(size_t)w*h*4), b(a.size()); const auto pass=[&](std::vector<uint8_t>& s,std::vector<uint8_t>& d,int n,int m,int step,int row){ for(int j=0;j<m;j++) for(int c=0;c<4;c++){ const uint8_t* q=&s[(size_t)j*row+c]; uint8_t* o=&d[(size_t)j*row+c]; const auto at=[&](int k){ return (int)q[(size_t)std::clamp(k,0,n-1)*step]; }; int sum=0; for(int k=-r;k<=r;k++) sum+=at(k); for(int k=0;k<n;k++){ o[(size_t)k*step]=(uint8_t)(sum/(2*r+1)); sum+=at(k+r+1)-at(k-r); } } };
  if(r>0) for(int k=0;k<3;k++){ pass(a,b,w,h,4,w*4); pass(b,a,h,w,w*4,4); } return a; }
std::vector<Tone> tones(const uint8_t* p,int w,int h,int count){      // k-means on a few thousand points, colourful ones weigh more
  using V=std::array<float,3>; std::vector<V> pts; std::vector<float> wt; const int step=std::max(1,(int)std::sqrt((float)w*h/3000)); for(int y=0;y<h;y+=step) for(int x=0;x<w;x+=step){ const uint8_t* q=p+((size_t)y*w+x)*4; const float a=(float)std::max({q[0],q[1],q[2]}), b=(float)std::min({q[0],q[1],q[2]}); pts.push_back({(float)q[0],(float)q[1],(float)q[2]}); wt.push_back(.25f+(a-b)/255.f); }
  std::vector<V> c; for(int k=0;k<count;k++) c.push_back(pts[(size_t)((k+.5f)/count*(float)pts.size())]); std::vector<float> sum((size_t)count); for(int it=0;it<14;it++){ std::vector<V> s((size_t)count,V{}); std::fill(sum.begin(),sum.end(),0.f); for(size_t i=0;i<pts.size();i++){ int best=0; float bd=1e9f; for(int k=0;k<count;k++){ float d=0; for(int j=0;j<3;j++) d+=(pts[i][j]-c[k][j])*(pts[i][j]-c[k][j]); if(d<bd){ bd=d; best=k; } } for(int j=0;j<3;j++) s[best][j]+=pts[i][j]*wt[i]; sum[best]+=wt[i]; } for(int k=0;k<count;k++) if(sum[k]>0) for(int j=0;j<3;j++) c[k][j]=s[k][j]/sum[k]; }
  std::vector<Tone> t; float all=0; for(float x:sum) all+=x; for(int k=0;k<count;k++) t.push_back({(uint32_t)c[k][0]<<16|(uint32_t)c[k][1]<<8|(uint32_t)c[k][2],sum[k]/all}); std::ranges::sort(t,[](auto& a,auto& b){ return a.weight>b.weight; }); return t; }
}
