import json,struct,numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    f=open(p,'rb').read();n=struct.unpack('<I',f[12:16])[0];return json.loads(f[20:20+n]),f[28+n:]
def acc(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);c=NC[a['type']];return np.frombuffer(b,CT[a['componentType']],a['count']*c,o).reshape(a['count'],c).astype(float)
def qmul(a,b):
    ax,ay,az,aw=np.moveaxis(np.asarray(a,float),-1,0);bx,by,bz,bw=np.moveaxis(np.asarray(b,float),-1,0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def qc(q):return np.asarray(q)*np.array([-1,-1,-1,1.])
def qr(q,v):
    q=np.asarray(q,float);v=np.asarray(v,float);u=q[...,:3];t=2*np.cross(u,v);return v+q[...,3:]*t+np.cross(u,t)
def qn(q):return q/np.linalg.norm(q,axis=-1,keepdims=True)
def aa(ax,ang):
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax,axis=-1,keepdims=True);ang=np.asarray(ang,float)[...,None];return np.concatenate([ax*np.sin(ang/2),np.cos(ang/2)],-1) if ax.ndim>=ang.ndim else np.concatenate([np.broadcast_to(ax,ang.shape[:-1]+(3,))*np.sin(ang/2),np.cos(ang/2)],-1)
def q2v(a,b):
    a=a/np.linalg.norm(a,axis=-1,keepdims=True);b=b/np.linalg.norm(b,axis=-1,keepdims=True);c=np.cross(a,b);d=(a*b).sum(-1,keepdims=True);return qn(np.concatenate([c,1+d],-1))
def slerp(a,b,t):
    a=np.asarray(a,float);b=np.asarray(b,float);d=(a*b).sum(-1,keepdims=True);b=np.where(d<0,-b,b);d=np.clip(np.abs(d),0,1);th=np.arccos(d);s=np.sin(th);t=np.asarray(t,float)
    while t.ndim<a.ndim:t=t[...,None]
    w0=np.where(s<1e-5,1-t,np.sin((1-t)*th)/np.maximum(s,1e-9));w1=np.where(s<1e-5,t,np.sin(t*th)/np.maximum(s,1e-9));return qn(a*w0+b*w1)
class Skel:
    def __init__(s,p):
        j,b=load(p);s.j=j;s.b=b;N=j['nodes'];par={c:i for i,n in enumerate(N) for c in n.get('children',[])};order=[]
        def go(i):
            order.append(i);[go(c) for c in N[i].get('children',[])]
        [go(r) for r in j['scenes'][j.get('scene',0)]['nodes']];s.names=[N[i].get('name','') for i in order];s.idx={n:k for k,n in enumerate(s.names)};inv={i:k for k,i in enumerate(order)};s.par=[inv[par[i]] if i in par else -1 for i in order];s.node=order
        s.t=np.array([N[i].get('translation',[0,0,0]) for i in order],float);s.r=np.array([N[i].get('rotation',[0,0,0,1]) for i in order],float);s.s=np.array([N[i].get('scale',[1,1,1]) for i in order],float)
        s.gr,s.gt=s.fk(s.r[None],s.t[None]);s.gr=s.gr[0];s.gt=s.gt[0]
    def fk(s,r,t):
        F=len(r);gr=np.zeros((F,len(s.names),4));gt=np.zeros((F,len(s.names),3));gs=np.ones(len(s.names))
        for k,p in enumerate(s.par):
            if p<0:gr[:,k]=r[:,k];gt[:,k]=t[:,k];gs[k]=s.s[k][0]
            else:gr[:,k]=qmul(gr[:,p],r[:,k]);gt[:,k]=gt[:,p]+qr(gr[:,p],t[:,k]*gs[p]);gs[k]=gs[p]*s.s[k][0]
        return gr,gt
    def clips(s):return [a['name'] for a in s.j['animations']]
    def sample(s,name,fps=30):
        a=[a for a in s.j['animations'] if a['name']==name][0];inv={i:k for k,i in enumerate(s.node)};T=max(acc(s.j,s.b,x['input']).max() for x in a['samplers']);F=int(round(T*fps))+1;tt=np.linspace(0,T,F);r=np.repeat(s.r[None],F,0);t=np.repeat(s.t[None],F,0)
        for c in a['channels']:
            k=inv.get(c['target'].get('node'));sm=a['samplers'][c['sampler']]
            if k is None or c['target']['path'] not in('rotation','translation'):continue
            x=acc(s.j,s.b,sm['input'])[:,0];y=acc(s.j,s.b,sm['output']);cc=sm.get('interpolation')=='CUBICSPLINE'
            if cc:y=y.reshape(len(x),3,-1)[:,1]
            i=np.clip(np.searchsorted(x,tt,'right')-1,0,max(0,len(x)-2));w=np.clip((tt-x[i])/np.maximum(x[np.minimum(i+1,len(x)-1)]-x[i],1e-9),0,1);n=np.minimum(i+1,len(x)-1)
            if c['target']['path']=='rotation':r[:,k]=slerp(y[i],y[n],w)
            else:t[:,k]=y[i]*(1-w[:,None])+y[n]*w[:,None]
        return tt,r,t
