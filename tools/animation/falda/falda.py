# cage of the skirt: positions, weights, and how it follows the thighs. Used by vestir.py
import numpy as np,os,sys
sys.path.insert(0,'/home/claude/nueva');import pose
N='/home/claude/nueva/';ROWS=[.94,.85,.76,.672];TOP=1.03;COL=8;CY=.012
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def cage(P):
    """positions of the bones: on the skirt itself"""
    C=[]
    for z in ROWS:
        for c in range(COL):
            a=2*np.pi*c/COL;d=np.array([np.sin(a),-np.cos(a)]);k=np.abs(P[:,2]-z)<.03;q=P[k];u=(q[:,:2]-[0,CY]);l=np.linalg.norm(u,axis=1);w=np.maximum((u@d)/l,0)**24+1e-9;r=(l*w).sum()/w.sum();C.append([d[0]*r,CY+d[1]*r,z])
    return np.array(C)
def weights(P):
    """n x (1+24): hips first"""
    n=len(P);W=np.zeros((n,1+len(ROWS)*COL));z=P[:,2];a=(np.arctan2(P[:,0],-(P[:,1]-CY))/(2*np.pi)*COL)%COL;c=a.astype(int)%COL;f=sm(0,1,a-np.floor(a));L=[TOP]+ROWS
    for i in range(n):
        zz=z[i];r=0
        while r<len(L)-2 and zz<L[r+1]:r+=1
        t=float(np.clip((L[r]-zz)/(L[r]-L[r+1]),0,1.35));c0,c1=c[i],(c[i]+1)%COL
        t=min(t,1.)
        for rr,ww in((r-1,1-t),(r,t)):
            if rr<0:W[i,0]+=ww
            else:W[i,1+rr*COL+c0]+=ww*(1-f[i]);W[i,1+rr*COL+c1]+=ww*f[i]
    return W
def terms(M,names,rig0):
    """direction of the thighs against the hips (blender axes)"""
    H=M[names.index('mixamorig:Hips')][:3,:3];d=[]
    for s in('Left','Right'):
        A=rig0['mixamorig:%sUpLeg'%s];K=rig0['mixamorig:%sLeg'%s];m=M[names.index('mixamorig:%sUpLeg'%s)];e=K-A;e/=np.linalg.norm(e);v=H.T@(m[:3,:3]@e)-e;d+=[v[0],v[2],-v[1]]          # engine axes
    return np.array(d+[d[i]*d[j] for i in range(6) for j in range(i,6)]+[1.])
def data():
    out=[]
    for clip,f,step in(('CJ_Walk','tela.npz',3),('CJ_Run','tela_CJ_Run.npz',2),('CJ_Sprint','tela_CJ_Sprint.npz',2),('CJ_Idle','tela_CJ_Idle.npz',10),('CJ_Air','tela_CJ_Air.npz',8),('MOVES2','tela_MOVES2.npz',3),('MOVES5','tela_MOVES5.npz',3)):
        if not os.path.exists(N+f):print('no',f);continue
        o=np.load(N+f)['out'];o=o[:400] if clip.startswith('MOVES') else o;n=len(o);wk,M=pose.moves(n,int(clip[5:])) if clip.startswith('MOVES') else pose.series(n,clip)
        for k in range(64,n+1,step):out.append((clip,o[k-1].astype(float),M[k],wk.names))
    return out
def fit(P,follow,rig0,D,skin=None):
    W=weights(P);low=P[:,2]<TOP-.005;A=W[low][:,1:];reg=.25;Q=np.linalg.inv(A.T@A+reg*np.eye(A.shape[1]))@A.T;T=[];F=[];G=[];Hs=[]
    for clip,o,M,nm in D:
        g=follow(o);H=M[nm.index('mixamorig:Hips')];loc=(g-H[:3,3])@H[:3,:3];T.append(Q@(loc-P)[low]);F.append(terms(M,nm,rig0));G.append(g);Hs.append(H)
    T=np.array(T);F=np.array(F);G=np.array(G);wt=np.array([.6 if c.startswith('M') else 1.6 for c,*_ in D])[:,None];lam=np.diag([.02]*6+[.05]*21+[.02])*len(F)*.01
    TG=np.stack([T[:,:,0],T[:,:,2],-T[:,:,1]],2);K=np.linalg.solve((F*wt).T@F+lam,(F*wt).T@TG.reshape(len(T),-1)).T      # 3 for each bone x 28, engine axes
    def place(f,k=None):
        t=(K@F[f]).reshape(-1,3);t=np.c_[t[:,0],-t[:,2],t[:,1]];H=Hs[f];return (P+W[:,1:]@t)@H[:3,:3].T+H[:3,3]
    if skin:      # where a leg would come out, the goal moves outwards and everything is fitted again
        from scipy.spatial import cKDTree
        lo=np.where(P[:,2]<.985)[0];T0=TG.copy();sel=range(len(D));tr=[]
        for f in sel:
            Bp,Bn=skin(D[f][2],D[f][3]);tr.append((cKDTree(Bp),Bp,Bn))
        S=(F*wt).T@F+lam;push=np.zeros_like(T0);A2=A.T@A+reg*np.eye(A.shape[1])
        for it in range(14):
            deep=[];sh=0
            for f in sel:
                t_,Bp,Bn=tr[f];p=place(f)[lo];d,i=t_.query(p,k=4);h=((p[:,None]-Bp[i])*Bn[i]).sum(2).mean(1);n=Bn[i].mean(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;b=(h<.0045)&(d[:,0]<.05);mv=np.zeros((len(P),3));mv[lo]=n*(np.clip(.0045-h,0,.03)*b)[:,None];mv=mv@Hs[f][:3,:3]
                w=W[:,1:]*(np.linalg.norm(mv,axis=1)>0)[:,None];c=(w.T@mv)/(w.sum(0)[:,None]+.35);push[f]+=.75*np.stack([c[:,0],c[:,2],-c[:,1]],1);deep.append(h[d[:,0]<.05].min());sh+=(h<-.002).sum()
            K[:]=np.linalg.solve(S,(F*wt).T@(T0+push).reshape(len(D),-1)).T
            if it%4==0 or it==13:print('skirt pass %d: %d points inside, deepest %.1f mm'%(it,sh,min(deep)*1e3))
    er=np.array([np.linalg.norm(place(f)-G[f],axis=1)[low] for f in range(len(F))]);cs=[c for c,*_ in D]
    for c in dict.fromkeys(cs):i=[j for j,x in enumerate(cs) if x==c];print('skirt %-9s mean %.1f mm, 95%% %.1f mm'%(c,er[i].mean()*1e3,np.percentile(er[i],95)*1e3))
    return W,K,place,G

def write(K):
    n,m=K.shape;open('/home/claude/nexus-engine/engine/animation/Skirt.inc','w').write('constexpr int kCage=%d, kTerms=%d;\nconst float kSkirt[kCage*3][kTerms]={\n'%(n//3,m)+',\n'.join('{'+','.join('%.4gf'%x if '.' in '%.4g'%x or 'e' in '%.4g'%x else '%.1ff'%x for x in r)+'}' for r in K)+'};\n')
