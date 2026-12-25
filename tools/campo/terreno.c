// terrain idea of the countryside: X 1000..9000, Y -3500..3000 (north up), 5 m
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1601
#define H 1301
#define S 5.f
static float h[H*W], hard[H*W];
static unsigned hs(int x,int y,int s){ unsigned n=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)s*2147483647u; n=(n^(n>>13))*1274126177u; return n^(n>>16); }
static float v(int x,int y,int s){ return (hs(x,y,s)&0xFFFFFF)/16777216.f; }
static float gr(int x,int y,int s,float u,float w){ float a=v(x,y,s)*6.2831853f; return cosf(a)*u+sinf(a)*w; }
static float no(float x,float y,int s){ int i=floorf(x),j=floorf(y); float u=x-i,w=y-j,U=u*u*u*(u*(u*6-15)+10),Q=w*w*w*(w*(w*6-15)+10); float a=gr(i,j,s,u,w),b=gr(i+1,j,s,u-1,w),c=gr(i,j+1,s,u,w-1),d=gr(i+1,j+1,s,u-1,w-1); float r=.5f+.72f*(a+(b-a)*U+(c-a)*Q+(a-b-c+d)*U*Q); return r<0?0:r>1?1:r; }
static float fbm(float x,float y,int s,int o){ float a=.5f,t=0; for(int k=0;k<o;k++){ t+=a*(no(x,y,s+k)*2-1); float nx=x*1.62f+y*1.18f; y=-x*1.18f+y*1.62f; x=nx; a*=.5f; } return t; }
static float ridge(float x,float y,int s,int o){ float a=.55f,t=0,p=1; for(int k=0;k<o;k++){ float n=1-fabsf(no(x,y,s+k)*2-1); n*=n; t+=a*n*p; p=fminf(1,n*1.6f); float nx=x*1.62f+y*1.18f; y=-x*1.18f+y*1.62f; x=nx; a*=.5f; } return t; }
static float ss(float a,float b,float x){ x=(x-a)/(b-a); x=x<0?0:x>1?1:x; return x*x*(3-2*x); }
int main(){
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ float x=1000+i*S, y=-3500+j*S; float wx=x+260*fbm(x/900,y/900,50,4), wy=y+260*fbm(x/900,y/900,70,4);
    float dc=hypotf(fmaxf(fmaxf(1150-wx,wx-3350),0),fmaxf(fmaxf(-1100-wy,wy-640),0));                 // city
    float ex=(wx-5650)/2150, ey=(wy+250)/1950, de=(sqrtf(ex*ex+ey*ey)-1)*2000; float d=fminf(dc,de);     // plain
    float m=ss(60,900,d), foot=ss(-250,350,d);
    float sea=fmaxf(ss(1500,1050,x),ss(-1250,-1750,y)*ss(3900,3300,x+.15f*(y+1500)));
    float r=ridge(wx/1250,wy/1250,7,7), big=.65f+.6f*(fbm(x/2600,y/2600,31,3)+.5f);
    float pl=9+16*fbm(x/700,y/700,90,5)*ss(150,700,fminf(dc,1e9)); if(dc<150) pl=pl*ss(0,150,dc)+6*(1-ss(0,150,dc));
    float t=pl+foot*(18+38*fbm(x/420,y/420,12,5))+m*(90+590*r*big);
    { static const float B[7][4]={{5350,470,150,70},{5050,-2020,200,95},{6330,720,160,80},{7330,-1230,280,125},{5700,230,90,50},{4330,-700,110,45},{7480,180,170,85}}; for(int k=0;k<7;k++){ float q=hypotf((x-B[k][0])*(k%2?1.f:.62f),(y-B[k][1])*(k%2?.62f:1.f))/B[k][2]; if(q>1.7f) continue; q+=.42f*fbm(x/210+k*9,y/210,410,5); t+=ss(1.02f,.74f,q)*B[k][3]*(.75f+.5f*ridge(x/230,y/230,99,4))+ss(1.35f,.8f,q)*B[k][3]*.28f; } }      // lone buttes
    h[j*W+i]=t*(1-sea)-22*sea; hard[j*W+i]=.35f+.65f*no(x/90,y/90,300)*no(x/260,y/260,301); }
  srand(5); const int N=2600000; for(int n=0;n<N;n++){ float px=(rand()/(float)RAND_MAX)*(W-3)+1, py=(rand()/(float)RAND_MAX)*(H-3)+1, dx=0,dy=0,sp=1,wt=1,sd=0;
    for(int k=0;k<70;k++){ int i=px,j=py; float u=px-i,q=py-j; float*c=h+j*W+i; float gx=((c[1]-c[0])*(1-q)+(c[W+1]-c[W])*q)/S, gy=((c[W]-c[0])*(1-u)+(c[W+1]-c[1])*u)/S, h0=(c[0]*(1-u)+c[1]*u)*(1-q)+(c[W]*(1-u)+c[W+1]*u)*q;
      dx=dx*.08f-gx*.92f; dy=dy*.08f-gy*.92f; float l=hypotf(dx,dy); if(l<1e-5f) break; dx/=l; dy/=l; float nx=px+dx, ny=py+dy; if(nx<1||ny<1||nx>=W-2||ny>=H-2) break;
      int a=nx,b=ny; float U=nx-a,Q=ny-b; float*e=h+b*W+a; float h1=(e[0]*(1-U)+e[1]*U)*(1-Q)+(e[W]*(1-U)+e[W+1]*U)*Q, dh=h1-h0; if(h0<0) break;
      float cap=fmaxf(-dh/S,.01f)*sp*wt*5.5f; if(sd>cap||dh>0){ float dep=dh>0?fminf(dh,sd):(sd-cap)*.25f; sd-=dep; c[0]+=dep*(1-u)*(1-q); c[1]+=dep*u*(1-q); c[W]+=dep*(1-u)*q; c[W+1]+=dep*u*q; }
      else { float er=fminf((cap-sd)*.30f,-dh)*(1.25f-hard[j*W+i]); sd+=er; for(int B=-1;B<=2;B++) for(int A=-1;A<=2;A++){ int X=i+A,Y=j+B; if(X<0||Y<0||X>=W||Y>=H) continue; float w=fmaxf(0,1.9f-hypotf(px-X,py-Y)); h[Y*W+X]-=er*w/7.2f; } }
      sp=sqrtf(fmaxf(0,sp*sp-dh*.25f)); if(sp>6) sp=6; wt*=.975f; px=nx; py=ny; } }
  // talus: nothing but rock stands steeper than ~48 degrees
  for(int it=0;it<14;it++) for(int j=1;j<H-1;j++) for(int i=1;i<W-1;i++){ float*c=h+j*W+i; int o[4]={1,-1,W,-W}; for(int k=0;k<4;k++){ float d=c[0]-c[o[k]], mx=S*(.85f+1.1f*hard[j*W+i]); if(d>mx){ float q=(d-mx)*.22f; c[0]-=q; c[o[k]]+=q; } } }
  FILE*f=fopen("alt.bin","wb"); fwrite(h,4,W*H,f); fclose(f); float mx=0; for(int i=0;i<W*H;i++) mx=fmaxf(mx,h[i]); printf("max %f\n",mx); }
