from author import *
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
D2=math.pi/180
def K(T,F,keys,loop=False):   # keys: [(t,v)...] smooth curve sampled at F frames
    k=np.array(keys,float);t=np.linspace(0,T,F)
    if len(k)==1:return np.full(F,k[0,1])
    if loop:return CS(k[:,0],k[:,1],bc_type='periodic')(t)
    return PC(k[:,0],k[:,1])(t)
def build(T,F,p,loop=False,hands=None):
    """p: name -> number | key list. degrees / metres. feet are world targets of the flat foot (x,z offsets from rest), lift, pitch, yaw."""
    g=lambda n,d=0.:(K(T,F,p[n],loop) if isinstance(p.get(n,d),list) else np.full(F,float(p.get(n,d))))
    G=np.repeat(M.gr[None],F,0);hip=np.repeat(M.gt[I['Hips']][None],F,0).copy();c=Clip(G,hip,(F-1)/T,loop);c.T=T
    hip[:,0]+=g('hx');hip[:,1]+=g('hy');hip[:,2]+=g('hz')
    E=lambda pit,yaw,rol:qmul(qmul(aa(UP,yaw*D2),aa(X,pit*D2)),aa(Z,rol*D2))       # pitch + = forward, yaw + = to her left, roll + = leans to her right (viewer left)
    H=E(g('hp'),g('hyw'),g('hr'));S=E(g('sp'),g('sy'),g('sr'));id_=np.tile([0,0,0,1.],(F,1));W={'Hips':H}
    for i,n in enumerate(('Spine','Spine1','Spine2')):W[n]=qn(qmul(H,slerp(id_,S,np.full(F,(i+1)/3))))
    HD=E(g('dp'),g('dy'),g('dr'));W['Neck']=slerp(W['Spine2'],HD,np.full(F,.45));W['Head']=HD
    for n,q in W.items():G[:,I[n]]=qn(qmul(q,np.broadcast_to(M.gr[I[n]],(F,4))))
    ch=W['Spine2']
    for s,k,q in(('Left',1,'L'),('Right',-1,'R')):
        gg=lambda n,d=0.:g(q+n,p.get('A'+n,d)) if q+n in p or 'A'+n not in p else g('A'+n)
        sh=qmul(ch,aa(Z,gg('sh')*k*D2));G[:,I[s+'Shoulder']]=qn(qmul(sh,np.broadcast_to(M.gr[I[s+'Shoulder']],(F,4))))
        up=qmul(ch,qmul(qmul(aa(X,-gg('f')*D2),aa(Z,gg('o',12)*k*D2)),aa(UP,-gg('t',12)*k*D2)));fo=qmul(up,aa(X,-gg('e',18)*D2))
        for b,a_,w in((s+'Arm',s+'ForeArm',up),(s+'ForeArm',s+'Hand',fo)):
            r=M.gt[I[a_]]-M.gt[I[b]];A=q2v(r,np.array([0,-1.,0]));G[:,I[b]]=qn(qmul(w,np.broadcast_to(qmul(A,M.gr[I[b]]),(F,4))))
        A=q2v(M.gt[I[s+'HandMiddle1']]-M.gt[I[s+'Hand']],np.array([0,-1.,0]));G[:,I[s+'Hand']]=qn(qmul(qmul(fo,aa(X,-gg('w',4)*D2)),np.broadcast_to(qmul(A,M.gr[I[s+'Hand']]),(F,4))))
    c.carry()
    if hands:
        hands(c,g)
    for s,k,q in(('Left',1,'L'),('Right',-1,'R')):
        yaw=g(q+'fy',10*k)*D2;pit=g(q+'fp')*D2;fq=mkfoot(yaw,pit);piv=g(q+'piv',0.);base=ball(s)+np.stack([g(q+'fx'),g(q+'fl'),g(q+'fz')],1)
        # rotates about the ball when the toes point down, about the heel when they point up
        fl=mkfoot(yaw,pit*0);an=base+qr(fl,ANK[s]-ball(s));he=base+qr(fl,heel(s)-ball(s));an=np.where((pit<0)[:,None],base+qr(fq,ANK[s]-ball(s)),he+qr(fq,ANK[s]-heel(s)))
        pole=qr(mkfoot(yaw*.7,pit*0),Z);pole=pole+np.stack([g(q+'kx')*k,pole[:,0]*0,pole[:,0]*0],1);r=ik(c,s+'UpLeg',s+'Leg',s+'Foot',an,pole=None if 0 else pole);c.reach=max(getattr(c,'reach',0),r.max())
        toe=mkfoot(yaw,np.where(pit<0,pit*(g(q+'fl')>.02),pit));setfoot(c,s,fq,toe)
    cu=p.get('curl',.42);fingers(c,cu);return c.carry() if not hands else c
