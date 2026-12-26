"""cara.py in.glb out.glb : the face of the character, same person, less of a doll. Runs after ojos.py and piel.py (needs trimesh and embreex for the shade).
Mesh:     eyes 6 % smaller, tip and wings of the nose a little fuller, jaw line slightly drawn, the thick lashes replaced by fine separate hairs.
Pictures: skin repainted without painted light (real tone changes, faint freckles), eyebrows as hairs, lips with a natural edge, thin soft lid line, fringe without dotted strands;
          tendons, hollow of the throat and neck lines in the normal maps of head and body; B of the metal-rough pictures of the skin = how shut in a place is (under the chin, behind the jaw, under the hair).
Bones, weights and UVs of everything that was there stay as they were."""
import sys,json,struct,os,numpy as np,cv2
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hair'));import measure as m
S=1024;src,dst=sys.argv[1:3];j,b=m.glb(src);b=b[:j['buffers'][0]['byteLength']];VW=[bytes(b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]) for v in j['bufferViews']]
if j.get('extras',{}).get('cara'):sys.exit('already done')
PR={j['materials'][p['material']]['name']:p for p in j['meshes'][0]['primitives']};mat={x['name']:x for x in j['materials']}
def geo(n):p=PR[n];a=p['attributes'];return {k:m.acc(j,b,a[k]) for k in a}|{'F':m.acc(j,b,p['indices']).astype(int).reshape(-1,3)}
G={n:geo(n) for n in PR};H=G['calle_cabeza'];jn=[j['nodes'][k]['name'] for k in j['skins'][0]['joints']];rng=np.random.default_rng(11)
def image(n,slot):
    x=mat[n];t=x['normalTexture'] if slot=='n' else x['pbrMetallicRoughness']['baseColorTexture' if slot=='b' else 'metallicRoughnessTexture'];return j['textures'][t['index']]['source']
def pic(i):return cv2.imdecode(np.frombuffer(VW[j['images'][i]['bufferView']],'u1'),-1)
def put(i,im,q=93):
    e=j['images'][i];png=e['mimeType']=='image/png';VW[e['bufferView']]=cv2.imencode('.png' if png else '.jpg',im,[cv2.IMWRITE_PNG_COMPRESSION,9] if png else [1,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].tobytes()
g=lambda d,s:np.exp(-(d/s)**2);sm=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1));blur=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s)
# ------------------------------------------------------------------------------------------------ mesh
def smooth(P,F):          # normals by position: seams of the UV stay closed
    _,w=np.unique(P.round(6),axis=0,return_inverse=True);w=w.ravel();fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);a=np.zeros((w.max()+1,3))
    for k in range(3):np.add.at(a,w[F[:,k]],fn)
    return (a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-12))[w]
P0=H['POSITION'].copy();n0=smooth(P0,H['F']);P=P0.copy();sg=np.sign(P[:,:1]);ax=np.abs(P)
def eyes(P):
    o=P.copy()
    for s in(-1,1):
        c=np.array([s*.0354,1.5806,.0728]);d=np.hypot(P[:,0]-s*.0385,P[:,1]-1.580);k=.06*(1-sm(d,.024,.041))*(P[:,2]>.045)*(P[:,0]*s>0);o-=(P-c)*k[:,None]
    return o
P=eyes(P);d=np.linalg.norm(P0-[0,1.5385,.1165],axis=1);P+=n0*(.0011*g(d,.0085))[:,None]
for s in(-1,1):d=np.linalg.norm(P0-[s*.0125,1.5365,.1005],axis=1);P+=(n0*.6+np.array([s*.6,0,.2]))*(.0011*g(d,.0062))[:,None]
az=np.degrees(np.arctan2(np.abs(P0[:,0]),P0[:,2]+.01));K=[]          # the edge of the jaw: where the skin turns under, seen all round from the chin to the ear
for lo in range(0,96,8):
    k=(az>=lo)&(az<lo+8)&(P0[:,1]>1.462)&(P0[:,1]<1.535)&(n0[:,1]<-.30)&(n0[:,1]>-.62)&(np.hypot(P0[:,0],P0[:,2])>.045)
    if k.sum()>2:K.append([lo+4,np.median(P0[k][:,1])])
