import sys; exec(open('escena.py').read()); exec(open('cosas.py').read()); q=float(sys.argv[1]) if len(sys.argv)>1 else 1
terrain(1000,9000,-3500,3000,5.); country(); highways(traffic=300); [ramps(k) for k in cross()]; city(.8)
for k in range(2): o=blob(f'b{k}',('mata','mata2')[k],2,.55,.75,k+2,.1); scatter(o,16000,(3200,5200,-900,900),.9,0,((2,4.5),(1.,3))[k],26,3+k)
p,z=ZA['A1']; i=int(np.argmin(np.hypot(p[:,0]-4330,p[:,1]-120))); t=p[i]-p[i+2]; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]])
nubes(p,z,p[i],85,330); gantry(p[::-1],z[::-1],len(p)-1-(i-38),[(6.4,'CIUDAD'),(16.4,'COSTA')])
print(p[i],t,z[i]); light(7,205,.16,4.); P=p[i]-t*3+n*4.; shoot((P[0],P[1],z[i]+6.2),(*(p[i]+t*150+n*-9),z[i]+13),'autopista',25,.12,int(26*q) if q>=1 else 12,(1280,720) if q>=1 else (720,405))
