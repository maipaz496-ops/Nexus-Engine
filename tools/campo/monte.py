import sys; exec(open('escena.py').read()); exec(open('cosas.py').read()); q=float(sys.argv[1]) if len(sys.argv)>1 else 1
p=V['R_'+os.environ.get('VIA','bajada')]; z=gaussian_filter(at(p[:,0],p[:,1]),6)
if len(sys.argv)==3: [print(k*6,np.round(p[k]),round(z[k])) for k in range(0,len(p),12)]; sys.exit()
i=int(sys.argv[3]) if len(sys.argv)>3 else 430; c=p[i]; x0,y0=round(c[0]/5)*5,round(c[1]/5)*5; A=(x0-420,x0+420,y0-420,y0+420)
terrain(1000,9000,-3500,3000,5.,(A[0]+1,A[1]-1,A[2]+1,A[3]-1),keep=False); terrain(*A,1.5); country(); highways(traffic=120); [ramps(k) for k in cross()]; city(.5)
bushes(A,16000); grass((c[0]-60,c[0]+60,c[1]-60,c[1]+60),24000)
# guard rail with a line of light on the valley side
f=fine(p); zf=gaussian_filter(np.interp(np.arange(len(f))*2,np.arange(len(p))*6.,z),3); t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.c_[t[:,1],-t[:,0]]; near=np.hypot(*(f-c).T)<430; b=B()
for s_ in(-1,1):
    e=f+n*s_*5.1; low=at(f[:,0]+n[:,0]*s_*22,f[:,1]+n[:,1]*s_*22)<zf-4; k=[a for a in range(len(f)-1) if near[a] and low[a] and low[a+1]]
    for a in k:
        P0,P1=(*e[a],zf[a]+.62),(*e[a+1],zf[a+1]+.62); b.bar(P0,P1,.13,'chapa',6); 
        if a%2==0: b.bar((*e[a],zf[a]-.4),(*e[a],zf[a]+.72),.06,'acero',5); 
        if a%4==0: b.box((*e[a],zf[a]+.82),(.12,.12,.08),'ambar')
b.make('baranda')
j=i; cars(f[(np.hypot(*(f-c).T)<200)],zf[(np.hypot(*(f-c).T)<200)],4.2,3,5)
light(9,196)
off=float(sys.argv[4]) if len(sys.argv)>4 else 14.; P=(*(c+np.array([float(sys.argv[5]),float(sys.argv[6])]) if len(sys.argv)>6 else c),); Z=float(nh(*P)); shoot((P[0],P[1],Z+off),eval(os.environ.get('MIRA','(2100,-300,40)')),'monte',26,.2,22 if q>=1 else 12,(1280,720) if q>=1 else (720,405))
