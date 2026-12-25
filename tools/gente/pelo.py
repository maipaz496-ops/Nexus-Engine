from partes import *
_h=part('cabeza'); C=np.array([0,1.605,-.005]); _s=(_h.p[:,1]>1.50)&(np.abs(_h.p[:,0])<.0905); _d=_h.p[_s]-C; _r=np.linalg.norm(_d,axis=1); _t=cKDTree(_d/_r[:,None])
def R(d):
    d=d/np.linalg.norm(d,axis=-1,keepdims=True); q,i=_t.query(d.reshape(-1,3),10); w=1/np.maximum(q,.03)**2; return ((_r[i]*w).sum(1)/w.sum(1)).reshape(d.shape[:-1])
A=np.array([0,.985,-.17]); A/=np.linalg.norm(A); F=np.array([0,0,1.])-A*A[2]; F/=np.linalg.norm(F); Rg=np.cross(A,F)
def pt(al,th,o=0.):
    al,th,o=np.broadcast_arrays(np.asarray(al,float),th,o); d=np.cos(al)[...,None]*A+np.sin(al)[...,None]*(np.cos(th)[...,None]*F+np.sin(th)[...,None]*Rg); return C+d*(R(d)+o)[...,None]
def lock(P,w,h,u0,uw=.07,prof=None,out=None,cols=4):
    """one tuft: a strip with a raised middle that ends in a point"""
    P=np.asarray(P,float); K=len(P); s=np.linspace(0,1,K); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); O=(P-C) if out is None else out; N=O-(O*T).sum(1,keepdims=True)*T; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); B=np.cross(T,N); pr=(1-.92*np.clip((s-.45)/.55,0,1)**1.6)*np.clip(.55+s*2.2,0,1) if prof is None else prof(s); a=np.linspace(-1,1,cols); X=P[:,None]+B[:,None]*(a[None,:,None]*(w*.5*pr)[:,None,None])+N[:,None]*(((1-a**2)[None]*h*np.clip(pr,.15,1)[:,None])[...,None]); uv=np.stack([np.broadcast_to(u0+uw*(a*.5+.5),(K,cols)),np.broadcast_to((.04+.92*s)[:,None],(K,cols))],-1); g=grid(X,uv)
    if (g.n*np.repeat(N,cols,0)).sum(1).mean()<0: g=grid(X,uv,flip=True)
    return g
def edge(th,front=60,side=84,back=122): c=np.cos(th); s=np.abs(np.sin(th)); return np.radians(np.where(c>0,front*c*c+side*s*s,back*c*c+side*s*s))
def fin(L,drop=None):
    m=tri_ok(join(L)); m.W[:]=0; k=sm(1.46,1.36,m.p[:,1])*.75; m.W[:,JI['Head']]=1-k; m.W[:,JI['Spine2']]=k; return to(m,'pelo')
def corto(seed=1,largo=1.,alto=.016,lado=.35,punta=.012,front=71):
    r=np.random.default_rng(seed); L=[]
    for a0,n,ln in ((4,7,46),(22,12,44),(44,17,36),(64,20,30),(84,16,26),(102,10,24)):
        for k in range(n):
            th=2*np.pi*(k+r.random()*.5)/n; e=np.degrees(edge(np.array(th),front)); 
            if a0>e-6: continue
            a1=min(a0+ln*largo*r.uniform(.85,1.15),e+(6 if np.cos(th)>.3 else 3)); al=np.radians(np.linspace(a0,a1,5)); s=np.linspace(0,1,5); vol=alto*(1-.75*(a1/max(e,1))**2)+.003; P=pt(al,th+lado*s*(.4+np.cos(th)*.6),vol*np.sin(np.pi*np.clip(s*.8+.12,0,1))+punta*s**3*(a0<60)); L.append(lock(P,.034*r.uniform(.85,1.2),.007,r.uniform(.05,.85)))
    return fin(L)
def caida(seed=2,n=22,fondo=lambda c:1.47,flequillo=True,curva=.0,alto=.014,flare=.0,raya=0.):
    """hair that falls from the crown: bob, long"""
    r=np.random.default_rng(seed); L=[]
    for capa in range(2):
        for k in range(n):
            th=2*np.pi*(k+.5*capa)/n+r.uniform(-.05,.05); c=np.cos(th); front=c>.52; e=edge(np.array(th),64 if flequillo else 40,92,100); 
            if front and not flequillo: th=th+np.sign(np.sin(th)+1e-6)*.5; c=np.cos(th); e=edge(np.array(th),60,92,100)
            am=e if not front else np.radians(r.uniform(82,89)); na=6 if not front else 8; al=np.linspace(np.radians(3+capa*9),am,na); s=np.linspace(0,1,na); P=pt(al,th+curva*s*np.sign(np.sin(th)),alto*(1+.35*(1-capa))*np.sin(np.pi*np.clip(.12+.62*s,0,1))+.004*capa+.003)
            if not front:
                y1=fondo(c)+r.uniform(-.018,.018); q=P[-1]; m_=6; y=np.linspace(q[1],y1,m_+1)[1:]; o=np.array([q[0],0,q[2]]); o=o/np.linalg.norm(o); f=np.linspace(0,1,m_+1)[1:]; ex=(flare*np.sin(f*2.2)+.004*np.sin(f*5+th*3)); X=q[None]*[1,0,1]+o*ex[:,None]; X[:,1]=y; neck=sm(1.47,1.41,y); rad=np.hypot(X[:,0],X[:,2]); 
                if y1<1.38: X[:,0]+=np.sign(q[0])*.02*neck*(np.abs(q[0])>.03); X[:,2]+=(-.035 if c<.1 else .035)*neck
                P=np.concatenate([P,X])
            L.append(lock(P,.046*r.uniform(.8,1.2),.009,r.uniform(.03,.85),out=(P-np.array([0,1,0])*np.minimum(P[:,1:2],9)-[0,0,0])*[1,0,1]+np.array([0,1,0])*np.maximum(0,P[:,1:2]-1.60)*2.2,prof=lambda s:(1-.8*np.clip((s-.7)/.3,0,1)**2)*np.clip(.5+s*3,0,1)))
    return fin(L)
