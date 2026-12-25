import numpy as np,cv2,cairocffi as ca,math,subprocess,os,sys
W,H,FPS=1280,720,30
def ss(a,b,x):x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)
def out(a,b,x):x=min(1,max(0,(x-a)/(b-a)));return 1-(1-x)**3
def win(t,a,b,fi=.4,fo=.4):return ss(a,a+fi,t)*(1-ss(b-fo,b,t))
class L:                                                                 # one transparent layer drawn with cairo, BGR on black (added)
    def __init__(s):s.a=np.zeros((H,W,4),'u1');s.sf=ca.ImageSurface.create_for_data(memoryview(s.a).cast("B"),ca.FORMAT_ARGB32,W,H);s.c=ca.Context(s.sf);s.c.set_antialias(ca.ANTIALIAS_BEST)
    def text(s,t,x,y,size,font,col=(1,1,1),al=1.,track=0.,align='c',outline=0):
        c=s.c;c.select_font_face(font,0,1 if font in('Rajdhani','Syncopate','Anton') and font!='Anton' else 0);c.set_font_size(size);w=[c.text_extents(k)[4]+track for k in t];tot=sum(w)-track;X=x-tot/2 if align=='c' else x if align=='l' else x-tot;c.set_source_rgba(*col,al)
        for k,q in zip(t,w):
            c.move_to(X,y);c.text_path(k);X+=q
        if outline:c.set_line_width(outline);c.stroke()
        else:c.fill()
        return tot
    def poly(s,P,col,al=1.):s.c.set_source_rgba(*col,al);s.c.move_to(*P[0]);[s.c.line_to(*q) for q in P[1:]];s.c.close_path();s.c.fill()
    def line(s,P,w,col,al=1.):s.c.set_source_rgba(*col,al);s.c.set_line_width(w);s.c.set_line_join(1);s.c.set_line_cap(1);s.c.move_to(*P[0]);[s.c.line_to(*q) for q in P[1:]];s.c.stroke()
    def rect(s,x,y,w,h,col,al=1.):s.c.set_source_rgba(*col,al);s.c.rectangle(x,y,w,h);s.c.fill()
    def img(s):s.sf.flush();return s.a[...,:3].copy(),s.a[...,3].copy()
def glow(im,r=18,k=1.):q=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),r/4);return cv2.addWeighted(im,1,cv2.resize(q,(W,H)),k,0)
def dim(im,k):return cv2.convertScaleAbs(im,alpha=max(0,k))
def over(bg,fg,al,k=1.):a=cv2.merge([al]*3).astype('f4')*(k/255);return cv2.add((bg*(1-a)).astype('u1'),cv2.convertScaleAbs(fg,alpha=k))
def zoom(im,z,dx=0,dy=0):return cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]),(W,H),flags=1)
yy,xx=np.mgrid[0:H,0:W].astype('f4');R2=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2;VIG=np.clip(1.08-.42*R2,0,1)[...,None]
_r=np.random.default_rng(1);GR=[(_r.normal(0,3,(H,W,1))).astype('i2').repeat(3,2) for _ in range(6)]
def grade(im,n,vig=True):x=(im*VIG).astype('i2') if vig else im.astype('i2');return np.clip(x+GR[n%6],0,255).astype('u1')
def clip(p):
    q=subprocess.Popen(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);o=[]
    while True:
        b=q.stdout.read(W*H*3)
        if len(b)<W*H*3:break
        o.append(np.frombuffer(b,'u1').reshape(H,W,3))
    return o
# the engine's mark, redrawn as its facets (480 px picture)
BL,BD,CY,CD,WH,GY=(.09,.41,1.),(.05,.30,.84),(.19,.77,1.),(.05,.60,.90),(1,1,1),(.83,.85,.90)
N=[([(125,150),(187,113),(171,163),(125,306)],BL),([(187,113),(285,190),(278,210),(190,143)],BL),([(187,113),(190,155),(171,163)],BD),([(171,163),(190,143),(266,212),(266,243)],BD),([(285,190),(266,212),(266,243)],BD),
   ([(295,112),(295,151),(276,174),(258,151)],CY),([(295,151),(276,174),(287,178)],CD),([(295,112),(337,139),(295,215),(266,245),(295,151)],WH),([(337,139),(355,151),(300,275),(266,245),(295,215)],GY),
   ([(355,165),(355,320),(294,360),(310,303)],BL),([(294,360),(310,303),(288,322)],CY),([(217,229),(310,303),(291,322),(217,262)],CY),([(217,262),(291,322),(294,360),(198,275)],CD),([(217,229),(217,262),(198,275)],CD),
   ([(184,197),(217,229),(147,332),(127,320)],WH),([(217,229),(192,290),(186,360),(147,332)],GY),([(192,290),(223,319),(186,360)],CY),([(192,290),(204,303),(186,360)],CD)]
def mark(l,cx,cy,sc,f=lambda i:(0,0,1.)):
    for i,(P,c) in enumerate(N):dx,dy,al=f(i);al>0 and l.poly([(cx+(x-240)*sc+dx,cy+(y-236)*sc+dy) for x,y in P],c,al)
