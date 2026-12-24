# planted-foot speed error and lowest shoe point, on the real skinned mesh
import sys,json;sys.path.insert(0,'/home/claude/v13/legs');from glb import *
S=Skel(sys.argv[1]);meta={c['name']:c for c in json.load(open(sys.argv[1][:-3]+'json'))['clips']};C=Skel('/home/claude/calle/callejera2.glb');B='mixamorig:';j,b=C.j,C.b
sk=j['skins'][0];jn=[C.node.index(n) for n in sk['joints']];ibm=acc(j,b,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
V=[];JJ=[];WW=[]
for m in j['meshes']:
    for p in m['primitives']:
        a=p['attributes'];v=acc(j,b,a['POSITION']);w=acc(j,b,a['WEIGHTS_0']);w/=w.sum(1,keepdims=True);k=v[:,1]<.13;V.append(v[k]);JJ.append(acc(j,b,a['JOINTS_0'])[k].astype(int));WW.append(w[k])
V,JJ,WW=map(np.concatenate,(V,JJ,WW));print('shoe verts',len(V))
from scipy.spatial.transform import Rotation as R
for nm in sys.argv[2].split(','):
    tt,r,t=S.sample(nm,120);rr=np.repeat(C.r[None],len(r),0);tr=np.repeat(C.t[None],len(r),0)
    for n,k in S.idx.items():
        if n in C.idx and n.startswith(B):rr[:,C.idx[n]]=r[:,k]
    h=C.idx[B+'Hips'];tr[:,h]=t[:,S.idx[B+'Hips']];gr,gt=C.fk(rr,tr);out=[];ys=[]
    for f in range(len(r)):
        G=np.tile(np.eye(4),(len(jn),1,1));G[:,:3,:3]=R.from_quat(gr[f,jn]).as_matrix();G[:,:3,3]=gt[f,jn];MM=G@ibm;vh=np.c_[V,np.ones(len(V))];P=np.zeros((len(V),3))
        for q in range(4):P+=WW[:,q:q+1]*np.einsum('nij,nj->ni',MM[JJ[:,q],:3],vh)
        ys.append([P[V[:,0]>0,1].min(),P[V[:,0]<0,1].min()])
    ys=np.array(ys);msg=f'{nm} mesh lowest {ys.min()*100:.1f} cm at {ys.min(1).argmin()/len(ys):.2f}'
    if 'speed' in meta[nm]:
        v=meta[nm]['speed'];T=meta[nm]['duration']
        for i,s in enumerate(('left','right')):
            st,du=meta[nm]['contacts'][s];ph=(np.arange(len(r))/(len(r)-1)-st)%1;k=(ph>.03)&(ph<du-.03)
            p=gt[:,C.idx[B+s.capitalize()+'ToeBase']];vz=np.gradient(p[:,2],tt);vx=np.gradient(p[:,0],tt);kk=k&(p[:,1]<.052);msg+=f' | {s} stance speed {-vz[kk].mean():.2f} (sd {vz[kk].std():.2f}, x {np.abs(vx[kk]).max():.2f}) of {v}, sole {ys[k,i].min()*100:.1f}..{ys[k,i].max()*100:.1f} cm, swing min {ys[(ph>du+.05)&(ph<.95),i].min()*100:.1f}'
    print(msg)
