import bpy,sys,os,math,numpy as np;from field import *
LOD=int(os.environ.get('LOD','0'))
from scipy.spatial import cKDTree
for q in list(bpy.data.objects):bpy.data.objects.remove(q)
D=np.load('hi.npz');v,f=D['v'].astype(float),D['f']
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
MATS={};PARTS={}                                                        # part -> list of (P,F,N,mat)
UVS={}
def add(part,P,F,N,mat,mirror=False,uv=None):
    P=np.asarray(P,float);F=np.asarray(F,int)
    if len(F)==0:return
    if N is None:
        N=np.zeros_like(P);c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
        for k in range(3):np.add.at(N,F[:,k],c)
    N=nrm(np.asarray(N,float));PARTS.setdefault(part,[]).append((P,F,N,mat));
    if uv is not None:UVS[(part,len(PARTS[part])-1)]=np.asarray(uv,float)
    if mirror:s=np.array([1,-1,1.]);PARTS[part].append((P*s,F[:,::-1],N*s,mat))
# ---- half shell: cut at the middle, reduced, back on the surface
def cut(P,F,val,L=None,mask=None):
    """split triangles along val=0 (bisected on the surface); returns P,F and the side of each triangle (True = val<0)"""
    d=val(P);d=np.where(np.abs(d)<2.5e-4,0,d);s=np.sign(d);P=list(P);E={};O=[];S=[];Lo=[]
    def mid(a,b):
        k=(a,b) if a<b else (b,a)
        if k not in E:
            p,q=np.array(P[k[0]]),np.array(P[k[1]]);u,w=0.,1.;sp_=s[k[0]]
            for _ in range(9):
                m=(u+w)/2;x=val((p+(q-p)*m)[None])[0]
                if np.sign(x)==sp_:u=m
                else:w=m
            P.append(p+(q-p)*(u+w)/2);E[k]=len(P)-1
        return E[k]
    for i,t in enumerate(F):
        a=s[t];l=L[i] if L is not None else 0
        if mask is not None and not mask[i]:O.append(tuple(t));S.append(a.sum()<0);Lo.append(l);continue
        if (a>=0).all() or (a<=0).all():O.append(tuple(t));S.append(a.sum()<0);Lo.append(l);continue
        if (a==0).any():
            j=int(np.flatnonzero(a==0)[0]);A,B,C=t[j],t[(j+1)%3],t[(j+2)%3];m=mid(B,C);O+=[(A,B,m),(A,m,C)];S+=[s[B]<0,s[C]<0];Lo+=[l,l];continue
        j=int(np.flatnonzero(np.array([a[k]*a[(k+1)%3]<0 and a[k]*a[(k+2)%3]<0 for k in range(3)]))[0]);A,B,C=t[j],t[(j+1)%3],t[(j+2)%3];m1,m2=mid(A,B),mid(A,C);O+=[(A,m1,m2),(m1,B,C),(m1,C,m2)];S+=[s[A]<0,s[B]<0,s[B]<0];Lo+=[l]*3
    return np.array(P),np.array(O),np.array(S),np.array(Lo)
def compact(P,F):
    u,i=np.unique(F,return_inverse=True);return P[u],i.reshape(-1,3),u
v,f,s,_=cut(v,f,lambda p:-p[:,1]);f=f[s];v,f,_=compact(v,f)
me=bpy.data.meshes.new('b');me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o)
g=o.vertex_groups.new(name='w');im=np.clip(1.0*(v[:,0]>1.95)*(v[:,2]>.2)+.8*(v[:,0]<-2.0)+.5*(np.abs(v[:,2]-.93)<.06)+.6*(np.abs(arch(*v.T))<.03),0,1)
for q in range(11):
    k=np.flatnonzero(np.round(im*10)==q)
    if len(k):g.add(k.tolist(),1-q*.07,'REPLACE')
