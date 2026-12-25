import sys; exec(open('escena.py').read()); exec(open('cosas.py').read()); q=float(sys.argv[1]) if len(sys.argv)>1 else 1
c=cross()[int(sys.argv[2]) if len(sys.argv)>2 else 0]; print(cross()); A=(c[0]-300,c[0]+300,c[1]-300,c[1]+300); A=tuple(round(a/5)*5 for a in A)
terrain(1000,9000,-3500,3000,5.,(A[0]+1,A[1]-1,A[2]+1,A[3]-1),keep=False); terrain(*A,2.); country(); highways(traffic=420); [ramps(k) for k in cross()]; city(1.2); bushes(A,9000)
light(2.5,192,.10,1.3); D=eval(sys.argv[3]) if len(sys.argv)>3 else (380,-190,95); shoot((c[0]+D[0],c[1]+D[1],D[2]),(c[0]-260,c[1]+40,14),'cruce',27,.75,22 if q>=1 else 12,(1280,720) if q>=1 else (720,405),hs_=.12)
