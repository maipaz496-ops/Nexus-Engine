# sound of the intro: electricity. Runs over the finished films: python3 electro.py
s_=open('/home/claude/intro/cuatro.py').read();exec(open('/home/claude/intro/base.py').read())
T1,T2,T3_,T4,T5,T6,T7=7.6,12.2,16.2,19.4,24.8,31.6,40.8;END=T7+11.;TW=2*np.pi
m=Mix(END+.1);r=np.random.default_rng(21);drv=lambda x,k:np.tanh(x*k)/np.tanh(k)
def arc(t,d,g=1.,pan=0.,dens=260,pitch=100):                              # a discharge: a crack, then sparks chopped by the current
    x=T(d);n=len(x);e=np.zeros(n);q=r.random(int(dens*d))**1.5*n
    for i in q.astype(int):
        L=int(r.integers(30,420));j=min(n,i+L);e[i:j]+=r.uniform(.2,1)*np.exp(-np.arange(j-i)/(L*.28))
    hum=.35+.65*np.abs(np.sin(TW*pitch*x+3*np.sin(TW*7*x)))**6;y=bp(m.noise(d),1400,12500)*np.minimum(e,2.2)*hum;y+=.5*bp(m.noise(d),250,1500)*np.minimum(e,1.5)*hum;c=int(.012*SR);y[:c]+=r.normal(0,1,c)*np.linspace(2.4,0,c)
    m.add(drv(y*(1-x/d)**.7,1.9),t,g*1.55,pan,.35)
def zap(t,g=1.,pan=0.,d=.30,f0=7000,f1=70):                               # a bolt that falls
    x=T(d);f=f1+(f0-f1)*np.exp(-x*26);p=TW*np.cumsum(f)/SR;y=np.sin(p+2.6*np.sin(p*1.51))*np.exp(-x*8)+.5*bp(m.noise(d),2500,14000)*np.exp(-x*30);m.add(drv(y,2.),t,g*.80,pan,.5)
def charge(t,d,g=1.,f0=70,f1=1900):                                       # a coil filling up
    x=T(d);u=x/d;f=f0*(f1/f0)**(u**1.6);p=TW*np.cumsum(f)/SR;tr=.55+.45*np.sin(TW*np.cumsum(5+38*u**2)/SR);y=(np.sin(p+1.8*np.sin(p*.5))+.45*np.sign(np.sin(p*1.005)))*tr*u**1.4+.55*bp(m.noise(d),2500,12000)*u**3*tr;m.add(drv(y*np.minimum(1,(d-x)*90),1.4),t,g*.62,0,.35)
def hum(t,d,g=1.,f=50,fi=.8,fo=.8):                                       # a live transformer
    x=T(d);e=np.clip(x/fi,0,1)*np.clip((d-x)/fo,0,1);fl=.8+.2*np.sin(TW*.6*x)*np.sin(TW*1.7*x);o=[]
    for ch in(0,1):y=sum(np.sin(TW*f*k*x*(1+.0007*(ch-.5))+k)*a for k,a in((1,.45),(2,.6),(3,.4),(4,.45),(6,.42),(8,.34),(12,.26),(16,.2),(24,.12)));o.append(drv(y,.8)+.05*bp(m.noise(d),3000,9000)*np.abs(np.sin(TW*f*x))**4*3)
    m.add(np.stack(o,1)*(e*fl)[:,None],t,g*.11,0,.15)
def growl(t,d,f,g=1.,rate=3.):                                            # synth bass that opens and closes
    x=T(d);o=[]
    for ch in(0,1):
        y=sum(2*((f*k*x*(1+c*(1 if ch else -1))+r.random())%1)-1 for k,c in((1,.002),(1,-.004),(2,.003),(.5,0)))/4;a,b,c_=lp(y,140),lp(y,650),lp(y,2600);w=.5+.5*np.sin(TW*rate*x-1.5);o.append(drv(a*1.2+b*w*1.5+c_*w**3*1.8,2.4))
    m.add(np.stack(o,1)*(np.minimum(1,x*60)*np.clip((d-x)/.25,0,1)*np.exp(-x*.5))[:,None],t,g*.42,0,.2)
def drop(t,g=1.,d=2.6):                                                   # the blow: a bolt over a falling sub
    x=T(d);p=TW*np.cumsum(31+150*np.exp(-x*9))/SR;y=drv(np.sin(p)+.3*np.sin(2*p),1.8)*np.exp(-x*1.7);m.add(y,t,g*1.1,0,.35);zap(t,g*1.1,0,.45,9000,40);arc(t+.02,.75,g*.9,-.3,420);arc(t+.10,.9,g*.7,.35,300)
def data(t,d,g=1.):                                                       # packets of bits
    k=0.
    while k<d:q=.022+.02*r.random();x=T(q);f=float(r.choice([900,1350,1800,2700,3600,5400]));m.add(np.sign(np.sin(TW*f*x))*np.sin(np.pi*x/q),t+k,g*.17,r.uniform(-.7,.7),.3);k+=q*r.choice([1,1,2,3])
