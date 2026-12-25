exec(open('/home/claude/intro/base.py').read())
RD=(1,.07,.14);CY=(.35,.88,1.);WH=(1,1,1);GR_=(.56,.60,.66);S3,S6='Sora Light','Sora SemiBold';END=25.4
def big(l,s,y,size,tr,col=WH,al=1.,st=4.,x=W/2):
    c=l.c;c.select_font_face('Michroma',0,0);c.set_font_size(size);w=[c.text_extents(k)[4]+tr for k in s];X=x-(sum(w)-tr)/2;c.set_line_join(0);c.set_source_rgba(*col,al)
    for k,q in zip(s,w):c.move_to(X,y);c.text_path(k);X+=q
    c.fill_preserve();c.set_line_width(st);c.stroke();return sum(w)-tr
def layer(f):l=L();f(l);return l.img()
def cloud(im,n,seed):                                                    # points taken from a drawn picture, with its colours
    r=np.random.default_rng(seed);y,x=np.nonzero(im.max(2)>60);i=r.integers(0,len(x),n);return np.stack([x[i]+r.random(n),y[i]+r.random(n)],1).astype('f4'),im[y[i],x[i]].astype('f4')/255
def splat(P,C,a):
    x=P[:,0].astype(int);y=P[:,1].astype(int);k=(x>=0)&(x<W)&(y>=0)&(y<H);j=y[k]*W+x[k];o=np.stack([np.bincount(j,(C[k,q]*a[k]),W*H) for q in range(3)],1).reshape(H,W,3);return np.clip(o*255,0,255).astype('u1')
def flow(P,s,t):                                                         # a smooth swirl, no noise tables
    x,y=P[:,0]*.006,P[:,1]*.006;return np.stack([np.sin(y*2.1+s+t*.7)+.6*np.sin(x*3.3-y*1.7+s*2.1-t),np.cos(x*1.9-s+t*.6)+.6*np.sin(x*2.7+y*2.9+s-t*.8)],1)
class Swarm:
    def __init__(s,im,n,seed):s.P,s.C=cloud(im,n,seed);r=np.random.default_rng(seed+1);s.r=r.random(n).astype('f4');s.g=r.normal(0,1,(n,2)).astype('f4');s.z=r.uniform(-1,1,n).astype('f4')
    def draw(s,e,t,spread=1.,al=1.,sweep=.45):                           # e 0 dust .. 1 formed; the left side arrives first
        d=(s.P[:,0]/W)*sweep+s.r*.25;u=np.clip((e*(1+sweep+.25)-d),0,1);u=1-(1-u)**3;k=(1-u)[:,None];Q=s.P+k*(flow(s.P,1.3,t)*150+s.g*70+np.array([90,-30]))*spread;c=np.array([W/2,H/2]);Q=c+(Q-c)*(1+k*s.z[:,None]*.55);return splat(Q,s.C,al*(.15+.85*u)*np.clip(e*6,0,1)*.9)
def tear(im,s,k):                                                        # broken signal, in blocks
    if k<.004:return im
    r=np.random.default_rng(s);o=im.copy();c=int(1+15*k)
    o[...,2]=np.roll(im[...,2],c,1);o[...,0]=np.roll(im[...,0],-c,1)
    for _ in range(int(26*min(1,k*1.3))):
        y=int(r.integers(0,H-8));h=int(r.integers(2,38));x=int(r.integers(0,W-80));w=int(r.integers(80,620));d=int(r.normal(0,90*k));b=o[y:y+h,x:x+w].copy();xx_=min(W-b.shape[1],max(0,x+d));o[y:y+h,xx_:xx_+b.shape[1]]=b
    return o
def sweep_(im,m,u,x0=150,x1=1130):                                       # a streak of light that crosses the letters
    x=x0+(x1-x0)*u;b=np.exp(-((xx-x+(yy-360)*.45)/46)**2)*(m/255.);return cv2.add(im,(b[...,None]*np.array([150,125,105])).clip(0,255).astype('u1'))
