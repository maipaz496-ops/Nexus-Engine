"""Furniture, light and rooms of Nexus Park (used by gen_park_models.py).
Every face takes a tile of one 1024 x 1024 material atlas (timber, boucle, linen, leather, stone, slats, books, pictures, screens...) times a tint, and its light is ray traced here, at build time:
two numbers per vertex, daylight coming in through the glass and lamp light, stored in TEXCOORD_1 (the tint travels in TANGENT). The phone pays one texture read and no lighting; see nxInterior in nx_rooms.glsl."""
import math, contextlib, ctypes, os, subprocess, tempfile
import numpy as np, cv2
V = lambda *a: np.array(a, np.float64)
def unit(v): return v / max(1e-9, float(np.linalg.norm(v)))
hexc = lambda s: (np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)]) / 255.) ** 2.2
# ---------------------------------------------------------------- materials: tile of the atlas, metres per tile, tint
TILE = {k: i for i, k in enumerate(['oak', 'walnut', 'boucle', 'linen', 'leather', 'marble', 'nero', 'plaster', 'slats', 'steel', 'books', 'books2', 'leaf', 'flat', 'art', 'screens'])}
SCALE = dict(oak=1.4, walnut=1.4, boucle=.9, linen=.7, leather=1.2, marble=1.8, nero=1.8, plaster=2.4, slats=1.6, steel=1.2, leaf=1.)
PAL = dict(white='f2efe9', bone='e6ddcf', sand='cdbda3', greige='b3a899', grey='8f8f8d', stone='6f6d69', ink='23262b', black='141517', clay='b4674a', terracotta='c0603d', ochre='c79a45', sage='8c9a80', forest='2f4f41', navy='26364f', teal='2d6468', rose='d0a196', plum='5d3f52', brass='b08d57', red='a33a32', sky='88a6bd', leaf='5f8a4a', leaf2='3d6a3c', leaf3='86a663', glow='fff0d8', cool='eaf2ff')
def mat(name):
    """'tile', 'tile:colour' or just a colour (matt lacquer)"""
    t, _, c = name.partition(':')
    if t in PAL: t, c = 'flat', t
    return t, (hexc(PAL[c]) if c else V(1, 1, 1))
def _noise(n, lo, hi, beta, seed, aspect=1.):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; fy, fx = np.meshgrid(f, f, indexing='ij'); k = np.hypot(fx, fy * aspect); k[0, 0] = 1; a = np.where((k >= lo) & (k <= hi), k ** -beta, 0); a[0, 0] = 0; v = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real; return v / v.std()
def _sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def abstract(n, seed):
    """an original abstract painting"""
    r = np.random.default_rng(seed); k = [np.array(c, np.float32) for c in ((228,220,204), (188,96,62), (40,62,84), (206,162,84), (120,138,112), (212,166,152), (36,38,42), (92,120,138))]; r.shuffle(k); S = 4 * n; im = np.full((S, S, 3), k[0], np.float32); yy, xx = np.mgrid[0:S, 0:S] / S
    for i in range(5):
        q = seed % 4; c = k[1 + i]; x, y, s = r.uniform(.1, .9), r.uniform(.1, .9), r.uniform(.12, .34)
        if q == 0: m = np.hypot(xx - x, yy - y) < s
        elif q == 1: m = np.abs(yy - y - .08 * np.sin(xx * 6 + i * 2.1)) < s * .32
        elif q == 2: m = (np.hypot(xx - x, yy - 1 + .1 * i) < .75 - .13 * i)
        else: m = (np.abs(xx - x) < s * .8) & (np.abs(yy - y) < s * .55)
        im[m] = c * .96 + im[m] * .04
    im *= (1 + .035 * cv2.resize(_noise(256, 20, 120, 0, seed), (S, S)))[..., None]; return cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)
def palette(path):
    n = 256; A = np.zeros((4 * n, 4 * n, 3), np.float32); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); r = np.random.default_rng(3)
    def put(k, im): i = TILE[k]; A[i // 4 * n:i // 4 * n + n, i % 4 * n:i % 4 * n + n] = im
    t = lambda c, v: np.array(c, np.float32)[None, None] * v[..., None]; N = _noise
    for k, c, s in (('oak', (196, 160, 118), 1), ('walnut', (112, 78, 56), 2)): g = N(n, 6, 110, .5, s, 24); w = N(n, 1, 8, 1, s + 9, 7); put(k, t(c, 1 + .07 * g + .07 * w + .10 * np.sin((xx / n * 9 + w * .8) * 2 * np.pi) * .35))
    b = N(n, 14, 44, .2, 5); put('boucle', t((226, 224, 220), .88 + .13 * np.tanh(b) + .04 * N(n, 60, 120, 0, 6)))
    we = np.sin(xx * 2 * np.pi / 8) * np.sin(yy * 2 * np.pi / 8); put('linen', t((222, 221, 218), .93 + .06 * we + .05 * N(n, 4, 120, .4, 7, 8) + .04 * N(n, 4, 120, .4, 8, .12)))
    cr = np.abs(N(n, 8, 34, .3, 9)); put('leather', t((214, 212, 208), .90 + .09 * _sm(0, .5, cr) + .04 * N(n, 2, 8, 1, 10)))
    def stone(base, vein, seed, st): w = N(n, 1, 14, 2.2, seed); v = np.abs(np.sin((xx + yy) / n * np.pi + w * .5)); v2 = np.abs(np.sin((xx * 2 - yy) / n * np.pi + N(n, 1, 14, 2.2, seed + 1) * .45)); m = np.clip(_sm(.05, 0, v) * .9 + _sm(.035, 0, v2) * .4 + _sm(.35, 0, v) * .16, 0, 1)[..., None] * st; return t(base, 1 + .025 * N(n, 2, 20, .8, seed + 2)) * (1 - m) + np.array(vein, np.float32) * m
    put('marble', stone((232, 229, 223), (150, 146, 142), 11, .75)); put('nero', stone((52, 52, 56), (196, 190, 180), 14, .55)); put('plaster', t((226, 225, 222), 1 + .006 * N(n, 1, 12, 1, 17) + .012 * N(n, 40, 120, 0, 18)))
    im = np.zeros((n, n, 3), np.float32)
    for i in range(16): x = np.arange(16.); pr = _sm(3.5, 6, np.minimum(x + 2, 17 - x)) * (1.08 - .016 * x); g = np.roll(N(n, 6, 110, .5, 1, 24)[:, i * 16:i * 16 + 16], r.integers(n), 0); im[:, i * 16:i * 16 + 16] = np.array((186, 146, 102)) * (r.normal(1, .05) * (1 + .07 * g) * (.13 + .87 * pr[None]))[..., None]
    put('slats', im); put('steel', t((190, 192, 196), 1 + .035 * N(n, 8, 126, .2, 19, .03) + .03 * N(n, 1, 4, 1, 20)))
    bk = [(196, 84, 58), (38, 58, 82), (222, 214, 198), (210, 166, 84), (92, 112, 96), (54, 54, 58), (170, 178, 180), (128, 74, 64), (232, 230, 224), (66, 98, 108), (204, 150, 136)]
    for nm, dens in (('books', 0), ('books2', 1)):
        im = np.full((n, n, 3), 22., np.float32)
        for row in range(2):
            x = 0; y1 = 128 * (row + 1)
            while x < n:
                w = int(r.integers(7, 19)); hh = int(128 * r.uniform(.70, .99)); c = np.array(bk[r.integers(len(bk))], np.float32) * r.uniform(.85, 1.05); u = np.linspace(-1, 1, w); e = min(n, x + w); im[y1 - hh:y1, x:e] = (c[None] * (1 - .32 * u[:, None] ** 4))[None, :e - x]
                if w > 8:
                    a = y1 - hh + int(hh * r.uniform(.12, .3)); im[a:a + int(hh * r.uniform(.15, .4)), x + w // 2 - 1:min(e, x + w // 2 + 2)] = c * .45 + 130; im[y1 - 14:y1 - 11, x + 1:e - 1] = c * .5 + 110
                x += w + (1 if r.random() < .7 else 0)
        put(nm, im)
    u = np.abs(xx - n / 2) / (n / 2); vein = np.abs(((yy + u * 70) % 26) - 13) / 13; put('leaf', t((214, 220, 206), .72 + .30 * (yy / n) - .10 * _sm(.8, 1, vein) + .16 * _sm(.05, 0, u)))
    put('flat', t((255, 255, 255), .985 + .008 * N(n, 2, 60, .5, 23)))
    for i in range(4): A[3 * n + i // 2 * 128:3 * n + i // 2 * 128 + 128, 2 * n + i % 2 * 128:2 * n + i % 2 * 128 + 128] = abstract(128, 40 + i)
    for i in range(4):                                                                                                       # screens: chart, code, picture, menu
        s = np.zeros((128, 128, 3), np.float32) + np.array([(24, 32, 46), (22, 24, 30), (60, 96, 120), (30, 28, 26)][i]); q = np.random.default_rng(60 + i)
        if i == 0: [cv2.rectangle(s, (10 + k * 14, 116 - int(q.uniform(20, 80))), (19 + k * 14, 116), (96, 170, 210) if k % 3 else (236, 170, 90), -1) for k in range(8)]
        elif i == 1: [cv2.rectangle(s, (10 + 8 * int(q.integers(0, 3)), 8 + k * 8), (int(q.uniform(40, 118)), 11 + k * 8), [(120, 190, 160), (190, 160, 220), (200, 200, 205)][k % 3], -1) for k in range(14)]
        elif i == 2: s = cv2.resize(np.array([[(246, 190, 140), (240, 170, 130)], [(120, 130, 160), (90, 110, 150)], [(40, 60, 84), (34, 52, 74)]], np.float32), (128, 128), interpolation=cv2.INTER_CUBIC); cv2.circle(s, (84, 44), 11, (255, 236, 200), -1)
        else: [cv2.rectangle(s, (12, 14 + k * 17), (62 + int(q.integers(0, 24)), 20 + k * 17), (230, 214, 184), -1) is None or cv2.rectangle(s, (100, 14 + k * 17), (114, 20 + k * 17), (206, 150, 90), -1) for k in range(6)]
        A[3 * n + i // 2 * 128:3 * n + i // 2 * 128 + 128, 3 * n + i % 2 * 128:3 * n + i % 2 * 128 + 128] = s
    cv2.imwrite(path, np.clip(A, 0, 255).astype(np.uint8)[..., ::-1])
# ---------------------------------------------------------------- light: a small BVH ray tracer
CSRC = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}v3; typedef struct{float lo[3],hi[3]; int a,n;}node;
static v3 V(float x,float y,float z){v3 r={x,y,z};return r;} static v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} static v3 mad(v3 a,v3 b,float t){return V(a.x+b.x*t,a.y+b.y*t,a.z+b.z*t);}
static v3 cr(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static v3 nz(v3 a){float l=1.f/sqrtf(dt(a,a)+1e-20f);return V(a.x*l,a.y*l,a.z*l);}
static v3 *T; static int *id; static node *B; static int nb; static const float* cc; static int ax;
static int cmp(const void*a,const void*b){float d=cc[3**(int*)a+ax]-cc[3**(int*)b+ax];return d<0?-1:d>0;}
static void build(int me,int a,int n){ node* q=B+me; for(int k=0;k<3;k++){q->lo[k]=1e9;q->hi[k]=-1e9;} float cl[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};
  for(int i=a;i<a+n;i++){ const float* p=(float*)(T+3*id[i]); for(int j=0;j<9;j++){int k=j%3; if(p[j]<q->lo[k])q->lo[k]=p[j]; if(p[j]>q->hi[k])q->hi[k]=p[j];} for(int k=0;k<3;k++){float c=cc[3*id[i]+k]; if(c<cl[k])cl[k]=c; if(c>ch[k])ch[k]=c;} }
  if(n<=4){q->a=a;q->n=n;return;} ax=0; for(int k=1;k<3;k++) if(ch[k]-cl[k]>ch[ax]-cl[ax]) ax=k; qsort(id+a,n,sizeof(int),cmp); int l=nb; nb+=2; q->a=l;q->n=0; build(l,a,n/2); build(l+1,a+n/2,n-n/2); }
static float hit(v3 o,v3 d,float tm,int any,int* who,float* bu,float* bv){ int st[64],sp=0; st[sp++]=0; float ix=1/(fabsf(d.x)<1e-9f?1e-9f:d.x),iy=1/(fabsf(d.y)<1e-9f?1e-9f:d.y),iz=1/(fabsf(d.z)<1e-9f?1e-9f:d.z);
  while(sp){ node* q=B+st[--sp]; float a=(q->lo[0]-o.x)*ix,b=(q->hi[0]-o.x)*ix,t0=fminf(a,b),t1=fmaxf(a,b); a=(q->lo[1]-o.y)*iy;b=(q->hi[1]-o.y)*iy;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b)); a=(q->lo[2]-o.z)*iz;b=(q->hi[2]-o.z)*iz;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b)); if(t1<fmaxf(t0,0)||t0>tm) continue;
    if(!q->n){st[sp++]=q->a;st[sp++]=q->a+1;continue;}
    for(int i=q->a;i<q->a+q->n;i++){ v3*p=T+3*id[i]; v3 e1=sub(p[1],p[0]),e2=sub(p[2],p[0]),h=cr(d,e2); float det=dt(e1,h); if(fabsf(det)<1e-12f) continue; float f=1/det; v3 s=sub(o,p[0]); float u=f*dt(s,h); if(u<0||u>1) continue; v3 g=cr(s,e1); float v=f*dt(d,g); if(v<0||u+v>1) continue; float t=f*dt(e2,g); if(t>1e-4f&&t<tm){ tm=t; if(who)*who=id[i]; if(bu){*bu=u;*bv=v;} if(any) return t; } } }
  return tm; }
