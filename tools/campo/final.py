import sys; exec(open('escena.py').read()); exec(open('cosas.py').read()); q=float(sys.argv[1]) if len(sys.argv)>1 else 1
# the abandoned station by the old road, the solar field and the motorway behind
p=V['F_ruta_vieja']; i=int(np.argmin(np.hypot(p[:,0]-4330,p[:,1]+180))); c=p[i]; t=p[i+2]-p[i-2]; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]]); yaw=math.atan2(t[1],t[0]); print(c,t)
terrain(1000,9000,-3500,3000,5.,(4001,4899,-419,479),keep=False); terrain(4000,4900,-420,480,1.5); country(); highways(('A1','anillo'),90)
e=c+n*26; z=float(nh(*(c+n*14))); KEEP.append((e[0],e[1],24,18)); station(e[0],e[1],z+.05,yaw+math.pi*0)
w=c+n*13-t*20; wreck(w[0],w[1],float(nh(*w)),yaw+.5); w=c+n*17+t*14; wreck(w[0],w[1],float(nh(*w)),yaw-2.2,'chapa',.05)
print('panels',field(4090,4560,-40,60),field(4560,4880,-60,40))
bushes((4000,4900,-420,480),9000); o=c-t*62; grass((o[0]-70,o[0]+130,o[1]-70,o[1]+90),46000)
pylon((4020,-70),(4900,-110),6); [turbine(x_,y_,at(x_,y_)[0],a=a_,yaw=2.2) for x_,y_,a_ in((4700,760,.3),(5000,900,1.1),(5250,700,.8),(4450,930,.1),(5560,1000,1.6),(5450,400,.5))]
_c0=c
city(1.15)
# a camp fire in a drum, a dim lamp still alive under the canopy, the totem
exec(open('grandes.py').read()); b=B(); f=c+n*13.+t*6; zf=float(nh(*f)); b.bar((f[0],f[1],zf),(f[0],f[1],zf+.92),.31,'oxido',14); flames(b,f[0],f[1],zf+.85,1.2,5); b.make('fuego'); lamp((f[0],f[1],zf+1.8),(1,.40,.12),900,.3)
s_=c+n*22-t*4; lamp((s_[0],s_[1],z+4.8),(.35,.85,1),700,.5); s_=c+n*20+t*8; lamp((s_[0],s_[1],z+4.8),(.35,.85,1),260,.4)
light(.6,196,.075,.35); P=c+t*float(sys.argv[2])+n*float(sys.argv[3]); G=c-t*60+n*float(sys.argv[4]); SZ=(1600,900) if q>=1 else (720,405)
shoot((P[0],P[1],float(nh(*P))+float(sys.argv[5])),(G[0],G[1],z+float(sys.argv[6])),'final',float(sys.argv[7]),1.05,40 if q>=1 else 14,SZ,haze=(5200,(.50,.24,.42)),hs_=.14)