m=o.modifiers.new('d','DECIMATE');m.ratio=(1500 if LOD else 5200)/len(f);m.vertex_group='w';m.use_collapse_triangulate=True
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();P=np.array([q.co[:] for q in e.vertices]);Fa=np.array([q.vertices[:] for q in e.polygons]);bpy.data.objects.remove(o)
edge=P[:,1]<1e-3;P=snap(F,P,3);P[edge,1]=0
# ---- materials drawn on the surface
AB=lambda p:np.abs(p[:,1])
oncab=lambda p:.016-lower(*p.T)
canopy=lambda p:np.maximum.reduce([oncab(p),AB(p)-Wc(p[:,0],np.minimum(p[:,2],roof(p[:,0])))+.070,-(p[:,0]+1.97)])
canglass=lambda p:np.maximum.reduce([canopy(p)+.026,.018-lower(*p.T)+.02])
sidew=lambda p:np.maximum.reduce([oncab(p),p[:,2]-roof(p[:,0])+.088,-(AB(p)-Wc(p[:,0],p[:,2])+.030),-(p[:,0]+1.52)])
sideglass=lambda p:np.maximum.reduce([sidew(p)+.014,np.where(np.abs(p[:,0]+.50)<.3,.030-np.abs(p[:,0]+.50),-1)])
zlf=lambda a:.560+.120*ss(.30,.95,a)
lampH=lambda p:np.maximum.reduce([np.abs(p[:,2]-zlf(AB(p)))-.012-.026*ss(.38,.62,AB(p)),AB(p)-.90,1.62-p[:,0],-(grad(F,p)@np.array([1,0,.0]))+.12])
led1=lambda p:np.maximum(np.abs(p[:,2]-zlf(AB(p))-.018*ss(.38,.62,AB(p)))-.0065,np.maximum(AB(p)-.875,1.66-p[:,0]))
led2=lambda p:np.maximum.reduce([np.abs(p[:,2]-zlf(AB(p))+.016)-.0055,.60-AB(p),AB(p)-.85])
tailH=lambda p:np.maximum.reduce([np.abs(p[:,2]-.738+.02*(AB(p)/.9)**2)-.036,p[:,0]+1.98])
tailL=lambda p:np.maximum.reduce([np.abs(p[:,2]-.738+.02*(AB(p)/.9)**2)-.010,p[:,0]+2.0])
def low(p):
    x,y,z=p.T;mid=ss(-1.05,-.85,x)*ss(1.12,.92,x);return z-(.205+.030*mid+.035*ss(-1.85,-2.1,x)*0+.0*x)-.165*ss(-1.95,-2.2,x)*ss(.90,.72,np.abs(y))
inarch=lambda p:arch(*p.T)-.0045
inint=lambda p:np.maximum(np.minimum(intake(*p.T),rear(*p.T))-.004,shell(*p.T)*0-1)
lab=np.zeros(len(Fa),int);names=['auto_pintura']
def paintm(vals,mat,only,big=0):                                        # several smooth limits, each cut on its own: thin strips stay whole
    global P,Fa,lab
    for v_ in vals:
        q=np.max([np.min(u(P)[Fa],axis=1) for u in vals if u is not v_],0);P,Fa,_,lab=cut(P,Fa,v_,lab,(q<.012)&np.isin(lab,[i for i,n in enumerate(names) if n in only]))
    c=P[Fa].mean(1);w=np.max([v_(c) for v_ in vals],0)<0;w&=np.isin(lab,[i for i,n in enumerate(names) if n in only])
    if big:
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
        k=np.flatnonzero(w);q=Fa[k];n_=len(P);A=coo_matrix((np.ones(3*len(k)),(np.repeat(np.arange(len(k)),3),q.ravel())),(len(k),n_));_,l=cc(A@A.T);ar=np.bincount(l,np.linalg.norm(np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]),axis=1)/2);w[k[~np.isin(l,np.argsort(ar)[-big:])]]=False
    names.append(mat);lab=np.where(w,len(names)-1,lab)
def paint(val,mat,only=None):
    global P,Fa,lab
    P,Fa,s,lab=cut(P,Fa,val,lab,None if only is None else np.isin(lab,[i for i,n in enumerate(names) if n in only]));names.append(mat);k=len(names)-1;w=s if only is None else s&np.isin(lab,[i for i,n in enumerate(names) if n in only]);lab=np.where(w,k,lab)
