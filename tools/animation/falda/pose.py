# walk of the game on the skeleton of the game (numpy), with the locks of hair as ropes
import json,struct,numpy as np
from scipy.spatial.transform import Rotation as Ro
A='/home/claude/nexus-engine/assets/'
def glb(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);return j,d[28+n:]
def acc(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];t={5126:np.float32,5123:np.uint16,5121:np.uint8,5122:np.int16,5120:np.int8}[a['componentType']]
    x=np.frombuffer(b,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    return x.astype(float)/{np.int16:32767.,np.uint16:65535.,np.int8:127.,np.uint8:255.}[t] if a.get('normalized') else x.astype(float)
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]]);Ci=np.linalg.inv(C)
def trs(t,q,s):M=np.eye(4);M[:3,:3]=Ro.from_quat(q).as_matrix()*s;M[:3,3]=t;return M
def slerp(a,b,u):
    d=a@b;b=b if d>=0 else -b;d=abs(d)
    if d>.9995:q=a+(b-a)*u
    else:th=np.arccos(d);q=(np.sin((1-u)*th)*a+np.sin(u*th)*b)/np.sin(th)
    return q/np.linalg.norm(q)
class Walk:
    def __init__(s,clip='CJ_Walk'):
        j,b=glb(A+'models/callejera.glb');s.n=j['nodes'];s.sk=j['skins'][0];s.par={c:i for i,n in enumerate(s.n) for c in n.get('children',[])};s.ibm=acc(j,b,s.sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        ja,ba=glb(A+'animations/NX_Callejera.glb');an=[a for a in ja['animations'] if a['name']==clip][0];nm={n.get('name'):i for i,n in enumerate(s.n)};s.ch={};s.dur=0
        for c in an['channels']:
            q=an['samplers'][c['sampler']];i=nm.get(ja['nodes'][c['target']['node']]['name']);t=acc(ja,ba,q['input'])[:,0];s.dur=max(s.dur,t[-1])
            if i is not None:s.ch.setdefault(i,{})[c['target']['path']]=(t,acc(ja,ba,q['output']))
        s.names=[s.n[i]['name'] for i in s.sk['joints']];order=[];seen=set()
        def go(i):
            if i in seen:return
            if i in s.par:go(s.par[i])
            seen.add(i);order.append(i)
        for i in s.sk['joints']:go(i)
        s.order=order;s.G=None;s.chains={}
        for i in s.sk['joints']:
            x=s.n[i]['name']
            if x.startswith('spring_hair'):s.chains.setdefault(x.rsplit('_',1)[0],[]).append(i)
        for k in s.chains:s.chains[k].sort(key=lambda i:s.n[i]['name'])
        s.st={};s.extra={}
    def local(s,i,t,w):
        n=s.n[i];T=np.array(n.get('translation',[0,0,0.]),float);R=np.array(n.get('rotation',[0,0,0,1.]),float);S=np.array(n.get('scale',[1,1,1.]),float)
        if w>0:
            for k,(tt,v) in s.ch.get(i,{}).items():
                u=t%s.dur;a=min(np.searchsorted(tt,u,'right')-1,len(tt)-2) if len(tt)>1 else 0;a=max(a,0)
                if len(tt)==1:x=v[0]
                else:
                    f=(u-tt[a])/(tt[a+1]-tt[a]);x=slerp(v[a],v[a+1],f) if k=='rotation' else v[a]*(1-f)+v[a+1]*f
                if k=='rotation':R=slerp(R,x,w)
                elif k=='translation':T=T*(1-w)+x*w
        return trs(T,R,S)
    def frame(s,t,w,dt=1/30.,wind=0.):
        """skinning matrices in blender space, one per joint"""
        G={};L={}
        ch={i for c in s.chains.values() for i in c}
        for i in s.order:
            L[i]=s.local(i,t,w);p=s.par.get(i);G[i]=(G[p]@L[i]) if p in G else L[i]
            q=s.extra.get(s.n[i].get('name'))
            if q is not None:
                h=G[i][:3,3].copy();G[i]=G[i].copy();G[i][:3,:3]=q@G[i][:3,:3]
        for k,c in s.chains.items():
            base=G[s.par[c[0]]] if s.par[c[0]] in G else np.eye(4);tip=lambda:None
            rest=[G[i][:3,3].copy() for i in c];last=rest[-1]+(rest[-1]-rest[-2]);rest.append(last);rest=np.array(rest)
            if k not in s.st:s.st[k]=[rest.copy(),rest.copy()]
            x,o=s.st[k];ln=np.linalg.norm(np.diff(rest,axis=0),axis=1);front='front' in k or 'fringe' in k;stf=.10 if front else .035
            for _ in range(4):
                v=(x-o)*.965;o=x.copy();x=x+v;x[:,1]-=9.8*(dt/4)**2*.6;x[:,2]-=wind*(dt/4)**2;x+=(rest-x)*stf;x[0]=rest[0]
                for _ in range(4):
                    for a in range(len(ln)):
                        dd=x[a+1]-x[a];l=np.linalg.norm(dd);x[a+1]=x[a]+dd*ln[a]/l
                # not closer to the body than it was combed
                away=rest-np.array([0,0,1.])*0;hx=x[:,0]-G[s.sk['joints'][0]][0,3];
                if not front:x[:,2]=np.minimum(x[:,2],rest[:,2]+.012)
                else:x[:,2]=np.maximum(x[:,2],rest[:,2]-.012)
            s.st[k]=[x,o];P=base.copy();Gr=base
            for a,i in enumerate(c):
                M=Gr@L[i];nxt=(M@np.r_[np.linalg.inv(G[i])@np.r_[rest[a+1],1]])[:3];p0=M[:3,3];u=nxt-p0;v_=x[a+1]-p0;u/=np.linalg.norm(u);v_/=np.linalg.norm(v_);ax=np.cross(u,v_);sn=np.linalg.norm(ax)
                if sn>1e-7:Q=Ro.from_rotvec(ax/sn*np.arctan2(sn,u@v_)).as_matrix();M=M.copy();M[:3,:3]=Q@M[:3,:3]
                Gr=M;G[i]=M if True else G[i]
        return np.array([C@(G[j]@s.ibm[k])@Ci for k,j in enumerate(s.sk['joints'])])
def apply(rig,names,M):
    from mathutils import Matrix
    P={}
    pb=rig.pose.bones
    ix={n:i for i,n in enumerate(names)}
    sk=[b.name for b in rig.data.bones if b.name.startswith('skirt_')]
    if sk:      # the cage of the skirt, as engine/animation/Skirt.cpp moves it
        import falda,re;t_=open('/home/claude/nexus-engine/engine/animation/Skirt.inc').read();K=np.array([[float(x) for x in l.split(',')] for l in re.findall(r'\{([-\d.e+f,]+)\}',t_.replace('f',''))]);H=M[ix['mixamorig:Hips']];u=(K@falda.terms(M,names,{b.name:np.array(b.head_local) for b in rig.data.bones})).reshape(-1,3);u=np.c_[u[:,0],-u[:,2],u[:,1]]
        for n in sk:
            D=np.eye(4);D[:3,3]=u[int(n[6:])];M=np.concatenate([M,(H@D)[None]]);ix[n]=len(M)-1
    for b in rig.data.bones:   # parents come first (cage)
        r=np.array(b.matrix_local);P[b.name]=M[ix[b.name]]@r if b.name in ix else (P[b.parent.name]@np.linalg.inv(np.array(b.parent.matrix_local))@r if b.parent else r)
    for b in rig.data.bones:
        r=np.array(b.matrix_local);q=P[b.parent.name]@np.linalg.inv(np.array(b.parent.matrix_local))@r if b.parent else r;pb[b.name].matrix_basis=Matrix((np.linalg.inv(q)@P[b.name]).tolist())
def weight(f):u=min(max((f-30)/34,0),1);return u*u*(3-2*u)
def series(n,clip='CJ_Walk'):
    w=Walk(clip);return w,[w.frame(max(0,(f-30)/30.),weight(f)) for f in range(n+1)]

def motor(n,f0=95):
    """same walk with the hair of the engine (frames f0..n)"""
    import sys;sys.path.insert(0,'/home/claude/nexus-engine/tools/animation/hair');import measure
    nm,G=measure.load('/tmp/walkv.bin');w=Walk();MS=[None]*(n+1);e=0
    for f in range(f0,n+1):
        ch=w.chains;w.chains={};M=w.frame((f-30)/30.,1.);w.chains=ch;g=G[f-90]
        for k,x in enumerate(w.names):
            E=C@(g[nm.index(x)]@w.ibm[k])@Ci
            if x.startswith('spring_hair'):M[k]=E
            elif not x.startswith('spring') and not x.startswith('face'):e=max(e,np.abs(E-M[k]).max())
        MS[f]=M
    print('engine against numpy, largest difference',e);return w,MS

def moves(n,seed=2):
    """legs that go everywhere: steps, crouching, sitting, wide; slow enough for the cloth. The rest of the body stands"""
    r=np.random.default_rng(seed);w=Walk('CJ_Idle');w.chains={};ks=[];MS=[];key=[np.zeros(6)]
    while len(key)*22<n+60:
        k=r.integers(6);a=r.uniform
        key.append(np.array([a(-35,75),a(-35,75),a(-6,14),a(-6,14),a(0,70),a(0,70)]) if k<3 else np.array([(q:=a(40,95)),q+a(-12,12),a(0,14),a(0,14),a(50,100),a(50,100)]) if k<5 else np.array([0,0,a(0,8),a(0,8),0,0.]))
    for f in range(n+1):
        t=max(0,f-30)/22;i=int(t);u=t-i;u=u*u*(3-2*u);p=key[i]*(1-u)+key[i+1]*u;X=lambda d:Ro.from_euler('x',d,degrees=True).as_matrix();Z=lambda d:Ro.from_euler('z',d,degrees=True).as_matrix()
        w.extra={'mixamorig:LeftUpLeg':Z(p[2])@X(-p[0]),'mixamorig:RightUpLeg':Z(-p[3])@X(-p[1]),'mixamorig:LeftLeg':X(p[4]),'mixamorig:RightLeg':X(p[5])};MS.append(w.frame(0.,weight(f)))
    w.extra={};return w,MS