# relaxed stance shared by idle, stops and landings
ST=dict(hx=-.028,hy=-.011,hz=-.005,hp=-3.5,hr=1.6,hyw=-3,sp=3.2,sr=-2.6,sy=2,dp=1,dy=0,Lfx=.018,Lfz=.060,Lfy=17,Rfx=-.012,Rfz=-.015,Rfy=-12,Ao=11,Lo=12,Af=1,Lf=3,Ae=20,Re=24,At=16,Aw=6)
F30=lambda T:int(round(T*30))+1
def wave(T,base,*h,F=None):
    return [(t,base+sum(a*math.sin(2*math.pi*(n*t/T)+ph) for a,n,ph in h)) for t in np.linspace(0,T,25)]
def mix(**k):d=dict(ST);d.update(k);return d
T=6.;pi=math.pi
def loopkeys(T,base,*h):k=wave(T,base,*h);k[-1]=(k[-1][0],k[0][1]);return k
IDLE=build(T,F30(T),mix(hx=loopkeys(T,-.026,(.012,1,0)),hy=loopkeys(T,-.011,(.0025,2,0),(.002,1,1.)),hz=loopkeys(T,-.004,(.004,1,1.7)),hr=loopkeys(T,1.6,(.8,1,0)),hyw=loopkeys(T,-3,(1.4,1,.6)),
  sp=loopkeys(T,2.4,(-1.5,2,.2)),sr=loopkeys(T,-2.5,(1.1,1,3.3)),sy=loopkeys(T,2,(1.6,1,3.9)),dp=loopkeys(T,1,(.9,2,1.2)),dy=loopkeys(T,0,(3.2,1,2.2),(1.2,2,.4)),dr=loopkeys(T,.8,(1.,1,1.)),
  Ash=loopkeys(T,0,(1.6,2,0)),Lo=loopkeys(T,12,(1.2,2,-.3)),Ro=loopkeys(T,11,(1.1,2,-.5)),Lf=loopkeys(T,3,(1.8,1,1.)),Rf=loopkeys(T,1,(1.6,1,2.4)),Le=loopkeys(T,20,(1.6,2,-.8)),Re=loopkeys(T,24,(1.8,1,.3))),True)
# --- second idle: looks left, looks right, tugs the jacket straight, small shoulder roll
T=7.
def tug(c,g):
    w=np.clip(g('hw'),0,1);p=c.pos();ch=qmul(c.G[:,I['Spine2']],np.broadcast_to(qc(M.gr[I['Spine2']]),(len(c.G),4)));o=p[:,I['Spine2']]
    for s,k in(('Left',1),('Right',-1)):
        hd=p[:,I[s+'Hand']];tg=o+qr(ch,np.stack([k*g('hhx'),g('hhy'),g('hhz')],1));ta=hd*(1-w[:,None])+tg*w[:,None];ta[:,2]+=np.sin(w*pi)*.05;A=p[:,I[s+'Arm']];B0=p[:,I[s+'ForeArm']]-A
        pole=B0/np.linalg.norm(B0,axis=1,keepdims=True)*(1-w[:,None])+qr(ch,np.array([k*.75,-.6,-.35]))*w[:,None];h0=c.G[:,I[s+'Hand']].copy();f0=c.G[:,I[s+'ForeArm']].copy();ik(c,s+'Arm',s+'ForeArm',s+'Hand',ta,pole)
        c.G[:,I[s+'Hand']]=qn(qmul(qmul(c.G[:,I[s+'ForeArm']],qc(f0)),h0))
        fd=qr(qmul(c.G[:,I[s+'ForeArm']],np.broadcast_to(qc(M.gr[I[s+'ForeArm']]),h0.shape)),M.gt[I[s+'Hand']]-M.gt[I[s+'ForeArm']]);R=aa(fd,-k*w*.9);c.G[:,I[s+'Hand']]=qn(qmul(R,c.G[:,I[s+'Hand']]))
