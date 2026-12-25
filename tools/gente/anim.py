from anim0 import *
FPS=20
def bas(s):
    h=REST[s+'Hand'][:3,3]; f=REST[s+'HandMiddle1'][:3,3]-h; f/=np.linalg.norm(f); a=REST[s+'HandIndex1'][:3,3]-REST[s+'HandPinky1'][:3,3]; a-=f*(a@f); a/=np.linalg.norm(a); n=np.cross(f,a)*(1 if s=='Left' else -1); return np.stack([f,a,n],1)   # fingers, towards the index, out of the palm
HB={s:bas(s) for s in ('Left','Right')}
def turn(G,n,R):
    """rotate joint n and everything below it, in model axes, about itself"""
    p=G[n][:3,3].copy(); T=np.eye(4); T[:3,:3]=R; T[:3,3]=p-R@p; st=[IX[n]]
    while st: i=st.pop(); G[NM[i]]=T@G[NM[i]]; st+=N[i].get('children',[])
def between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=np.clip(a@b,-1,1); s=np.linalg.norm(v); return np.eye(3) if s<1e-8 else rot(v,math.atan2(s,c))
def reach(G,s,t,pole,F=None,P=None):
    a,e,h=(G[s+k][:3,3].copy() for k in ('Arm','ForeArm','Hand')); l1,l2=np.linalg.norm(e-a),np.linalg.norm(h-e); d=t-a; D=min(np.linalg.norm(d),(l1+l2)*.995); d=d/np.linalg.norm(d); x=(l1*l1+D*D-l2*l2)/(2*D); y=math.sqrt(max(0,l1*l1-x*x)); o=pole-d*(pole@d); o/=np.linalg.norm(o); E=a+d*x+o*y
    turn(G,s+'Arm',between(e-a,E-a)); h=G[s+'Hand'][:3,3]; turn(G,s+'ForeArm',between(h-E,a+d*D-E))
    if F is not None:
        F=F/np.linalg.norm(F); P=P-F*(P@F); P/=np.linalg.norm(P); want=np.stack([F,np.cross(P,F)*(1 if s=='Left' else -1),P],1); now=(G[s+'Hand']@IB[s+'Hand'])[:3,:3]@HB[s]; turn(G,s+'Hand',want@now.T)
def ch(G,p): M=G['Spine2']@IB['Spine2']; return M[:3,:3]@np.asarray(p,float)+M[:3,3]
def cd(G,p): return (G['Spine2']@IB['Spine2'])[:3,:3]@np.asarray(p,float)
V=lambda *a:np.array(a,float)
def calm(L,k,names=('Hips','Spine','Spine1','Spine2')):
    for n in names:
        if n in L: A=L[n]; R=A[:3,:3]@LT[n][:3,:3].T; ang=math.acos(np.clip((np.trace(R)-1)/2,-1,1)); ax=V(R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]); A[:3,:3]=(rot(ax,ang*k) if ang>1e-5 else np.eye(3))@LT[n][:3,:3]
    return L
def head(G,yaw,pitch,roll=0): turn(G,'Neck',rot([0,1,0],yaw*.4)@rot([1,0,0],pitch*.4)); turn(G,'Head',rot([0,1,0],yaw*.6)@rot([1,0,0],pitch*.6)@rot([0,0,1],roll))
sn=lambda t,T,k,p=0.:math.sin(2*np.pi*k*t/T+p)
def legs(base,t):                                   # base clip and its body motion
    return fk(sample(base,t%dur(base)))
W=dur('CJ_Walk'); I=dur('CJ_Idle')
def quieto(t): return legs('CJ_Idle',t)
def camina(t): return legs('CJ_Walk',t)
def camina_h(t): return fk(calm(sample('CJ_Walk',t%W),.55))
def charla_a(t):
    G=legs('CJ_Idle',t); T=6.; e=lambda c,w:math.exp(-((((t-c+T/2)%T)-T/2)/w)**2); a=e(1.2,.7); b=e(3.4,.8); q=e(5.0,.5); f=.35+.65*max(a,b,q)
    for s,g in (('Left',1),('Right',-1)):
        k=.55 if s=='Left' else 1.; p=V(g*(.15+.10*b*k+.03*sn(t,T,2,g)),1.03+.13*a*k+.07*b+.10*q*(s=='Right')+.012*sn(t,T,5,g*2),.24+.05*a+.05*sn(t,T,3,g)*f); reach(G,s,ch(G,p),cd(G,V(g*.8,-1,-.35)),cd(G,V(-g*(.45-.5*b),.22+.45*a,1)),cd(G,V(-g*.6,.75,-.1)))
    head(G,.10*sn(t,T,1),.05*sn(t,T,3)+.06*q,.03*sn(t,T,2)); return G
