"""Locomotion authored from joint curves: every leg moves in one near-sagittal plane, right = left half a cycle later."""
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
from poses0 import *
from shoe import shoe,lowest
SH={s:shoe(s) for s in('Left','Right')}
def gait(name,T,v,g,fps=120):
    n=int(round(T*fps));T=n/fps;F=n+1;ph=np.linspace(0,1,F);D=g['duty'];W=lambda a,o,k=1:(lambda p:a*np.cos(2*pi*k*(p-o)))
    def ser(base,*w):f=[W(*q) for q in w];return [(t*T,base+sum(q(t) for q in f)) for t in np.linspace(0,1,49)[:-1]]+[(T,base+sum(q(0.) for q in f))]
    p=dict(g['body'](ser),Lfl=.05,Rfl=.05);c=build(T,F,p,True);c.fps=fps;c.loop=True;c.hip[:,2]-=c.hip[:-1,2].mean();P=c.pos();info={};rep={}
    pk=PC([q[0] for q in g['pitch']],[q[1] for q in g['pitch']],extrapolate=True)
    for s,sd,o in(('Left',1,0.),('Right',-1,.5)):
        a,b=l1[s],l2[s];hj=P[:,I[s+'UpLeg']].copy();hj[-1]=hj[0];hs=CS(ph,hj,bc_type='periodic')
        def st(q):   # stance, q = phase since touch-down -> ankle world, pitch (deg)
            q=np.atleast_1d(q);u=q/D;pit=pk(u);zb=g['c']+v*T*(D/2-q);yw=np.full(len(q),g['toe']*sd*D2);fq=mkfoot(yw,pit*D2);fl=mkfoot(yw,pit*0);an0=np.zeros((len(q),3));an0[:,1]=ANK[s][1]
            piv=np.where((pit>=0)[:,None],heel(s),BALL[s]);A=qr(fl,piv-ANK[s])+qr(fq,ANK[s]-piv);A[:,0]+=sd*g['w'];A[:,1]+=ANK[s][1];A[:,2]+=zb-(ball(s)-ANK[s])[2];return A,pit
        def ang(q):
            A,pit=st(q);h=hs((np.atleast_1d(q)+o)%1);dy=h[:,1]-A[:,1];dz=A[:,2]-h[:,2];L=np.minimum(np.hypot(dy,dz),(a+b)*.99999);kn=pi-np.arccos(np.clip((a*a+b*b-L*L)/(2*a*b),-1,1));th=np.arctan2(dz,dy)+np.arctan2(b*np.sin(kn),a+b*np.cos(kn));th,kn=th/D2,kn/D2;return np.stack([th,kn,pit-(th-kn)],1)
        e=2e-3;dA=lambda q:(ang(q+e)-ang(q-e))[0]/(2*e);q=(ph-o)%1;q[-1]=q[0];inst=q<=D;J=np.zeros((F,3));J[inst]=ang(q[inst])
        for i,ks in enumerate((g['thigh'],g['knee'],g['ankle'])):
            x=[D]+[k[0] for k in ks]+[1.];y=[ang(D)[0,i]]+[k[1] for k in ks]+[ang(0.)[0,i]];J[~inst,i]=CS(x,y,bc_type=((1,dA(D)[i]*g['ks'][0]),(1,dA(0.)[i]*g['ks'][1])))(q[~inst])
        th,kn=J[:,0]*D2,J[:,1]*D2;tg=hj+np.stack([hj[:,0]*0,-(a*np.cos(th)+b*np.cos(th-kn)),a*np.sin(th)+b*np.sin(th-kn)],1);sw=(q-D)/(1-D);xs=g['w']+(g['wsw']-g['w'])*np.sin(np.clip(sw,0,1)*pi)**1.5;tg[:,0]=sd*xs
        A,_=st(q[inst]);tg[inst]=A;w=1-smooth(D,D+.10,q)+smooth(.90,1.,q);yaw=np.full(F,g['toe']*sd*D2);pole=qr(aa(UP,sd*D2*(g['ky']*w)),Z)
        r,Rs=leg(c,s,tg,pole);pit=(J[:,0]-J[:,1]+J[:,2])*D2;fw=mkfoot(yaw,pit);fs=qn(qmul(Rs,qmul(aa(UP,yaw*.6),aa(X,-(J[:,2]*D2)+0*q))))
        fq=slerp(fs,fw,w);rel=smooth(D,D+.16,q);bend=np.where(q<D+.16,np.maximum(0,-pit)*(1-rel),0)*np.where(inst&(pit>0),0,1);toe=qn(qmul(fq,aa(X,-bend)));setfoot(c,s,fq,toe);
        clr=np.where(q<D,0,np.minimum((q-D)/.05,(1-q)/.05).clip(0,1)*g['clr']);lift=np.maximum(0,clr-lowest(c,s,SH[s]))
        for it in range(3):
            tg[:,1]+=lp(lift[:,None],max(3,int(fps*.05))|1)[:,0];leg(c,s,tg,pole);lift=np.maximum(0,clr-lowest(c,s,SH[s]))
        info[s]=J
        k=np.flatnonzero(inst[:-1]);low=np.minimum(qr(fq,heel(s)-ANK[s])[:,1],qr(fq,ball(s)-ANK[s])[:,1])+tg[:,1];z=~inst
        if s=='Left' :jj=np.where((q>D+.03)&(q<.97),low,9).argmin();print(f'low {q[jj]:.2f} {name} knee@strike {ang(0.)[0,1]:.0f} mid {J[inst,1].max():.0f} toeoff {ang(D)[0,1]:.0f} min {J[:,1].min():.0f} max {J[:,1].max():.0f}  thigh {J[:,0].min():.0f}..{J[:,0].max():.0f}  ankle {J[:,2].min():.0f}..{J[:,2].max():.0f} reach {r.max():.4f} swing clearance mid {low[(q>D+.12)&(q<.94)].min()*100:.1f}cm min {low[z].min()*100:.1f}')
    P=c.pos();c.v=v;c.contact={'Left':(0.,D),'Right':(.5,D)};c.J=info;fingers(c,g['curl']);return c