K=np.array(K);jy=np.interp(az,K[:,0],cv2.GaussianBlur(K[:,1:].astype(np.float32),(1,3),1,borderType=cv2.BORDER_REPLICATE).ravel());side=sm(az,8,22)*(1-sm(az,84,100))*(np.hypot(P0[:,0],P0[:,2])>.045)*(P0[:,1]>1.45);dy=P0[:,1]-jy
P+=n0*((.0004*g(dy-.004,.010)-.0008*g(dy+.012,.011))*side)[:,None]
d=np.hypot(P0[:,0]/.022,(P0[:,1]-1.489)/.016);P+=np.array([0,-.0026,.0008])*(np.exp(-d**2)*sm(P0[:,2],.045,.07))[:,None]
print('jaw',K.round(3).tolist(),'moved at most %.1f mm'%(np.linalg.norm(P-P0,axis=1).max()*1000))
n1=smooth(P,H['F']);N=H['NORMAL']+(n1-n0);N/=np.linalg.norm(N,axis=1,keepdims=True)
# the lower rim of the head lies down on the neck of the body: no step, no ring of light
import trimesh
_F=H['F'];_,w_=np.unique(P0.round(5),axis=0,return_inverse=True);w_=w_.ravel();e_=np.sort(np.r_[w_[_F[:,:2]],w_[_F[:,1:]],w_[_F[:,[0,2]]]],axis=1);u_,c_=np.unique(e_,axis=0,return_counts=True);rim=np.isin(w_,np.unique(u_[c_==1]))&(P0[:,1]<1.455);BB=G['calle_piel'];tm=trimesh.Trimesh(BB['POSITION'],BB['F'],process=False)
near=np.where(P0[:,1]<1.50)[0];dr=np.sqrt(((P0[near][:,None]-P0[rim][None])**2).sum(2)).min(1);wt=1-sm(dr,.001,.024);cp,_,ti=trimesh.proximity.closest_point(tm,P[near]);bc=trimesh.triangles.points_to_barycentric(tm.triangles[ti],cp);bn=(BB['NORMAL'][BB['F'][ti]]*bc[...,None]).sum(1);bn/=np.linalg.norm(bn,axis=1,keepdims=True)
P[near]=P[near]*(1-wt[:,None])+(cp+bn*(.0007-.0017*sm(wt,.55,1))[:,None])*wt[:,None];N[near]=N[near]*(1-wt[:,None])+bn*wt[:,None];N/=np.linalg.norm(N,axis=1,keepdims=True);print('rim moved at most %.1f mm'%(np.linalg.norm(P[near]-P0[near],axis=1)[wt>.9].max()*1000));E=G['calle_ojos'];E['POSITION']=eyes(E['POSITION'])
# ---- lid line and lashes. The old lashes and the band share one point of the UV: the band gets its width in v, the lashes go
U=H['TEXCOORD_0'];F=H['F'];c=U[F].mean(1);bar=(c[:,0]>.262)&(c[:,0]<.416)&(c[:,1]>.808)&(c[:,1]<.842);_,w=np.unique(P0.round(5),axis=0,return_inverse=True);w=w.ravel()
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
f=F[bar];q=w[f];nn=w.max()+1;C=connected_components(coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(nn,nn)),directed=False)[1][q[:,0]];size={x:(C==x).sum() for x in np.unique(C)};band=np.array([size[x]>20 for x in C]);X=[H['POSITION']*0];V0=len(P)
keep=np.ones(len(F),bool);keep[np.where(bar)[0][~band]]=False;add=dict(P=[],N=[],U=[],J=[],W=[],F=[]);cnt=[V0]
def ribbon(root,dirs,length,width,like,curl,flat):          # root, first direction, bend; 4 rings that end in a point
    t=np.array([0,.36,.70,1.]);up=np.array([0,1,0]);pts=[root+dirs*length*s+up*curl*length*s*s for s in t];b0=cnt[0]
    for i,(p,s) in enumerate(zip(pts,t)):
        h=width*(1-s**1.5)*.5
        for sgn in((-1,1) if i<3 else (0,)):
            add['P'].append(p+flat*h*sgn);nrm=np.cross(flat,dirs);nrm*=np.sign(nrm[2]) or 1;nrm=nrm/max(np.linalg.norm(nrm),1e-9)*.3+np.array([0,.25,.9]);add['N'].append(nrm/np.linalg.norm(nrm));add['U'].append([.275,.834-.020*s]);add['J'].append(like[0]);add['W'].append(like[1])
    add['F']+=[[b0,b0+1,b0+3],[b0,b0+3,b0+2],[b0+2,b0+3,b0+5],[b0+2,b0+5,b0+4],[b0+4,b0+5,b0+6]];cnt[0]+=7