def charla_b(t):
    G=legs('CJ_Idle',t); T=6.; e=lambda c,w:math.exp(-((((t-c+T/2)%T)-T/2)/w)**2); a=e(1.6,.5)+e(2.5,.35); b=e(4.6,.8); reach(G,'Left',ch(G,V(.225,.985,.035)),cd(G,V(1,0,-.55)),cd(G,V(-.9,-.35,.25)),cd(G,V(-.35,-.2,-.9)))
    p=V(-.17-.10*b,1.05+.17*a+.10*b,.25+.03*sn(t,T,4)); reach(G,'Right',ch(G,p),cd(G,V(-.8,-1,-.3)),cd(G,V(.35-.6*b,.35+.6*a,1)),cd(G,V(.6,.6-.5*a,.1))); head(G,-.08+.08*sn(t,T,1),.05*sn(t,T,4),-.05*b); return G
def cruzado(t):
    G=legs('CJ_Idle',t); T=6.; b=.006*sn(t,T,2); reach(G,'Left',ch(G,V(-.105,1.135+b,.150)),cd(G,V(1,-1,.0)),cd(G,V(-1,.30,-.15)),cd(G,V(.1,.1,-1))); reach(G,'Right',ch(G,V(.095,1.105+b,.175)),cd(G,V(-1,-1,.0)),cd(G,V(1,.28,-.30)),cd(G,V(-.1,.1,-1))); head(G,.06*sn(t,T,1),.05+.05*max(0,sn(t,T,4))**2,.04); return G
def _tel(G,t,T,b=1.):
    reach(G,'Right',ch(G,V(-.075,1.185+.006*sn(t,T,2),.245)),cd(G,V(-.7,-1,-.1)),cd(G,V(.30,.92,.25)),cd(G,V(.1,.30,-1))); head(G,.06,.36+.03*sn(t,T,1)); return G
def celular(t): return _tel(legs('CJ_Idle',t),t,6.)
def camina_cel(t): return _tel(camina_h(t),t,W)
def _par(G): reach(G,'Right',ch(G,V(-.165,1.145,.185)),cd(G,V(-.5,-1,-.45)),cd(G,V(.75,.10,.65)),cd(G,V(.65,.05,-.75))); return G
def quieto_par(t): return _par(legs('CJ_Idle',t))
def camina_par(t): return _par(camina_h(t))
def saluda(t):
    G=legs('CJ_Idle',t); reach(G,'Right',ch(G,V(-.265+.035*sn(t,2.,3),1.42,.13)),cd(G,V(-1,-1,-.2)),cd(G,V(.22*sn(t,2.,3)-.08,1,.05)),cd(G,V(.05,0,1))); head(G,0,-.03,.06); return G
def trabaja(t):
    G=legs('CJ_Idle',t); T=6.
    for s,g in (('Left',1),('Right',-1)): k=1. if s=='Right' else .25; reach(G,s,ch(G,V(g*.13+.05*k*sn(t,T,6),1.00,.31+.045*k*sn(t,T,6,1.57))),cd(G,V(g*.9,-1,-.3)),cd(G,V(-g*.35,-.18,1)),cd(G,V(0,-1,-.15)))
    head(G,.05*sn(t,T,1),.22+.04*sn(t,T,2)); return G
def corre(t): return legs('CJ_Run',t)
def corre_lluvia(t): G=legs('CJ_Run',t); reach(G,'Left',(G['Head']@IB['Head']@V(.045,1.765,.06,1))[:3],cd(G,V(1,.3,-.1)),cd(G,V(-1,.15,.25)),V(0,-1,0)); return G
SP={'CJ_Walk':1.45,'CJ_Run':None}
CLIPS=[('quieto',quieto,I,0),('camina',camina,W,1.45),('camina_h',camina_h,W,1.45),('charla_a',charla_a,6.,0),('charla_b',charla_b,6.,0),('cruzado',cruzado,6.,0),('celular',celular,6.,0),('camina_cel',camina_cel,W,1.45),('quieto_par',quieto_par,6.,0),('camina_par',camina_par,W,1.45),('saluda',saluda,2.,0),('trabaja',trabaja,6.,0),('corre',corre,dur('CJ_Run'),-1),('corre_lluvia',corre_lluvia,dur('CJ_Run'),-1)]
def pal(G): return np.array([(G[n]@IB[n]) for n in J])
def bake(f,T):
    n=max(8,int(round(T*FPS))) if T>1.2 else 24; return np.array([pal(f(T*i/n)) for i in range(n)])
def skin(m,P): W=np.einsum('vj,jab->vab',m.W,P); return np.einsum('vab,vb->va',W[:,:3,:3],m.p)+W[:,:3,3], np.einsum('vab,vb->va',W[:,:3,:3],m.n)
