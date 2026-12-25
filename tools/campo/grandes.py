def lathe(name,prof,at_,mt,k=64,col=None):
    prof=np.array(prof,float); a=np.linspace(0,2*np.pi,k,endpoint=False); v=np.stack([np.c_[r*np.cos(a),r*np.sin(a),np.full(k,z)] for r,z in prof]).reshape(-1,3); q=np.arange(k); w=(q+1)%k; f=np.concatenate([np.c_[i*k+q,i*k+w,(i+1)*k+w,(i+1)*k+q] for i in range(len(prof)-1)]); o=mesh(name,v,f,[mt],smooth=True); o.location=at_; return o
def ring(at_,r,mt,w=.35,k=96): lathe('anillo',[(r-w,-w),(r+w,-w),(r+w,w),(r-w,w),(r-w,-w)],at_,mt,k)
def steam(x,y,z,r=36,n=15,lean=(26,10),seed=1):
    if 'vapor' not in M:
        m=mat('vapor',(.95,.95,.95),1.); g=m.node_tree.nodes; l=m.node_tree.links; b=g['Principled BSDF']; lw=g.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; t=g.new('ShaderNodeMapRange'); t.inputs[1].default_value=.98; t.inputs[2].default_value=.35; t.inputs[3].default_value=0; t.inputs[4].default_value=.42; l.new(lw.outputs['Facing'],t.inputs[0]); l.new(t.outputs[0],b.inputs['Alpha']); b.inputs['Subsurface Weight'].default_value=0; M['vapor']=m
    R=np.random.default_rng(seed)
    for k in range(n): o=blob(f'v{k}','vapor',4,.28,1.,k+seed,0); s=r*(1.5+k*.22)*R.uniform(.8,1.1); o.scale=(s,s,s*.8); o.location=(x+lean[0]*k*(1+k*.04)+R.normal(0,r*.16),y+lean[1]*k+R.normal(0,r*.16),z-r*.45+k*r*.55); o.rotation_euler=tuple(R.uniform(0,6,3)); [setattr(p,'use_smooth',True) for p in o.data.polygons]
