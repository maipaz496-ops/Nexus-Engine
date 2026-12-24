# ---- interior: two low seats, floating dashboard, cluster with real digits, lit door panels
def rot(p,a,c):a=math.radians(a);R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);return (p-np.array(c))@R.T+np.array(c)
def pad(c,r,ang,mat,p_=3.2,mirror=True,n=14,m=8):p,q=ell(c,r,n,m,p_);add('Interior',rot(p,ang,c),q,None,mat,mirror)
HIP=[-.34,.37,.385];WANG=22.;PED=[.52,.37,.30]
xs=np.unique(np.r_[np.linspace(-1.75,-.50,10),np.linspace(-.50,.86,12),np.linspace(.86,1.15,4)]);T_=[]
for x in xs:
    w=np.interp(x,[-1.75,-1.1,0,1.15],[.55,.68,.80,.74]);zf=np.interp(x,[-1.75,-1.0,-.85,.45,.75,1.15],[.80,.56,.205,.205,.30,.50]);T_.append([(x,0,zf),(x,w-.05,zf),(x,w,zf+.05),(x,w+.015,.60),(x,w-.012,.66),(x,Wc(np.array(x),np.array(.90))-.025,.872)])
T_=np.array(T_);nr=T_.shape[1];P_=T_.reshape(-1,3);n=len(xs)
for j,mt in enumerate(('auto_tela','auto_tela','auto_tablero_tela','auto_cuero','auto_tablero_tela')):
    for dr in(0,1):
        F_=[]
        for i in range(n-1):
            isd=j>=2 and xs[i]>=-.501 and xs[i+1]<=.861
            if isd!=bool(dr):continue
            a=i*nr+j;F_+=[(a,a+1,a+nr+1),(a,a+nr+1,a+nr)]
        if not F_:continue
        F_=np.array(F_);cr=np.cross(P_[F_[:,1]]-P_[F_[:,0]],P_[F_[:,2]]-P_[F_[:,0]]);inw=np.array([0,0,1.]) if j<2 else np.array([0,-1.,0]);F_=np.where(((cr@inw)>0)[:,None],F_,F_[:,::-1])
        if dr:add('Puerta',P_,F_,None,mt);p_,q_,n_,m_=PARTS['Puerta'][-1];s_=np.array([1,-1,1.]);add('Interior',p_*s_,q_[:,::-1],n_*s_,m_)
        else:add('Interior',P_,F_,None,mt,True)
def dboth(p,q,mt):                                                       # something fixed to both doors
    add('Puerta',p,q,None,mt);s_=np.array([1,-1,1.]);add('Interior',np.asarray(p)*s_,q[:,::-1],None,mt)
xx=np.linspace(-.42,.78,20);ww=np.interp(xx,[-1.1,0,1.15],[.68,.80,.74])+.004
def strip(z0,z1,inn,mt):
    P_=np.r_[np.stack([xx,ww-inn,z0+0*xx],1),np.stack([xx,ww-inn,z1+0*xx],1)];m=len(xx);F_=[]
    for i in range(m-1):F_+=[(i,i+1,m+i+1),(i,m+i+1,m+i)]
    F_=np.array(F_);dboth(P_,F_ if np.cross(P_[1]-P_[0],P_[m+1]-P_[0])[1]<0 else F_[:,::-1],mt)
strip(.690,.702,.012,'auto_ambiente')
p,q=ell((.06,.745,.575),(.33,.050,.032),18,8,3.5);dboth(p,q,'auto_cuero');p,q=ell((.40,.752,.60),(.05,.030,.012),12,6,3);dboth(p,q,'auto_metal')
for i in range(5):p,q=box((.50+.035*i,.775,.40),(.012,.012,.20),18,.003);dboth(p,q,'auto_negro')
# seats
y=.37;hx,hz=HIP[0],HIP[2]
pad((hx+.17,y,hz-.150),(.34,.225,.070),-9,'auto_cuero',3.4,True,16,8);pad((hx-.270,y,hz+.225),(.070,.215,.350),-18,'auto_cuero',3.2,True,16,10);pad((hx-.395,y,hz+.620),(.045,.110,.085),-16,'auto_cuero')
for s_ in(-1,1):pad((hx-.235,y+s_*.225,hz+.16),(.085,.040,.270),-18,'auto_tela');pad((hx+.24,y+s_*.215,hz-.115),(.27,.036,.062),-8,'auto_tela')
for k in(-.055,.055):pad((hx-.217,y+k,hz+.245),(.052,.006,.26),-18,'auto_teal_tela',2.6,True,8,8)
for k in(-.055,.055):pad((hx+.25,y+k,hz-.098),(.24,.006,.030),-9,'auto_teal_tela',2.6,True,8,6)
pad((-1.02,.33,.62),(.10,.29,.22),-26,'auto_cuero');pad((-.86,.33,.47),(.22,.29,.06),-6,'auto_cuero')
p,q=ell((-1.42,0,.80),(.40,.50,.030),20,6,3.6);add('Interior',p,q,None,'auto_tela')
# dashboard: dark upper wing, light lower wing, thin light line between
def wing(x0,z0,rx,ry,rz,mt,pw):
    p,q=ell((x0,0,z0),(rx,ry,rz),28,8,pw);p[:,0]+=-.10*(np.abs(p[:,1])/.74)**2.4;add('Interior',p,q,None,mt)
