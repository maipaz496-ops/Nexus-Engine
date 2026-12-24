import sys,numpy as np;sys.path.insert(0,'/home/claude/v13/legs')
from glb import *
B='mixamorig:'
S=Skel(sys.argv[1]);C=Skel('/home/claude/calle/callejera2.glb')
ix=lambda n:C.idx[B+n]
if len(sys.argv)<4:
    print('rest compare clip-skel vs real')
    for s in('Left','Right'):
        for b in('UpLeg','Leg','Foot','ToeBase'):
            a,c=S.idx[B+s+b],ix(s+b);print(s+b,S.gt[a].round(4),C.gt[c].round(4),'dq',round(float(np.degrees(2*np.arccos(min(1,abs((S.gr[a]*C.gr[c]).sum()))))),2))
X=np.array([1.,0,0]);Z=np.array([0,0,1.]);dg=np.degrees
def ana(name,v=True):
    F=None;tt,r,t=S.sample(name,60);rr=np.repeat(C.r[None],len(r),0);tr=np.repeat(C.t[None],len(r),0)
    for n,k in S.idx.items():
        if n in C.idx and n.startswith(B):rr[:,C.idx[n]]=r[:,k]
    tr[:,ix('Hips')]=t[:,S.idx[B+'Hips']];gr,gt=C.fk(rr,tr);out={}
    for s,k in(('Left',1),('Right',-1)):
        h,kn,an,to=[gt[:,ix(s+b)] for b in('UpLeg','Leg','Foot','ToeBase')];w=lambda b,v:qr(qmul(gr[:,ix(s+b)],np.broadcast_to(qc(C.gr[ix(s+b)]),(len(gr),4))),v)
        d=an-h;u=(kn-h);T=(u*d).sum(1)/(d*d).sum(1);off=u-d*T[:,None];lat=off[:,0]*k*100          # + = outward
        hin=np.cross(kn-h,an-kn);fl=dg(np.arccos(np.clip((qn(kn-h)*qn(an-kn)).sum(1),-1,1)));hin=qn(hin);hy=dg(np.arctan2(hin[:,2],hin[:,0]))*-1*k  # yaw of knee-forward: + outward
        hyw=dg(np.arctan2(hin[:,2],np.abs(hin[:,0])))
        cap=w('UpLeg',Z);capk=dg(np.arcsin(np.clip(cap[:,0]*k,-1,1)));cs=w('Leg',Z);shk=dg(np.arcsin(np.clip(cs[:,0]*k,-1,1)))
        ft=w('Foot',Z);sole=w('Foot',np.array([0,-1.,0]));fx=dg(np.arcsin(np.clip(ft[:,0]*k,-1,1)));rl=dg(np.arcsin(np.clip(sole[:,0]*k,-1,1)))
        # mesh thigh lateral axis vs real hinge: twist error
        ax=w('UpLeg',X);tw=dg(np.arccos(np.clip(np.abs((ax*hin).sum(1)),-1,1)))
        shin=dg(np.arctan2((an-kn)[:,0]*k,np.linalg.norm((an-kn)[:,1:],axis=1)))   # lateral tilt of the shin, + ankle outwards of knee
        shY=dg(np.arcsin(np.clip(shk*0,-1,1)))
        mid=0;out[s]=np.stack([fl,lat,capk,shk,tw,fx,rl,shin,an[:,0]*k*100,kn[:,0]*k*100,an[:,1]*100,to[:,0]*k*100],1)
    H=['flex','kneeLat','capYaw','shinYaw','twErr','footX','soleX','shinTilt','ankX','kneeX','ankY','toeX']
    print('==',name,'(+ = outward, deg/cm)');
    for s in out:
        o=out[s];print(s);
        if v:
            print('  ph  '+' '.join('%8s'%h for h in H))
            for f in np.linspace(0,len(o)-1,13).astype(int):print('%5.2f '%(f/(len(o)-1))+' '.join('%8.1f'%x for x in o[f]))
        print('  max '+' '.join('%8.1f'%x for x in o.max(0)));print('  min '+' '.join('%8.1f'%x for x in o.min(0)))
for n in (sys.argv[2].split(',') if len(sys.argv)>2 else ['CJ_Walk','CJ_Run','CJ_Sprint']):ana(n,'-q' not in sys.argv)
