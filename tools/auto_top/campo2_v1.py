"""the hypercar as one smooth function. x forward, y left, z up, metres, ground z=0"""
import numpy as np
from base import sp as _sp,ss,smax,smin,G
sp=lambda p:_sp(sorted(p))
XF,XR,RF,RR=1.40,-1.36,.345,.362
# fuselage: a drop with the cabin far forward
fw=sp([(-2.35,.20),(-1.9,.34),(-1.2,.52),(-.5,.66),(.2,.70),(.8,.66),(1.3,.56),(1.8,.46),(2.15,.40),(2.38,.34)])
ft=sp([(-2.4,.70),(-2.0,.775),(-1.4,.90),(-.8,1.025),(-.2,1.090),(.25,1.070),(.7,.945),(1.1,.760),(1.5,.625),(1.9,.545),(2.2,.470),(2.42,.40)])
fb=sp([(-2.4,.42),(-2.0,.34),(-1.4,.20),(-.8,.13),(1.6,.13),(2.1,.17),(2.42,.20)])
def pod(y,z,yc,zc,wy,hz,n):
    a=(np.abs((y-yc)/wy)**n+np.abs((z-zc)/hz)**n)**(1/n);return (a-1)*np.minimum(wy,hz)
def fus(x,y,z):
    t,b,w=ft(x),fb(x),fw(x);zc=b+(t-b)*.40;up=z>zc;hz=np.where(up,t-zc,zc-b);n=np.where(up,2.15,3.2);return smax(pod(y,z,0,zc,w,hz,n),np.maximum(x-2.36,-2.24-x),.05)
ftz=sp([(.45,.50),(.75,.60),(1.1,.715),(1.42,.755),(1.75,.700),(2.05,.580),(2.3,.44)])
fwy=sp([(.45,.07),(.75,.135),(1.1,.185),(1.45,.205),(1.8,.190),(2.1,.150),(2.3,.09)])
fyc=sp([(.45,.90),(.9,.845),(1.4,.815),(1.9,.785),(2.3,.72)])
def ffen(x,y,z):t=ftz(x);b=.17+.10*ss(1.2,.4,x);return smax(pod(np.abs(y),z,fyc(x),(t+b)/2,fwy(x),(t-b)/2,2.7),np.maximum(x-2.26,.47-x),.04)
rtz=sp([(.15,.52),(-.2,.665),(-.7,.800),(-1.2,.880),(-1.5,.885),(-1.9,.830),(-2.25,.745),(-2.4,.70)])
rwy=sp([(.15,.12),(-.2,.175),(-.7,.205),(-1.3,.235),(-1.8,.225),(-2.3,.17)])
ryc=sp([(.15,.80),(-.3,.795),(-.8,.785),(-1.4,.780),(-1.9,.765),(-2.35,.72)])
def rfen(x,y,z):t=rtz(x);b=.17+.30*ss(-1.7,-2.3,x);return smax(pod(np.abs(y),z,ryc(x),(t+b)/2,rwy(x),(t-b)/2,2.8),np.maximum(x-.10-.35*(z-.45),-2.30+.35*np.maximum(.72-z,0)-x),.03)
fh=sp([(-2.2,.92),(-1.4,.97),(-.6,.93),(0,.90),(.7,.93),(1.4,.99),(1.9,.96),(2.2,.86),(2.4,.70)])
def sill(x,y,z):a=np.abs(y);w=fh(x)-.045*ss(.95,.0,x)*ss(-.9,-.1,x);t=.215+.05*G(x-.2,.6);return smax(smax(a-w,np.abs(z-(t+.105)/2)-(t-.105)/2,.02),np.maximum(x-2.40+.32*(a/.95)**2.5,-2.12-x),.02)
def bridge(x,y,z):                                                      # what ties the fenders to the drop: a wing in front, a deck behind
    a=np.abs(y);t=.40+.05*ss(2.2,1.5,x);f=smax(np.maximum(a-.82,1.62-x),np.maximum(np.abs(z-t)-.030,x-2.12+.12*a),.02);d=rtz(x)-.20-.10*np.abs(a-.55);r=smax(np.maximum(a-.80,x+.95),np.maximum(np.abs(z-d)-.05,-2.24-x),.02);return np.minimum(f,r)
def arch(x,y,z):a=np.abs(y);return np.minimum(np.maximum(np.hypot(x-XR,z-RR)-RR-.030,.60-a),np.maximum(np.hypot(x-XF,z-RF)-RF-.032,.62-a))
def mouth(x,y,z):a=np.abs(y);yc=ryc(x);return pod(a,z,yc-.015,.455-.0*x,.125,.150,3.)+np.maximum(-(x+.75),0)*.3   # side intakes that run into the rear pods
def F(x,y,z):
    f=smin(fus(x,y,z),smin(ffen(x,y,z),rfen(x,y,z),.02),.035);f=smin(f,sill(x,y,z),.045);f=smin(f,bridge(x,y,z),.060);f=smax(f,-arch(x,y,z),.012);f=smax(f,-np.maximum(mouth(x,y,z),-.72-x),.018)
    ex=np.maximum(pod(np.abs(y),z,.0,.50,.30,.085,3.),x+2.06);return smax(f,-ex,.012)
def grad(P,e=1.2e-3,fn=F):
    x,y,z=P.T;return np.stack([fn(x+e,y,z)-fn(x-e,y,z),fn(x,y+e,z)-fn(x,y-e,z),fn(x,y,z+e)-fn(x,y,z-e)],1)/(2*e)
