exec(open('/home/claude/intro/base.py').read())
A,B_,D_,HE=[clip(f'/tmp/shv_in/{k}.mp4') for k in 'abdh'];g=lambda c,i:c[min(len(c)-1,max(0,int(i)))];G_=(.20,1,.62);RD=(1,.10,.16);CY_=(.2,.85,1);MO='Share Tech Mono';MP=cv2.imread('/home/claude/intro/mapa_limpio.png');rr=np.random.default_rng(4)
def tear(im,s,k):                                                        # broken signal: slices slide, colours part
    r=np.random.default_rng(s);o=im.copy();y=0
    while y<H:
        h=int(r.integers(6,60));d=int(r.normal(0,60*k)) if r.random()<.55*min(1,k*2) else 0;o[y:y+h]=np.roll(im[y:y+h],d,1);y+=h
    c=int(3+16*k);o[...,2]=np.roll(o[...,2],c,1);o[...,0]=np.roll(o[...,0],-c,1);return o
def scan(im,t):im=(im*(.86+.14*((yy.astype(int)%3)>0)[...,None])).astype('u1');y=int((t*150)%(H+120))-60;a,b=max(0,y),min(H,y+50);im[a:b]=cv2.convertScaleAbs(im[a:b],alpha=1.,beta=9) if b>a else im[a:b];return im
LOG=['NEXUS ENGINE  //  arranque del sistema','memoria .......................... OK','ciudad: 236 edificios ............ OK','distritos: 7 ..................... OK','clima: lluvia ácida .............. OK','señal externa detectada .......... ?','descifrando identidad']
def typed(l,s,x,y,sz,t,t0,cps=70,col=G_,al=1.):k=int((t-t0)*cps);k>0 and l.text(s[:k]+('_' if k<len(s) else ''),x,y,sz,MO,col,al,0,'l')
def corners(l,x,y,w,h,s,col,al=1.,lw=3):
    for a,b,p,q in((x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)):l.line([(a+p*s,b),(a,b),(a,b+q*s)],lw,col,al)
def iris(l,cx,cy,R,t,col,k=1.):
    c=l.c;c.set_line_width(2.2)
    for r_,sp,seg in((R,.5,.80),(R*.86,-.9,.55),(R*.70,1.4,.30),(R*.52,-.4,.9)):
        for j in range(3):a=t*sp+j*2.094;c.set_source_rgba(*col,k*.9);c.new_sub_path();c.arc(cx,cy,r_,a,a+2.094*seg);c.stroke()
    r=np.random.default_rng(2);[l.line([(cx+R*(.24+.03*q)*math.cos(a),cy+R*(.24+.03*q)*math.sin(a)),(cx+R*(.46+.03*q)*math.cos(a),cy+R*(.46+.03*q)*math.sin(a))],1.3,col,k*.55) for a,q in zip(np.linspace(0,6.283,84),r.random(84))];c.set_source_rgba(*col,k);c.new_sub_path();c.arc(cx,cy,R*.2,0,7);c.stroke();[l.line([(cx+R*1.04*math.cos(a),cy+R*1.04*math.sin(a)),(cx+R*1.11*math.cos(a),cy+R*1.11*math.sin(a))],2,col,k*.6) for a in np.linspace(0,6.283,60)]
