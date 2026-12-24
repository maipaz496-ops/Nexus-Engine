import numpy as np,wave
R=22050;rng=np.random.default_rng(3)
def save(n,x,g=.9):x=x/np.abs(x).max()*g;w=wave.open(f'/home/claude/nexus-engine/assets/audio/park/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
def band(n,lo,hi,sl=0,s=0):
    f=np.fft.rfftfreq(n,1/R);r=np.random.default_rng(s);a=((f>lo)&(f<hi))*np.maximum(f,20.)**sl;return np.fft.irfft(a*np.exp(2j*np.pi*r.random(len(f))),n)   # periodic: loops without a click
n=R*2;t=np.arange(n)/R
w=lambda f:round(f*2)/2
m=sum(a*np.sin(2*np.pi*w(f)*t+p+.25*np.sin(2*np.pi*3*t)) for f,a,p in((110,.5,0),(220,1,.3),(331,.35,1),(440,.45,2),(662,.22,.5),(881,.16,1.4),(1322,.09,.2),(1760,.05,.9)));m*=1+.06*np.sin(2*np.pi*9*t);save('auto_motor',m+.05*band(n,200,3000,-.5,1)/.003*.003,.6)
x=band(n,40,2200,-1.,2);save('auto_rodar',x,.8)
x=band(n,700,3600,-.4,4);h=sum(np.sin(2*np.pi*w(f)*t+2.2*np.sin(2*np.pi*w(k)*t)) for f,k in((930,7),(1240,11),(1580,5)));save('auto_derrape',x/np.abs(x).max()+.38*h/3*(1+.5*band(n,1,14,0,8)/np.abs(band(n,1,14,0,8)).max()),.7)
n=int(R*.45);t=np.arange(n)/R;save('auto_puerta',np.exp(-t*26)*(np.sin(2*np.pi*88*t)+.6*np.sin(2*np.pi*143*t))+.5*np.exp(-t*60)*rng.standard_normal(n)+.35*np.exp(-np.maximum(t-.05,0)*70)*(t>.05)*rng.standard_normal(n)*.6,.8)
n=int(R*.8);t=np.arange(n)/R;save('auto_golpe',np.exp(-t*12)*(np.sin(2*np.pi*62*t)+.5*np.sin(2*np.pi*97*t))+.8*np.exp(-t*22)*rng.standard_normal(n)+sum(.12*np.exp(-t*(9+i))*np.sin(2*np.pi*f*t) for i,f in enumerate((640,910,1330,2050))),.95)
n=int(R*.9);t=np.arange(n)/R;c=np.zeros(n)
for f,s in((523.25,0),(783.99,.13),(1046.5,.26)):u=np.maximum(t-s,0);c+=(t>s)*np.sin(2*np.pi*f*u)*np.exp(-u*5.5)*np.minimum(1,u*120)
save('auto_inicio',c,.5)
