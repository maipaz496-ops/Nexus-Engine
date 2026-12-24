import sys
from gait import *
for n,c in(('walk',W_),('run',R_),('sprint',S_)):
    p=c.pos()
    for s,k in(('Left',1),('Right',-1)):
        g=lambda b:p[:,I[s+'Hand'+b]];d=g('Middle1')-p[:,I[s+'Hand']];r=np.cross(g('Index1')-p[:,I[s+'Hand']],g('Pinky1')-p[:,I[s+'Hand']]);r/=np.linalg.norm(r,axis=1,keepdims=True)
        curl=g('Middle3')-g('Middle1');r*=np.sign((r*curl).sum(1,keepdims=True));f=p[:,I[s+'Hand']]-p[:,I[s+'ForeArm']];f/=np.linalg.norm(f,axis=1,keepdims=True);m=len(p)
        for q in(0,m//4,m//2):print(n,s,q/m,'palm normal (in,up,fwd)',(r[q]*[-k,1,1]).round(2),'forearm',(f[q]*[-k,1,1]).round(2))