def draw(t,n):
    l=L();im=np.zeros((H,W,3),'u1');im[:]=(10,8,5)
    if t<2.7:
        for i,s in enumerate(LOG):typed(l,s,70,96+i*40,27,t,.25+i*.30,110,G_ if i!=5 else RD)
        a,_=l.img();im=cv2.add(im,glow(a,14,.7));im=tear(im,n//3,.25*ss(2.35,2.65,t)+.02)
    elif t<6.6:
        u=t-2.7;r=np.random.default_rng(n//4);br=max(0,1-u/1.1);l=L();mark(l,W/2,290,.95,lambda i:(r.normal(0,190*br**1.5),r.normal(0,60*br**1.5),ss(.05*i*.6,.05*i*.6+.3,u)));w=''.join(k if u>.7+.11*i else chr(int(r.integers(65,90))) for i,k in enumerate('NEXUS')) if u>.5 else '';l.text(w,W/2+8,500,50,'Michroma',(1,1,1),1,20) if w else 0;l.text('ENGINE',W/2+11,546,27,MO,CY_,ss(1.4,1.7,u),24);corners(l,420,110,440,470,34,CY_,ss(.9,1.2,u)*.8);a,_=l.img();im=cv2.add(im,glow(a,22,.6));im=tear(im,n//3,.55*br**2+.5*ss(3.55,3.85,u)) if br>.02 or u>3.5 else im
    elif t<13.4:
        u=t-6.6;ok=u>2.3;col=RD if ok else CY_;l=L();iris(l,300,350,170,t*(2.2 if not ok else .5),col,ss(0,.4,u))
        if not ok:y=350+165*math.sin(u*3.6);l.rect(120,y,360,3,CY_);typed(l,'VERIFICANDO EDAD',560,250,46,u,.2,30,CY_);l.rect(560,290,560,10,CY_,.25);l.rect(560,290,560*ss(.4,2.2,u),10,CY_);typed(l,f'coincidencia {int(100*ss(.4,2.2,u))} %',560,346,28,u,.4,60,CY_)
        else:
            v=u-2.3;l.text('+18',300,398,132,'Anton',(1,1,1),1,2);l.rect(552,130,600,58,RD,ss(0,.15,v));l.c.set_operator(ca.OPERATOR_CLEAR) if 0 else 0;l.text('ACCESO RESTRINGIDO',566,173,45,'Rajdhani',(1,1,1),ss(.05,.2,v),4,'l')
            for i,s in enumerate(('Solo para mayores de 18 años','Violencia intensa y sangre','Lenguaje fuerte','Delitos y temas para adultos','Luces intermitentes (epilepsia)')):typed(l,'> '+s,560,240+i*44,29,v,.3+i*.30,75,(1,1,1) if i else RD)
            q=ss(2.0,2.4,v);cl=v>3.45;l.rect(560,474,430,60,CY_,q*(1 if cl else .14));corners(l,560,474,430,60,16,CY_,q);l.text('TENGO 18 AÑOS O MÁS',775,514,29,'Rajdhani',(.02,.05,.07) if cl else CY_,q,2);l.text('SALIR',1040,514,29,'Rajdhani',(.55,.6,.65),q,2,'l')
        a,_=l.img();im=cv2.add(im,glow(a,16,.55));im=tear(im,n//3,.6*math.exp(-abs(u-2.3)*9)+.7*ss(6.5,6.8,u)) if abs(u-2.3)<.4 or u>6.4 else im
    elif t<18.4:
        u=t-13.4
        if u<2.6:                                                        # a satellite falls on the map
            e=(u/2.6)**2.4;s_=(.70*(1-e)+6.5*e);cx,cy=1000*(1-ss(0,1.7,u))+700*ss(0,1.7,u),650;im=cv2.warpAffine(MP,np.float32([[s_,0,W/2-cx*s_],[0,s_,H/2-cy*s_]]),(W,H),borderValue=(40,26,12));gr=cv2.cvtColor(im,6);im=cv2.merge([(gr*.9).astype('u1'),(gr*.75).astype('u1'),(gr*.25).astype('u1')])
            l=L();corners(l,W/2-150+60*e,H/2-110+44*e,300-120*e,220-88*e,28,RD);l.line([(0,360),(W,360)],1,CY_,.35);l.line([(640,0),(640,H)],1,CY_,.35);l.text('OBJETIVO: CIUDAD FUTURISTA',70,90,28,MO,CY_,1,0,'l');l.text(f'ALTURA {int(9000*(1-e)+40):>5} m',70,126,28,MO,CY_,1,0,'l');l.text(f'LAT 32.{int(u*1000)%997:03d}  LON 68.{int(u*1700)%991:03d}',70,160,28,MO,CY_,.8,0,'l');a,_=l.img();im=cv2.add(im,glow(a,12,.6))
        else:
            v=u-2.6;im=g(B_,v*62);l=L()
            for i,(x,y) in enumerate(((330,240),(930,200),(760,430))):corners(l,x-60,y-60,120,120,18,CY_,win(v,.15+i*.3,2.2,.1,.2),2);l.text(('IDENTIDAD ???','ZONA 27','SEÑAL')[i],x-58,y+84,20,MO,CY_,win(v,.25+i*.3,2.2,.1,.2),0,'l')
            a,_=l.img();im=cv2.add(dim(im,.95),glow(a,10,.6));im=tear(im,n//4,.35*math.exp(-v*4)+.9*ss(1.9,2.4,v))
        im=dim(im,1-ss(4.8,5.,u))
    elif t<18.9:im[:]=0
    else:
        u=t-18.9;r=np.random.default_rng(n//4);k=math.exp(-u*2.6);im=cv2.GaussianBlur(dim(g(D_,u*28),.20),(0,0),4);l=L();l.text('BLOODLINE',W/2,382,112,'Orbitron Black',(1,1,1),1,8);w=''.join(q if u>.8+.18*i else str(int(r.integers(10))) for i,q in enumerate('2099'));l.text(w,W/2,480,66,'Orbitron Black',RD,ss(.3,.5,u),44);l.rect(236,412,808*out(.2,.9,u),4,RD);corners(l,170,220,940,310,44,CY_,ss(.9,1.3,u)*.9);typed(l,'la sangre no se olvida',470,590,29,u,2.0,24,CY_);a,m=l.img();im=over(cv2.add(im,dim(glow(a,30,1.),.6)),a,m);gl=.9*k+(.35 if 3.6<u<3.75 or 5.2<u<5.32 else 0)+.03;im=tear(im,n//3,gl);im=dim(im,1-ss(6.4,7.1,u))
    return grade(scan(im,t),n)
if __name__=='__main__':
    if len(sys.argv)>1:
        F=[draw(float(x),int(float(x)*30)) for x in sys.argv[1].split(',')];cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(f,(853,480)) for f in F[i:i+2]]) for i in range(0,len(F),2)]));sys.exit()
    m=Mix(26.);r=np.random.default_rng(5);m.drone(0,18.3,[41.2,61.7],.45,300,.5,.3);[m.click(.25+i*.30+j*.035,.5,r.uniform(1800,3200)) for i in range(7) for j in range(7)];m.tone(1.75,880,.5,.35);[m.glitch(x,d,q) for x,d,q in((2.4,.3,.8),(2.75,.5,1.),(3.3,.25,.6),(6.25,.35,.8),(8.85,.3,1.),(13.1,.35,1.),(15.95,.3,.9),(17.8,.55,1.2),(18.95,.6,.9),(22.5,.15,.6),(24.1,.12,.5))]
    m.thump(2.75,1.);m.boom(3.75,.55);[m.tone(3.8+.16*i,f,2.5,.4,(-1)**i*.4) for i,f in enumerate((329.6,493.9,659.3,987.8))];[m.tone(6.9+.28*i,740,.25,.25) for i in range(7)];m.boom(8.9,.7);m.tone(8.9,155.6,2,.6);m.tone(8.9,164.8,2,.6);[m.click(9.2+i*.30+j*.04,.4,2600) for i in range(5) for j in range(6)];m.tone(12.35,1174.7,.8,.5);m.tone(12.45,1568,1.,.5)
    B=60/128;[m.thump(13.4+i*B,.9,50,.28) for i in range(10)];x=T(4.6);sq=np.sign(np.sin(2*np.pi*np.cumsum(np.repeat([82.4,82.4,98,82.4,110,82.4,98,73.4]*20,int(B/4*SR))[:len(x)])/SR));m.add(lp(sq,900)*(1-((x%(B/4))/(B/4))*.8),13.4,.16);m.rise(15.6,2.8,1.2);m.whoosh(13.6,2.3,.8)
    m.boom(18.9,1.5);m.drone(19,7,[41.2,82.4,123.5,164.8,196],.85,1100,.05,2.2);[m.tone(19.7+.6*i,f,3,.42,(-1)**i*.4) for i,f in enumerate((329.6,392,493.9,659.3,587.3))];m.save('tres.wav');film('tres',26.,draw);join('tres.mp4','tres.wav','entrada_3_acceso.mp4')
