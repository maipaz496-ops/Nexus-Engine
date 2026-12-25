def panel_unit(w=4.4,d=2.3,tilt=32,broken=False,name='pan'):
    b=B(); t=math.radians(tilt); c,s=math.cos(t),math.sin(t); z0=1.55; q=lambda x,y,z=0:(x,y*c-z*s,z0+y*s+z*c)
    b.pr([q(-w/2,-d/2,-.04),q(w/2,-d/2,-.04),q(w/2,d/2,-.04),q(-w/2,d/2,-.04)],[q(-w/2,-d/2,.0),q(w/2,-d/2,.0),q(w/2,d/2,.0),q(-w/2,d/2,.0)],'acero'); b.bar((0,0,-.3),(0,0,z0-.05),.09,'acero'); b.bar(q(-w/2,0,-.1),q(w/2,0,-.1),.05,'acero')
    o=b.make(name); v=[q(-w/2+.03,-d/2+.03,.012),q(w/2-.03,-d/2+.03,.012),q(w/2-.03,d/2-.03,.012),q(-w/2+.03,d/2-.03,.012)]; g=mesh(name+'g',v,[(0,1,2,3)],['panel'],uv=[(0,0),(1,0),(1,1),(0,1)]); return [o,g]
def field(x0,x1,y0,y1,yaw=0.,gapx=4.75,gapy=5.4,miss=.03,h_=nh,seed=2):
    """rows of panels that look south"""
    ps=panel_unit(); r=np.random.default_rng(seed); X,Y=np.meshgrid(np.arange(x0,x1,gapx),np.arange(y0,y1,gapy)); x,y=X.ravel(),Y.ravel(); ok=(r.random(len(x))>miss)&(tree.query(np.c_[x,y])[0]>13)&((x-x0)%95>6); x,y=x[ok],y[ok]; z=h_(x,y); n=0
    m=bpy.data.meshes.new('pts'); m.vertices.add(len(x)); m.vertices.foreach_set('co',np.c_[x,y,z].astype('f4').ravel()); o=bpy.data.objects.new('pts',m); C.objects.link(o); o.instance_type='VERTS'; o.show_instancer_for_render=False
    for p in ps: p.parent=o
    KEEP.append(((x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2)); return len(x)
def turbine(x,y,z,H_=95,R=48,a=0.,yaw=.6):
    b=B(); b.bar((0,0,-3),(0,0,H_),2.1,'blanco',14,1.1); b.bar((-3,0,H_+1.2),(5,0,H_+1.2),1.7,'blanco',10,1.2); b.bar((-4.6,0,H_+1.2),(-3,0,H_+1.2),.5,'blanco',10,1.6); b.box((4.6,0,H_+3.1),(.5,.5,.5),'cola')
    for k in range(3): t=a+k*2.0944; d=np.array([0,math.cos(t),math.sin(t)]); e=np.array([0,-math.sin(t),math.cos(t)]); c=np.array([-3.9,0,H_+1.2]); S_=lambda r,w,th:[tuple(c+d*r+e*w*f+np.array([g*th,0,0])) for f,g in((-.35,-1),(.65,-1),(.65,1),(-.35,1))]; b.pr(S_(1,1.4,.6),S_(R*.22,3.6,.3),'blanco'); b.pr(S_(R*.22,3.6,.3),S_(R,.7,.06),'blanco')
    b.make('eol',(x,y,z),yaw)
def pylon(p0,p1,n):
    P=[np.array(p0)*(1-k/n)+np.array(p1)*k/n for k in range(n+1)]; d=np.array(p1)-np.array(p0); d=d/np.linalg.norm(d); s=np.array([-d[1],d[0]]); b=B(); T=[]
    for p in P:
        z=at(p[0],p[1])[0]; q=lambda a,h_:(p[0]+s[0]*a,p[1]+s[1]*a,z+h_); b.bar(q(-2.6,-1),q(-.6,26),.22,'acero'); b.bar(q(2.6,-1),q(.6,26),.22,'acero'); [b.bar(q(-2.6+.077*2*k*2.0,k*4.),q(2.6-.077*2*k*2.0,k*4.),.09,'acero') for k in range(1,7)]; b.bar(q(0,24),q(0,34),.25,'acero'); [b.bar(q(-w,e),q(w,e),.14,'acero') for w,e in((7.5,24.5),(6.,29.))]; T.append([q(a,e) for a,e in((-7.4,24),(7.4,24),(-5.9,28.5),(5.9,28.5))])
    for A,D in zip(T,T[1:]):
        for a,e in zip(A,D): u=np.linspace(0,1,13); w=np.array(a)[None]*(1-u)[:,None]+np.array(e)[None]*u[:,None]; w[:,2]-=4*u*(1-u)*5; [b.bar(w[k],w[k+1],.035,'negro',3) for k in range(12)]
    b.make('torres')
def station(x,y,z,yaw):
    """an abandoned charging and hydrogen station: a wing of a canopy with a fallen corner, dead posts, a shop with broken panes, a leaning totem"""
    b=B(); b.box((0,0,-.35),(46,30,1.),'deck')
    def slab(x0,x1,y0,y1,z0,z1,t,mt,dz=0): 
        n=14; X=np.linspace(x0,x1,n+1); 
        for a,c in zip(X,X[1:]): f=lambda q:z0+(z1-z0)*((q-x0)/(x1-x0))**2; b.pr([(a,y0,f(a)),(c,y0,f(c)+dz*0),(c,y1,f(c)-(dz if c>x1-.1 else dz*max(0,(c-x0)/(x1-x0)-.6)*2.4)),(a,y1,f(a)-dz*max(0,(a-x0)/(x1-x0)-.6)*2.4)],[(a,y0,f(a)+t),(c,y0,f(c)+t),(c,y1,f(c)+t-(dz if c>x1-.1 else dz*max(0,(c-x0)/(x1-x0)-.6)*2.4)),(a,y1,f(a)+t-dz*max(0,(a-x0)/(x1-x0)-.6)*2.4)],mt)
    slab(-15,14,-13,1,5.4,7.0,.55,'blanco',1.9); slab(-15.05,14.05,-13.15,-13.0,5.35,6.95,.7,'oxido'); 
    for cx in(-9,2): b.pr([(cx-.45,-6.4,0),(cx+.45,-6.4,0),(cx+.45,-5.6,0),(cx-.45,-5.6,0)],[(cx-1.3,-7.6,5.7+(.35 if cx>0 else .05)),(cx+1.3,-7.6,5.7+(.35 if cx>0 else .05)),(cx+1.3,-4.4,5.7+(.35 if cx>0 else .05)),(cx-1.3,-4.4,5.7+(.35 if cx>0 else .05))],'blanco')
    b.bar((12.4,0,0),(12.9,.2,5.1),.09,'oxido'); 
    for cx,k in((-11.5,0),(-6.5,1),(-.4,0),(4.6,2)):
        b.box((cx,-6,.2),(3.2,1.3,.35),'deck'); 
        if k<2: b.pr([(cx-.42,-6.3,.35),(cx+.42,-6.3,.35),(cx+.42,-5.7,.35),(cx-.42,-5.7,.35)],[(cx-.34,-6.12,2.35),(cx+.34,-6.12,2.35),(cx+.34,-5.8,2.35),(cx-.34,-5.8,2.35)],'chapa' if k else 'blanco'); b.box((cx,-6.24,1.72),(.5,.04,.42),'negro'); b.box((cx,-6.31,.75),(.6,.03,.06),'cian' if cx<-11 else 'negro'); b.bar((cx+.42,-6,1.5),(cx+.75,-6.2,.9),.03,'negro',5); b.bar((cx+.75,-6.2,.9),(cx+.55,-6.5,.36),.03,'negro',5)
        else: b.pr([(cx-.5,-7.6,.02),(cx+.5,-7.6,.02),(cx+.5,-5.7,.1),(cx-.5,-5.7,.1)],[(cx-.45,-7.5,.55),(cx+.45,-7.5,.55),(cx+.45,-5.8,.6),(cx-.45,-5.8,.6)],'oxido')
    b.box((-3,9.5,1.9),(21,7.4,3.8),'blanco'); b.box((-3,9.4,4.05),(22.4,8.8,.5),'oxido'); b.box((-3,5.0,3.4),(21.6,.35,.55),'chapa')
    for k in range(6): cx=-11.6+k*3.25; b.box((cx,5.78,1.55),(2.9,.08,2.7),'vidrio' if k%3 else 'negro'); b.box((cx+1.62,5.72,1.55),(.16,.16,3.1),'chapa')
    for cx,w,r_ in((-8.4,1.1,.25),(-8.0,.9,-.3),(4.2,1.2,.1)): b.box((cx,5.66,1.5+r_*.5),(2.7,.06,.32),'madera',r_*.2)
    b.box((9.8,10.5,1.1),(3.2,3.2,2.2),'chapa'); [b.bar((12.6+k*2.3,11,1.2),(12.6+k*2.3,11,5.2),.95,'blanco' if k else 'oxido',16) for k in range(3)]; b.bar((11,11,5.4),(18,11,5.4),.09,'oxido')
    q=.10; b.pr([(18.2,-12.6,-.3),(19.8,-12.6,-.3),(19.8,-12.1,-.3),(18.2,-12.1,-.3)],[(18.2+q*9,-12.6,9.4),(19.8+q*9,-12.6,9.2),(19.8+q*9,-12.1,9.2),(18.2+q*9,-12.1,9.4)],'blanco'); b.pr([(18.5+q*5.6,-12.68,5.4),(19.5+q*5.6,-12.68,5.4),(19.5+q*5.6,-12.6,5.4),(18.5+q*5.6,-12.6,5.4)],[(18.5+q*8,-12.68,7.8),(19.5+q*8,-12.68,7.8),(19.5+q*8,-12.6,7.8),(18.5+q*8,-12.6,7.8)],'magenta')
    b.make('estacion',(x,y,z),yaw,.03)
def wreck(x,y,z,yaw,mt='oxido',tilt=.03):
    b=B(); O=lambda x0,x1,w:[(x0,-w),(x1,-w),(x1,w),(x0,w)]; b.pr([(*k,.32) for k in O(-2.2,2.2,.9)],[(*k,.85) for k in O(-2.15,2.05,.86)],mt); b.pr([(*k,.85) for k in O(-1.65,1.05,.8)],[(*k,1.36) for k in O(-1.1,.25,.62)],'negro'); [b.box((a,c,.3),(.62,.2,.6),'negro') for a in(-1.35,1.35) for c in(-.86,.86)]; b.box((0,0,1.36),(1.3,1.2,.04),mt); o=b.make('auto',(x,y,z),yaw,.05); o.rotation_euler[0]=tilt
def house(x,y,z,yaw):
    """an abandoned farmhouse of the near future: a timber house with a fallen porch, solar tiles half gone, a dead dish and a water tank"""
    b=B(); w,d,e=6.2,4.4,3.3; b.box((0,0,.15),(2*w+.5,2*d+.5,.7),'deck'); b.box((0,0,.5+e/2),(2*w,2*d,e),'madera'); rz=.5+e; R=rz+2.7
    for k in range(17): b.box((0,-d-.03,.6+k*.2),(2*w+.04,.05,.05),'madera'); b.box((w+.03,0,.6+k*.2),(.05,2*d+.04,.05),'madera')
    b.pr([(-w,-d,rz),(w,-d,rz),(w,d,rz),(-w,d,rz)],[(-w,-.05,R),(w,-.05,R),(w,.05,R),(-w,.05,R)],'madera')
    r=np.random.default_rng(4); n=11; sl=math.hypot(d+.7,2.7+.43)
    for side in(-1,1):
        for k in range(n):
            for m_ in range(5):
                if r.random()<(.18 if side<0 else .3)+(.35 if k>7 and m_>2 else 0): continue
                xa=-w-.4+k*(2*w+.8)/n; xb=xa+(2*w+.8)/n-.05; f=lambda t:(side*(d+.7)*(1-t),rz-.43+t*(2.7+.43)+.08); a0,a1=f(m_/5),f((m_+.96)/5); b.pr([(xa,a0[0],a0[1]),(xb,a0[0],a0[1]),(xb,a1[0],a1[1]),(xa,a1[0],a1[1])],[(xa,a0[0],a0[1]+.06),(xb,a0[0],a0[1]+.06),(xb,a1[0],a1[1]+.06),(xa,a1[0],a1[1]+.06)],'vidrio' if (k+m_)%7 else 'oxido')
    for cx in(-3.9,3.6): b.box((cx,-d-.04,2.2),(1.5,.08,1.5),'negro'); [b.box((cx+g,-d-.09,2.2),(.08,.08,1.7),'blanco') for g in(-.8,0,.8)]; [b.box((cx,-d-.09,2.2+g),(1.7,.08,.09),'blanco') for g in(-.8,.8)]
    b.box((3.6,-d-.16,2.3),(1.9,.05,.22),'madera',.0); b.box((3.5,-d-.17,1.85),(1.8,.05,.2),'madera'); b.box((-.3,-d-.04,1.65),(1.1,.08,2.2),'negro'); b.box((w+.05,.6,2.2),(.08,1.4,1.4),'negro')
    b.box((0,-d-1.5,.38),(2*w,2.8,.2),'madera'); 
    for cx,l in((-5.8,2.9),(-2.4,2.9),(2.2,2.4),(5.6,1.2)): b.bar((cx,-d-2.7,.4),(cx+(.25 if l<2.8 else 0),-d-2.8,.4+l),.09,'madera')
    b.pr([(-w-.2,-d-3.1,3.25),(2.6,-d-3.1,3.0),(2.6,-d,3.75),(-w-.2,-d,3.75)],[(-w-.2,-d-3.1,3.33),(2.6,-d-3.1,3.08),(2.6,-d,3.83),(-w-.2,-d,3.83)],'chapa'); b.pr([(2.7,-d-3.0,1.3),(w+.3,-d-3.2,.55),(w+.2,-d,3.5),(2.7,-d,3.7)],[(2.7,-d-3.0,1.38),(w+.3,-d-3.2,.63),(w+.2,-d,3.58),(2.7,-d,3.78)],'chapa')
    b.box((4.1,1.3,6.4),(.9,.9,2.),'deck'); b.bar((-4.5,.0,R),(-4.5,0,R+1.3),.05,'acero'); b.bar((-4.5,-.1,R+1.3),(-4.7,-.5,R+1.75),.12,'blanco',12,.75)
    X=-13.; [b.bar((X+a*1.9,4+c*1.9,-.4),(X+a*1.2,4+c*1.2,6.2),.12,'oxido') for a in(-1,1) for c in(-1,1)]; b.bar((X,4,6.2),(X,4,9.),1.75,'oxido',18); b.bar((X,4,9.),(X,4,10.),1.85,'chapa',18,.1); [b.bar((X+a*1.6,4-1.6*a,2.),(X-a*1.45,4+1.45*a*-1*-1,4.6),.05,'oxido') for a in(-1,1)]
    b.make('casa',(x,y,z),yaw,.012)
def fence(p,h_=nh):
    b=B(); r=np.random.default_rng(3); p=fine(np.array(p,float),3.2); Q=[]
    for x,y in p: z=float(h_(x,y)); l=r.normal(0,.09,2); Q.append((x+l[0],y+l[1],z+1.25)); b.bar((x,y,z-.3),(x+l[0],y+l[1],z+1.35),.06,'madera',5)
    for a,c in zip(Q,Q[1:]):
        for e in(0,-.4,-.75):
            if r.random()>.12: b.bar((a[0],a[1],a[2]+e),(c[0],c[1],c[2]+e),.012,'negro',3)
    b.make('cerco')
def drytree(x,y,z,s=1.,seed=1):
    r=np.random.default_rng(seed); b=B()
    def go(p,d,l,w,k):
        q=p+d*l; b.bar(p,q,w,'tronco',6,w*.68)
        if k==0: return
        for _ in range(3 if k>2 else 2): e=d+r.normal(0,.52,3)+np.array([0,0,.12]); e/=np.linalg.norm(e); go(q,e,l*r.uniform(.62,.86),w*.62,k-1)
    go(np.array([0,0,-.3]),np.array([.06,.04,1.]),2.2*s,.26*s,6); b.make('seco',(x,y,z))
def bushes(area,n=26000,near=None,seed=5):
    for k,(m_,sz,sm) in enumerate((('mata',(.8,2.4),.75),('mata2',(.5,1.5),.6),('mata',(1.2,3.4),.8))): o=blob(f'b{k}',m_,3,.55,.75,k+2,.14); scatter(o,n if k<2 else n//4,area,sm,0,sz,8,seed+k,lambda x,y:.15+.85*np.clip(vn(x/45,y/45,77)*2.2-.6,0,1))
    o=blob('r0','roca',3,.5,.8,9); scatter(o,n//5,area,1.6,.12,(.4,3.2),9,seed+7); o=blob('r1','roca',2,.6,.7,12); scatter(o,n//3,area,1.2,.0,(.15,.7),7,seed+8)
def grass(area,n=60000,seed=20): 
    for k in range(2): scatter(tuft(f'p{k}',k+1,30),n//2,area,.7,0,(.35,.85),5.6,seed+k,lambda x,y:.1+.9*np.clip(vn(x/16,y/16,78)*2.4-.6,0,1))
