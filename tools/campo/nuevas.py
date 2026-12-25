import sys; exec(open('escena.py').read()); exec(open('cosas.py').read()); exec(open('grandes.py').read()); w_=sys.argv[1]; q=float(sys.argv[2]); SZ=(1280,720) if q>=1 else (720,405); SP=int(24*q) if q>=1 else 14
def near(c,r,st=1.5): A=tuple(round(a/5)*5 for a in(c[0]-r,c[0]+r,c[1]-r,c[1]+r)); terrain(1000,9000,-3500,3000,5.,(A[0]+1,A[1]-1,A[2]+1,A[3]-1),keep=False); terrain(*A,st); country(); return A
def flat(cx,cy,r):
    global h; X,Y=np.meshgrid(X0+S*np.arange(W),Y0+S*np.arange(H)); d=np.hypot(X-cx,Y-cy); w=np.clip(1-(d-r)/70,0,1); w=w*w*(3-2*w); z=float(at(cx,cy)[0]); h=(h*(1-w)+z*w).astype('f4'); return z
if w_=='planta':
    c=(6480,250); z=flat(*c,250); A=near(c,430,2.5); highways(('A1','anillo'),260); KEEP.append((c[0]+20,c[1]+60,260,190)); plant(c[0],c[1],z+.4,-.12)
    for a,b_,H_,k in((-150,120,150,1),(-20,165,150,2),(110,150,128,3)): ca,sa=math.cos(-.12),math.sin(-.12); steam(c[0]+a*ca-b_*sa,c[1]+a*sa+b_*ca,z+H_,H_*.24,14,(24,6),k*20)
    bushes(A,14000); light(3.5,150,.12,2.); shoot((c[0]-235,c[1]-300,z+58),(c[0]+0,c[1]+45,z+52),'planta',24,.65,SP,SZ,hs_=.16)
elif w_=='gasolinera':
    p=V['F_ruta_vieja']; i=int(np.argmin(np.hypot(p[:,0]-6150,p[:,1]+560))); c=p[i]; t=p[i+2]-p[i-2]; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]]); e=c+n*31; flat(*e,44); A=near(c,330); highways(('A1','anillo'),260); KEEP.append((e[0],e[1],34,26)); z=float(nh(*e)); gasworks(e[0],e[1],z+.05,math.atan2(t[1],t[0]))
    zp=np.full(400,z+.18); v=np.array([e+t*(k-200)*.5-n*(10.4) for k in range(400)]); 
    P_=RL['F_ruta_vieja']; nubes(P_[0],P_[1]+.08,c+t*16,2,46,11,4.2); u=np.array([e+t*a-n*b_ for a in np.linspace(-10,14,40) for b_ in(9.6,)]); nubes(u,np.full(40,z+.2),e+t*200,3,400,6,4.2) if 0 else None
    bushes(A,7000); o=c-t*30; grass((o[0]-60,o[0]+90,o[1]-60,o[1]+60),34000); light(1.5,200,.07,.6); P=c-t*37-n*7; shoot((*P,float(nh(*P))+2.6),(*(e+t*1),z+4.6),'gasolinera',27,1.05,SP,SZ,hs_=.08)
elif w_=='vandalos':
    c=(4760,-1160); flat(*c,42); A=near(c,300); highways(('A1','anillo'),260); KEEP.append((c[0],c[1],33,28)); vandals(*c,nh); bushes(A,8000); grass((c[0]-70,c[0]+70,c[1]-90,c[1]+50),26000); light(.8,170,.035,.15); z=float(nh(*c)); shoot((c[0]+3,c[1]-20,z+5.),(c[0]-1,c[1]+8,z+2.6),'vandalos',24,1.1,SP,SZ,hs_=.05)
else:
    c=(5000,1010); flat(*c,46); A=near(c,300); highways(('A1','anillo'),260); KEEP.append((c[0]+1,c[1]+2,34,22)); refuge(*c,nh); bushes(A,8000); grass((c[0]-70,c[0]+70,c[1]-80,c[1]+50),26000); [turbine(x,y,at(x,y)[0],70,34,a=x,yaw=1.) for x,y in((4820,1240),(5090,1270))]; light(2.5,195,.10,1.4); z=float(nh(*c)); shoot((c[0]-4.5,c[1]-17.5,z+4.4),(c[0]+2.5,c[1]+7,z+2.2),'refugio',22,.75,SP,SZ,hs_=.12)