lowTri=f[[size[x]==1 for x in C]]
for s in(-1,1):
    o=np.array([s*.038,1.574]);v=np.unique(f[band]);v=v[P0[v][:,0]*s>0];r=np.hypot(*(P0[v][:,:2]-o).T);th=np.degrees(np.arctan2(P0[v][:,1]-o[1],s*(P0[v][:,0]-o[0])))%360
    for i,vi in enumerate(v):k=np.abs((th-th[i]+180)%360-180)<7;U[vi]=[.33+.0008*(vi%50),.836-.026*np.clip((r[i]-r[k].min())/max(np.ptp(r[k]),2e-3)*np.interp(th[i],[20,60,120,170],[.62,.78,1.05,1.25]),0,1)]
    # lash roots: the front edge of the lid
    lid=f[[size[x]==56 for x in C]];l=np.unique(lid);l=l[P0[l][:,0]*s>0];r=np.hypot(*(P0[l][:,:2]-o).T);th=np.degrees(np.arctan2(P0[l][:,1]-o[1],s*(P0[l][:,0]-o[0])))%360;o_=np.argsort(th);cols=[];last=-99
    for i in o_:
        k=l[np.abs(th[l==l]-th[i])<3.5];
        if th[i]-last<5 or len(k)<3:continue
        last=th[i];fr=k[P0[k][:,2].argmax()];lo=k[np.hypot(*(P0[k][:,:2]-o).T).argmin()];cols.append((th[i],np.array([P[lo][0]*.6+P[fr][0]*.4,P[lo][1]*.75+P[fr][1]*.25,P[fr][2]*.8+P[lo][2]*.2]),H['JOINTS_0'][fr],H['WEIGHTS_0'][fr]))
    cols=[q for q in cols if q[0]<176];T=np.array([q[0] for q in cols]);R=np.array([q[1] for q in cols]);mid=np.array([s*.0385,1.5795])
    for t in np.linspace(max(T.min(),20)+2,152,60):
        t=t+rng.normal(0,.9);a=np.array([np.interp(t,T,R[:,k]) for k in range(3)]);n_=np.abs(T-t).argmin();out=np.clip((90-t)/75,-1,1);tan=np.array([np.interp(t+4,T,R[:,k])-np.interp(t-4,T,R[:,k]) for k in range(3)]);tan/=max(np.linalg.norm(tan),1e-9)
        L=(.0050+.0036*sm(out,-.6,.75)-.0012*sm(out,.85,1))*rng.uniform(.72,1.12);D=np.array([s*(.55*out+.10)+rng.normal(0,.09),.22+.10*rng.normal(),.95]);D/=np.linalg.norm(D);ribbon(a,D,L,.00070,(cols[n_][2],cols[n_][3]),.62,tan)
    lo=np.array([P[t][P[t][:,1].argmax()] for t in lowTri if P0[t[0]][0]*s>0]);li=[t[P[t][:,1].argmax()] for t in lowTri if P0[t[0]][0]*s>0];o_=np.argsort(lo[:,0]);lo=lo[o_];li=[li[i] for i in o_]
    for x in np.linspace(lo[0,0],lo[-1,0],15):
        a=np.array([x+rng.normal(0,.0004),np.interp(x,lo[:,0],lo[:,1]),np.interp(x,lo[:,0],lo[:,2])]);k=li[np.abs(lo[:,0]-x).argmin()];D=np.array([s*.25+(x-s*.038)*9,-.75,.7]);D/=np.linalg.norm(D);ribbon(a,D,.0024*rng.uniform(.6,1.1),.00036,(H['JOINTS_0'][k],H['WEIGHTS_0'][k]),.25,np.array([1.,0,0]))
# eyebrows: hairs lying on the skin; the picture under them only has a soft shadow
f0=F[(U[F][...,1]<.17).all(1)&(U[F][...,1]>.09).all(1)&(U[F][...,0]>.28).all(1)&(U[F][...,0]<.72).all(1)];hd=[jn.index('mixamorig:Head'),0,0,0]
def onskin(u,v):
    a=U[f0];d=(a[:,1]-a[:,0]);e=(a[:,2]-a[:,0]);q=np.array([u,v])-a[:,0];det=d[:,0]*e[:,1]-d[:,1]*e[:,0];det=np.where(abs(det)<1e-12,1e-12,det);s=(q[:,0]*e[:,1]-q[:,1]*e[:,0])/det;t=(d[:,0]*q[:,1]-d[:,1]*q[:,0])/det;i=np.maximum.reduce([-s,-t,s+t-1]).argmin();w3=np.array([1-s[i]-t[i],s[i],t[i]]);return w3@P[f0[i]],w3@N[f0[i]]
bx=np.array([314,330,355,385,415,440,463]);bt=np.array([136,132,128.5,126.8,127.5,130.5,135]);bb=np.array([137.5,134.5,132.5,132.5,135.5,140.5,143])
for side_ in(0,1):
    for k_ in range(230):
        u=315+147*((k_+rng.random())/150)**.92;t=rng.random();s_=(u-315)/147
        if s_>.90 and rng.random()<.45:continue
        v=np.interp(u,bx,bb)*(1-t)+np.interp(u,bx,bt)*t;ang=np.interp(s_,[0,.35,.7,.88,1],[.06,.14,.34,.80,1.25])+rng.normal(0,.09)+(.5-t)*.45;L=np.interp(s_,[0,.5,1],[6.5,9.5,8])*rng.uniform(.65,1.15);wd=np.interp(s_,[0,.12,.75,1],[.00030,.00046,.00050,.00034])*rng.uniform(.8,1.15);b0=cnt[0];pts=[]
        for q_ in(0,.5,1.):
            an=ang*(1-.5*q_);uu,vv_=(u-L*q_*np.cos(an))/S,(v-L*q_*np.sin(an))/S;uu=1-uu if side_ else uu;p_,n_=onskin(uu,vv_);pts.append((p_+n_*(.00055+.0006*q_*(1.3-q_)),n_))
        dr_=pts[2][0]-pts[0][0]
        for q_,(p_,n_) in enumerate(pts):
            fl=np.cross(n_,dr_);fl/=max(np.linalg.norm(fl),1e-9)
            for sgn in((-1,1) if q_<2 else(0,)):add['P'].append(p_+fl*sgn*wd*(.5 if q_==0 else .36));add['N'].append(n_/np.linalg.norm(n_));add['U'].append([.275,.826-.008*q_]);add['J'].append(hd);add['W'].append([1,0,0,0])
        add['F']+=[[b0,b0+1,b0+3],[b0,b0+3,b0+2],[b0+2,b0+3,b0+4]];cnt[0]+=5
