# the intro as the game plays it: 20:9, no prompt drawn (the app draws it), then the scene as a loop that waits for the touch
# python3 juego.py [stills t,t,..] -> entrada.mp4 (0..T7+3), escena.mp4 (12 s loop, silent), escena.wav (its sound), arranque.wav (the touch)
import sys,re
args=sys.argv[1:];sys.argv=['juego.py','movil']
b_=open('/home/claude/intro/base.py').read().replace('W,H,FPS=1280,720,30','W,H,FPS=1600,720,30').replace("'-crf','23'","'-crf','21','-profile:v','high','-level','4.0','-g','60'").replace("'-preset','veryfast'","'-preset','medium'").replace("'-pix_fmt','yuv420p'","'-pix_fmt','yuv420p','-movflags','+faststart'")
_o=open
def open(p,*a,**k):
    if str(p).endswith('intro/base.py'):
        import io;return io.StringIO(b_)
    return _o(p,*a,**k)
s=open('/home/claude/intro/cuatro.py').read();s=s[:s.index("if __name__=='__main__'")]
def sub(a,b,n=1):
    global s;assert s.count(a)==n,(a,s.count(a));s=s.replace(a,b)
sub('(150+ (t*620)%1500)','(310+ (t*620)%1500)');sub('x1=150+980*','x1=310+980*');sub('range(150,int(x1)+1,3)] or [(150,432),(151,432)]','range(310,int(x1)+1,3)] or [(310,432),(311,432)]')
sub('/.9,100,1220)','/.9,260,1380)');sub('/.7,480,800)','/.7,640,960)',2);sub('int(a*30)*43','int(a*38)*43');sub('END=T7+11.','END=T7+3.')
sub('z=(W/1600)*(1.0+.045*ss(0,11,t));cx,cy=800+18*ss(0,11,t),450','z=1.006+.018*(1-math.cos(math.tau*t/12));cx,cy=800+5*(1-math.cos(math.tau*t/12)),462;w_=t%12')
sub('(2.1<t<2.18 or 2.32<t<2.38 or 6.4<t<6.5 or 6.72<t<6.76)','(2.1<w_<2.18 or 2.32<w_<2.38 or 6.4<w_<6.5 or 6.72<w_<6.76)')
sub("im=dim(scene(u),ss(.1,1.6,u)*(1-ss(9.2,10.6,u)));l=L();prompt(l,u,ss(2.2,2.9,u)*(1-ss(9.1,9.6,u)));a,m=l.img();im=over(im,glow(a,10,.45),m);im[:36]=0;im[H-36:]=0;g=.5*math.exp(-abs(u-9.1)*7)*(u>8.7)","im=dim(scene(u),ss(.1,1.6,u))")
exec(s)
LP=12.
def loop(t,n):
    im=scene(3+t);k=ss(LP-1.5,LP,t)
    if k>0:im=cv2.addWeighted(im,1-k,scene(3+t-LP),k,0)
    return np.clip(im.astype('i2')+(GR[n%6]*.45).astype('i2'),0,255).astype('u1')
if __name__=='__main__':
    if args:
        F=[draw(float(x),int(float(x)*30)) if float(x)<END else loop(float(x)-END,0) for x in args[0].split(',')];cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(f,(960,432),interpolation=3) for f in F[i:i+2]]) for i in range(0,len(F),2)]));sys.exit()
    # ---- sound: one long mix, cut in three
    e=open('/home/claude/intro/electro.py').read();i=e.index("s_=open");j=e.index("m=Mix(");e=e[:i]+e[j:e.index("m.save('electro.wav')")]
    A,Z=e.split("# 4. the station");ini=Z.index("# level it");squ=Z[ini:]
    FIN=END;END=T7+24.;TW=2*np.pi;exec(A)
    d=17.6;charge(T7-1.0,1.35,1.);drop(T7+.35,1.1);growl(T7+.4,2.4,36.7,.45,.5);hum(T7+.2,d,1.25,50,1.,.3);x=T(d);w=lp(m.noise(d),380)*(.6+.4*np.sin(TW*x/12))*np.clip(x,0,1);m.add(w,T7,.30,0,.2)
    [arc(T7+q+k,l,g,p,300) for k in(0,12) for q,l,g,p in((2.1,.12,.9,.5),(2.32,.16,1.,.5),(4.3,.25,.35,.7),(6.4,.16,.9,.5),(6.72,.14,1.,.5),(9.4,.2,.3,-.6)) if q+k<16];cr=np.zeros(len(x))
    for i in(r.random(190)*(len(x)-100)).astype(int):cr[i:i+90]=r.normal(0,1,90)*np.exp(-np.arange(90)/22)*r.uniform(.2,1)
    m.add(bp(cr,900,7000)*np.clip(x/2,0,1),T7,.45,.1,.2)
    Q=T7+20.;charge(Q,.42,.9,160,3000);drop(Q+.40,1.3,2.);laser(Q+.44,1.2,0,True);arc(Q+.7,1.2,.7,0,360)
    exec(squ);m.save('/tmp/todo.wav');import wave
    y=np.frombuffer(wave.open('/tmp/todo.wav').readframes(10**9),'<i2').reshape(-1,2).astype('f8')/32768
    y=y*10**(-2.5/20);y=np.clip(y,-1,1);y=.62*np.tanh(y/.62)
    def put(p,a):q=wave.open(p,'wb');q.setnchannels(2);q.setsampwidth(2);q.setframerate(SR);q.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes());q.close()
    N=lambda t:int(round(t*SR));a=y[:N(FIN)].copy();n=N(.6);a[-n:]*=np.cos(np.linspace(0,np.pi/2,n))[:,None];put('/tmp/ent.wav',a)
    a=y[N(FIN):N(FIN+LP)].copy();n=N(1.5);k=np.linspace(0,np.pi/2,n)[:,None];a[:n]=a[:n]*np.sin(k)+y[N(FIN+LP):N(FIN+LP)+n]*np.cos(k);put('escena.wav',a)
    a=y[N(Q):N(Q+3.2)].copy();n=N(.8);a[-n:]*=np.linspace(1,0,n)[:,None];put('arranque.wav',a)
    END=FIN;film('g_ent',END,draw);film('escena',LP,loop)
    subprocess.check_call(['ffmpeg','-v','error','-y','-i','g_ent.mp4','-i','/tmp/ent.wav','-map','0:v','-map','1:a','-c:v','copy','-af','lowpass=f=15000','-c:a','aac','-aac_coder','fast','-b:a','256k','-movflags','+faststart','entrada.mp4'])