paint(low,'auto_mate');paintm([oncab,lambda p:AB(p)-Wc(p[:,0],np.minimum(p[:,2],roof(p[:,0])))+.070,lambda p:-(p[:,0]+1.97)],'auto_negro',('auto_pintura',),1);paint(canglass,'auto_vidrio',('auto_negro',));paint(lambda p:np.maximum(p[:,0]-.30,-p[:,0]-.95),'auto_negro',('auto_vidrio',));paint(lambda p:.30-p[:,0],'auto_parabrisas',('auto_vidrio',))
paintm([oncab,lambda p:p[:,2]-roof(p[:,0])+.088,lambda p:-(AB(p)-Wc(p[:,0],p[:,2])+.030),lambda p:-(p[:,0]+1.50),lambda p:p[:,0]-1.0],'auto_negro',('auto_pintura',),1);paint(sideglass,'auto_vidrio',('auto_negro',))
up_=lambda p:p[:,2]-zlf(AB(p));hh=lambda p:.022+.022*ss(.38,.62,AB(p));fr_=lambda p:1.70-p[:,0]
paintm([lambda p:up_(p)-hh(p),lambda p:-up_(p)-hh(p),lambda p:AB(p)-.90,fr_],'auto_negro',('auto_pintura',),1)
l1=lambda p:up_(p)-.018*ss(.38,.62,AB(p));paintm([lambda p:l1(p)-.0095,lambda p:-l1(p)-.0085,lambda p:AB(p)-.875,lambda p:1.73-p[:,0]],'auto_led',('auto_negro',))
paintm([lambda p:up_(p)+.0105,lambda p:-up_(p)-.0255,lambda p:.60-AB(p),lambda p:AB(p)-.855,lambda p:1.73-p[:,0]],'auto_led',('auto_negro',))
zt=lambda p:p[:,2]-.738+.02*(AB(p)/.9)**2
paintm([lambda p:zt(p)-.036,lambda p:-zt(p)-.036,lambda p:p[:,0]+1.98],'auto_negro',('auto_pintura',),1);paintm([lambda p:zt(p)-.015,lambda p:-zt(p)-.015,lambda p:p[:,0]+2.0],'auto_led_rojo',('auto_negro',));paint(inint,'auto_mate');paint(inarch,'auto_mate')
tz=lambda z:np.clip((.90-z)/.655,0,1)
xdf=lambda z:np.where(z>.90,.91,.86-.10*tz(z)**2+.05*(1-tz(z)));xdr=lambda z:-.50-.10*np.sin(tz(z)*2.6)-.02*tz(z);G_=.0055
pn=('auto_pintura',);bz=lambda p:np.maximum(.247-p[:,2],p[:,2]-.91);sy=lambda p:.60-p[:,1]
xd1=lambda z:.86-.10*tz(z)**2+.05*(1-tz(z))                               # shut lines are cut into the paint itself
paintm([lambda p:p[:,0]-xd1(p[:,2])-G_,lambda p:xd1(p[:,2])-G_-p[:,0],bz,sy],'auto_linea',pn)
paintm([lambda p:p[:,0]-xdr(p[:,2])-G_,lambda p:xdr(p[:,2])-G_-p[:,0],bz,sy],'auto_linea',pn)
paintm([lambda p:p[:,2]-.252-.005,lambda p:.252-.005-p[:,2],lambda p:p[:,0]-xd1(p[:,2]),lambda p:xdr(p[:,2])-p[:,0],sy],'auto_linea',pn)
hu=lambda x:(x-.98)/1.07;hyl=lambda x:.60+.10*np.sin(np.clip(hu(x),0,1)*2.2)-.06*np.clip(hu(x),0,1)**3
paintm([lambda p:p[:,1]-hyl(p[:,0])-G_,lambda p:hyl(p[:,0])-G_-p[:,1],lambda p:.985-p[:,0],lambda p:p[:,0]-2.05,lambda p:.55-p[:,2]],'auto_linea',pn)
hfx=lambda y:2.05+.035*(1-np.minimum(y/.62,1)**2);paintm([lambda p:p[:,0]-hfx(p[:,1])-G_,lambda p:hfx(p[:,1])-G_-p[:,0],lambda p:p[:,1]-.622,lambda p:.55-p[:,2]],'auto_linea',pn)
tfx=lambda y:-1.985-.02*(1-np.minimum(y/.66,1)**2);paintm([lambda p:p[:,0]-tfx(p[:,1])-.005,lambda p:tfx(p[:,1])-.005-p[:,0],lambda p:p[:,1]-.66,lambda p:.70-p[:,2]],'auto_linea',pn)
D_=[lambda p:p[:,0]-xdf(p[:,2]),lambda p:xdr(p[:,2])-p[:,0],lambda p:.252-p[:,2],lambda p:p[:,2]-roof(p[:,0])+.088]
for v_ in D_:
    q=np.max([np.min(u(P)[Fa],axis=1) for u in D_ if u is not v_],0);P,Fa,_,lab=cut(P,Fa,v_,lab,(q<.012)&(P[Fa][:,:,1].min(1)>.55))
c=P[Fa].mean(1);door=(np.max([v_(c) for v_ in D_],0)<0)&(c[:,1]>.55)
N=nrm(grad(F,P));GL=('auto_vidrio','auto_parabrisas')
def emit(k,mt,part,left,right,inner=False):
    if not k.any() or (LOD and inner):return
    p,q,u=compact(P,Fa[k]);n=N[u]
    if mt in GL:p=p-n*.003
    c=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]]);q=np.where(((c*n[q[:,0]]).sum(1)>=0)[:,None],q,q[:,::-1])
    if inner:p=p-n*.022;q=q[:,::-1];n=-n
    s_=np.array([1,-1,1.])
    if left:add(part,p,q,n,mt)
    if right:add('Carroceria' if not inner else 'Interior',p*s_,q[:,::-1],n*s_,mt)