F2=np.r_[F[keep],np.array(add['F'])];cat=lambda k,a:np.r_[a,np.array(add[k])];P=cat('P',P);N=cat('N',N);U=cat('U',U);Jn=np.r_[H['JOINTS_0'],np.array(add['J'])];Wn=np.r_[H['WEIGHTS_0'],np.array(add['W'])];print('hairs added: head %d -> %d triangles'%(len(F),len(F2)))
H.update(POSITION=P,NORMAL=N,TEXCOORD_0=U,F=F2,JOINTS_0=Jn,WEIGHTS_0=Wn)
# ------------------------------------------------------------------------------------------------ where every texel lies on the body
def raster(P,N,U,F,n=S):
    o=np.full((n,n,6),np.nan,np.float32);D=np.c_[P,N]
    for t in F:
        a=U[t]*n-.5;x0,y0=np.floor(a.min(0)).astype(int);x1,y1=np.ceil(a.max(0)).astype(int)
        if x1-x0>n/2:continue
        X,Y=np.meshgrid(np.arange(max(x0,0),min(x1,n-1)+1),np.arange(max(y0,0),min(y1,n-1)+1));d=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1])
        if abs(d)<1e-9 or not X.size:continue
        u=((X-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(Y-a[0,1]))/d;v=((a[1,0]-a[0,0])*(Y-a[0,1])-(X-a[0,0])*(a[1,1]-a[0,1]))/d;e=.75/np.sqrt(abs(d))+.02;k=(u>-e)&(v>-e)&(u+v<1+e);k&=np.isnan(o[Y,X,0])|((u>=0)&(v>=0)&(u+v<=1))
        if k.any():u,v=u[k][:,None],v[k][:,None];o[Y[k],X[k]]=D[t[0]]*(1-u-v)+D[t[1]]*u+D[t[2]]*v
    return o
nl=len(P0);keepF=F2[(F2<nl).all(1)];RH=raster(P,N,U,keepF);B_=G['calle_piel'];RB=raster(B_['POSITION'],B_['NORMAL'],B_['TEXCOORD_0'],B_['F'])
def shut(R,own,step=4):          # share of the sky each place cannot see, hair counts for part of it
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    V,FF,W=[],[],[];n=0
    for k in G:
        if k=='calle_ojos':continue
        V.append(G[k]['POSITION']);f_=G[k]['F'];f_=f_[(f_<nl).all(1)] if k=='calle_cabeza' else f_;yy=V[-1][f_];f_=f_[(yy[...,1]>1.462).any(1)] if k=='calle_cabeza' and own=='calle_piel' else f_[~((yy[...,1]>1.395)&(np.hypot(yy[...,0],yy[...,2])<.085)).all(1)] if k=='calle_piel' and own=='calle_cabeza' else f_;FF.append(f_+n);n+=len(V[-1]);W.append(np.full(len(f_),.22 if k.startswith('pelo') else 1.))
    I=RayMeshIntersector(trimesh.Trimesh(np.concatenate(V),np.concatenate(FF),process=False));W=np.concatenate(W);A=R[step//2::step,step//2::step];ok=~np.isnan(A[...,0]);X=A[ok][:,:3].astype(float);M=A[ok][:,3:].astype(float);M/=np.linalg.norm(M,axis=1,keepdims=True);acc=np.zeros(len(X));n=96
    for i in range(n):
        z=1-2*(i+.5)/n;ph=i*2.399963;d=np.array([np.sqrt(1-z*z)*np.cos(ph),z,np.sqrt(1-z*z)*np.sin(ph)]);cs=M@d;k=np.where(cs>.05)[0]
        if not len(k):continue
        o=X[k]+M[k]*.0015;t=I.intersects_first(o,np.repeat(d[None],len(k),0));hit=t>=0;v=np.where(hit,W[np.maximum(t,0)],0)
        if hit.any():
            loc=np.zeros(len(k));tri=np.concatenate(FF)[t[hit]];vv=np.concatenate(V);c0=vv[tri].mean(1);loc[hit]=np.linalg.norm(c0-o[hit],axis=1);v*=1-sm(loc,.05,.22)
        acc[k]+=v*cs[k]
    out=np.full(ok.shape,0,np.float32);wg=ok.astype(np.float32);out[ok]=acc/(n/4);out=blur(out,1.1)/np.maximum(blur(wg,1.1),1e-3)
    return cv2.resize(np.clip(out,0,1),(S,S),interpolation=cv2.INTER_CUBIC)
def height(R):          # metres on top of the skin, from where the texel lies: tendons, hollow of the throat, lines of the neck
    X=R[...,:3].astype(float);M=R[...,3:].astype(float);M=M/np.maximum(np.linalg.norm(M,axis=2,keepdims=True),1e-6);h=np.zeros(X.shape[:2]);x=np.abs(X[...,0]);Y=X[...,1]
    A=np.array([.056,1.505,-.012]);Bp=np.array([.011,1.408,.040]);Z=X.copy();Z[...,0]=x;MM=M.copy();MM[...,0]*=np.sign(X[...,0]);D=Bp-A;L=np.linalg.norm(D);D/=L;q=Z-A;t=q@D;q=q-t[...,None]*D;q=q-(q*MM).sum(2,keepdims=True)*MM;d=np.linalg.norm(q,axis=2);t/=L
    h+=.0017*g(d,.0062+.002*(1-t))*sm(t,.02,.30)*(1-sm(t,.93,1.08))*(M[...,2]>-.35);q=Z-np.array([0,1.402,.045]);q=q-(q*MM).sum(2,keepdims=True)*MM;h-=.0009*g(np.linalg.norm(q,axis=2),.014)*sm(M[...,2],.0,.5)
    front=sm(M[...,2],.05,.5)*(np.abs(X[...,0])<.05)
    for y0,k in((1.463,.6),(1.443,.5)):y1=y0+14*x*x*np.sign(1)+.0008*np.sin(X[...,0]*160+y0*900);h-=.00017*k*g(Y-y1,.0016)*front*(1-sm(x,.022,.036))
    return np.nan_to_num(h),np.nan_to_num(X)
def carve(im,R,scale):          # adds the slopes of `height` to a tangent-space picture, +Y up
    h,X=height(R);ok=~np.isnan(R[...,0]);n=im[...,2::-1].astype(np.float32)/127.5-1;hx=np.gradient(h,axis=1);hy=np.gradient(h,axis=0);lu=np.linalg.norm(np.gradient(X,axis=1),axis=2);lv=np.linalg.norm(np.gradient(X,axis=0),axis=2);good=ok&(blur(ok,1.5)>.93)&(lu<.006)&(lv<.006)&(lu>1e-5)&(lv>1e-5)
    sx=np.where(good,np.clip(hx/np.maximum(lu,1e-5),-.6,.6),0)/scale;sy=np.where(good,np.clip(hy/np.maximum(lv,1e-5),-.6,.6),0)/scale;z=np.maximum(n[...,2],.2);n[...,0]-=sx*z;n[...,1]+=sy*z;n/=np.linalg.norm(n,axis=2,keepdims=True);im=im.copy();im[...,2::-1]=np.where((np.abs(sx)+np.abs(sy)>1e-4)[...,None],np.clip((n+1)*127.5+.5,0,255),im[...,2::-1]).astype(np.uint8);return im
i=image('calle_cabeza','n');put(i,carve(pic(i),RH,mat['calle_cabeza']['normalTexture'].get('scale',1)));i=image('calle_piel','n');im=pic(i);put(i,carve(im,raster(B_['POSITION'],B_['NORMAL'],B_['TEXCOORD_0'],B_['F'],im.shape[0]),mat['calle_piel']['normalTexture'].get('scale',1)))
from scipy.spatial import cKDTree
okB=~np.isnan(RB[...,0])&(np.nan_to_num(RB[...,1])>1.34);treeB=cKDTree(RB[okB][:,:3]);okH=~np.isnan(RH[...,0]);yh=np.nan_to_num(RH[...,1],nan=9.);join=np.where(okH&(yh<1.50),1-sm(yh,1.442,1.492),0);dB,iB=treeB.query(RH[join>0][:,:3]);
# the skirt of the head lies over the neck of the body: near the join it takes what the body has there
def like(field,own,s=2.5):          # field of the body picture, as seen from the texels of the head
    f=blur(np.where(okB,field,0),s)/np.maximum(blur(okB,s),1e-3);o=own.astype(np.float32).copy();v=np.zeros(own.shape,np.float32);v[join>0]=f[okB][iB];t=blur(np.where(join>0,1.,0.),6);v=blur(v,6)/np.maximum(t,1e-3);return o*(1-join)+v*join
def ell_(cx,cy,rx,ry):
    a_,b_=np.meshgrid(np.arange(S)+.5,np.arange(S)+.5);return np.exp(-(((a_-cx)/rx)**2+((b_-cy)/ry)**2))
def lay(a,Y):return np.clip((a-.20)*1.2,0,1)
SB=lay(shut(RB,'calle_piel'),0);SH=lay(shut(RH,'calle_cabeza'),0);kh=okH&(yh<1.53);dH,iH=cKDTree(RH[kh][:,:3]).query(RB[okB][:,:3]);t=1-sm(dH,.006,.030);SB[okB]=SB[okB]*(1-t)+SH[kh][iH]*t          # one shade for both layers of the neck
for n,R in(('calle_cabeza',RH),('calle_piel',RB)):
    i=image(n,'m');o=pic(i);a=SB if n=='calle_piel' else SH;ok=blur(~np.isnan(R[...,0]),2)>.02;Y=np.nan_to_num(R[...,1],nan=9.);neck=(1-sm(Y,1.455,1.50))*ok
    if n=='calle_cabeza':
        o[...,1]=np.clip(o[...,1]+neck*22*(o[...,1]<200),0,255);o[...,1]=np.clip(like(pic(image('calle_piel','m'))[...,1],o[...,1]),0,255)          # the neck shines less than the nose and the forehead
        px=np.arange(S)+.5;X,Yp=np.meshgrid(px,px);lipl=ell_(512,410,95,9)+.0;nos=np.clip(1.4*(ell_(497,329,13,11)+ell_(527,329,13,11)),0,1);crease_=ell_(383,158,58,7)+ell_(641,158,58,7);under=sm(-np.nan_to_num(R[...,4]),.22,.62);low=1-sm(Y,1.468,1.496);ears=(np.abs(X-512)>300)*(Yp<440)*.45;a=a*blur(np.clip(np.maximum.reduce([.45*lipl,nos,.6*crease_,under*(Yp>420)*(Yp<606),low*(Yp<606),ears,(Yp>606)*.6]),0,1),2.5)          # the open face carries no baked shade
        lids=blur((((np.abs(X-512)>85)&(np.abs(X-512)<192)&(Yp>156)&(Yp<211))).astype(np.float32),3);a=a*(1-lids)+np.minimum(a,.22)*lids;b0=(X>.258*S)&(X<.420*S)&(Yp>.804*S)&(Yp<.844*S);a=np.where(b0,np.where(X<.300*S,1,.2+.8*sm(Yp/S,.822,.832)),a);b1=(X>.262*S)&(X<.344*S)&(Yp>.844*S)&(Yp<.880*S);a=np.where(b1,.12,a);ok=np.maximum(ok,b0|b1)
    a=a*(.35+.65*sm(np.nan_to_num(R[...,1],nan=9.),1.33,1.40)) if n=='calle_piel' else a;skin=ok&(o[...,0]<40);o[...,0]=np.where(skin,a*255,o[...,0]);put(i,o,92);mat[n]['pbrMetallicRoughness']['metallicFactor']=0.;print(n,'shade: mean %.2f most %.2f'%(a[ok].mean(),a[ok].max()))
# ------------------------------------------------------------------------------------------------ base colour of the head
i=image('calle_cabeza','b');old=pic(i)[...,:3][...,::-1].astype(np.float32);px=np.arange(S)+.5;X,Y=np.meshgrid(px,px);x3,y3,z3=[np.nan_to_num(RH[...,k],nan=0.) for k in range(3)];ell=lambda cx,cy,rx,ry:np.exp(-(((X-cx)/rx)**2+((Y-cy)/ry)**2));two=lambda cx,cy,rx,ry:ell(cx,cy,rx,ry)+ell(1024-cx,cy,rx,ry)
noise=lambda k,s=S:cv2.resize(rng.random((k,k)).astype(np.float32),(s,s),interpolation=cv2.INTER_CUBIC)-.5
body=np.array([227.,185.,166.]);bodyPic=pic(image('calle_piel','b'))[...,:3][...,::-1].astype(np.float32);bodyPic=cv2.resize(bodyPic,(S,S),interpolation=cv2.INTER_AREA);face=np.array([245.,203.,184.]);down=(1-sm(y3,1.445,1.505))[...,None]*(y3>0)[...,None];down=blur(down[...,0],4)[...,None];tone=face*(1-down)+body*down
red=.26*two(330,295,90,62)+.20*ell(512,305,60,34)+.42*ell(512,322,26,18)+.12*ell(512,480,50,24)+.22*two(155,270,38,120)          # where blood shows: cheeks, across and at the end of the nose, chin, ears, under the eyes
yel=.12*ell(512,100,230,40);dark=np.zeros((S,S))
mott=.55*noise(26)+.30*noise(70)+.25*noise(190)+.22*noise(520);patch=.6*noise(9)+.4*noise(20);col=tone*(1-(red*(1+.5*patch))[...,None]*np.array([.035,.185,.165]));col*=1-yel[...,None]*np.array([.0,.02,.075]);col*=1-dark[...,None]*np.array([.75,.95,.75]);col*=1+(mott*.030)[...,None]*np.array([.15,1.,.9])          # small changes of tone, only towards pink or away from it
fr=np.zeros((S*2,S*2),np.float32)
for _ in range(170):
    u=512+rng.normal(0,118);v_=290+rng.normal(0,26)-18*np.exp(-((u-512)/60)**2)
    if 205<u<820 and 215<v_<352:cv2.circle(fr,(int(u*2),int(v_*2)),int(rng.integers(1,3)),float(rng.uniform(.25,1)),-1,cv2.LINE_AA)
fr=cv2.resize(blur(fr,1.1),(S,S),interpolation=cv2.INTER_AREA);col*=1-(fr*.20)[...,None]*np.array([.55,1.,1.15])
# what stays of the old picture: scalp and hairline, inside of the ears, nostrils, lids and sockets, and all that is not the face
lum=old.mean(2);chroma=old[...,0]-old[...,1];hair=(chroma>52)&(Y<460)&((Y<100)|(X<205)|(X>819));keepM=blur(cv2.dilate(hair.astype(np.uint8),np.ones((5,5))),2.5)
keepM=np.maximum(keepM,np.clip(two(497,329,11,10)*1.6,0,1));eye=np.zeros((S,S),np.uint8)
pts=np.array([[322,177],[345,166],[372,160],[398,159],[413,164],[424,178],[433,196],[436,203],[424,203],[398,207],[375,206],[350,198]],np.int32);cv2.fillPoly(eye,[pts],1);cv2.fillPoly(eye,[np.c_[1023-pts[:,0],pts[:,1]]],1);keepM=np.maximum(keepM,blur(eye,1.6)*0);lidc=blur(eye,2.2);ear=np.clip(two(160,265,30,135)**.5*1.3-.35,0,1)*.60;keepM=np.maximum(keepM,ear);keepM=np.where(Y>606,1,keepM);tear=.30*two(452,207,9,8);col*=1-tear[...,None]*np.array([.05,.35,.30])
# ear pictures that lie lower down, the lid line, the back of the neck
col=col*(1-lidc[...,None]*np.array([.07,.17,.18]));kp=keepM[...,None];new=col*(1-kp)+old*kp;lowskin=(Y>606)&(X<432)&~((X<258)&(Y>612)&(Y<866));ok=lowskin&(old[...,0]>150)&(chroma<75);lf=blur(np.where(ok,1,0),6)
f3=np.dstack([blur(np.where(ok,old[...,k],0),14)/np.maximum(blur(np.where(ok,1,0),14),1e-3) for k in range(3)]);neckB=(Y>892)&ok;new=np.where(neckB[...,None],body*(1+(mott*.05)[...,None]),new);new=np.where((ok&~neckB)[...,None],new*(face/np.maximum(f3,1))**.5,new)
J_=np.dstack([like(bodyPic[...,k],new[...,k],3.) for k in range(3)]);new=np.where((join>0)[...,None],J_*(1+(mott*.03*join)[...,None]),new)
# lips: shape from the old picture, soft edge, creases, less paint
lip=np.zeros((S,S),np.uint8);up=np.array([[424,417],[450,406],[470,394],[487,380],[496,376.5],[504,377.5],[512,380.5],[520,377.5],[528,376.5],[537,380],[554,394],[574,406],[600,417],[585,423],[560,431],[535,434.5],[512,435],[489,434.5],[464,431],[439,423]]);cv2.fillPoly(lip,[np.round(up*16).astype(np.int32)],1,shift=4);ls=np.clip(blur(lip,2.3),0,1);inner=np.interp(px,[424,440,470,500,512,524,554,584,600],[418,417,409,403,404,403,409,417,418]);dl=Y-inner[None,:]
crease=cv2.resize(rng.random((3,90)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC);cr=cv2.resize(rng.random((2,72)).astype(np.float32),(200,80),interpolation=cv2.INTER_CUBIC);cc=np.full((S,S),.5,np.float32);cc[362:442,412:612]=cr
lc=np.where((dl<0)[...,None],np.array([199.,122.,118.]),np.array([214.,139.,132.]));t=blur(sm(dl,-3,3),1);lc=np.array([197.,121.,117.])*(1-t[...,None])+np.array([213.,139.,131.])*t[...,None];lc=lc*(1+(.085*(cc-.5)+.05*mott)[...,None]);lc=lc*(1+.07*ell(512,421,45,7)[...,None]);seam=np.exp(-(np.abs(dl)/2.2)**1.6)*(1-sm(np.abs(X-512),74,90));k=(ls*.86)[...,None];new=new*(1-k)+lc*k;new*=1-(seam*.62)[...,None]*np.array([.75,1,.95]);new*=1-(.10*two(420,418,9,6)+.06*ell(512,447,60,9))[...,None]*np.array([.7,1,1])
# eyebrows: hairs along the old line
Q=4;br=np.zeros((90*Q,190*Q),np.float32);x0,y0=290,95;ln=np.interp;sx=np.array([314,330,355,385,415,440,463]);top=np.array([136,132,128.5,126.8,127.5,130.5,136]);bot=np.array([137.5,134.5,132.5,132.5,135.5,140.5,143])
for n,al in((210,.50),(70,.85)):
    for _ in range(n):
        u=314+149*rng.beta(1.25,1.05);t=rng.random();a,c_=np.interp(u,sx,top),np.interp(u,sx,bot);v=c_+(a-c_)*t;s=(u-314)/149;ang=np.interp(s,[0,.35,.7,.88,1],[.10,.20,.42,.85,1.25])+rng.normal(0,.10)+(.5-t)*.35;L=np.interp(s,[0,.5,1],[7,10,8.5])*rng.uniform(.7,1.15);fade=min(1,np.interp(s,[0,.06,.80,1],[.35,1,1,.30]));p=[]
        for q_ in np.linspace(0,1,7):an=ang*(1-.45*q_);p.append(((u-x0-L*q_*np.cos(an))*Q,(v-y0+1-L*q_*np.sin(an))*Q))
        l=np.zeros_like(br,np.uint8);cv2.polylines(l,[np.array(p,np.int32)],False,255,2 if rng.random()<.6 else 3,cv2.LINE_AA);br=np.maximum(br,0)+l/255.*al*fade*(1-br)
br=cv2.resize(br,(190,90),interpolation=cv2.INTER_AREA);A=np.zeros((S,S),np.float32);A[95:185,290:480]=br;A=np.maximum(A,A[:,::-1]);A=np.clip(blur(A,2.0)*1.6,0,.66)*sm(np.abs(X-512),38,56);under=blur(A,5)*.35;new=new*(1-(np.clip(under,0,.3))[...,None]*np.array([.35,.5,.45]));new=new*(1-(A*.86)[...,None])+np.array([84.,55.,49.])*(A*.86)[...,None]
# the lid line and the lashes: v runs across the band; a thin soft brown line at the edge of the lid, then skin
u0,u1,v0,v1=int(.262*S),int(.418*S),int(.806*S),int(.842*S);vv=(Y[v0:v1,u0:u1]/S-.810)/.026;kk=sm(vv,.26,.60)[...,None];sk=np.array([214.,158.,142.])*(1-.18*sm(vv,.2,.6))[...,None];new[v0:v1,u0:u1]=sk*(1-kk)+np.array([46.,31.,29.])*kk;z=X[v0:v1,u0:u1]<.300*S;t=np.clip(1-(Y[v0:v1,u0:u1]/S-.814)/.020,0,1)[...,None];new[v0:v1,u0:u1]=np.where(z[...,None],np.array([34.,24.,23.])*(1-t)+np.array([74.,52.,48.])*t,new[v0:v1,u0:u1])
b1=(X>.262*S)&(X<.344*S)&(Y>.8445*S)&(Y<.880*S);k=sm(Y,884,889)[...,None]*.75;new=np.where(b1[...,None],np.array([228.,176.,156.])*(1-k)+np.array([60.,40.,37.])*k,new)          # the skin of the lids
put(i,np.clip(new+.5,0,255).astype(np.uint8)[...,::-1],95);cv2.imwrite('/tmp/cara_base.png',np.clip(new,0,255).astype(np.uint8)[...,::-1])
# ------------------------------------------------------------------------------------------------ thin strands: closed along their length, soft across, so that the cut-out does not break them into dots
for n in('pelo_flequillo','pelo_alfa'):
    i=image(n,'b');im=pic(i);a=im[...,3].astype(np.float32)/255;s=cv2.GaussianBlur(a,(1,0) if 0 else (5,25),sigmaX=1.05,sigmaY=4.5);a2=np.maximum(s,cv2.GaussianBlur(a,(3,9),sigmaX=.6,sigmaY=1.6)*.96);t=np.quantile(a2,1-(a>.5).mean());a2=np.clip((a2-t)*1.15+.5,0,1);im[...,3]=(a2*255+.5).astype(np.uint8);put(i,im)
# ------------------------------------------------------------------------------------------------ write
def store(idx,arr,ty,ct):ac=j['accessors'][idx];ac['count']=len(arr);VW[ac['bufferView']]=arr.astype({5126:'<f4',5121:'u1',5123:'<u2'}[ct]).tobytes();ac['componentType']=ct;ac.pop('byteOffset',None)
for n,D in(('calle_cabeza',H),('calle_ojos',E)):
    a=PR[n]['attributes'];store(a['POSITION'],D['POSITION'],'VEC3',5126);ac=j['accessors'][a['POSITION']];ac['min']=D['POSITION'].astype('f4').min(0).tolist();ac['max']=D['POSITION'].astype('f4').max(0).tolist()
    if n=='calle_cabeza':store(a['NORMAL'],N,'',5126);store(a['TEXCOORD_0'],U,'',5126);store(a['JOINTS_0'],Jn,'',5121);store(a['WEIGHTS_0'],Wn,'',5126);store(PR[n]['indices'],F2.reshape(-1),'',5123)
B=bytearray()
for v,d in zip(j['bufferViews'],VW):
    while len(B)%4:B.append(0)
    v['byteOffset']=len(B);v['byteLength']=len(d);B+=d
while len(B)%4:B.append(0)
j['buffers'][0]['byteLength']=len(B);j.setdefault('extras',{})['cara']=1;t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4);open(dst,'wb').write(b'glTF'+struct.pack('<II',2,28+len(t)+len(B))+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',len(B))+b'BIN\0'+bytes(B));print(dst,len(B)>>10,'KB')
