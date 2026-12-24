import sys;sys.path.insert(0,'/home/claude/v13/legs')
from rt import *;import cv2,os
REST=M.gr;ANK={s:M.gt[I[s+'Foot']] for s in('Left','Right')};BALL={s:M.gt[I[s+'ToeBase']] for s in('Left','Right')}
ht=BALL['Left'][1]                                   # height of the toe joint: the ball of the foot is right below it
def heel(s):return np.array([ANK[s][0],0,ANK[s][2]-.055])
def ball(s):b=BALL[s].copy();b[1]=0;return b
def footq(c,s):return qn(qmul(c.G[:,I[s+'Foot']],qc(REST[I[s+'Foot']])))       # world rotation of the foot from flat-forward
def setfoot(c,s,q,toeflat=None):
    c.G[:,I[s+'Foot']]=qn(qmul(q,REST[I[s+'Foot']]));tq=q if toeflat is None else toeflat;c.G[:,I[s+'ToeBase']]=qn(qmul(tq,REST[I[s+'ToeBase']]))
def yawof(q):f=qr(q,Z);return np.arctan2(f[...,0],f[...,2])
def pitchof(q):f=qr(q,Z);return np.arcsin(np.clip(f[...,1],-1,1))              # + toes up
def mkfoot(yaw,pitch):return qn(qmul(aa(UP,yaw),aa(X,-np.asarray(pitch))))
def amp(c,bones,k,ref):    # exaggerate / calm a limb around its mean pose, relative to `ref`
    for b in bones:
        r=c.G[:,I[ref]];l=qmul(qc(r),c.G[:,I[b]]);m=l[:-1].copy();m=np.where((m*m[:1]).sum(-1,keepdims=True)<0,-m,m).mean(0);m/=np.linalg.norm(m);c.G[:,I[b]]=qmul(r,slerp(np.broadcast_to(m,l.shape),l,k))
def armsout(c,deg,fore=0.):
    for s,k in(('Left',1),('Right',-1)):
        ch=c.G[:,I['Spine2']];f=qr(qmul(ch,np.broadcast_to(qc(REST[I['Spine2']]),ch.shape)),Z);c.rot(s+'Arm',aa(f,np.full(len(f),math.radians(deg)*k)))
        if fore:c.rot(s+'ForeArm',aa(f,np.full(len(f),math.radians(fore)*k)))
import math
def headcalm(c,k=.65,pitch=0.):
    h=I['Head'];q=qmul(c.G[:,h],np.broadcast_to(qc(REST[h]),(len(c.G),4)));t=aa(X,np.array(pitch));c.rot('Head',qmul(qmul(slerp(q,np.broadcast_to(t,q.shape),k),qc(q)),np.broadcast_to([0,0,0,1.],q.shape)));n=I['Neck']
def runs(mask):   # longest circular run of True -> (start,length)
    n=len(mask);best=(0,0);d=np.concatenate([mask,mask]);i=0
    while i<n:
        if d[i] and not d[i-1]:
            j=i
            while j<2*n and d[j]:j+=1
            if j-i>best[1]:best=(i,j-i)
        i+=1
    return best
