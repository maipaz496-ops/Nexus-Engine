from base import *
import anim0
CUR=anim0.curls(); RP={n:anim0.REST[n][:3,3] for n in J if n in anim0.REST}
_c={}
def part(t):
    if t not in _c: _c[t]=load(t,CUR)
    return _c[t].copy()
# ------------------------------------------------------------------ atlas: 1024, five fields
BOX=dict(cabeza=(0,0,512,512),ropa=(512,0,512,512),cuerpo=(0,512,512,512),pelo=(512,512,256,512),abrigo=(768,512,256,256),delantal=(768,768,256,256))
def to(m,f): x,y,w,h=BOX[f]; m.uv=(np.clip(m.uv,.002,.998)*[w,h]+[x,y])/1024; return m
S=1024; rd=lambda p:cv2.resize(cv2.imread(p),(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/255
SRC=dict(cabeza=rd('/home/claude/v13/blink/base_cabeza.png'),ropa=rd('/home/claude/calle/ropa/ropa_base_2k.png'),cuerpo=rd('/home/claude/v13/join/cuerpo_base.png'),pelo=rd('/home/claude/v13/pelotex/Pelo_base.png'))
def mask(tag):
    a=np.zeros((S,S),np.uint8); m=Z[tag+'/uv']*S
    for t in Z[tag+'/t']: cv2.fillConvexPoly(a,(m[t]*16).astype(np.int32),255,lineType=cv2.LINE_AA,shift=4)
    return cv2.GaussianBlur(cv2.dilate(a,np.ones((7,7))),(0,0),1).astype(np.float32)[...,None]/255
MK={t:mask(t) for t in ('campera','pantalon','remera','zapatillas','accesorios','manos')}
hexc=lambda h:np.array([int(h[i:i+2],16) for i in (5,3,1)],np.float32)/255          # '#rrggbb' -> bgr
lum=lambda a:(a@np.array([.114,.587,.299],np.float32))[...,None]
SKIN=np.array([182,204,246],np.float32)/255
def paint(img,m,c,base,k=1.,sel=None):
    """dye the masked cloth: keeps folds and seams"""
    L=lum(img); o=np.clip(hexc(c)*np.clip(L/base,.05,2.2)**k,0,1); w=m if sel is None else m*sel; return img*(1-w)+o*w
def hue(img): h=cv2.cvtColor(img,cv2.COLOR_BGR2HSV); return h[...,:1],h[...,1:2],h[...,2:]
def atlas(c,K=1):
    """K=2: a picture of 2048 with what the 1024 one has to throw away"""
    A=np.zeros((1024*K,1024*K,3),np.float32); put=lambda f,i:A.__setitem__((slice(BOX[f][1]*K,(BOX[f][1]+BOX[f][3])*K),slice(BOX[f][0]*K,(BOX[f][0]+BOX[f][2])*K)),cv2.resize(i,(BOX[f][2]*K,BOX[f][3]*K),interpolation=cv2.INTER_AREA if i.shape[0]>=BOX[f][3]*K and i.shape[1]>=BOX[f][2]*K else cv2.INTER_CUBIC))
    tone=hexc(c['piel'])/SKIN; hc=hexc(c['pelo'])
    # ---- face
    h=SRC['cabeza'].copy(); face=np.zeros((S,S,1),np.float32); face[:606]=1; a=np.array([182,204,246],np.float32)/255; b=np.array([105,92,163],np.float32)/255; d=b-a; hair=np.clip(((h-a)@d)/(d@d),0,1)[...,None]*face; y,x=np.mgrid[0:S,0:S].astype(np.float32); hair[(y>118)&(x>240)&(x<790)]=0; hair[(y>118)&(y<430)&(x>120)&(x<250)]*=0; hair[(y>118)&(y<430)&(x>780)&(x<900)]*=0; hair=np.clip(hair*1.25-.05,0,1)
    skin=h.copy()
    if c.get('hombre'):
        ey=np.exp(-(((x-440)/62)**2+((y-185)/30)**2)**2)+np.exp(-(((x-662)/62)**2+((y-185)/30)**2)**2); g=lum(skin); ey=ey[...,None]; skin=skin*(1-.55*ey)+(g*.75+.25*skin)*SKIN/lum(SKIN[None])[0]*.55*ey
        lip=np.exp(-(((x-512)/100)**2+((y-402)/36)**2)**3)[...,None]; t=lum(skin)*SKIN/.80; skin=skin*(1-.72*lip)+t*.72*lip
        ch=np.exp(-(((x-360)/90)**2+((y-290)/60)**2))+np.exp(-(((x-664)/90)**2+((y-290)/60)**2)); ch=ch[...,None]; skin=skin*(1-.6*ch)+lum(skin)*SKIN/.82*.6*ch
    br=skin[112:152,300:770].copy(); L=lum(br)[...,0]; dk=np.clip((.70-L)/.25,0,1); n=c.get('ceja',5 if c.get('hombre') else 1); dk=cv2.dilate(dk,np.ones((n,3)),iterations=1); dk=cv2.GaussianBlur(dk,(0,0),1.1)[...,None]; fill=np.array([182,204,246],np.float32)/255; skin[112:152,300:770]=(np.where(lum(br)<.66,fill,br))*(1-dk)+hexc(c.get('cejas',c['pelo']))*.62*dk
    skin=skin*tone; 
    if c.get('barba'):
        r=np.random.default_rng(3).random((S,S)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),.8); r=(r-r.min())/(r.max()-r.min()); low=sm(330,450,y)*sm(585,520,y)*np.exp(-((x-512)/330)**6)*(1-np.exp(-(((x-512)/112)**2+((y-402)/30)**2)**3))+.8*np.exp(-(((x-512)/100)**2+((y-362)/15)**2)**2); low=np.clip(low*c['barba']*(.55+.75*r),0,.93)[...,None].astype(np.float32); skin=skin*(1-low)+hc*.75*low
    out=skin*(1-hair)+hc*np.clip(lum(h)/.52,.3,1.5)*hair
    if c.get('pecas'):
        r=np.random.default_rng(9)
        for _ in range(170): q=(int(r.normal(512,120)),int(r.normal(275,34))); cv2.circle(out,q,int(r.integers(1,3)),tuple(float(v) for v in hexc(c['piel'])*np.array([.55,.66,.80])),-1,cv2.LINE_AA)
        out=out.astype(np.float32)
    e=h[606:864,8:256].copy(); H,s_,v=hue(e); iris=(H>170)&(H<260)&(s_>.45); g=lum(e); o=np.clip(hexc(c['ojos'])*g/.30,0,1); w=cv2.GaussianBlur(iris.astype(np.float32),(0,0),1.)[...,None]; out[606:864,8:256]=e*(1-w)+o*w; out[828:864,264:430]=h[828:864,264:430]
    put('cabeza',out)
    # ---- first wardrobe: bomber jacket, tee, wide trousers, trainers, hands
    r=SRC['ropa'].copy(); H,s_,v=hue(r); teal=(((H>150)&(H<195)&(s_>.4)).astype(np.float32)); teal=cv2.GaussianBlur(teal,(0,0),.8)[...,None]
    jk=c.get('campera','#2b2540'); base=np.median(lum(SRC['ropa'])[(MK['campera'][...,0]>.9)&(teal[...,0]<.05)]); ln=(cv2.GaussianBlur(((H>150)&(H<200)&(s_>.4)).astype(np.float32),(0,0),6)>.6)
    o=paint(r,MK['campera'],jk,base,.9); o=o*(1-teal*MK['campera'])+np.clip(hexc(c.get('vivo',jk))*(lum(r)/.60),0,1)*teal*MK['campera']
    for t,k in (('remera','remera'),('pantalon','pantalon'),('zapatillas','zapas')):
        if k in c: bb=np.median(lum(SRC['ropa'])[MK[t][...,0]>.9]); o=paint(o,MK[t],c[k],bb,1.15 if t=='pantalon' else 1.)
    if 'estampa' in c: c['estampa'](o)
    hd=MK['manos']; vio=((H>240)&(H<290)&(s_>.25)).astype(np.float32); vio=cv2.dilate(vio,np.ones((3,3)))[...,None]; q=np.where(vio>.5,SKIN*np.array([.92,.88,.96]),r); o=o*(1-hd)+q*tone*hd; put('ropa',np.clip(o,0,1))
    # ---- second wardrobe: tank top, cargo trousers, trainers, bare arms
    q=SRC['cuerpo'].copy(); q[:512,:512]*=tone
    def reg(y0,y1,x0,x1,cc,k=1.):
        s=q[y0:y1,x0:x1]; b=np.median(lum(s)); q[y0:y1,x0:x1]=np.clip(hexc(cc)*np.clip(lum(s)/b,.1,2.)**k,0,1)
    if 'musculosa' in c: reg(0,512,512,1024,c['musculosa'])
    if 'pantalon' in c: reg(512,1024,0,512,c['pantalon'],.8)
    if 'zapas' in c: reg(512,786,512,1024,c['zapas'],.8)
    put('cuerpo',np.clip(q,0,1))
    s=SRC['pelo'][:, :620]; L=lum(s); s=np.clip(hc*np.clip(L/.40,.25,2.1)**.95,0,1); put('pelo',np.ascontiguousarray(s))
    ab=np.full((256,256,3),hexc(c.get('abrigo','#dfe4e8')),np.float32); rr=np.random.default_rng(1); n=cv2.GaussianBlur(rr.random((256,256)).astype(np.float32),(0,0),14); n=(n-n.mean())/n.std(); ab*=(1+.035*n+.03*(rr.random((256,256))-.5))[...,None]; 
    if 'abrigo' in c:
        cv2.rectangle(ab,(20,40),(86,120),tuple(float(z) for z in hexc(c['abrigo'])*.86),1,cv2.LINE_AA); ab[:, :5]*=.9; ab[:, -5:]*=.9; ab[-9:-7]*=.8
    put('abrigo',ab.astype(np.float32))
    de=np.full((256,256,3),hexc(c.get('delantal','#22304a')),np.float32)*(1+.03*n)[...,None]; de=np.ascontiguousarray(de.astype(np.float32)); 
    if 'delantal' in c: c.get('logo',lambda z:None)(de)
    put('delantal',de); return (np.clip(A,0,1)*255).astype(np.uint8)
# ------------------------------------------------------------------ faces
def head(c):
    m=part('cabeza'); p=m.p; f=c.get('cara',{}); x,y,z=p.T; front=sm(-.02,.05,z); k=lambda n,d=0.:f.get(n,d)
    for s,ex in ((1,.036),(-1,-.036)):                                                   # eyes: size, and distance between them
        d=np.sqrt((x-ex)**2+(y-1.580)**2+((z-.085)*.6)**2); w=sm(.044,.020,d); p[:,0]+=(x-ex)*w*(k('ojo_x',1.)-1); p[:,1]+=(y-1.580)*w*(k('ojo_y',1.)-1); p[:,2]+=(z-.072)*w*((k('ojo_x',1.)+k('ojo_y',1.))/2-1)*.5
    x,y,z=p.T.copy(); j=sm(1.545,1.495,y)*sm(1.44,1.47,y); p[:,0]+=x*j*k('mandibula'); p[:,1]-=.014*k('menton')*sm(1.505,1.475,y)*front*sm(1.44,1.465,y); p[:,2]+=.012*k('menton')*sm(1.51,1.478,y)*sm(.02,.07,z)
    p[:,0]+=x*k('mejilla')*np.exp(-((y-1.545)/.022)**2)*front
    n=np.exp(-(x/.016)**2)*sm(1.60,1.55,y)*sm(1.515,1.532,y)*sm(.07,.095,z); p[:,0]+=x*n*k('nariz_x'); p[:,2]+=.008*n*k('nariz_z'); p[:,1]-=.006*n*k('nariz_y')
    p[:,2]+=.005*k('ceja')*np.exp(-((y-1.607)/.011)**2)*sm(.05,.08,z)*np.exp(-(x/.06)**4)
    b=np.exp(-((y-1.511)/.011)**2)*np.exp(-(x/.034)**4)*sm(.07,.09,z); p[:,1]-=(y-1.511)*b*k('labio_y'); p[:,0]+=x*b*k('boca_x'); p[:,2]-=.004*b*k('labio_y')
    nk=sm(1.482,1.455,y)*sm(1.40,1.43,y)*sm(1.5,1.46,y); p[:,0]*=1+k('cuello')*nk; p[:,2]=(p[:,2]-0.)*(1+k('cuello')*.8*nk); p[:,0]*=1+k('ancho')*sm(1.47,1.52,y)
    return to(m.normals() if 0 else m,'cabeza')
# ------------------------------------------------------------------ bodies
def male(m,w=.026,flat=1.):
    """broader shoulders, straight chest and hips; the joints stay where they are"""
    s=np.sign(m.p[:,0]); a=m.W[:,[JI[n] for n in ('LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand')]].sum(1); sh=m.W[:,[JI['LeftShoulder'],JI['RightShoulder']]].sum(1); x,y,z=m.p.T
    t=np.clip(a+.55*sh,0,1); tor=1-a; m.p[:,0]+=s*w*t; m.p[:,0]+=x*tor*(.085*sm(1.02,1.15,y)*sm(1.40,1.33,y)-.11*np.exp(-((y-.90)/.13)**2))
    ch=np.exp(-((y-1.235)/.065)**2)*sm(.03,.09,z)*tor*sm(.16,.13,np.abs(x)); m.p[:,2]-=flat*.040*ch*sm(.06,.12,z); m.p[:,2]+=.012*np.exp(-((y-1.31)/.05)**2)*sm(.02,.07,z)*tor
    wa=np.exp(-((y-1.08)/.07)**2)*tor; m.p[:,0]+=x*wa*.075; m.p[:,2]+=.010*wa*np.sign(z); bt=np.exp(-((y-.90)/.07)**2)*sm(-.06,-.11,z)*tor; m.p[:,2]+=.016*bt; fo=m.W[:,[JI['LeftForeArm'],JI['LeftHand'],JI['RightForeArm'],JI['RightHand']]].sum(1); return m
TAM=lambda t:part(t)
def top(kind,c):
    L=[]
    if kind=='campera': L=[to(part('campera'),'ropa'),to(part('remera'),'ropa'),to(part('manos'),'ropa')]
    if kind=='musculosa': L=[to(part('piel13'),'cuerpo'),to(sub13(lambda u,v:(u>.5)&(v<.5)),'cuerpo')]
    if kind=='remera': L=[to(part('piel13'),'cuerpo'),*tee(c)]
    if kind=='buzo': L=[to(part('campera'),'ropa'),to(part('remera'),'ropa'),to(part('manos'),'ropa'),hood()]
    return L
def sub13(f):
    m=part('ropa13'); u=m.uv[m.t].mean(1); return m.keep(f(u[:,0],u[:,1]))
def bottom(kind,c):
    if kind=='ancho': return [to(part('pantalon'),'ropa'),to(part('zapatillas'),'ropa')]
    return [to(sub13(lambda u,v:(u<.5)&(v>.5)),'cuerpo'),to(sub13(lambda u,v:(u>.5)&(v>.5)&(v<.775)),'cuerpo')]
def tee(c):
    """crew tee with short sleeves: the skin of shoulders and upper arms, grown and dyed, over the tank top"""
    m=part('piel13'); L=[to(sub13(lambda u,v:(u>.5)&(v<.5)),'cuerpo')]
    for s,sg in (('Left',1),('Right',-1)):
        A=RP[s+'Arm']; ax=RP[s+'ForeArm']-A; ax/=np.linalg.norm(ax); d=m.p-A; t=d@ax; r=np.linalg.norm(d-t[:,None]*ax,axis=1); y=m.p[:,1]; x=m.p[:,0]*sg; aw=m.W[:,[JI[s+'Arm'],JI[s+'Shoulder'],JI[s+'ForeArm']]].sum(1); ok=(x>-.004)&(t<.125)&((aw>.35)|(y>1.29))&((np.hypot(m.p[:,0],m.p[:,2]+.01)>.078)|(y<1.355)); g=m.keep(ok[m.t].all(1)); d=g.p-A; t=d@ax; e=sm(.05,.12,t); rad=d-t[:,None]*ax; rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-6); g.p+=g.n*(.0105*(1-e))[:,None]+rad*(.0145*e)[:,None]; g.uv=np.stack([.60+.32*(np.arctan2(g.p[:,2]+.03,np.abs(g.p[:,0])-.10)/6.3+.5),.14+.16*np.clip((t+.12)/.26,0,1)],1); L.append(to(g,'cuerpo'))
        a=np.linspace(-np.pi,np.pi,17); u=np.cross(ax,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(ax,u); f=np.abs(t-.115)<.014; an=np.arctan2(rad[f]@v,rad[f]@u); rr=np.linalg.norm((g.p-A-t[:,None]*ax)[f],axis=1); R=np.array([np.percentile(rr[np.abs(np.angle(np.exp(1j*(an-q))))<.5],70) for q in a]); P=np.array([A+ax*tt+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*(R+o)[:,None] for tt,o in ((.100,-.004),(.108,.002),(.128,.003),(.130,-.002),(.118,-.012))]); q=grid(P,np.stack(np.meshgrid(np.linspace(.60,.92,17),[.20,.21,.24,.25,.26]),-1)); ce=A+ax*.115; q=q if ((q.n*(q.p-ce)).sum(1))[17:51].mean()>0 else grid(P,q.uv,flip=True); q.W[:,JI[s+'Arm']]=1; L.append(to(q,'cuerpo'))
    y=m.p[:,1]; aw=m.W[:,[JI[q] for q in ('LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand')]].sum(1); ok=(y>1.08)&(y<np.where(m.p[:,2]>-.02,1.352,1.392))&(aw<.75); g=m.keep(ok[m.t].all(1)); g.p+=g.n*.0045; g.uv=np.stack([.60+.32*(g.p[:,0]+.2)/.4,.14+.16*np.clip((g.p[:,1]-1.08)/.32,0,1)],1); L.append(to(g,'cuerpo'))
    a=np.linspace(0,2*np.pi,29); T_=cKDTree(m.p); P=[]
    for r,o,dy in ((.070,.004,.012),(.074,.014,.010),(.092,.015,-.004),(.096,.006,-.008)):
        q=np.stack([np.sin(a)*r,1.402-.047*(1+np.cos(a))/2-.004*np.abs(np.sin(a))+dy,np.cos(a)*r*.95-.004],1); d,i=T_.query(q,6); P.append(m.p[i].mean(1)*.55+q*.45+m.n[i].mean(1)*o)
    P=np.array(P); P=np.stack([(np.roll(P[:, :-1],1,1)+2*P[:, :-1]+np.roll(P[:, :-1],-1,1))/4]*1)[0]; P=np.concatenate([P,P[:,:1]],1); g=grid(P,np.stack(np.meshgrid(np.linspace(.60,.92,29),[.20,.21,.24,.25]),-1)); g=g if (g.n*(g.p-[0,1.33,0]))[29:87].sum()>0 else grid(P,g.uv,flip=True); follow(g,m,T_); L.append(to(g,'cuerpo')); return L
def surface(L,flt=None):
    m=join(L); return m,cKDTree(m.p)
def follow(g,m,T,k=12):
    d,i=T.query(g.p,k); w=1/np.maximum(d,.006)**2; g.W=(m.W[i]*w[...,None]).sum(1); g.W/=g.W.sum(1,keepdims=True); return g
def ringpts(m,y,n,out,ang,arms=True):
    """outline of the body at height y"""
    f=(np.abs(m.p[:,1]-y)<.018); 
    if arms: f&=(m.W[:,[JI[q] for q in ('LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand')]].sum(1)<.3)
    p=m.p[f]; a=np.arctan2(p[:,0],p[:,2]); r=np.hypot(p[:,0],p[:,2]); o=[]
    for g in ang: da=np.abs(np.angle(np.exp(1j*(a-g)))); s=da<.30; o.append(np.percentile(r[s],92) if s.any() else r.max())
    o=np.array(o); return o+out
def coat(L,y1=.56,open_=.17,field='abrigo'):
    """a long coat over the jacket: skirt from the waist down"""
    m,T=surface(L); n=25; ang=np.linspace(open_,2*np.pi-open_,n); Y=[1.02,.94,.86,.76,.66,y1,y1+.004]; top_=ringpts(m,.98,n,.012,ang); P=[]
    for i,y in enumerate(Y): 
        r=np.maximum(top_,ringpts(m,y,n,.018,ang)) if y>.70 else np.maximum(top_,ringpts(m,.78,n,.02,ang)); r=np.convolve(np.r_[r[0],r,r[-1]],[.25,.5,.25],'valid')+max(0,(.95-y))*.055*(1+.18*np.sin(ang*5)); 
        if i==len(Y)-1: r=r-.012
        P.append(np.stack([np.sin(ang)*r,np.full(n,y),np.cos(ang)*r*.98],1))
    P=np.array(P); g=grid(P,np.stack(np.meshgrid(np.linspace(0,1,n),np.linspace(.0,1,len(Y))),-1),flip=False)
    if (g.n*(g.p*[1,0,1])).sum(1).mean()<0: g=grid(P,np.stack(np.meshgrid(np.linspace(0,1,n),np.linspace(.0,1,len(Y))),-1),flip=True)
    k=sm(1.0,.62,g.p[:,1])*.55; l=sm(-.05,.05,g.p[:,0]); g.W[:,JI['Hips']]=1-k; g.W[:,JI['LeftUpLeg']]=k*l; g.W[:,JI['RightUpLeg']]=k*(1-l); return to(g,field)
def apron(L,y0=1.30,y1=.60,field='delantal'):
    m,T=surface(L); n=11; Y=np.linspace(y0,y1,12); P=[]; ang0=np.linspace(-1,1,n)
    for y in Y:
        h=.11+.19*sm(1.18,1.04,y) if y>1.0 else .30; h=h/.20*1.0; ang=ang0*min(1.15,h); r=ringpts(m,max(y,.72),n,.013,ang); r=np.convolve(np.r_[r[0],r,r[-1]],[.25,.5,.25],'valid'); P.append(np.stack([np.sin(ang)*r,np.full(n,y),np.cos(ang)*r+max(0,.9-y)*.05],1))
    P=np.array(P); P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4; uv=np.stack(np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,len(Y))),-1); g=grid(P,uv)
    if g.n[:,2].mean()<0: g=grid(P,uv,flip=True)
    follow(g,m,T); k=sm(.95,.62,g.p[:,1])*.5; l=sm(-.05,.05,g.p[:,0]); V=np.zeros_like(g.W); V[:,JI['Hips']]=1-k; V[:,JI['LeftUpLeg']]=k*l; V[:,JI['RightUpLeg']]=k*(1-l); u=sm(1.02,.90,g.p[:,1])[:,None]; g.W=g.W*(1-u)+V*u; out=[to(g,field)]
    # straps: neck and waist
    r=.0; ang=np.linspace(1.0,2*np.pi-1.0,19); R=ringpts(m,1.035,19,.012,ang); b=[np.stack([np.sin(ang)*(R+o),np.full(19,1.035+dy),np.cos(ang)*(R+o)],1) for dy,o in ((.014,0),(.0,.004),(-.014,0))]; g=grid(np.array(b),np.stack(np.meshgrid(np.linspace(.02,.98,19),[.02,.04,.06]),-1)); g=g if (g.n*(g.p*[1,0,1])).sum(1).mean()>0 else grid(np.array(b),g.uv,flip=True); follow(g,m,T); out.append(to(g,field)); return out
def hood():
    """hood resting on the back"""
    n=15; P=[]; a=np.linspace(-2.2,2.2,n)
    for i,(y,r,o) in enumerate(((1.415,.085,.0),(1.440,.118,-.012),(1.420,.150,-.030),(1.375,.150,-.045),(1.325,.115,-.052),(1.300,.060,-.055))): P.append(np.stack([np.sin(a+np.pi)*r*-1,np.full(n,y)+.018*np.cos(a)*(i>0)-.05*(np.abs(a)/2.2)**2*(i>1),-np.cos(a)*r*.80+o],1))
    P=np.array(P); uv=np.stack(np.meshgrid(np.linspace(.03,.33,n),np.linspace(.03,.16,6)),-1); g=grid(P,uv); C=np.array([0,1.37,-.03])
    if (g.n*(g.p-C)).sum(1).mean()<0: g=grid(P,uv,flip=True)
    g.W[:,JI['Spine2']]=1; return to(g,'ropa')
