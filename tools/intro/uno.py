exec(open('/home/claude/intro/base.py').read())
R_=(1,.07,.12);B0=[.9,1.9,2.9];FAST=list(np.cumsum([13.3]+[.95,.9,.82,.74,.66,.6,.54,.5][:]))
FAST=[x for x in FAST if x<18.0];BE=B0+[7.2,8.4,9.6,10.8,12.0]+FAST
def ecg(u):                                                              # one heartbeat, u in seconds from its start
    g=lambda c,w,h:h*math.exp(-((u-c)/w)**2);return g(-.16,.035,.12)+g(-.035,.012,-.18)+g(0,.013,1.)+g(.035,.014,-.34)+g(.20,.055,.20)
def wave_(l,t,y,amp,al,x0=0,x1=W,sp=260,w=3.):                           # paper runs to the left, the pen is at x1
    P=[(x,y-amp*sum(ecg(t-(x1-x)/sp-b) for b in BE if abs(t-(x1-x)/sp-b)<.5)) for x in range(int(x0),int(x1)+1,2)];l.line(P,w,R_,al);l.rect(P[-1][0]-3,P[-1][1]-3,7,7,(1,.8,.8),al)
S=[cv2.resize(cv2.imread(p),(W,H)) for p in('/home/claude/auto2/tresB.png','/home/claude/campo/vandalos.png','/home/claude/campo/planta.png','/home/claude/campo/calle.png','/home/claude/campo/basurero.png','/home/claude/campo/cruce.png','/home/claude/campo/autopista.png')]
HE=clip('/tmp/shv_in/h.mp4')
def tint(im,k=.55):g=cv2.cvtColor(im,6);r=cv2.merge([(g*.22).astype('u1'),(g*.20).astype('u1'),g]);return cv2.addWeighted(im,1-k,r,k,0)
S=[tint(s) for s in S]
rr=np.random.default_rng(8);DR=[(rr.uniform(150,1130),rr.uniform(0,2.2),rr.uniform(30,150),rr.uniform(2,5)) for _ in range(26)]
def title(t):                                                            # t from the blow
    l=L();e=out(0,.35,t);z=1.22-.22*e+.012*t;y=360;c=l.c;c.save();c.translate(W/2,y);c.scale(z,z);c.translate(-W/2,-y);d=9*(1-out(.1,.9,t))+3
    for s_,off in((-1,-d),(1,d)):
        c.save();c.rectangle(0,y-300 if s_<0 else y+2,W,300-3 if s_<0 else 300);c.clip();l.text('BLOODLINE',W/2+off,y+72,196,'Anton',(.96,.95,.95),1,16);c.restore()
    c.restore();a,m=l.img()
    k=L();w=W/2*out(0,.5,t);k.line([(W/2-w,y),(W/2+w,y)],4.5,R_,1)
    for x,b,h,q in DR:
        v=out(b,b+3.4,t-.6)*h
        if v>1 and abs(x-W/2)<w:k.line([(x,y),(x,y+v)],q*.7,R_,.95);k.c.arc(x,y+v,q,0,7);k.c.set_source_rgba(*R_,1);k.c.fill()
    n=out(1.2,2.2,t);k.text('2099',W/2,y+168,54,'Michroma',R_,n,40+30*(1-n));k.text('LA SANGRE NO SE OLVIDA',W/2,y+232,25,'Rajdhani',(.75,.72,.72),ss(2.4,3.4,t),11);b,_=k.img();return over(glow(a,30,.35),glow(b,22,.9),k.img()[1],1.)
