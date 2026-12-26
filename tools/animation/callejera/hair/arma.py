import json,struct,numpy as np,cv2,collections,sys
exec(open('ver.py').read().split("for i in(6,7,9,10,11)")[0])
rng=np.random.default_rng(5);TT=T;sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
C=np.array([0,1.605,-.004]);nj=len(j['skins'][0]['joints'])
def lift(P):      # rounder, fuller crown with a slight parting
    d=P-C;r=np.linalg.norm(d,axis=1);ph=np.degrees(np.arccos(np.clip(d[:,1]/r,-1,1)));k=np.exp(-(ph/34)**2);u=nrm(d)*(1-k[:,None])+np.array([0,1,0])*k[:,None]
    a=.011*np.exp(-(ph/50)**2)+.0045*np.exp(-((ph-62)/22)**2)*(d[:,2]<.06);a-=.0045*np.exp(-((P[:,0]-.008)/.007)**2)*(ph<45);return P+u*a[:,None]
def out(P):       # away from the head above, away from the axis of the body below
    a=nrm(P-C);q=P-np.array([0,0,-.015]);q[:,1]=0;b=nrm(q);k=sm(1.50,1.60,P[:,1])[:,None];return nrm(a*k+b*(1-k))
prim=j['meshes'][0]['primitives'];isl=[]
for p in prim:
    m=j['materials'][p['material']]['name']
    if not m.startswith('pelo'):continue
    P=A(p['attributes']['POSITION']).astype(float);N=A(p['attributes']['NORMAL']).astype(float);U=A(p['attributes']['TEXCOORD_0']).astype(float);I=A(p['indices']).reshape(-1,3).astype(int);J=A(p['attributes']['JOINTS_0']);W=A(p['attributes']['WEIGHTS_0']).astype(float)
    D=np.zeros((len(P),nj));np.add.at(D,(np.arange(len(P))[:,None].repeat(4,1),J),W);D/=D.sum(1,keepdims=True)
    P=lift(P)
    if m=='pelo_flequillo':isl.append((m,P,N,U,I,D));continue
    _,inv=np.unique(np.round(A(p['attributes']['POSITION']),5),axis=0,return_inverse=True);inv=inv.ravel();par=list(range(inv.max()+1))
    def f(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    for t in inv[I]:par[f(t[1])]=f(t[0]);par[f(t[2])]=f(t[0])
    c=collections.defaultdict(list)
    for t in I:c[f(inv[t[0]])].append(t)
    for ts in c.values():
        ts=np.array(ts);vs=np.unique(ts);mp=np.zeros(len(P),int);mp[vs]=np.arange(len(vs));isl.append((m,P[vs],N[vs],U[vs],mp[ts],D[vs]))
def rows(P,U,D):   # guide of a lock: centre, half width vector, weights, for each row of the UV map
    v=np.round(U[:,1],3);r=[]
    for x in np.unique(v):
        k=np.where(v==x)[0];q=P[k];u=U[k,0];a,b=q[u<=u.min()+.004].mean(0),q[u>=u.max()-.004].mean(0);r.append((q.mean(0),(b-a)/2,D[k].mean(0),x))
    return[np.array(z) for z in zip(*r)]
def soften(s,D,sig):
    g=np.exp(-.5*((s[:,None]-s[None])/sig)**2);w=np.gradient(s);g=g*w[None];return(g/g.sum(1,keepdims=True))@D
def ends(s,D,y):   # softer bends over the shoulders; the roots stay with the head
    k=sm(1.62,1.50,y)[:,None] if False else (1-sm(1.50,1.62,y))[:,None];return D*(1-k)+soften(s,D,.022)*k
solid=[];alfa=[];NEW=[]
from scipy.spatial import cKDTree
capP=[x for x in isl if len(x[4])==684][0][1];cd=capP-C;cr=np.linalg.norm(cd,axis=1);cT=cKDTree(cd/cr[:,None])
def R(d):
    q,i=cT.query(d,k=12);w=np.exp(-(q/.13)**2)+1e-9;return(cr[i]*w).sum(1)/w.sum(1)
def crown(P,lay,a0=42,a1=78):      # each layer of hair on its own height over the crown: nothing cuts through anything
    d=P-C;r=np.linalg.norm(d,axis=1);d=d/r[:,None];ph=np.degrees(np.arccos(np.clip(d[:,1],-1,1)));k=1-sm(a0,a1,ph);return C+d*(r*(1-k)+(R(d)+lay)*k)[:,None]
def crownN(P,N):
    d=nrm(P-C);k=(1-sm(35,75,np.degrees(np.arccos(np.clip(d[:,1],-1,1)))))[:,None]*.9;return nrm(N*(1-k)+d*k)
off=lambda P:(lambda d,r:(r-R(d/r[:,None]))[d[:,1]/r>.75])(P-C,np.linalg.norm(P-C,axis=1))
print('fringe over cap mm',np.percentile(np.concatenate([off(x[1]) for x in isl if x[0]=='pelo_flequillo'])*1000,[0,10,50,90,100]).round(1))
def col(ix,u):return(ix*256+6+u*244)/2048
gi=0
for m,P,N,U,I,D in isl:
    if m=='pelo_flequillo':NEW.append((m,crown(P,np.linspace(.0060,.0085,len(P))),crownN(P,N),U,I,D));continue
    if len(I)==684:       # cap
        U=U.copy();d_=P-C;U[:,1]=.015+np.arccos(np.clip(d_[:,1]/np.linalg.norm(d_,axis=1),-1,1))*.12/.70;U[:,0]=col(0,(U[:,0]-U[:,0].min())/np.ptp(U[:,0]));solid.append((P-nrm(P-C)*.002,nrm(N*.4+out(P)*.6),U,I,D));continue
    c,hw,d,v=rows(P,U,D);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];gi+=1
    if len(I)>=112 and m=='pelo':    # closed locks: the mass under the cards
        vk=np.round(U[:,1],3);rw=np.searchsorted(v,vk);d2=ends(s,d,c[:,1]);U2=U.copy();U2[:,1]=.015+(s/s[-1])[rw]*.97;u=(U[:,0]-U[:,0].min())/np.ptp(U[:,0]);U2[:,0]=col(gi%3,u)
        o=out(P);n2=np.where((N*o).sum(1,keepdims=True)>0,nrm(N*.45+o*.55),N);P=crown(P,.0010+.0004*(gi%4));solid.append((P,crownN(P,n2),U2,I,D+(d2-d)[rw]));continue
    # cards
    w=np.linalg.norm(hw,axis=1);nk=3 if m=='pelo' else 2;n=16;L=s[-1]
    for q in range(nk):
        a=((q+.5)/nk-.5)*2*.56+rng.uniform(-.06,.06);ln=min(1.,rng.uniform(.86,1.03));t=np.linspace(0,1,n)**1.45*L*ln;ip=lambda X:np.stack([np.interp(t,s,X[:,z]) for z in range(X.shape[1])],1)
        cc,hh,dd=ip(c),ip(hw),ip(ends(s,d,c[:,1]));Tg=nrm(np.gradient(cc,axis=0));ww=np.interp(t,s,w);side=nrm(hh-Tg*(hh*Tg).sum(1,keepdims=True));nn=nrm(np.cross(Tg,side));o=out(cc);nn*=np.sign((nn*o).sum(1,keepdims=True)+1e-9);e=t/L
        half=np.maximum(ww*.56,.0065*sm(-.1,.15,e)+.003)*(1-.12*e);tw=rng.uniform(-.35,.35)*sm(.3,1,e);ph,fr=rng.uniform(0,6.3),rng.uniform(5,8)
        x0=cc+side*(ww*a)[:,None]*(1+.25*e)[:,None]+side*(.0030*np.sin(e*fr+ph)*sm(.35,.9,e))[:,None]+nn*((.0012+.0016*q%.003)+(rng.uniform(-.001,.004)+.003*np.sin(e*fr*.8+ph*2))*sm(.3,.9,e))[:,None]
        sd=side*np.cos(tw)[:,None]+nn*np.sin(tw)[:,None];fl=rng.random()<.5;k=3+rng.integers(3) if m=='pelo' else (6 if q else 3+rng.integers(3));nv=3 if k<6 else 2
        us=np.linspace(-1,1,nv);G=x0[:,None]+sd[:,None]*(half[:,None]*us)[:,:,None]-nn[:,None]*(half[:,None]*np.abs(us)*.18)[:,:,None]
        nr=nrm(nn[:,None]*.45+o[:,None]*.55+sd[:,None]*(us*.28)[None,:,None]);u=(us+1)/2;u=1-u if fl else u;UV=np.dstack([np.tile(col(k,u),(n,1)),np.tile((.015+.97*e/ln)[:,None],(1,nv))])
        F=[]
        for r in range(n-1):
            for z in range(nv-1):
                b=[r*nv+z,r*nv+z+1,(r+1)*nv+z+1,(r+1)*nv+z];g=G.reshape(-1,3);b=b if np.cross(g[b[1]]-g[b[0]],g[b[3]]-g[b[0]])@o[r]>0 else b[::-1];F+=[[b[0],b[1],b[2]],[b[0],b[2],b[3]]]
        G=crown(G.reshape(-1,3),.0030+.0004*((gi*3+q*2)%8));alfa.append((G,crownN(G,nr.reshape(-1,3)),UV.reshape(-1,2),np.array(F),np.repeat(dd,nv,0)))
    if gi%2==0:       # loose hairs that break the outline
        n=12;ln=rng.uniform(.45,.95);t=np.linspace(0,1,n)*L*ln;ip=lambda X:np.stack([np.interp(t,s,X[:,z]) for z in range(X.shape[1])],1);cc,dd=ip(c),ip(ends(s,d,c[:,1]));Tg=nrm(np.gradient(cc,axis=0));o=out(cc);sd=nrm(np.cross(Tg,o));e=t/L;h=.009
        x0=cc+o*(.002+rng.uniform(.004,.009)*np.sin(np.pi*np.minimum(1,e*1.1))**1.0)[:,None]+sd*(rng.uniform(-.004,.004)*e+.003*np.sin(e*7+gi))[:,None];G=np.stack([x0-sd*h,x0+sd*h],1).reshape(-1,3);UV=np.stack([np.stack([np.full(n,col(7,0)),.015+.97*e/ln],1),np.stack([np.full(n,col(7,1)),.015+.97*e/ln],1)],1).reshape(-1,2)
        F=[];[F.extend([[2*r,2*r+1,2*r+3],[2*r,2*r+3,2*r+2]]) for r in range(n-1)];alfa.append((G,np.repeat(o,2,0),UV,np.array(F),np.repeat(dd,2,0)))