E0=lambda v,*k:[(0,v)]+list(k)+[(7.,v)]
IDLEB=build(T,F30(T),mix(hx=E0(ST['hx'],(.9,-.034),(1.9,.026),(3.1,.024),(4.4,-.004),(6.,-.03)),hy=E0(-.018,(1.4,-.022),(3.4,-.016),(4.5,-.03),(4.9,-.012),(6,-.02)),hr=E0(1.6,(.9,2.),(1.9,-1.8),(3.1,-1.7),(4.6,0),(6.,1.8)),hyw=E0(-3,(.9,2),(2.1,-7),(3.1,-6),(4.4,-1),(6,-3)),
  sp=E0(2.4,(1,1.5),(2.2,2),(3.6,5),(4.2,5.5),(4.75,-1.5),(5.4,1),(6.2,2.6)),sr=E0(-2.5,(.9,-3),(1.9,2.4),(3.1,2.2),(4.6,0),(6,-2.7)),sy=E0(2,(.45,5),(.95,13),(1.45,13),(2.1,-13),(2.9,-14),(3.5,-2),(4.5,1),(6,2)),
  dp=E0(1,(.9,-2),(1.5,-1),(2.2,0),(2.9,-2),(3.6,15),(4.4,17),(4.95,-3),(5.7,1)),dy=E0(0,(.35,14),(.85,44),(1.5,41),(2.05,-36),(2.35,-46),(2.95,-42),(3.55,-4),(4.4,3),(5.1,-3),(6.1,1)),dr=E0(.8,(.9,3),(1.5,3),(2.2,-3),(3,-3),(3.7,2),(4.4,-3),(5,1)),
  Ash=E0(0,(1,1),(3.3,1),(4.,5),(4.45,9),(4.85,-3),(5.4,1)),Lo=E0(12,(1.2,10),(2.4,14),(3.4,14),(5.4,15)),Ro=E0(11,(1.2,13),(2.4,10),(3.4,13),(5.4,14)),Lf=E0(3,(1.,-4),(2.3,8),(3.3,6),(5.4,8)),Rf=E0(1,(1,7),(2.3,-4),(3.3,3),(5.4,6)),Le=E0(20,(3.3,34),(5.4,34)),Re=E0(24,(3.3,34),(5.4,34)),
  hw=E0(0,(3.1,0),(3.75,1),(4.95,1),(5.75,0)),hhx=E0(.125,(3.75,.115),(4.9,.14)),hhy=E0(-.02,(3.75,-.0),(4.15,.015),(4.6,-.13),(4.95,-.14)),hhz=E0(.17,(3.75,.165),(4.15,.175),(4.6,.21),(4.95,.19))),False,tug)
# --- jump. The body is launched by the physics at frame 0, so the clip begins with the push already done.
T=.42
JUMP=build(T,F30(T),dict(hy=[(0,-.03),(.1,.0),(.42,-.01)],hp=[(0,9),(.15,3),(.42,4)],hyw=[(0,-4),(.42,-3)],sp=[(0,10),(.16,-5),(.42,3)],sy=[(0,8),(.2,2),(.42,2)],dp=[(0,-4),(.2,-8),(.42,1)],
  Lfx=-.01,Lfz=[(0,.10),(.16,.20),(.42,.17)],Lfl=[(0,.10),(.14,.36),(.28,.42),(.42,.36)],Lfp=[(0,-6),(.2,-22),(.42,-20)],Lfy=4,
  Rfx=.01,Rfz=[(0,-.24),(.16,-.24),(.42,-.17)],Rfl=[(0,.0),(.12,.10),(.28,.25),(.42,.29)],Rfp=[(0,-48),(.15,-62),(.42,-44)],Rfy=-5,
  Lf=[(0,-30),(.17,-22),(.42,-4)],Lo=[(0,26),(.2,42),(.42,46)],Le=[(0,46),(.2,56),(.42,58)],Rf=[(0,52),(.16,96),(.42,70)],Ro=[(0,16),(.2,28),(.42,34)],Re=[(0,70),(.18,58),(.42,62)],At=22,curl=.55))