for i,mt in enumerate(names):
    emit((lab==i)&~door,mt,'Carroceria',True,True);emit((lab==i)&door,mt,'Puerta',True,False);emit((lab==i)&door,mt,'Carroceria',False,True)
# the inside of the cabin: headliner and pillars, seen from the seats
c=P[Fa].mean(1);gl=np.isin(lab,[i for i,n in enumerate(names) if n in GL]);cabn=(oncab(c)<.004)&~gl
emit(cabn&~door,'auto_cielo','Interior',True,True,True);emit(cabn&door,'auto_cielo','Puerta',True,False,True);emit(cabn&door,'auto_cielo','Interior',False,True,True)
print('shell',sum(len(x[1]) for x in PARTS['Carroceria']))
# ---- helpers
def onsurf(p,d,fn=F):                                                   # walk from p along d to the surface
    p=np.array(p,float);d=np.array(d,float);t=np.zeros(len(p));lo=None
    st=np.linspace(0,1.3,520);best=np.full(len(p),np.nan);prev=fn(*(p).T)
    for a,b in zip(st[:-1],st[1:]):
        cur=fn(*(p+d*b).T);hit=np.isnan(best)&(prev>0)&(cur<=0);best[hit]=(a+(b-a)*prev/(prev-cur+1e-12))[hit];prev=cur
    return p+d*best[:,None]
def ribbon(part,C,w,mat,off=.0032,mirror=True,closed=False):
    ok=~np.isnan(C).any(1);C=C[ok];n=nrm(grad(F,C));t=nrm(np.gradient(C,axis=0));s=nrm(np.cross(n,t));A=C+s*w/2+n*off;B=C-s*w/2+n*off;P_=np.r_[A,B];m=len(C);F_=[]
    for i in range(m-1):F_+=[(i,m+i,m+i+1),(i,m+i+1,i+1)]
    F_=np.array(F_);c=np.cross(P_[F_[:,1]]-P_[F_[:,0]],P_[F_[:,2]]-P_[F_[:,0]]);F_=np.where(((c*np.r_[n,n][F_[:,0]]).sum(1)>0)[:,None],F_,F_[:,::-1]);add(part,P_,F_,np.r_[n,n],mat,mirror)
def side(x,z):x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));return onsurf(np.stack([x,0*x+1.15,z],1),np.tile([0,-1.,0],(len(x),1)))
def above(x,y):x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));return onsurf(np.stack([x,y,0*x+1.4],1),np.tile([0,0,-1.],(len(x),1)))
t=np.linspace(0,1,26)
def twin(C,w,mt,off=.0032):                                            # left copy goes with the door, right copy stays on the body
    ribbon('Puerta',C,w,mt,off,False);p,q,n_,m_=PARTS['Puerta'][-1];s_=np.array([1,-1,1.]);add('Carroceria',p*s_,q[:,::-1],n_*s_,m_)
hdl=side(np.linspace(-.40,-.19,10),.735+0*np.linspace(0,1,10));twin(hdl,.020,'auto_negro',.0034);twin(hdl[1:-1],.007,'auto_led_teal',.0048)
sx=np.linspace(-.88,.95,40);ribbon('Carroceria',side(sx,.222+0*sx),.016,'auto_led_teal',.0042)    # light line in the sill
q=np.linspace(0,1,12);ribbon('Carroceria',side(1.02+.09*q,.62+.02*q),.030,'auto_negro',.0034)     # side marker / camera
# ---- lathe and boxes
def lathe(prof,n,cx,cz,y0,sgn=1):                                      # prof: (radius, y) ; axis along y
    pr=np.array(prof,float);a=np.linspace(0,2*np.pi,n,endpoint=False);P_=np.array([[cx+r*np.cos(u),y0+sgn*y,cz+r*np.sin(u)] for r,y in pr for u in a]);F_=[]
    for i in range(len(pr)-1):
        for j in range(n):k=(j+1)%n;F_+=[(i*n+j,i*n+k,(i+1)*n+k),(i*n+j,(i+1)*n+k,(i+1)*n+j)]
    return P_,np.array(F_)
def orient(P_,F_,c):
    k=np.cross(P_[F_[:,1]]-P_[F_[:,0]],P_[F_[:,2]]-P_[F_[:,0]]);return F_ if ((k*(P_[F_].mean(1)-c)).sum(1)).mean()>0 else F_[:,::-1]
