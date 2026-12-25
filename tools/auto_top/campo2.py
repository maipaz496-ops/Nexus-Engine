"""the hypercar as one smooth function. x forward, y left, z up, metres, ground z=0"""
import numpy as np
from base import sp as _sp,ss,smax,smin,G
def sp(p):                                                              # straight runs with a short bend at each knot: flat facets and crisp folds
    x,y=np.array(sorted(p)).T;return lambda t:sum(w*np.interp(np.clip(t+d,x[0],x[-1]),x,y) for d,w in((-.03,.25),(0,.5),(.03,.25)))
_smax,_smin=smax,smin
smax=lambda a,b,k:_smax(a,b,k*.30);smin=lambda a,b,k:_smin(a,b,k*.30)
import os
V=os.environ.get('FRENTE','A')
XF,XR,RF,RR=1.40,-1.36,.345,.362
# fuselage: a drop with the cabin far forward
fw=sp([(-2.35,.20),(-1.9,.34),(-1.2,.52),(-.5,.66),(.2,.70),(.8,.66),(1.3,.56),(1.8,.46),(2.15,.40),(2.38,.34)])
ft=sp([(-2.4,.70),(-1.9,.80),(-1.0,1.00),(-.25,1.085),(.10,1.075),(1.12,.735),(1.9,.50),(2.42,.33)])
fb=sp([(-2.4,.42),(-2.0,.34),(-1.4,.20),(-.8,.13),(1.6,.13),(2.1,.17),(2.42,.20)])
def pod(y,z,yc,zc,wy,hz,n):
    u=np.abs((y-yc)/wy);v=np.abs((z-zc)/hz);c=np.where(n>2.5,.70,.60);return (np.maximum(np.maximum(u,v),(u+v)*c)-1)*np.minimum(wy,hz)/1.15
def fus(x,y,z):
    t,b,w=ft(x),fb(x),fw(x);zc=b+(t-b)*.40;up=z>zc;hz=np.where(up,t-zc,zc-b);n=np.where(up,2.15,3.2);return smax(pod(y,z,0,zc,w,hz,n),np.maximum(x-2.36,-2.24-x),.05)
ftz=sp([(.45,.52),(.85,.665),(1.30,.745),(1.55,.735),(2.05,.545),(2.3,.43)])
fwy=sp([(.45,.07),(.75,.135),(1.1,.185),(1.45,.205),(1.8,.190),(2.1,.150),(2.3,.09)])
fyc=sp([(.45,.90),(.9,.845),(1.4,.815),(1.9,.785),(2.3,.72)])
def ffen(x,y,z):t=ftz(x);b=.17+.10*ss(1.2,.4,x);return smax(pod(np.abs(y),z,fyc(x),(t+b)/2,fwy(x),(t-b)/2,2.7),np.maximum(x-2.26,.47-x),.04)
rtz=sp([(.15,.60),(-.35,.74),(-1.10,.880),(-1.55,.885),(-2.30,.755),(-2.4,.74)])
rwy=sp([(.15,.12),(-.2,.175),(-.7,.205),(-1.3,.235),(-1.8,.225),(-2.3,.17)])
ryc=sp([(.15,.80),(-.3,.795),(-.8,.785),(-1.4,.780),(-1.9,.765),(-2.35,.72)])
def rfen(x,y,z):t=rtz(x);b=.17+.30*ss(-1.7,-2.3,x);return smax(pod(np.abs(y),z,ryc(x),(t+b)/2,rwy(x),(t-b)/2,2.8),np.maximum(x-.10-.35*(z-.45),-2.30+.35*np.maximum(.72-z,0)-x),.03)
fh=sp([(-2.2,.92),(-1.4,.97),(-.6,.93),(0,.90),(.7,.93),(1.4,.99),(1.9,.96),(2.2,.86),(2.4,.70)])
def sill(x,y,z):a=np.abs(y);w=fh(x)-.045*ss(.95,.0,x)*ss(-.9,-.1,x);t=.215+.05*G(x-.2,.6);return smax(smax(a-w,np.abs(z-(t+.105)/2)-(t-.105)/2,.02),np.maximum(x-2.40+.32*(a/.95)**2.5,-2.12-x),.02)
def bridge(x,y,z):                                                      # what ties the fenders to the drop: a wing in front, a deck behind
    a=np.abs(y);t=.40+.05*ss(2.2,1.5,x);f=smax(np.maximum(a-.82,1.62-x),np.maximum(np.abs(z-t)-.030,x-2.12+.12*a),.02);d=rtz(x)-.20-.10*np.abs(a-.55);r=smax(np.maximum(a-.80,x+.95),np.maximum(np.abs(z-d)-.05,-2.24-x),.02);return np.minimum(f,r)