def cola(seed=3,atras=(1.655,-.125),largo=.30,rodete=False,flequillo=2):
    r=np.random.default_rng(seed); L=[]; T=np.array([0,*atras]); dT=(T-C)/np.linalg.norm(T-C)
    for k in range(30):
        th=2*np.pi*k/30; e=edge(np.array(th),74,82,118); p0=pt(e,np.array(th)); d0=(p0-C)/np.linalg.norm(p0-C); w=math.acos(np.clip(d0@dT,-1,1)); s=np.linspace(0,1,7); D=(np.sin((1-s)*w)[:,None]*d0+np.sin(s*w)[:,None]*dT)/math.sin(w); P=C+D*(R(D)+.003+.009*np.sin(np.pi*s))[:,None]; L.append(lock(P,.030,.006,r.uniform(.03,.85),prof=lambda s:1-.62*s))
    if rodete:
        for k in range(14):
            a=2*np.pi*k/14; s=np.linspace(0,1,6); cx=T+dT*.024; u=np.cross(dT,[1,0,0]); u/=np.linalg.norm(u); v=np.cross(dT,u); g=a+s*2.2; rr=.040*np.sin(np.pi*(.15+.7*s)); P=cx+dT*(.030*np.cos(np.pi*(.1+.8*s)))[:,None]+u*(np.cos(g)*rr)[:,None]+v*(np.sin(g)*rr)[:,None]; L.append(lock(P,.026,.006,r.uniform(.03,.85),out=P-cx))
    else:
        for k in range(9):
            a=2*np.pi*k/9; s=np.linspace(0,1,8); o=np.stack([np.cos(a)*.018*np.ones(8),0*s,np.sin(a)*.018*np.ones(8)],1)*(1+1.1*np.sin(np.pi*s*.8))[:,None]; X=T+dT*.012+np.stack([.012*np.sin(s*4+a),.03*np.sin(s*2.4)-largo*s**1.25*r.uniform(.88,1.05),-.055*np.sin(np.pi*np.clip(s*.9,0,1))],1)+o; L.append(lock(X,.034,.008,r.uniform(.03,.85),out=o+[0,0,-.004]))
    for k in range(flequillo*3):                                                          # loose strands by the face
        sg=1 if k%2 else -1; th=sg*r.uniform(.75,1.15); al=np.radians(np.linspace(34,72,5)); P=pt(al,th+sg*.35*np.linspace(0,1,5),.012); q=P[-1]; y=np.linspace(q[1],1.515-r.uniform(0,.03),5)[1:]; X=np.stack([np.full(4,q[0]+sg*.006),y,np.full(4,q[2]+.004)],1); L.append(lock(np.concatenate([P,X]),.020,.004,r.uniform(.03,.85)))
    m=fin(L); m.W[:]=0; m.W[:,JI['Head']]=1; return m
def rulos(seed=4,alto=.040,front=70,back=112):
    """a dense crown of curls"""
    r=np.random.default_rng(seed); L=[]; n=150; g=np.pi*(3-5**.5)
    for k in range(n):
        al=math.acos(1-1.42*(k+.5)/n); th=k*g; e=edge(np.array(th%(2*np.pi)),front,82,back)
        if al>e: continue
        q=pt(np.array(al),np.array(th),alto*(1-.55*(al/e)**3)*r.uniform(.75,1.1)); o=(q-C)/np.linalg.norm(q-C); u=np.cross(o,r.normal(size=3)); u/=np.linalg.norm(u); v=np.cross(o,u); s=np.linspace(0,1,6); a=s*5.0+r.uniform(0,6); rr=.0135*r.uniform(.8,1.3); P=q+u*(np.cos(a)*rr)[:,None]+v*(np.sin(a)*rr)[:,None]+o*((s-.7)*.022)[:,None]; L.append(lock(P,.019,.007,r.uniform(.03,.85),out=np.repeat(o[None],6,0)+(P-q)*30,prof=lambda s:1-.35*s,cols=3))
    return fin(L)