NEW=[(m,P,N,U,I,D) for m,P,N,U,I,D in NEW]
def uv1(m,U,P,ly):
    x=np.clip(U[:,1] if m!='pelo_flequillo' else ((U[:,1]%.5)*2)*.30,.02,1);return np.stack([x,np.full(len(U),ly)],1)
def join(L):
    b=0;o=[]
    for P,N,U,I,D in L:o.append((P,N,U,I+b,D));b+=len(P)
    return[np.concatenate(z) for z in zip(*o)]
NEW+=[('pelo',*join(solid)),('pelo_alfa',*join(alfa))]
# write: hair replaced, everything else copied; unused data dropped
blob=bytearray();nbv=[];nac=[]
def bvw(x,tg=None):
    while len(blob)%4:blob.append(0)
    e={'buffer':0,'byteOffset':len(blob),'byteLength':len(x)};blob.extend(x)
    if tg:e['target']=tg
    nbv.append(e);return len(nbv)-1
seen={}
def keep(i):
    if i not in seen:
        a=dict(ac[i]);a['bufferView']=bvw(A(i).tobytes(),bv[ac[i]['bufferView']].get('target'));a.pop('byteOffset',None);nac.append(a);seen[i]=len(nac)-1
    return seen[i]
def acc(x,ty,ct,tg,mm=False):
    a={'bufferView':bvw(x.tobytes(),tg),'componentType':ct,'count':len(x),'type':ty}
    if mm:a['min'],a['max']=x.min(0).tolist(),x.max(0).tolist()
    nac.append(a);return len(nac)-1
