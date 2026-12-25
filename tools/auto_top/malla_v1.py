import numpy as np,sys;from skimage.measure import marching_cubes;from campo2 import *
h=float(sys.argv[1]) if len(sys.argv)>1 else .012
xs=np.arange(-2.5,2.52,h);ys=np.arange(-3*h,1.10,h);zs=np.arange(.08,1.16,h);V=np.empty((len(xs),len(ys),len(zs)),'f4');Y,Z=np.meshgrid(ys,zs,indexing='ij')
for i,x in enumerate(xs):V[i]=F(np.full_like(Y,x),np.maximum(Y,-1),Z)
v,f,_,_=marching_cubes(V,0,spacing=(h,h,h));v+=[xs[0],ys[0],zs[0]]
for _ in range(3):
    g=grad(v);s=np.clip(F(*v.T)/np.maximum((g**2).sum(1),.2),-.006,.006);v=v-g*s[:,None]
n=grad(v);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;c=v[f].mean(1);f=f[c[:,1]>-.001];w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=np.where(((w*n[f[:,0]]).sum(1)>0)[:,None],f,f[:,::-1])
x,y,z=v.T;a=np.abs(y);cf,ff,rf=fus(x,y,z),ffen(x,y,z),rfen(x,y,z);on=(cf<.006)
belt=.655+.155*ss(1.2,-.9,x)+.02*ss(.2,-.9,x)
m=np.zeros(len(v),int)                                                 # 0 paint 1 carbon 2 glass 3 gold 4 light 5 dark 6 red 7 line
low=z<.250+.045*G(x-.2,.6)+.03*ss(1.7,2.3,x)*ss(.5,.9,a);m[low]=1
gl=np.minimum.reduce([z-belt,1.18-.10*(a/.5)**2-x,x+.92+.55*np.maximum(z-.9,0),.05-cf]);m[on&(gl>-.017)]=5;m[on&(gl>0)]=2
m[on&(gl>0)&((np.abs(x+.18+.28*(z-.9))<.013)&(a>.30))]=5
m[on&(a<.030)&(x>-2.1)&(x<1.19)&(z>.7)]=1;m[on&(np.abs(a-.034)<.005)&(x>-2.1)&(x<1.19)&(z>.7)]=3
for q in range(5):s=np.abs(x+1.10+q*.135+.10*(a/.4)**2);m[on&(s<.034)&(a<.30-.03*q)&(a>.05)&(z>.65)]=5
m[(mouth(x,y,z)<.010)&(x>1.2)]=5;m[(np.abs(mouth(x,y,z)-.019)<.0055)&(x>1.2)&(ff<.02)]=3
rr=rf<.006;tl=np.abs(z-.700)<.024;m[rr&tl&(x<-2.02)]=5;m[rr&(np.abs(z-.700)<.010)&(x<-2.05)]=6
m[(arch(x,y,z)<.012)&(a>.62)&(n[:,2]*0+np.abs((n*np.stack([x-np.where(x>0,XF,XR),0*x,z-RF],1)).sum(1))/(np.hypot(x-np.where(x>0,XF,XR),z-RF)+1e-6)>.75)]=5
mo=np.maximum(mouth(x,y,z),-.72-x);m[(mo<.012)&(x<.22)]=5;m[(np.abs(mo-.021)<.006)&(x>-.12)&(x<.35)&(rf<.02)]=3
do=lambda c_,w_:(np.abs(c_)<w_)
m[(m==0)&on&do(x-.98-.25*(z-.6),.004)&(z>.27)&(z<belt)]=7;m[(m==0)&on&do(x+.62,.004)&(z>.27)&(z<belt)]=7;m[(m==0)&on&do(x-1.62,.004)&(z>.45)]=7
ex=(np.abs(y)<.33)&(x<-2.0)&(np.abs(z-.50)<.10);m[ex]=5
fm=np.array([m[t[0]] if m[t[0]]==m[t[1]] or m[t[0]]==m[t[2]] else m[t[1]] for t in f]);print(len(f),np.bincount(fm));np.savez('auto.npz',v=v,f=f,n=n,m=fm)
