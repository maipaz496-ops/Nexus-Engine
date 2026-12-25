exec(open('/home/claude/intro/base.py').read())
RD=(1,.07,.14);CY=(.35,.88,1.);WH=(1,1,1);GR_=(.56,.60,.66);S3,S6='Sora Light','Sora SemiBold';MODO=sys.argv[1] if len(sys.argv)>1 else 'movil'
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
def rich(l,parts,y,size,font=S6,tr=-1.):                                 # one centred line with words in colour
    c=l.c;c.select_font_face(font,0,0);c.set_font_size(size);w=[[c.text_extents(k)[4]+tr for k in p] for p,_ in parts];X=W/2-sum(map(sum,w))/2
    for (p,co),q in zip(parts,w):l.text(p,X,y,size,font,co,1,tr,'l');X+=sum(q)
def phones(l,cx,cy,r):
    c=l.c;c.set_source_rgb(1,1,1);c.set_line_width(6);c.new_sub_path();c.arc(cx,cy,r,math.pi,0);c.stroke()
    c.set_line_cap(1);c.set_line_width(20);[(c.move_to(cx+q*r,cy+10),c.line_to(cx+q*r,cy+32),c.stroke()) for q in(-1,1)]
SO=(.78,.81,.86)
def s1(l):big(l,'ADVERTENCIA',386,88,8,WH,1,3.6)
def s2(l):rich(l,[('Este juego contiene luces',WH)],270,60);rich(l,[('y destellos que pueden',WH)],344,60);rich(l,[('causar ',WH),('convulsiones',RD)],418,60);l.text('en personas con epilepsia fotosensible',W/2,496,27,S3,SO,1,.2)
def s3(l):rich(l,[('Si te sentís mal,',WH)],300,66);rich(l,[('dejá de jugar',RD)],382,66);l.text('Mareos, vista borrosa o movimientos que no controlás:',W/2,462,27,S3,SO,1,.2);l.text('pará enseguida y consultá a un médico',W/2,502,27,S3,SO,1,.2)
def word(p,sz):
    def f(l):l.text('Este juego contiene',W/2,268,32,S3,SO,1,.3);big(l,p,392,sz,6,RD,1,3.4)
    return f
def s8(l):rich(l,[('Los personajes y los hechos',WH)],344,56);rich(l,[('son ',WH),('ficción',RD)],414,56)
def s9(l):phones(l,W/2,250,44);rich(l,[('Mejor con auriculares',WH)],410,56)
SCR=[];_t=12.
for f_,d_ in((s1,2.),(s2,4.8),(s3,4.8),(word('VIOLENCIA',92),1.25),(word('SANGRE',92),1.25),(word('LENGUAJE FUERTE',66),1.45),(word('CRIMEN',92),1.35),(s8,3.),(s9,2.8)):
    a_,b_=layer(f_);SCR.append((_t,_t+d_,a_,b_,Swarm(a_,42000,20+len(SCR))));_t+=d_
