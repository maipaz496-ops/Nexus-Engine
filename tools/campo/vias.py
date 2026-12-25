# mountain roads (cheapest path with a slope limit), motorways and the map
import numpy as np,cv2,heapq,json
from scipy.ndimage import gaussian_filter
from scipy.interpolate import splprep,splev
W,H,S=1601,1301,5.; X0,Y0=1000.,-3500.
h=np.fromfile('alt.bin','f4').reshape(H,W); hs=gaussian_filter(h,1.6)
at=lambda x,y,a=hs: cv2.remap(a.astype('f4'),np.atleast_2d(np.asarray((np.asarray(x)-X0)/S,'f4')),np.atleast_2d(np.asarray((np.asarray(y)-Y0)/S,'f4')),1)[0]
def path(a,b,lim=.12):
    """8 + 16 neighbours on a 20 m grid"""
    c=hs[::4,::4]; n,m=c.shape; ij=lambda p:(int(round((p[1]-Y0)/20)),int(round((p[0]-X0)/20))); s,t=ij(a),ij(b); N=[(i,j) for i in range(-3,4) for j in range(-3,4) if (i or j) and np.gcd(i,j)==1]; D={s:0}; P={}; q=[(0,s)]
    while q:
        d,u=heapq.heappop(q)
        if u==t: break
        if d>D[u]: continue
        for i,j in N:
            v=(u[0]+i,u[1]+j)
            if not(0<=v[0]<n and 0<=v[1]<m) or c[v]<1: continue
            l=20*np.hypot(i,j); g=abs(c[v]-c[u])/l; mid=c[(u[0]+v[0])//2,(u[1]+v[1])//2]; cut=abs(mid-(c[u]+c[v])/2)
            w=l*(1+(g/lim)**2*.8+(60*(g-lim) if g>lim else 0))+cut*6
            if P.get(u):
                pu=P[u]; e=(u[0]-pu[0],u[1]-pu[1]); co=(e[0]*i+e[1]*j)/(np.hypot(*e)*np.hypot(i,j)); w+=(1-co)*110 if co<.2 else (1-co)*25
            if d+w<D.get(v,1e18): D[v]=d+w; P[v]=u; heapq.heappush(q,(d+w,v))
    o=[t]
    while o[-1]!=s: o.append(P[o[-1]])
    return [(X0+20*j,Y0+20*i) for i,j in o[::-1]]
def smooth(p,s=70,step=6.):
    p=np.array(p,float); k=np.r_[True,np.hypot(*np.diff(p,axis=0).T)>1]; p=p[k]; (t,c,k),u=splprep(p.T,s=len(p)*s,k=3); q=np.array(splev(np.linspace(0,1,4000),(t,c,k))).T; l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; g=np.arange(0,l[-1],step); return np.c_[np.interp(g,l,q[:,0]),np.interp(g,l,q[:,1])]
# lookouts: the high points not too deep inside
def top(x,y,r): a=int((x-X0)/S);b=int((y-Y0)/S);k=int(r/S); w=hs[max(0,b-k):b+k,max(0,a-k):a+k]; i,j=np.unravel_index(w.argmax(),w.shape); return (X0+S*(max(0,a-k)+j),Y0+S*(max(0,b-k)+i))
R={}
mN=top(3300,1900,450); mE=top(7700,900,400); mS=top(5200,-2700,350); mC=top(2100,1400,350); print(mN,at(*mN),mE,at(*mE),mS,at(*mS),mC,at(*mC))
R['subida_norte']=path((3650,420),mN); R['subida_este']=path((6900,500),mE); R['subida_sur']=path((4600,-1700),mS); R['ladera']=path(mN,mC); R['bajada']=path(mC,(1750,640))
R={k:smooth(v) for k,v in R.items()}
F={}                                                                     # country roads
for k,p in dict(ruta_vieja=[(3420,-250),(3900,-330),(4500,-120),(5100,-380),(5750,-330),(6300,-650),(6900,-420),(7150,-60),(6900,500)],camino_solar=[(4500,-120),(4650,350),(5000,700),(5650,820),(6000,560),(6100,60),(5750,-330)],camino_sur=[(5100,-380),(4950,-900),(4600,-1300),(4600,-1700)],camino_granja=[(6300,-650),(6100,-1050),(5700,-1350),(5250,-1050),(4950,-900)],salida_norte=[(3250,300),(3650,420),(4000,560),(4650,350)]).items(): F[k]=smooth(p,0)
A={}                                                                     # motorways
A['A1']=smooth([(3150,-250),(3500,-60),(4100,120),(4900,20),(5600,-60),(6300,-120),(6900,-180),(7500,-420),(8100,-520),(8950,-430)],0)
A['anillo']=smooth([(3420,-60),(3700,-520),(3950,-1050),(4500,-1480),(5300,-1650),(6100,-1500),(6700,-1000),(6900,-180),(6750,650),(6150,1150),(5300,1290),(4500,1130),(3900,720),(3500,330),(3150,250)],0)
A['costa']=smooth([(3700,-520),(3560,-1000),(3500,-1600),(3560,-2200),(3650,-2800),(3700,-3450)],0)
np.savez('vias.npz',**{f'R_{k}':v for k,v in R.items()},**{f'F_{k}':v for k,v in F.items()},**{f'A_{k}':v for k,v in A.items()})
for k,v in R.items(): z=at(v[:,0],v[:,1]); print(k,f'{len(v)*6/1000:.1f} km, up {z[0]:.0f} -> {z[-1]:.0f}, max {np.percentile(np.abs(np.diff(gaussian_filter(z,6)))/6,95):.3f}')
for k,v in {**F,**A}.items(): print(k,f'{len(v)*6/1000:.1f} km')
# carve
o=h.copy(); wgt=np.zeros_like(h); tgt=np.zeros_like(h)
for d,wd in ((R,5.5),(F,6.)):
    for k,v in d.items():
        z=gaussian_filter(at(v[:,0],v[:,1]),9); lo=np.full(h.shape,1e9,'f4'); zz=np.zeros_like(h)
        for (x,y),q in zip(v,z):
            i,j=int((x-X0)/S),int((y-Y0)/S); r=6; ys=slice(max(0,j-r),min(H,j+r+1)); xs=slice(max(0,i-r),min(W,i+r+1)); yy,xx=np.mgrid[ys,xs]; e=np.hypot(X0+xx*S-x,Y0+yy*S-y); b=e<lo[ys,xs]; lo[ys,xs][b]=e[b]; zz[ys,xs][b]=q
        w=np.clip((26-lo)/(26-wd-3),0,1); w=w*w*(3-2*w); o=o*(1-w)+(zz-.15)*w
o.astype('f4').tofile('alt2.bin')
g=np.gradient(o,5.); n=np.dstack([-g[1],-g[0],np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); s=(n@np.array([-.6,.5,.62])).clip(0,1)
c=np.dstack([np.interp(h,[-20,0,1,30,200,650],q) for q in ([150,150,120,130,130,200],[90,90,175,180,160,215],[40,40,200,205,185,230])])*s[...,None]*1.2; c=c.clip(0,255).astype('u1').copy()
for d,col,t in ((F,(90,120,160),2),(R,(40,60,230),2),(A,(255,190,30),4)):
    for v in d.values(): cv2.polylines(c,[np.int32(np.c_[(v[:,0]-X0)/S,(v[:,1]-Y0)/S])],False,col,t,16)
cv2.rectangle(c,(50,500),(450,800),(255,0,255),2); cv2.imwrite('/tmp/alt.jpg',c[::-1])
