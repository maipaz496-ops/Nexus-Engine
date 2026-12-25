s_=open('/home/claude/intro/tres3.py').read();i=s_.index("# ------------------------------------------------------------------ what is drawn");exec(s_[:i])
MED='Rajdhani Medium';BONE=(.93,.91,.90);SO=(.80,.79,.80)
# the lettering: our own angular strokes; the middle arm of the last E runs out as a pulse
GL=dict(B=(.88,[[(0,1),(0,0),(.60,0),(.80,.17),(.58,.47),(.02,.47)],[(.50,.47),(.88,.70),(.66,1),(-.06,1)]]),L=(.70,[[(0,-.06),(0,1),(.74,1)]]),O=(.88,[[(.24,0),(.88,0),(.88,.74),(.64,1),(0,1),(0,.26),(.24,0),(.5,0)]]),D=(.88,[[(0,0),(.58,0),(.88,.30),(.88,.72),(.60,1),(0,1),(0,-.0),(.2,0)]]),I=(0.,[[(0,-.06),(0,1.06)]]),N=(.84,[[(0,1.06),(0,0),(.84,1),(.84,-.06)]]),E=(.76,[[(.80,0),(0,0),(0,1),(.80,1)],[(0,.5),(.62,.5)]]))
HT,WD,SW_,GAP,SH=150,104,23,43,-.16
def lettering(l,cx,cy,sc=1.,col=WH,only=None):
    c=l.c;tot=sum(GL[k][0]*WD+GAP for k in 'BLOODLINE')-GAP;X=-tot/2;c.save();c.translate(cx,cy);c.scale(sc,sc);c.transform(ca.Matrix(1,0,SH,1,0,0));c.set_line_width(SW_);c.set_line_join(ca.LINE_JOIN_MITER);c.set_miter_limit(6);c.set_line_cap(0)
    for q,k in enumerate('BLOODLINE'):
        w,P=GL[k]
        for p in P:
            c.new_sub_path();c.move_to(X+p[0][0]*WD,(p[0][1]-.5)*HT);[c.line_to(X+x*WD,(y-.5)*HT) for x,y in p[1:]];c.set_source_rgba(*col,1);c.stroke()
        if q==0:c.move_to(X-SW_/2,HT/2-6);c.line_to(X+SW_/2,HT/2-6);c.line_to(X-6,HT/2+74);c.close_path();c.fill()        # the B ends in a drop that falls
        X+=w*WD+GAP
    c.restore();return tot*sc
TT,TM=layer(lambda l:lettering(l,W/2-8,318))
cut=np.abs((yy-318)-(xx-W/2)*-.055-16)<2.4;TT[cut]=0;TM[cut]=0                          # one clean slash
f=np.clip((yy-250)/(405-250),0,1)[...,None];TT=(TT*((1-f)*np.array([1.,1.,1.])+f*np.array([.62,.60,.86]))).astype('u1')
YT,YM=layer(lambda l:l.text('2099',W/2+250,478,46,'Michroma',RD,1,30));SW=Swarm(TT,56000,1);SY=Swarm(YT,9000,3)
NT,NM=layer(lambda l:mark(l,W/2,292,.98));SN=Swarm(NT,46000,5)
LI,AZ,GA=(.788,.843,.984),(.42,.49,.97),(.66,.71,.84)
def aether(l,cx,cy,k):                                                               # the studio's mark, from the picture its owner sent
    p=lambda *q:[(cx+(x-585)*k,cy+(y-151)*k) for x,y in q];c=l.c
    for P in(p((585,64),(705,238),(465,238)),p((585,151),(619,205),(551,205))):c.move_to(*P[0]);[c.line_to(*q) for q in P[1:]];c.close_path()
    c.set_fill_rule(1);c.set_source_rgb(*LI);c.fill();l.poly(p((540,205),(630,205),(650,238),(520,238)),AZ)
AT,AM=layer(lambda l:aether(l,W/2,232,1.08));SA=Swarm(AT,40000,8)
def pulse(t,x):                                                                      # height of the line at x while a beat runs along it
    u=(x-(150+ (t*620)%1500))/26.;return -46*math.exp(-u*u)+30*math.exp(-((u-1.5)/.8)**2)-12*math.exp(-((u+2.2)/.9)**2)