def locomotion(src,T,v,thr,flat,width,amp_leg=1.,lift=1.,arm=1.,out=9.,lean=0.,head=.65,hipdrop=0.,fps=120,curl=.45,bounce=1.,duty=.5,ctr0=0.):
    n=int(round(T*fps));c=resample(src,n+1);c.fps=fps
    for q in(c,):
        amp(q,['LeftShoulder','LeftArm','RightShoulder','RightArm'],arm,'Spine2');armsout(q,out,-out*.35)
    if lean:c.rot('Hips',aa(X,np.full(n+1,math.radians(lean*.4))));c.rot('Spine1',aa(X,np.full(n+1,math.radians(lean*.6))))
    c.hip[:,0]-=c.hip[:-1,0].mean();c.hip[:,2]-=c.hip[:-1,2].mean();m=c.hip[:-1,1].mean();c.hip[:,1]=m+(c.hip[:,1]-m)*bounce;c.hip[:,1]-=hipdrop;headcalm(c,head)
    P=c.pos();t=np.arange(n+1)/fps;info={};cen={}
    for s in('Left','Right'):
        a=P[:,I[s+'Foot']].copy();fq=footq(c,s);hz=c.hip[:,2];a[:,2]=hz+(a[:,2]-hz)*amp_leg;yaw=yawof(fq);pit=pitchof(fq);low=np.minimum(a[:,1]+qr(fq,heel(s)-ANK[s])[:,1],a[:,1]+qr(fq,ball(s)-ANK[s])[:,1])
        vz=np.gradient(a[:,2],t);st,ln=runs((low[:-1]<low[:-1].min()+thr)&(vz[:-1]<-.25*v));ph0=(st+ln/2);ln=int(round(duty*n));st=int(round(ph0-ln/2));cen[s]=ph0/n;idx=(st+np.arange(ln))%n;u=np.arange(ln)/max(1,ln-1)
        mid=idx[int(ln*(flat[0]+flat[1])/2)];pit=pit-pit[mid];yw=np.mean(yaw[idx])*.6
        w=np.zeros(n+1);w[idx]=smooth(0,flat[0],u)*(1-smooth(flat[1],min(1.,flat[1]+.22),u));w[n]=w[0]
        # pitch: flat while the weight is on it, never toes-down before, never toes-up after
        p2=pit*(1-w);first=idx[u<flat[0]];last=idx[u>flat[1]];p2[first]=np.maximum(p2[first],0);p2[last]=np.minimum(p2[last],0);p2[n]=p2[0];p2=lp(p2[:,None],max(3,int(fps*.05))|1)[:,0]
        yy=yaw*(1-.0)*0+yw+ (yaw-np.mean(yaw[idx]))*.3;yy=lp(yy[:,None],9)[:,0];fq=mkfoot(yy,p2)
        # the point that touches runs back at exactly -v
        ctr=a[idx,2]+qr(fq[idx],ball(s)-ANK[s])[:,2];lineT=(np.arange(ln)-ln/2)/fps;c0=ctr0+hz[:-1].mean();tgt=np.zeros((ln,3))
        for i,k in enumerate(idx):
            zb=c0-v*lineT[i];side=1 if s=='Left' else -1
            if p2[k]>=0:o=heel(s);base=np.array([side*width,0,zb-(ball(s)-heel(s))[2]])
            else:o=ball(s);base=np.array([side*width,0,zb])
            tgt[i]=base+qr(fq[k],ANK[s]-o)
        A=a.copy();A[:,1]=a[:,1].min()+(a[:,1]-a[:,1].min())*lift
        d0=tgt[0]-A[idx[0]];d1=tgt[-1]-A[idx[-1]];sw=(idx[-1]+np.arange(n-ln+2))%n;uu=np.linspace(0,1,len(sw));k=smooth(0,1,uu)[:,None];
        # end velocities of the correction match the stance so the foot does not jerk
        vin=(tgt[1]-tgt[0])-(A[idx[1]]-A[idx[0]]);vout=(tgt[-1]-tgt[-2])-(A[idx[-1]]-A[idx[-2]]);N=len(sw)-1;h00=2*uu**3-3*uu**2+1;h10=uu**3-2*uu**2+uu;h01=-2*uu**3+3*uu**2;h11=uu**3-uu**2
        cor=h00[:,None]*d1+h10[:,None]*N*vout+h01[:,None]*d0+h11[:,None]*N*vin;A2=A.copy();A2[sw]=A[sw]+cor;A2[idx]=tgt;
        lo=np.minimum(qr(fq,heel(s)-ANK[s])[:,1],qr(fq,ball(s)-ANK[s])[:,1])+A2[:,1];sm=np.zeros(n+1);sm[sw]=np.sin(uu*math.pi)*.018;A2[:,1]+=np.maximum(0,sm-lo);A2[n]=A2[0];info[s]=(A2,fq,idx,p2,yy)
    hipadd=np.zeros(n+1)
    for it in range(3):
        need=np.zeros(n+1)
        for s in('Left','Right'):
            A2=info[s][0];h=c.pos()[:,I[s+'UpLeg']];L=(np.linalg.norm(M.t[I[s+'Leg']])+np.linalg.norm(M.t[I[s+'Foot']]))*.992;dz=np.linalg.norm((A2-h)[:,[0,2]],axis=1);mx=A2[:,1]+np.sqrt(np.maximum(L*L-dz*dz,.01));nd=h[:,1]-mx;ms=np.zeros(n+1);ms[idx_:=info[s][2]]=1;ms[n]=ms[0];need=np.maximum(need,np.where(ms>0,nd,np.minimum(nd,.0)))
        if need.max()<1e-4:break
        c.hip[:,1]-=lp(need[:,None],25)[:,0]*1.0+ (need.max()*.12)
    for s in('Left','Right'):
        A2,fq,idx,p2,yy=info[s];ik(c,s+'UpLeg',s+'Leg',s+'Foot',A2);fp=mkfoot(yy,np.maximum(p2,np.radians(-8)*0)) ;inst=np.zeros(n+1);inst[idx]=1;inst[n]=inst[0];inst=lp(inst[:,None],7)[:,0]
        toe=slerp(fq,mkfoot(yy,np.where(p2<0,np.maximum(p2,0),p2)),inst*.9);setfoot(c,s,fq,toe)
    fingers(c,curl);c.carry();c.v=v;c.info=info;return c
