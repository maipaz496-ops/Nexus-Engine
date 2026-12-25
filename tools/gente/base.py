"""People of Nexus Park: ten original characters put together from our own wardrobe (prendas.npz), recoloured, with faces, hair and extra garments made here. glTF axes: +y up, +z front, metres."""
import numpy as np,json,cv2,math
from scipy.spatial import cKDTree
Z=np.load('/home/claude/gente/prendas.npz',allow_pickle=True); PAR=json.load(open('/home/claude/gente/parents.json'))
J=['Hips','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','face_eye_L','face_eye_R','face_lid_L','face_lid_R','face_fold_L','face_fold_R']
JI={n:i for i,n in enumerate(J)}
FING=[n for n in PAR if 'HandIndex' in n or 'HandMiddle' in n or 'HandRing' in n or 'HandPinky' in n or 'HandThumb' in n]
def up(n):
    while n not in JI: n=PAR[n]
    return n
class M:
    def __init__(s,p,n,uv,W,t): s.p,s.n,s.uv,s.W,s.t=p,n,uv,W,t
    def copy(s): return M(s.p.copy(),s.n.copy(),s.uv.copy(),s.W.copy(),s.t.copy())
    def keep(s,f):
        t=s.t[f]; u,i=np.unique(t,return_inverse=True); return M(s.p[u],s.n[u],s.uv[u],s.W[u],i.reshape(-1,3))
    def normals(s):
        k=np.round(s.p*20000).astype(np.int64); _,i=np.unique(k,axis=0,return_inverse=True); i=i.ravel(); f=np.cross(s.p[s.t[:,1]]-s.p[s.t[:,0]],s.p[s.t[:,2]]-s.p[s.t[:,0]]); a=np.zeros((i.max()+1,3))
        for c in range(3): np.add.at(a,i[s.t[:,c]],f)
        s.n=a[i]/np.maximum(np.linalg.norm(a[i],axis=1,keepdims=True),1e-12); return s
def load(tag,curl=None):
    G=list(Z[tag+'/G']); W0=Z[tag+'/W']; p=Z[tag+'/p'].copy(); n=Z[tag+'/n'].copy(); W=np.zeros((len(p),len(J)))
    if curl is not None:                          # relaxed fingers become the rest shape of the hand
        q=p.copy(); m=n.copy(); 
        for k,g in enumerate(G):
            if g in curl:
                w=W0[:,k:k+1]; A=curl[g]; q+=w*((p@A[:3,:3].T+A[:3,3])-p); m+=w*(n@A[:3,:3].T-n)
        p,n=q,m/np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9)
    for k,g in enumerate(G): W[:,JI[up(g)]]+=W0[:,k]
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); return M(p,n,Z[tag+'/uv'].copy(),W,Z[tag+'/t'].astype(int).copy())
def join(L):
    o=0; P=[];
    for m in L: P.append((m.p,m.n,m.uv,m.W,m.t+o)); o+=len(m.p)
    return M(*[np.concatenate([q[i] for q in P]) for i in range(5)])
def rig(m,j): W=np.zeros((len(m.p),len(J))); W[:,JI[j]]=1; m.W=W; return m
def grid(P,uv,flip=False,wrap=False):
    R,C=P.shape[:2]; i=np.arange(R*C).reshape(R,C); a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(); t=np.concatenate([np.stack([a,c,b],1),np.stack([b,c,d],1)]); t=t[:,::-1] if flip else t
    m=M(P.reshape(-1,3).astype(float),np.zeros((R*C,3)),np.asarray(uv,float).reshape(-1,2),np.zeros((R*C,len(J))),t); return m.normals()
def tri_ok(m):
    a=np.linalg.norm(np.cross(m.p[m.t[:,1]]-m.p[m.t[:,0]],m.p[m.t[:,2]]-m.p[m.t[:,0]]),axis=1); return m.keep(a>1e-10)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rot(ax,a):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