lip=dict(A=.400,B=.385,C=.420)[V]
def nx(a):return dict(A=2.40-.24*a-.25*np.maximum(a-.55,0),B=2.46-.44*a,C=2.38-.05*a-.95*np.maximum(a-.58,0))[V]
def hood(x,y,z):                                                        # flat panels: a spine, two valleys, a sharp lip, and a face that leans back under it
    a=np.abs(y);top=np.interp(x,[.8,1.12,1.9,2.2,2.5],[.76,.725,.535,.455,lip-.03])
    c=dict(A=.022*np.maximum(1-a/.30,0)-.06*np.maximum(a-.30,0)+.17*np.maximum(a-.58,0),B=.050*np.maximum(1-a/.34,0)-.09*np.maximum(a-.34,0)+.24*np.maximum(a-.62,0),C=-.030*np.maximum(1-a/.26,0)+.10*np.maximum(a-.52,0))[V]*ss(.9,1.5,x)+.135*ss(.57,.68,a)*G(x-1.38,.40)
    face=x-nx(a)+.55*np.maximum(lip-z,0)+1.6*np.maximum(z-lip,0);return smax(smax(smax(smax(z-top-c,face,.03),a-.90,.04),.92-x,.05),.16-z,.02)
def slots(x,y,z):
    a=np.abs(y);dp=1.86-x
    if V=='A':d=np.maximum.reduce([.40+1.0*(z-.19)-a,a-.86-.10*(z-.2),z-(.300+.13*(a-.40)),.196-z,dp]);c=np.maximum.reduce([a-.34+.9*(z-.2),np.abs(z-.232)-.034,1.98-x]);return np.minimum(d,c)
    if V=='B':return np.maximum.reduce([.085+.25*(z-.19)-a,a-.86+.45*(z-.2),z-(.312+.045*a),.196-z,dp])
    c=np.maximum.reduce([a-.50+.75*np.maximum(z-.26,0)+.9*np.maximum(.26-z,0),z-.335,.196-z,1.95-x]);d=np.maximum.reduce([.62+.42*(.42-z)-a,a-.885,z-.425,.200-z,dp]);return np.minimum(c,d)
def arch(x,y,z):a=np.abs(y);return np.minimum(np.maximum(np.hypot(x-XR,z-RR)-RR-.030,.60-a),np.maximum(np.hypot(x-XF,z-RF)-RF-.032,  .665-a))
def mouth(x,y,z):a=np.abs(y);yc=ryc(x);return np.maximum(x-.6,0)*9+pod(a,z,yc-.015,.455-.0*x,.125,.150,3.)+np.maximum(-(x+.75),0)*.3   # side intakes that run into the rear pods
def F(x,y,z):
    f=smin(fus(x,y,z),smin(ffen(x,y,z),rfen(x,y,z),.02),.035);f=smin(f,sill(x,y,z),.045);b_=bridge(x,y,z);f=smin(f,b_ if V!='B' else np.where(x>.2,9.,b_),.060)
    if 1:f=smin(f,hood(x,y,z),.05);f=smax(f,-slots(x,y,z),.012);f=smax(f,-arch(x,y,z),.012)
    ex=np.maximum(pod(np.abs(y),z,.0,.50,.30,.085,3.),x+2.06);return smax(f,-ex,.012)
def grad(P,e=1.2e-3,fn=F):
    x,y,z=P.T;return np.stack([fn(x+e,y,z)-fn(x-e,y,z),fn(x,y+e,z)-fn(x,y-e,z),fn(x,y,z+e)-fn(x,y,z-e)],1)/(2*e)
