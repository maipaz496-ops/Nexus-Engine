import numpy as np,sys;from skimage.measure import marching_cubes;from campo2 import *
import os;FR=os.environ.get('FRENTE','A');h=float(sys.argv[1]) if len(sys.argv)>1 else .012
xs=np.arange(-2.5,2.52,h);ys=np.arange(-3*h,1.10,h);zs=np.arange(.08,1.16,h);V=np.empty((len(xs),len(ys),len(zs)),'f4');Y,Z=np.meshgrid(ys,zs,indexing='ij')
for i,x in enumerate(xs):V[i]=F(np.full_like(Y,x),np.maximum(Y,-1),Z)
v,f,_,_=marching_cubes(V,0,spacing=(h,h,h));v+=[xs[0],ys[0],zs[0]]
for _ in range(3):
    g=grad(v);s=np.clip(F(*v.T)/np.maximum((g**2).sum(1),.2),-.006,.006);v=v-g*s[:,None]
n=grad(v);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;c=v[f].mean(1);f=f[c[:,1]>-.001];w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=np.where(((w*n[f[:,0]]).sum(1)>0)[:,None],f,f[:,::-1])
x,y,z=v.T;a=np.abs(y);cf,ff,rf=fus(x,y,z),ffen(x,y,z),rfen(x,y,z);nx_=n[:,0];mn=lambda *p:np.minimum.reduce([np.broadcast_to(q,x.shape) for q in p]);L_=[]
lay=lambda k,*p:L_.append((k,np.clip(mn(*p),-.03,.03)))                # signed distances: the shader finds the edge in every pixel, so it is sharp
on=.010-cf;belt=.655+.155*ss(1.2,-.9,x)+.02*ss(.2,-.9,x);bd=lambda c,w:w-np.abs(c)
lay(1,.250+.045*G(x-.2,.6)+.03*ss(1.7,2.3,x)*ss(.5,.9,a)-z)
gl=mn(z-belt,1.18-.10*(a/.5)**2-x,x+.92+.55*np.maximum(z-.9,0),.05-cf)
lay(5,gl+.017,on);lay(2,gl,on);lay(5,on,gl,bd(x+.18+.28*(z-.9),.013),a-.30)
sp_=mn(on,x+2.1,1.19-x,z-.7);lay(3,sp_,.039-a);lay(1,sp_,.030-a)
for q in range(5):lay(5,on,bd(x+1.10+q*.135+.10*(a/.4)**2,.034),.30-.03*q-a,a-.05,z-.65)
lay(5,.010-rf,bd(z-.700,.024),-2.02-x);lay(6,.010-rf,bd(z-.700,.010),-2.05-x)
pn=len(L_)
lay(7,on,bd(x-.98-.25*(z-.6),.0032),z-.27,belt-z-.01);lay(7,on,bd(x+.62,.0032),z-.27,belt-z-.01)
fx=nx_*.3-.01
q=slots(x,y,z);fr=mn(fx,x-1.62)
if FR=='A':                                                             # one long blade that drops into a tooth
    L=z-(.440+.40*(a-.50));k=mn(fr,.965-a);lay(5,k,a-.47,bd(L,.030));lay(4,k,a-.50,bd(L-.004,.0095));T=a-.512-.62*(.446-z);k2=mn(fr,z-.350,.452-z);lay(5,k2,bd(T,.024));lay(4,k2,z-.362,bd(T,.0088))
if FR=='B':                                                             # three parallel cuts
    for i_ in range(3):
        L=z-(.405+.052*i_+.33*(a-.60));k=mn(fr,a-(.56+.055*i_),.95-a+.0*i_);lay(5,k,bd(L,.018));lay(4,k,a-(.575+.055*i_),bd(L,.0080))
if FR=='C':                                                             # a dark visor from side to side with a chevron at each end
    k=mn(fr,z-.432-.05*(a-.5),.500+.12*(a-.5)-z,a-.30);lay(5,k)
    for i_ in range(3):T=a-(.585+.105*i_)+1.05*np.abs(z-(.466+.085*(a-.5)))-.0;lay(4,k,bd(T,.0125-.002*i_),z-.440-.05*(a-.5),.492+.12*(a-.5)-z)
    lay(4,fr,bd(z-.432-.05*(a-.5),.0045),a-.30)
lay(3,.020-q,x-1.75,fx+.02);lay(5,.012-q,x-1.75)
ax_=np.where(x>0,XF,XR);av=n[:,0]*(ax_-x)+n[:,2]*(RF-z);dd=np.hypot(x-ax_,z-RF)+1e-6;lay(5,.014-arch(x,y,z),a-.62,(av/dd-.6)*.1)
mo=np.maximum(mouth(x,y,z),-.72-x);lay(3,.027-mo,x+.12,.35-x,.02-rf);lay(5,.013-mo,.22-x)
lay(5,.33-a,-2.0-x,bd(z-.50,.10))
print(len(f),len(L_));np.savez(f'auto{FR}.npz',v=v,f=f,n=n,k=np.array([q[0] for q in L_]),d=np.array([q[1] for q in L_],'f4'))