AEND=dict(hy=-.01,hp=4,hyw=-3,sp=3,sy=2,dp=1,Lfx=-.01,Lfz=.17,Lfl=.36,Lfp=-20,Lfy=4,Rfx=.01,Rfz=-.17,Rfl=.29,Rfp=-44,Rfy=-5,Lf=-4,Lo=46,Le=58,Rf=70,Ro=34,Re=62,At=22,curl=.55)
T=.8;h=lambda k,*w:loopkeys(T,AEND[k],*w);z=lambda a,ph:(a,1,ph)
def zero(k,a,ph):b=AEND[k];return loopkeys(T,b-a*math.sin(ph),(a,1,ph))      # starts exactly on the end of the take-off
AIR=build(T,F30(T),dict(AEND,Lf=zero('Lf',5,0),Rf=zero('Rf',-6,0),Lo=zero('Lo',4,1),Ro=zero('Ro',4,.6),Lfl=zero('Lfl',.02,0),Rfl=zero('Rfl',-.02,0),sp=zero('sp',1.5,0),dp=zero('dp',1.5,1)),True)
T=.8;FE=dict(hy=-.01,hp=2,sp=9,sy=-2,dp=13,Lfx=.02,Lfz=.09,Lfl=.10,Lfp=-14,Lfy=8,Rfx=-.02,Rfz=-.07,Rfl=.13,Rfp=-26,Rfy=-9,Lf=16,Lo=62,Le=44,Rf=22,Ro=58,Re=46,At=20,curl=.38)
def zf(k,a,ph):b=FE[k];return loopkeys(T,b,(a,1,ph))
FALL=build(T,F30(T),dict(FE,Lf=zf('Lf',9,0),Rf=zf('Rf',9,2.2),Lo=zf('Lo',7,1.4),Ro=zf('Ro',7,3.4),Le=zf('Le',5,1),Re=zf('Re',5,2),Lfl=zf('Lfl',.02,0),Rfl=zf('Rfl',.02,2.6),sp=zf('sp',1.5,1)),True)
def land(T,dip,tdip,pitch,arms,feet=.03):
    S=ST;e=[T*.80]
    q=lambda a,b,end,tb=tdip:[(0,a),(tb,b),(T,end)]
    r=lambda n,a,b:q(a,b,S.get(n,S.get('A'+n[1:],0)))
    return build(T,F30(T),dict(hx=q(0,-.005,S['hx']),hy=[(0,-.04),(tdip*.55,-dip*.72),(tdip,-dip),(tdip+(T-tdip)*.55,-dip*.28-.018),(T,-.018)],hz=q(-.0,-.05-dip*.18,S['hz']),hp=q(1,pitch*.5,-3.5),hr=q(0,0,1.6),hyw=q(0,0,-3),sp=q(8,pitch,2.4),sr=q(0,0,-2.5),sy=q(0,0,2),dp=q(12,pitch*.45,1),dy=0,
      Lfx=S['Lfx'],Lfz=S['Lfz'],Lfy=17,Rfx=S['Rfx'],Rfz=S['Rfz'],Rfy=-12,Lfp=[(0,-10),(.055,0),(T,0)],Rfp=[(0,-14),(.065,0),(T,0)],Lf=r('Lf',18,arms),Rf=[(0,22),(tdip,arms*.8),(T,1)],Lo=q(56,30,12),Ro=q(54,28,11),Le=q(42,52,20),Re=q(44,56,24),At=16,Aw=6))
