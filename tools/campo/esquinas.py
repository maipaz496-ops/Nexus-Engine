import sys; s0=open('escena.py').read().replace('if True else None','if False else None'); exec(s0); exec(open('grandes.py').read()); q=float(sys.argv[1]); SZ=(1280,720) if q>=1 else (720,405); SP=int(30*q) if q>=1 else 16
from shapely.geometry import LineString,Polygon,box as bx,Point
from shapely.ops import unary_union
L=150; ave=bx(-L,-10.2,L,10.2); una=bx(-4.2,-L,4.2,L)                                   # avenue 2+2 with a median, street 1+1
cv=LineString([(-4.2+46,-L)]+[(42,-60)]+[(42-22+22*math.cos(t),-38+0+22*math.sin(t)) for t in np.linspace(0,math.pi/2,24)]+[(4,-16)]) if 0 else LineString([(62,-L),(62,-60)]+[(40+22*math.cos(t),-60+22*math.sin(t)) for t in np.linspace(0,math.pi/2,28)]+[(0,-38)])
man=cv.buffer(2.6,cap_style=2)                                                            # one way, one lane, that bends into the street
R=9.; road=unary_union([ave,una,man]).buffer(R,64).buffer(-R,64); med=unary_union([bx(-L,-1.5,-17,1.5),bx(17,-1.5,L,1.5)]).buffer(-1.49,32).buffer(1.49,32)
walk=road.buffer(5.,64).buffer(6,32).buffer(-6,32).intersection(bx(-L,-L,L,L)); M.update(asf=mat('asf',(.050,.050,.054),.42,dirt=.7,rust=(.082,.08,.077),scale=.35),cordon=mat('cordon',(.42,.41,.39),.7,dirt=.4,rust=(.24,.23,.21),scale=1.),vere=mat('vere',(.30,.29,.28),.7,dirt=.5,rust=(.20,.19,.185),scale=.5),pintu=mat('pintu',(.80,.79,.74),.45,dirt=.35,rust=(.4,.4,.38),scale=2.5),amari=mat('amari',(.75,.45,.05),.45,dirt=.35,rust=(.4,.26,.08),scale=2.5),pastito=mat('pastito',(.07,.16,.04),.9,dirt=.6,rust=(.12,.17,.05),scale=1.5),tactil=mat('tactil',(.66,.46,.08),.7))
def fill(g,z,h_,mt,bev=0):
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.is_empty or p.area<.01 or p.geom_type!='Polygon': continue
        c=bpy.data.curves.new('f','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=h_/2; c.bevel_depth=bev; c.bevel_resolution=2; c.materials.append(M[mt])
        for r in [p.exterior,*p.interiors]: P=np.array(r.coords)[:-1]; s=c.splines.new('POLY'); s.points.add(len(P)-1); s.points.foreach_set('co',np.c_[P,np.zeros(len(P)),np.ones(len(P))].astype('f4').ravel()); s.use_cyclic_u=True
        o=bpy.data.objects.new('f',c); o.location=(0,0,z+h_/2); C.objects.link(o)
fill(road.buffer(.1),-.3,.3,'asf'); fill(walk.difference(road.buffer(.34)),-.2,.36,'vere'); fill(road.buffer(.34).difference(road).intersection(bx(-L,-L,L,L)),-.2,.375,'cordon',.02); fill(med,-.1,.27,'cordon'); fill(med.buffer(-.3),.1,.12,'pastito'); fill(bx(-L,-L,L,L).difference(walk),-.2,.38,'horm')
def paint(g,mt='pintu'): fill(g,.001,.008,mt)
cross=unary_union([bx(-17.5,-60,17.5,17.5)]) ; free=bx(-L,-L,L,L)
def dash(a,b,vert,c): 
    k=a
    while k<b: paint(bx(c-.07,k,c+.07,k+3) if vert else bx(k,c-.07,k+3,c+.07)); k+=8
for s in(-1,1):
    for c in(5.6,-5.6): dash(24 if s>0 else -L,L if s>0 else -27,False,c)
    for c in(1.75,-1.75): paint(bx(20,c-.06,L,c+.06) if s>0 else bx(-L,c-.06,-20,c+.06),'amari')
    for c in(9.8,-9.8): paint(bx(22,c-.06,L,c+.06) if s>0 else bx(-L,c-.06,-22,c+.06))
for a,b in((23,L),(-34,-23)): 
    for e in(-.16,.16): paint(bx(e-.06,a,e+.06,b),'amari')
for a,b in((23,L),(-L,-66)):
    for e in(-3.8,3.8): paint(bx(e-.06,a,e+.06,b))
[paint(bx(e-.06,-L,e+.06,-66),'amari') for e in(-.16,.16)]
for off in(-2.2,2.2): paint(cv.parallel_offset(off,'left').buffer(.06,cap_style=2).difference(bx(-9,-60,13,-20)))
for s in(-1,1):                                                                       # zebra crossings between the rounded corners, stop lines
    for k in range(15): paint(bx(s*15.6-1.7,-9.45+k*1.3,s*15.6+1.7,-9.45+k*1.3+.65))if abs(-9.45+k*1.3+.32)>1.7 or 1 else None
    for k in range(6): paint(bx(-3.75+k*1.3,s*15.9-1.7,-3.75+k*1.3+.65,s*15.9+1.7))
paint(bx(18.6,1.9,19.1,9.6)); paint(bx(-19.1,-9.6,-18.6,-1.9)); paint(bx(.35,-19.4,3.7,-18.9)); paint(bx(-3.7,18.9,-.35,19.4))
def arrow(x,y,a,turn=False):
    from shapely import affinity as A
    g=unary_union([bx(-.09,-1.7,.09,.7),Polygon([(-.42,.6),(.42,.6),(0,1.8)])]); 
    if turn: g=unary_union([g,bx(0,-.5,.75,-.32),Polygon([(.7,-.85),(.7,.03),(1.45,-.41)])])
    paint(A.translate(A.rotate(g,a,origin=(0,0)),x,y))
arrow(27,3.7,90); arrow(27,7.7,90,True); arrow(-27,-3.7,-90); arrow(-27,-7.7,-90,True); arrow(2,-25,0,True); arrow(-2,26,180); arrow(62,-80,0); arrow(24,-38,90)
b=B()
for x,y in((12.2,14.6),(-12.2,14.6),(12.2,-14.6),(-12.2,-14.6)):                      # signals and tactile paving at each corner
    sx,sy=np.sign(x),np.sign(y); b.bar((x,y,.15),(x,y,6.2),.1,'acero',10); b.bar((x,y,6.),(x-sx*5.6 if 1 else x,y,6.3),.07,'acero',8); b.box((x-sx*5.2,y,6.05),(.34,.3,1.),'negro'); b.box((x-sx*5.2,y-sy*.17,6.35),(.2,.04,.2),'cola'); b.box((x-sx*5.2,y+sy*.17,6.35),(.2,.04,.2),'cola'); b.box((x,y-sy*.16,2.6),(.3,.2,.55),'negro'); b.box((x,y-sy*.27,2.7),(.18,.03,.2),'cian')
    a0=math.atan2(-sy,-sx); cx,cy=sx*(4.2+R),sy*(10.2+R)
    for k in range(-9,10):
        t=a0+k*.075; 
        if abs(k)<2: continue
        if k%2==0: b.bar((cx+(R-1.)*math.cos(t),cy+(R-1.)*math.sin(t),.15),(cx+(R-1.)*math.cos(t),cy+(R-1.)*math.sin(t),1.),.075,'ambar2',10)
    b.box((sx*13.6,sy*(10.2-.38),.03),(1.5,.6,.03),'negro'); [b.box((sx*13.6-.65+k*.19,sy*(10.2-.38),.055),(.07,.6,.03),'acero') for k in range(8)]
for x in list(range(-120,-20,22))+list(range(26,140,22)):
    for s in(-1,1): b.bar((x,s*11.3,.1),(x,s*11.3,8.4),.1,'acero',8); b.bar((x,s*11.3,8.4),(x,s*7.6,8.9),.07,'acero',6); b.box((x,s*8.2,8.82),(.32,1.7,.1),'luz')
    r=np.random.default_rng(x+500); b.bar((x+9,0,.2),(x+9,0,2.4),.11,'tronco',8)
b.make('cosas'); 
for x in list(range(-120,-20,22))+list(range(26,140,22)): o=blob('copa','mata',4,.4,.9,x+300,.1); o.scale=(3.4,3.4,3.4); o.location=(x+9,0,3.6)
old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/tmp/pk/out/ciudad2.glb'); new=[o for o in bpy.data.objects if o not in old]; ob={o.name.split('_NOLOD')[0]:o for o in new}; night=.25; _b=b
exec('if 1:\n'+s0[s0.index("    for m in bpy.data.materials:\n        if not m.name.startswith('fach_')"):s0.index("    def put(o,x,z,t=0)")])
for k,x,y,t in((9,54,56,0),(12,-54,56,0),(10,-54,-56,2),(14,124,56,0),(16,-124,56,0),(11,54,126,1),(13,-54,126,1),(15,-124,-56,2)): o=bpy.data.objects.new('e',ob[f'EN{k}' if abs(x)<60 and y<60 else f'EF{k}'].data); o.location=(x,y,.18); o.rotation_euler=(0,0,math.pi/2*t); C.objects.link(o)
for o in new: bpy.data.objects.remove(o)
xs=np.arange(-140,140.,2.); 
for sd,cc,y in((3,-52,0),(8,58,0)): nubes(np.c_[xs,np.zeros(len(xs))],np.zeros(len(xs))+.0,np.array([cc,0.]),4,34,sd,22.2) if 0 else None
ln=lambda pts,n_,R_,sd: nubes(np.array(pts,float),np.zeros(len(pts)),np.array([1e3,1e3]) if 0 else np.array(pts[len(pts)//2],float),n_,R_,sd,4.2)
UNSENT=True; ln([(x,7.6) for x in np.arange(24,110,2.)][::-1],3,60,3); ln([(x,-3.8) for x in np.arange(-110,-26,2.)],3,60,6); ln([(-2,y) for y in np.arange(26,90,2.)][::-1],2,50,9); ln([tuple(p) for p in np.array(cv.segmentize(2.).coords)[40:-4]],2,60,4); ln([(2,y) for y in np.arange(-120,-70,2.)],1,40,2)
light(38,292,.17,4.6); shoot((52,-88,56),(6,-17,0),'esquinas',27,-.1,SP,SZ,haze=(4000,(.8,.7,.65)),hs_=.2)