void scene(const float* tri,const float* cent,int nt){ free(T);free(id);free(B); T=malloc(nt*36); memcpy(T,tri,nt*36); id=malloc(nt*4); for(int i=0;i<nt;i++) id[i]=i; B=malloc(sizeof(node)*(2*nt+2)); cc=cent; nb=1; build(0,0,nt); }
static float amb=.30f; void ambient(float v){ amb=v; }
static float rn(unsigned* s){ *s^=*s<<13;*s^=*s>>17;*s^=*s<<5; return (*s&0xffffff)/16777216.f; }
// lamps: x y z hx hz power down(1 = shines downwards, 0 = all around)
static void shade(v3 p,v3 n,const float* L,int nl,int R,int S,unsigned* sd,float* day,float* lamp){ v3 t=nz(fabsf(n.y)<.9f?cr(V(0,1,0),n):cr(V(1,0,0),n)),b=cr(n,t); v3 o=mad(p,n,.012f); float D=0,A=0; float ro=sd?rn(sd):0.f,r2=sd?rn(sd):0.f;
  for(int i=0;i<R;i++){ float u=(i+.5f)/R,ph=6.2831853f*fmodf(i*.61803399f+ro,1.f); (void)r2; float r=sqrtf(u),c=sqrtf(1-u); v3 d=V(t.x*r*cosf(ph)+b.x*r*sinf(ph)+n.x*c,t.y*r*cosf(ph)+b.y*r*sinf(ph)+n.y*c,t.z*r*cosf(ph)+b.z*r*sinf(ph)+n.z*c);
    float h=hit(o,d,60,0,0,0,0); if(h>=60) { D+=d.y>-.02f?1.f:.42f; A+=.35f; } else { float q=h/2.2f; A+=q>1?1:sqrtf(q); D+=.10f*(h>6?1:h/6); } }
  *day=D/R; float E=0; for(int l=0;l<nl;l++){ const float* q=L+7*l; v3 c=V(q[0],q[1],q[2]); v3 e=sub(c,p); float d2=dt(e,e); if(q[5]/(d2+.3f)<.012f) continue; float a=0; for(int s=0;s<S;s++){ float j=sd?rn(sd):.5f,k=sd?rn(sd):.5f; float u=((s+j)/S*2-1)*q[3],w=((s*.618f-(int)(s*.618f))+k/S)*2-1; v3 g=sub(V(q[0]+u,q[1],q[2]+w*q[4]),o); float m2=dt(g,g),m=sqrtf(m2); g=V(g.x/m,g.y/m,g.z/m); float co=dt(g,n); if(co<=0) continue; float em=q[6]>.5f?fmaxf(.0f,g.y):.35f; if(em<=0) continue; if(m>.1f&&hit(o,g,m-.06f,1,0,0,0)<m-.06f) continue; a+=co*em/(m2+.35f); } E+=q[5]*a/S; }
  *lamp=E+amb*A/R; }
void bake(const float* P,const float* N,int nv,const float* L,int nl,int R,int S,float* out){
#pragma omp parallel for schedule(dynamic,256)
  for(int i=0;i<nv;i++) shade(V(P[3*i],P[3*i+1],P[3*i+2]),V(N[3*i],N[3*i+1],N[3*i+2]),L,nl,R,S,0,out+2*i,out+2*i+1); }
// picture of a room through its open front: camera on the axis at distance D
void room(const float* N,const float* UV,const float* tint,const float* glow,const unsigned char* tex,int ts,const float* L,int nl,float W,float H,float D,int Q,int spp,float* out){
#pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<Q;y++){ unsigned sd=y*7919+13; for(int x=0;x<Q;x++){ float c[3]={0,0,0}; for(int s=0;s<spp;s++){ float px=((x+rn(&sd))/Q-.5f)*W,py=(.5f-(y+rn(&sd))/Q)*H+H*.5f; v3 o=V(0,H*.5f,D),d=nz(sub(V(px,py,0),o)); o=mad(o,d,(D-.001f)/-d.z*1.f); int w=-1; float u,v; float t=hit(o,d,40,0,&w,&u,&v); if(w<0) continue; const float* n=N+9*w; float a=1-u-v; v3 nn=nz(V(n[0]*a+n[3]*u+n[6]*v,n[1]*a+n[4]*u+n[7]*v,n[2]*a+n[5]*u+n[8]*v)); if(dt(nn,d)>0) nn=V(-nn.x,-nn.y,-nn.z);
      const float* q=UV+6*w; float tu=q[0]*a+q[2]*u+q[4]*v,tv=q[1]*a+q[3]*u+q[5]*v; const unsigned char* e=tex+3*(((int)(tv*ts)%ts)*ts+((int)(tu*ts)%ts)); float dl,ll; if(glow[w]>0) dl=0,ll=glow[w]; else shade(mad(o,d,t),nn,L,nl,12,2,&sd,&dl,&ll); float g=dl*.55f+ll; for(int k=0;k<3;k++) c[k]+=powf(e[k]/255.f,2.2f)*tint[3*w+k]*g*(k==0?1.f:k==1?.985f:.95f); }
    for(int k=0;k<3;k++) out[3*(y*Q+x)+k]=c[k]/spp; } } }