def split(P_,F_):return P_[F_].reshape(-1,3),np.arange(3*len(F_)).reshape(-1,3)
def box(c,s,rot=0,bev=.0):
    c=np.array(c);s=np.array(s)/2;b=min(bev,*(s*.9));V_=[];
    import itertools
    for ax in range(3):
        for sg in(-1,1):
            for u,w in((-1,-1),(1,-1),(1,1),(-1,1)):
                p=np.zeros(3);p[ax]=sg*s[ax];p[(ax+1)%3]=u*(s[(ax+1)%3]-b);p[(ax+2)%3]=w*(s[(ax+2)%3]-b);V_.append(p)
    from scipy.spatial import ConvexHull
    V_=np.array(V_);H=ConvexHull(V_);T_=H.simplices;cr=np.cross(V_[T_[:,1]]-V_[T_[:,0]],V_[T_[:,2]]-V_[T_[:,0]]);T_=np.where(((cr*V_[T_[:,0]]).sum(1)>0)[:,None],T_,T_[:,::-1]);a=math.radians(rot);R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);p,q=split(V_@R.T+c,T_);return p,q
# ---- wheels, one part each (they will turn and steer)
def wheel(name,x,sg):
    y0=sg*.835;Q=[]
    def A(prof,n,mat,flip=1):
        p,q=lathe(prof,n,0,0,0,sg);n_=np.zeros_like(p);cr=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]])
        d=np.array(prof);tn=np.gradient(d,axis=0);on=np.stack([-tn[:,1],tn[:,0]],1)*flip;aa=np.linspace(0,2*np.pi,n,endpoint=False);n_=np.array([[r*np.cos(u),sg*y,r*np.sin(u)] for r,y in on for u in aa]);q=np.where(((cr*n_[q[:,0]]).sum(1)>0)[:,None],q,q[:,::-1]);Q.append((p,q,n_,mat))
    R=RW
    A([(.262,-.125),(.292,-.133),(.325,-.130),(.345,-.118),(R,-.095),(R,-.050),(R-.006,-.047),(R-.006,-.041),(R,-.038),(R,.0),(R-.006,.003),(R-.006,.009),(R,.012),(R,.055),(R,.092),(.346,.116),(.326,.128),(.294,.131),(.266,.122)][::-1],56,'auto_goma')
    A([(.266,.122),(.272,.124),(.270,.112),(.258,.104),(.250,.060),(.246,-.02),(.250,-.12)],56,'auto_llanta',-1 if False else 1)
    A([(.06,.018),(.185,.018),(.185,.004),(.06,.004)],40,'auto_disco')
    # caliper
    a=np.radians(np.linspace(20,72,8));C=[]
    for r,yy in((.125,.045),(.205,.045),(.205,-.02),(.125,-.02)):C.append(np.stack([-r*np.cos(a),0*a+sg*yy,r*np.sin(a)],1))
    P_=np.concatenate(C);F_=[];m=8
    for k in range(4):
        for i in range(m-1):u,w=k*m,((k+1)%4)*m;F_+=[(u+i,u+i+1,w+i+1),(u+i,w+i+1,w+i)]
    F_=np.array(F_+[(0,m,2*m),(0,2*m,3*m),(m-1,2*m-1,3*m-1),(m-1,3*m-1,4*m-1)]);p,q=split(P_,F_);cen=P_.mean(0);cr=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]]);q=np.where(((cr*(p[q].mean(1)-cen)).sum(1)>0)[:,None],q,q[:,::-1]);cal=(p,q,None,'auto_led_teal_mate')
    # seven aero blades with a bright machined face, dark recess between
    for i in range(7):
        a0=2*np.pi*i/7;rr=np.linspace(.050,.262,9);tw=.34*((rr-.05)/.21)**1.4*sg;hw=np.interp(rr,[.05,.10,.20,.262],[.34,.25,.27,.31]);yy=np.interp(rr,[.05,.12,.22,.262],[.070,.072,.092,.108])
        rows=[]
        for u,dy in((-1,-.022),(-.93,0),(-.12,.004),(-.05,-.004),(.05,-.004),(.12,.004),(.93,0),(1,-.022)):
            an=a0+tw+hw*u;rows.append(np.stack([rr*np.cos(an),sg*(yy+dy),rr*np.sin(an)],1))
        P_=np.concatenate(rows);F_=[];n=9
        for k in range(7):
            for j in range(n-1):F_+=[(k*n+j,k*n+j+1,(k+1)*n+j+1),(k*n+j,(k+1)*n+j+1,(k+1)*n+j)]
        F_=np.array(F_);lb=np.repeat(np.arange(7),2*(n-1))
        for mt,k in(('auto_llanta',np.isin(lb,(1,5))),('auto_negro',np.isin(lb,(0,2,3,4,6)))):
            p,q,_=compact(P_,F_[k]);cr=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]]);q=q if cr[:,1].mean()*sg>0 else q[:,::-1];Q.append((p,q,None,mt))
    A([(.0,.082),(.030,.082),(.044,.078),(.052,.060)][::-1],24,'auto_negro');h6=[]
    A([(.0,.0835),(.016,.0835)][::-1],6,'auto_led_teal')
    A([(.05,-.06),(.25,-.06)],24,'auto_mate')
    for p,q,n_,mt in Q:add(name,p,q,n_,mt)
    add('Freno'+name[5:],cal[0],cal[1],None,'auto_teal');ORG[name]=ORG['Freno'+name[5:]]=(x,y0,RW)
