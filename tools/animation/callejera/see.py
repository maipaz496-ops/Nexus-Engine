from rt import *
ims=[]
for S,n in((LIB,'Idle_12'),(P1,'NX_Breathing'),(P1,'NX_Look_Around'),(LIB,'Regular_Jump')):
    try:c=retarget(S,n)
    except Exception as e:print(n,e);continue
    c.loop=False;p=c.pos();print(n,len(c.G),'hip',c.hip[0].round(3),c.hip[:,1].min().round(3),c.hip[:,1].max().round(3),'LF',p[0,I['LeftFoot']].round(3),'RF',p[0,I['RightFoot']].round(3),'hands',p[0,I['LeftHand']].round(3),p[0,I['RightHand']].round(3))
    ims.append(np.hstack([stick(c,'side',lab=n,n=9),stick(c,'front',n=5)]))
import cv2;cv2.imwrite('/tmp/an2.png',np.vstack(ims))