def draw(t,n):
    im=np.zeros((H,W,3),'u1');pulse=max([math.exp(-(t-b)*5) for b in BE if b<=t]+[0])
    if t<7:
        l=L();k=1-ss(3.1,3.6,t);x1=W*.5*out(0,2.7,t) if t<2.9 else W*.5
        if k>0:wave_(l,min(t,2.95),360,150,k,0,max(4,x1))
        a,_=l.img();im=glow(a,20,1.1)
        if t>2.9:
            u=t-2.9;l=L();sc=.92+.012*u
            if u<1.6:
                for i,(P,c) in enumerate(N):                             # the line writes the mark
                    q=out(.03*i,.03*i+.7,u);Q=[(W/2+(x-240)*sc,300+(y-236)*sc) for x,y in P+P[:1]];ln=np.cumsum([0]+[math.dist(p,r) for p,r in zip(Q,Q[1:])]);T_=q*ln[-1];R=[Q[0]]
                    for j in range(1,len(Q)):
                        if ln[j]<=T_:R.append(Q[j])
                        else:f=(T_-ln[j-1])/(ln[j]-ln[j-1]);R.append((Q[j-1][0]+(Q[j][0]-Q[j-1][0])*f,Q[j-1][1]+(Q[j][1]-Q[j-1][1])*f));break
                    if len(R)>1:l.line(R,2.2,R_,1-ss(1.0,1.6,u))
            mark(l,W/2,300,sc,lambda i:(0,0,ss(.75+.02*i,1.25+.02*i,u)));l.text('NEXUS',W/2+8,520,50,'Michroma',(1,1,1),ss(1.1,1.7,u),20);l.text('ENGINE',W/2+11,566,27,'Rajdhani',(.55,.75,1),ss(1.4,2.,u),25);a,_=l.img();im=cv2.add(im,glow(a,24,.45));im=dim(im,1-ss(3.4,3.95,u))
    elif t<13.1:
        k=win(t,7.05,13.1,.5,.45);l=L();p=1+.035*max([math.exp(-(t-b)*6) for b in BE if b<=t]+[0]);c=l.c;c.set_source_rgba(*R_,1);c.set_line_width(7);c.arc(330,320,128*p,0,7);c.stroke();l.text('+18',326,372,140*p,'Anton',(1,1,1),1,2)
        l.text('CONTENIDO SOLO PARA ADULTOS',530,215,43,'Rajdhani',(1,1,1),ss(7.3,7.8,t),2,'l');l.rect(530,236,600*out(7.5,8.3,t),3,R_)
        for i,s_ in enumerate(('Violencia intensa y sangre','Lenguaje fuerte','Delitos y temas para adultos','Luces intermitentes: pueden afectar a personas con epilepsia')):l.rect(532,268+i*48,9,9,R_,ss(7.9+i*.3,8.3+i*.3,t));l.text(s_,556,280+i*48,29 if i<3 else 25,'Rajdhani Medium',(.86,.85,.86),ss(7.9+i*.3,8.3+i*.3,t),.6,'l')
        l.text('BLOODLINE 2099 es una historia de ficción. No es apto para menores de 18 años.',W/2,600,23,'Rajdhani Medium',(.60,.58,.60),ss(9.4,10,t),.6);wave_(l,t,520,42,.55,0,W,200,2.);a,_=l.img();im=dim(glow(a,20,.5),k)
    elif t<18.15:
        q=[b for b in FAST if b<=t]
        if q:
            i=len(q)-1;u=t-q[-1];nx=(FAST+[18.15])[i+1]-q[-1];src=S[i%7] if i!=3 else tint(HE[min(len(HE)-1,30+int(u*30))],.45);im=dim(zoom(src,1.04+.10*u),min(1,u*9)*(1-.85*ss(nx*.45,nx,u)))
        l=L();wave_(l,t,360,190,.9,0,W,330,3.);a,_=l.img();im=cv2.add(im,glow(a,18,.9))
    elif t<19.2:
        l=L();q=ss(18.15,18.35,t);l.line([(W/2-W/2*q,360),(W/2+W/2*q,360)],3,R_,1);a,_=l.img();im=glow(a,18,.9)
    else:im=title(t-19.2);im=dim(im,1-ss(24.6,25.4,t))
    return grade(im,n)
if __name__=='__main__':
    if len(sys.argv)>1:
        F=[draw(float(x),int(float(x)*30)) for x in sys.argv[1].split(',')];cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(f,(853,480)) for f in F[i:i+2]]) for i in range(0,len(F),2)]));sys.exit()
    m=Mix(25.6);[m.beat(b,1. if b<13 else .9+.05*i) for i,b in enumerate(BE)];m.drone(0,18.2,[36.7,55],.35,220,3,.3);m.whoosh(2.7,.9,.6);m.tone(4.05,220,3,.5);m.tone(4.05,329.6,3,.35,.3);m.tone(4.25,440,3,.25,-.3);m.drone(3.6,3.2,[110,164.8,220],.22,900,.8,1.2)
    m.drone(7.,6.3,[43.65,65.4,69.3],.3,380,.6,.6);[m.click(7.9+i*.3,.6,1500) for i in range(4)];m.rise(13.2,4.95,1.1);[m.whoosh(b-.12,.4,.35,(-1)**i*.6) for i,b in enumerate(FAST)];x=T(.95);m.add(np.sin(2*np.pi*880*x)*np.minimum(1,(.95-x)*200),18.17,.13);m.boom(19.2,1.5);m.boom(20.4,.45);m.drone(19.3,6.2,[36.7,73.4,87.3,110],.75,700,.05,2.2);m.tone(20.45,293.7,4,.5,.2);m.tone(21.6,349.2,4,.4,-.2);m.beat(23.2,.8);m.save('uno.wav')
    film('uno',25.5,draw);join('uno.mp4','uno.wav','entrada_1_latido.mp4')