def startleft(c):   # phase 0 = left foot touches down
    n=len(c.G)-1;k=c.info['Left'][2][0];r=lambda a:np.concatenate([a[k:n],a[:k+1]]);d=Clip(r(c.G),r(c.hip),c.fps);d.v=c.v;d.contact={s:(((c.info[s][2][0]-k)%n)/n,len(c.info[s][2])/n) for s in c.info};return d
def to30(c):
    T=(len(c.G)-1)/c.fps;F=max(2,int(round(T*30)))+1;d=resample(c,F) if c.loop else resample(c,F);d.T=T;return d
OUT={}
def perp(v,u):v=v-u*(v*u).sum(-1,keepdims=True);return v/np.linalg.norm(v,axis=-1,keepdims=True)
def frameq(d0,l0,d,l):   # rotation taking (direction d0, lateral l0) to (d,l)
    from scipy.spatial.transform import Rotation as R
    d0=d0/np.linalg.norm(d0);l0=perp(l0,d0);d=d/np.linalg.norm(d,axis=-1,keepdims=True);l=perp(l,d);A=np.stack([l0,d0,np.cross(l0,d0)],1);Bm=np.stack([l,d,np.cross(l,d)],-1);return R.from_matrix(Bm@A.T).as_quat()
l1={s:np.linalg.norm(M.t[I[s+'Leg']]) for s in('Left','Right')};l2={s:np.linalg.norm(M.t[I[s+'Foot']]) for s in('Left','Right')}
def leg(c,s,target,pole):
    """hip -> knee -> ankle on target, knee in the plane of `pole`, kneecap (mesh) looking exactly along the plane: no twist left over"""
    F=len(c.G);pole=np.broadcast_to(pole,(F,3));h=c.pos()[:,I[s+'UpLeg']];d=target-h;L=np.linalg.norm(d,axis=1);a,b=l1[s],l2[s];u=d/L[:,None];L2=np.clip(L,.05,(a+b)*.9992);k=perp(pole,u);x=(a*a-b*b+L2*L2)/(2*L2);y=np.sqrt(np.maximum(a*a-x*x,0));K=h+u*x[:,None]+k*y[:,None];T=h+u*L2[:,None];n=np.cross(k,-u)*-1
    n=n*np.sign(n[:,:1]);r=M.gt;R1=frameq(r[I[s+'Leg']]-r[I[s+'UpLeg']],X,K-h,n);R2=frameq(r[I[s+'Foot']]-r[I[s+'Leg']],X,T-K,n)
    c.G[:,I[s+'UpLeg']]=qn(qmul(R1,REST[I[s+'UpLeg']]));c.G[:,I[s+'Leg']]=qn(qmul(R2,REST[I[s+'Leg']]));return L/(a+b),R2
