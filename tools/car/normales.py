"""normales.py a.glb [b.glb...] : smooths the normals of the painted body (material *_pintura) so that reflections run clean over it. Creases sharper than 38 degrees stay. Pieces of several files are smoothed together (body and door), in place."""
import sys,json,struct,numpy as np
from scipy.spatial import cKDTree
CT={5120:'i1',5122:'<i2',5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}
F=[];P=[];N=[];T=[];base=0
for f in sys.argv[1:]:
    b=bytearray(open(f,'rb').read());n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o0=28+n;ref=[]
    def view(i,c):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=np.dtype(CT[a['componentType']]);s=v.get('byteStride') or t.itemsize*c;o=o0+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],c),t,b,o,(s,t.itemsize)),a
    for m in j['meshes']:
        for p in m['primitives']:
            if not j['materials'][p['material']]['name'].endswith('_pintura'):continue
            q,a=view(p['attributes']['POSITION'],3);w,an=view(p['attributes']['NORMAL'],3);I,_=view(p['indices'],1);k={'i1':127.,'<i2':32767.}.get(CT[an['componentType']],1.)
            P.append(q.astype(float));N.append(w/k);T.append(I.reshape(-1,3).astype(int)+base);ref.append((w,k,base,len(q)));base+=len(q)
    F.append((f,b,ref))
P=np.concatenate(P);N=np.concatenate(N);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;T=np.concatenate(T);ext=np.ptp(P,0).max();R=.055*ext/4.7;t=cKDTree(P);d,i=t.query(P,k=64,distance_upper_bound=R);ok=np.isfinite(d);i[~ok]=0
ar=np.zeros(len(P));g=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)
for c in range(3):np.add.at(ar,T[:,c],g/3)
O=N.copy()
for _ in range(5):
    w=np.exp(-(np.where(ok,d,9)/(R*.55))**2)*ok*ar[i];c=(N[i]*N[:,None]).sum(2);w*=np.clip((c-.78)/.12,0,1);M=(N[i]*w[:,:,None]).sum(1)+N*1e-9;N=M/np.linalg.norm(M,axis=1,keepdims=True)
print('vertices',len(P),'mean turn %.1f deg, most %.1f'%(np.degrees(np.arccos(np.clip((N*O).sum(1),-1,1))).mean(),np.degrees(np.arccos(np.clip((N*O).sum(1),-1,1))).max()))
for f,b,ref in F:
    for w,k,s,n in ref:w[:]=np.round(N[s:s+n]*k) if k>1 else N[s:s+n]
    del ref[:];open(f,'wb').write(bytes(b))
