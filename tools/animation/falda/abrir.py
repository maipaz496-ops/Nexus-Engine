# keeps the cage as it is everywhere and opens it where a leg came through (crouching)
import sys,re,subprocess,numpy as np
sys.path.insert(0,'/home/claude/nexus-engine/tools/animation/hair');import measure as m
from scipy.spatial import cKDTree
G='/home/claude/nexus-engine/assets/models/callejera.glb';A='/home/claude/nexus-engine/assets/animations/'
K0=np.array([[float(x) for x in l.split(',')] for l in re.findall(r'\{([-\d.e+,]+)\}',open('Skirt_antes.inc').read().replace('f',''))]);assert K0.shape==(96,28)
MV=[('CJ_Stand',0,20,2.),('CJ_Idle',0,6,2.),('CJ_IdleB',0,6,2.),('CJ_Walk',1.45,2,2.),('CJ_Run',3.6,2,2.),('CJ_Sprint',5.8,2,2.),('CJ_RunStop',0,3,1.5),('CJ_JumpUp',2,3,1.5),('CJ_Air',2,4,1.5),('CJ_Fall',2,4,1.5),('CJ_LandSoft',0,3,1.5),('CJ_LandHard',0,3,1.5),('CJ_LandRun',2,3,1.5),('CAR',0,4,2.),('RY_Crouch',0,4,2.),('RY_CrouchWalk',1,2,2.)]
S=[]
bindP=None
for c,v,st,w in MV:
    subprocess.run(['./poses',G,A+('NX_Royale' if c[:2]=='RY' else 'NX_Callejera')+'.glb',c,str(v),'60','/tmp/rv.bin'],check=True);jn,M,O=m.skin(G,'/tmp/rv.bin')
    if bindP is None:
        j,b=m.glb(G);ibm=m.acc(j,b,j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);B=np.linalg.inv(ibm);ix=lambda n:jn.index('mixamorig:'+n);nz=lambda x:x/np.linalg.norm(x);down=[nz(B[ix(s+'Leg')][:3,3]-B[ix(s+'UpLeg')][:3,3]) for s in('Left','Right')];bindP=1
        P0,N0,J,W,F=O['calle_vestido'];D=np.zeros((len(P0),len(jn)));np.add.at(D,(np.arange(len(P0))[:,None].repeat(4,1),J),W);sk=[jn.index('skirt_%02d'%i) for i in range(32)];WS=D[:,sk];DN=D.copy();DN[:,sk]=0;legs=O['calle_piel_piernas'];lo=np.where((P0[:,1]<.975)&(P0[:,1]>.5))[0]
        d,i=cKDTree(legs[0]).query(P0[lo],k=4);h=np.median(((P0[lo][:,None]-legs[0][i])*legs[1][i]).sum(2),1);lo=lo[~((d[:,0]<.05)&(h<.0005))];h=np.linalg.norm(P0[lo][:,None]-P0[lo][None],axis=2) if 0 else None
    for f in range(0,60,st):
        Mf=M[f];H=Mf[ix('Hips')];R=H[:3,:3];v_=[]
        for s,sd in enumerate(('Left','Right')):
            a=(Mf[ix(sd+'UpLeg')]@B[ix(sd+'UpLeg')])[:3,3];k=(Mf[ix(sd+'Leg')]@B[ix(sd+'Leg')])[:3,3];v_+=list(R.T@nz(k-a)-down[s])
        fe=np.array(v_+[v_[a]*v_[b] for a in range(6) for b in range(a,6)]+[1.]);ph=np.c_[P0,np.ones(len(P0))];p1=np.einsum('nk,kij,nj->ni',DN[:,:],Mf,ph)[:,:3]+WS.sum(1)[:,None]*(ph@H.T)[:,:3]
        q,n=m.deform(Mf,*legs[:4]);S.append((c,w,fe,p1,R,q,n/np.linalg.norm(n,axis=1)[:,None],cKDTree(q)))
FE=np.array([s[2] for s in S]);w=np.array([s[1] for s in S])[:,None];T0=FE@K0.T;push=np.zeros_like(T0);lam=np.eye(28)*1e-4*len(S)
K=K0.copy()
# free legs everywhere: the old rule must also hold away from the clips
r=np.random.default_rng(1);X=[]
for _ in range(400):
    v_=[]
    for s in range(2):
        a,z=np.radians(r.uniform(-40,75)),np.radians(r.uniform(-6,14))*(1 if s==0 else -1);v_+=[np.sin(z),1-np.cos(a)*np.cos(z),np.sin(a)]
    X.append(v_+[v_[a]*v_[b] for a in range(6) for b in range(a,6)]+[1.])
X=np.array(X);wx=.35
AA=(FE*w).T@FE+wx*X.T@X+lam
for it in range(24):
    tot=0;deep={}
    for k,(c,_,fe,p1,R,q,n,t) in enumerate(S):
        off=(K@fe).reshape(32,3);p=p1+(WS@off)@R.T;x=p[lo];d,i=t.query(x,k=4);h=np.median(((x[:,None]-q[i])*n[i]).sum(2),1);nn=n[i].mean(1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;lim=.0035;b=(h<lim)&(d[:,0]<.05)
        deep[c]=max(deep.get(c,0),-(h[b].min()) if b.any() else 0);tot+=(h[b]<-.002).sum();mv=np.zeros((len(P0),3));mv[lo]=nn*(np.clip(lim-h,0,.03)*b)[:,None];mv=mv@R;ww=WS*(np.linalg.norm(mv,axis=1)>0)[:,None];push[k]+=.7*((ww.T@mv)/(ww.sum(0)[:,None]+.35)).ravel()
    if it%6==0 or it==23:print(it,'points inside',tot,{a:round(b*1e3,1) for a,b in deep.items()},flush=True)
    if it<23:K=np.linalg.solve(AA,((FE*w).T@(T0+push)+wx*X.T@(X@K0.T)+lam@K0.T)).T
print('change of the cage in the clips of the city, mm: max %.1f mean %.1f'%(np.abs((FE@(K-K0).T))[[not s[0].startswith('RY') for s in S]].max()*1e3,np.abs((FE@(K-K0).T))[[not s[0].startswith('RY') for s in S]].mean()*1e3))
fm=lambda x:'%.4gf'%x if '.' in '%.4g'%x or 'e' in '%.4g'%x else '%.1ff'%x
open('Skirt_nuevo.inc','w').write('constexpr int kCage=32, kTerms=28;\nconst float kSkirt[kCage*3][kTerms]={\n'+',\n'.join('{'+','.join(map(fm,r)) +'}' for r in K)+'};\n')
