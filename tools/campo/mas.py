def blobsmoke(x,y,z,r,n,lean,seed,dark=True):
    if 'humo' not in M:
        old=M.pop('vapor',None); steam(0,0,-500,1,1); m=M.pop('vapor'); m.name='humo'; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.085,.075,.07,1); [setattr(q.inputs[4],'default_value',.30) for q in m.node_tree.nodes if q.type=='MAP_RANGE']; M['humo']=m
        if old: M['vapor']=old
    R=np.random.default_rng(seed); n=46
    for k in range(n): a=k/n; o=blob(f'h{k}','humo',4,.5,1.,k+seed*50,0); s=r*(1.5+a*7.5)*R.uniform(.75,1.2); o.scale=(s*1.2,s,s*.85); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.location=(x+lean[0]*18*a**1.25+R.normal(0,r*(.15+1.1*a)),y+lean[1]*18*a+R.normal(0,r*(.15+1.*a)),z+r*.2+r*11*a**.75+R.normal(0,r*(.1+.8*a))); o.rotation_euler=tuple(R.uniform(0,6,3))
def _viejo(x,y,z,r,n,lean,seed,dark=False):
    if dark and 'humo' not in M:
        old=M.pop('vapor',None); steam(0,0,-500,1,1); m=M.pop('vapor'); m.name='humo'; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.10,.09,.085,1); M['humo']=m
        if old: M['vapor']=old
    if dark: k_=M.get('vapor'); M['vapor']=M['humo']; steam(x,y,z,r,n,lean,seed); M['vapor']=k_ if k_ else M['humo']
    else: steam(x,y,z,r,n,lean,seed)
def dish(x,y,z,R=22,az=.6,el=50):
    """a giant antenna on its alidade"""
    b=B(); b.bar((0,0,0),(0,0,3),R*.42,'horm',24); 
    for s in(-1,1): 
        for a in(-1,1): b.bar((a*R*.32,s*R*.34,3),(0,s*R*.30,R*.82),.6,'limpio',8)
        b.bar((-R*.3,s*R*.33,R*.3),(R*.3,s*R*.33,R*.3),.4,'limpio',8)
    b.bar((0,-R*.34,R*.82),(0,R*.34,R*.82),1.2,'chapa',14); b.box((-R*.05,0,R*.45),(R*.4,R*.4,R*.3),'chapa'); b.make('base',(x,y,z),az)
    prof=[(r_,r_*r_/(4*R*.42)) for r_ in np.linspace(.5,R,14)]; T=Matrix.Translation((x,y,z+R*.82))@Matrix.Rotation(az,4,'Z')@Matrix.Rotation(math.radians(90-el),4,'Y')@Matrix.Translation((0,0,2.2))
    o=lathe('plato',prof+[(R,prof[-1][1]+.35)]+[(a,c-.5) for a,c in prof[::-1]],(0,0,0),'limpio',72); o.matrix_world=T
    b=B(); f=R*.95
    for k in range(4): a=k*math.pi/2+.785; b.bar((R*.8*math.cos(a),R*.8*math.sin(a),R*.38),(0,0,f),.16,'limpio',6)
    b.bar((0,0,f-1),(0,0,f+1.4),1.3,'chapa',14); b.box((0,0,f+1.8),(.5,.5,.5),'cola')
    for k in range(24): a=k*math.pi/12; P=[(q_*math.cos(a),q_*math.sin(a),h_-.6-1.3*(1-q_/R)) for q_,h_ in prof[2::3]]; [b.bar(p,q,.12,'chapa',5) for p,q in zip(P,P[1:])]
    o=b.make('armazon'); o.matrix_world=T; q=mesh('aro',[(R*math.cos(a)*e,R*math.sin(a)*e,prof[-1][1]+.2) for a in np.linspace(0,2*math.pi,96,endpoint=False) for e in(1.,1.012)],[(2*k,2*k+1,(2*k+3)%192,(2*k+2)%192) for k in range(96)],['cian']); q.matrix_world=T
