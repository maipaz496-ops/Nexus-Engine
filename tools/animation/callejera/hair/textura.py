# Atlas 2048x1024, 8 columns of 256: 0-2 dense (closed locks), 3-5 cards with feathered sides and split ends, 6 sparse, 7 flyaways. Root at the top.
import numpy as np,cv2,cairocffi as cairo
W,H,K=256,1024,2;rng=np.random.default_rng(11)
old=cv2.imread('pelo_base.png',-1)[:,:,:3].astype(np.float32)[:,140:500]
ramp=cv2.GaussianBlur(old.mean(1,keepdims=True),(1,0),0,sigmaX=.1,sigmaY=25).reshape(-1,3) if False else np.array([old[max(0,y-25):y+25].mean((0,1)) for y in range(1024)])
ramp*=1.0
yy=np.arange(1024)/1024;ramp=np.dstack([cv2.GaussianBlur(ramp[:,q:q+1].astype(np.float32),(1,121),30) for q in range(3)])[:,0];ramp*=(.80+.20*np.clip((yy-.03)/.14,0,1))[:,None]          # darker roots
ramp_=ramp
sub=lambda k:.74 if k=='d' else 1.
def smst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def tone(t):return ramp[np.clip(np.asarray(t)*1023,0,1023).astype(int)]
base=np.zeros((H,W*8,3),np.uint8);hg=np.zeros((H,W*8),np.float32);al=np.zeros((H,W*8),np.uint8);idm=np.full((H,W*8),.5,np.float32)
def lines(c,x,y,cols,w):
    n=len(x)
    for a in range(n-1):
        b,g,r=cols[a]/255;c.set_source_rgb(r,g,b);c.set_line_width(w[a]);c.move_to(x[a],y[a]);c.line_to(x[a+1],y[a+1]);c.stroke()
for ix in range(8):
    kind='d' if ix<3 else 'c' if ix<6 else 's' if ix==6 else 'f';n=dict(d=950,c=520,s=70,f=14)[kind]
    sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*K,H*K);c=cairo.Context(sf);sh=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*K,H*K);h=cairo.Context(sh);h.set_antialias(cairo.ANTIALIAS_DEFAULT)
    for q in(c,h):q.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind=='d':
        for y in range(0,H*K,8):
            b=g=r=.72*.6;c.set_source_rgb(r,g,b);c.rectangle(0,y,W*K,9);c.fill()
        h.set_source_rgb(.2,.5,0);h.paint()
    t=np.linspace(0,1,34);dep=np.sort(rng.random(n));cl=dict(d=9,c=9,s=7,f=6)[kind];cx=np.sort(rng.uniform(-.42,.42,cl));ctip=rng.uniform(.74,.985,cl);ctip[rng.integers(cl)]=.985
    clt=rng.uniform(.93,1.07,cl);warm=rng.normal(0,1,(cl,3))*.014
    for i in range(n):
        d=dep[i];j=rng.integers(cl)
        if kind=='d':x0=rng.uniform(-.52,.52);end=x0+rng.uniform(-.05,.05);L=1.02;k=t;j=int(np.argmin(np.abs(cx-x0)))
        else:
            span=.80 if kind=='c' else .86;x0=np.clip(rng.normal(0,.27),-.5,.5)*span/.8 if kind=='c' else rng.uniform(-.46,.46);x0=np.clip(x0,-.47,.47);j=int(np.argmin(np.abs(cx-x0)+rng.uniform(0,.10,cl)))
            L=ctip[j]*(rng.uniform(.80,1) if rng.random()>.14 else rng.uniform(.45,.8));end=cx[j]*.9+(x0-cx[j])*rng.uniform(.15,.75);k=smst(.35,1.,t)**1.3
            if kind=='f':end=x0+rng.uniform(-.12,.12);k=t;L=rng.uniform(.55,.98)
        wv=(.012*np.sin(t*rng.uniform(4,9)+rng.uniform(0,6.3))+.005*np.sin(t*rng.uniform(14,22)+rng.uniform(0,6.3)))*t**.5
        x=(x0*(1-k)+end*k+wv+.5)*W*K;x=np.clip(x,5,W*K-5) if kind!='d' else x;y=t*L*H*K
        col=np.tile(np.clip(153*((.66+.46*d)*clt[j]*rng.uniform(.92,1.08)*1.04+warm[j]+rng.normal(0,.006,3)),0,255),(34,1))
        w=rng.uniform(1.3,2.3)*K*(1.5 if kind in'sf' else 1.0)*np.ones(34) if kind=='d' else rng.uniform(1.4,2.4)*K*(1.25 if kind in'sf' else 1.)*(1-.55*smst(.72,1,t))
        lines(c,x,y,col,w);lines(h,x,y,np.tile([0,255*rng.random(),255*(.25+.7*d)],(34,1)),w)
    B=np.frombuffer(sf.get_data(),np.uint8).reshape(H*K,W*K,4).astype(np.float32);G=np.frombuffer(sh.get_data(),np.uint8).reshape(H*K,W*K,4).astype(np.float32);Q=G[:,:,1];G=G[:,:,2];f=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)
    A=f(B[:,:,3])/255;C3=f(B[:,:,:3])/np.maximum(A,1/255)[:,:,None]
    if kind!='d':
        m=(A>.3).astype(np.float32);acc=C3*m[:,:,None];ww=m.copy()
        for s in(2,5,12,30,80):
            nn=cv2.GaussianBlur(acc,(0,0),s);nw=cv2.GaussianBlur(ww,(0,0),s);fl=nn/np.maximum(nw,1e-5)[:,:,None];ho=(ww<.05)&(nw>.02);acc[ho]=fl[ho];ww[ho]=1
        acc[ww<.05]=153;C3=acc
    C3=C3/153*ramp_[:,None]*sub(kind);X=slice(ix*W,ix*W+W);base[:,X]=np.clip(C3,0,255);hg[:,X]=cv2.GaussianBlur(f(G),(0,0),.9);idm[:,X]=np.clip(f(Q)/255/np.maximum(A,.05),0,1);al[:,X]=255 if kind=='d' else np.clip(A*1.35*255,0,255)