T3=_t+.35;END=T3+6.2
def order(S):return np.argsort(S.P[:,0]+S.P[:,1]*.25)
OR=[order(q[4]) for q in SCR]
def morph(i,u,t):                                                        # the dust of one text becomes the next one
    A,B=SCR[i][4],SCR[i+1][4];a,b=OR[i],OR[i+1];d=np.linspace(0,.35,len(a));e=np.clip(u*1.35-d,0,1)[:,None];e=e*e*(3-2*e);k=4*e*(1-e);P=A.P[a]*(1-e)+B.P[b]*e+k*(flow(A.P[a],2.,t)*34+A.g*15);return splat(P,A.C[a]*(1-e)+B.C[b]*e,np.full(len(a),.8))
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
    elif t<T3:                                                           # 3. the warnings, one big text after another
        i=max(k for k,q in enumerate(SCR) if t>=q[0] or k==0);a,b,I,Mk,sw=SCR[i];im=dust(t,.8);h=.30;last=i==len(SCR)-1
        f=dim(glow(I,26,.32),1.);z=zoom(f,1+.010*(t-a))
        if i==0 and t-a<.75:im=cv2.add(im,sw.draw(ss(0,.72,t-a),t,1.,1-.8*ss(.55,.75,t-a),.35))
        ki=ss(a+(.5 if i==0 else h*.75),a+(.75 if i==0 else h*1.35),t);ko=1-ss(b-h*1.35,b-h*.75,t) if not last else 1
        im=cv2.add(im,dim(z,ki*ko))
        if i>0 and t<a+h*1.3:im=cv2.add(im,dim(morph(i-1,(t-a+h)/(2*h),t),1-ss(a+h*.8,a+h*1.3,t)))
        elif not last and t>b-h:im=cv2.add(im,morph(i,(t-b+h)/(2*h),t))
        if last and t>b-.45:q=ss(b-.45,T3,t);im=cv2.add(dim(im,1-q),sw.draw(1-q*.92,t,1.4,(1-q)**1.2,.5))
        im=tear(im,n//2,.55*math.exp(-abs(t-a-(.55 if i==0 else .05))*9))
    else:                                                                # 4. in
        u=t-T3;k=ss(.15,.6,u)*(1-ss(5.5,6.1,u));l=L();c=l.c;im=dust(t,.8*k);q=out(.2,1.1,u);big(l,'BLOODLINE',282,72,8,WH,k,3.4);w=316*q;l.rect(W/2-w,308,2*w,2.2,RD,k);l.text('2099',W/2+16,360,36,'Michroma',RD,k*ss(.6,1.1,u),36);v=out(1.2,1.9,u)*k;pu=ss(3.9,4.0,u)*(1-ss(4.15,4.4,u));cx,cy=W/2,520
        if MODO=='pc':
            c.save();c.translate(cx,cy);z=1+.02*math.sin(u*3.2)-.06*pu;c.scale(z,z);c.translate(-cx,-cy);x,y,w_,h_=cx-118,cy-40,236,80;c.new_sub_path();r=16
            for (px,py,a0) in((x+w_-r,y+r,-1.571),(x+w_-r,y+h_-r,0),(x+r,y+h_-r,1.571),(x+r,y+r,3.1416)):c.arc(px,py,r,a0,a0+1.571)
            c.close_path();c.set_source_rgba(1,1,1,v*(.05+.9*pu));c.fill_preserve();c.set_source_rgba(1,1,1,v*.9);c.set_line_width(2.4);c.stroke();co=(1-pu,)*3;l.text('ENTER',cx-22,cy+11,30,S6,co,v,3);l.line([(cx+88,cy-15),(cx+88,cy+3),(cx+62,cy+3)],3,co,v);l.line([(cx+70,cy-5),(cx+62,cy+3),(cx+70,cy+11)],3,co,v);c.restore();l.text('Apretá Enter para jugar',cx,cy+92,24,S3,SO,v,.6)
        else:
            for q_ in range(2):
                f=((u-1.3)/1.8+q_*.5)%1;c.new_sub_path();c.arc(cx,cy,50+58*f,0,7);c.set_source_rgba(*RD,v*(1-f)**1.6*.8*(u>1.3));c.set_line_width(2);c.stroke()
            c.new_sub_path();c.arc(cx,cy,50-5*pu,0,7);c.set_source_rgba(1,1,1,v*(.06+.94*pu));c.fill_preserve();c.set_source_rgba(1,1,1,v*.95);c.set_line_width(3);c.stroke();c.new_sub_path();c.arc(cx,cy,15+1.5*math.sin(u*3.4),0,7);c.set_source_rgba(*(RD if pu>.4 else WH),v);c.fill();l.text('Tocá para jugar',cx,cy+122,24,S3,SO,v,.6)
        a,_=l.img();im=cv2.add(im,glow(a,20,.5));im=tear(im,n//2,.8*math.exp(-u*5)*(u>.12)+.5*ss(4.9,5.3,u)*(1-ss(5.6,6.,u)))
    return np.clip(im.astype('i2')+(GR[n%6]*.45).astype('i2')*(im.max(2,keepdims=True)>3),0,255).astype('u1')
if __name__=='__main__':
    if len(sys.argv)>2:
        F=[draw(float(x),int(float(x)*30)) for x in sys.argv[2].split(',')];cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(f,(853,480),interpolation=3) for f in F[i:i+2]]) for i in range(0,len(F),2)]));sys.exit()
    m=Mix(END+.1);r=np.random.default_rng(5)
    def air(t,d,g):x=T(d);u=x/d;m.add(bp(m.noise(d),1800,11000)*np.sin(np.pi*u)**2*np.repeat(r.random(len(x)//900+1),900)[:len(x)],t,g*.35,0,.6)
    m.drone(.2,7.2,[36.7,55,73.4],.65,340,2.,1.);air(.4,2.3,.9);m.rise(.9,1.72,1.);m.boom(2.62,1.6);m.glitch(2.6,.35,.7);m.whoosh(3.0,.9,.5);m.tone(3.1,293.7,3.5,.5,-.2);m.tone(3.7,440,3.5,.45,.25);m.tone(4.3,349.2,3.5,.4);m.glitch(4.92,.14,.7);m.glitch(6.35,.4,.7);air(6.5,1.1,.9)
    m.drone(7.6,4.6,[55,82.4,110],.4,700,.5,.8);air(7.65,1.4,.8);m.boom(9.,.6);m.glitch(8.95,.25,.6);[m.tone(9.05+.14*i,f,3,.42,(-1)**i*.4) for i,f in enumerate((329.6,493.9,659.3,987.8))];m.glitch(10.9,.3,.5);air(11.,1.,.7)
    m.drone(12.,T3-12+.3,[36.7,55,58.3],.55,330,.8,.6);m.rise(11.5,1.05,.5)
    for i,q in enumerate(SCR):
        t0=q[0]+(.5 if i==0 else 0);m.glitch(t0,.22,.55);(m.boom(t0,.9) if i in(0,3) else m.thump(t0,1.,48,.6));air(t0-.35,.8,.5);m.tone(t0+.05,(293.7,349.2,329.6,220,220,220,220,293.7,440)[i],2.4,.32,(-1)**i*.3)
    x=T(.9);m.add(np.sin(2*np.pi*2350*x)*np.exp(-x*2)*np.minimum(1,x*30),SCR[1][0]+1.2,.02)
    m.boom(T3+.15,1.);m.drone(T3+.1,6.1,[36.7,73.4,110,146.8,174.6],.8,1000,.1,1.);[m.tone(T3+.5+.5*i,f,3,.42,(-1)**i*.35) for i,f in enumerate((293.7,349.2,440,587.3))];m.tone(T3+3.95,880,1.2,.5);m.tone(T3+4.05,1174.7,1.5,.5);m.boom(T3+4.0,.6);m.glitch(T3+5.,.4,.6)
    o='entrada_final_'+MODO;m.save(o+'.wav');film('t_'+MODO,END,draw);join('t_'+MODO+'.mp4',o+'.wav',o+'.mp4');print(END)