def substation(x,y,z,yaw,nx=5):
    """transformers with fins and insulators, gantries, bus bars"""
    b=B(); W_=nx*13+6; b.box((0,4,-.3),(W_,46,.8),'grava')
    def iso(p,h_,r_=.17):
        b.bar(p,(p[0],p[1],p[2]+h_),r_*.5,'oxido',8)
        for e in np.arange(.12,h_,.24): b.bar((p[0],p[1],p[2]+e),(p[0],p[1],p[2]+e+.09),r_*1.7,'ceram',12,r_*.9)
    for k in range(nx):
        cx=-W_/2+9+k*13; b.box((cx,-9,.35),(8,5.4,.7),'horm'); b.box((cx,-9,2.5),(5,2.9,3.6),'gris'); b.box((cx,-9,4.4),(5.4,3.2,.25),'gris')
        for s in(-1,1):
            for f in range(15): b.box((cx-2.3+f*.33,-9+s*1.95,2.4),(.07,.9,3.),'gris')
            b.bar((cx-2.4,-9+s*1.95,3.9),(cx+2.4,-9+s*1.95,3.9),.12,'gris')
        b.bar((cx-2.1,-9.6,5.9),(cx+1.6,-9.6,5.9),.62,'gris',16); b.bar((cx-1.6,-9.6,4.4),(cx-1.6,-9.6,5.6),.12,'gris'); [iso((cx+a,-8.5,4.5),2.3,.2) for a in(-1.5,0,1.5)]; [b.bar((cx+a,-8.5,6.8),(cx+a,3,9.),.04,'negro',4) for a in(-1.5,0,1.5)]
        b.box((cx+2.9,-10.6,1.5),(.7,.5,1.6),'blanco'); b.box((cx+2.9,-10.87,1.9),(.5,.03,.3),'pantalla')
        if k<nx-0: b.box((cx+6.5,-9,2.6),(.35,7.5,5.2),'horm')
    for yy,h_ in((3,11),(21,15)):
        for k in range(nx+1):
            cx=-W_/2+2.5+k*13
            for a,c in((-.6,-.6),(.6,-.6),(.6,.6),(-.6,.6)): b.bar((cx+a,yy+c,0),(cx+a*.6,yy+c*.6,h_),.08,'chapa',5)
            for e in np.arange(0,h_-1.,1.4): b.bar((cx-.55,yy-.55,e),(cx+.55,yy-.55,e+1.4),.045,'chapa',4); b.bar((cx+.55,yy+.55,e),(cx-.55,yy+.55,e+1.4),.045,'chapa',4)
            b.bar((cx,yy,h_),(cx,yy,h_+4),.06,'chapa',5,.01)
        for d,e in((-.45,h_),(.45,h_),(0,h_-.9)): b.bar((-W_/2+2,yy+d,e),(W_/2-2,yy+d,e),.08,'chapa',5)
        for k in range(nx*3): cx=-W_/2+7.5+k*4.33; b.bar((cx,yy,h_-.9),(cx,yy,h_-2.9),.05,'ceram',6); [b.bar((cx,yy,h_-1.1-q*.22),(cx,yy,h_-1.18-q*.22),.2,'ceram',10) for q in range(8)]
    for k in range(nx*3): cx=-W_/2+7.5+k*4.33; b.bar((cx,3,8.1),(cx,21,12.1),.04,'negro',4); iso((cx,12,1.8),2.1,.15); b.box((cx,12,.9),(.3,.3,1.8),'chapa')
    for e in(-.0,): b.bar((-W_/2+4,12,4.1),(W_/2-4,12,4.1),.09,'cobre',8)
    for sx in(-1,1): b.bar((sx*W_/2,-19,1.1),(sx*W_/2,27,1.1),.03,'chapa',4)
    for k in range(int(W_/3)+1): xx=-W_/2+k*3; b.bar((xx,-19,0),(xx,-19,2.4),.05,'chapa',5)
    [b.bar((-W_/2,-19,e),(W_/2,-19,e),.018,'chapa',3) for e in(.4,.8,1.2,1.6,2.,2.35)]
    for k in(0,.5,1): cx=-W_/2+k*W_; b.bar((cx,-17,0),(cx,-17,9),.1,'acero'); b.box((cx,-16.4,9),(.5,1.2,.18),'luz')
    b.make('subestacion',(x,y,z),yaw)
