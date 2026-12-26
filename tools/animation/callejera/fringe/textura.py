# 8 locks of fringe drawn hair by hair: colour, relief and cut-out. 2048x1024, one lock every 256 px, root at the top
import numpy as np,cv2,cairocffi as cairo
W,H=256,1024;K=2;rng=np.random.default_rng(4)
src=cv2.imread('/home/claude/v13/pelotex/Pelo_base.png',-1)[:,:,:3][:,140:500].astype(float);ramp=cv2.GaussianBlur(src.mean(1,keepdims=True).astype(np.float32),(1,0),0,sigmaY=30) if False else np.array([src[max(0,y-20):y+20].mean((0,1)) for y in range(1024)])
def tone(t):return ramp[np.clip(20+np.asarray(t)*330,0,1023).astype(int)]     # 18 cm of hair have the tones of the first 18 cm of the rest
KIND=[('b',0),('b',1),('b',2),('m',3),('m',4),('m',5),('w',6),('w',7)]
base=np.zeros((H,W*8,3),np.uint8);hgt=np.zeros((H,W*8),np.float32);al=np.zeros((H,W*8),np.uint8)
def smst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
for kind,ix in KIND:
    n,cl,span=dict(b=(620,7,.94),m=(300,4,.86),w=(46,3,.70))[kind]
    sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*K,H*K);c=cairo.Context(sf);c.set_line_cap(cairo.LINE_CAP_ROUND);sh=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*K,H*K);h=cairo.Context(sh);h.set_line_cap(cairo.LINE_CAP_ROUND)
    cx=(np.linspace(-.5,.5,cl)+rng.uniform(-.045,.045,cl))*span*.88;ctip=rng.uniform(.84,.985,cl);ctip[rng.integers(cl)]=.985;lean=rng.uniform(-.05,.05,cl);cw=rng.uniform(.8,1.25,cl)
    t=np.linspace(0,1,40);dep=np.sort(rng.random(n))
    for i in range(n):
        x0=rng.uniform(-.5,.5)*span*(1 if kind!='w' else .8);j=int(np.argmin(np.abs(cx-x0)+rng.uniform(0,.05,cl)));d=dep[i]
        L=min(.99,ctip[j]*rng.uniform(.80,1.)**(.6 if d>.5 else 1.)) if rng.random()>.10 else ctip[j]*rng.uniform(.62,.85)
        end=cx[j]+lean[j]+(x0-cx[j])*rng.uniform(.02,.30)*cw[j];k=smst(.42,1.,t)**1.15*(.96 if rng.random()>.05 else .3)
        wv=.010*np.sin(t*rng.uniform(3,7)+rng.uniform(0,6.3))*t+.006*np.sin(t*14+rng.uniform(0,6.3))*t
        x=(x0*(1-k)+end*k+wv+.5)*W*K;y=t*L*H*K
        col=tone(t*L)*1.40*(.74+.34*d)*rng.uniform(.88,1.12)*(1+.16*np.exp(-((t*L-.42)/.13)**2)*(d>.35))[:,None];col=np.clip(col*np.array([1,1,1])+rng.normal(0,2.5,3),0,255);w=rng.uniform(1.5,2.7)*K*(1.15 if kind=='b' else 1)
        for a in range(39):
            q=(1-smst(.70,1.,t[a]))*.86+.14;b,g,r=col[a]/255;lw=w*q
            for C_,rgb in((c,(r,g,b)),(h,(.25+.7*d,)*3)):
                C_.set_source_rgb(*rgb);C_.set_line_width(lw);C_.move_to(x[a],y[a]);C_.line_to(x[a+1],y[a+1]);C_.stroke()
    B=np.frombuffer(sf.get_data(),np.uint8).reshape(H*K,W*K,4).astype(np.float32);G=np.frombuffer(sh.get_data(),np.uint8).reshape(H*K,W*K,4)[:,:,0].astype(np.float32)
    a=B[:,:,3:4]/255;rgb=np.where(a>.02,B[:,:,:3]/np.maximum(a,.02),0);f=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)
    A=f(a[:,:,0]);C3=f(B[:,:,:3])/np.maximum(A,1/255)[:,:,None]
    # colour goes on past the cut so that no dark line shows at the edge
    m=(A>.35).astype(np.float32);acc=C3*m[:,:,None];ww=m.copy()
    for s in(2,5,12,30,80):
        nn=cv2.GaussianBlur(acc,(0,0),s);nw=cv2.GaussianBlur(ww,(0,0),s);fill=nn/np.maximum(nw,1e-5)[:,:,None];hole=(ww<.05)&(nw>.02);acc[hole]=fill[hole];ww[hole]=1
    acc[ww<.05]=tone(.8);X=slice(ix*W,ix*W+W);base[:,X]=np.clip(acc,0,255);hgt[:,X]=cv2.GaussianBlur(f(G),(0,0),.8);al[:,X]=np.clip(A*1.25*255,0,255)
def lay(m):   # two rows of four locks, 1024 x 1024
    q=np.zeros((1024,1024)+m.shape[2:],m.dtype)
    for i in range(8):q[(i//4)*512:(i//4)*512+512,(i%4)*256:(i%4)*256+256]=cv2.resize(m[:,i*256:i*256+256],(256,512),interpolation=cv2.INTER_AREA)
    return q
full=(base,al);al=cv2.multiply(lay(al),1.12);base=lay(base);hgt=lay(hgt)
base_=np.dstack([base,al]);cv2.imwrite('fleq_base.png',base_)
gx=cv2.Sobel(hgt/255,cv2.CV_32F,1,0,ksize=3)*.7;gy=cv2.Sobel(hgt/255,cv2.CV_32F,0,1,ksize=3)*.2;nz=np.ones_like(gx);l=np.sqrt(gx**2+gy**2+1);N=np.dstack([(nz/l*.5+.5),(gy/l*.5+.5),(-gx/l*.5+.5)])*255;cv2.imwrite('fleq_normal.png',N.astype(np.uint8))
occ=np.clip(150+hgt*.45,0,255);cv2.imwrite('fleq_orm.png',np.dstack([np.zeros_like(occ),np.full_like(occ,172),occ]).astype(np.uint8))
