"""Nube: the body as one smooth function. x forward, y left, z up, metres, ground z=0. F<0 inside."""
import numpy as np
from scipy.interpolate import make_interp_spline
def sp(p):
    x,y=np.array(p).T;f=make_interp_spline(x,y,k=3,bc_type='natural');a,b=x[0],x[-1];return lambda t:f(np.clip(t,a,b))
def ss(a,b,t):t=np.clip((t-a)/(b-a),0,1);return t*t*t*(t*(6*t-15)+10)
G=lambda t,s:np.exp(-(t/s)**2)
def smax(a,b,k):h=np.sqrt((a-b)**2+k*k);return .5*(a+b+h)-.0*k
def smin(a,b,k):return -smax(-a,-b,k)
XR,XF,RW,TW=-1.42,1.44,.355,.80                                         # axles, wheel radius, wheel centre plane
top=sp([(-2.45,.835),(-2.0,.865),(-1.45,.885),(-.8,.875),(0,.862),(.7,.858),(1.2,.828),(1.65,.765),(2.0,.672),(2.3,.545),(2.5,.42)])
roof=sp([(-2.5,.70),(-2.05,.800),(-1.65,.955),(-1.2,1.095),(-.7,1.195),(-.2,1.238),(.2,1.215),(.6,1.105),(1.0,.935),(1.4,.735),(1.7,.57)])
wid=sp([(-2.5,.86),(-2.0,.925),(-1.42,.955),(-.7,.925),(0,.905),(.7,.915),(1.5,.962),(2.0,.930),(2.5,.84)])
cab=sp([(-2.4,.36),(-1.9,.475),(-1.4,.600),(-.9,.690),(-.3,.745),(.3,.752),(.8,.715),(1.2,.655),(1.7,.55)])
def W(x,z):                                                             # flank
    zs=.70+.035*ss(1.2,-1.6,x)                                          # shoulder crease height
    w=wid(x)-.30*np.maximum(z-zs,0)**1.6*2.2-.10*np.maximum(.40-z,0)**1.5
    mid=ss(-1.05,-.45,x)*ss(1.10,.55,x);w=w-.046*mid*G(z-(.47+.07*(x*-.35)),.135)+.012*mid*G(z-.235,.05)   # light-catching hollow over the sill
    for xa,k,s in((XR,.040,.52),(XF,.030,.47)):w=w+k*G(x-xa,s)*ss(.12,.45,z)*ss(1.0,.66,z)
    return w
def T(x,y):
    a=np.abs(y);t=top(x)-.055*(a/.9)**2.4
    t=t+.092*G(a-.775,.20)*G(x-1.38,.56)+.070*G(a-.745,.19)*G(x+1.45,.62)-.018*G(a,.33)*ss(.8,1.5,x)*ss(2.25,1.7,x)   # fender crests, hollow bonnet
    return t
def nose(y,z):a=np.abs(y)/.95;return 2.335-.300*a**2.7-.42*np.maximum(z-.43,0)**2-.5*np.maximum(.30-z,0)**2
def tail(y,z):a=np.abs(y)/.95;return -2.315+.17*a**3.2+.55*np.maximum(.74-z,0)**2.0+.9*np.maximum(z-.80,0)**1.5
def floor(x,y):return .150+.05*ss(1.7,2.4,x)+.16*ss(-1.75,-2.35,x)
def Wc(x,z):return cab(x)-.40*(z-.90)-.35*np.maximum(z-1.08,0)**2
def Tc(x,y):return roof(x)-.085*(np.abs(y)/.62)**2.2
def lower(x,y,z):
    a=np.abs(y);f=smax(a-W(x,z),(z-T(x,y))*.96,.050);f=smax(f,(x-nose(y,z))*.95,.060);f=smax(f,(tail(y,z)-x)*.95,.045);return smax(f,floor(x,y)-z,.03)
def cabin(x,y,z):return smax(smax((np.abs(y)-Wc(x,z))*.93,(z-Tc(x,y))*.93,.060),(-2.12-x)*.9,.05)
def arch(x,y,z):
    d=np.minimum(np.hypot(x-XR,z-RW),np.hypot(x-XF,z-RW));return np.maximum(d-.388,.67-np.abs(y))
def shell(x,y,z):return smin(lower(x,y,z),smax(cabin(x,y,z),.62-z,.02),.030)
def intake(x,y,z):                                                      # lower grille opening and side air curtains
    a=np.abs(y);m=np.maximum.reduce([np.abs(z-(.285+.03*a))-.036,a-.56+.4*(z-.285),2.02-x]);s=np.maximum.reduce([a*.0+np.abs(z-.385)-.105,np.abs(a-.765+.22*(z-.385))-.026,1.98-x]);return np.minimum(m,s)
def rear(x,y,z):a=np.abs(y);return np.maximum.reduce([z-.345-.02*(a/.7)**2,a-.66+.3*(z-.3),x+2.02])
def F(x,y,z):
    f=shell(x,y,z);f=smax(f,-arch(x,y,z),.010);f=smax(f,-smax(intake(x,y,z),-(shell(x,y,z)+.10),.01),.020);return smax(f,-smax(rear(x,y,z),-(shell(x,y,z)+.09),.01),.012)
def grad(f,P,e=1.5e-3):
    x,y,z=P.T;g=np.stack([f(x+e,y,z)-f(x-e,y,z),f(x,y+e,z)-f(x,y-e,z),f(x,y,z+e)-f(x,y,z-e)],1)/(2*e);return g
def snap(f,P,n=4):
    for _ in range(n):
        g=grad(f,P);v=f(*P.T);s=np.clip(v/np.maximum((g**2).sum(1),.15),-.01,.01);P=P-g*s[:,None]
    return P