cv2.imwrite('n_base.png',np.dstack([base,al]))
mean=ramp_[300:700].mean(0);cv2.imwrite('s_base.png',np.dstack([np.clip(base/np.maximum(ramp_[:,None],1)*mean,0,255).astype(np.uint8),al]))
h_=cv2.GaussianBlur(hg,(0,0),1.2);loc=cv2.GaussianBlur(hg,(0,0),9);gap=np.clip((loc-h_)/70+.12,0,1);gap[al<90]=0
cv2.imwrite('s_orm.png',(np.dstack([gap,.56+.12*(idm-.5),idm])*255).astype(np.uint8))
gx=cv2.Sobel(hg/255,cv2.CV_32F,1,0,ksize=3)*.45;gy=cv2.Sobel(hg/255,cv2.CV_32F,0,1,ksize=3)*.1;l=np.sqrt(gx**2+gy**2+1);cv2.imwrite('n_normal.png',(np.dstack([1/l*.5+.5,gy/l*.5+.5,-gx/l*.5+.5])*255).astype(np.uint8))

f=cv2.imread('fleq_base.png',-1);k=f[:,:,:3].astype(np.float32)
for r in(0,512):k[r:r+512]*=(.84+.16*np.clip(np.arange(512)/170,0,1))[:,None,None]
cv2.imwrite('nf_base.png',np.dstack([np.clip(k,0,255).astype(np.uint8),f[:,:,3]]))
q=cv2.imread('fleq_normal.png').astype(np.float32)/127.5-1;q[:,:,1:]*=.5;q/=np.linalg.norm(q,axis=2,keepdims=True);cv2.imwrite('nf_normal.png',((q+1)*127.5).astype(np.uint8))

fh=cv2.imread('fleq_orm.png')[:,:,2].astype(np.float32);lo=cv2.GaussianBlur(fh,(0,0),6);idf=np.clip(.5+(fh-lo)/40,0,1);cv2.imwrite('sf_orm.png',(np.dstack([np.clip((lo-fh)/40,0,1),np.full_like(idf,.58),idf])*255).astype(np.uint8))
fm=np.array([cv2.blur(f[r:r+512,:,:3].astype(np.float32),(1,1)).mean(1) for r in(0,512)]);o=[]
for a,r in enumerate((0,512)):o.append(f[r:r+512,:,:3]/cv2.GaussianBlur(fm[a][:,None],(1,151),40)*mean)
cv2.imwrite('sf_base.png',np.dstack([np.clip(np.vstack(o),0,255).astype(np.uint8),f[:,:,3]]))