VR=np.random.default_rng(12);VX=VR.random((230,5))
def veins(t,k):                                                                      # fine threads that fall behind the title
    l=L()
    for a,b,c_,d,e in VX:
        x=a*W;h=20+150*b*b;y=((c_+t*(.03+.16*d))%1)*(H+h)-h;l.rect(x,y,1 if e<.86 else 2,h,(.75,.05+.10*e,.13+.22*e),k*(.10+.34*d*d))
    for a,b,c_,d,e in VX[:46]:q=max(0,math.sin(t*(.6+1.6*d)+a*40))**6;l.rect(int(a*30)*43,int(b*18)*40,18+int(60*d),3+int(9*e),(.9,.12,.20),k*.28*q)
    im,_=l.img();sh=np.clip(1.05-1.25*np.exp(-((xx-W/2)/430)**2-((yy-350)/150)**2),0,1)[...,None];return cv2.add((im*sh).astype('u1'),(np.exp(-((yy-H)/260)**2)[...,None]*np.array([26,8,38])*k).astype('u1'))
def para(l,rows,t,y0,k):                                                              # rows: text, size, font, colour, gap above; the letters settle as they arrive
    y=y0;r=np.random.default_rng(max(0,int(t*15)))
    for q,(s,sz,fo,co,gp) in enumerate(rows):
        y+=gp;u=t-.10*q
        if u<=0:continue
        n=len(s);st=int(u*95)
        if st>=n+14:l.text(s,W/2,y,sz,fo,co,k,.3 if fo==MED else 3)
        else:
            c=l.c;c.select_font_face(fo,0,1 if fo=='Rajdhani' else 0);c.set_font_size(sz);tr=.3 if fo==MED else 3;w=[c.text_extents(z)[4]+tr for z in s];X=W/2-sum(w)/2
            for i,(z,a) in enumerate(zip(s,w)):
                if i<st:
                    old=i<st-14 or z==' ';l.text(z if old else 'ltrscxez70'[int(r.integers(10))],X,y,sz if old else sz*.9,fo,co if old else RD,k,0,'l')
                X+=a
B_='Rajdhani'
P1=[('© 2026 Aether Interactive. BLOODLINE 2099, Nexus Engine y sus logos son de Aether Interactive.',27,MED,SO,0),('Todos los derechos reservados.',27,MED,SO,38),('Vulkan es una marca registrada de The Khronos Group Inc.',27,MED,SO,58),('Este programa usa MoltenVK (licencia Apache 2.0) y cgltf (licencia MIT).',27,MED,SO,38),('Las demás marcas son de sus dueños.',27,MED,SO,38)]
P2=[('UNA HISTORIA INVENTADA',34,B_,RD,0),('Los personajes, las empresas, los lugares y los hechos de este juego no existen.',29,MED,BONE,58),('Si algo se parece a la vida real, es casualidad.',29,MED,BONE,40),('Vas a ver violencia, sangre y delitos, y a escuchar lenguaje fuerte.',29,MED,BONE,62),('Que aparezcan en la historia no quiere decir que estemos de acuerdo con ellos.',29,MED,BONE,40)]
P3=[('ATENCIÓN: RIESGO DE CONVULSIONES',38,B_,RD,0),('Las luces y los destellos de este juego pueden causar convulsiones o desmayos',29,MED,BONE,58),('en algunas personas, aunque nunca les haya pasado antes.',29,MED,BONE,40),('Si vos o alguien de tu familia tiene epilepsia, hablá con un médico antes de jugar.',29,MED,BONE,62),('Si te mareás, ves borroso o tu cuerpo se mueve sin que lo controles,',29,MED,BONE,62),('dejá de jugar enseguida y pedí ayuda médica.',29,MED,BONE,40)]
T1,T2,T3_,T4,T5,T6,T7=7.6,12.2,16.2,19.4,24.8,31.6,40.8;END=T7+11.
_f=cv2.imread('/home/claude/campo/final_ok.png');FI=_f if _f is not None else np.full((900,1600,3),40,'u1');EM=np.random.default_rng(4).random((70,5))
def scene(t):                                                                        # the still, alive: a slow push, a lamp that fails, mist, sparks, city lights
    z=(W/1600)*(1.0+.045*ss(0,11,t));cx,cy=800+18*ss(0,11,t),450;im=cv2.warpAffine(FI,np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]]),(W,H),flags=1).astype('f4');X=lambda x,y:((x-cx)*z+W/2,(y-cy)*z+H/2)
    fl=1-.55*(1 if (2.1<t<2.18 or 2.32<t<2.38 or 6.4<t<6.5 or 6.72<t<6.76) else 0)-.06*math.sin(t*9)*math.sin(t*23);px,py=X(1120,470);m=np.exp(-(((xx-px)/250)**2+((yy-py)/85)**2)**1.5);im*=(1-m*(1-fl))[...,None]
    fx,fy=X(965,528);g=.20+.07*math.sin(t*11)+.05*math.sin(t*17.3);im+=(np.exp(-(((xx-fx)/70)**2+((yy-fy)/45)**2))*g*255)[...,None]*np.array([.10,.38,1.])
    b=np.exp(-((yy-(X(0,515)[1]))/34)**2);q=.5+.5*np.sin(xx*.006+t*.22+np.sin(xx*.013-t*.15)*1.7);im+=(b*q*20)[...,None]*np.array([.85,.55,.75])
    P=np.stack([fx+(EM[:,0]-.5)*30+40*np.sin(t*.7+EM[:,1]*9)*((t*.22+EM[:,2])%1)+90*((t*.22+EM[:,2])%1),fy-190*((t*.22+EM[:,2])%1)],1);k=1-((t*.22+EM[:,2])%1);im=np.clip(im,0,255).astype('u1');s=splat(P,np.ones((70,3))*np.array([.15,.5,1.]),k*.95);return cv2.add(im,glow(s,8,2.))