mi={m['name']:i for i,m in enumerate(j['materials'])};new={m:x for m,*x in NEW}
for p in prim:
    m=j['materials'][p['material']]['name']
    if m in new:
        P,N,U,I,D=new[m];o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);w[w<.004]=0;w/=w.sum(1,keepdims=True);o[w==0]=0
        jt=ac[p['attributes']['JOINTS_0']]['componentType'];p['attributes']={'POSITION':acc(P.astype('f4'),'VEC3',5126,34962,True),'NORMAL':acc(nrm(N).astype('f4'),'VEC3',5126,34962),'TEXCOORD_0':acc(U.astype('f4'),'VEC2',5126,34962),'TEXCOORD_1':acc(uv1(m,U,P,{'pelo':.75,'pelo_alfa':.12,'pelo_flequillo':.08}[m]).astype('f4'),'VEC2',5126,34962),'JOINTS_0':acc(o.astype(T[jt]),'VEC4',jt,34962),'WEIGHTS_0':acc(w.astype('f4'),'VEC4',5126,34962)}
        p['indices']=acc(I.astype('u2' if len(P)<65535 else 'u4').ravel(),'SCALAR',5123 if len(P)<65535 else 5125,34963);print(m,'tris',len(I),'verts',len(P))
    else:
        p['attributes']={k:keep(v) for k,v in p['attributes'].items()};p['indices']=keep(p['indices'])
for s in j['skins']:s['inverseBindMatrices']=keep(s['inverseBindMatrices'])
for a in j.get('animations',[]):
    for s in a['samplers']:s['input']=keep(s['input']);s['output']=keep(s['output'])
SH=len(sys.argv)>2
rep={'pelo_base':'s_base.png','Pelo_normal':'n_normal.png','fleq_base':'sf_base.png','fleq_normal':'nf_normal.png','Pelo_orm':'s_orm.png','fleq_orm':'sf_orm.png'} if SH else {'pelo_base':'n_base.png','Pelo_normal':'n_normal.png','fleq_base':'nf_base.png','fleq_normal':'nf_normal.png'}
for im in j['images']:
    v=bv[im['bufferView']];im['bufferView']=bvw(open(rep[im['name']],'rb').read() if im['name'] in rep else B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
    if im['name'] in rep:im['mimeType']='image/png'
j['materials'][mi['pelo_alfa']]['alphaCutoff']=.40
if SH:
    for k in new:q=j['materials'][mi[k]]['pbrMetallicRoughness'];q['metallicFactor']=0;q['roughnessFactor']=1
j['bufferViews']=nbv;j['accessors']=nac;j['buffers']=[{'byteLength':len(blob)}]
while len(blob)%4:blob.append(0)
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);open(sys.argv[1],'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(blob))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(blob),0x4E4942)+blob);print(len(blob)/1e6,'MB')
