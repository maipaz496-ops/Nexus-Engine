import os,sys,io,contextlib;os.environ['MODEL']='/home/claude/calle/anim/maniqui.glb'
from view import *
from scipy.spatial import cKDTree
with contextlib.redirect_stdout(io.StringIO()):import gait
from gait import WALK,RUN,SPRINT,gait as GT,body
nm=[j['nodes'][n]['name'].replace(B,'') for n in sk['joints']]
g=lambda f:(Wt*np.array([f(x) for x in nm],float)[J]).sum(1)
arm=np.flatnonzero(g(lambda x:('ForeArm' in x or 'Hand' in x))>.9)[::2];bod=np.flatnonzero(g(lambda x:x in('Hips','Spine','Spine1','Spine2','LeftUpLeg','RightUpLeg'))>.97)
def test(c,m=12):
    n=len(c.G)-1;o=[]
    for f in range(m):
        k=f*n//(2*m);p=c.pos()[k];gi=[gait.M.idx[j['nodes'][q]['name']] for q in sk['joints']]
        G=np.tile(np.eye(4),(len(jn),1,1));G[:,:3,:3]=R.from_quat(c.G[k][gi]).as_matrix();G[:,:3,3]=p[gi];MM=G@ibm
        def sk_(ix):A=np.einsum('nk,nkij->nij',Wt[ix],MM[J[ix]]);return np.einsum('nij,nj->ni',A[:,:3,:3],V[ix])+A[:,:3,3],np.einsum('nij,nj->ni',A[:,:3,:3],N[ix])
        a,_=sk_(arm);b,nb=sk_(bod);d,i=cKDTree(b).query(a);sg=((a-b[i])*nb[i]).sum(1);k2=d<.05;o.append(sg[k2].min()*100 if k2.any() else 5.)
    return np.array(o)
def B3(w,o,t,e=None):
    if w=='w':return body(.016,-.022,.012,.27,3,5,3,3,7,1.5,(2,21,0),e or (19,7),o,t)
    if w=='r':return body(.013,-.022,-.034,.135,7,7,4.5,8,12,2.5,(-9,32,0),e or (86,6),o,t)
    return body(.010,-.030,-.027,.105,10,8,4.5,13,15,2.5,(-4,50,0),e or (86,8),o,t)
if __name__=='__main__':
    for w,d in(('w',WALK),('r',RUN),('s',SPRINT)):
        T,v={'w':(.94,1.45),'r':(.7,3.2),'s':(.58,5.4)}[w]
        for o in ((12,-3),(16,-4),(19,-5)):
            for t in ((9,5),(0,12),(-8,18),(-16,22)):
                with contextlib.redirect_stdout(io.StringIO()):c=GT('x',T,v,dict(d,body=B3(w,o,t)))
                print(w,o,t,' '.join('%.1f'%x for x in test(c)),flush=True)
