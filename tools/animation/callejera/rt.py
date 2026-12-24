from glb import *
B='mixamorig:'
M=Skel('/home/claude/calle/anim/maniqui.glb');LIB=Skel('/home/claude/nexus-engine/assets/animations/Mixamo_Library.glb');P1=Skel('/home/claude/nexus-engine/assets/animations/NX_Pack1.glb')
I={n[len(B):]:k for n,k in M.idx.items() if n.startswith(B)};NB=len(M.names)
CH={'Hips':'Spine','Spine':'Spine1','Spine1':'Spine2','Spine2':'Neck','Neck':'Head','Head':'HeadTop_End'}
for s in('Left','Right'):CH.update({s+a:s+b for a,b in(('Shoulder','Arm'),('Arm','ForeArm'),('ForeArm','Hand'),('Hand','HandMiddle1'),('UpLeg','Leg'),('Leg','Foot'),('Foot','ToeBase'),('ToeBase','Toe_End'))})
UP=np.array([0,1.,0]);X=np.array([1.,0,0]);Z=np.array([0,0,1.])
class Clip:   # global rotations per bone + hips position
    def __init__(s,G,hip,fps=30,loop=True):s.G=G;s.hip=hip;s.fps=fps;s.loop=loop
    def copy(s):return Clip(s.G.copy(),s.hip.copy(),s.fps,s.loop)
    def pos(s):
        F=len(s.G);p=np.zeros((F,NB,3))
        for k,a in enumerate(M.par):
            if k==I['Hips']:p[:,k]=s.hip
            elif a>=0:p[:,k]=p[:,a]+qr(s.G[:,a],M.t[k])
            else:p[:,k]=M.t[k]
        return p
    def carry(s,names=None):   # bones that are not driven follow their parent rigidly
        for k,a in enumerate(M.par):
            n=M.names[k][len(B):] if M.names[k].startswith(B) else ''
            if a>=0 and n not in CH and n!='Hips' and not n.startswith(('LeftHand','RightHand')):s.G[:,k]=qmul(s.G[:,a],np.broadcast_to(M.r[k],s.G[:,a].shape))
        return s
    def rot(s,bone,q,children=True):   # extra world rotation on a bone and what hangs from it
        ks=[I[bone]]
        if children:
            for k,a in enumerate(M.par):
                if a in ks:ks.append(k)
        for k in ks:s.G[:,k]=qn(qmul(q,s.G[:,k]))
        return s
    def local(s):
        r=np.zeros_like(s.G)
        for k,a in enumerate(M.par):r[:,k]=s.G[:,k] if a<0 else qmul(qc(s.G[:,a]),s.G[:,k])
        t=np.repeat(M.t[None],len(s.G),0);h=I['Hips'];t[:,h]=s.hip;return r,t
def restdir(S,a,b,ix):return S.gt[ix[b]]-S.gt[ix[a]]
def retarget(S,name):
    ix={n[len(B):]:k for n,k in S.idx.items() if n.startswith(B)};_,r,t=S.sample(name);gr,gt=S.fk(r,t);F=len(gr);G=np.repeat(M.gr[None],F,0)
    for n in list(CH):
        if n not in ix:continue
        c=CH[n]
        if c in ix and c in I:A=q2v(restdir(M,n,c,I),restdir(S,n,c,ix))
        else:A=np.array([0,0,0,1.])
        if n in('Hips','Spine','Spine1','Spine2','Neck','Head'):A=np.array([0,0,0,1.])
        D=qmul(gr[:,ix[n]],np.broadcast_to(qc(S.gr[ix[n]]),(F,4)));G[:,I[n]]=qn(qmul(qmul(D,np.broadcast_to(A,(F,4))),np.broadcast_to(M.gr[I[n]],(F,4))))
    sc=M.gt[I['Hips']][1]/S.gt[ix['Hips']][1];hip=gt[:,ix['Hips']]*sc;c=Clip(G,hip);fingers(c,.35);return c.carry()
