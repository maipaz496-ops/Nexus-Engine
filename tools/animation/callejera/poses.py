from gait import *
def landrun():   # half a run cycle with the knees taking the hit, ends in phase with CJ_Run
    F=13;c=R_;n=len(c.G)-1;T=(F-1)/30;ph=np.linspace(0,T/.70,F);u=ph*n;i=np.floor(u).astype(int);w=u-i;d=Clip(slerp(c.G[i%n],c.G[(i%n)+1],w),c.hip[i%n]*(1-w[:,None])+c.hip[(i%n)+1]*w[:,None],30,False);d.T=T;d.endphase=ph[-1]
    p=d.pos();t=np.linspace(0,T,F);k=PC([0,.10,.28,T],[.25,1,.2,0])(t);feet={s:(p[:,I[s+'Foot']].copy()) for s in('Left','Right')};d.hip[:,1]-=.085*k;d.rot('Hips',aa(X,k*5*D2));d.rot('Spine1',aa(X,k*9*D2));d.rot('Head',aa(X,-k*7*D2));
    for s,sg in(('Left',1),('Right',-1)):
        d.rot(s+'Arm',aa(Z,sg*k*10*D2));leg(d,s,feet[s],Z)
        for it in range(3):feet[s][:,1]+=np.maximum(0,-lowest(d,s,SH[s]));leg(d,s,feet[s],Z)
    fingers(d,.7);return d
LANDR=landrun()
AL=[('CJ_Idle',IDLE),('CJ_IdleB',IDLEB),('CJ_Walk',W_),('CJ_Run',R_),('CJ_Sprint',S_),('CJ_RunStop',STOP),('CJ_JumpUp',JUMP),('CJ_Air',AIR),('CJ_Fall',FALL),('CJ_LandSoft',LANDS),('CJ_LandHard',LANDH),('CJ_LandRun',LANDR)]
if __name__=='__main__':
    ims=[]
    for n,c in AL:
        if n in('CJ_Walk','CJ_Run','CJ_Sprint'):continue
        p=c.pos();print(n,len(c.G),round(getattr(c,'reach',0),3),'minY toe',p[:,I['LeftToeBase'],1].min().round(3),p[:,I['RightToeBase'],1].min().round(3));ims.append(np.hstack([stick(c,'side',lab=n,n=9,H=200),stick(c,'front',n=6,H=200)]))
    cv2.imwrite('/tmp/an3.png',np.vstack(ims))