DU=np.random.default_rng(9);DP=DU.random((420,3))
def dust(t,k):x=((DP[:,0]+t*.006*(.3+DP[:,2]))%1)*W;y=((DP[:,1]-t*.012*(.3+DP[:,2]))%1)*H;return splat(np.stack([x,y],1),np.full((420,3),1.)*np.array([1,.9,.8]),k*(.08+.35*DP[:,2]**3)*(1+.5*np.sin(t*1.3+DP[:,0]*40)))
# ------------------------------------------------------------------ what is drawn
def tl(l):big(l,'BLOODLINE',352,104,10,st=5.)
TT,TM=layer(tl);gy=np.interp(np.arange(H),[270,312,352],[1.,.93,.66])[:,None,None];TT=(TT*gy).astype('u1')
YT,YM=layer(lambda l:big(l,'2099',452,58,58,RD,1.,2.6));SW=Swarm(TT,52000,1);SY=Swarm(YT,12000,3)
NT,NM=layer(lambda l:mark(l,W/2,292,.98));SN=Swarm(NT,46000,5)
def ring_(n,seed):                                                       # the eye: fibres in depth around the pupil
    r=np.random.default_rng(seed);a=r.random(n)*6.2832;f=np.floor(a/6.2832*260);q=np.random.default_rng(1).random(261)[f.astype(int)];rad=.30+.70*r.random(n)**(.8+.6*q);a=(f+.5+r.normal(0,.10,n))/260*6.2832+.10*np.sin(rad*9+f);z=.22*np.sin(rad*7+q*6)*(1-rad)+.10*(rad-.3);b=(.35+.65*q)*np.where(rad>.93,1.5,1)*(.5+.8*np.exp(-((rad-.42)/.07)**2));return np.stack([rad*np.cos(a),rad*np.sin(a),z],1),b
EY,EB=ring_(70000,4);er=np.random.default_rng(6);EO=er.normal(0,1,EY.shape)
def eye(t,cx,cy,R,form,col,al=1.):
    k=(1-form);p=EY*(1+.04*np.sin(t*1.7))+EO*k*1.1;y_,x_=.42*math.sin(t*.8),.26*math.cos(t*.63);X=p[:,0]*math.cos(y_)+p[:,2]*math.sin(y_);Z=-p[:,0]*math.sin(y_)+p[:,2]*math.cos(y_);Y=p[:,1]*math.cos(x_)-Z*math.sin(x_);Z=p[:,1]*math.sin(x_)+Z*math.cos(x_);s=1/(1+Z*.35);return splat(np.stack([cx+X*R*s,cy+Y*R*s],1),np.ones((len(X),3))*np.array(col[::-1]),EB*al*.62)
def arcs(l,cx,cy,R,t,col,al):
    c=l.c;c.set_line_width(1.6)
    for q,sp,a0,le in((1.16,.55,0,1.9),(1.16,.55,3.14,1.1),(1.27,-.35,.8,2.6),(1.27,-.35,4.2,.5)):c.set_source_rgba(*col,al*.8);c.new_sub_path();c.arc(cx,cy,R*q,a0+t*sp,a0+t*sp+le);c.stroke()
def card(l,x,y,w,h,al,col=WH):
    c=l.c;r=10;c.new_sub_path();c.arc(x+w-r,y+r,r,-1.571,0);c.arc(x+w-r,y+h-r,r,0,1.571);c.arc(x+r,y+h-r,r,1.571,3.1416);c.arc(x+r,y+r,r,3.1416,4.712);c.close_path();c.set_source_rgba(*col,al*.055);c.fill_preserve();c.set_source_rgba(*col,al*.26);c.set_line_width(1.2);c.stroke()