def prompt(l,t,k):
    pu=ss(8.6,8.7,t)*(1-ss(8.9,9.1,t));a,b=('Apretá','para continuar') if MODO=='pc' else ('Tocá','para continuar');c=l.c;c.select_font_face(B_,0,1);c.set_font_size(31);wa,wb=c.text_extents(a)[4],c.text_extents(b)[4];ic=112 if MODO=='pc' else 46;x=W-62-wa-wb-ic-28;y=H-64;br=.88+.12*math.sin(t*3.2)
    l.text(a,x,y,31,B_,WH,k*br,0,'l');x+=wa+14
    if MODO=='pc':
        c.new_sub_path();[c.arc(px,py,8,q,q+1.571) for px,py,q in((x+ic-8,y-22,-1.571),(x+ic-8,y+4,0),(x+8,y+4,1.571),(x+8,y-22,3.1416))];c.close_path();c.set_source_rgba(*(WH if pu>.5 else RD),k*(.12+.88*pu));c.fill_preserve();c.set_source_rgba(*RD,k);c.set_line_width(2.4);c.stroke();l.text('ENTER',x+ic/2,y-1,25,B_,RD if pu>.5 else WH,k,2)
    else:
        q=y-10;c.new_sub_path();c.arc(x+ic/2,q,19-2*pu,0,7);c.set_source_rgba(*RD,k*(.12+.88*pu));c.fill_preserve();c.set_source_rgba(*RD,k);c.set_line_width(3);c.stroke();f=(t*.6)%1;c.new_sub_path();c.arc(x+ic/2,q,19+17*f,0,7);c.set_source_rgba(*RD,k*(1-f)*.8);c.set_line_width(1.6);c.stroke();c.new_sub_path();c.arc(x+ic/2,q,6,0,7);c.set_source_rgba(1,1,1,k);c.fill()
    l.text(b,x+ic+14,y,31,B_,WH,k*br,0,'l')
