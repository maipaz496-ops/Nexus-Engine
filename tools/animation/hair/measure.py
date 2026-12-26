"""measure.py walk.bin model.glb : how far the hair goes into the arms, frame by frame (skinned mesh against skinned mesh)."""
import sys,json,struct,numpy as np
from scipy.spatial import cKDTree
def glb(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),d[28+n:]
def acc(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];t={5126:'f4',5123:'u2',5121:'u1',5125:'u4'}[a['componentType']];s=v.get('byteStride',0);o=v.get('byteOffset',0)+a.get('byteOffset',0);w=c*np.dtype(t).itemsize
    if s and s!=w:x=np.stack([np.frombuffer(b,t,c,o+k*s) for k in range(a['count'])])
    else:x=np.frombuffer(b,t,a['count']*c,o).reshape(-1,c)
    x=x.astype(float);return x/(255. if t=='u1' else 65535.) if a.get('normalized') else x
def load(walk):
    d=open(walk,'rb').read();B,N=struct.unpack('<ii',d[:8]);nm=[d[8+64*i:72+64*i].split(b'\0')[0].decode() for i in range(B)];return nm,np.frombuffer(d,'f4',N*B*16,8+64*B).reshape(N,B,4,4).transpose(0,1,3,2).astype(float)
def skin(model,walk):
    j,b=glb(model);nm,G=load(walk);s=j['skins'][0];jn=[j['nodes'][k]['name'] for k in s['joints']];ibm=acc(j,b,s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);M=G[:,[nm.index(x) for x in jn]]@ibm;out={}
    for m in j['meshes']:
        for p in m['primitives']:
            a=p['attributes'];out[j['materials'][p['material']]['name']]=(acc(j,b,a['POSITION']),acc(j,b,a['NORMAL']),acc(j,b,a['JOINTS_0']).astype(int),acc(j,b,a['WEIGHTS_0']),acc(j,b,p['indices']).astype(int).reshape(-1,3))
    return jn,M,out
def deform(M,P,N,J,W):A=np.einsum('nk,nkij->nij',W,M[J]);return np.einsum('nij,nj->ni',A[:,:3,:3],P)+A[:,:3,3],np.einsum('nij,nj->ni',A[:,:3,:3],N)
if __name__=='__main__':
    jn,M,O=skin(sys.argv[2],sys.argv[1]);P,N,J,W,F=O['calle_piel'];ar=(W*np.array([('Arm' in x or 'Hand' in x) for x in jn])[J]).sum(1)>.75
    H=[O[k] for k in O if k.startswith('pelo')];w=[];c=[]
    for f in range(len(M)):
        p,n=deform(M[f],P[ar],N[ar],J[ar],W[ar]);t=cKDTree(p);wo=0;k=0
        for h in H:
            q=[deform(M[f],*h[:4])[0]];q.append(q[0][h[4]].mean(1));q=np.concatenate(q);d,i=t.query(q,k=4);s=np.median(((q[:,None]-p[i])*n[i]).sum(2)/np.linalg.norm(n[i],axis=2),axis=1);b=(d[:,0]<.045)&(s<0);wo=max(wo,-s[b].min() if b.any() else 0);k+=int((s[b]<-.003).sum())
        w.append(wo*1000);c.append(k)
    print('hair in the arms: worst %.1f mm, mean of the worst %.1f mm, points deeper than 3 mm: mean %.0f, most %d'%(max(w),np.mean(w),np.mean(c),max(c)))