def tanks(x,y,z,yaw):
    old=set(bpy.data.objects); b=B(); b.box((0,0,-.3),(96,56,.8),'deck')
    for k in range(3): cx=-32+k*30; lathe('esf',[(10.5*math.cos(t),14+10.5*math.sin(t)) for t in np.linspace(-1.56,1.56,26)],(cx,10,0),'limpio',56); ring((cx,10,14),10.6,('cian','magenta','cian')[k],.16,64); [b.bar((cx+9.9*math.cos(a),10+9.9*math.sin(a),0),(cx+9.9*math.cos(a),10+9.9*math.sin(a),13),.45,'limpio',10) for a in np.arange(0,6.2,.628)]; [b.bar((cx+9.9*math.cos(a),10+9.9*math.sin(a),1),(cx+9.9*math.cos(a+.628),10+9.9*math.sin(a+.628),10),.09,'chapa',5) for a in np.arange(0,6.2,.628)]; b.bar((cx,10,24),(cx,10,26.5),.7,'oxido',10); [b.box((cx+math.cos(q*.35+3.2)*11.3,10+math.sin(q*.35+3.2)*11.3,1+q*1.1),(1.5,1.5,.12),'chapa',q*.35) for q in range(20)]
    for k in range(7): cx=-40+k*13; b.bar((cx,-22,3.4),(cx,-9,3.4),2.4,'limpio',22); b.bar((cx,-23.4,3.4),(cx,-22,3.4),1.2,'limpio',22,2.4); b.bar((cx,-9,3.4),(cx,-7.6,3.4),2.4,'limpio',22,1.2); [b.box((cx,e,.7),(3.6,.6,1.8),'horm') for e in(-19,-12)]; b.bar((cx,-15,5.8),(cx,-15,7.4),.3,'oxido'); b.bar((cx,-22.02,3.4),(cx,-21.7,3.4),2.45,'rojo',22)
    [b.bar((-46,-15+e*.8,7.4+e*.1),(46,-15+e*.8,7.4+e*.1),.2,('ambar2','chapa','oxido')[e],8) for e in range(3)]; b.make('tanques')
    e=bpy.data.objects.new('raiz',None); C.objects.link(e); [setattr(o,'parent',e) for o in list(bpy.data.objects) if o not in old and o!=e and o.parent is None]; e.location=(x,y,z); e.rotation_euler[2]=yaw
def junk(cx,cy,R,Hm,n,seed,H_):
    """a hill of rubbish: a mound under thousands of crushed things"""
    r=np.random.default_rng(seed); prof=lambda d,a:Hm*max(0,1-(d/R)**1.35)*(1+.22*math.sin(a*3+seed)+.12*math.sin(a*7+seed*2)); k=72; V_=[]
    for i in range(20):
        for j in range(k): a=j*2*math.pi/k; d=R*i/19*1.03; V_.append((cx+d*math.cos(a),cy+d*math.sin(a),float(H_(cx+d*math.cos(a),cy+d*math.sin(a)))-.5+prof(d,a)+r.normal(0,.3)))
    mesh('monticulo',V_,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(19) for j in range(k)],['basura'],smooth=False); b=B(); mts=['oxido','chapa','negro','blanco','azul','rojo','verde','madera','tela','ambar2','acero','bolsa','bolsa','bolsa']
    for _ in range(n):
        a=r.uniform(0,6.283); d=R*math.sqrt(r.random())*1.06; x,y=cx+d*math.cos(a),cy+d*math.sin(a); z=float(H_(x,y))+prof(d,a)+r.uniform(-.2,.35); m_=mts[int(r.integers(len(mts)))]; s=r.lognormal(-.5,.55); ax_=Matrix.Rotation(r.uniform(0,6),3,'Z')@Matrix.Rotation(r.normal(0,.6),3,'X'); u=r.random()
        if m_=='bolsa': b.bar((x,y,z-.2),(x+r.normal(0,.12),y+r.normal(0,.12),z+.55*s+.2),.42*s+.15,'bolsa',7,.12)
        elif u<.3: q=ax_@Vector((1.6*s,0,.15)); b.bar((x-q[0]/2,y-q[1]/2,z-q[2]/2),(x+q[0]/2,y+q[1]/2,z+q[2]/2),.07+.1*s,m_,7)
        else:
            D=(r.uniform(.4,1.7)*s,r.uniform(.3,1.1)*s,r.uniform(.08,.8)*s); P=[tuple(np.array((x,y,z))+np.array(ax_@Vector((e*D[0]/2,f*D[1]/2,g*D[2]/2)))) for g in(-1,1) for e,f in((-1,-1),(1,-1),(1,1),(-1,1))]; b.pr(P[:4],P[4:],m_)
    b.make('basura')