def film(name,dur,draw):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',name+'.tmp.mp4'],stdin=subprocess.PIPE)
    for k in range(int(dur*FPS)):p.stdin.write(draw(k/FPS,k).tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(name+'.tmp.mp4',name+'.mp4')
# ------------------------------------------------------------------ sound
SR=48000
def T(d):return np.arange(int(d*SR))/SR
def lp(x,f):
    from scipy.signal import butter,sosfilt;return sosfilt(butter(2,min(f,SR*.45),fs=SR,output='sos'),x)
def bp(x,a,b):
    from scipy.signal import butter,sosfilt;return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
class Mix:
    def __init__(s,d):s.n=int(d*SR);s.a=np.zeros((s.n,2));s.w=np.zeros((s.n,2));s.r=np.random.default_rng(3)
    def add(s,x,t,g=1.,pan=0.,wet=.3):
        i=int(t*SR);x=np.asarray(x)
        if i<0:x=x[-i:];i=0
        x=x[:max(0,s.n-i)];st=np.stack([x*math.cos((pan+1)*math.pi/4),x*math.sin((pan+1)*math.pi/4)],1)*g*1.4 if x.ndim==1 else x*g;s.a[i:i+len(x)]+=st;s.w[i:i+len(x)]+=st*wet
    def noise(s,d):return s.r.normal(0,1,int(d*SR))
    def thump(s,t,g=1.,f=46,d=.5):x=T(d);s.add(np.sin(2*np.pi*(f*x+ (30/18)*(1-np.exp(-x*18))))*np.exp(-x*9)*np.minimum(1,x*300),t,g,0,.25)
    def beat(s,t,g=1.):s.thump(t,g,48,.45);s.thump(t+.24,g*.7,42,.45)
    def boom(s,t,g=1.):
        x=T(4.5);y=np.sin(2*np.pi*(34*x+(60/7)*(1-np.exp(-x*7))))*np.exp(-x*1.3)+.5*lp(s.noise(4.5),180)*np.exp(-x*2.2)*3+.25*bp(s.noise(4.5),900,5000)*np.exp(-x*16);s.add(np.tanh(y*1.5),t,g*.8,0,.7)
    def rise(s,t,d,g=1.):
        x=T(d);u=x/d;n=s.noise(d);y=(bp(n,300,1200)*(1-u)+bp(n,2000,9000)*u)*u**2.5+.25*np.sin(2*np.pi*np.cumsum(90+500*u**3)/SR)*u**3;s.add(y*np.minimum(1,(d-x)*60),t,g*.6,0,.4)
    def whoosh(s,t,d=.7,g=1.,pan=0):x=T(d);u=x/d;s.add(bp(s.noise(d),250,3500)*np.sin(np.pi*u)**3,t,g*.7,pan,.4)
    def drone(s,t,d,notes,g=1.,cut=600,fi=1.5,fo=1.5,mv=.12):
        x=T(d);e=np.clip(x/fi,0,1)*np.clip((d-x)/fo,0,1);o=[]
        for ch in(0,1):
            y=0
            for f in notes:
                for k,dt in enumerate((-.35,0,.4)):p=(f*(1+dt*.004*(1 if ch else -1))*x+s.r.random())%1;y=y+(2*p-1)*.33
            o.append(lp(y/len(notes),cut)*(1-mv+mv*np.sin(2*np.pi*.17*x+ch)))
        s.add(np.stack(o,1)*e[:,None],t,g*.6,0,.4)
    def tone(s,t,f,d=1.5,g=1.,pan=0):x=T(d);s.add((np.sin(2*np.pi*f*x)+.4*np.sin(4.01*np.pi*f*x)*np.exp(-x*3)+.18*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*12))*np.exp(-x*3.2)*np.minimum(1,x*400),t,g*.35,pan,.9)
    def glitch(s,t,d=.25,g=1.):
        x=T(d);n=int(SR/s.r.uniform(300,900));y=np.repeat(s.r.normal(0,1,len(x)//n+1),n)[:len(x)];y*=np.repeat(s.r.random(len(x)//1600+1)>.4,1600)[:len(x)];s.add(np.tanh(y)*.5,t,g*.5,s.r.uniform(-.6,.6),.25)
    def click(s,t,g=1.,f=2400):x=T(.03);s.add(np.sin(2*np.pi*f*x)*np.exp(-x*220),t,g*.3,s.r.uniform(-.3,.3),.15)
    def rain(s,t,d,g=1.,fi=1,fo=1):
        x=T(d);e=np.clip(x/fi,0,1)*np.clip((d-x)/fo,0,1);s.add(np.stack([bp(s.noise(d),600,9000)*.5+lp(s.noise(d),500)*1.2 for _ in(0,1)],1)*e[:,None],t,g*.12,0,.1)
    def save(s,p):
        from scipy.signal import fftconvolve;x=T(2.6);out=[]
        for ch in(0,1):ir=np.random.default_rng(7+ch).normal(0,1,len(x))*np.exp(-x*2.4);ir=lp(ir,5200);ir/=np.sqrt((ir**2).sum());out.append(s.a[:,ch]+.8*fftconvolve(s.w[:,ch],ir)[:s.n])
        y=np.stack(out,1);y/=np.percentile(np.abs(y),99.9)+1e-9;y=np.tanh(y*1.05)*.88;n=int(.6*SR);y[-n:]*=np.linspace(1,0,n)[:,None]
        import wave;w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes());w.close()
def join(v,a,o):subprocess.check_call(['ffmpeg','-v','error','-y','-i',v,'-i',a,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o])