def body(sway,hy,bob,hpk,tilt,yaw,lst,trunk,cyaw,croll,arm,elbow,out,tw,head=0,surge=0.,ash=0.):
    def f(S):
        d=dict(hx=S(0,(sway,hpk)),hy=S(hy,(bob,hpk,2)),hz=S(0,(surge,hpk+.2,2)),hp=S(tilt,(1.2,hpk,2)),hyw=S(0,(-yaw,-.04)),hr=S(0,(lst,hpk)),sp=S(trunk-tilt,(-1.5,hpk,2)),sy=S(0,(yaw+cyaw,-.04)),sr=S(0,(-(lst*.8+croll),hpk)),dp=S(head,(.8,hpk,2)),dy=0,dr=0,curl=.5)
        for q,o in(('L',.5),('R',0.)):   # the arm is forward when the other foot lands
            d[q+'f']=S(arm[0],(arm[1],o-.03),(arm[2],o,2));d[q+'e']=S(elbow[0],(elbow[1],o-.0));d[q+'o']=S(out[0],(out[1],o));d[q+'t']=S(tw[0],(tw[1],o));d[q+'w']=S(2,(5,o+.12));d[q+'sh']=ash
        return d
    return f
WALK=dict(clr=.018,ks=(.7,.3),duty=.56,c=.03,w=.052,wsw=.088,toe=4.,ky=2.,pitch=[(0,20),(.07,13),(.17,0),(.50,0),(.72,-14),(1,-62)],curl=.5,
  thigh=[(.72,12),(.86,28),(.95,26)],knee=[(.70,66),(.85,34),(.94,9)],ankle=[(.63,-16),(.72,3),(.84,7),(.95,12)],
  body=body(.016,-.022,.012,.27,3,5,3,3,7,1.5,(2,21,0),(19,7),(14,-3),(3,10)))
RUN=dict(clr=.03,ks=(.6,.3),duty=.274,c=-.005,w=.042,wsw=.090,toe=3.,ky=0.,pitch=[(0,9),(.20,0),(.42,0),(.7,-20),(1,-56)],curl=.95,
  thigh=[(.36,-19),(.60,24),(.78,43),(.93,25)],knee=[(.42,76),(.55,107),(.76,74),(.92,20)],ankle=[(.32,-30),(.45,-20),(.62,-4),(.85,5)],
  body=body(.013,-.022,-.034,.135,7,7,4.5,8,12,2.5,(-9,32,0),(86,6),(14,-4),(0,12)))
SPRINT=dict(clr=.03,ks=(.5,.25),duty=.214,c=-.02,w=.036,wsw=.088,toe=2.,ky=0.,pitch=[(0,3),(.15,0),(.35,0),(.7,-26),(1,-62)],curl=.8,
  thigh=[(.31,-24),(.55,28),(.74,64),(.92,34)],knee=[(.38,84),(.52,126),(.72,97),(.91,25)],ankle=[(.27,-34),(.40,-24),(.60,-2),(.85,5)],
  body=body(.010,-.030,-.027,.105,10,8,4.5,13,15,2.5,(-4,50,0),(86,8),(15,-4),(-2,14)))
W_=gait('walk',.94,1.45,WALK);R_=gait('run',.70,3.2,RUN);S_=gait('sprint',.58,5.4,SPRINT)
if __name__=='__main__':
    ims=[]
    for n,c in(('walk',W_),('run',R_),('sprint',S_)):ims.append(np.hstack([stick(c,'side',lab=n,n=9),stick(c,'front',n=5)]))
    cv2.imwrite('/tmp/lg1.png',np.vstack(ims))