ORG={}
for nm,x,sg in(('RuedaDI',XF,1),('RuedaDD',XF,-1),('RuedaTI',XR,1),('RuedaTD',XR,-1)):wheel(nm,x,sg)
# ---- mirrors: slim pods on a blade
def ell(c,r,n=14,m=9,p=2.4):
    P_=[];
    for i in range(m+1):
        th=math.pi*i/m
        for j in range(n):ph=2*math.pi*j/n;e=lambda q:math.copysign(abs(q)**(2/p),q);P_.append([c[0]+r[0]*e(math.sin(th)*math.cos(ph)),c[1]+r[1]*e(math.sin(th)*math.sin(ph)),c[2]+r[2]*e(math.cos(th))])
    F_=[]
    for i in range(m):
        for j in range(n):k=(j+1)%n;F_+=[(i*n+j,(i+1)*n+j,(i+1)*n+k),(i*n+j,(i+1)*n+k,i*n+k)]
    return np.array(P_),np.array(F_)
p,q=ell((.60,.962,.947),(.080,.104,.052));add('Carroceria',p,q,None,'auto_pintura',True);p,q=ell((.541,.962,.947),(.028,.092,.042));add('Carroceria',p,q,None,'auto_negro',True)
def mirror_uv(tx,tz):return np.stack([.5+np.asarray(tx)/1.4,.5+np.asarray(tz)/.32],1)          # part of the shared rear picture (tangents of the view angle: +left, +up); see Car::mirrors
def glass(part,cy,cz,x,ry,rz,t0,t1,tz0,tz1,tilt=0,pw=3.,n=28,mt='auto_espejo'):
    a=np.linspace(0,2*math.pi,n,False);u=np.sign(np.cos(a))*np.abs(np.cos(a))**(2/pw);v=np.sign(np.sin(a))*np.abs(np.sin(a))**(2/pw);u=np.r_[0,u];v=np.r_[0,v]
    P=np.stack([x+math.tan(math.radians(tilt))*v*rz,cy+u*ry,cz+v*rz],1);F=np.array([(0,1+(i+1)%n,1+i) for i in range(n)]);cr=np.cross(P[F[0,1]]-P[0],P[F[0,2]]-P[0]);F=F if cr[0]<0 else F[:,::-1]
    add(part,P,F,np.tile([-1.,0,0],(n+1,1)),mt,uv=mirror_uv((t0+t1)/2+u*(t1-t0)/2,(tz0+tz1)/2+v*(tz1-tz0)/2))
if not LOD:
    for s_ in(1,-1):glass('Carroceria',s_*.962,.947,.5128,.094,.0435,0,0,0,0,mt='auto_mate');glass('Carroceria',s_*.962,.947,.5095,.082,.0345,*((.10,.66) if s_>0 else (-.66,-.10)),-.135,.105)
p,q=box((.62,.83,.905),(.070,.20,.014),0,.004);add('Carroceria',p,q,None,'auto_negro',True)
exec(open('interior.py').read())
if LOD:PARTS['Interior']=[x for x in PARTS['Interior'] if len(x[1])>150 and x[3] in('auto_cuero','auto_tablero_tela')][:14];UVS.clear()
# ---- diffuser fins, badge, plate
for y in(.16,.34,.52):p,q=box((-2.06,y,.262),(.26,.012,.075),0,.003);add('Carroceria',p,q,None,'auto_negro',True)
def flat(c,poly,nx,mat,up=(0,0,1)):
    n=nrm(np.array(nx,float));s_=nrm(np.cross(up,n));u=np.cross(n,s_);P_=np.array([np.array(c)+s_*a+u*b for a,b in poly]);k=len(P_);F_=np.array([(0,i,i+1) for i in range(1,k-1)]);cr=np.cross(P_[1]-P_[0],P_[2]-P_[0]);F_=F_ if cr@n>0 else F_[:,::-1];add('Carroceria',P_,F_,np.tile(n,(k,1)),mat)