def dome(o,a1,uv,field,n=25,rows=8,f=None):
    th=np.linspace(0,2*np.pi,n); al=np.radians(np.linspace(1,a1,rows)); P=np.array([pt(np.full(n,a),th,o if f is None else f(a,th)) for a in al]); g=grid(P,np.stack(np.meshgrid(np.linspace(uv[0],uv[1],n),np.linspace(uv[2],uv[3],rows)),-1)); g=g if (g.n*(g.p-C)).sum(1).mean()>0 else grid(P,g.uv,flip=True); return to(rig(g,'Head'),field)
def gorra(field='delantal'):
    L=[dome(.016,76,(.05,.95,.72,.98),field)]; a=np.linspace(-.95,.95,11); b=pt(np.full(11,np.radians(74)),a,.014); s=np.array([0,.35,.7,1.])[:,None,None]; X=b[None]+s*np.stack([np.sin(a)*.02,-.030*np.cos(a)*1.2,.085*np.cos(a*1.35)],1)[None]; X=np.concatenate([X,X[::-1]-[0,.004,0]]); g=grid(X,np.stack(np.meshgrid(np.linspace(.1,.9,11),np.linspace(.72,.85,8)),-1)); g=g if g.n[5+11,1]>0 else grid(X,g.uv,flip=True); L.append(to(rig(g,'Head'),field)); return L
def vincha(field='abrigo',a=(64,72),o=.017):
    th=np.linspace(0,2*np.pi,33); k=lambda d,t:np.radians(d+(24*(1-np.cos(t))/2)); P=np.array([pt(k(a[0]-2,th),th,o-.008),pt(k(a[0],th),th,o),pt(k(a[1],th),th,o),pt(k(a[1]+3,th),th,o-.010)]); g=grid(P,np.stack(np.meshgrid(np.linspace(.02,.98,33),[.02,.04,.08,.1]),-1)); g=g if (g.n*(g.p-C)).sum(1).mean()>0 else grid(P,g.uv,flip=True); return [to(rig(g,'Head'),field)]
def auris(field='delantal'):
    L=[]; a=np.linspace(-1.42,1.42,17); 
    for dz,o in (((-.012,.012),.030),): 
        P=np.array([np.stack([np.sin(a)*(.119+q),1.602+np.cos(a)*(.146+q),np.full(17,z-.008)],1) for z,q in ((-.013,.0),(-.013,.009),(.013,.009),(.013,.0),(-.013,.0))]); g=grid(P,np.stack(np.meshgrid(np.linspace(.05,.95,17),np.linspace(.70,.76,5)),-1)); g=g if (g.n*(g.p-C))[17:34].sum()>0 else grid(P,g.uv,flip=True); L.append(to(rig(g,'Head'),field))
    for sg in (1,-1):
        t=np.linspace(0,2*np.pi,15); P=np.array([np.stack([np.full(15,sg*x),1.588+np.cos(t)*r,np.sin(t)*r-.006],1) for x,r in ((.106,.034),(.112,.046),(.128,.046),(.135,.038),(.132,.026),(.134,.001))]); g=grid(P,np.stack(np.meshgrid(np.linspace(.05,.95,15),np.linspace(.78,.97,6)),-1)); g=g if g.n[:,0].mean()*sg>0 else grid(P,g.uv,flip=True); L.append(to(rig(g,'Head'),field))
    return L
def anteojos(field='delantal',oscuro=False):
    L=[]
    for sg in (1,-1):
        t=np.linspace(0,2*np.pi,17); c0=np.array([sg*.036,1.578,.1045]); ex=lambda r:np.stack([np.cos(t)*r*1.12,np.sin(t)*r*.95,-np.abs(np.cos(t)*r)*.10*np.where(np.cos(t)*sg>0,1,0)],1); P=np.array([c0+ex(.0215)+[0,0,-.002],c0+ex(.0215)+[0,0,.0015],c0+ex(.0245)+[0,0,.0015],c0+ex(.0245)+[0,0,-.002]]); g=grid(P,np.stack(np.meshgrid(np.linspace(.05,.95,17),np.linspace(.62,.66,4)),-1)); g=g if g.n[17:51,2].mean()>0 else grid(P,g.uv,flip=True); L.append(to(rig(g,'Head'),field))
        Q=np.array([[[sg*.060,1.581+d,.102],[sg*.076,1.585+d,.060],[sg*.088,1.590+d,.010]] for d in (.0025,-.0025)]); g=grid(Q,np.stack(np.meshgrid([.1,.5,.9],[.62,.66]),-1)); g=g if g.n[:,0].mean()*sg>0 else grid(Q,g.uv,flip=True); L.append(to(rig(g,'Head'),field))
    Q=np.array([[[-.0135,1.583+d,.1055],[0,1.586+d,.108],[.0135,1.583+d,.1055]] for d in (.002,-.002)]); g=grid(Q,np.stack(np.meshgrid([.1,.5,.9],[.62,.66]),-1)); g=g if g.n[:,2].mean()>0 else grid(Q,g.uv,flip=True); L.append(to(rig(g,'Head'),field)); return L