'''
_L = None
def tracer():
    global _L
    if _L is None:
        d = tempfile.mkdtemp(); open(d + '/t.c', 'w').write(CSRC); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', d + '/t.c', '-o', d + '/t.so', '-lm']); _L = ctypes.CDLL(d + '/t.so')
    return _L
fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
PAD = 5 / 256
class Kit:
    def __init__(s, seed=1): s.f = []; s.st = [(V(0, 0, 0), 0.)]; s.r = np.random.default_rng(seed); s.solids = []; s.lamps = []; s.amb = .30; s.lift = 0.; s.up = []
    @contextlib.contextmanager
    def at(s, x, y, z, yaw=0.):
        o, a = s.st[-1]; c, q = math.cos(a), math.sin(a); s.st.append((o + V(x * c + z * q, y, -x * q + z * c), a + yaw))
        try: yield s
        finally: s.st.pop()
    def d(s, p): a = s.st[-1][1]; c, q = math.cos(a), math.sin(a); return V(p[0] * c + p[2] * q, p[1], -p[0] * q + p[2] * c)
    def w(s, p): return s.st[-1][0] + s.d(p)
    def lamp(s, x, y, z, hx, hz, power, down=1): c = s.w(V(x, y, z)); h = np.abs(s.d(V(hx, 0, hz))); s.lamps.append((*c, h[0], h[2], power, down))
    def quad(s, m, P, N=None, glow=0, sub=None):
        """corners counter-clockwise seen from the front; N: 4 smooth normals; sub: rectangle inside the tile (pictures, screens)"""
        t, tint = mat(m); P = [np.asarray(p, float) for p in P]; lu = (np.linalg.norm(P[1] - P[0]) + np.linalg.norm(P[2] - P[3])) / 2; lv = (np.linalg.norm(P[3] - P[0]) + np.linalg.norm(P[2] - P[1])) / 2
        if sub is None and t != 'flat' and t[:5] != 'books':
            S = SCALE.get(t, 1.) * 1.7; a, b = math.ceil(lu / S - .01), math.ceil(lv / S - .01)
            if a * b > 1 and N is None:
                L = lambda u, v: (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v
                for i in range(a):
                    for j in range(b): s.quad(m, [L(i / a, j / b), L((i + 1) / a, j / b), L((i + 1) / a, (j + 1) / b), L(i / a, (j + 1) / b)], None, glow)
                return
        n = np.cross(P[2] - P[0], P[3] - P[1]); n = unit(n); NN = [s.d(unit(x)) for x in N] if N is not None else [s.d(n)] * 4
        if sub: x0, x1, y0, y1 = sub
        elif t == 'flat': x0, x1, y0, y1 = .3, .5, .3, .5
        elif t[:5] == 'books': k = min(1., lu / 1.0) ; x0 = s.r.uniform(0, 1 - k); x1 = x0 + k; r = s.r.integers(2); y0, y1 = r * .5 + .01, r * .5 + .495
        else: S = SCALE.get(t, 1.); a, b = min(1., lu / S), min(1., lv / S); x0 = s.r.uniform(0, 1 - a) if t != 'slats' else 0.; y0 = s.r.uniform(0, 1 - b); x1, y1 = x0 + a, y0 + b
        uv = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
        if t in ('oak', 'walnut') and lu > lv: S = SCALE[t]; a, b = min(1., lv / S), min(1., lu / S); x0 = s.r.uniform(0, 1 - a); y0 = s.r.uniform(0, 1 - b); uv = [(x0, y0 + b), (x0, y0), (x0 + a, y0), (x0 + a, y0 + b)]                      # grain runs along the piece
        i = TILE[t]; uv = [((i % 4 + PAD + u * (1 - 2 * PAD)) / 4, (i // 4 + PAD + v * (1 - 2 * PAD)) / 4) for u, v in uv]; s.up.append(s.lift); s.f.append(([s.w(p) for p in P], NN, tint, uv, glow))
    def both(s, m, P, N=None, **k): s.quad(m, P, N, **k); s.quad(m, [P[0], P[3], P[2], P[1]], None if N is None else [-N[0], -N[3], -N[2], -N[1]], **k)
    def box(s, m, x0, x1, y0, y1, z0, z1, faces='xXzZY', glow=0, top=None):
        a = V
        for f, P in dict(Z=[a(x0,y0,z1),a(x1,y0,z1),a(x1,y1,z1),a(x0,y1,z1)], z=[a(x1,y0,z0),a(x0,y0,z0),a(x0,y1,z0),a(x1,y1,z0)], x=[a(x0,y0,z0),a(x0,y0,z1),a(x0,y1,z1),a(x0,y1,z0)], X=[a(x1,y0,z1),a(x1,y0,z0),a(x1,y1,z0),a(x1,y1,z1)],
                         Y=[a(x0,y1,z1),a(x1,y1,z1),a(x1,y1,z0),a(x0,y1,z0)], y=[a(x0,y0,z0),a(x1,y0,z0),a(x1,y0,z1),a(x0,y0,z1)]).items():
            if f in faces: s.quad(top if top and f == 'Y' else m, P, None, glow)
    def rbox(s, m, x0, x1, y0, y1, z0, z1, r=.06, back=True):
        """cushion: box with rounded top and upright edges (smooth normals)"""
        r = min(r, (x1 - x0) / 2.01, (z1 - z0) / 2.01, y1 - y0); X = [(x0 + r, z1), (x1 - r, z1), (x1, z1 - r), (x1, z0 + r), (x1 - r, z0), (x0 + r, z0), (x0, z0 + r), (x0, z1 - r)]; n = [V(0,0,1), V(0,0,1), V(1,0,0), V(1,0,0), V(0,0,-1), V(0,0,-1), V(-1,0,0), V(-1,0,0)]; I = [(min(max(x, x0 + r), x1 - r), min(max(z, z0 + r), z1 - r)) for x, z in X]; U = V(0, 1, 0)
        for i in range(8):
            j = (i + 1) % 8
            if not back and i in (3, 4, 5): continue
            a, b = X[i], X[j]; s.quad(m, [V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1 - r, b[1]), V(a[0], y1 - r, a[1])], [n[i], n[j], n[j], n[i]]); c, e = I[i], I[j]; s.quad(m, [V(a[0], y1 - r, a[1]), V(b[0], y1 - r, b[1]), V(e[0], y1, e[1]), V(c[0], y1, c[1])], [n[i], n[j], U, U])
        s.quad(m, [V(x0 + r, y1, z1 - r), V(x1 - r, y1, z1 - r), V(x1 - r, y1, z0 + r), V(x0 + r, y1, z0 + r)])
    def ring(s, m, prof, n=10, a0=0., a1=2 * math.pi, glow=0, sx=1., sz=1., cap=True, inside=False):
        """lathe: prof = [(radius, y), ...] from bottom to top"""
        A = np.linspace(a0, a1, n + 1); C = lambda r, y, t: V(r * math.cos(t) * sx, y, -r * math.sin(t) * sz); nr = []
        for i in range(len(prof)):
            p, q = prof[max(i - 1, 0)], prof[min(i + 1, len(prof) - 1)]; d = V(q[1] - p[1], p[0] - q[0], 0); nr.append(unit(d) if np.linalg.norm(d) > 1e-6 else V(1, 0, 0))
        nn = lambda i, t: V(nr[i][0] * math.cos(t), nr[i][1], -nr[i][0] * math.sin(t)) * (-1 if inside else 1)
        for i in range(len(prof) - 1):
            for t, u in zip(A, A[1:]):
                (r0, y0), (r1, y1) = prof[i], prof[i + 1]; P = [C(r0, y0, t), C(r0, y0, u), C(r1, y1, u), C(r1, y1, t)]; N = [nn(i, t), nn(i, u), nn(i + 1, u), nn(i + 1, t)]; s.quad(m, P if not inside else [P[1], P[0], P[3], P[2]], N if not inside else [N[1], N[0], N[3], N[2]], glow)
        r, y = prof[-1]
        if cap and r > .004 and a1 - a0 > 6.2: P = [C(r, y, t) for t in A[:-1]]; [s.quad(m, [P[0], P[2 * i + 1], P[2 * i + 2], P[(2 * i + 3) % n] if 2 * i + 3 < n else P[0]], None, glow) for i in range((n - 1) // 2)]
    def cyl(s, m, r, y0, y1, n=10, **k): s.ring(m, [(r, y0), (r, y1)], n, **k)
    def tube(s, m, pts, r=.014, n=3, glow=0):
        P = [np.asarray(p, float) for p in pts]; R = []
        for i, p in enumerate(P): d = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); x = unit(np.cross(d, V(.31, .2, .93) if abs(d[2]) < .9 else V(1, .1, 0))); y = np.cross(d, x); R.append([(p + (x * math.cos(t) + y * math.sin(t)) * r, x * math.cos(t) + y * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n])
        for a, b in zip(R, R[1:]):
            for i in range(n): j = (i + 1) % n; s.quad(m, [a[i][0], a[j][0], b[j][0], b[i][0]], [a[i][1], a[j][1], b[j][1], b[i][1]], glow)
    def solid(s, x0, x1, h, z0, z1):
        P = [s.w(V(x, 0, z)) for x in (x0, x1) for z in (z0, z1)]; X = [p[0] for p in P]; Z = [p[2] for p in P]; y = s.st[-1][0][1]; s.solids.append((min(X), max(X), y, y + h, min(Z), max(Z)))
    # ---------------------------------------------------------------- furniture (front looks to +z)
    def rug(s, w, d, c='linen:bone', e='linen:greige'): y = .012; s.quad(e, [V(-w/2, y, d/2), V(w/2, y, d/2), V(w/2, y, -d/2), V(-w/2, y, -d/2)]); b = .10; s.quad(c, [V(-w/2+b, y+.006, d/2-b), V(w/2-b, y+.006, d/2-b), V(w/2-b, y+.006, -d/2+b), V(-w/2+b, y+.006, -d/2+b)])
    def roundrug(s, r, c='linen:sage'): s.ring(c, [(r, .004), (r - .02, .014)], 16)
    def sofa(s, c='boucle:bone', w=2.4, n=2, pillow='linen:clay'):
        s.box('black', -w/2 + .1, w/2 - .1, 0, .10, -.40, .36, 'xXZz'); s.rbox(c, -w/2, w/2, .10, .30, -.48, .46, .05); u = (w - .5) / n
        for i in range(n): x = -w/2 + .25 + i * u; s.rbox(c, x + .005, x + u - .005, .29, .46, -.22, .47, .07, False); s.rbox(c, x + .005, x + u - .005, .44, .80, -.40, -.16, .09)
        s.rbox(c, -w/2, w/2, .29, .70, -.50, -.34, .06); s.rbox(c, -w/2, -w/2 + .25, .29, .60, -.48, .46, .08); s.rbox(c, w/2 - .25, w/2, .29, .60, -.48, .46, .08)
        if pillow:
            with s.at(-w/2 + .52, .46, -.10, .35): s.rbox(pillow, -.22, .22, 0, .40, -.07, .07, .07)
    def pouf(s, c='boucle:clay', r=.36): s.ring(c, [(r * .86, .02), (r, .12), (r, .32), (r * .86, .42), (r * .5, .445)], 10)
    def lounge(s, c='leather:clay'):
        """shell armchair on a thin frame"""
        A = np.linspace(-.35, math.pi + .35, 8); s.ring(c, [(.34, .20), (.40, .40), (.43, .74)], 7, -.35, math.pi + .35, cap=False); s.ring(c, [(.33, .74), (.30, .40)][::-1], 7, -.35, math.pi + .35, cap=False, inside=True)
        for a, b in zip(A, A[1:]): C = lambda r, y, t: V(r * math.cos(t), y, -r * math.sin(t)); s.quad(c, [C(.43, .74, a), C(.43, .74, b), C(.33, .745, b), C(.33, .745, a)], [V(0, 1, 0)] * 4)
        s.rbox(c, -.30, .30, .24, .44, -.26, .36, .08); [s.tube('black', [V(x, 0, z), V(x * .7, .24, z * .7)], .012) for x in (-.32, .32) for z in (-.28, .30)]
    def chair(s, c='oak', seat=None):
        s.rbox(seat or c, -.21, .21, .42, .475, -.20, .22, .03); A = np.linspace(math.pi * .18, math.pi * .82, 5); C = lambda r, y, t: V(r * math.cos(t), y, .02 - r * math.sin(t))
        for a, b in zip(A, A[1:]): s.both(c, [C(.235, .62, a), C(.235, .62, b), C(.25, .82, b), C(.25, .82, a)], [V(math.cos(a), .1, -math.sin(a)), V(math.cos(b), .1, -math.sin(b)), V(math.cos(b), .1, -math.sin(b)), V(math.cos(a), .1, -math.sin(a))])
        [s.tube('black', [V(x * 1.1, 0, z * 1.1), V(x, .43 if z > 0 else .72, z)], .013) for x in (-.19, .19) for z in (-.19, .18)]
    def stool(s, c='leather:clay', h=.66): s.ring(c, [(.17, h), (.185, h + .03), (.16, h + .07)], 8); s.tube('black', [V(0, .02, 0), V(0, h, 0)], .02); s.ring('black', [(.18, 0), (.17, .02)], 8)
    def roundtable(s, r=.45, h=.74, top='marble', leg='black', n=14): s.ring(top, [(r - .015, h - .035), (r, h - .015), (r - .01, h)], n); s.ring(leg, [(.21 * r / .45, 0), (.05, .06), (.035, .2), (.035, h - .03)], 8, cap=False)
    def cafeset(s, c='walnut', seat='leather:clay', n=2, top='marble'):
        s.roundtable(.38, .74, top)
        for i in range(n): a = i * 2 * math.pi / n + .5; (m := s.at(.62 * math.sin(a), 0, .62 * math.cos(a), a + math.pi)).__enter__(); s.chair(c, seat); m.__exit__(None, None, None)
        s.cyl('white', .035, .74, .81, 6); s.solid(-.62, .62, .8, -.62, .62)
    def longtable(s, w=2.4, d=.95, h=.75, top='oak', chairs=3, c='black', seat='leather:sand'):
        s.rbox(top, -w/2, w/2, h - .05, h, -d/2, d/2, .025); [s.box('black', x - .03, x + .03, 0, h - .05, -d * .36, d * .36, 'xXzZ') for x in (-w * .36, w * .36)]
        for i in range(chairs):
            x = -w/2 + (i + .5) * w / chairs
            with s.at(x, 0, -d/2 - .18): s.chair(c, seat)
            with s.at(x, 0, d/2 + .18, math.pi): s.chair(c, seat)
        s.vase(0, h, 0); s.solid(-w/2, w/2, h, -d/2 - .3, d/2 + .3)
    def vase(s, x=0, y=0, z=0, c='clay', k=1.): (m := s.at(x, y, z)).__enter__(); s.ring(c, [(.05 * k, 0), (.085 * k, .07 * k), (.04 * k, .19 * k), (.04 * k, .25 * k)], 6, cap=False); m.__exit__(None, None, None)
    def coffee(s, a='nero', b='walnut'): s.ring(a, [(.36, .02), (.38, .30), (.37, .33)], 14); (m := s.at(.52, 0, .22)).__enter__(); s.ring(b, [(.24, .0), (.25, .42), (.24, .44)], 12); m.__exit__(None, None, None); s.box('terracotta', -.18, .06, .33, .36, -.10, .08); s.box('bone', -.16, .05, .36, .385, -.09, .06)
    def plant(s, h=1.8, seed=0, pot='plaster:bone', n=12):
        """tall plant: arching blades on a slim pot"""
        r = np.random.default_rng(seed + 5); k = min(1., .55 + h * .22); s.ring(pot, [(.15 * k, 0), (.21 * k, .20), (.22 * k, .42)], 8, cap=False); s.ring('black', [(.21 * k, .37), (.01, .38)], 6, cap=False); top = h - .4
        for i in range(n):
            a = i * 2.39996 + r.uniform(-.2, .2); q = (i + .5) / n; l = top * (1.05 - .55 * q * r.uniform(.7, 1.1)); o = h * (.10 + .34 * q); d = V(math.cos(a), 0, math.sin(a)); side = V(-d[2], 0, d[0]); wd = (.045 + .03 * h) * r.uniform(.8, 1.2); b = V(0, .37, 0) + d * .04; P = [b, b + d * o * .28 + V(0, l * .55, 0), b + d * o * .72 + V(0, l * .92, 0), b + d * o * 1.25 + V(0, l * (.95 - .30 * q), 0)]; W = [.14, 1., .85, .06]; c = 'leaf:' + ('leaf', 'leaf2', 'leaf3')[int(r.integers(3))]
            for j in range(3): Q = [P[j] - side * wd * W[j], P[j] + side * wd * W[j], P[j + 1] + side * wd * W[j + 1], P[j + 1] - side * wd * W[j + 1]]; m = unit(d * .5 + V(0, .85, 0)); s.quad(c, Q, [m] * 4, sub=(0, 1, 1 - (j + 1) / 3, 1 - j / 3)); s.quad(c, [Q[1], Q[0], Q[3], Q[2]], [-m * .2 + d] * 4, sub=(0, 1, 1 - (j + 1) / 3, 1 - j / 3))
    def tree(s, h=3.4, seed=0):
        """indoor olive tree in a stone tub"""
        r = np.random.default_rng(seed + 90); s.ring('plaster:stone', [(.32, 0), (.42, .45), (.43, .5)], 12, cap=False); s.ring('black', [(.42, .45), (.01, .46)], 8, cap=False); s.tube('walnut', [V(0, .4, 0), V(.05, h * .35, .02), V(-.02, h * .58, 0)], .045, 5)
        for i in range(84):
            v = unit(r.normal(0, 1, 3)); p = V(0, h * .74, 0) + v * V(.78, .66, .78) * r.uniform(.45, 1); u = unit(np.cross(v, r.normal(0, 1, 3))); t = unit(np.cross(v, u) + v * .5); a = r.uniform(.15, .22); Q = [p, p + u * a * .36 + t * a * .8, p + t * a * 1.9, p - u * a * .36 + t * a * .8]; c = 'leaf:' + ('sage', 'leaf2', 'leaf')[i % 3]; s.both(c, Q, [unit(v + V(0, .4, 0))] * 4, sub=(.1, .9, .1, .9))
        s.solid(-.42, .42, .5, -.42, .42)
    def shelf(s, w=2.4, h=2.3, d=.32, seed=0, board='oak', rows=5, back=None):
        r = np.random.default_rng(seed); [s.box('black', x - .012, x + .012, 0, h, z - .012, z + .012, 'xXZ') for x in (-w/2, w/2) for z in (d/2 - .015,)]; [s.box('black', x - .012, x + .012, 0, h, -d/2, -d/2 + .025, 'xXz') for x in (-w/2, w/2)]
        if back: s.quad(back, [V(-w/2, .1, -d/2), V(w/2, .1, -d/2), V(w/2, h, -d/2), V(-w/2, h, -d/2)])
        s.quad('black', [V(w/2, 0, -d/2 - .004), V(-w/2, 0, -d/2 - .004), V(-w/2, h, -d/2 - .004), V(w/2, h, -d/2 - .004)]) if back else None; g = (h - .12) / rows
        for i in range(rows + 1): y = .10 + i * g; s.box(board, -w/2, w/2, y - .028, y, -d/2, d/2, ('ZYy' if back else 'ZYyz') if i else 'ZY')
        for i in range(rows):
            y = .10 + i * g; x = -w/2 + .05
            while x < w/2 - .22:
                q = r.random(); L = min(r.uniform(.5, 1.0), w/2 - .04 - x)
                if q < .72: hh = g * r.uniform(.66, .84); s.box('books' if r.random() < .5 else 'books2', x, x + L, y, y + hh, -d/2 + .06, d/2 - .05, 'Z' if back else 'Zz'); s.box('bone', x, x + L, y, y + hh, -d/2 + .06, d/2 - .05, 'xXY')
                elif q < .82: s.vase(x + .12, y, 0, ('clay', 'forest', 'bone', 'ink')[int(r.integers(4))], min(1.1, g * 2.6)); L = .26
                elif q < .9: s.box(('ochre', 'rose', 'sky')[int(r.integers(3))], x, x + .24, y, y + .05, -.1, .1); s.box('bone', x + .02, x + .23, y + .05, y + .09, -.09, .09); L = .3
                x += L + r.uniform(.02, .12)
        s.solid(-w/2, w/2, h, -d/2, d/2)
    def strip(s, L, y, drop=.0, power=1., axis='x'):
        """linear lamp"""
        a = V(1, 0, 0) if axis == 'x' else V(0, 0, 1); hx, hz = (L / 2, .035) if axis == 'x' else (.035, L / 2); s.box('black', -hx, hx, y - .07, y, -hz, hz, 'xXzZ'); s.box('glow', -hx, hx, y - .072, y - .07, -hz, hz, 'y', 1.5); s.lamp(0, y - .1, 0, hx, hz, power)
        if drop: [s.tube('black', [a * k * L * .4 + V(0, y, 0), a * k * L * .4 + V(0, y + drop, 0)], .005) for k in (-1, 1)]
    def halo(s, r, y, top, power=2.4, n=18):
        """ring lamp hanging on three wires"""
        s.ring('black', [(r, y), (r, y + .06)], n, cap=False); s.ring('glow', [(r - .05, y + .055), (r - .05, y)][::-1], n, cap=False, inside=True, glow=1.4); A = np.linspace(0, 2 * math.pi, n + 1); C = lambda q, t: V(q * math.cos(t), y, -q * math.sin(t))
        for a, b in zip(A, A[1:]): s.quad('glow', [C(r, b), C(r, a), C(r - .05, a), C(r - .05, b)], None, 1.5)
        [s.tube('black', [C(r - .02, t), V(0, top, 0)], .004) for t in (0, 2.09, 4.19)]; s.lamp(0, y - .06, 0, r * .75, r * .75, power)
    def pendant(s, y, top, c='terracotta', r=.20, power=1.2): s.tube('black', [V(0, y + .2, 0), V(0, top, 0)], .005); s.ring(c, [(r, y), (r * .82, y + .13), (.04, y + .22)], 10, cap=False); s.ring('glow', [(r * .92, y + .012), (.01, y + .02)], 8, cap=False, inside=True, glow=1.5); s.lamp(0, y - .03, 0, r * .6, r * .6, power)
    def floorlamp(s, c='brass'): s.ring('black', [(.15, 0), (.14, .02)], 10); s.tube(c, [V(0, 0, 0), V(0, 1.45, 0), V(.10, 1.66, 0), V(.32, 1.70, 0)], .011); (m := s.at(.34, 1.52, 0)).__enter__(); s.ring('glow', [(.02, 0), (.11, .05), (.13, .12), (.09, .20), (.01, .23)], 10, cap=False, glow=1.25); m.__exit__(None, None, None); s.lamp(.34, 1.62, 0, .1, .1, .55, 0)
    def art(s, w, h, y=1.6, seed=0, frame='oak'):
        i = seed % 4; b = .03; s.box(frame, -w/2 - b, w/2 + b, y - h/2 - b, y + h/2 + b, 0, .045, 'xXyY'); z = .045; f = [(-w/2 - b, -w/2), (w/2, w/2 + b)]
        [s.quad(frame, [V(x0, y - h/2 - b, z), V(x1, y - h/2 - b, z), V(x1, y + h/2 + b, z), V(x0, y + h/2 + b, z)]) for x0, x1 in f]; [s.quad(frame, [V(-w/2, y0, z), V(w/2, y0, z), V(w/2, y1, z), V(-w/2, y1, z)]) for y0, y1 in ((y - h/2 - b, y - h/2), (y + h/2, y + h/2 + b))]
        a, c = (min(1, w / h) * .47, min(1, h / w) * .47); x0 = i % 2 * .5 + .25; y0 = i // 2 * .5 + .25; s.quad('art', [V(-w/2, y - h/2, .025), V(w/2, y - h/2, .025), V(w/2, y + h/2, .025), V(-w/2, y + h/2, .025)], sub=(x0 - a / 2, x0 + a / 2, y0 - c / 2, y0 + c / 2))
    def screen(s, w, h, y, i, z=0., curve=0.):
        x0, y0 = i % 2 * .5 + .01, i // 2 * .5 + .01; s.box('black', -w/2 - .015, w/2 + .015, y - .015, y + h + .015, z - .03, z, 'xXzYy'); s.quad('black', [V(-w/2 - .015, y - .015, z), V(w/2 + .015, y - .015, z), V(w/2 + .015, y + h + .015, z), V(-w/2 - .015, y + h + .015, z)]); s.quad('screens', [V(-w/2, y, z + .006), V(w/2, y, z + .006), V(w/2, y + h, z + .006), V(-w/2, y + h, z + .006)], None, .95, (x0, x0 + .48, y0, y0 + .48))
    def sculpture(s, seed=0):
        r = np.random.default_rng(seed + 3); s.box('plaster:white', -.32, .32, 0, .85, -.32, .32); s.quad('black', [V(-.32, .006, .33), V(.32, .006, .33), V(.32, .006, -.33), V(-.32, .006, -.33)]); c = ('marble', 'plaster:clay', 'steel:brass', 'nero', 'plaster:sage')[seed % 5]; ph = r.uniform(0, 6); P = [(.05 + .19 * abs(math.sin(q * math.pi * (1.5 + seed % 2) + .35)) * (1 - .35 * q), .85 + q * .95) for q in np.linspace(0, 1, 11)]; s.ring(c, P, 12, sx=1., sz=.62); s.solid(-.32, .32, 1.8, -.32, .32)
    def arch(s, c='plaster:clay'):
        """gallery piece: two nested arches"""
        for R, w, z in ((1.1, .30, 0.), (.62, .24, .12)):
            A = np.linspace(0, math.pi, 13); C = lambda q, t, zz: V(q * math.cos(t), .9 * R + q * math.sin(t), zz)
            for a, b in zip(A, A[1:]):
                o, i = R, R - w; d = .17
                s.quad(c, [C(i, a, z + d), C(o, a, z + d), C(o, b, z + d), C(i, b, z + d)]); s.quad(c, [C(o, a, z - d), C(i, a, z - d), C(i, b, z - d), C(o, b, z - d)]); n = lambda t, k: V(k * math.cos(t), k * math.sin(t), 0); s.quad(c, [C(o, a, z + d), C(o, a, z - d), C(o, b, z - d), C(o, b, z + d)], [n(a, 1), n(a, 1), n(b, 1), n(b, 1)]); s.quad(c, [C(i, a, z - d), C(i, a, z + d), C(i, b, z + d), C(i, b, z - d)], [n(a, -1), n(a, -1), n(b, -1), n(b, -1)])
            for x in (-R, R - w): s.box(c, x, x + w, 0, .9 * R, z - .17, z + .17, 'xXzZ')
        s.solid(-1.1, 1.1, 2.2, -.2, .3)
    def reception(s, w=4.2, front='nero', top='oak'):
        """curved desk: stone front, timber top, a line of light under it"""
        R = w * .78; t0 = math.asin(w / 2 / R); A = np.linspace(-t0, t0, 11); C = lambda q, y, t: V(q * math.sin(t), y, q * math.cos(t) - R + .45); n = lambda t: V(math.sin(t), 0, math.cos(t))
        for a, b in zip(A, A[1:]):
            N = [n(a), n(b), n(b), n(a)]; s.quad(front, [C(R, .09, a), C(R, .09, b), C(R, 1.02, b), C(R, 1.02, a)], N); s.quad('glow', [C(R - .05, .03, a), C(R - .05, .03, b), C(R - .05, .09, b), C(R - .05, .09, a)], N, 1.3); s.quad(top, [C(R + .06, 1.03, a), C(R + .06, 1.03, b), C(R + .06, 1.09, b), C(R + .06, 1.09, a)], N); s.quad(top, [C(R + .06, 1.09, a), C(R + .06, 1.09, b), C(R - .42, 1.09, b), C(R - .42, 1.09, a)], [V(0, 1, 0)] * 4); s.quad(top, [C(R - .42, .0, b), C(R - .42, 0, a), C(R - .42, 1.09, a), C(R - .42, 1.09, b)], [-n(b), -n(a), -n(a), -n(b)])
        for t in (-t0, t0): s.quad(front, [C(R if t > 0 else R - .42, 0, t), C(R - .42 if t > 0 else R, 0, t), C(R - .42 if t > 0 else R, 1.03, t), C(R if t > 0 else R - .42, 1.03, t)])
        for x in (-w * .22, w * .22):
            with s.at(x, 0, .0, math.pi): s.screen(.52, .30, 1.16, 0 if x < 0 else 1)
        s.vase(0, 1.09, .15, 'bone', 1.5); s.solid(-w/2, w/2, 1.1, -.55, .5)
    def elevator(s, h=2.5):
        s.box('nero', -1.0, 1.0, 0, h + .35, 0, .03, 'xXYZ'); s.box('glow', -.72, .72, h, h + .025, .03, .045, 'Zy', 1.3); [s.box('glow', x, x + .02, 0, h, .03, .045, 'Z' + f, 1.3) for x, f in ((-.72, 'X'), (.70, 'x'))]
        for a, b in ((-.70, -.004), (.004, .70)): s.box('steel', a, b, .01, h, .03, .05, 'xXZ')
        s.box('black', .80, .90, 1.05, 1.35, .03, .045, 'xXyYZ'); s.box('cool', .835, .865, 1.22, 1.25, .045, .048, 'Z', 1.4); s.box('cool', -.05, .05, h + .12, h + .18, .03, .035, 'Z', 1.4)
    def turnstile(s): s.rbox('steel', -.10, .10, 0, .98, -.65, .65, .04); s.box('black', -.07, .07, .981, .986, .20, .55, 'Y'); s.box('cool', -.04, .04, .987, .99, .30, .44, 'Y', 1.4); s.box('steel:sky', .10, .60, .30, .95, -.012, .012, 'zZY'); s.solid(-.12, .12, 1., -.65, .65)
    def treadmill(s):
        """curved manual treadmill"""
        Z = np.linspace(-.85, .85, 8); y = lambda z: .20 + .17 * (z / .85) ** 2
        for a, b in zip(Z, Z[1:]):
            s.quad('leather:stone', [V(-.27, y(a), a), V(-.27, y(b), b), V(.27, y(b), b), V(.27, y(a), a)], [V(0, 1, 0)] * 4)
            for x in (-.36, .27): s.quad('black', [V(x, y(a) + .04, a), V(x, y(b) + .04, b), V(x + .09, y(b) + .04, b), V(x + .09, y(a) + .04, a)]); s.quad('black', [V(x, .06, a), V(x, .06, b), V(x, y(b) + .04, b), V(x, y(a) + .04, a)]); s.quad('black', [V(x + .09, .06, b), V(x + .09, .06, a), V(x + .09, y(a) + .04, a), V(x + .09, y(b) + .04, b)])
        [s.tube('steel', [V(x, .3, .60), V(x, 1.10, .74), V(x, 1.12, .25)], .02, 4) for x in (-.33, .33)]; (m := s.at(0, 0, .72, math.pi)).__enter__(); s.screen(.42, .24, 1.12, 0); m.__exit__(None, None, None); s.tube('steel', [V(-.33, 1.1, .74), V(.33, 1.1, .74)], .02, 4)
    def bike(s): s.box('black', -.25, .25, 0, .05, -.5, -.42); s.box('black', -.25, .25, 0, .05, .42, .5); s.box('black', -.04, .04, .03, .07, -.46, .46); s.tube('ink', [V(0, .05, -.1), V(0, .62, -.2), V(0, .86, -.24)], .03, 4); s.tube('ink', [V(0, .3, 0), V(0, .55, .38), V(0, 1.02, .46)], .03, 4); s.rbox('leather:black', -.10, .10, .86, .93, -.38, -.08, .03); s.tube('black', [V(-.22, 1.04, .30), V(-.18, 1.04, .48), V(.18, 1.04, .48), V(.22, 1.04, .30)], .016); (m := s.at(0, .34, .42)).__enter__(); [s.quad('steel', [V(sx * .03, .26 * math.sin(a), .26 * math.cos(a)), V(sx * .03, .26 * math.sin(a + sx * -1.047), .26 * math.cos(a + sx * -1.047)), V(sx * .03, .26 * math.sin(a + sx * -2.094), .26 * math.cos(a + sx * -2.094)), V(sx * .03, 0, 0)]) for sx in (-1, 1) for a in (0, 2.094, 4.189)]; m.__exit__(None, None, None); (m := s.at(0, 0, .50, math.pi)).__enter__(); s.screen(.30, .20, 1.12, 0); m.__exit__(None, None, None)
    def weights(s):
        [s.box('black', x, x + .05, 0, .95, -.22, .22) for x in (-1.1, 1.05)]
        for j, y in enumerate((.38, .78)):
            s.quad('steel:stone', [V(-1.05, y, .24), V(1.05, y, .24), V(1.05, y + .06, -.16), V(-1.05, y + .06, -.16)]); s.quad('black', [V(-1.05, y - .05, .24), V(1.05, y - .05, .24), V(1.05, y, .24), V(-1.05, y, .24)]); s.quad('black', [V(1.05, y - .05, -.16), V(-1.05, y - .05, -.16), V(-1.05, y + .06, -.16), V(1.05, y + .06, -.16)])
            for i in range(8): x = -.92 + i * .262; q = .055 + .006 * i; s.box('ink', x - q, x + q, y + .03, y + .03 + 2 * q, .10, .20); s.box('steel', x - .016, x + .016, y + .07, y + .10, -.02, .10, 'Y'); s.box('ink', x - q, x + q, y + .05, y + .05 + 2 * q, -.12, -.02, 'xXzY')
        s.solid(-1.1, 1.1, 1, -.25, .25)
    def bench(s, c='leather:ink'): s.rbox(c, -.16, .16, .40, .50, -.65, .65, .04); [s.box('black', -.22, .22, 0, .04, z - .03, z + .03) or s.box('black', -.03, .03, .04, .40, z - .03, z + .03, 'xXzZ') for z in (-.45, .45)]
    def desk(s, top='oak', i=1):
        s.rbox(top, -.80, .80, .70, .735, -.38, .38, .02); [s.box('black', x - .035, x + .035, .04, .70, -.03, .05, 'xXzZ') or s.box('black', x - .035, x + .035, 0, .04, -.34, .34) for x in (-.62, .62)]; (m := s.at(0, 0, .16, math.pi)).__enter__(); s.screen(.78, .34, .86, i); m.__exit__(None, None, None); s.box('black', -.03, .03, .735, .90, .17, .20, 'xXzZ'); s.box('grey', -.22, .22, .735, .748, -.16, -.03); s.cyl('clay', .035, .735, .83, 6) if i else None
        with s.at(0, 0, -.72): s.taskchair()
    def taskchair(s, c='linen:stone'): s.rbox(c, -.24, .24, .43, .51, -.22, .24, .05); A = np.linspace(math.pi * .22, math.pi * .78, 4); C = lambda r, y, t: V(r * math.cos(t) * .82, y, .02 - r * math.sin(t)); [s.both(c, [C(.27, .58, a), C(.27, .58, b), C(.31, 1.05, b), C(.31, 1.05, a)]) for a, b in zip(A, A[1:])]; s.tube('black', [V(0, .08, 0), V(0, .43, 0)], .025); [s.tube('black', [V(0, .10, 0), V(.27 * math.cos(a), .04, .27 * math.sin(a))], .016) for a in np.arange(5) * 1.2566]; s.tube('black', [V(0, .46, -.2), V(0, .75, -.27)], .02)
    def rack(s, seed=0, w=1.7):
        """clothes rail: garments with shoulders and hem"""
        r = np.random.default_rng(seed); s.tube('steel:brass', [V(-w/2, 0, 0), V(-w/2, 1.55, 0), V(w/2, 1.55, 0), V(w/2, 0, 0)], .014, 4); [s.box('black', x - .02, x + .02, 0, .02, -.26, .26) for x in (-w/2, w/2)]; k = ['linen:navy', 'boucle:bone', 'linen:clay', 'linen:ink', 'linen:rose', 'linen:sage', 'leather:ochre', 'linen:white', 'linen:forest']; x = -w/2 + .10; g = k[int(r.integers(len(k)))]
        while x < w/2 - .10:
            if r.random() < .4: g = k[int(r.integers(len(k)))]
            t = r.uniform(.022, .04); l = r.uniform(.62, 1.05); q = r.uniform(.24, .30); Y = [1.50, 1.42, 1.44 - l]; Z = [.05, .20, q]
            for a in (0, 1):
                for sx in (-1, 1): P = [V(x + sx * t, Y[a + 1], sx * -Z[a + 1]), V(x + sx * t, Y[a + 1], sx * Z[a + 1]), V(x + sx * t, Y[a], sx * Z[a]), V(x + sx * t, Y[a], sx * -Z[a])]; s.quad(g, [P[1], P[0], P[3], P[2]])
                s.quad(g, [V(x - t, Y[a + 1], Z[a + 1]), V(x + t, Y[a + 1], Z[a + 1]), V(x + t, Y[a], Z[a]), V(x - t, Y[a], Z[a])]); s.quad(g, [V(x + t, Y[a + 1], -Z[a + 1]), V(x - t, Y[a + 1], -Z[a + 1]), V(x - t, Y[a], -Z[a]), V(x + t, Y[a], -Z[a])])
            x += t * 2 + r.uniform(.035, .08)
        s.solid(-w/2, w/2, 1.5, -.28, .28)
    def folded(s, seed=0):
        r = np.random.default_rng(seed); s.rbox('oak', -.95, .95, .72, .78, -.45, .45, .02); s.box('nero', -.6, .6, 0, .72, -.25, .25, 'xXzZ'); k = ['linen:navy', 'linen:bone', 'linen:clay', 'linen:rose', 'linen:sage', 'linen:white', 'linen:greige']
        for i in range(4):
            c = k[int(r.integers(len(k)))]
            for j in range(int(r.integers(2, 4))): x = -.70 + i * .47 + r.uniform(-.01, .01); s.box(c if j % 2 else k[int(r.integers(len(k)))], x - .16, x + .16, .78 + j * .065, .840 + j * .065, -.13, .15)
        s.solid(-.95, .95, .8, -.45, .45)
    def shoe(s, x, y, c):
        s.box('white', x - .05, x + .05, y, y + .03, -.02, .20, 'xXZ'); q = [(-.045, .045, .20, .055), (-.045, .045, .11, .095), (-.04, .04, .04, .15), (-.036, .036, -.02, .16)]
        for (a, b, z, h), (e, f, w, g) in zip(q, q[1:]): s.quad(c, [V(x + a, y + h, z), V(x + b, y + h, z), V(x + f, y + g, w), V(x + e, y + g, w)]); s.quad(c, [V(x + b, y + .03, z), V(x + f, y + .03, w), V(x + f, y + g, w), V(x + b, y + h, z)]); s.quad(c, [V(x + e, y + .03, w), V(x + a, y + .03, z), V(x + a, y + h, z), V(x + e, y + g, w)])
        s.quad(c, [V(x - .045, y + .03, .20), V(x + .045, y + .03, .20), V(x + .045, y + .055, .20), V(x - .045, y + .055, .20)])
    def shoewall(s, w=3.4, h=2.3, seed=0):
        r = np.random.default_rng(seed); s.box('slats', -w/2, w/2, 0, h, -.10, -.06, 'xXYZz'); k = ['bone', 'ink', 'clay', 'sage', 'white', 'ochre', 'navy']
        for i in range(4):
            y = .42 + i * .48; s.box('oak', -w/2 + .08, w/2 - .08, y - .03, y, -.06, .24, 'xXyYZ'); s.box('glow', -w/2 + .1, w/2 - .1, y - .034, y - .031, .16, .19, 'y', 1.4)
            for j in range(6):
                if r.random() < .82: x = -w/2 + .42 + j * (w - .84) / 5; c = k[int(r.integers(len(k)))]; s.shoe(x, y, 'leather:' + c)
        s.solid(-w/2, w/2, h, -.12, .25)
    def counter(s, w=4.4):
        s.box('slats', -w/2, w/2, .08, .98, -.40, .34, 'xXZz'); s.box('black', -w/2 + .05, w/2 - .05, 0, .08, -.35, .28, 'xXzZ'); s.rbox('marble', -w/2 - .04, w/2 + .04, .98, 1.04, -.44, .42, .02); s.box('glow', -w/2, w/2, .945, .96, .341, .345, 'Z', 1.2); s.lamp(0, .93, .42, w * .45, .02, .35)
        with s.at(-w * .28, 1.04, -.08): s.rbox('steel', -.42, .42, .06, .44, -.24, .22, .05); s.box('black', -.36, .36, .10, .24, .22, .225, 'Z'); [s.cyl('black', .028, .14, .20, 6) for _ in (0,)]; [s.cyl('white', .035, .44, .50, 6) for _ in (0,)]
        s.box('black', w * .06, w * .36, 1.04, 1.07, -.22, .26); s.box('steel:sky', w * .06, w * .36, 1.36, 1.38, -.22, .26, 'xXzZYy'); [s.box('black', x, x + .015, 1.07, 1.36, z, z + .015, 'xXzZ') for x in (w * .06, w * .36 - .015) for z in (-.22, .245)]
        for i in range(6): (m := s.at(w * .06 + .14 + i * (w * .3 - .26) / 5, 1.07, .06 * (-1) ** i)).__enter__(); s.ring(('ochre', 'clay', 'sand')[i % 3], [(.05, 0), (.065, .04), (.03, .08)], 6); m.__exit__(None, None, None)
        s.solid(-w/2, w/2, 1.1, -.44, .42)
    def bar_back(s, w=4.4, seed=0):
        s.box('nero', -w/2, w/2, 0, 2.7, -.08, -.02, 'xXYZz'); r = np.random.default_rng(seed)
        for y in (1.4, 2.0):
            s.box('oak', -w/2 + .15, w/2 - .15, y - .035, y, -.02, .22, 'xXyYZ'); s.box('glow', -w/2 + .2, w/2 - .2, y - .04, y - .036, .0, .03, 'y', 1.5)
            for i in range(9): x = -w/2 + .4 + i * (w - .8) / 8; q = r.random(); (m := s.at(x + r.uniform(-.08, .08), y, .10)).__enter__(); s.ring(('forest', 'clay', 'ochre', 'ink', 'white')[int(r.integers(5))], [(.038, 0), (.038, .18), (.013, .24), (.013, .30)] if q < .6 else [(.05, 0), (.055, .14)], 6); m.__exit__(None, None, None)
        s.box('walnut', -w/2, w/2, 0, .9, -.02, .40, 'xXZ', top='marble'); s.rbox('marble', -w/2, w/2, .9, .94, -.02, .43, .015, False); s.solid(-w/2, w/2, 2.7, -.1, .43)
    def bed(s, c='linen:sage'): s.rbox('walnut', -.95, .95, .08, .28, -1.0, 1.05, .04); s.rbox('linen:white', -.88, .88, .26, .50, -.95, 1.0, .08); s.rbox(c, -.93, .93, .30, .56, -.25, 1.03, .09); s.rbox('boucle:greige', -1.15, 1.15, .1, 1.15, -1.14, -1.0, .06); [s.rbox('linen:white', x, x + .72, .48, .66, -.92, -.48, .08) for x in (-.78, .06)]; s.rbox('linen:clay', -.30, .30, .54, .74, -.52, -.36, .07)
    def tvwall(s, w=1.7, i=2): s.rbox('walnut', -w * .72, w * .72, .22, .52, -.20, .22, .03); s.screen(w, w * .56, .80, i, -.16); s.vase(w * .58, .52, 0, 'clay', 1.2); s.box('glow', -w * .72, w * .72, .19, .20, -.1, .1, 'yZ', 1.2)
    def kitchen(s, w=2.8, c='sage'):
        s.box(c, -w/2, w/2, .08, .88, -.30, .28, 'xXZ'); s.rbox('marble', -w/2, w/2, .88, .92, -.30, .32, .015, False); s.quad('marble', [V(-w/2, .92, -.29), V(w/2, .92, -.29), V(w/2, 1.52, -.29), V(-w/2, 1.52, -.29)]); s.box('oak', -w/2, w/2, 1.52, 2.35, -.30, .06, 'xXyZ'); s.box('glow', -w/2, w/2, 1.505, 1.52, -.06, .0, 'yZ', 1.4); s.lamp(0, 1.48, 0, w * .45, .03, .5); [s.box('black', x, x + .008, .10, .86, .281, .283, 'Z') for x in np.arange(-w/2 + .6, w/2 - .1, .6)]; s.box('black', -.32, .32, .921, .926, -.18, .18, 'Y'); s.tube('steel:brass', [V(w * .3, .92, -.2), V(w * .3, 1.2, -.2), V(w * .3, 1.24, -.05), V(w * .3, 1.16, 0)], .012, 4); s.vase(-w * .36, .92, .02, 'clay', .9)
    def slatwall(s, w, h, led=True): s.quad('slats', [V(-w/2, .0, .05), V(w/2, 0, .05), V(w/2, h, .05), V(-w/2, h, .05)]); s.box('walnut', -w/2, w/2, 0, h, 0, .05, 'xXY'); [s.box('glow', x - .012, x + .012, .1, h - .1, .051, .056, 'Z', 1.3) for x in (-w/2 + .03, w/2 - .03)] if led else None
    # ---------------------------------------------------------------- light
    def arrays(s): return np.array([f[0] for f in s.f], np.float32), np.array([f[1] for f in s.f], np.float32)
    def _scene(s, extra=()):
        P, N = s.arrays(); Q = np.concatenate([P, np.array(extra, np.float32).reshape(-1, 4, 3)]) if len(extra) else P; g = np.array([f[4] > 0 for f in s.f] + [False] * len(extra)); Q = Q[~g]; s._t = np.ascontiguousarray(Q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3), np.float32); s._c = np.ascontiguousarray(s._t.mean(1), np.float32); tracer().ambient(ctypes.c_float(s.amb)); tracer().scene(fp(s._t), fp(s._c), len(s._t)); return P, N
    def light(s, P, N, rays=96, soft=4, lift=0.):
        """P, N: (quads, 4, 3) -> (quads, 4, 2) daylight, lamp light; corners are pulled slightly inwards so that touching faces do not turn black"""
        P = np.asarray(P, np.float32); N = np.asarray(N, np.float32); c = P.mean(1, keepdims=True); q = P + (c - P) * np.minimum(.12, .03 / np.maximum(np.linalg.norm(c - P, axis=2, keepdims=True), 1e-4)); q = q + N * np.float32(lift); A = np.ascontiguousarray(q.reshape(-1, 3), np.float32); B = np.ascontiguousarray(N.reshape(-1, 3), np.float32); _, u, inv = np.unique(np.round(np.concatenate([A * 200, B * 40], 1)), axis=0, return_index=True, return_inverse=True); A, B = np.ascontiguousarray(A[u]), np.ascontiguousarray(B[u]); L = np.ascontiguousarray(np.array(s.lamps, np.float32).reshape(-1, 7)); o = np.zeros((len(A), 2), np.float32); tracer().bake(fp(A), fp(B), len(A), fp(L), len(L), rays, soft, fp(o)); return o[inv.reshape(-1)].reshape(-1, 4, 2)
    def bake(s, me, name, extra=()):
        """writes the faces with their light into part `name` of a Mesh; extra: occluders that are drawn elsewhere (the floor)"""
        P, N = s._scene(extra); T = s.light(P, N, lift=np.array(s.up, np.float32)[:, None, None]); q = me.part(name); q.setdefault('l', [])
        for i, (p, n, tint, uv, glow) in enumerate(s.f):
            b = len(q['p'])
            for k in range(4): q['p'].append(p[k]); q['n'].append(n[k]); q['t'].append((*tint, 1.)); q['u'].append(uv[k]); q['l'].append((0.004, glow) if glow else (max(.004, float(T[i, k, 0])), max(.004, tone(float(T[i, k, 1])))))
            q['i'] += [b, b + 1, b + 2, b, b + 2, b + 3]
def tone(x): return x / (1 + .22 * x) * 1.1
# ---------------------------------------------------------------- 16 rooms behind the upper windows: 3 m wide, 3 m high, 4.5 m deep, ray traced as pictures in perspective
W, H, D = 3., 3., 4.5
def rooms():
    out = []
    def room(f, wall='plaster:white', floor='oak', back=None, lamp='halo', power=2.0):
        k = Kit(len(out) + 1); a = V; X = W / 2; n = 4
        for i in range(n):
            z0, z1 = -D * i / n, -D * (i + 1) / n
            for j in range(3): x0, x1 = -X + j, -X + j + 1; k.quad(floor, [a(x0, 0, z0), a(x1, 0, z0), a(x1, 0, z1), a(x0, 0, z1)]); k.quad('plaster:white', [a(x0, H, z1), a(x1, H, z1), a(x1, H, z0), a(x0, H, z0)])
            k.quad(wall, [a(-X, 0, z0), a(-X, 0, z1), a(-X, H, z1), a(-X, H, z0)]); k.quad(wall, [a(X, 0, z1), a(X, 0, z0), a(X, H, z0), a(X, H, z1)])
        k.quad(back or wall, [a(-X, 0, -D), a(X, 0, -D), a(X, H, -D), a(-X, H, -D)]); k.box('white', -X, X, 0, .08, -D, -D + .015, 'ZY'); f(k)
        with k.at(0, 0, -2.3):
            if lamp == 'halo': k.halo(.42, 2.45, H, power)
            elif lamp == 'strip': k.strip(2.2, 2.75, .25, power)
            elif lamp: k.pendant(2.05, H, lamp, .24, power)
        k.lamp(0, 2.9, -1.0, 1.2, .5, 1.2); out.append(k)
    def put(k, x, z, fn, *a, yaw=0., y=0., **q):
        with k.at(x, y, z, yaw): fn(*a, **q)
    def living(c, a, p='linen:clay'):
        def f(k): put(k, 0, -2.2, k.rug, 2.5, 2.1); put(k, 0, -3.75, k.sofa, c, 2.1, 2, p); put(k, -.15, -2.5, k.coffee); put(k, 0, -D, k.art, 1.2, .9, y=0, seed=a) ; put(k, 1.12, -2.6, k.plant, 1.9, a); put(k, -1.25, -3.9, k.floorlamp)
        return f
    def tvroom(k): put(k, 0, -D + .06, k.slatwall, 2.9, 2.9); put(k, 0, -4.15, k.tvwall, 1.75, 2); put(k, 0, -2.2, k.rug, 2.3, 1.7, 'linen:sage'); put(k, -.85, -2.0, k.lounge, 'leather:clay', yaw=2.6); put(k, 1.15, -3.6, k.plant, 2., 3)
    def bedroom(c, a):
        def f(k): put(k, 0, -3.35, k.bed, c); put(k, 0, -D, k.art, 1.1, .7, 1.95, a); put(k, 1.25, -4.1, k.floorlamp); put(k, 0, -1.7, k.rug, 2.2, 1.2, 'linen:greige'); put(k, -1.28, -4.0, k.roundtable, .2, .5, 'oak'); put(k, -1.2, -1.6, k.plant, 1.5, a)
        return f
    def kitchen(c):
        def f(k): put(k, 0, -4.18, k.kitchen, 2.95, c); put(k, 0, -2.4, k.box, 'nero', -.8, .8, 0, .88, -.3, .3); put(k, 0, -2.4, k.rbox, 'marble', -.9, .9, .88, .93, -.4, .4, .02); [put(k, x, -1.8, k.stool, 'leather:clay') for x in (-.5, .5)]; put(k, .3, -2.4, k.vase, 0, .93, 0, 'clay', 1.5)
        return f
    def dining(k): put(k, 0, -2.5, k.longtable, 1.7, .9, .75, 'walnut', 2, 'oak', 'boucle:bone'); put(k, 0, -4.28, k.shelf, 2.7, 1.1, .3, 6, 'oak', 2); put(k, 0, -D, k.art, 1.5, .9, 2.0, 1)
    def office(k): put(k, -.4, -3.1, k.desk, 'oak', 1, yaw=math.pi); put(k, .9, -4.3, k.shelf, 1.1, 2.5, .3, 7, 'walnut', 6, 'plaster:stone'); put(k, -1.2, -4.1, k.plant, 1.8, 8); put(k, -.45, -D, k.art, .9, .9, 1.9, 3)
    def office2(k): [put(k, x, z, k.desk, 'white', i, yaw=math.pi) for i, (x, z) in enumerate(((-.72, -1.8), (.75, -1.8)))]; [put(k, x, -3.6, k.desk, 'white', 1, yaw=math.pi) for x in (-.72, .75)]; put(k, 1.25, -4.2, k.plant, 2., 4)
    def meeting(k): put(k, 0, -2.6, k.longtable, 2.1, .95, .75, 'oak', 3, 'black', 'linen:stone'); put(k, 0, -D + .2, k.screen, 1.9, 1.05, 1.05, 0)
    def library(k): put(k, 0, -4.3, k.shelf, 2.9, 2.8, .32, 11, 'walnut', 7, 'plaster:stone'); put(k, -1.32, -2.7, k.shelf, 2.2, 2.8, .3, 12, 'walnut', 7, 'plaster:stone', yaw=math.pi/2); put(k, .55, -2.7, k.lounge, 'leather:ochre', yaw=-.5); put(k, 1.15, -3.5, k.floorlamp); put(k, .4, -2.5, k.roundrug, 1.0, 'linen:clay')
    def gym(k): put(k, -.75, -2.7, k.treadmill, yaw=math.pi); put(k, .55, -2.6, k.bike, yaw=math.pi); put(k, 0, -4.2, k.weights)
    def garden(k): [put(k, x, z, k.plant, h, i) for i, (x, z, h) in enumerate(((-1.1, -4, 2.5), (-.35, -4.2, 2.0), (.55, -4.1, 2.6), (1.2, -3.2, 1.7), (-1.2, -2.7, 1.5)))]; put(k, .1, -2.7, k.lounge, 'boucle:bone', yaw=.4); put(k, 0, -2.6, k.roundrug, 1.1)
    def studio(k): put(k, -.8, -D, k.art, 1.1, 1.1, 1.7, 0); put(k, .7, -D, k.art, .9, 1.3, 1.7, 2); put(k, .9, -2.9, k.sculpture, 1); put(k, -.8, -2.6, k.roundtable, .45, .74, 'oak'); put(k, -.8, -3.3, k.stool)
    def nook(k): put(k, 0, -D + .05, k.slatwall, 2.9, 2.95, False); put(k, 0, -3.7, k.sofa, 'leather:forest', 2.2, 2, 'linen:ochre'); put(k, 0, -2.3, k.roundrug, 1.05, 'linen:bone'); put(k, 0, -2.4, k.coffee, 'marble', 'oak'); put(k, 1.2, -3.4, k.plant, 2.1, 6)
    room(living('boucle:bone', 1)); room(bedroom('linen:sage', 2), back='plaster:rose', lamp='bone'); room(kitchen('sage'), floor='marble', lamp='clay'); room(office, 'plaster:bone', lamp='strip'); room(tvroom, 'plaster:greige'); room(living('leather:clay', 3, 'linen:bone'), back='plaster:forest', lamp='brass'); room(library, 'plaster:bone', 'walnut'); room(dining, back='plaster:terracotta', lamp='white')
    room(office2, floor='plaster:grey', lamp='strip', power=2.6); room(bedroom('linen:navy', 0), back='slats'); room(meeting, floor='plaster:grey', back='slats', lamp='strip'); room(kitchen('ink'), 'plaster:bone', lamp='brass'); room(gym, 'plaster:grey', 'leather:stone', lamp='strip', power=2.6); room(garden, floor='marble', back='plaster:sand'); room(studio, floor='plaster:greige', lamp='strip'); room(nook, 'plaster:sand')
    return out
def render_rooms(path, pal, raster, MeshT):
    import hashlib; key = hashlib.md5(open(os.path.abspath(__file__), 'rb').read().split(b'# ---------------------------------------------------------------- walk-in')[0]).hexdigest()      # two minutes of ray tracing: only when furniture or rooms changed
    if os.path.isfile(path) and os.path.isfile(path + '.key') and open(path + '.key').read() == key: return
    S = 256; Q = 288; atlas = np.zeros((S * 4, S * 4, 3), np.uint8); tx = np.ascontiguousarray(cv2.imread(pal)[..., ::-1])
    for i, k in enumerate(rooms()):
        k._scene(); f = [q for q in k.f if q[4] <= 0] + [q for q in k.f if q[4] > 0]; k.f = f; P, N = k.arrays(); t = np.ascontiguousarray(P[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3)); c = np.ascontiguousarray(t.mean(1)); tracer().scene(fp(t), fp(c), len(t)); k._t = t; k._c = c
        n = np.ascontiguousarray(N[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 9)); uv = np.ascontiguousarray(np.array([q[3] for q in f], np.float32)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 6)); ti = np.ascontiguousarray(np.repeat(np.array([q[2] for q in f], np.float32), 2, 0)); g = np.ascontiguousarray(np.repeat(np.array([q[4] for q in f], np.float32), 2)); L = np.ascontiguousarray(np.array(k.lamps, np.float32)); o = np.zeros((Q, Q, 3), np.float32)
        F = ctypes.c_float; tracer().room(fp(n), fp(uv), fp(ti), fp(g), tx.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)), tx.shape[0], fp(L), len(L), F(W), F(H), F(D), Q, 4, fp(o)); im = cv2.resize(o, (S, S), interpolation=cv2.INTER_AREA); im = im * 2.0; im = im / (1 + .55 * im) * 1.35; atlas[i // 4 * S:i // 4 * S + S, i % 4 * S:i % 4 * S + S] = (np.clip(im, 0, 1) ** (1 / 2.2) * 255)
    cv2.imwrite(path, atlas[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93]); open(path + '.key', 'w').write(key)
# ---------------------------------------------------------------- walk-in ground floors
STRIP = (4.5, 3.6)                                                                                                            # ceiling lamps stand on this world grid (x, z): the polished floors mirror the same grid in the shader
def ground_floor(k, x0, x1, z0, z1, h, side, theme, sides):
    """furnishes the storey x0..x1, z0..z1 (floor at the current height)"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; w, d = x1 - x0, z1 - z0; cw, cd = w * .23, d * .23; n = lambda L, s: max(1, round(L / s))
    k.amb = .62; core = dict(torre='plaster:greige', oficina='plaster:forest', loft='plaster:terracotta', gym='plaster:stone', tienda='plaster:sand', museo='plaster:white')[theme]; ceil = dict(loft='plaster:greige', gym='plaster:grey').get(theme, 'plaster:white')
    gx = np.linspace(x0, x1, n(w, 2.6) + 1); gz = np.linspace(z0, z1, n(d, 2.6) + 1); hid = lambda a, b, c, e: a > cx - cw + .01 and b < cx + cw - .01 and c > cz - cd + .01 and e < cz + cd - .01
    U = V(0, -1, 0); k.lift = .16
    for a, b in zip(gx, gx[1:]):
        for c, e in zip(gz, gz[1:]):
            if not hid(a, b, c, e): k.quad(ceil, [V(a, h, c), V(b, h, c), V(b, h, e), V(a, h, e)], [U] * 4)
    for iz in range(int(math.ceil((z0 + 1.2) / STRIP[1])), int((z1 - 1.2) / STRIP[1]) + 1):
        for ix in range(int(math.ceil((x0 + 2) / STRIP[0])), int((x1 - 2) / STRIP[0]) + 1):
            a, c = ix * STRIP[0], iz * STRIP[1]
            if abs(a - cx) < cw + 1.7 and abs(c - cz) < cd + .3: continue
            with k.at(a, 0, c): k.strip(3.0, h, 0, 1.75 * (h / 4.6))
    vy = [0, .5, h * .36, h * .68, h - .4, h]; k.lift = .42
    def wall(m, P, L, dr, nn):
        for a, b in zip(np.linspace(0, L, n(L, 1.9) + 1), np.linspace(0, L, n(L, 1.9) + 1)[1:]):
            for u, v in zip(vy, vy[1:]): k.quad(m, [P + dr * a + V(0, u, 0), P + dr * b + V(0, u, 0), P + dr * b + V(0, v, 0), P + dr * a + V(0, v, 0)], [nn] * 4)
    wall(core, V(cx - cw, 0, cz + cd), 2 * cw, V(1, 0, 0), V(0, 0, 1)); wall(core, V(cx + cw, 0, cz - cd), 2 * cw, V(-1, 0, 0), V(0, 0, -1)); wall(core, V(cx - cw, 0, cz - cd), 2 * cd, V(0, 0, 1), V(-1, 0, 0)); wall(core, V(cx + cw, 0, cz + cd), 2 * cd, V(0, 0, -1), V(1, 0, 0)); k.solid(cx - cw, cx + cw, h, cz - cd, cz + cd); k.lift = 0.
    def cluster(name, seed):
        r = np.random.default_rng(seed); q = seed % 4
        def put(x, z, fn, *a, yaw=0., **o):
            with k.at(x, 0, z, yaw): fn(*a, **o)
        if name == 'lounge':
            c, p, ch = [('boucle:bone', 'linen:clay', 'leather:clay'), ('leather:clay', 'linen:bone', 'boucle:bone'), ('linen:sage', 'linen:ochre', 'leather:sand'), ('linen:navy', 'linen:sand', 'boucle:sand')][q]; put(0, .1, k.rug, 4.0, 3.0); put(0, -1.25, k.sofa, c, 2.6, 2, p); put(0, .1, k.coffee); put(-1.65, .5, k.lounge, ch, yaw=1.9); put(1.75, .35, k.lounge, ch, yaw=-1.8); put(1.85, -1.5, k.plant, 2.3, seed); put(-1.75, -1.45, k.floorlamp); k.solid(-1.4, 1.4, .8, -1.8, -.8); k.solid(-.4, .8, .45, -.3, .6)
        elif name == 'cafe': put(-1.3, .5, k.cafeset, 'oak', 'leather:clay'); put(1.3, .5, k.cafeset, 'oak', 'leather:forest'); put(0, -1.6, k.longtable, 1.7, .8, .75, 'oak', 1, 'oak', 'leather:sand'); [put(x, .5, k.pendant, min(3.3, h - .9), h, ('clay', 'forest')[x > 0], .22, .9) for x in (-1.3, 1.3)]
        elif name == 'barra':
            put(0, -.2, k.counter, 4.6); put(0, -2.0, k.bar_back, 4.6, seed); [put(x, .75, k.stool) for x in (-1.6, -.6, .4, 1.4)]; [put(x, -.1, k.pendant, min(3.2, h - 1.), h, 'brass', .17, .9) for x in (-1.5, 0, 1.5)]
        elif name == 'libros': put(-1.3, -.1, k.shelf, 2.2, 2.0, .34, seed, 'oak', 4); put(1.3, -.1, k.shelf, 2.2, 2.0, .34, seed + 1, 'oak', 4); put(-.1, -1.75, k.shelf, 3.0, 2.0, .34, seed + 2, 'oak', 4); put(-.5, 1.3, k.lounge, 'leather:ochre', yaw=2.8); put(.6, 1.35, k.lounge, 'boucle:bone', yaw=3.4); put(0, 1.4, k.roundrug, 1.3, 'linen:clay')
        elif name == 'oficina': [put(x, z, k.desk, 'oak', i % 2, yaw=y) for i, (x, z, y) in enumerate(((-.9, -.48, 0), (.9, -.48, 0), (-.9, .48, math.pi), (.9, .48, math.pi)))]; put(2.2, 0, k.plant, 2.0, seed); k.solid(-1.75, 1.75, .8, -.9, .9)
        elif name == 'reunion': put(0, 0, k.rug, 4.2, 3.2, 'linen:greige', 'linen:stone'); put(0, 0, k.longtable, 3.0, 1.1, .75, 'walnut', 3, 'black', 'linen:sage'); put(0, 0, k.halo, .8, min(3.5, h - .8), h, 2.2)
        elif name == 'cintas': [put(x, 0, k.treadmill) for x in (-1.5, -.3, .9)]; put(2.0, .1, k.bike); k.solid(-1.95, 2.3, 1.2, -.9, .85)
        elif name == 'pesas': put(0, -.9, k.weights); put(-.9, .7, k.bench); put(.1, .7, k.bench); put(1.5, .7, k.box, 'leather:sage', -.33, .33, 0, .018, -.9, .9); k.solid(-1.1, .3, .5, .05, 1.35)
        elif name == 'ropa': put(-1.2, .6, k.rack, seed); put(1.2, .6, k.rack, seed + 1); put(0, -1.1, k.folded, seed); put(2.0, -1.2, k.plant, 1.9, seed)
        elif name == 'zapatos': put(0, -1.2, k.shoewall, 3.4, 2.3, seed); put(-.6, .6, k.pouf, 'boucle:clay'); put(.4, .8, k.pouf, 'boucle:bone', .46); put(0, .5, k.roundrug, 1.4, 'linen:sand')
        elif name == 'cuadros':
            k.box('plaster:white', -2.1, 2.1, 0, 3.4, -.14, .14); k.solid(-2.1, 2.1, 3.4, -.14, .14); put(-1.0, .14, k.art, 1.3, 1.6, 1.75, seed, 'black'); put(1.0, .14, k.art, 1.5, 1.2, 1.75, seed + 1, 'black'); put(0, -.14, k.art, 2.6, 1.9, 1.75, seed + 2, 'black', yaw=math.pi)
            for z in (1.5, -1.5): k.lamp(0, 3.9, z, .9, .05, 2.2); [put(x, z, k.cyl, 'black', .05, 3.85, 4.1, 6) for x in (-.8, .8)]; k.box('black', -1.6, 1.6, 4.1, 4.13, z - .02, z + .02, 'xXzZyY')
        elif name == 'escultura': put(-1.2, 0, k.sculpture, seed); put(1.2, -.3, k.arch, ('plaster:clay', 'plaster:navy', 'plaster:ochre')[seed % 3]); put(0, 1.6, k.rbox, 'oak', -.9, .9, .36, .44, -.2, .2, .03); [put(x, 1.6, k.box, 'black', -.02, .02, 0, .36, -.16, .16, 'xXzZ') for x in (-.7, .7)]
    sets = dict(torre=['lounge', 'reunion', 'lounge', 'cafe'], oficina=['oficina', 'lounge', 'oficina', 'reunion'], loft=['cafe', 'libros', 'lounge'], gym=['cintas', 'pesas', 'cintas', 'lounge'], tienda=['ropa', 'zapatos', 'ropa', 'lounge'], museo=['cuadros', 'escultura'])[theme]; i = 0
    for q, (o, dr, nn, L) in enumerate(sides):
        yaw = math.atan2(nn[0], nn[2]); depth = (d / 2 - cd) if abs(nn[2]) > .5 else (w / 2 - cw); half = cw if abs(nn[2]) > .5 else cd; N = max(1, int((L - 6) // dict(loft=13., tienda=9.6).get(theme, 9.0)))
        for j, u in enumerate(np.arange(-half + 1.9, half - 1.8, 3.8)):                                                          # what hangs on the core wall
            if q == side and abs(u) < 6.6: continue
            p = o + dr * (L / 2 + u) - nn * depth
            with k.at(p[0], 0, p[2], yaw):
                v = j + q
                if v % 3 == 0 or (theme == 'museo' and v % 3 == 1): k.art(1.7, 1.7, 1.75, v)
                elif v % 3 == 1: k.slatwall(3.0, min(h - .3, 3.4))
                elif theme in ('museo', 'gym'): k.art(1.3, 1.8, 1.75, v + 1)
                else:
                    with k.at(0, 0, .2): k.shelf(2.6, 2.3, .32, v, 'oak', 4, 'plaster:bone')
        for e in ([4.0] if depth < 12.5 else [3.8, 10.]):
            for j in range(N):
                a = 3 + (j + .5) * (L - 6) / N + (0 if e < 5 else (L - 6) / N * .5)
                if q == side and abs(a - L / 2) < 5.4: continue
                if q > 1 and (a < 9 or a > L - 9): continue                                                                   # corners belong to the long sides
                if e > 5 and (abs(a - L / 2) > half - 1 or q > 1): continue
                p = o + dr * a - nn * min(e, depth * .5 if e < 5 else e)
                with k.at(p[0], 0, p[2], yaw): cluster(sets[i % len(sets)], i * 3 + 1)
                i += 1
        if q == side:                                                                                                            # what you meet when you walk in
            p = o + dr * (L / 2) - nn * (depth - 1.9)
            with k.at(p[0], 0, p[2], yaw):
                if theme == 'loft': cluster('barra', 3)
                else: k.reception(4.4, dict(gym='nero', tienda='marble', museo='marble').get(theme, 'nero'))
                for x in (-3.7, 3.7):
                    with k.at(x, 0, .1): k.tree(min(3.5, h - .7), int(x) + 9)
                if theme in ('torre', 'tienda'):
                    with k.at(0, 0, 3.4): k.halo(1.3, h - 1.1, h, 4.); 
            p = o + dr * (L / 2) - nn * depth
            with k.at(p[0], 0, p[2], yaw):
                if theme != 'loft': k.slatwall(6.2, min(h - .2, 3.8)) if theme != 'museo' else k.art(4.2, 2.0, 2.4, 2, 'black')
                for x in (-5.0, 5.0):
                    if abs(x) + 1. < half:
                        with k.at(x, 0, 0): k.elevator()
            if theme == 'oficina':
                p = o + dr * (L / 2) - nn * min(7.6, depth * .55)
                with k.at(p[0], 0, p[2], yaw):
                    for x in (-2.6, -1.4, 1.0, 2.2):
                        with k.at(x, 0, 0): k.turnstile()
def floor(k, me, name, x0, x1, z0, z1, h, y, size=2.4):
    """polished floor: a grid that carries its light; TANGENT = (height of the ceiling above it, 0, 0) tells the shader where the mirrored lamps are"""
    nx, nz = max(1, round((x1 - x0) / 1.25)), max(1, round((z1 - z0) / 1.25)); gx = np.linspace(x0, x1, nx + 1); gz = np.linspace(z0, z1, nz + 1); U = V(0, 1, 0); cx, cz, cw, cd = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) * .225, (z1 - z0) * .225; Q = []
    for a, b in zip(gx, gx[1:]):
        for c, e in zip(gz, gz[1:]):
            if not (a > cx - cw and b < cx + cw and c > cz - cd and e < cz + cd): Q.append([V(a, y, e), V(b, y, e), V(b, y, c), V(a, y, c)])
    k._scene([[V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0)]]); T = k.light(np.array(Q), np.tile(U, (len(Q), 4, 1)), 128); q = me.part(name); q.setdefault('l', [])
    for i, P in enumerate(Q):
        b = len(q['p'])
        for j in range(4): q['p'].append(P[j]); q['n'].append(U); q['t'].append((h, 0., 0., 1.)); q['u'].append(((P[j][0] - x0) / size, (P[j][2] - z0) / size)); q['l'].append((max(.002, float(T[i, j, 0])) / 2, tone(float(T[i, j, 1])) / 2))
        q['i'] += [b, b + 1, b + 2, b, b + 2, b + 3]