hexa=lambda r:[(r*math.sin(math.pi/3*i),r*math.cos(math.pi/3*i)) for i in range(6)]
for x0,d in((2.6,-1.),(-2.6,1.)):
    c=onsurf(np.array([[x0,0,.655 if x0>0 else .815]]),np.array([[d,0,0]]))[0]
    if not np.isnan(c).any():
        n=nrm(grad(F,c[None]))[0];flat(c+n*.004,hexa(.034),n,'auto_led_teal');flat(c+n*.0055,hexa(.029),n,'auto_negro')
        for bar in([(-.013,-.015),(-.007,-.015),(-.007,.015),(-.013,.015)],[(.007,-.015),(.013,-.015),(.013,.015),(.007,.015)],[(-.013,.015),(-.006,.015),(.013,-.015),(.006,-.015)]):flat(c+n*.007,bar,n,'auto_led_teal')
c=onsurf(np.array([[-2.6,0,.50]]),np.array([[1.,0,0]]))[0];n=nrm(grad(F,c[None]))[0];flat(c+n*.005,[(-.20,-.045),(.20,-.045),(.20,.045),(-.20,.045)],n,'auto_placa')
# ---- soft contact shadow
import cv2
yy,xx=np.mgrid[-1.28:1.28:128j,-2.64:2.64:256j];d=np.maximum(np.abs(xx)-2.10,0)**2+np.maximum(np.abs(yy)-.80,0)**2;al=np.clip(1-np.sqrt(d)/.42,0,1)**1.7*.86;im=np.zeros((128,256,4),'u1');im[...,3]=(al*255);cv2.imwrite('/home/claude/auto/m/sombra.png',im)
# ---- Blender objects
C={'auto_espejo':((.03,.03,.032),.08,0),'auto_pintura':((.58,.62,.68),.075,0),'auto_negro':((.012,.013,.015),.08,0),'auto_mate':((.018,.018,.020),.85,0),'auto_linea':((.045,.05,.058),.9,0),'auto_goma':((.016,.016,.017),.88,0),'auto_llanta':((.50,.52,.56),.34,.0),'auto_disco':((.36,.36,.38),.42,1),'auto_teal':((.02,.55,.43),.35,0),'auto_teal_tela':((.03,.42,.34),.85,0),'auto_tela':((.030,.031,.036),.92,0),'auto_cuero':((.40,.38,.37),.72,0),'auto_cielo':((.30,.31,.33),.95,0),'auto_tablero_tela':((.050,.052,.060),.88,0),'auto_madera':((.16,.085,.05),.62,0),'auto_metal':((.55,.57,.60),.38,1),'auto_placa':((.75,.77,.80),.6,0)}
E_={'auto_led':((.95,.98,1.),6.),'auto_led_rojo':((1.,.006,.010),4.),'auto_led_teal':((.05,1.,.72),2.2),'auto_ambiente':((.05,.85,.70),1.1),'auto_retro':((.9,.95,1.),0.),'auto_freno':((1.,.015,.03),0.)}
def mat(n):
    if n in bpy.data.materials:return bpy.data.materials[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];m.use_backface_culling=n not in('auto_vidrio','auto_parabrisas','auto_mate')
    if n in C:c,r,k=C[n];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=k
    elif n in E_:c,e=E_[n];b.inputs['Base Color'].default_value=(*[x*.5 for x in c],1);b.inputs['Roughness'].default_value=.7;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    elif n=='auto_vidrio' or n=='auto_parabrisas':b.inputs['Base Color'].default_value=(.010,.014,.017,1);b.inputs['Roughness'].default_value=.05;b.inputs['Alpha'].default_value=.52 if n=='auto_vidrio' else .30;m.surface_render_method='BLENDED'
    elif n in('auto_pantalla','auto_tablero'):
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/home/claude/auto/m/{n}.png');b.inputs['Base Color'].default_value=(.01,.01,.012,1);b.inputs['Roughness'].default_value=.6;m.node_tree.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.1
    elif n.startswith('auto_d_') or n.startswith('auto_arc_'):b.inputs['Base Color'].default_value=(.02,.02,.02,1);b.inputs['Roughness'].default_value=.8;b.inputs['Emission Color'].default_value=(1.,.10,.22,1) if n=='auto_d_4b' or n[5]=='a' and int(n[-2:])>=12 else (.06,1.,.74,1) if n[5]=='a' or n[7] in'34' else (.85,1.,.97,1);b.inputs['Emission Strength'].default_value=1.6
    elif n=='auto_sombra':t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load('/home/claude/auto/m/sombra.png');m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);m.node_tree.links.new(t.outputs[1],b.inputs['Alpha']);b.inputs['Roughness'].default_value=1;m.surface_render_method='BLENDED'
    return m
