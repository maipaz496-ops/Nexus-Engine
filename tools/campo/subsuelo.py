import sys; s0=open('escena.py').read(); s0=s0.replace('if True else None','if False else None'); exec(s0); exec(open('grandes.py').read()); w_=sys.argv[1]; q=float(sys.argv[2]); SZ=(1280,720) if q>=1 else (720,405); SP=int(30*q) if q>=1 else 16
def brick(name,c1,c2,mo,sx=.24,sy=.075):
    m=mat(name,c1,.45); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; uv=n.new('ShaderNodeUVMap'); br=n.new('ShaderNodeTexBrick'); br.inputs['Color1'].default_value=(*c1,1); br.inputs['Color2'].default_value=(*c2,1); br.inputs['Mortar'].default_value=(*mo,1); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=sx; br.inputs['Row Height'].default_value=sy; br.inputs['Mortar Size'].default_value=.009; l.new(uv.outputs[0],br.inputs[0])
    g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.55; t.inputs['Detail'].default_value=9; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,.35); l.new(g.outputs['Position'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0]); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.66; l.new(t.outputs['Fac'],r.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(r.outputs[0],x.inputs[0]); l.new(br.outputs[0],x.inputs[6]); x.inputs[7].default_value=(.045,.05,.028,1); l.new(x.outputs[2],b.inputs['Base Color']); rr=n.new('ShaderNodeMapRange'); rr.inputs[3].default_value=.62; rr.inputs[4].default_value=.16; l.new(r.outputs[0],rr.inputs[0]); l.new(rr.outputs[0],b.inputs['Roughness']); bp=n.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.02; l.new(br.outputs[1],bp.inputs['Height']); b2=n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.05; l.new(t.outputs['Fac'],b2.inputs['Height']); l.new(bp.outputs[0],b2.inputs['Normal']); l.new(b2.outputs[0],b.inputs['Normal']); return m
M.update(ladri=brick('ladri',(.20,.105,.07),(.13,.075,.055),(.16,.145,.12)),piso=mat('piso',(.36,.34,.31),.4,dirt=.7,rust=(.15,.15,.12),scale=.9),agua=mat('agua',(.022,.030,.018),.05,bump=.55,dirt=.01,scale=2.2),haz=mat('haz',(0,0,0)))
m=M['haz']; n=m.node_tree.nodes; l=m.node_tree.links; e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(.75,.88,1,1); tr=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); e.inputs[1].default_value=.022; l.new(e.outputs[0],ad.inputs[0]); l.new(tr.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],next(k for k in n if k.type=='OUTPUT_MATERIAL').inputs[0])
if w_=='alcantarilla':
    # a vaulted gallery under the street: canal in the middle, walks on both sides, a side gallery that pours in, grates with daylight and rain
    R=4.3; L=90; arc=[(R*math.cos(t),1.6+R*math.sin(t)) for t in np.linspace(math.pi,0,40)]; sec=[(-R,.0)]+arc+[(R,0.)]
    def tube(sec,y0,y1,mt,swap=False,at_=(0,0,0),flip=False,cut=None):
        P=np.array(sec); u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; ys=np.arange(y0,y1+.01,1.); v=[];uv=[];f=[]
        for y in ys: v+=[((p[0],y,p[1]) if not swap else (y,p[0],p[1])) for p in P]; uv+=[(y,a) for a in u]
        k=len(P)
        for i in range(len(ys)-1):
            for j in range(k-1):
                if cut and cut(ys[i]+.5,(P[j]+P[j+1])/2): continue
                f.append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j))
        o=mesh('tubo',v,f,[mt],uv=uv,smooth=True); o.location=at_; return o
    tube(sec,-6,L,'ladri',cut=lambda y,p:p[0]>R-1.3 and 9<y<15 and p[1]<4.1)
    r2=3.; s2=[(-r2,0)]+[(r2*math.cos(t),1.1+r2*math.sin(t)) for t in np.linspace(math.pi,0,24)]+[(r2,0)]; tube(s2,2.9,30,'ladri',True,(0,12,0)); 
    b=B(); W2=1.75
    for s in(-1,1): 
        if s<0: b.box((s*(R+W2)/2,42,-.45),(R-W2,96,.9),'piso'); b.box((s*W2,42,.02),(.22,96,.16),'horm')
        else: [(b.box((s*(R+W2)/2,(a+c)/2,-.45),(R-W2,c-a,.9),'piso'),b.box((s*W2,(a+c)/2,.02),(.22,c-a,.16),'horm')) for a,c in((-6,10.6),(13.4,L))]
    b.box((0,42,-1.6),(3.4,96,.2),'negro'); b.box((0,L,3),(12,.4,9),'negro')
    b.box((16,10.3,-.3),(27,.6,.7),'piso'); b.box((16,13.7,-.3),(27,.6,.7),'piso')
    for y in range(-4,L,8):                                                            # ribs, cable trays, lamps
        P=[(1.0*(R-.12)*math.cos(t),y,1.6+(R-.12)*math.sin(t)) for t in np.linspace(math.pi,0,22)]
        if 1: [b.bar(p,q_,.16,'horm',6) for p,q_ in zip(P,P[1:])]; b.box((-R+.14,y,.8),(.34,.36,1.6),'horm'); b.box((R-.14,y,.8),(.34,.36,1.6),'horm')
        b.box((-R+.42,y+4,3.6),(.14,1.1,.14),'cian' if (y//8)%2 else 'luzf'); lamp((-R+.8,y+4,3.55),(.35,.85,1) if (y//8)%2 else (1,.78,.5),230,.25)
    for z,r_,mt in((2.6,.24,'oxido'),(3.15,.15,'chapa'),(1.95,.11,'azul')): b.bar((-R+.32,-6,z),(-R+.32,L,z),r_,mt,12); [b.bar((-R+.32,y,z),(-R+.32,y+.16,z),r_*1.4,mt,12) for y in range(-4,L,6)]
    b.bar((R-.5,-6,4.),(R-.5,8.6,4.),.3,'chapa',14); b.bar((R-.5,15.4,4.),(R-.5,L,4.),.3,'chapa',14)
    for y in(18,34,58): 
        for k in range(9): b.box((-.9+k*.225,y,5.78),(.07,1.9,.12),'negro')
        b.bar((0,y,5.7),(0,y,5.9),.01,'negro'); c=lathe('haz',[(.75,5.75),(1.5,-.3)],(0,y,0),'haz',28); lathe('haz2',[(.45,5.75),(.9,-.3)],(0,y,0),'haz',28); o=lamp((0,y,5.6),(.75,.88,1),900,.6,'SPOT'); o.data.spot_size=.6; o.data.spot_blend=.5
        r=np.random.default_rng(y); [b.bar((x,yy,z),(x,yy,z+.28),.006,'gota',4) for x,yy,z in zip(r.uniform(-.8,.8,130),y+r.uniform(-.8,.8,130),r.uniform(-.2,5.6,130))]
    for k in range(9): b.box((R-.3,29+0,.4+k*.36),(.08,.5,.05),'oxido')
    [b.bar((R-.3,28.75+e*.5,.2),(R-.3,28.75+e*.5,5.),.035,'oxido',6) for e in(0,1)]
    r=np.random.default_rng(5)
    for k in range(70): y=r.uniform(-2,60); s=1 if r.random()<.5 else -1; b.box((s*r.uniform(1.95,4.),y,.05),(r.uniform(.05,.3),r.uniform(.05,.3),r.uniform(.03,.14)),('negro','chapa','madera','oxido','blanco')[int(r.integers(5))],r.uniform(0,3))
    for k in range(26): b.box((r.uniform(-1.4,1.4),r.uniform(2,50),-.42),(r.uniform(.1,.4),r.uniform(.1,.35),.12),('madera','bolsa','azul','blanco')[int(r.integers(4))],r.uniform(0,3))
    M.update(bolsa=mat('bolsa',(.02,.02,.022),.32),luzf=mat('luzf',emit=(1,.72,.42),es=9),gota=mat('gota',(.8,.9,1),.1,emit=(.7,.85,1),es=.8),espuma=mat('espuma',(.55,.58,.52),.5,bump=.6,dirt=.4,rust=(.2,.2,.15),scale=3.)); b.make('galeria')
    mesh('canal',[(-1.7,-6,-.45),(1.7,-6,-.45),(1.7,L,-.45),(-1.7,L,-.45)],[(0,1,2,3)],['agua']); mesh('canal2',[(3.2,10.6,-.04),(30,10.6,.05),(30,13.4,.05),(3.2,13.4,-.04)],[(0,1,2,3)],['agua'])
    X_=np.linspace(0,1,10); Y_=np.linspace(10.65,13.35,34); rr=np.random.default_rng(2); v=[(3.2-1.7*u**.8*(1),y,-.03-.45*u**2+rr.normal(0,.015)) for u in X_ for y in Y_]; v=[(3.2-(1.75)*u,y,-.02-.44*u**2.2+rr.normal(0,.02)) for u in X_ for y in Y_]; mesh('caida',v,[(i*34+j,i*34+j+1,(i+1)*34+j+1,(i+1)*34+j) for i in range(9) for j in range(33)],['espuma'],smooth=True)
    b=B(); person(b,-2.7,13.5,0,1.57+.15,'negro','ambar2',False,.5,1); b.make('alguien'); lamp((-2.55,14.2,1.35),(1,.9,.75),110,.05); lamp((8,12,2.9),(.4,1,.5),420,.4); lamp((17,12,2.9),(1,.3,.7),500,.4)
    light(-5,200,.0,0.); shoot((-2.4,-1.8,2.35),(1.1,20,1.5),'alcantarilla',20,1.15,SP,SZ,haze=(75,(.22,.42,.42)),hs_=.07)
else:
    # a street of the futuristic city that climbs and drops: each block is a slope, each crossing is flat
    lev=[0,8,25,17,34,51,60,60,60,60]; prof_y=[-200]; 
    def Z(y): y=np.asarray(y,float); i=np.clip(np.floor(y/100).astype(int),0,8); u=np.clip((y-100*i-16)/68,0,1); u=u*u*(3-2*u)*.35+u*.65; a=np.array(lev)[i]; c=np.array(lev)[i+1]; return a+(c-a)*u
    HW['calle']=8.; HW['vieja']=8.; M['calle']=road('calle',1,0.0) if 0 else None; HW['autopista']=8.
    M.update(persiana=mat('persiana',(.16,.17,.19),.5,.5,dirt=.6,rust=(.22,.11,.06),scale=.8,bump=.3),puertav=mat('puertav',(.05,.16,.18),.5,dirt=.4),tienda2=mat('tienda2',emit=(.5,.75,1),es=1.4)); M['calle']=mat('calle',(.06,.06,.065),.22,dirt=.8,rust=(.085,.082,.08),scale=.22); M['vereda']=mat('vereda',(.20,.20,.215),.45,dirt=.6,rust=(.11,.11,.12),scale=.6,bump=.3); M['pint']=mat('pint',(.75,.73,.66),.4,dirt=.5,rust=(.2,.2,.2),scale=2.); M['amar']=mat('amar',(.72,.42,.05),.4,dirt=.5,rust=(.2,.15,.1),scale=2.)
    ys=np.arange(-60,800,2.); z=Z(ys); p=np.c_[np.zeros(len(ys)),ys]; ribbon(p,z,8.,'calle'); 
    for s in(-1,1): sweep(p,z,[(s*8.,-.3),(s*8.,.16),(s*17.,.2),(s*17.,-.3)],'vereda','v')
    b=B(); st=lambda x0,x1,y0,y1,mt,h_=.02: b.pr([(x0,y0,Z(y0)-.1),(x1,y0,Z(y0)-.1),(x1,y1,Z(y1)-.1),(x0,y1,Z(y1)-.1)],[(x0,y0,Z(y0)+h_),(x1,y0,Z(y0)+h_),(x1,y1,Z(y1)+h_),(x0,y1,Z(y1)+h_)],mt)
    for y in np.arange(-60,800,2.): 
        m_=y%100
        if 16<=m_<84: st(-.22,-.10,y,y+2.,'amar'); st(.10,.22,y,y+2.,'amar'); 
        if 16<=m_<84 and int(y/2)%4<2: st(-4.1,-3.98,y,y+2,'pint'); st(3.98,4.1,y,y+2,'pint')
    for i in range(0,8):
        for e in(11,86): [st(-7.4+k*1.15,-6.8+k*1.15,100*i+e,100*i+e+3.2,'pint') for k in range(13)]
        for sx in(-1,1): b.box((sx*70,100*i,lev[i]-.0),(106,16,.5),'calle'); b.box((sx*70,100*i-0,lev[i]-3),(106,33,6),'vereda')
        b.box((0,100*i,lev[i]-.23),(33,30,.44),'calle')
        for y in(100*i+17.5,100*i+82):                                              # kerb inlets with a grate
            for sx in(-1,1): zz=float(Z(y)); b.box((sx*7.55,y,zz+.02),(.8,1.6,.05),'negro'); [b.box((sx*7.55,y-.7+k*.2,zz+.06),(.8,.07,.04),'acero') for k in range(8)]
        for y in range(100*i+20,100*i+84,21):
            for sx in(-1,1): zz=float(Z(y)); b.bar((sx*8.8,y,zz),(sx*8.8,y,zz+8),.09,'acero'); b.bar((sx*8.8,y,zz+8),(sx*5.8,y,zz+8.5),.06,'acero'); b.box((sx*6.2,y,zz+8.42),(1.5,.3,.1),'luz'); lamp((sx*6.4,y,zz+8.1),(.8,.9,1) if (y//21)%2 else (1,.6,.85),900,.6) if y<420 else None
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/tmp/pk/out/ciudad2.glb'); new=[o for o in bpy.data.objects if o not in old]; ob={o.name.split('_NOLOD')[0]:o for o in new}
    src=s0[s0.index("    for m in bpy.data.materials:\n        if not m.name.startswith('fach_')"):s0.index("    def put(o,x,z,t=0)")]; night=1.1; _b=b; exec('if 1:\n'+src); b=_b
    def put(k,x,y,zz,t): q_=bpy.data.objects.new('e',ob[k].data); q_.location=(x,y,zz); q_.rotation_euler=(0,0,math.pi/2*t); C.objects.link(q_)
    R=[9,12,15,10,13,16,11,14,17,8,12,9,15,10,13,16]
    for i in range(-1,8):
        for sx in(-1,1):
            a,c=lev[max(i,0)],lev[max(i,0)+1]; hi=max(a,c); lo=min(a,c); k=R[(i*2+(sx>0)+2)%16]; put(('EN' if i<3 else 'EF')+str(k),sx*50.5,100*i+50,hi+.2,0 if sx<0 else 2)
            if hi-lo>1: b.box((sx*50.5,100*i+50,(hi+lo)/2-1),(67.6,67.6,hi-lo+2.2),'horm'); [b.box((sx*16.55,100*i+18+q_*4.7,(lo+hi)/2+float(Z(100*i+18+q_*4.7))*0-1.4),(.35,.6,hi-lo+3),'chapa') for q_ in range(15)]; b.box((sx*16.6,100*i+50,hi+.12),(.3,67.6,.12),'cian' if sx<0 else 'magenta')
            for q_ in range(14):                                                        # what fills the wall below: shop windows, shutters, garage doors
                y_=100*i+20.35+q_*4.7; h_=hi-float(Z(y_)) if i>=0 else 0; z_=float(Z(y_))+.2; t_=(q_*7+i*3+(sx>0))%6
                if h_<3.4 or i>4: continue
                b.box((sx*16.68,y_,z_+1.55),(.1,3.9,3.1),'negro'); b.box((sx*16.62,y_,z_+1.55),(.1,3.5,2.8),('tienda','persiana','ventana','puertav','persiana','tienda2')[t_]); [b.box((sx*16.58,y_+e,z_+1.55),(.1,.08,2.8),'negro') for e in(-.9,0,.9)]
                if t_ in(0,2,5): b.pr([(sx*16.6,y_-2,z_+3.05),(sx*15.2,y_-2,z_+2.75),(sx*15.2,y_+2,z_+2.75),(sx*16.6,y_+2,z_+3.05)],[(sx*16.6,y_-2,z_+3.15),(sx*15.2,y_-2,z_+2.85),(sx*15.2,y_+2,z_+2.85),(sx*16.6,y_+2,z_+3.15)],('rojo','azul','verde')[q_%3])
            put('EF'+str(R[(i*3+(sx>0)+5)%16]),sx*151,100*i+50,hi,1)
    for o in new: bpy.data.objects.remove(o)
    b.make('calle_')
    yy=np.arange(14,330,2.); nubes(np.c_[np.zeros(len(yy)),yy],Z(yy),np.array([0,60.]),6,70,21,4.2); nubes(np.c_[np.zeros(len(yy)),yy],Z(yy),np.array([0,240.]),6,80,5,4.2)
    b=B(); [person(b,x,y,float(Z(y))+.18,a,('negro','azul','negro','cuero')[k%4],('tela','rojo','cuero','blanco')[k%4],False,0,k) for x,y,a,k in((10.5,34,1.6,0),(12.4,36,1.5,1),(-11,48,-1.6,2),(11.5,63,-1.5,3),(-12.5,71,1.6,5),(10.8,88,1.6,4),(-10.6,28,1.5,7))]; b.make('gente')
    light(-1.,200,.055,0.); shoot((3.4,14.,4.2),(-.3,120,20.),'calle',24,1.05,SP,SZ,haze=(1100,(.35,.22,.45)),hs_=.13)
