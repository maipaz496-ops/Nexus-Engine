"""view.py out.png clip:view:n ... : before/after rows of the real character (callejera2.glb skinned with each pack)"""
import sys,ctypes,cv2;sys.path.insert(0,'/home/claude/v13/legs');from glb import *
from scipy.spatial.transform import Rotation as R
L=ctypes.CDLL('/home/claude/v13/legs/ras.so');fp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
import os;C=Skel(os.environ.get('MODEL','/home/claude/calle/callejera2.glb'));j,b=C.j,C.b;B='mixamorig:';sk=j['skins'][0];jn=[C.node.index(n) for n in sk['joints']];ibm=acc(j,b,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
V=[];N=[];J=[];Wt=[];T=[];K=[];o=0
for m in j['meshes']:
    for p in m['primitives']:
        a=p['attributes'];v=acc(j,b,a['POSITION']);w=acc(j,b,a['WEIGHTS_0']);uv=acc(j,b,a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(v),2));V.append(v);N.append(acc(j,b,a['NORMAL']));J.append(acc(j,b,a['JOINTS_0']).astype(int));Wt.append(w/w.sum(1,keepdims=True));T.append(acc(j,b,p['indices']).reshape(-1,3).astype(np.int32)+o);o+=len(v)
        if 'MODEL' in os.environ:K.append(np.full((len(v),3),(140,165,205.)));continue
        mt=j['materials'][p['material']]['pbrMetallicRoughness'];iv=j['bufferViews'][j['images'][j['textures'][mt['baseColorTexture']['index']]['source']]['bufferView']];im=cv2.imdecode(np.frombuffer(b[iv.get('byteOffset',0):][:iv['byteLength']],'u1'),1);h_,w_=im.shape[:2];K.append(im[np.clip((uv[:,1]%1*h_).astype(int),0,h_-1),np.clip((uv[:,0]%1*w_).astype(int),0,w_-1)].astype(float))
V,N,J,Wt,T,K=map(np.concatenate,(V,N,J,Wt,T,K));T=np.ascontiguousarray(T)
def frames(S,nm,phs):
    tt,r,t=S.sample(nm,240);k=[int(round(q*(len(r)-1))) for q in phs];r,t=r[k],t[k];rr=np.repeat(C.r[None],len(r),0);tr=np.repeat(C.t[None],len(r),0)
    for n,x in S.idx.items():
        if n in C.idx and n.startswith(B):rr[:,C.idx[n]]=r[:,x]
    tr[:,C.idx[B+'Hips']]=t[:,S.idx[B+'Hips']];return C.fk(rr,tr)
def draw(gr,gt,view,W=170,H=330,el=8,ymid=.86,scale=175):
    G=np.tile(np.eye(4),(len(jn),1,1));G[:,:3,:3]=R.from_quat(gr[jn]).as_matrix();G[:,:3,3]=gt[jn];M=G@ibm;A=np.einsum('nk,nkij->nij',Wt,M[J]);P=np.einsum('nij,nj->ni',A[:,:3,:3],V)+A[:,:3,3];n=np.einsum('nij,nj->ni',A[:,:3,:3],N);n/=np.linalg.norm(n,axis=1,keepdims=True)
    az={'front':0,'back':180,'side':-90,'q':35}[view];Q=R.from_euler('yx',[-az,el],degrees=True).as_matrix() if 0 else (R.from_euler('x',el,degrees=True)*R.from_euler('y',-az,degrees=True)).as_matrix()
    c=np.array([0,ymid,0]);p=(P-c)@Q.T;nn=n@Q.T;l=np.array([.35,.6,.72]);sh=.42+.75*np.abs(np.clip((nn*l).sum(1),-.25,1));S=np.stack([W/2+p[:,0]*scale,H/2-p[:,1]*scale,-p[:,2]],1).astype('f4')
    im=np.full((H,W,3),(196,190,184),'u1');Z=np.full((H,W),9e9,'f4');gy=np.array([[-3,0,-3],[3,0,-3],[3,0,3],[-3,0,3]])-c;g=gy@Q.T;gp=np.stack([W/2+g[:,0]*scale,H/2-g[:,1]*scale],1).astype(int);cv2.fillPoly(im,[gp],(168,164,160))
    x0=int(W/2);cv2.line(im,(x0,0),(x0,H),(150,146,142),1);cc=np.ascontiguousarray(np.clip(K*sh[:,None],0,255).astype('f4'));im=np.ascontiguousarray(im);L.ras(fp(S),fp(cc),fp(T),len(T),W,H,fp(Z),fp(im));return im
if __name__=='__main__':
    old=Skel('/home/claude/nexus-engine/assets/animations/NX_Callejera.glb');new=Skel('/home/claude/v13/legs/NX_Callejera.glb');rows=[]
    for a in sys.argv[2:]:
        nm,vw,n=a.split(':')[:3];only='new' in a
        for S,t in(((old,'ANTES'),) if not only else ())+((new,'AHORA'),):
            gr,gt=frames(S,'CJ_'+nm,np.linspace(0,1,int(n)+1)[:-1]);r=np.hstack([draw(gr[k],gt[k],vw) for k in range(len(gr))]);
            for col,th in(((0,0,0),3),((255,255,255),1)):cv2.putText(r,f'{t}  {nm} {vw}',(6,18),0,.5,col,th,cv2.LINE_AA)
            rows.append(r)
    cv2.imwrite(sys.argv[1],np.vstack(rows))
