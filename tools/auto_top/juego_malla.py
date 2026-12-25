# the painted body for the phone: SDF skin decimated, crisp corner normals, two 1024 textures (front, rear) that hold colour and lamps -> cuerpo_lod.npz, flecha_[fr].jpg
import os,numpy as np,cv2;os.environ['FRENTE']='B'
import fast_simplification as fs,xatlas
from campo2 import *
import campo2
D=np.load('autoB.npz');v,f=D['v'].astype('f8'),D['f'];src=open('malla.py').read()
def layers(v,n):                                                          # the same signed layers as the picture, at any points
    g=dict(globals());s=src[src.index("x,y,z=v.T"):src.index("print(len(f)")];g.update(v=v,n=n,FR='B');exec(s,g);return g['L_']
def proj(p,k=4):
    for _ in range(k):g=grad(p);p=p-g*np.clip(F(*p.T)/np.maximum((g**2).sum(1),.2),-.01,.01)[:,None]
    return p
def nor(p):g=grad(p);return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
print(len(f))
def low(n):
    q_=np.load(f'/tmp/dec{n}.npz');a,b=q_['a'].astype('f8'),q_['b'];in_=a[:,1]>.004;a[in_]=proj(a[in_],3);a[~in_,1]=0
    q=a[b];w=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);k=np.linalg.norm(w,axis=1)>1e-8;b=b[k];q=a[b];w=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);c=q.mean(1);fl=(w*nor(c)).sum(1)<0;b[fl]=b[fl][:,::-1];return a,b
def corners(a,b):                                                         # normals taken a little inside each face, so folds stay folds
    q=a[b];c=q.mean(1,keepdims=True);p=(c+(q-c)*.72).reshape(-1,3);n=nor(proj(p,2));w=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);w/=np.linalg.norm(w,axis=1,keepdims=True);w=np.repeat(w,3,0);bad=(n*w).sum(1)<.45;n[bad]=w[bad];return n
def mapa(a,b,name,sz=1024,tex=True):
    q=a[b];front=q.mean(1)[:,0]>.12;out=[]
    for part,sel in(('f',front),('r',~front)):
        t=b[sel];cn=corners(a,t);P=a[t].reshape(-1,3);key=np.round(np.concatenate([P*2e3,cn*6],1)).astype('i8');_,i0,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
        PV,NV,TV=P[i0],cn[i0],inv.reshape(-1,3)
        # charts from welded positions
        u_,iw=np.unique(np.round(a[t].reshape(-1,3)*2e3).astype('i8'),axis=0,return_inverse=True);pw=np.zeros((len(u_),3));pw[iw.ravel()]=P;at=xatlas.Atlas();at.add_mesh(pw.astype('f4'),iw.reshape(-1,3).astype('u4'));co=xatlas.ChartOptions();co.max_cost=4.;po=xatlas.PackOptions();po.resolution=sz;po.padding=3;po.bilinear=True;at.generate(co,po);vm,idx,uv=at[0];uv=uv*np.array([at.width,at.height])/max(at.width,at.height)
        cp,cu,cn2=pw[vm[idx]].reshape(-1,3),uv[idx].reshape(-1,2),None
        order=cp;cn2=corners_of(order.reshape(-1,3,3));key=np.round(np.concatenate([cp*2e3,cn2*8,cu*4096],1)).astype('i8');_,i0,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);r=dict(p=cp[i0],n=cn2[i0],u=cu[i0],t=inv.reshape(-1,3));out.append((part,r));print(name,part,len(r['t']),'tris',len(i0),'verts atlas',at.width,at.height,'use',round(float(at.utilization),2))
        if tex:bake(part,r,sz,name)
    return out
def corners_of(q):c=q.mean(1,keepdims=True);p=(c+(q-c)*.72).reshape(-1,3);n=nor(proj(p,2));w=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);w/=np.linalg.norm(w,axis=1,keepdims=True)+1e-12;w=np.repeat(w,3,0);bad=(n*w).sum(1)<.45;n[bad]=w[bad];return n
COL={0:None,1:None,2:(.004,.005,.007),3:(.72,.40,.13),4:(1,1,1),5:(.008,.008,.009),6:(.9,.01,.02),7:(.004,.002,.006)}
def bake(part,r,sz,name):
    S=2;Z=sz*S;ID=np.full((Z,Z),-1,'i4');uv=r['u']*Z
    for i,t in enumerate(r['t']):cv2.fillConvexPoly(ID,np.round(uv[t]*16).astype('i4'),int(i),lineType=8,shift=4)
    yy,xx=np.nonzero(ID>=0);t=r['t'][ID[yy,xx]];A,B,C=(uv[t[:,k]] for k in range(3));P=np.stack([xx+.5,yy+.5],1);d=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1])+1e-12;wb=((P[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(P[:,1]-A[:,1]))/d;wc=((B[:,0]-A[:,0])*(P[:,1]-A[:,1])-(P[:,0]-A[:,0])*(B[:,1]-A[:,1]))/d;wa=1-wb-wc
    p=r['p'][t[:,0]]*wa[:,None]+r['p'][t[:,1]]*wb[:,None]+r['p'][t[:,2]]*wc[:,None];cols=np.zeros((len(p),3));em=np.zeros((len(p),3))
    for q in range(0,len(p),400000):
        s=slice(q,q+400000);pp=proj(p[s],2);n=nor(pp);x,y,z=pp.T
        up=np.clip(n[:,2],0,1)[:,None];sd=np.clip(np.abs(n[:,1]),0,1)[:,None];c=np.array([.130,.022,.200])*(1-.55*up)+np.array([.050,.045,.165])*(.75*up);c=c+np.array([-.05,.030,.045])*np.clip(-n[:,0],0,1)[:,None]*.8;c=c*(1.05-.25*sd)
        ck=((np.floor(x*45)+np.floor(y*45)+np.floor(z*45))%2)[:,None]*.020+.016;e=np.zeros_like(c)
        for k,dv in layers(pp,n):
            on=(dv>0)[:,None];cc=ck*np.ones(3) if k==1 else c if k==0 else np.array(COL[k]);c=np.where(on,cc,c);e=np.where(on,np.array({4:(.80,.93,1.),6:(1.,.02,.03)}.get(k,(0,0,0))),e)
        cols[s]=c;em[s]=e
    for nm,q in(('',cols),('_luz',em)):
        im=np.zeros((Z,Z,3),'f4');im[yy,xx]=np.clip(q,0,1)**(1/2.2);m=(ID>=0).astype('f4')
        for _ in range(7):
            b_=cv2.blur(im*m[...,None],(3,3));w=cv2.blur(m,(3,3));g=(m<.5)&(w>0);im[g]=b_[g]/w[g][:,None];m[g]=1
        o=cv2.resize(im,(sz,sz),interpolation=cv2.INTER_AREA);cv2.imwrite(f'flecha{name}_{part}{nm}.jpg',(o[...,::-1]*255).round().astype('u1'),[1,92 if not nm else 88])
if __name__=='__main__':
    out={}
    for nm,n,tx in(('0',9000,1024),('1',3000,512)):
        a,b=low(n);print('simplified',len(b))
        for part,r in mapa(a,b,nm,tx):
            for k,q in r.items():out[f'{nm}{part}{k}']=q
    # the light one keeps the texture: it is the same mesh with fewer triangles, borders of charts held
    np.savez('cuerpo_lod.npz',**out)