wing(.86,.800,.36,.745,.062,'auto_tablero_tela',3.0);wing(.80,.700,.28,.735,.050,'auto_cuero',3.4);wing(.90,.60,.28,.72,.10,'auto_tela',3.4)
yl=np.linspace(-.70,.70,36);xl=.80-.283-.10*(np.abs(yl)/.74)**2.4;P_=np.r_[np.stack([xl,yl,.747+0*yl],1),np.stack([xl,yl,.757+0*yl],1)];m=36;F_=np.array([t for i in range(m-1) for t in((i,i+1,m+i+1),(i,m+i+1,m+i))]);F_=F_ if np.cross(P_[1]-P_[0],P_[m+1]-P_[0])[0]<0 else F_[:,::-1];add('Interior',P_,F_,None,'auto_ambiente')
def panel(c,w,h,tilt,mt,d=0.,part='Interior',uv=(0,0,1,1),yaw=0.):         # flat screen facing the driver (-x), tilted back
    P_=np.array([[-d,w/2,-h/2],[-d,-w/2,-h/2],[-d,-w/2,h/2],[-d,w/2,h/2]]);a=math.radians(yaw);R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);P_=rot(P_,tilt,(0,0,0))@R.T+np.array(c);F_=np.array([[0,1,2],[0,2,3]]);cr=np.cross(P_[1]-P_[0],P_[2]-P_[0]);F_=F_ if cr[0]<0 else F_[:,::-1];u0,v0,u1,v1=uv;add(part,P_,F_,None,mt,uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
CT=14.;cc=np.array([.475,.37,.868]);p,q=box((0,0,0),(.016,.335,.118),0,.007);add('Interior',rot(p,CT,(0,0,0))+cc+[.009,0,0],q,None,'auto_negro');panel(cc,.321,.107,CT,'auto_tablero',.0008)
def onp(P2,mt,d):                                                         # polygons in cluster coordinates (metres, u to the driver's right, v up)
    P_=np.array([[-d,-u,v] for u,v in P2]);P_=rot(P_,CT,(0,0,0))+cc;k=len(P2);F_=np.array([(0,i,i+1) for i in range(1,k-1)]);cr=np.cross(P_[1]-P_[0],P_[2]-P_[0]);F_=F_ if cr[0]<0 else F_[:,::-1];add('Interior',P_,F_,None,mt)
dw,dh,tk=.0215,.044,.0056
for i in range(3):
    ox=(i-1)*.0315;oy=.008;hw,hh=dw/2,dh/2;g=.0008
    H_=lambda y_:[(ox-hw+g+tk/2,oy+y_),(ox-hw+g+tk,oy+y_+tk/2),(ox+hw-g-tk,oy+y_+tk/2),(ox+hw-g-tk/2,oy+y_),(ox+hw-g-tk,oy+y_-tk/2),(ox-hw+g+tk,oy+y_-tk/2)]
    V_=lambda x_,y0,y1:[(ox+x_,oy+y0+g+tk/2*0+.001),(ox+x_+tk/2,oy+y0+tk/2+.001),(ox+x_+tk/2,oy+y1-tk/2-.001),(ox+x_,oy+y1-.001),(ox+x_-tk/2,oy+y1-tk/2-.001),(ox+x_-tk/2,oy+y0+tk/2+.001)]
    a,b,m_=hh-tk/2,-hh+tk/2,0.
    for nm,poly in(('a',H_(a)),('g',H_(m_)),('d',H_(b)),('f',V_(-hw+tk/2,m_,a)),('b',V_(hw-tk/2,m_,a)),('e',V_(-hw+tk/2,b,m_)),('c',V_(hw-tk/2,b,m_))):onp(poly,f'auto_d_{i}{nm}',.0022)
for i,(ox,oy,k_) in enumerate(((-.1165,.012,1.12),)):                      # the gear: one bigger digit on the left, digit 3; its dots are 4a (automatic) and 4b (manual)
    w_,h_=dw*k_/2,dh*k_/2;t_=.0062;H_=lambda y_:[(ox-w_+t_/2+.0008,oy+y_),(ox-w_+t_+.0008,oy+y_+t_/2),(ox+w_-t_-.0008,oy+y_+t_/2),(ox+w_-t_/2-.0008,oy+y_),(ox+w_-t_-.0008,oy+y_-t_/2),(ox-w_+t_+.0008,oy+y_-t_/2)]
    V_=lambda x_,y0,y1:[(ox+x_,oy+y0+.001),(ox+x_+t_/2,oy+y0+t_/2+.001),(ox+x_+t_/2,oy+y1-t_/2-.001),(ox+x_,oy+y1-.001),(ox+x_-t_/2,oy+y1-t_/2-.001),(ox+x_-t_/2,oy+y0+t_/2+.001)];a,b=h_-t_/2,-h_+t_/2
    for nm,poly in(('a',H_(a)),('g',H_(0.)),('d',H_(b)),('f',V_(-w_+t_/2,0.,a)),('b',V_(w_-t_/2,0.,a)),('e',V_(-w_+t_/2,b,0.)),('c',V_(w_-t_/2,b,0.))):onp(poly,f'auto_d_3{nm}',.0022)
for nm,u0 in(('a',-.1465),('b',-.1165)):onp([(u0+.0022*math.cos(math.pi/3*k),-.0262+.0022*math.sin(math.pi/3*k)) for k in range(6)],f'auto_d_4{nm}',.0022)
for i in range(15):                                                       # motor speed along the top, the last three are the red zone
    u0=-.150+i*.0201;onp([(u0,.0445),(u0+.0168,.0445),(u0+.0168,.0495),(u0,.0495)],f'auto_arc_{i:02d}',.0022)
sc=np.array([.500,-.045,.825]);p,q=box((0,0,0),(.014,.315,.190),0,.007);add('Interior',rot(p,18,(0,0,0))+sc+[.008,0,0],q,None,'auto_negro');panel(sc,.302,.178,18,'auto_pantalla',.0008)
for y0 in(-.56,-.30,.62):p,q=box((.525-.06*(abs(y0)/.74)**2,y0,.775),(.03,.15,.018),0,.004);add('Interior',p,q,None,'auto_negro')
# console
p,q=ell((.02,0,.40),(.62,.105,.125),24,10,4.);add('Interior',p,q,None,'auto_tablero_tela');p,q=ell((-.24,0,.545),(.22,.090,.030),18,8,3.4);add('Interior',p,q,None,'auto_cuero')
p,q=box((.19,0,.527),(.34,.13,.012),0,.004);add('Interior',p,q,None,'auto_madera');p,q=ell((.12,0,.55),(.045,.030,.022),14,8,2.6);add('Interior',p,q,None,'auto_metal')
for k in(-.035,.035):p,q=ell((.27,k,.536),(.034,.030,.008),14,5,2.);add('Interior',p,q,None,'auto_negro')
for k,w_ in((-.075,.075),(.055,.055)):p,q=box((PED[0]+.06,y-k-.02,PED[2]),(.012,w_,.11),-35,.004);add('Interior',p,q,None,'auto_metal')
p,q=box((.255,0,1.130),(.020,.250,.068),-10,.010);add('Interior',p,q,None,'auto_negro')
if not LOD:glass('Interior',0,1.130,.2435,.118,.028,-.40,.40,-.110,.080,tilt=-10,pw=6.)
# steering wheel, flat bottom, about its own centre with the column along x
def ring(R_,r,n=36,m=8):
    P_=[]
    for i in range(n):
        a=2*math.pi*i/n;ca,sa=math.cos(a),math.sin(a);k=1. if sa>-.80 else .80/abs(sa)
        for j in range(m):b=2*math.pi*j/m;rr=R_*k+r*math.cos(b);P_.append([r*math.sin(b),rr*ca*1.03,rr*sa*.94])
    F_=[]
    for i in range(n):
        for j in range(m):a,b=i*m+j,i*m+(j+1)%m;c_,d=((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m;F_+=[(a,c_,d),(a,d,b)]
    return np.array(P_),np.array(F_)
wc=(.055,.37,.700);ORG['Volante']=wc;p,q=ring(.172,.0155);add('Volante',p,q,None,'auto_tablero_tela')
for y_,z_,w_,h_ in((.095,.004,.115,.030),(-.095,.004,.115,.030),(0,-.085,.030,.12)):p,q=box((.010,y_,z_),(.014,w_,h_),0,.004);add('Volante',p,q,None,'auto_negro')
p,q=ell((.012,0,-.004),(.026,.062,.050),18,8,3.);add('Volante',p,q,None,'auto_cuero');k=hexa_=[(.016*math.sin(math.pi/3*i),.016*math.cos(math.pi/3*i)) for i in range(6)];P_=np.array([[-.0155,-a,b-.004] for a,b in k]);F_=np.array([(0,i,i+1) for i in range(1,5)]);F_=F_ if np.cross(P_[1]-P_[0],P_[2]-P_[0])[0]<0 else F_[:,::-1];add('Volante',P_,F_,None,'auto_ambiente')
for s_ in(-1,1):p,q=box((.004,s_*.10,.004),(.008,.034,.018),0,.003);add('Volante',p,q,None,'auto_metal')
p,q=box((.30,.37,.600),(.50,.05,.05),WANG,.012);add('Interior',p,q,None,'auto_negro')
# the wheel tilts with the column: done by the game (WANG)
# brake light under the rear window, reversing lamps
for a in range(1):p,q=box((-1.99,0,.885),(.012,.42,.010),0,.002);add('Carroceria',p,q,None,'auto_freno')
for s_ in(1,-1):
    c=onsurf(np.array([[-2.6,s_*.60,.47]]),np.array([[1.,0,0]]))[0]
    if not np.isnan(c).any():p,q=box(c,(.012,.16,.016),0,.003);add('Carroceria',p,q,None,'auto_retro')