LANDS=land(.46,.115,.10,13,6);LANDH=land(1.0,.36,.17,34,-8)
# --- running stop: brakes on the right foot, the left one joins it, settles
T=.72;S=ST
STOP=build(T,F30(T),dict(hx=[(0,-.0),(.2,-.03),(.45,-.02),(T,S['hx'])],hy=[(0,-.065),(.16,-.105),(.42,-.035),(T,-.018)],hz=[(0,-.14),(.2,-.10),(.42,.03),(T,S['hz'])],hp=[(0,-5),(.2,3),(.42,2),(T,-3.5)],hyw=[(0,9),(.25,4),(T,-3)],hr=[(0,0),(T,1.6)],
  sp=[(0,-2),(.2,8),(.42,7),(T,2.4)],sy=[(0,-7),(.25,-3),(T,2)],sr=[(0,0),(T,-2.5)],dp=[(0,2),(.25,4),(T,1)],
  Rfx=S['Rfx'],Rfz=[(0,.16),(.10,.13),(.32,.13),(.50,.03),(T,S['Rfz'])],Rfl=[(0,.0),(.32,.0),(.41,.035),(.52,.0),(T,0)],Rfp=[(0,12),(.09,0),(.3,0),(.41,-9),(.52,0),(T,0)],Rfy=[(0,-6),(T,-12)],
  Lfx=S['Lfx'],Lfz=[(0,-.34),(.18,-.10),(.30,.055),(T,S['Lfz'])],Lfl=[(0,.10),(.12,.11),(.30,.0),(T,0)],Lfp=[(0,-45),(.14,-24),(.28,4),(.36,0),(T,0)],Lfy=[(0,6),(T,17)],
  Lf=[(0,30),(.25,14),(.48,-5),(T,3)],Rf=[(0,-32),(.25,6),(.48,10),(T,1)],Lo=[(0,18),(.25,24),(T,12)],Ro=[(0,20),(.25,22),(T,11)],Le=[(0,74),(.3,46),(T,20)],Re=[(0,70),(.3,48),(T,24)],At=16,Aw=6))
def landrun():   # half a run cycle with the knees taking the hit, ends in phase with CJ_Run
    F=13;c=R_;n=len(c.G)-1;T=(F-1)/30;ph=np.linspace(0,T/.70,F);u=ph*n;i=np.floor(u).astype(int);w=u-i;d=Clip(slerp(c.G[i%n],c.G[(i%n)+1],w),c.hip[i%n]*(1-w[:,None])+c.hip[(i%n)+1]*w[:,None],30,False);d.T=T;d.endphase=ph[-1]
    p=d.pos();t=np.linspace(0,T,F);k=PC([0,.10,.28,T],[.25,1,.2,0])(t);feet={s:(p[:,I[s+'Foot']].copy()) for s in('Left','Right')};d.hip[:,1]-=.085*k;d.rot('Hips',aa(X,k*5*D2));d.rot('Spine1',aa(X,k*9*D2));d.rot('Head',aa(X,-k*7*D2));
    for s,sg in(('Left',1),('Right',-1)):d.rot(s+'Arm',aa(Z,sg*k*20*D2));ik(d,s+'UpLeg',s+'Leg',s+'Foot',feet[s])
    fingers(d,.7);return d
LANDR=landrun()
AL=[('CJ_Idle',IDLE),('CJ_IdleB',IDLEB),('CJ_Walk',W_),('CJ_Run',R_),('CJ_Sprint',S_),('CJ_RunStop',STOP),('CJ_JumpUp',JUMP),('CJ_Air',AIR),('CJ_Fall',FALL),('CJ_LandSoft',LANDS),('CJ_LandHard',LANDH),('CJ_LandRun',LANDR)]
if __name__=='__main__':
    ims=[]
    for n,c in AL:
        if n in('CJ_Walk','CJ_Run','CJ_Sprint'):continue
        p=c.pos();print(n,len(c.G),round(getattr(c,'reach',0),3),'minY toe',p[:,I['LeftToeBase'],1].min().round(3),p[:,I['RightToeBase'],1].min().round(3));ims.append(np.hstack([stick(c,'side',lab=n,n=9,H=200),stick(c,'front',n=6,H=200)]))
    cv2.imwrite('/tmp/an3.png',np.vstack(ims))
