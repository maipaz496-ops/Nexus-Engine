# deepest arm-in-body penetration (cm): arm = verts mostly on forearm/hand, body = verts on torso/hips/thighs
import os,sys
from view import *
from scipy.spatial import cKDTree
nm=[j['nodes'][n]['name'].replace(B,'') for n in sk['joints']]
g=lambda f:(Wt*np.array([f(x) for x in nm],float)[J]).sum(1)
arm=g(lambda x:('ForeArm' in x or 'Hand' in x))>.9;bod=g(lambda x:x in('Hips','Spine','Spine1','Spine2','LeftUpLeg','RightUpLeg'))>.97
S=Skel('NX_Callejera.glb')
for c in ('Walk','Run','Sprint'):
    ph=np.arange(24)/24;gr,gt=frames(S,'CJ_'+c,ph);o=[]
    for f in range(24):
        G=np.tile(np.eye(4),(len(jn),1,1));G[:,:3,:3]=R.from_quat(gr[f][jn]).as_matrix();G[:,:3,3]=gt[f][jn];A=np.einsum('nk,nkij->nij',Wt,(G@ibm)[J]);P=np.einsum('nij,nj->ni',A[:,:3,:3],V)+A[:,:3,3];n=np.einsum('nij,nj->ni',A[:,:3,:3],N);n/=np.linalg.norm(n,axis=1,keepdims=True)
        d,i=cKDTree(P[bod]).query(P[arm]);sg=((P[arm]-P[bod][i])*n[bod][i]).sum(1);k=d<.05;o.append((sg[k].min()*100 if k.any() else 9,(np.count_nonzero(sg[k]<-.004))))
    print(c,' '.join('%.1f/%d'%x for x in o))
