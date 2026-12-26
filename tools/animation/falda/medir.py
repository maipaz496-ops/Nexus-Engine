# medir.py modelo: for each move, legs through the skirt, stretch, turned faces
import sys,subprocess,numpy as np
sys.path.insert(0,'/home/claude/nexus-engine/tools/animation/hair');import measure as m
from scipy.spatial import cKDTree
G=sys.argv[1];A='/home/claude/nexus-engine/assets/animations/';MV=[('CJ_Stand',0,'NX_Callejera'),('CJ_Idle',0,'NX_Callejera'),('CJ_IdleB',0,'NX_Callejera'),('CJ_Walk',1.45,'NX_Callejera'),('CJ_Run',3.6,'NX_Callejera'),('CJ_Sprint',5.8,'NX_Callejera'),('CJ_RunStop',0,'NX_Callejera'),('CJ_JumpUp',2,'NX_Callejera'),('CJ_Air',2,'NX_Callejera'),('CJ_Fall',2,'NX_Callejera'),('CJ_LandSoft',0,'NX_Callejera'),('CJ_LandHard',0,'NX_Callejera'),('CJ_LandRun',2,'NX_Callejera'),('CAR',0,'NX_Callejera'),('RY_Crouch',0,'NX_Royale'),('RY_CrouchWalk',1,'NX_Royale')]
if len(sys.argv)>2:MV=[x for x in MV if x[0] in sys.argv[2:]]
for c,v,pk in MV:
    r=subprocess.run([__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'poses'),G,A+pk+'.glb',c,str(v),'60','/tmp/rv.bin'],capture_output=True,text=True)
    if r.returncode:print(c,r.stdout,r.stderr);continue
    jn,M,O=m.skin(G,'/tmp/rv.bin');dr=O['calle_vestido'];P0=dr[0];F=dr[4];cage=(dr[3]*np.array([('skirt' in x) for x in jn])[dr[2]]).sum(1)
    low=np.where((P0[:,1]<.975)&(P0[:,1]>.5))[0];Fl=F[(cage[F]>.3).all(1)&(P0[F][:,:,1]<.975).all(1)];E=np.unique(np.sort(np.r_[Fl[:,[0,1]],Fl[:,[1,2]],Fl[:,[2,0]]],1),axis=0);l0=np.linalg.norm(P0[E[:,0]]-P0[E[:,1]],axis=1);kE=l0>.004;E=E[kE];l0=l0[kE]
    legs=O['calle_piel_piernas'];t=cKDTree(legs[0]);x=np.r_[P0[low],P0[Fl].mean(1)];d,i=t.query(x,k=4);n=legs[1];h=np.median(((x[:,None]-legs[0][i])*n[i]).sum(2),1);ok=~((d[:,0]<.05)&(h<.0005));worst=[];cnt=[];where=[];st=[];inv=[];sh=[]
    ta,ti=cKDTree(P0),0
    for f in range(0,len(M),2):
        p,_=m.deform(M[f],*dr[:4]);q,n=m.deform(M[f],*legs[:4]);t=cKDTree(q);x=np.r_[p[low],p[Fl].mean(1)];d,i=t.query(x,k=4);h=((x[:,None]-q[i])*n[i]).sum(2)/np.linalg.norm(n[i],axis=2);h=np.median(h,1);k=(d[:,0]<.05)&ok
        worst.append(max(0,-h[k].min()) if k.any() else 0);cnt.append((h[k]<-.002).sum())
        l=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)/l0;st.append((np.percentile(l,99),np.percentile(l,1)))
        fn=np.cross(p[Fl[:,1]]-p[Fl[:,0]],p[Fl[:,2]]-p[Fl[:,0]]);fn0=np.cross(P0[Fl[:,1]]-P0[Fl[:,0]],P0[Fl[:,2]]-P0[Fl[:,0]]);H=M[f][jn.index('mixamorig:Hips')][:3,:3];fn0=fn0@H.T;c_=(fn*fn0).sum(1)/(np.linalg.norm(fn,axis=1)*np.linalg.norm(fn0,axis=1)+1e-15);inv.append((c_<-.2).sum())
    st=np.array(st);print('%-13s leg through: worst %4.1f mm (frame %d), (skipped %d) points %3d max %4.0f mean | stretch p99 %.2f squash p1 %.2f | turned faces %d of %d'%(c,max(worst)*1e3,2*int(np.argmax(worst)),(~ok).sum(),max(cnt),np.mean(cnt),st[:,0].max(),st[:,1].min(),max(inv),len(Fl)),flush=True)