def dump(cx,cy,H_):
    """the recycling works: hills of rubbish, a sorting hall with conveyor belts, a crane with a claw, cubes of pressed metal, furnaces and black smoke"""
    g=lambda x,y:float(H_(cx+x,cy+y)); r=np.random.default_rng(9)
    for x,y,R,Hm,n,sd in((-46,6,27,14,2600,1),(-8,34,30,17,1700,2),(-30,-26,11,4.2,1100,3),(17,-20,9,3.2,900,4),(62,26,26,15,1400,5)): junk(cx+x,cy+y,R,Hm,n,sd,H_)
    junk(cx+2,cy-6,58,.25,2300,11,H_)
    b=B(); z=g(24,14); b.box((cx+26,cy+16,z+7),(40,20,14),'chapa'); b.box((cx+26,cy+16,z+14.3),(42,22,.8),'oxido'); [b.box((cx+7+k*2.,cy+5.9,z+7),(.3,.25,14),'oxido' if k%3 else 'chapa') for k in range(20)]; b.box((cx+20,cy+5.9,z+3.2),(9,.3,6.4),'negro'); b.box((cx+20,cy+5.85,z+3.),(7.6,.1,5.4),'horno'); [b.box((cx+12+k*6,cy+5.8,z+10.5),(3.6,.2,1.6),'ventana') for k in range(5)]
    for x,H2 in((34,38),(40,46),(46,33)): 
        for e in range(6): b.bar((cx+x,cy+22,z+H2*e/6),(cx+x,cy+22,z+H2*(e+1)/6),1.9-e*.12,('oxido','chapa')[e%2],16,1.9-(e+1)*.12)
        b.bar((cx+x,cy+22,z+H2),(cx+x,cy+22,z+H2+.3),1.45,'horno',16)
    def belt(p,q): 
        p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); n=np.array([-d[1],d[0],0]); n/=np.linalg.norm(n); up=np.cross(d,n); f=lambda a,e,h_:tuple(p*(1-a)+q*a+n*e+up*h_)
        b.pr([f(0,-1,0),f(1,-1,0),f(1,1,0),f(0,1,0)],[f(0,-1,.18),f(1,-1,.18),f(1,1,.18),f(0,1,.18)],'negro'); [b.pr([f(0,s,-.6),f(1,s,-.6),f(1,s+.14,-.6),f(0,s+.14,-.6)],[f(0,s,.5),f(1,s,.5),f(1,s+.14,.5),f(0,s+.14,.5)],'ambar2') for s in(-1.15,1.)]
        for k in range(26): a=(k+r.random())/26; s=r.uniform(.3,.8); w=f(a,r.uniform(-.6,.6),.2+s/2); b.box(w,(s*1.3,s,s),('oxido','chapa','azul','rojo','blanco')[int(r.integers(5))],r.uniform(0,3))
        for k in range(1,5): w=f(k/5,0,-.6); [b.bar((w[0]+n[0]*s,w[1]+n[1]*s,z-1),(w[0]+n[0]*s,w[1]+n[1]*s,w[2]),.14,'ambar2',6) for s in(-1,1)]
    belt((cx-22,cy+3,z+2),(cx+7,cy+13,z+11.4)); belt((cx+34,cy+4.6,z+7.),(cx+38,cy-19,z+5.2)); 
    for i in range(6):                                                                 # pressed cubes
        for j in range(3):
            for k in range(3-(i>3)-(j>1)): b.box((cx+31+i*1.9+r.normal(0,.05),cy-22+j*1.9,g(35,-20)+.9+k*1.8),(1.75,1.75,1.7),('oxido','chapa','azul','rojo','acero')[int(r.integers(5))],r.normal(0,.05))
    zz=g(-13,2); X,Y=cx-13,cy-4; [b.box((X+s*1.6,Y,zz+.55),(.8,5,1.1),'negro') for s in(-1,1)]; b.box((X,Y,zz+1.9),(3.4,4.6,1.6),'ambar2'); b.box((X+.9,Y-1.2,zz+3.5),(1.3,1.7,1.7),'vidrio'); b.box((X+.9,Y-1.2,zz+4.42),(1.5,1.9,.15),'ambar2'); b.bar((X-.5,Y,zz+2.4),(X-6,Y+2.4,zz+11.5),.38,'ambar2',4); b.bar((X-6,Y+2.4,zz+11.5),(X-13,Y+4.4,zz+8.4),.3,'ambar2',4); b.bar((X-13,Y+4.4,zz+8.4),(X-13,Y+4.4,zz+6.4),.1,'negro')
    for a in np.arange(0,6.2,1.257): b.bar((X-13,Y+4.4,zz+6.4),(X-13+1.5*math.cos(a),Y+4.4+1.5*math.sin(a),zz+5.4),.13,'negro',5); b.bar((X-13+1.5*math.cos(a),Y+4.4+1.5*math.sin(a),zz+5.4),(X-13+.4*math.cos(a),Y+4.4+.4*math.sin(a),zz+3.9),.12,'negro',5,.02)
    for x,y in((-24,-8),(4,-8),(45,-10)): zz=g(x,y); b.bar((cx+x,cy+y,zz),(cx+x,cy+y,zz+11),.14,'acero'); b.box((cx+x,cy+y,zz+11),(1.8,.5,.4),'luz'); lamp((cx+x,cy+y,zz+10.4),(1,.72,.42),2600,.5)
    b.box((cx-4,cy-2.,g(-4,-2)+.02),(.01,.01,.01),'negro'); lamp((cx+20,cy+2,z+3.4),(1,.36,.08),4200,1.5)
    for x,y,a,k in((-6,-13,.4,1),(-2,-15,2.6,0),(8,-11,-1.8,5),(-20,-12,1.8,2),(26,-13,.6,4)): person(b,cx+x,cy+y,g(x,y),a,('negro','azul')[k%2],('ambar2','cuero')[k%2],False,0,k)
    b.make('reciclado')
    for x,H2,s_ in((34,38,3),(40,46,8),(46,33,13)): blobsmoke(cx+x,cy+22,z+H2,3.6,17,(3.6,1.2),s_,True)
    blobsmoke(cx-52,cy+8,g(-52,8)+13,2.8,15,(2.4,.8),21,True); blobsmoke(cx-4,cy+38,g(-4,38)+16,2.6,14,(2.2,.8),33,True); zz=g(-52,8)+12.6; lamp((cx-52,cy+4,zz+2),(1,.35,.08),900,.6)
M.update(limpio=mat('limpio',(.70,.71,.70),.4,dirt=.22,rust=(.42,.36,.30),scale=.12),grava=mat('grava',(.34,.32,.30),.95,dirt=.6,rust=(.20,.19,.18),scale=3.,bump=.5),gris=mat('gris',(.30,.34,.35),.55,.3,dirt=.4,rust=(.20,.18,.15),scale=1.),ceram=mat('ceram',(.20,.07,.04),.25),cobre=mat('cobre',(.55,.25,.12),.3,.9),basura=mat('basura',(.13,.105,.08),.95,dirt=.8,rust=(.22,.19,.16),scale=1.6,bump=1.),bolsa=mat('bolsa',(.02,.02,.022),.32),horno=mat('horno',emit=(1,.20,.02),es=3.))