def plant(x,y,z,yaw=0):
    """a fusion and nuclear works: cooling towers, reactor domes with a glowing ring, turbine hall, columns, pipes, tanks"""
    old=set(bpy.data.objects); hyp=lambda H_,rb,rt: [(rt*math.sqrt(1+((h_-H_*.76)/(H_*.76))**2*((rb/rt)**2-1)),h_) for h_ in np.linspace(9,H_,26)]
    for cx,cy,H_ in((-150,120,150),(-20,165,150),(110,150,128)):
        p=hyp(H_,H_*.39,H_*.235); lathe('torre',p+[(p[-1][0]-1.3,H_),(p[-1][0]-1.3,H_-25)],(cx,cy,0),'horm',72); b=B(); r0=p[0][0]
        for k in range(36): a=k*2*math.pi/36; b.bar(((r0+4)*math.cos(a),(r0+4)*math.sin(a),0),(r0*math.cos(a+.09),r0*math.sin(a+.09),9.4),.7,'horm',5); b.bar(((r0+4)*math.cos(a),(r0+4)*math.sin(a),0),(r0*math.cos(a-.09),r0*math.sin(a-.09),9.4),.7,'horm',5)
        b.make('patas',(cx,cy,0)); ring((cx,cy,H_+.3),p[-1][0]+.4,'cian',.5); ring((cx,cy,H_*.76),p[19][0]+.6,'magenta',.35)
        for k in range(8): a=k*math.pi/4; b2=B(); b2.box((cx+(p[-1][0])*math.cos(a),cy+(p[-1][0])*math.sin(a),H_+1.4),(1.2,1.2,1.6),'cola'); b2.make('baliza')
    for cx in(-130,-45,40):
        lathe('reactor',[(21,0),(21,24)]+[(21*math.cos(t),24+17*math.sin(t)) for t in np.linspace(0,1.5,12)],(cx,30,0),'horm',56); ring((cx,30,24),21.4,'cian',.7); ring((cx,30,12),21.3,'cian',.25); lathe('nucleo',[(4,40),(4,58),(2.4,60),(2.4,66)],(cx,30,0),'blanco',24); [ring((cx,30,h_),4.2,'cian',.3,32) for h_ in(45,49,53)]
        b=B(); 
        for k in range(12): a=k*math.pi/6; b.pr([(cx+21*math.cos(a+s_)*e,30+21*math.sin(a+s_)*e,0) for s_,e in((-.04,1),(.04,1),(.04,1.2),(-.04,1.2))],[(cx+21*math.cos(a+s_)*e,30+21*math.sin(a+s_)*e,25) for s_,e in((-.04,1),(.04,1),(.04,1.06),(-.04,1.06))],'horm')
        b.make('costillas')
    b=B(); b.box((-45,-22,13),(230,34,26),'chapa'); b.box((-45,-22,27.5),(222,26,3),'acero')
    for k in range(28): b.box((-156+k*8.2,-39.3,13),(1.1,1.0,26),'acero'); b.box((-152+k*8.2,-39.15,18),(5.6,.2,3.),'ventana' if k%4 else 'vidrio'); b.box((-152+k*8.2,-39.15,8.),(5.6,.2,1.6),'ventana' if k%3 else 'vidrio')
    for k in range(9): b.box((-145+k*25,-22,31),(9,9,5),'chapa'); b.bar((-145+k*25,-22,33),(-145+k*25,-22,36),3.6,'negro',16)
    b.box((-45,-39.6,24.6),(230,.3,.5),'cian'); b.box((-45,-39.6,.8),(230,.3,.3),'ambar')
    r=np.random.default_rng(6)
    for k in range(9):                                                              # process columns with galleries
        cx,cy=100+18*(k%5)+r.uniform(-3,3),-45+30*(k//5)+r.uniform(-4,4); H_=r.uniform(38,84); w=r.uniform(2,4.4); b.bar((cx,cy,0),(cx,cy,H_),w,('blanco','chapa','acero')[k%3],18); b.bar((cx,cy,H_),(cx,cy,H_+3),w,'chapa',18,.4)
        for e in np.arange(9,H_,9.5): b.bar((cx,cy,e),(cx,cy,e+.35),w+1.5,'acero',18); b.box((cx+w+1.2,cy-1,e+1.),(.35,.35,.35),'faro'); b.box((cx-w-1.2,cy-1,e+1.),(.35,.35,.35),'ambar')
    for cx,H_ in((85,140),(97,152)): 
        for e in range(8): b.bar((cx,10,H_*e/8),(cx,10,H_*(e+1)/8),2.6-e*.13,('blanco','oxido')[e%2],18,2.6-(e+1)*.13)
        b.box((cx,10,H_+.8),(1.,1.,1.4),'cola'); b.box((cx,10,H_*.5),(6.2,.4,.4),'cola')
    for k in range(7): yy=-58-k*2.2; hh=7+(k%3)*1.5; b.bar((-165,yy,hh),(215,yy,hh),.75,('chapa','blanco','oxido')[k%3],10); 
    for k in range(20): xx=-160+k*19.5; b.box((xx,-65,5.),(1,19,1),'acero'); [b.box((xx,yy,3.),(.9,.9,10),'acero') for yy in(-56,-74)]; b.box((xx,-74.6,6.2),(.5,.2,.5),'faro')
    for k in range(4): b.bar((150+k*17-8,20,6),(150+k*17-8,20,6.1),.1,'acero')
    for k in range(6): xx=-150+k*52; b.bar((xx,-58,8),(xx,-40,14),.9,'chapa',10); b.bar((xx+4,-58,8),(xx+4,-40,14),.9,'oxido',10)
    b.box((20,60,-1),(470,340,2),'deck'); b.make('planta')
    for k in range(5):
        cx,cy=175+(k%3)*34-20,40+(k//3)*38; lathe('esfera',[(13*math.cos(t),19+13*math.sin(t)) for t in np.linspace(-1.55,1.55,20)],(cx,cy,0),'blanco',36); ring((cx,cy,19),13.2,('magenta','cian')[k%2],.25,48); b=B(); [b.bar((cx+12*math.cos(a),cy+12*math.sin(a),0),(cx+12*math.cos(a),cy+12*math.sin(a),18),.6,'acero') for a in np.arange(0,6.2,.785)]; b.make('patas')
    for k in range(10): 
        l_=bpy.data.lights.new('l','POINT'); l_.energy=60000 if k%2 else 45000; l_.color=((1,.62,.3),(.35,.8,1))[k%2]; l_.shadow_soft_size=2; o=bpy.data.objects.new('l',l_); C.objects.link(o); o.location=(-150+k*42,-85 if k%2 else 70,16)
    e=bpy.data.objects.new('raiz',None); C.objects.link(e)
    for o in [o for o in bpy.data.objects if o not in old and o!=e and o.parent is None]: o.parent=e
    e.location=(x,y,z); e.rotation_euler[2]=yaw
def lamp(p,col,en,s=.3,kind='POINT'):
    l_=bpy.data.lights.new('l',kind); l_.energy=en; l_.color=col; l_.shadow_soft_size=s; o=bpy.data.objects.new('l',l_); C.objects.link(o); o.location=p; return o
def flames(b,x,y,z,s=1.,seed=1):
    r=np.random.default_rng(seed)
    for k in range(9): a=r.uniform(0,6.28); d=r.uniform(0,.25)*s; h_=r.uniform(.5,1.3)*s; b.bar((x+d*math.cos(a),y+d*math.sin(a),z),(x+d*.3*math.cos(a)+r.normal(0,.08),y+d*.3*math.sin(a)+r.normal(0,.08),z+h_),.13*s,('fuego','fuego2')[k%2] if k<7 else 'fuego2',6,.005)
def gasworks(x,y,z,yaw):
    """a charging and hydrogen station that is open: a lit canopy, dispensers, a shop full of light"""
    b=B(); b.box((0,0,-.35),(56,36,1.),'deck')
    b.pr([(-19,-15,5.6),(19,-15,5.6),(17,2,5.6),(-17,2,5.6)],[(-20,-16,6.6),(20,-16,6.6),(18,3,6.6),(-18,3,6.6)],'blanco')
    for a,c in(((-20,-16.05),(20,-16.05)),((20,-16),(18,3)),((-20,-16),(-18,3))): b.bar((*a,6.62),(*c,6.62),.09,'cian',6); b.bar((*a,5.75),(*c,5.75),.05,'magenta',6)
    [b.box((-14+k*7,-10+q*6,5.57),(3.2,.5,.06),'luz') for k in range(5) for q in range(2)]
    for cx in(-10,10): b.pr([(cx-.5,-7,0),(cx+.5,-7,0),(cx+.5,-6,0),(cx-.5,-6,0)],[(cx-1.6,-8.4,5.6),(cx+1.6,-8.4,5.6),(cx+1.6,-4.6,5.6),(cx-1.6,-4.6,5.6)],'blanco')
    for cx in(-15,-5,5,15): b.box((cx,-6.5,.2),(3.6,1.4,.36),'horm'); b.pr([(cx-.45,-6.8,.38),(cx+.45,-6.8,.38),(cx+.45,-6.2,.38),(cx-.45,-6.2,.38)],[(cx-.36,-6.65,2.5),(cx+.36,-6.65,2.5),(cx+.36,-6.35,2.5),(cx-.36,-6.35,2.5)],'negro'); b.box((cx,-6.79,1.85),(.52,.03,.5),'pantalla'); b.box((cx,-6.84,.62),(.7,.03,.05),'cian'); b.bar((cx+.46,-6.5,1.6),(cx+.8,-6.8,1.),.03,'negro',5); [b.bar((cx+g,-7.05,.36),(cx+g,-7.05,1.2),.08,'ambar') for g in(-1.5,1.5)]
    b.box((0,11.2,2.2),(30,8.4,4.4),'horm'); b.box((0,10.9,4.75),(31.4,10,.6),'negro'); b.box((0,5.87,4.75),(31.4,.08,.12),'magenta'); b.box((0,7.02,1.75),(27,.12,3.1),'tienda')
    [b.box((-13.4+k*2.68,6.93,1.75),(.1,.1,3.2),'negro') for k in range(11)]; r=np.random.default_rng(3)
    for k in range(40): cx=-12.6+k*.64; [b.box((cx,6.95-.0,.55+q*.62),(.42,.04,r.uniform(.2,.45)),('oxido','chapa','vidrio','madera')[int(r.integers(4))]) for q in range(3) if r.random()<.75 and abs(cx)>1.6]
    b.box((0,6.94,1.4),(2.4,.06,2.4),'luz'); [b.bar((21+k*3,10,.2),(21+k*3,10,5.6),1.25,'blanco',20) for k in range(2)]; [b.bar((21+k*3,10,e),(21+k*3,10,e+.15),1.28,'cian',20) for k in range(2) for e in(1.2,4.6)]
    b.box((25,-15,4.6),(3,.7,9.8),'negro'); b.box((25,-15.38,5.),(2.5,.04,8.6),'pantalla'); b.box((25,-15.42,9.2),(3.05,.08,.1),'magenta'); b.make('gasolinera',(x,y,z),yaw,.02)
    for w,cx,cz,s,ro,py in(('CARGA',0,5.72,1.1,0,-16.2),('24 H',0,5.25,1.,0,5.8),):
        c=bpy.data.curves.new('t','FONT'); c.body=w; c.size=s; c.align_x='CENTER'; c.materials.append(M['letra']); c.extrude=.04; o=bpy.data.objects.new('t',c); C.objects.link(o); R=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Translation((cx,py,cz if w=='CARGA' else 5.15))@Matrix.Rotation(math.pi/2,4,'X'); o.matrix_world=R
    for k in(-12,0,12): q_=Matrix.Rotation(yaw,3,'Z')@Vector((k,-7,5.2)); o=lamp((x+q_[0],y+q_[1],z+q_[2]),(.85,.93,1),900,1.2)
    q_=Matrix.Rotation(yaw,3,'Z')@Vector((0,3,2.6)); lamp((x+q_[0],y+q_[1],z+q_[2]),(1,.80,.6),700,1.5)
def person(b,x,y,z,yaw,mt='negro',mt2='chapa',sit=False,up=0.,k=0):
    """a figure seen from afar: legs, coat, arms, head, hood"""
    c,s=math.cos(yaw),math.sin(yaw); q=lambda f,l,h_:(x+f*c-l*s,y+f*s+l*c,z+h_); h0=.48 if sit else .92
    for e in(-1,1):
        if sit: b.bar(q(.0,e*.1,.5),q(.42,e*.13,.5),.085,mt,8); b.bar(q(.42,e*.13,.5),q(.46,e*.13,0),.065,mt,8)
        else: b.bar(q(.0,e*.09,.92),q(.05*e+(.1*e if k%2 else 0),e*.12,.48),.088,mt,8,.07); b.bar(q(.05*e+(.1*e if k%2 else 0),e*.12,.48),q(-.03*e+(.16*e if k%2 else 0),e*.12,.04),.068,mt,8,.05); b.box(q(.06-.03*e+(.16*e if k%2 else 0),e*.12,.04),(.27,.1,.09),'negro',yaw)
        a=up if e>0 else 0; b.bar(q(0,e*.2,h0+.52),q(.10+a*.1,e*.28,h0+.24+a*.45),.058,mt2,8,.05); b.bar(q(.10+a*.1,e*.28,h0+.24+a*.45),q(.30,e*.2,h0+.16+a*.85),.048,mt2,8,.036); b.bar(q(.30,e*.2,h0+.16+a*.85),q(.36,e*.19,h0+.17+a*.93),.04,'piel',6)
    b.bar(q(0,0,h0-.05),q(0,0,h0+.32),.15,mt2,10,.17); b.bar(q(0,0,h0+.32),q(-.01,0,h0+.58),.175,mt2,10,.10); b.bar(q(0,0,h0+.56),q(.01,0,h0+.66),.055,'piel',8)
    b.bar(q(.02,0,h0+.64),q(.02,0,h0+.76),.075,'piel',10,.10); b.bar(q(.02,0,h0+.76),q(.01,0,h0+.87),.105,('pelo','oxido','negro','cian2')[k%4],10,.05)
    if k%3==0: b.bar(q(-.05,0,h0+.55),q(-.03,0,h0+.80),.12,mt2,10,.11)
def container(b,x,y,z,yaw,mt,L=6.1,open_=False,tilt=0):
    c,s=math.cos(yaw),math.sin(yaw); b.box((x,y,z+1.3),(L,2.44,2.6),mt,yaw)
    for k in range(int(L/.38)): f=-L/2+.2+k*.38; [b.box((x+f*c-l*s,y+f*s+l*c,z+1.3),(.16,.07,2.35),mt,yaw) for l in(-1.25,1.25)]
    if open_: b.box((x+(L/2+.02)*c,y+(L/2+.02)*s,z+1.25),(.05,2.1,2.2),'negro',yaw)
def vandals(cx,cy,H_):
    """the raiders' waste ground: a wall of scrap and buses, a stage of containers, fires in drums, floodlights, a crane with a wreck, spikes"""
    r=np.random.default_rng(8); b=B(); mts=('oxido','chapa','oxido','madera','acero')
    for k in range(64):
        a=math.pi*(.02+k/64*1.96)-math.pi*.48; 
        if abs((a+math.pi/2+math.pi)%(2*math.pi)-math.pi)<.20: continue
        R=31+r.normal(0,.5); x,y=cx+R*math.cos(a),cy+R*math.sin(a)*.8; z=H_(x,y); h_=r.uniform(2.6,5.2); w=r.uniform(2.4,3.6); b.box((x,y,z+h_/2-.3),(.12,w,h_),mts[int(r.integers(5))],a+r.normal(0,.12)); 
        if k%2: b.bar((x,y,z),(x+.8*math.cos(a),y+.8*math.sin(a),z+h_+r.uniform(.4,1.8)),.07,'acero',5,.01)
        if k%3==0: b.box((x-.2*math.cos(a),y-.2*math.sin(a),z+h_*.55),(.1,1.2,.9),mts[int(r.integers(5))],a)
    g=lambda x,y:H_(cx+x,cy+y)
    z=g(-9,15); container(b,cx-10,cy+15,z,.05,'oxido',12); container(b,cx+3,cy+16,g(3,16),-.08,'chapa',6.1); container(b,cx-8,cy+15,z+2.62,.16,'azul',6.1,True); container(b,cx+15,cy+13,g(15,13),-.6,'rojo',6.1,True); container(b,cx-21,cy+6,g(-21,6),1.35,'azul',12); container(b,cx+22,cy+2,g(22,2),1.7,'oxido',6.1)
    b.box((cx-1,cy+14.4,z+2.75),(7,3.4,.18),'madera',0); [b.bar((cx-4+k*1.5,cy+12.8,z+2.8),(cx-4+k*1.5,cy+12.8,z+3.8),.04,'oxido') for k in range(5)]; b.bar((cx-4,cy+12.8,z+3.8),(cx+2,cy+12.8,z+3.8),.04,'oxido')
    for k in range(9): b.box((cx+3.2+k*.28,cy+12.6-k*.0-.8,z+2.6-k*.3),(.3,1.2,.06),'chapa')
    for x,y in((-4,3),(6,-1),(-12,-6),(11,7)): zz=g(x,y); b.bar((cx+x,cy+y,zz),(cx+x,cy+y,zz+.92),.31,'oxido',14); flames(b,cx+x,cy+y,zz+.85,1.25,int(x+40)); lamp((cx+x,cy+y,zz+1.7),(1,.42,.12),420,.25)
    zz=g(0,-4.5)
    for k in range(12): a=k*.52; b.box((cx+1.3*math.cos(a),cy-4.5+1.3*math.sin(a),zz+.12),(.5,.32,.35),'roca',a)
    flames(b,cx,cy-4.5,zz+.1,1.8,77); lamp((cx,cy-4.5,zz+1.6),(1,.40,.11),1300,.5)
    for x,y in((-15,11),(14,16)): zz=g(x,y); b.bar((cx+x,cy+y,zz),(cx+x,cy+y,zz+10),.16,'acero'); b.box((cx+x,cy+y-.3,zz+9.8),(2.4,.4,.7),'faro'); o=lamp((cx+x,cy+y-.8,zz+9.6),(.75,.9,1),5200,.4,'SPOT'); o.data.spot_size=1.25; o.data.spot_blend=.6; o.rotation_euler=Vector((-x*.5,-14,-9)).to_track_quat('-Z','Y').to_euler()
    zz=g(19,17); b.bar((cx+19,cy+19,zz),(cx+19,cy+19,zz+16),.55,'ambar2',4); b.bar((cx+22,cy+20,zz+15),(cx+3,cy+11,zz+17.5),.4,'ambar2',4); b.bar((cx+5,cy+12,zz+17),(cx+5,cy+12,zz+8.6),.05,'negro',4); b.box((cx+5,cy+12,zz+8.),(4.3,1.8,.75),'oxido',.5); b.box((cx+5,cy+12,zz+8.6),(2.2,1.5,.5),'negro',.5)
    for x,y,a,m_ in((-6,-11,.4,'oxido'),(9,-9,2.5,'chapa'),(-17,-3,1.2,'negro')): pass
    P=[(1.9,-3.4,3.7,1,0,0),(-1.7,-3.2,5.2,0,0,1),(-2.2,-5.6,.5,0,0,2),(2.3,-5.6,2.6,0,0,3),(-4.9,2.2,.8,0,0,4),(-3.,2.4,2.6,0,.0,5),(5.1,-1.6,.6,0,0,6),(-1.6,13.6,-1.57,2.75,1,7),(.6,13.6,-1.5,2.75,.6,8),(12.2,5.4,2.5,0,0,9),(-10.6,-5.2,-2.5,0,0,10),(-13,-7.4,.9,0,0,11),(3.6,3.8,-1.9,0,0,12)]
    for x,y,a,h_,u_,k in P: zz=g(x,y); person(b,cx+x,cy+y,zz+(h_ if h_>1.5 else 0),a,('negro','azul','negro','cuero')[k%4],('cuero','rojo','negro','oxido')[k%4],h_==1,u_,k)
    b.box((cx+1.9,cy-3.4+.0,g(1.9,-3.4)+.22),(.5,.6,.45),'madera'); b.box((cx-8,cy+13.5,z+4.2),(4.6,.06,1.5),'negro',.16)
    b.make('baldio',(0,0,0),0,.0)
    for x,y,a,m_ in((-6,-11,.5,'oxido'),(9.5,-9,2.4,'chapa'),(-17,-2,1.2,'oxido'),(17,-6,-.6,'negro')): wreck(cx+x,cy+y,float(g(x,y)),a,m_,.04)
    c=bpy.data.curves.new('t','FONT'); c.body='FUERA'; c.size=1.35; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(M['magenta']); c.extrude=.03; o=bpy.data.objects.new('t',c); C.objects.link(o); o.location=(cx-8,cy+13.35,z+4.2); o.rotation_euler=(math.pi/2,0,.16)
def dome(b,x,y,z,r,mt,frame='blanco'):
    P=lambda i,j:(x+r*math.cos(i*math.pi/8)*math.cos(j*math.pi/12),y+r*math.sin(i*math.pi/8)*math.cos(j*math.pi/12),z+r*math.sin(j*math.pi/12)*1.02)
    for j in range(6):
        for i in range(16): b.bar(P(i,j),P(i+1,j),.045,frame,4); b.bar(P(i,j),P(i+(j%2),j+1),.045,frame,4)
    return lathe('piel',[(r*.985*math.cos(t),r*.985*math.sin(t)*1.02) for t in np.linspace(0,1.55,14)],(x,y,z),mt,32)
def refuge(cx,cy,H_):
    """where the good ones live: greenhouses under domes, containers turned into homes, a long table, strings of lamps, solar roofs, a garden and a water tower"""
    r=np.random.default_rng(5); b=B(); g=lambda x,y:float(H_(cx+x,cy+y))
    for x,y,a,m_,L in((-15,12,.1,'blanco',12),(-2,15,-.04,'verde',12),(11,13,-.22,'azul',12),(-22,2,1.45,'madera',6.1)):
        z=g(x,y); container(b,cx+x,cy+y,z,a,m_,L); c,s=math.cos(a),math.sin(a); f=lambda u,l,h_:(cx+x+u*c-l*s,cy+y+u*s+l*c,z+h_)
        for u in np.arange(-L/2+1.7,L/2-1,3.): b.box(f(u,-1.30,1.55),(1.5,.06,1.1),'ventana',a); [b.box(f(u+e,-1.33,1.55),(.09,.1,1.3),'blanco',a) for e in(-.78,.78)]; b.box(f(u,-1.45,.88),(1.6,.35,.25),'madera',a); [b.bar(f(u+e,-1.45,1.),f(u+e+.05,-1.5,1.3),.09,'hoja',6,.02) for e in(-.6,-.25,.1,.5)]
        b.pr([f(-L/2,-1.3,2.75),f(L/2,-1.3,2.75),f(L/2,-4.2,2.45),f(-L/2,-4.2,2.45)],[f(-L/2,-1.3,2.82),f(L/2,-1.3,2.82),f(L/2,-4.2,2.52),f(-L/2,-4.2,2.52)],'tela'); [b.bar(f(u,-4.1,0),f(u,-4.1,2.5),.05,'madera') for u in(-L/2+.2,0,L/2-.2)]
        for u in np.arange(-L/2+1,L/2-.5,2.05): b.pr([f(u-.95,-1,2.75),f(u+.95,-1,2.75),f(u+.95,1.1,3.6),f(u-.95,1.1,3.6)],[f(u-.95,-1,2.82),f(u+.95,-1,2.82),f(u+.95,1.1,3.67),f(u-.95,1.1,3.67)],'solar2')
        for u in(-L/4,L/4): q=f(u,-2.6,2.2); lamp(q,(1,.72,.42),70,.2)
    z=g(-15,12); container(b,cx-14,cy+12.4,z+2.65,.1,'madera',6.1); [b.box((cx-16+k*2.2,cy+11.0+k*.22,z+4.2),(1.4,.06,1.1),'ventana',.1) for k in range(3)]
    for x,y,R in((20,2,6.5),(27,13,5)):
        z=g(x,y); dome(b,cx+x,cy+y,z,R,'inver'); [b.box((cx+x+u,cy+y+v,z+.35),(2.6,.8,.6),'madera') for u in(-2.2,1.8) for v in(-2.6,-.9,.9,2.6)]; [b.bar((cx+x+u+r.uniform(-1.2,1.2),cy+y+v,z+.6),(cx+x+u+r.uniform(-1.3,1.3),cy+y+v+r.uniform(-.3,.3),z+r.uniform(1.1,2.2)),.22,'hoja',6,.03) for u in(-2.2,1.8) for v in(-2.6,-.9,.9,2.6) for _ in range(11)]; lamp((cx+x,cy+y,z+3.4),(.95,.55,1),420,.6)
    for k in range(5):                                                               # kitchen garden
        x=-9+k*3.; z=g(x,-11); b.box((cx+x,cy-10.5,z+.2),(1.3,6,.42),'madera'); [b.bar((cx+x+r.uniform(-.45,.45),cy-10.5+r.uniform(-2.7,2.7),z+.4),(cx+x+r.uniform(-.6,.6),cy-10.5+r.uniform(-2.8,2.8),z+r.uniform(.7,1.3)),.17,'hoja',6,.02) for _ in range(34)]
    z=g(0,2); b.box((cx,cy+2,z+.78),(7.5,1.15,.07),'madera'); [b.box((cx+u,cy+2,z+.39),(.1,1,.78),'madera') for u in(-3.3,0,3.3)]; [b.box((cx,cy+2+v,z+.45),(7.3,.36,.06),'madera') for v in(-1.05,1.05)]; [b.bar((cx+r.uniform(-3.4,3.4),cy+2+r.uniform(-.4,.4),z+.81),(cx+r.uniform(-3.4,3.4)*0+cx*0+0+cx-cx,0,0),0.0001,'blanco') for _ in range(0)]
    for k in range(8): b.bar((cx-3.2+k*.9,cy+2+.25*(-1)**k,z+.82),(cx-3.2+k*.9,cy+2+.25*(-1)**k,z+.98),.09,('blanco','oxido','cian2')[k%3],10)
    M_=[(-17,-2),(-8,7),(3,-4.5),(9,7),(15,-5),(-9,-5)]; tops=[]
    for x,y in M_: z=g(x,y); b.bar((cx+x,cy+y,z),(cx+x,cy+y,z+5),.09,'madera'); tops.append(np.array((cx+x,cy+y,z+4.9)))
    for i,j in((0,1),(1,3),(1,2),(2,3),(3,4),(2,4),(0,5),(5,2)):
        u=np.linspace(0,1,17); w=tops[i][None]*(1-u)[:,None]+tops[j][None]*u[:,None]; w[:,2]-=4*u*(1-u)*1.1; [b.bar(w[k],w[k+1],.015,'negro',3) for k in range(16)]; [b.box(tuple(w[k]-(0,0,.12)),(.13,.13,.16),'bombita') for k in range(1,16)]; lamp(tuple(w[8]-(0,0,.4)),(1,.72,.40),85,.5)
    z=g(-26,14); [b.bar((cx-26+a*1.9,cy+14+c*1.9,z-.3),(cx-26+a*1.3,cy+14+c*1.3,z+7),.13,'madera') for a in(-1,1) for c in(-1,1)]; b.bar((cx-26,cy+14,z+7),(cx-26,cy+14,z+10),1.9,'chapa',20); b.bar((cx-26,cy+14,z+10),(cx-26,cy+14,z+11),2.,'verde',20,.1)
    z=g(6,-7); flames(b,cx+7,cy-5.5,z,1.2,3); lamp((cx+7,cy-5.5,z+1.),(1,.5,.18),190,.3); [b.box((cx+7+.7*math.cos(a),cy-5.5+.7*math.sin(a),z+.1),(.35,.25,.25),'roca',a) for a in np.arange(0,6.2,.7)]
    P=[(-2.4,.95,1.57,1,0,0),(-1,.95,1.57,1,0,1),(1.6,.95,1.57,1,0,5),(-1.8,3.05,-1.57,1,0,2),(.6,3.05,-1.57,1,.3,3),(2.4,3.05,-1.57,1,0,7),(-7.6,-7,-1.2,0,0,4),(-1.5,-8,-2.2,0,0,6),(5.6,-4.6,-.5,0,0,8),(8.4,-4.6,-2.4,0,.6,9),(-13,5,-1.2,0,0,10),(11,3.5,.1,0,0,11),(4.8,8.6,-1.8,0,0,1)]
    for x,y,a,s_,u_,k in P: person(b,cx+x,cy+y,g(x,y),a,('azul','madera','negro','verde')[k%4],('blanco','verde','tela','azul')[(k*3+1)%4],bool(s_),u_,k)
    b.make('refugio',(0,0,0),0,.0)
M.update(horm=mat('horm',(.50,.48,.45),.85,dirt=.55,rust=(.30,.28,.25),scale=.09,bump=.25),ventana=mat('ventana',(.1,.1,.1),emit=(1,.66,.32),es=1.7),luz=mat('luz',emit=(.9,.96,1),es=11),pantalla=mat('pantalla',emit=(.12,.6,1),es=4),tienda=mat('tienda',(.2,.2,.2),emit=(1,.86,.66),es=2.1),fuego2=mat('fuego2',emit=(1,.36,.05),es=2.6),fuego=mat('fuego',emit=(1,.16,.012),es=1.9),bombita=mat('bombita',emit=(1,.60,.24),es=9),azul=mat('azul',(.05,.13,.24),.6,.3,dirt=.55,rust=(.26,.12,.06),scale=1.1,bump=.3),rojo=mat('rojo',(.34,.05,.04),.6,.3,dirt=.55,rust=(.18,.09,.05),scale=1.1,bump=.3),verde=mat('verde',(.10,.24,.15),.7,dirt=.3,scale=.9),ambar2=mat('ambar2',(.55,.30,.04),.6,dirt=.7,scale=1.),cuero=mat('cuero',(.09,.055,.035),.6),piel=mat('piel',(.50,.30,.20),.6),pelo=mat('pelo',(.03,.02,.015),.7),cian2=mat('cian2',(.05,.4,.5),.6),hoja=mat('hoja',(.07,.20,.04),.7),tela=mat('tela',(.62,.50,.34),.9,dirt=.3),solar2=mat('solar2',(.012,.025,.075),.12,.3),inver=mat('inver',(.8,.95,.9),.1))
M['inver'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.16