IT=(('Violencia','Intensa y con sangre'),('Lenguaje','Palabras fuertes'),('Temas adultos','Delitos y crimen'),('Luces','Riesgo de epilepsia'))
def draw(t,n):
    im=np.zeros((H,W,3),'u1')
    if t<7.6:                                                            # 1. the name
        e=ss(.5,2.5,t);so=ss(2.15,2.75,t);bye=ss(6.55,7.5,t);im=dust(t,ss(0,1,t)*(1-bye))
        if so<1:im=cv2.add(im,SW.draw(e,t,1.,1-so*.8))
        if bye>0:
            im=cv2.add(im,SW.draw(1-bye*.92,t,1.5,(1-bye)**1.2,.7));im=cv2.add(im,SY.draw(1-bye*.92,t,1.5,(1-bye)**1.2,.7))
        k=so*(1-ss(6.5,6.72,t))
        if k>0:
            f=TT if not 3.05<t<3.9 else sweep_(TT,TM,(t-3.05)/.85,120,1200);im=cv2.add(im,dim(glow(f,34,.30),k));l=L();w=457*out(2.6,3.4,t);l.rect(W/2-w,384,2*w,2.6,RD,k)
            y=out(3.0,3.7,t);d=dim(YT,y);im=cv2.add(im,dim(glow(d,26,1.1),k));l.text('NEXUS ENGINE PRESENTA' if 0 else 'LA SANGRE NO SE OLVIDA',W/2,528,22,S3,(.90,.92,.95),ss(3.9,4.7,t)*k,9.5);a,_=l.img();im=cv2.add(im,glow(a,18,.6))
        g=.9*math.exp(-abs(t-2.62)*7)+(.45 if 4.92<t<5.06 else 0)+.55*ss(6.3,6.55,t)*(1-ss(6.6,7.,t));im=tear(im,n//2,g)
    elif t<12.0:                                                         # 2. the engine
        u=t-7.6;e=ss(.05,1.45,u);so=ss(1.2,1.65,u);bye=ss(3.45,4.2,u);im=dust(t,.8*ss(0,.5,u)*(1-bye))
        if so<1:im=cv2.add(im,SN.draw(e,t,1.05,1-so*.8,.3))
        if bye>0:im=cv2.add(im,SN.draw(1-bye*.92,t,1.4,(1-bye)**1.2,.3))
        k=so*(1-ss(3.4,3.6,u))
        if k>0:
            f=NT if not 1.8<u<2.5 else sweep_(NT,NM,(u-1.8)/.7,480,800);im=cv2.add(im,dim(glow(f,30,.45),k));l=L();q=out(1.4,2.3,u);l.text('NEXUS',W/2+8,506,46,'Michroma',WH,q*k,20+22*(1-q));l.text('ENGINE',W/2+8,548,19,S3,CY,ss(1.8,2.4,u)*k,17);a,_=l.img();im=cv2.add(im,glow(a,18,.5))
        im=tear(im,n//2,.7*math.exp(-abs(u-1.4)*8)+.4*ss(3.2,3.45,u)*(1-ss(3.5,3.9,u)))
    elif t<20.6:                                                         # 3. how old are you?
        u=t-12.;V=3.0;v=u-V;r=ss(V-.05,V+.35,u);col=tuple(a*(1-r)+b*r for a,b in zip(CY,RD));al=1-ss(8.,8.5,u);mv=ss(V-.1,V+.7,u);cx=W/2-330*mv;cy=310+45*mv;R=190-14*mv;im=dust(t,.6*al);im=cv2.add(im,eye(u,cx,cy,R,out(0,1.3,u)*(1-.75*ss(8.,8.6,u)),col,al));im=glow(im,16,.55);l=L();arcs(l,cx,cy,R,u,col,ss(.7,1.3,u)*al)
        if u<V+.1:
            q=ss(.5,.9,u)*(1-ss(V-.25,V,u));p=ss(.7,V-.35,u);y=cy+R*1.05*math.sin(u*3.1);l.rect(cx-R*1.3,y,R*2.6,1.6,CY,q*.9);l.text('VERIFICANDO EDAD',W/2,602,22,S6,WH,q,7);l.rect(W/2-190,630,380,2,WH,.16*q);l.rect(W/2-190,630,380*p,2,CY,q);l.text(f'{int(100*p)} %',W/2,668,20,S3,(.8,.84,.9),q,2)
        if v>0:
            l.text('+18',cx-5,cy+31,82,S6,WH,ss(.1,.4,v)*al,-1);x=590;l.text('Contenido solo',x,196,42,S6,WH,ss(.25,.65,v)*al,-.6,'l');l.text('para adultos',x,246,42,S6,WH,ss(.35,.75,v)*al,-.6,'l')
            for i,(a,b) in enumerate(IT):
                q=out(.7+.16*i,1.2+.16*i,v)*al;X=x+(i%2)*292;Y=284+(i//2)*96+14*(1-out(.7+.16*i,1.2+.16*i,v));card(l,X,Y,278,82,q);l.rect(X+18,Y+22,3,38,RD,q);l.text(a,X+36,Y+36,21,S6,WH,q,0,'l');l.text(b,X+36,Y+63,18,S3,(.74,.77,.82),q,0,'l')
            q=ss(1.9,2.4,v)*al;pr=ss(3.95,4.1,v);card(l,x,498,404,58,q,CY);l.rect(x+2,500,400*pr,54,CY,q*.92) if pr>0 else 0;l.text('Tengo 18 años o más',x+202,534,20,S6,(.02,.06,.08) if pr>.5 else CY,q,.4);card(l,x+420,498,150,58,q);l.text('Salir',x+495,534,20,S3,(.8,.82,.86),q,.4)
        a,m=l.img();im=over(im,glow(a,14,.35),m);im=tear(im,n//2,.85*math.exp(-abs(u-V)*8)+.5*ss(7.9,8.15,u)*(1-ss(8.3,8.6,u)))
    else:                                                                # 4. in
        u=t-20.6;k=ss(.15,.6,u)*(1-ss(4.1,4.75,u));l=L();c=l.c;im=dust(t,.8*k);q=out(.2,1.1,u);big(l,'BLOODLINE',340,54,7,WH,k,2.6);w=236*q;l.rect(W/2-w,362,2*w,2,RD,k);l.text('2099',W/2+13,404,27,'Michroma',RD,k*ss(.6,1.1,u),28);b=.55+.45*math.sin((u-1.3)*3.4-1.2);l.text('Tocá la pantalla para entrar',W/2,560,24,S3,WH,k*ss(1.3,1.9,u)*b,1.2);a,_=l.img();im=cv2.add(im,glow(a,20,.6));im=tear(im,n//2,.8*math.exp(-u*5)*(u>.12))
    return np.clip(im.astype('i2')+(GR[n%6]*.45).astype('i2')*(im.max(2,keepdims=True)>3),0,255).astype('u1')
if __name__=='__main__':
    if len(sys.argv)>1:
        F=[draw(float(x),int(float(x)*30)) for x in sys.argv[1].split(',')];cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(f,(853,480),interpolation=3) for f in F[i:i+2]]) for i in range(0,len(F),2)]));sys.exit()
    m=Mix(END+.1);r=np.random.default_rng(5)
    def air(t,d,g):x=T(d);u=x/d;m.add(bp(m.noise(d),1800,11000)*np.sin(np.pi*u)**2*np.repeat(r.random(len(x)//900+1),900)[:len(x)],t,g*.35,0,.6)
    m.drone(.2,7.2,[36.7,55,73.4],.65,340,2.,1.);air(.4,2.3,.9);m.rise(.9,1.72,1.);m.boom(2.62,1.6);m.glitch(2.6,.35,.7);m.whoosh(3.0,.9,.5);m.tone(3.1,293.7,3.5,.5,-.2);m.tone(3.7,440,3.5,.45,.25);m.tone(4.3,349.2,3.5,.4);m.glitch(4.92,.14,.7);m.glitch(6.35,.4,.7);air(6.5,1.1,.9)
    m.drone(7.6,4.6,[55,82.4,110],.4,700,.5,.8);air(7.65,1.4,.8);m.boom(9.,.6);m.glitch(8.95,.25,.6);[m.tone(9.05+.14*i,f,3,.42,(-1)**i*.4) for i,f in enumerate((329.6,493.9,659.3,987.8))];m.glitch(10.9,.3,.5);air(11.,1.,.7)
    m.drone(12.,8.7,[41.2,61.7],.6,300,.8,.5);[m.tone(12.7+.38*i,622.3,.35,.16+.02*i) for i in range(6)];m.rise(13.2,1.8,.7);m.boom(15.,1.);m.glitch(14.95,.3,.9);m.tone(15.,155.6,2.2,.6);m.tone(15.,164.8,2.2,.5);[m.click(15.75+.16*i,.8,1300+250*i) for i in range(4)];[m.thump(16.4+.9*i,.55,44,.35) for i in range(3)];m.tone(18.98,1174.7,.8,.5);m.tone(19.08,1568,1.2,.5);m.glitch(19.95,.35,.7);air(20.,.9,.8)
    m.boom(20.75,.9);m.drone(20.7,4.7,[36.7,73.4,110,146.8,174.6],.8,1000,.1,1.2);[m.tone(21.1+.5*i,f,3,.42,(-1)**i*.35) for i,f in enumerate((293.7,349.2,440,587.3))];m.save('tres2.wav');film('tres2',END,draw);join('tres2.mp4','tres2.wav','entrada_3_acceso_v2.mp4')
