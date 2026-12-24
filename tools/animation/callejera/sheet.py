import cv2,glob,numpy as np,sys
sys.argv=['x'];exec(open('/home/claude/v13/legs/view.py').read().split("if __name__")[0])
R_=[]
def lab(r,t):
    for c,w in(((0,0,0),4),((255,255,255),1)):cv2.putText(r,t,(6,20),0,.6,c,w,cv2.LINE_AA)
    return r
for n in('front','back','side'):
    for d,t in(('legsold','ANTES'),('legsnew','AHORA')):R_.append(lab(np.hstack([cv2.imread(f)[170:480,85:245] for f in sorted(glob.glob(f'/tmp/shv_{d}/{n}_*.ppm'))[:6]]),f'{t} (motor) {n}'))
E=np.vstack(R_);cv2.imwrite('/tmp/eng.png',E)
Q=[]
o,nw=Skel('/home/claude/nexus-engine/assets/animations/NX_Callejera.glb'),Skel('/home/claude/v13/legs/NX_Callejera.glb')
for v in('front','back'):
    for S,t in((o,'ANTES'),(nw,'AHORA')):
        gr,gt=frames(S,'CJ_Run',np.arange(6)/6);Q.append(lab(np.hstack([draw(gr[k],gt[k],v,W=160,H=310,scale=168) for k in range(6)]),f'{t} CJ_Run {v}'))
cv2.imwrite('/home/claude/v13/legs/legs.png',np.hstack([np.vstack(Q),E[:1240]]))
