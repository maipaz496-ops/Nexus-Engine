import json,struct,numpy as np
from base import *
def glb(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; ty={5126:'<f4',5123:'<u2',5121:'u1',5122:'<i2'}[a['componentType']]; return np.frombuffer(B,ty,a['count']*k,o).reshape(a['count'],k).astype(float)
    return j,acc
def qm(q):
    x,y,z,w=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
j,acc=glb('/home/claude/nexus-engine/assets/models/callejera.glb'); N=j['nodes']; NM=[n.get('name','').replace('mixamorig:','') for n in N]; IX={n:i for i,n in enumerate(NM)}; UP={c:i for i,n in enumerate(N) for c in n.get('children',[])}
LT={}; 
for i,n in enumerate(N):
    T=np.eye(4); T[:3,:3]=qm(np.array(n.get('rotation',[0,0,0,1.])))*np.array(n.get('scale',[1,1,1.])); T[:3,3]=n.get('translation',[0,0,0]); LT[NM[i]]=T
ORD=[]; 
def walk(i): ORD.append(i); [walk(c) for c in N[i].get('children',[])]
for r in j['scenes'][0]['nodes']: walk(r)
def fk(L):
    G={}
    for i in ORD: n=NM[i]; G[n]=(G[NM[UP[i]]] if i in UP else np.eye(4))@L.get(n,LT[n])
    return G
REST=fk({}); IB={n:np.linalg.inv(g) for n,g in REST.items()}
a,aa=glb('/home/claude/nexus-engine/assets/animations/NX_Callejera.glb'); CL={}
for A in a['animations']:
    d={}
    for c in A['channels']:
        s=A['samplers'][c['sampler']]; d.setdefault(a['nodes'][c['target']['node']]['name'].replace('mixamorig:',''),{})[c['target']['path']]=(aa(s['input'])[:,0],aa(s['output']))
    CL[A['name']]=d
def sample(clip,t):
    """local matrices of a clip of ours at time t"""
    L={}
    for n,d in CL[clip].items():
        if n not in LT: continue
        T=LT[n].copy()
        if 'rotation' in d:
            k,v=d['rotation']; i=np.clip(np.searchsorted(k,t)-1,0,len(k)-2) if len(k)>1 else 0
            if len(k)>1: f=np.clip((t-k[i])/(k[i+1]-k[i]),0,1); q0,q1=v[i],v[i+1]; q1=q1 if q0@q1>=0 else -q1; q=q0+(q1-q0)*f
            else: q=v[0]
            T[:3,:3]=qm(q)
        if 'translation' in d:
            k,v=d['translation']; T[:3,3]=[np.interp(t,k,v[:,c]) for c in range(3)] if len(k)>1 else v[0]
        L[n]=T
    return L
def dur(clip): return max(k[0][-1] for d in CL[clip].values() for k in d.values())
def curls():
    L=sample('CJ_Idle',0.); L={n:T for n,T in L.items() if n in FING}; G=fk(L); return {n:G[n]@IB[n] for n in FING if n in G}
if __name__=='__main__':
    print({n:REST[n][:3,3].round(3).tolist() for n in J if n in REST}); print([(c,round(dur(c),2)) for c in CL]); print(np.abs(sample('CJ_Walk',.3)['Hips'][:3,3]-LT['Hips'][:3,3]))