def fingers(c,curl,spread=0.):
    for s in('Left','Right'):
        H=I[s+'Hand'];g=lambda n:M.gt[I[s+'Hand'+n]];d=g('Middle1')-M.gt[H];n=np.cross(g('Index1')-M.gt[H],g('Pinky1')-M.gt[H]);n/=np.linalg.norm(n);th=g('Thumb3')-g('Thumb1')*0-M.gt[H];n=n*np.sign(np.dot(th-d*np.dot(th,d)/np.dot(d,d),n))
        for f,k in(('Index',.75),('Middle',.95),('Ring',1.1),('Pinky',1.2),('Thumb',.35)):
            par=H;acc_=0.
            for j in(1,2,3,4):
                nm=s+f'Hand{f}{j}'
                if nm not in I:continue
                q=I[nm]
                if j<4:
                    e=g(f'{f}{min(j+1,4)}')-g(f'{f}{j}');ax=np.cross(e,n)
                    if f=='Thumb':ax=np.cross(e,g('Middle2')-g('Thumb2'))
                    acc_+=curl*k*(.8 if j==1 else 1.1);R=qmul(aa(ax,np.array(acc_)),M.gr[q])
                D=qmul(c.G[:,H],np.broadcast_to(qc(M.gr[H]),(len(c.G),4)));c.G[:,q]=qmul(D,np.broadcast_to(R,(len(c.G),4)))
    return c
def ik(c,a,b,e,target,pole=None):
    """two-bone: a -> b -> e reaches target; end bone keeps its world rotation"""
    p=c.pos();A,Bp,E=p[:,I[a]],p[:,I[b]],p[:,I[e]];l1=np.linalg.norm(M.t[I[b]]);l2=np.linalg.norm(M.t[I[e]]);d=target-A;L=np.linalg.norm(d,axis=1);L2=np.clip(L,.05,(l1+l2)*.9985);u=d/L[:,None]
    k=(Bp-A) if pole is None else np.broadcast_to(pole,A.shape);k=k-u*(k*u).sum(1,keepdims=True);k/=np.maximum(np.linalg.norm(k,axis=1,keepdims=True),1e-6)
    x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=np.sqrt(np.maximum(l1*l1-x*x,0));K=A+u*x[:,None]+k*h[:,None];T=A+u*L2[:,None]
    c.G[:,I[a]]=qn(qmul(q2v(Bp-A,K-A),c.G[:,I[a]]));c.G[:,I[b]]=qn(qmul(q2v(E-Bp,T-K),c.G[:,I[b]]));return L/(l1+l2)
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lp(v,n,loop=True):   # box-ish smoothing over n frames (loop: last frame = first)
    w=np.hanning(n+2)[1:-1];w/=w.sum();m=n//2
    if loop:u=v[:-1];q=np.concatenate([u[-m:],u,u[:m]]) if m else u
    else:q=np.concatenate([np.repeat(v[:1],m,0),v,np.repeat(v[-1:],m,0)])
    o=np.stack([np.convolve(q[:,i],w,'valid') for i in range(v.shape[1])],1);return np.concatenate([o,o[:1]]) if loop else o
def resample(c,F,ph=0.):
    n=len(c.G)-1;u=np.linspace(0,n,F)+ph*n;u=u%n if c.loop else np.clip(u,0,n);i=np.floor(u).astype(int);w=u-i;j=np.minimum(i+1,n);return Clip(slerp(c.G[i],c.G[j],w),c.hip[i]*(1-w[:,None])+c.hip[j]*w[:,None],loop=c.loop)
def stick(c,view='side',step=None,H=230,W=130,n=8,lab=''):
    import cv2
    p=c.pos();idx=np.linspace(0,len(p)-(2 if c.loop else 1),n).astype(int);im=np.full((H,W*n,3),28,'u1');S=H/2.05
    for q,f in enumerate(idx):
        ox=W*q+W//2;P=p[f]
        pr=lambda v:(int(ox+(v[2] if view=='side' else -v[0]*-1)*S),int(H-10-v[1]*S))
        cv2.line(im,(W*q,H-10),(W*q+W,H-10),(70,70,70),1)
        for k,a in enumerate(M.par):
            nm=M.names[k]
            if a<=0 or not nm.startswith(B) or M.names[a]=='Rig':continue
            col=(90,190,255) if 'Left' in nm else((255,150,90) if 'Right' in nm else(220,220,220));cv2.line(im,pr(P[a]),pr(P[k]),col,2 if 'Hand' not in nm[-9:] else 1,cv2.LINE_AA)
    cv2.putText(im,lab,(4,14),0,.45,(255,255,255),1);return im
