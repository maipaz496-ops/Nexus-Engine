import sys; exec(open('escena.py').read()); exec(open('cosas.py').read()); q=float(sys.argv[1]) if len(sys.argv)>1 else 1
p=V['F_camino_granja']; i=int(np.argmin(np.hypot(p[:,0]-5650,p[:,1]+1330))); c=p[i]; t=p[i+2]-p[i-2]; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]]); n=n if n[1]<0 else -n; print(c,t,n); A=tuple(round(a/5)*5 for a in(c[0]-330,c[0]+330,c[1]-330,c[1]+330))
terrain(1000,9000,-3500,3000,5.,(A[0]+1,A[1]-1,A[2]+1,A[3]-1),keep=False); terrain(*A,1.5); country(); highways(('A1','anillo'),200)
H_=c+n*34; z=float(nh(*H_)); yaw=math.atan2(n[1],n[0])+math.pi/2+math.pi; KEEP.append((H_[0],H_[1],13,11)); house(H_[0],H_[1],z-.15,yaw+.25)
f0=c+n*9; fence([f0-t*60,f0-t*6]); fence([f0+t*4,f0+t*50]); w=c+n*20+t*13; wreck(w[0],w[1],float(nh(*w)),yaw+2.,'oxido',.06); T=c+n*24-t*19; drytree(T[0],T[1],float(nh(*T)),1.25,3); T=c+n*52+t*22; drytree(T[0],T[1],float(nh(*T)),1.5,8)
S_=c+n*62; print(field(S_[0]-170,S_[0]+150,S_[1]-150,S_[1]-25,miss=.30))
[turbine(x,y,at(x,y)[0],a=x,yaw=1.9) for x,y in((5350,-1980),(5620,-2050),(5900,-1960),(6120,-1800),(5150,-1850))]
bushes(A,8000); o=c+n*14; grass((o[0]-75,o[0]+75,o[1]-75,o[1]+75),52000)
light(9,150,.17,4.4); P=c-n*3.6+t*24; shoot((P[0],P[1],float(nh(*P))+2.1),(*(H_-t*3),z+4.6),'casa',31,.05,22 if q>=1 else 14,(1280,720) if q>=1 else (720,405))
