exec(open('/home/claude/intro/base.py').read())
A,B_,D_,HE=[clip(f'/tmp/shv_in/{k}.mp4') for k in 'abdh'];g=lambda c,i:c[min(len(c)-1,max(0,int(i)))];CY_=(.25,.85,1);MG=(1,.16,.55)
def bars(im,k):h=int(58*k);im=im.copy();im[:h]=0;im[H-h:]=0;return im
def draw(t,n):
    if t<6.4:
        im=dim(g(A,t*29),.92*ss(0,1.6,t));q=win(t,1.9,5.7,.8,.6)
        if q>0:im=dim(im,1-.45*q);l=L();mark(l,W/2,290,.80+.012*t,lambda i:(0,0,ss(1.9+.03*i,2.5+.03*i,t)*q));l.text('NEXUS',W/2+8,478,46,'Michroma',(1,1,1),q*ss(2.7,3.3,t),20);l.text('ENGINE',W/2+11,520,25,'Rajdhani',(.7,.85,1),q*ss(3.,3.6,t),25);a,m=l.img();im=over(im,glow(a,26,.7),m)
        im=dim(im,1-ss(6.0,6.4,t))
    elif t<12.2:
        u=t-6.4;k=win(t,6.4,12.2,.5,.45);im=cv2.GaussianBlur(dim(g(B_,u*28),.30),(0,0),3);l=L();q=out(.3,.9,u);l.rect(640-470*q,206,940*q,2,MG,.9);l.rect(640-470*q,512,940*q,2,MG,.9);l.text('+18',300,408,150,'Anton',(1,1,1),ss(.4,.8,u),2)
        l.text('SOLO PARA ADULTOS',446,276,46,'Rajdhani',(1,1,1),ss(.5,1.,u),4,'l')
        for i,s in enumerate(('Violencia intensa y sangre','Lenguaje fuerte  ·  Delitos y temas para adultos','Luces intermitentes: pueden afectar a personas con epilepsia')):l.text(s,448,330+i*43,28 if i<2 else 25,'Rajdhani Medium',(.90,.92,.95),ss(.9+i*.35,1.35+i*.35,u),.6,'l')
        l.text('Esta es una historia de ficción. No es apta para menores de 18 años.',448,474,22,'Rajdhani Medium',(.62,.66,.72),ss(2.2,2.8,u),.6,'l');a,m=l.img();im=dim(over(im,glow(a,18,.4),m),k)
    elif t<17.0:
        u=t-12.2;im=dim(g(HE,8+u*28),ss(0,.5,u)*(1-ss(4.25,4.75,u)));l=L();q=win(u,1.,4.2,.6,.4);l.text('AÑO 2099',86,600,30,'Michroma',(1,1,1),q,8,'l');l.text('Distrito Hikaru',88,636,25,'Rajdhani Medium',CY_,q*ss(1.5,2.,u),3,'l');a,m=l.img();im=over(im,glow(a,14,.6),m)
    elif t<17.9:im=np.zeros((H,W,3),'u1')
    else:
        u=t-17.9;im=g(D_,u*28);fl=math.exp(-u*3.2);im=dim(im,(.42+.5*(1-out(.0,1.2,u)))*ss(0,.12,u));z=1.10-.10*out(0,.6,u)+.006*u
        l=L();c=l.c;c.save();c.translate(W/2,330);c.scale(z,z);c.translate(-W/2,-330);l.text('BLOODLINE',W/2,392,176,'Anton',(1,1,1),1,20);c.restore();a,m=l.img();l2=L();c=l2.c;c.save();c.translate(W/2,330);c.scale(z,z);c.translate(-W/2,-330);l2.text('BLOODLINE',W/2,392,176,'Anton',MG,1,20,outline=5);c.restore();b,_=l2.img()
        fk=1-.35*(1 if 1.05<u<1.13 or 1.32<u<1.38 else 0);im=over(cv2.add(im,glow(dim(b,.55*fk),46,1.5)),dim(a,fk),m)
        l=L();q=out(.9,1.7,u);l.rect(640-330*q,440,660*q,3,CY_);l.text('2099',W/2,520,58,'Michroma',CY_,q,46);l.text('LA SANGRE NO SE OLVIDA',W/2,574,25,'Rajdhani',(1,1,1),ss(2.2,3.,u),11);a,m=l.img();im=over(cv2.add(im,glow(a,26,.9)),a,m);r=im[446:0:-1] if 0 else None;im=cv2.addWeighted(im,1,np.full_like(im,255),.55*fl,0) if u<1 else im;im=dim(im,1-ss(7.0,7.8,u))
    return bars(grade(im,n),1)
if __name__=='__main__':
    if len(sys.argv)>1:
        F=[draw(float(x),int(float(x)*30)) for x in sys.argv[1].split(',')];cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(f,(853,480)) for f in F[i:i+2]]) for i in range(0,len(F),2)]));sys.exit()
    m=Mix(25.8);m.rain(0,16.9,1.);m.rain(17.9,7.8,.9,.3,1.5);m.drone(0,17,[36.7,55,73.4],.6,420,2.5,.6);m.drone(1.8,5,[146.8,220,293.7],.22,1500,1.2,1.4);[m.tone(2.+.45*i,f,3.,.45,(-1)**i*.4) for i,f in enumerate((293.7,440,587.3,659.3))];m.thump(1.9,.7,40,1.)
    m.whoosh(6.1,.8,.7);m.boom(6.45,.5);m.drone(6.4,6,[41.2,61.7],.4,500,.4,.6);[m.tone(6.9+.35*i,164.8,1.5,.22) for i in range(3)];[m.thump(12.3+.62*i,.55+.05*i,44,.4) for i in range(8)];m.drone(12.2,4.8,[73.4,110,130.8],.35,1100,.8,.3);m.tone(13.2,587.3,3,.3,.3);m.tone(14.6,523.3,3,.3,-.3);m.rise(14.0,3.05,1.2)
    m.boom(17.9,1.6);m.drone(18,7.7,[36.7,73.4,110,146.8,174.6],.95,1300,.05,2.4);[m.tone(18.9+.7*i,f,3.5,.5,(-1)**i*.3) for i,f in enumerate((293.7,349.2,440,587.3,523.3,440))];m.boom(20.7,.4);m.save('dos.wav');film('dos',25.7,draw);join('dos.mp4','dos.wav','entrada_2_la_ciudad.mp4')