def draw(t,n):
    im=np.zeros((H,W,3),'u1');g=0
    if t<T1:
        e=ss(.5,2.5,t);so=ss(2.15,2.75,t);bye=ss(6.55,7.5,t);im=veins(t,ss(.2,2.4,t)*(1-bye))
        if so<1:im=cv2.add(im,SW.draw(e,t,1.,1-so*.8))
        if bye>0:im=cv2.add(im,SW.draw(1-bye*.92,t,1.5,(1-bye)**1.2,.7));im=cv2.add(im,SY.draw(1-bye*.92,t,1.5,(1-bye)**1.2,.7))
        k=so*(1-ss(6.5,6.72,t))
        if k>0:
            f=TT if not 3.4<t<4.3 else sweep_(TT,TM,(t-3.4)/.9,100,1220);l=L();x1=150+980*out(2.7,3.5,t);l.line([(x,432+pulse(t-3.2,x)*(1 if t>3.4 else 0)) for x in range(150,int(x1)+1,3)] or [(150,432),(151,432)],2.6,RD,k);b,_=l.img()
            im=cv2.addWeighted(im,1,cv2.GaussianBlur(cv2.merge([TM]*3),(0,0),14),-.45*k,0);im=cv2.add(im,dim(glow(f,34,.26),k));im=cv2.add(im,glow(b,16,1.));im=cv2.add(im,dim(glow(YT,20,.8),k*out(3.2,3.9,t)))
        g=.9*math.exp(-abs(t-2.62)*7)+(.45 if 4.92<t<5.06 else 0)+.55*ss(6.3,6.55,t)*(1-ss(6.6,7.,t))
    elif t<T2:
        u=t-T1;e=ss(.05,1.3,u);so=ss(1.05,1.5,u);bye=ss(3.75,4.45,u)
        if so<1:im=cv2.add(im,SA.draw(e,t,1.05,(1-so)*.95,.3))
        if bye>0:im=cv2.add(im,SA.draw(1-bye*.92,t,1.4,(1-bye)**1.2,.3))
        k=so*(1-ss(3.7,3.9,u))
        if k>0:
            f=AT if not 1.7<u<2.4 else sweep_(AT,AM,(u-1.7)/.7,480,800);o_=cv2.subtract(glow(f,34,.40),f);o_[AM>127]=0;im=cv2.add(im,dim(cv2.add(f,o_),k));l=L();q=out(1.2,2.1,u);l.text('AETHER',W/2,460,66,S6,WH,q*k,2+16*(1-q));l.text('INTERACTIVE',W/2,524,38,S6,GA,ss(1.5,2.1,u)*k,1);l.text('Presenta',W/2,578,26,S3,GA,ss(2.,2.6,u)*k,.6);a,_=l.img();im=cv2.add(im,glow(a,18,.35))
        g=.7*math.exp(-abs(u-1.2)*8)+.4*ss(3.5,3.72,u)*(1-ss(3.75,4.1,u))
    elif t<T3_:
        u=t-T2;e=ss(.0,1.25,u);so=ss(1.0,1.45,u);k=so*(1-ss(3.45,3.85,u));im=cv2.add(im,SN.draw(e,t,1.05,(1-so)*.95,.3)) if so<1 else im
        if k>0:f=NT if not 1.6<u<2.3 else sweep_(NT,NM,(u-1.6)/.7,480,800);im=cv2.add(im,dim(glow(f,30,.45),k));l=L();q=out(1.2,2.1,u);l.text('NEXUS',W/2+8,506,46,'Michroma',WH,q*k,20+22*(1-q));l.text('ENGINE',W/2+10,550,25,B_,CY,ss(1.6,2.2,u)*k,20);a,_=l.img();im=cv2.add(im,glow(a,18,.5))
        g=.7*math.exp(-abs(u-1.2)*8)
    elif t<T4:
        u=t-T3_;k=win(u,.1,3.1,.3,.35);l=L();l.text('HECHO CON',W/2,262,24,B_,SO,k,9)
        for i,(a,b) in enumerate((('Vulkan','Gráficos'),('MoltenVK','Gráficos en iPhone'),('Nexus Engine','Motor, física y sonido'))):q=ss(.2+.16*i,.6+.16*i,u)*k;x=W/2+(i-1)*350;l.text(a,x,376,44,B_,RD,q,1);l.text(b,x,418,25,MED,SO,q,.4)
        [l.rect(W/2+q*175,336,1.4,92,WH,.22*k) for q in(-1,1)];a,_=l.img();im=glow(a,16,.4);g=.5*math.exp(-abs(u-.2)*9)
    elif t<T7:
        A,B,P,y=((T4,T5,P1,268) if t<T5 else (T5,T6,P2,248) if t<T6 else (T6,T7,P3,212));u=t-A;k=1-ss(B-A-.5,B-A-.1,u);l=L();para(l,P,u-.15,y,k);a,_=l.img();im=glow(a,12,.28);g=.45*math.exp(-abs(u-.15)*9)+.4*ss(B-A-.4,B-A-.1,u)
    else:
        u=t-T7;im=dim(scene(u),ss(.1,1.6,u)*(1-ss(9.2,10.6,u)));l=L();prompt(l,u,ss(2.2,2.9,u)*(1-ss(9.1,9.6,u)));a,m=l.img();im=over(im,glow(a,10,.45),m);im[:36]=0;im[H-36:]=0;g=.5*math.exp(-abs(u-9.1)*7)*(u>8.7)
    im=tear(im,n//2,g);return np.clip(im.astype('i2')+(GR[n%6]*.45).astype('i2')*(im.max(2,keepdims=True)>3),0,255).astype('u1')
if __name__=='__main__':
    if len(sys.argv)>2:
        F=[draw(float(x),int(float(x)*30)) for x in sys.argv[2].split(',')];cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(f,(853,480),interpolation=3) for f in F[i:i+2]]) for i in range(0,len(F),2)]));sys.exit()
    m=Mix(END+.1);r=np.random.default_rng(5)
    def air(t,d,g):x=T(d);u=x/d;m.add(bp(m.noise(d),1800,11000)*np.sin(np.pi*u)**2*np.repeat(r.random(len(x)//900+1),900)[:len(x)],t,g*.35,0,.6)
    m.drone(.2,7.4,[36.7,55,73.4],.65,340,2.,1.);air(.4,2.3,.9);m.rise(.9,1.72,1.);m.boom(2.62,1.6);m.glitch(2.6,.35,.7);[m.beat(q,.8) for q in(3.45,4.6,5.75)];m.tone(3.3,293.7,3.5,.5,-.2);m.tone(3.9,440,3.5,.45,.25);m.tone(4.5,349.2,3.5,.4);m.glitch(4.92,.14,.7);m.glitch(6.35,.4,.7);air(6.5,1.1,.9)
    m.drone(T1,T7-T1+.4,[36.7,55,58.3],.5,330,.8,.8);air(T1,1.3,.8);m.boom(T1+1.2,.9);m.glitch(T1+1.12,.25,.6);[m.tone(T1+1.25+.18*i,f,3,.4,(-1)**i*.3) for i,f in enumerate((220,277.2,440,554.4))];m.glitch(T1+3.55,.25,.4)
    air(T2,1.3,.8);m.boom(T2+1.15,.8);m.glitch(T2+1.1,.25,.6);[m.tone(T2+1.2+.14*i,f,3,.42,(-1)**i*.4) for i,f in enumerate((329.6,493.9,659.3,987.8))];m.thump(T3_+.15,.8,48,.5);[m.tone(T3_+.25+.16*i,f,1.8,.3,(i-1)*.5) for i,f in enumerate((220,277.2,329.6))]
    for A,P in((T4,P1),(T5,P2),(T6,P3)):m.thump(A+.15,.9,46,.6);m.glitch(A+.12,.2,.45);m.tone(A+.15,(146.8,220,164.8)[(T4,T5,T6).index(A)],3,.4);[m.click(A+.2+j*.045,.30,r.uniform(2200,3600)) for j in range(26)]
    m.boom(T6+.2,.7);m.rise(T7-1.3,1.6,.6);d=END-T7;m.boom(T7+.35,1.);m.drone(T7+.2,d-.3,[36.7,73.4,110,138.6],.7,800,1.,2.);x=T(d);w=lp(m.noise(d),420)*(.6+.4*np.sin(x*.7))*np.clip(x,0,1)*np.clip((d-x)/2,0,1);m.add(w,T7,.42,0,.2)
    cr=np.zeros(len(x));[cr.__setitem__(slice(i,i+90),r.normal(0,1,90)*np.exp(-np.arange(90)/22)*r.uniform(.2,1)) for i in (r.random(150)*(len(x)-100)).astype(int)];m.add(bp(cr,900,7000)*np.clip(x/2,0,1),T7,.55,-.1,.2);[m.tone(T7+q,f,4,.4,p) for q,f,p in((1.2,293.7,-.3),(2.6,440,.3),(4.1,415.3,-.2),(5.6,349.2,.2),(7.1,277.2,0))];[m.glitch(T7+q,.1,.35) for q in(2.1,6.4)];m.tone(T7+8.65,880,1.2,.5);m.tone(T7+8.75,1174.7,1.5,.5);m.boom(T7+8.7,.7);m.glitch(T7+9.05,.4,.6)
    o='entrada_v4_'+MODO;m.save(o+'.wav');film('t_'+MODO,END,draw);join('t_'+MODO+'.mp4',o+'.wav',o+'.mp4');print(END)