def laser(t,g=1.,pan=0,up=False):x=T(.55);u=x/.55;f=300*(9**(u if up else 1-u));p=TW*np.cumsum(f)/SR;m.add((np.sin(p)+.3*np.sin(p*2.01))*np.exp(-x*5)*np.minimum(1,x*200),t,g*.42,pan,.9)
def on(t,g=1.):charge(t-.55,.55,g*.55,140,2600);zap(t,g*.8,0,.3);arc(t,.45,g*.6,r.uniform(-.4,.4));x=T(1.4);m.add(sum(np.sin(TW*f*x) for f in(110,164.8,220.5,331))/4*np.exp(-x*2.4)*(.6+.4*np.sign(np.sin(TW*50*x))),t,g*.30,0,.6)
# 1. the name: the coil charges, the bolt writes it
hum(.1,7.5,1.,50,2.2,.7);[arc(q,d,g,p,140) for q,d,g,p in((.5,.35,.35,-.7),(1.05,.25,.4,.6),(1.5,.4,.5,-.2),(1.95,.5,.6,.4))];charge(.6,2.02,1.2);drop(2.62,1.6);growl(2.7,3.6,36.7,.9,2.6);laser(2.75,1.,-.5,True)
[(zap(q,.55,p,.22,3200,55),arc(q+.03,.35,.45,p)) for q,p in((3.45,-.4),(4.6,.3),(5.75,-.1))];laser(3.4,.8,.5);arc(4.92,.22,1.,.2,500);charge(5.75,.75,.7,200,3400);arc(6.3,1.1,.9,0,520);data(6.4,1.,.9)
# 2. and 3. the studio and the engine
hum(T1,T3_-T1+.3,.75,50,.5,.5);arc(T1+.15,.9,.45,-.4,150);on(T1+1.2,1.3);growl(T1+1.25,2.3,41.2,.6,2.);laser(T1+1.75,.8,.3,True);arc(T1+3.5,.75,.7,.3,420)
arc(T2+.1,.8,.45,.4,150);on(T2+1.15,1.3);growl(T2+1.2,2.3,49.,.6,3.);laser(T2+1.65,.8,-.3,True);data(T2+1.6,.6,.8);arc(T2+3.4,.5,.6,-.3,400)
# made with: three contacts close
hum(T3_,T7-T3_+.2,.55,50,.4,1.);[(zap(T3_+.25+.16*i,.6,(i-1)*.7,.2,4200,110),arc(T3_+.27+.16*i,.25,.4,(i-1)*.7)) for i in range(3)]
# texts: a contact, then the packets that write them
for A,g in((T4,.8),(T5,1.),(T6,1.25)):zap(A+.12,g,0,.35,6000,48);arc(A+.14,.5,g*.7,r.uniform(-.3,.3));data(A+.2,1.25,1.1);growl(A+.15,1.6,36.7,.5*g,4.);[arc(A+q,.18,.22,r.uniform(-.8,.8),120) for q in r.uniform(1.8,4.6,3)]
[(arc(q-.42,.35,.5,0,420)) for q in(T5,T6)]
# 4. the station: power lines over the road, a lamp that fails, a drum on fire, then the start
charge(T7-1.0,1.35,1.);drop(T7+.35,1.1);d=END-T7;hum(T7+.2,d-.4,1.25,50,1.,1.8);growl(T7+.4,4.5,36.7,.45,.5);x=T(d);w=lp(m.noise(d),380)*(.6+.4*np.sin(x*.7))*np.clip(x,0,1)*np.clip((d-x)/2,0,1);m.add(w,T7,.30,0,.2)
[arc(T7+q,l,g,p,300) for q,l,g,p in((2.1,.12,.9,.5),(2.32,.16,1.,.5),(4.3,.25,.35,.7),(6.4,.16,.9,.5),(6.72,.14,1.,.5),(7.6,.2,.3,-.6))];cr=np.zeros(len(x))
for i in(r.random(120)*(len(x)-100)).astype(int):cr[i:i+90]=r.normal(0,1,90)*np.exp(-np.arange(90)/22)*r.uniform(.2,1)
m.add(bp(cr,900,7000)*np.clip(x/2,0,1),T7,.45,.1,.2);charge(T7+7.7,.92,.7,90,2600);drop(T7+8.65,1.3,2.);laser(T7+8.7,1.2,0,True);arc(T7+9.0,1.3,.7,0,360)
# level it: quiet stretches come up, blows stay under the ceiling
from scipy.ndimage import maximum_filter1d,uniform_filter1d
def squeeze(a):
    b=480;p=np.abs(a).max(1);p=p[:len(p)//b*b].reshape(-1,b).max(1);p=uniform_filter1d(maximum_filter1d(p,9),13)+1e-4;ref=np.percentile(p,97);g=(p/ref)**-.45;g=np.minimum(g,3.2);return np.interp(np.arange(len(a)),np.arange(len(g))*b+b/2,g)[:,None]
q=squeeze(m.a);m.a*=q;m.w*=q;m.save('electro.wav')
for k in('movil','pc'):subprocess.check_call(['ffmpeg','-v','error','-y','-i',f't_{k}.mp4','-i','electro.wav','-map','0:v','-map','1:a','-c:v','copy','-af','lowpass=f=15000,volume=-2.5dB,alimiter=limit=0.6:level=0','-c:a','aac','-aac_coder','fast','-b:a','320k','-movflags','+faststart',f'entrada_v5_{k}.mp4'])
