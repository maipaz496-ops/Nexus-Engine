// BC7, mode 6 only: one line of colour with alpha per 4x4 block, 16 steps. Good on photographs and noise, quick enough for a build.
#include <math.h>
#include <stdint.h>
#include <string.h>
static const int W[16]={0,4,9,13,17,21,26,30,34,38,43,47,51,55,60,64};
static void put(uint8_t* o,int* at,uint32_t v,int n){ for(int i=0;i<n;i++,(*at)++) if(v>>i&1) o[*at>>3]|=(uint8_t)(1<<(*at&7)); }
static void block(const uint8_t* px,int stride,uint8_t* out){
  float P[16][4],m[4]={0,0,0,0}; for(int i=0;i<16;i++) for(int c=0;c<4;c++){ P[i][c]=px[(i/4)*stride+(i%4)*4+c]; m[c]+=P[i][c]/16; } float C[4][4]={{0}}; for(int i=0;i<16;i++) for(int a=0;a<4;a++) for(int b=0;b<4;b++) C[a][b]+=(P[i][a]-m[a])*(P[i][b]-m[b]);
  float d[4]={1,1,1,1}; for(int k=0;k<8;k++){ float e[4]={0,0,0,0},l=0; for(int a=0;a<4;a++){ for(int b=0;b<4;b++) e[a]+=C[a][b]*d[b]; l+=e[a]*e[a]; } l=sqrtf(l); if(l<1e-6f) break; for(int a=0;a<4;a++) d[a]=e[a]/l; } float lo=1e9f,hi=-1e9f; for(int i=0;i<16;i++){ float t=0; for(int c=0;c<4;c++) t+=(P[i][c]-m[c])*d[c]; if(t<lo) lo=t; if(t>hi) hi=t; }
  float A[4],B[4]; for(int c=0;c<4;c++){ A[c]=m[c]+d[c]*lo; B[c]=m[c]+d[c]*hi; } float best=1e30f; int bq[2][4],bp[2],bi[16];
  for(int it=0;it<3;it++){ for(int pp=0;pp<4;pp++){ int q[2][4],p[2]={pp&1,pp>>1},ix[16]; int e[2][4]; for(int s=0;s<2;s++) for(int c=0;c<4;c++){ float v=(s?B[c]:A[c]); int k=(int)floorf((v-p[s])/2+.5f); if(k<0) k=0; if(k>127) k=127; q[s][c]=k; e[s][c]=k*2+p[s]; }
      float err=0; for(int i=0;i<16;i++){ float bd=1e30f; for(int k=0;k<16;k++){ float x=0; for(int c=0;c<4;c++){ float v=(float)((e[0][c]*(64-W[k])+e[1][c]*W[k]+32)>>6)-P[i][c]; x+=v*v; } if(x<bd){ bd=x; ix[i]=k; } } err+=bd; } if(err<best){ best=err; memcpy(bq,q,sizeof q); memcpy(bp,p,sizeof p); memcpy(bi,ix,sizeof ix); } }
    float aa=0,ab=0,bb=0,x[4]={0,0,0,0},y[4]={0,0,0,0}; for(int i=0;i<16;i++){ float t=W[bi[i]]/64.f,u=1-t; aa+=u*u; ab+=u*t; bb+=t*t; for(int c=0;c<4;c++){ x[c]+=u*P[i][c]; y[c]+=t*P[i][c]; } } float D=aa*bb-ab*ab; if(fabsf(D)<1e-4f) break; for(int c=0;c<4;c++){ A[c]=(x[c]*bb-y[c]*ab)/D; B[c]=(y[c]*aa-x[c]*ab)/D; } }
  if(bi[0]>7){ for(int c=0;c<4;c++){ int t=bq[0][c]; bq[0][c]=bq[1][c]; bq[1][c]=t; } int t=bp[0]; bp[0]=bp[1]; bp[1]=t; for(int i=0;i<16;i++) bi[i]=15-bi[i]; }
  memset(out,0,16); int at=0; put(out,&at,64,7); for(int c=0;c<4;c++){ put(out,&at,(uint32_t)bq[0][c],7); put(out,&at,(uint32_t)bq[1][c],7); } put(out,&at,(uint32_t)bp[0],1); put(out,&at,(uint32_t)bp[1],1); for(int i=0;i<16;i++) put(out,&at,(uint32_t)bi[i],i?4:3); }
void encode(const uint8_t* rgba,int w,int h,uint8_t* out){
#pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h/4;y++) for(int x=0;x<w/4;x++) block(rgba+(size_t)(y*4)*w*4+x*16,w*4,out+((size_t)y*(w/4)+x)*16); }