def obj(name,parts):
    P_=[];F_=[];N_=[];I_=[];U_=[];ms=[];k=0
    for part in parts:
        L=PARTS[part];org=np.array(ORG.get(part,(0,0,0)))if part not in LOCAL else np.zeros(3)
        for li,(p,q,n,mt) in enumerate(L):
            if mt not in ms:ms.append(mt)
            P_.append(p);F_.append(q+k);N_.append(n);U_.append(UVS.get((part,li),np.zeros((len(p),2))));I_+=[ms.index(mt)]*len(q);k+=len(p)
    P_=np.concatenate(P_);F_=np.concatenate(F_);N_=np.concatenate(N_);U_=np.concatenate(U_);me=bpy.data.meshes.new(name);me.from_pydata(P_.tolist(),[],F_.tolist())
    for mt in ms:me.materials.append(mat(mt))
    me.polygons.foreach_set('material_index',I_);me.uv_layers.new(name='UVMap').data.foreach_set('uv',U_[F_].reshape(-1).astype('f4'));me.shade_smooth();me.normals_split_custom_set_from_vertices(N_.tolist());o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);print(name,len(F_));return o
LOCAL=('RuedaDI','RuedaDD','Volante')
add('Sombra',np.array([[-2.64,-1.28,.012],[2.64,-1.28,.012],[2.64,1.28,.012],[-2.64,1.28,.012]]),np.array([[0,1,2],[0,2,3]]),np.tile([0,0,1.],(4,1)),'auto_sombra',uv=[(0,0),(1,0),(1,1),(0,1)])
HINGE=np.array([.86,.90,0.]);PARTS['Puerta']=[(p-HINGE,q,n,m) for p,q,n,m in PARTS['Puerta']];LOCAL+=('Puerta',)
import json;json.dump({'eje_delantero':XF,'eje_trasero':XR,'via':.835,'radio':RW,'volante':list(ORG['Volante']),'volante_ang':WANG,'puerta':HINGE.tolist(),'cadera':HIP,'pedales':PED},open('nube.json','w'),indent=1)
if LOD:
    bpy.ops.wm.read_homefile(use_empty=True) if False else None
    o=obj('Nube_cuerpo_LOD1',['Carroceria','Interior','Sombra']);bpy.ops.wm.save_as_mainfile(filepath='/home/claude/auto/m/lod1.blend');sys.exit()
if len(sys.argv)<2:
    G_={'cuerpo':['Carroceria','Interior','Sombra'],'puerta':['Puerta'],'rueda_i':['RuedaDI'],'rueda_d':['RuedaDD'],'freno_i':['FrenoDI'],'freno_d':['FrenoDD'],'volante':['Volante']};O_={}
    for k_,pp in G_.items():O_[k_]=obj('Nube_cuerpo' if k_=='cuerpo' else k_+'_NOLOD',pp)
    with bpy.data.libraries.load('/home/claude/auto/m/lod1.blend') as(a_,b_):b_.objects=['Nube_cuerpo_LOD1']
    L1=b_.objects[0];bpy.context.scene.collection.objects.link(L1);L1.name='Nube_cuerpo_LOD1'
    for q in L1.material_slots:
        n=q.material.name.split('.')[0];q.material=bpy.data.materials.get(n) or q.material
    for k_,o in O_.items():
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);L1.select_set(k_=='cuerpo');bpy.ops.export_scene.gltf(filepath=f'/home/claude/auto/m/nube_{k_}.glb',export_format='GLB',export_animations=False,export_yup=True,use_selection=True)
    # assembled, for pictures
    bpy.data.objects.remove(L1);O_['puerta'].location=HINGE;O_['volante'].location=ORG['Volante']
    for k_,x_,s_ in(('i',XF,1),('d',XF,-1),('i',XR,1),('d',XR,-1)):
        for w_ in('rueda_','freno_'):
            o=O_[w_+k_]
            if x_==XR:o=o.copy();bpy.context.scene.collection.objects.link(o)
            o.location=(x_,s_*.835,RW)
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/auto/m/nube.blend')
