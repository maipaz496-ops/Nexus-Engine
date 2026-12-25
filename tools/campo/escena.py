import bpy,numpy as np,math,json,sys,cv2,os
from mathutils import Vector,Matrix
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
rng=np.random.default_rng(3); W,H,S=1601,1301,5.; X0,Y0=1000.,-3500.
h=np.fromfile('alt2.bin','f4').reshape(H,W); V=dict(np.load('vias.npz'))
_x=X0+S*np.arange(W); _y=Y0+S*np.arange(H); _d=np.hypot(np.maximum(np.maximum(1190-_x,_x-3215),0)[None],np.maximum(np.maximum(-960-_y,_y-560),0)[:,None]); _w=np.clip(1-_d/110,0,1); _w=_w*_w*(3-2*_w); h=(h*(1-_w)+5.2*_w).astype('f4'); hs=gaussian_filter(h,3)
def at(x,y,a=h): x=np.asarray(x,float).ravel(); y=np.asarray(y,float).ravel(); u=((x-X0)/S).clip(0,W-1.01); v=((y-Y0)/S).clip(0,H-1.01); i=u.astype(int); j=v.astype(int); u-=i; v-=j; return (a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v
def vn(x,y,s): 
    i=np.floor(x).astype(np.int64); j=np.floor(y).astype(np.int64); u=x-i; w=y-j; u=u*u*(3-2*u); w=w*w*(3-2*w)
    def g(a,b): n=(a*374761393+b*668265263+s*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffffff)/16777216.
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-w)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*w
def fb(x,y,s,o): t=0;a=.5; 
def fbm(x,y,s,o):
    t=0.;a=.5
    for k in range(o): t=t+a*(vn(x,y,s+k)*2-1); x,y=x*1.62+y*1.18,-x*1.18+y*1.62; a*=.5
    return t
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=bpy.context.collection
# ---------------------------------------------------------------- materials
def mat(name,col=(.5,.5,.5),rough=.7,metal=0.,emit=None,es=1.,dirt=0.,scale=.6,bump=0.,rust=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if dirt or bump:
        g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=9; l.new(g.outputs['Position'],t.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.62; l.new(t.outputs['Fac'],r.inputs[0])
        x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*(rust or (.30,.21,.13)),1); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=dirt; l.new(r.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],x.inputs[0]); l.new(x.outputs[2],b.inputs['Base Color'])
        if bump: bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; l.new(t.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def ground():
    m=bpy.data.materials.new('suelo'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.15
    a=n.new('ShaderNodeVertexColor'); a.layer_name='c'; g=n.new('ShaderNodeNewGeometry'); ts=[]
    for s_,d in ((.035,8),(.6,8),(5.,5)): t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s_; t.inputs['Detail'].default_value=d; t.inputs['Roughness'].default_value=.62; l.new(g.outputs['Position'],t.inputs['Vector']); ts.append(t)
    prev=a.outputs[0]
    for t,lo,hi in ((ts[0],.55,1.45),(ts[1],.45,1.5),(ts[2],.6,1.4)):
        r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=lo; r.inputs[4].default_value=hi; l.new(t.outputs['Fac'],r.inputs[0]); x=n.new('ShaderNodeVectorMath'); x.operation='SCALE'; l.new(prev,x.inputs[0]); l.new(r.outputs[0],x.inputs[3]); prev=x.outputs[0]
    l.new(prev,b.inputs['Base Color'])
    b1=n.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.55; b1.inputs['Distance'].default_value=2.5; l.new(ts[1].outputs['Fac'],b1.inputs['Height']); b2=n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.5; b2.inputs['Distance'].default_value=.12; l.new(ts[2].outputs['Fac'],b2.inputs['Height']); l.new(b1.outputs[0],b2.inputs['Normal']); 
    sn=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['True Normal'],sn.inputs[0]); st=n.new('ShaderNodeMapRange'); st.inputs[1].default_value=.90; st.inputs[2].default_value=.70; l.new(sn.outputs[2],st.inputs[0]); wp=n.new('ShaderNodeVectorMath'); wp.operation='MULTIPLY_ADD'; wp.inputs[1].default_value=(6,6,6); l.new(ts[0].outputs['Color'],wp.inputs[0]); l.new(g.outputs['Position'],wp.inputs[2]); prev=b2.outputs[0]; dark=None
    for s_,di in ((.11,3.),(.42,.9),(1.7,.25)):
        mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.55); l.new(wp.outputs[0],mp.inputs[0]); vo=n.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=s_; l.new(mp.outputs[0],vo.inputs[0]); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=.16; l.new(vo.outputs[0],r.inputs[0]); bp=n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=di; l.new(st.outputs[0],bp.inputs['Strength']); l.new(r.outputs[0],bp.inputs['Height']); l.new(prev,bp.inputs['Normal']); prev=bp.outputs[0]
        q=n.new('ShaderNodeMath'); q.operation='SUBTRACT'; q.inputs[0].default_value=1; l.new(r.outputs[0],q.inputs[1]); q2=n.new('ShaderNodeMath'); q2.operation='MULTIPLY'; l.new(q.outputs[0],q2.inputs[0]); l.new(st.outputs[0],q2.inputs[1]); q3=n.new('ShaderNodeMath'); q3.operation='MULTIPLY_ADD'; q3.inputs[1].default_value=-.5; q3.inputs[2].default_value=1; l.new(q2.outputs[0],q3.inputs[0]); x=n.new('ShaderNodeVectorMath'); x.operation='SCALE'; cl=b.inputs['Base Color'].links[0].from_socket; l.new(cl,x.inputs[0]); l.new(q3.outputs[0],x.inputs[3]); l.new(x.outputs[0],b.inputs['Base Color'])
    l.new(prev,b.inputs['Normal']); return m
M=dict(suelo=ground(),deck=mat('deck',(.27,.28,.30),.75,dirt=.35,rust=(.16,.16,.17),scale=.15),acero=mat('acero',(.10,.11,.13),.4,.8),blanco=mat('blanco',(.72,.72,.70),.45,dirt=.75,scale=.8,bump=.3),oxido=mat('oxido',(.32,.13,.06),.85,.3,dirt=.6,rust=(.12,.06,.04),scale=2.,bump=.6),madera=mat('madera',(.36,.30,.24),.9,dirt=.7,rust=(.16,.12,.09),scale=1.5,bump=.6),chapa=mat('chapa',(.38,.42,.44),.5,.7,dirt=.8,rust=(.30,.13,.06),scale=.9,bump=.4),cian=mat('cian',emit=(.05,.75,1),es=14),magenta=mat('magenta',emit=(1,.05,.42),es=14),ambar=mat('ambar',emit=(1,.42,.08),es=18),faro=mat('faro',emit=(1,.93,.8),es=60),cola=mat('cola',emit=(1,.04,.02),es=35),vidrio=mat('vidrio',(.03,.05,.07),.08,.2),negro=mat('negro',(.015,.015,.018),.6),mata=mat('mata',(.115,.125,.055),.9,dirt=.7,rust=(.22,.17,.07),scale=1.2),mata2=mat('mata2',(.24,.21,.10),.95,dirt=.5,rust=(.33,.25,.12),scale=1.),pasto=mat('pasto',(.52,.40,.18),.95),roca=mat('roca',(.42,.33,.25),.95,dirt=.6,rust=(.24,.19,.15),scale=.5,bump=.7),mar=mat('mar',(.012,.05,.075),.08,bump=.15,dirt=.01,scale=.05),tronco=mat('tronco',(.17,.13,.10),.95))
M['letra']=mat('letra',(.9,.95,1),emit=(.85,.95,1),es=5)
def panel():
    m=mat('panel',(.012,.022,.06),.12,.35); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeUVMap'); br=n.new('ShaderNodeTexBrick'); br.offset=0; br.inputs['Color1'].default_value=(.010,.020,.065,1); br.inputs['Color2'].default_value=(.014,.028,.085,1); br.inputs['Mortar'].default_value=(.35,.38,.42,1); br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=.012; br.inputs['Brick Width'].default_value=1/6; br.inputs['Row Height'].default_value=1/3; l.new(tc.outputs[0],br.inputs[0]); l.new(br.outputs[0],b.inputs['Base Color']); return m
M['panel']=panel()
def road(name,lanes,old):
    m=mat(name,(.06,.06,.065),.85); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeUVMap'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs[0],sp.inputs[0])
    def op(o,a,b_=None): q=n.new('ShaderNodeMath'); q.operation=o; (l.new(a,q.inputs[0]) if not isinstance(a,(int,float)) else setattr(q.inputs[0],'default_value',a)); (None if b_ is None else l.new(b_,q.inputs[1]) if not isinstance(b_,(int,float)) else setattr(q.inputs[1],'default_value',b_)); return q.outputs[0]
    x,y=sp.outputs[0],sp.outputs[1]; tot=0.
    def line(c,w,dash=False): 
        k=op('LESS_THAN',op('ABSOLUTE',op('SUBTRACT',x,c)),w); return op('MULTIPLY',k,op('LESS_THAN',op('FRACT',op('MULTIPLY',y,1/12.)),.42)) if dash else k
    yel=op('ADD',line(-.14,.055),line(.14,.055)) if lanes==1 and old else line(0.,.07,True) if lanes==1 else None; wh=op('ADD',line(-HW[name]+.45,.07),line(HW[name]-.45,.07)) if lanes==1 else 0.
    if lanes>1:
        for c in (-15.6,-12.,-8.4,-4.8,4.8,8.4,12.,15.6): wh=op('ADD',wh,line(c,.075,True))
        for c in (-19.2,-1.2,1.2,19.2): wh=op('ADD',wh,line(c,.08))
    g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.8; t.inputs['Detail'].default_value=10; l.new(g.outputs['Position'],t.inputs['Vector']); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.4; r.inputs[2].default_value=.62; l.new(t.outputs['Fac'],r.inputs[0])
    vo=n.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=.45; wa=n.new('ShaderNodeVectorMath'); wa.operation='ADD'; l.new(g.outputs['Position'],wa.inputs[0]); l.new(t.outputs['Color'],wa.inputs[1]); l.new(wa.outputs[0],vo.inputs['Vector']); cr=op('LESS_THAN',vo.outputs[0],.018*old+1e-5)
    def mix(a,bc,f):
        q=n.new('ShaderNodeMix'); q.data_type='RGBA'; (l.new(a,q.inputs[6]) if not isinstance(a,tuple) else setattr(q.inputs[6],'default_value',a)); q.inputs[7].default_value=bc; l.new(f,q.inputs[0]); return q.outputs[2]
    c=mix((.075,.073,.072,1),(.115,.108,.10,1),r.outputs[0])
    if lanes>1:                                                                # wheel tracks, oil in the middle of each lane, joints, patches, fine stones
        f=op('FRACT',op('DIVIDE',op('SUBTRACT',op('ABSOLUTE',x),1.2),3.6)); tk=op('ABSOLUTE',op('SUBTRACT',op('ABSOLUTE',op('SUBTRACT',f,.5)),.24)); w1=n.new('ShaderNodeMapRange'); w1.inputs[1].default_value=.0; w1.inputs[2].default_value=.13; w1.inputs[3].default_value=.55; w1.inputs[4].default_value=0; l.new(tk,w1.inputs[0]); c=mix(c,(.036,.036,.038,1),op('MULTIPLY',w1.outputs[0],op('LESS_THAN',op('ABSOLUTE',x),19.2)))
        o1=n.new('ShaderNodeMapRange'); o1.inputs[1].default_value=0; o1.inputs[2].default_value=.10; o1.inputs[3].default_value=.35; o1.inputs[4].default_value=0; l.new(op('ABSOLUTE',op('SUBTRACT',f,.5)),o1.inputs[0]); c=mix(c,(.03,.028,.027,1),op('MULTIPLY',o1.outputs[0],r.outputs[0])); c=mix(c,(.02,.02,.022,1),op('LESS_THAN',op('FRACT',op('DIVIDE',y,30.)),.012)); c=mix(c,(.19,.18,.17,1),op('MULTIPLY',op('GREATER_THAN',op('ABSOLUTE',x),19.4),.7))
        gr=n.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value=45; gr.inputs['Detail'].default_value=4; l.new(g.outputs['Position'],gr.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.012; l.new(gr.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); rr=n.new('ShaderNodeMapRange'); rr.inputs[3].default_value=.58; rr.inputs[4].default_value=.8; l.new(r.outputs[0],rr.inputs[0]); l.new(rr.outputs[0],b.inputs['Roughness'])
    c=c if lanes>1 else c; c=mix(c,(.02,.018,.017,1),cr) if old else c; wear=op('MULTIPLY',wh,op('SUBTRACT',1.,op('MULTIPLY',r.outputs[0],.75*old))); c=mix(c,(.72,.70,.64,1),wear)
    if yel: c=mix(c,(.72,.42,.05,1) if old else (.7,.7,.66,1),op('MULTIPLY',yel,op('SUBTRACT',1.,op('MULTIPLY',r.outputs[0],.8*old))))
    if old: e=op('ABSOLUTE',x); dust=n.new('ShaderNodeMapRange'); dust.inputs[1].default_value=HW[name]-1.5; dust.inputs[2].default_value=HW[name]+.1; l.new(e,dust.inputs[0]); c=mix(c,(.42,.31,.19,1),op('MULTIPLY',dust.outputs[0],op('ADD',.35,r.outputs[0])))
    l.new(c,b.inputs['Base Color']); return m
HW=dict(vieja=4.2,autopista=22.2,rampa=5.6); M['vieja']=road('vieja',1,1.); M['autopista']=road('autopista',3,0.); M['rampa']=road('rampa',1,0.)
# ---------------------------------------------------------------- meshes
def mesh(name,v,f,ms,mi=None,uv=None,col=None,smooth=False):
    v=np.asarray(v,'f4'); f=np.asarray(f,'i4'); k=f.shape[1]; m=bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,k)); 
    for q in ms: m.materials.append(M[q])
    if mi is not None: m.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    if uv is not None: m.uv_layers.new(name='uv').data.foreach_set('uv',np.asarray(uv,'f4')[f.ravel()].ravel() if len(uv)==len(v) else np.asarray(uv,'f4').ravel())
    if col is not None: a=m.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f4').ravel())
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.full(len(f),smooth)); o=bpy.data.objects.new(name,m); C.objects.link(o); return o
class B:                                                                        # boxes and bars into one mesh
    def __init__(s): s.v=[];s.f=[];s.m=[];s.names=[]
    def _m(s,n): 
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def pr(s,base,top,mt,capm=None):                                                    # prism between two outlines
        k=len(base); o=len(s.v); s.v+=[tuple(p) for p in base]+[tuple(p) for p in top]; i=s._m(mt)
        for a in range(k): b=(a+1)%k; s.f.append((o+a,o+b,o+k+b,o+k+a)); s.m.append(i)
        for r in (range(k)[::-1],range(k,2*k)):
            r=list(r)
            if k==4: s.f.append(tuple(o+q for q in r)); s.m.append(i)
            else: c=len(s.v); s.v.append(tuple(np.mean([s.v[o+q] for q in r],0))); [(s.f.append((o+r[q],o+r[(q+1)%k],c,c)),s.m.append(i)) for q in range(k)]
    def box(s,c,d,mt,yaw=0.,T=None):
        x,y,z=np.array(d)/2; cs,sn=math.cos(yaw),math.sin(yaw); P=[(a*x,b*y) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; P=[(c[0]+a*cs-b*sn,c[1]+a*sn+b*cs) for a,b in P]; s.pr([(*p,c[2]-z) for p in P],[(*p,c[2]+z) for p in P],mt)
    def bar(s,a,b,r,mt,k=6,r2=None):
        a,b=np.array(a,float),np.array(b,float); d=b-a; d/=np.linalg.norm(d); u=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0)); u/=np.linalg.norm(u); w=np.cross(d,u); r2=r if r2 is None else r2; A=[2*math.pi*q/k for q in range(k)]; s.pr([a+r*(u*math.cos(t)+w*math.sin(t)) for t in A],[b+r2*(u*math.cos(t)+w*math.sin(t)) for t in A],mt)
    def make(s,name,at_=(0,0,0),yaw=0,bevel=0.):
        o=mesh(name,s.v,s.f,s.names,s.m); o.location=at_; o.rotation_euler[2]=yaw; o.data.validate()
        if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=2
        return o
ROADS=[(k,v,HW['vieja']) for k,v in V.items() if k[0] in 'RF']
def fine(p,st=2.): l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; g=np.arange(0,l[-1],st); return np.c_[np.interp(g,l,p[:,0]),np.interp(g,l,p[:,1])]
def level(v): p=fine(v); return p,gaussian_filter(np.interp(np.arange(len(p))*2,np.arange(len(v))*6.,gaussian_filter(at(v[:,0],v[:,1]),6)),3)
RL={k:level(v) for k,v,_ in ROADS}; pts=np.concatenate([a for a,_ in RL.values()]); zr=np.concatenate([b for _,b in RL.values()]); tree=cKDTree(pts)
def terrain(x0,x1,y0,y1,st,hole=None,name='t',keep=True):
    xs=np.arange(x0,x1+.1,st); ys=np.arange(y0,y1+.1,st); X,Y=np.meshgrid(xs,ys); x,y=X.ravel(),Y.ravel(); z=at(x,y); gx=(at(x+6,y)-at(x-6,y))/12; gy=(at(x,y+6)-at(x,y-6))/12; sl=np.hypot(gx,gy); d,i=tree.query(np.c_[x,y],distance_upper_bound=60); near=np.where(np.isfinite(d),d,60.); rk=np.clip((sl-.42)/.5,0,1)
    det=np.clip((near-7)/14,0,1)
    if st<4: z=z+det*(rk*(7.*np.abs(fbm(x/23,y/23,40,6))*1.6-2.+2.6*fbm(x/6,y/6,60,4))+(1-rk)*.5*fbm(x/18,y/18,80,5)); w=np.clip((17-near)/10,0,1); w=w*w*(3-2*w); z=z*(1-w)+(zr[np.minimum(i,len(zr)-1)]-.16)*w
    X_,Y_=X.shape; g=np.gradient(z.reshape(X.shape),st); sl2=np.hypot(*g).ravel(); rk=np.clip((sl2-.45)/.45,0,1)
    n1=vn(x/140,y/140,5); n2=vn(x/37,y/37,6); st_=.5+.5*np.sin(z*.23+6*fbm(x/90,y/90,33,3)); grass=np.array([.44,.325,.15])*(1-n1)[:,None]+np.array([.36,.29,.15])*n1[:,None]; grass=grass*(.8+.35*n2)[:,None]; chap=np.array([.16,.155,.075]); q=np.clip((z-40)/160,0,1)*np.clip(1.5*n2+.6*n1-.55,0,1); grass=grass*(1-q)[:,None]+chap*q[:,None]
    rock=np.array([.42,.315,.23])*(1-st_)[:,None]+np.array([.53,.42,.32])*st_[:,None]; rock=rock*(1-.35*n1)[:,None]; c=grass*(1-rk)[:,None]+rock*rk[:,None]; sh=np.clip((11-near)/5,0,1); c=c*(1-sh)[:,None]+np.array([.40,.30,.19])*sh[:,None]; c=np.where(((z<3)&((x<1300)|((y<-1100)&(x<3900))))[:,None],np.array([.52,.43,.30]),c)
    ny,nx=X.shape; a=(np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1]).ravel(); f=np.c_[a,a+1,a+nx+1,a+nx]
    if hole: cx=x[f].mean(1); cy=y[f].mean(1); f=f[~((cx>hole[0])&(cx<hole[1])&(cy>hole[2])&(cy<hole[3]))]
    o=mesh(name,np.c_[x,y,z],f,['suelo'],col=c,smooth=st<4); global LAST
    if keep: LAST=(xs,ys,z.reshape(X.shape),sl2.reshape(X.shape))
    return o
def nh(x,y):                                                                    # height of the near patch
    xs,ys,z,_=LAST; st=xs[1]-xs[0]; u=np.clip((np.asarray(x,float)-xs[0])/st,0,len(xs)-1.01); v=np.clip((np.asarray(y,float)-ys[0])/st,0,len(ys)-1.01); i=u.astype(int); j=v.astype(int); u=u-i; v=v-j; return (z[j,i]*(1-u)+z[j,i+1]*u)*(1-v)+(z[j+1,i]*(1-u)+z[j+1,i+1]*u)*v
def ribbon(p,z,hw,mt,off=0.,name='via'):
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.c_[t[:,1],-t[:,0]]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; a=np.c_[p-n*(hw-off),z]; b=np.c_[p+n*(hw+off),z]; v=np.stack([a,b],1).reshape(-1,3); k=np.arange(len(p)-1)*2; uv=np.stack([np.c_[np.full(len(p),-hw),l],np.c_[np.full(len(p),hw),l]],1).reshape(-1,2); return mesh(name,v,np.c_[k,k+1,k+3,k+2],[mt],uv=uv)
def fine(p,st=2.): l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; g=np.arange(0,l[-1],st); return np.c_[np.interp(g,l,p[:,0]),np.interp(g,l,p[:,1])]
def country(center=None,r=1e9):
    for k,v,hw in ROADS:
        p,z=RL[k]; ribbon(p,z+.06,hw,'vieja',name=k)
def sweep(p,z,sec,mt,name):                                                       # a closed section (side, up) along a line
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.c_[t[:,1],-t[:,0]]; k=len(sec); v=np.stack([np.c_[p+n*a,z+b] for a,b in sec],1).reshape(-1,3); q=np.arange(len(p)-1)*k; f=np.concatenate([np.c_[q+a,q+k+a,q+k+(a+1)%k,q+(a+1)%k] for a in range(k)]); return mesh(name,v,f,[mt])
def motorway(p,z,hw,name,mt='autopista',col=('cian','magenta'),pil=48,masts=True):
    ribbon(p,z,hw,mt,name=name); sweep(p,z-.02,[(-hw-.6,-.0),(hw+.6,-.0),(hw+.9,-.7),(hw*.45,-2.1),(-hw*.45,-2.1),(-hw-.9,-.7)],'deck',name+'d')
    for s_,c in ((-1,col[0]),(1,col[1])):
        a=s_*(hw+.35); sweep(p,z,[(a-.18,0),(a+.18,0),(a+.12,.85),(a-.12,.85)],'deck',name+'b'); sweep(p,z,[(a-.05,.90),(a+.05,.90),(a+.05,1.0),(a-.05,1.0)],c,name+'l'); e=s_*(hw+.93); sweep(p,z,[(e-.05,-.75),(e+.05,-.75),(e+.05,-.6),(e-.05,-.6)],c,name+'e')
    if hw>8: sweep(p,z,[(-.35,0),(.35,0),(.15,.9),(-.15,.9)],'deck',name+'m')
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.c_[t[:,1],-t[:,0]]; b=B(); step=int(pil/2); g=at(p[:,0],p[:,1])
    for i in range(step//2,len(p),step):
        if z[i]-g[i]<4: continue
        yaw=math.atan2(n[i][1],n[i][0]); c=p[i]; q=lambda a,d:(c[0]+n[i][0]*a+t[i][0]*d,c[1]+n[i][1]*a+t[i][1]*d); zb,zt=g[i]-3,z[i]-2.1; w=min(2.8,hw*.35); zm=zt-min(6,(zt-g[i])*.55)
        b.pr([(*q(a,d),zb) for a,d in((-w,-1),(w,-1),(w,1),(-w,1))],[(*q(a,d),zm) for a,d in((-w*.75,-.9),(w*.75,-.9),(w*.75,.9),(-w*.75,.9))],'deck'); b.pr([(*q(a,d),zm) for a,d in((-w*.75,-.9),(w*.75,-.9),(w*.75,.9),(-w*.75,.9))],[(*q(a,d),zt+.1) for a,d in((-hw*.62,-1),(hw*.62,-1),(hw*.62,1),(-hw*.62,1))],'deck')
        if masts: 
            for s_ in (-1,1): A=q(s_*(hw+.5),0); D=q(s_*(hw-4.5),0); b.bar((*A,z[i]),(*A,z[i]+10),.13,'acero'); b.bar((*A,z[i]+10),(*D,z[i]+10.8),.09,'acero'); E_=q(s_*(hw-3.),0); b.bar((*E_,z[i]+10.4),(*D,z[i]+10.7),.12,'faro')
    if b.v: b.make(name+'p')
def gantry(p,z,i,words,hw=22.2):
    t=p[i+1]-p[i-1]; t/=np.linalg.norm(t); n=np.array([t[1],-t[0]]); b=B(); q=lambda a,d,h_:(p[i][0]+n[0]*a+t[0]*d,p[i][1]+n[1]*a+t[1]*d,z[i]+h_); yaw=math.atan2(n[1],n[0])
    for a in(-hw-.4,0,hw+.4): b.box(q(a,0,4.1),(.7,.7,8.2),'chapa',yaw)
    for d in(-.7,.7):
        for e in(6.9,8.2): b.bar(q(-hw-.4,d,e),q(hw+.4,d,e),.11,'acero')
    for k in range(int(2*hw/2)): a=-hw+k*2; [b.bar(q(a,d,6.9),q(a+1,d,8.2),.06,'acero',5) for d in(-.7,.7)]; b.bar(q(a+1,-.7,8.2),q(a+1,.7,8.2),.05,'acero',5)
    b.make('portico')
    for a,w in words:
        s=B(); s.box(q(a,-1.0,8.),(8.6,.22,3.),'negro',yaw); s.box(q(a,-1.13,6.52),(8.6,.05,.07),'cian',yaw); s.make('cartel'); c=bpy.data.curves.new('t','FONT'); c.body=w; c.size=1.15; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(M['letra']); o=bpy.data.objects.new('t',c); C.objects.link(o); o.location=q(a,-1.13,8.05); o.rotation_euler=(math.pi/2,0,yaw)
HINGE=(.86,0.,-.90)
def nubes(p,z,c0,num=60,R=300,seed=4,hw=22.2):
    """her own car, in other paints, on the lanes near the camera"""
    old=set(bpy.data.objects); D='/home/claude/nexus-engine/assets/models/park/'; parts=[]
    def load(f,at): 
        o0=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=D+f+'.glb'); new=[o for o in bpy.data.objects if o not in o0]
        for o in new:
            if o.type=='MESH' and 'LOD1' not in o.name: [parts.append((o.data,Matrix.Translation((x,-zz,y)))) for x,y,zz in at]
        for o in new: bpy.data.objects.remove(o)
    load('nube_cuerpo',[(0,0,0)]); load('nube_puerta',[HINGE]); load('nube_rueda_d',[(1.44,.355,.835),(-1.42,.355,.835)]); load('nube_rueda_i',[(1.44,.355,-.835),(-1.42,.355,-.835)])
    paints=[(.55,.56,.58),(.03,.03,.035),(.32,.03,.03),(.03,.10,.22),(.62,.60,.55),(.10,.12,.13),(.45,.22,.04)]; cols=[]
    def shade(m):
        b=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None; return b
    done={}
    for me,_ in parts:
        for m in me.materials:
            b=m and shade(m)
            if not b or m.name in done: continue
            done[m.name]=1
            if m.name.startswith('auto_led'): b.inputs['Emission Color'].default_value=(1,.05,.03,1) if 'rojo' in m.name else (.9,.95,1,1); b.inputs['Emission Strength'].default_value=9 if 'rojo' in m.name else 22
            if 'freno' in m.name: b.inputs['Emission Color'].default_value=(1,.04,.02,1); b.inputs['Emission Strength'].default_value=4
            if 'sombra' in m.name: m.use_nodes=True; [m.node_tree.links.remove(l) for l in list(m.node_tree.links) if l.to_node.type=='OUTPUT_MATERIAL']; tr=m.node_tree.nodes.new('ShaderNodeBsdfTransparent'); m.node_tree.links.new(tr.outputs[0],next(q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL').inputs[0])
    sets=[]
    for c in paints:
        me2=[]
        for me,T in parts:
            k=me.copy()
            for i,m in enumerate(k.materials):
                if m and m.name.startswith('auto_pintura'):
                    q=m.copy(); b=shade(q); [q.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=.55; b.inputs['Roughness'].default_value=.28; b.inputs['Coat Weight'].default_value=1.; k.materials[i]=q
            me2.append((k,T))
        sets.append(me2)
    r=np.random.default_rng(seed); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); near=np.where(np.hypot(*(p-c0).T)<R)[0]; used=[]; n_=0
    for _ in range(num*12):
        if n_>=num: break
        i=int(r.choice(near)); s_=1 if (globals().get('UNSENT') or r.random()<.5) else -1; L=int(r.integers(5)); 
        if any(u[1]==(s_,L) and abs(u[0]-i)*2<17 for u in used): continue
        a=s_*(3.+3.6*L)+r.normal(0,.12) if hw>8 else (0 if globals().get('UNSENT') else s_*1.95); c=p[i]+np.array([t[i][1],-t[i][0]])*a; d=t[i]*s_
        if hw>8 and np.hypot(*(c-c0))<11: continue
        used.append((i,(s_,L))); n_+=1; W_=Matrix.Translation((c[0],c[1],z[i]+.005))@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z')
        if hw>8 and r.random()<.14 and L>2: truck(c,z[i],math.atan2(d[1],d[0]),int(r.integers(3))); continue
        for k,T in sets[int(r.integers(len(sets)))]: o=bpy.data.objects.new('a',k); C.objects.link(o); o.matrix_world=W_@T
def truck(c,z,yaw,k=0):
    """an electric lorry without a cab"""
    b=B(); mt=('blanco','chapa','acero')[k]; O=lambda x0,x1,w:[(x0,-w),(x1,-w),(x1,w),(x0,w)]; b.pr([(*q,1.05) for q in O(-8,5.4,1.27)],[(*q,4.0) for q in O(-8,5.4,1.27)],mt); b.pr([(*q,.55) for q in O(5.7,8.,1.22)],[(*q,1.9) for q in O(5.7,8.,1.22)],mt); b.pr([(*q,1.9) for q in O(5.7,7.95,1.2)],[(*q,3.5) for q in O(5.7,6.9,1.1)],'vidrio'); b.pr([(*q,.6) for q in O(-8,5.6,.6)],[(*q,1.05) for q in O(-8,5.6,.6)],'negro'); b.box((8.02,0,1.05),(.05,2.2,.09),'faro'); b.box((-8.02,0,1.15),(.05,2.3,.1),'cola'); [b.box((-8.02,a,2.5),(.05,.05,2.6),'cola') for a in(-1.2,1.2)]; b.box((-1.3,-1.29,1.15),(13,.03,.06),'ambar'); b.box((-1.3,1.29,1.15),(13,.03,.06),'ambar')
    for x in(-6.8,-5.6,-4.4,4.0,6.8):
        for y in(-1.05,1.05): b.bar((x,y-.16,.5),(x,y+.16,.5),.5,'negro',16); b.bar((x,y-.17,.5),(x,y+.17,.5),.27,'chapa',12)
    b.make('camion',(c[0],c[1],z),yaw,.04)
def cars(p,z,hw,num,seed=1):
    r=np.random.default_rng(seed); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); b=B()
    for _ in range(num):
        i=int(r.integers(3,len(p)-3)); s_=1 if r.random()<.5 else -1; a=s_*r.choice([3.,6.6,10.2,13.8,17.4]) if hw>8 else s_*2.; c=p[i]+np.array([t[i][1],-t[i][0]])*a; d=t[i]*s_; yaw=math.atan2(d[1],d[0]); Z=z[i]; q=lambda f,l:(c[0]+d[0]*f-d[1]*l,c[1]+d[1]*f+d[0]*l); mt=r.choice(['blanco','acero','negro','chapa'])
        O=lambda x0,x1,w:[(x0,-w),(x1,-w),(x1,w),(x0,w)]; b.pr([(*q(*k),Z+.28) for k in O(-2.25,2.25,.92)],[(*q(*k),Z+.82) for k in O(-2.2,2.1,.86)],mt); b.pr([(*q(*k),Z+.82) for k in O(-1.7,1.1,.8)],[(*q(*k),Z+1.38) for k in O(-1.1,.3,.62)],'vidrio')
        b.pr([(*q(*k),Z+.62) for k in O(2.12,2.27,.8)],[(*q(*k),Z+.72) for k in O(2.12,2.26,.8)],'faro'); b.pr([(*q(*k),Z+.64) for k in O(-2.28,-2.15,.85)],[(*q(*k),Z+.72) for k in O(-2.27,-2.15,.85)],'cola')
    b.make('autos')
ZA={}
def deckz(k,p,up=11.):
    g=gaussian_filter(at(p[:,0],p[:,1],hs),60); z=np.maximum(g+up,10); return gaussian_filter(z,40)
def highways(which=('A1','anillo','costa'),traffic=60):
    for n_,k in enumerate(which):
        p=fine(V['A_'+k]); p=p[p[:,0]<7750]; z=deckz(k,p,9. if k!='anillo' else 10.); 
        if k=='anillo':                                                         # it passes over the straight one
            for c in cross(): d=np.hypot(p[:,0]-c[0],p[:,1]-c[1]); z=z+8.5*np.clip(1-d/420,0,1)**2*(3-2*np.clip(1-d/420,0,1))
        ZA[k]=(p,z); motorway(p,z,HW['autopista'],k,col=(('cian','magenta'),('magenta','ambar'),('ambar','cian'))[n_%3]); cars(p,z,HW['autopista'],traffic,n_)
def cross():
    a,b=V['A_A1'],V['A_anillo']; t=cKDTree(a); d,i=t.query(b); out=[]
    for k in np.argsort(d):
        if d[k]>14: break
        if all(np.hypot(*(b[k]-c))>500 for c in out): out.append(b[k])
    return out
def ramps(c,r=300.):
    pa,za=ZA['A1']; pb,zb=ZA['anillo']; ia=np.argmin(np.hypot(*(pa-c).T)); ib=np.argmin(np.hypot(*(pb-c).T)); n=int(r/2)
    for sa in(-1,1):
        for sb in(-1,1):
            i,j=ia+sa*n,ib+sb*n
            if not(4<i<len(pa)-4 and 4<j<len(pb)-4): continue
            ta=pa[i]-pa[i-sa*2]; ta/=np.linalg.norm(ta); tb=pb[j]-pb[j-sb*2]; tb/=np.linalg.norm(tb); na=np.array([ta[1],-ta[0]]); na*=np.sign(na@tb); nb=np.array([tb[1],-tb[0]]); nb*=np.sign(nb@ta); P0=pa[i]+na*27.5; P3=pb[j]+nb*27.5; u=np.linspace(0,1,80)[:,None]; k=r*.62; q=(1-u)**3*P0+3*(1-u)**2*u*(P0-ta*k)+3*(1-u)*u*u*(P3-tb*k)+u**3*P3; q=fine(q); w=np.linspace(0,1,len(q)); w=w*w*(3-2*w); motorway(q,za[i]*(1-w)+zb[j]*w,5.6,f'r{sa}{sb}{int(c[0])}','rampa',('cian','ambar'),34,False)
def city(night=.4,far=True):
    j=json.load(open('/tmp/pk/out/ciudad2.json')); old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/tmp/pk/out/ciudad2.glb'); new=[o for o in bpy.data.objects if o not in old]; ob={o.name.split('_NOLOD')[0]:o for o in new}
    for m in bpy.data.materials:
        if not m.name.startswith('fach_') and m.name!='zocalo' and m.name!='neon': continue
        n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF') or next(q for q in n if q.type=='BSDF_PRINCIPLED'); e=b.inputs['Emission Color']; src=e.links[0].from_socket if e.links else None
        if m.name.startswith('fach_') and src:
            sp=n.new('ShaderNodeSeparateColor'); l.new(src,sp.inputs[0]); uv=n.new('ShaderNodeUVMap'); mp=n.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(8,16,1); l.new(uv.outputs[0],mp.inputs[0]); fl=n.new('ShaderNodeVectorMath'); fl.operation='FLOOR'; l.new(mp.outputs[0],fl.inputs[0]); wn=n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='3D'; l.new(fl.outputs[0],wn.inputs[0]); th=n.new('ShaderNodeMath'); th.operation='GREATER_THAN'; th.inputs[1].default_value=.83; l.new(wn.outputs[0],th.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(th.outputs[0],mu.inputs[0]); l.new(sp.outputs[0],mu.inputs[1]); st=n.new('ShaderNodeMath'); st.operation='MULTIPLY'; st.inputs[1].default_value=1.5*night; l.new(mu.outputs[0],st.inputs[0]); r=n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; E=r.color_ramp.elements; E[0].color=(1,.62,.3,1); E[1].position=.45; E[1].color=(.45,.8,1,1); x=E.new(.9); x.color=(1,.2,.55,1); sc_=n.new('ShaderNodeSeparateColor'); l.new(wn.outputs[1],sc_.inputs[0]); l.new(sc_.outputs[1],r.inputs[0]); l.new(r.outputs[0],e); l.new(st.outputs[0],b.inputs['Emission Strength'])
            ro=n.new('ShaderNodeMapRange'); ro.inputs[3].default_value=.6; ro.inputs[4].default_value=.08; l.new(sp.outputs[0],ro.inputs[0]); [l.remove(k) for k in list(b.inputs['Roughness'].links)]; l.new(ro.outputs[0],b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.9
        else:
            [l.remove(k) for k in list(b.inputs['Emission Strength'].links)]; b.inputs['Emission Strength'].default_value=(5 if m.name=='neon' else 1.2)*(.35+night)
    def put(o,x,z,t=0): q=bpy.data.objects.new(o.name+'i',o.data); q.location=(x,-z,5.6); q.rotation_euler=(0,0,math.pi/2*t); C.objects.link(q)
    for k,x,z,t in j['lots']: put(ob[f'EF{k}'],x,z,t)
    for b in range(12): put(ob[f'S{b}'],1200+500*(b%4)+250,-550+500*(b//4)+250)
    for o in new: bpy.data.objects.remove(o)
def scatter(proto,n,area,smax=.6,smin=0.,size=(.6,1.6),road=7.,seed=1,dens=None):
    r=np.random.default_rng(seed); x=r.uniform(area[0],area[1],n*3); y=r.uniform(area[2],area[3],n*3); xs,ys,z,sl=LAST; i=np.clip(((x-xs[0])/(xs[1]-xs[0])).astype(int),0,len(xs)-1); k=np.clip(((y-ys[0])/(ys[1]-ys[0])).astype(int),0,len(ys)-1); s_=sl[k,i]; ok=(s_<smax)&(s_>=smin)&(tree.query(np.c_[x,y])[0]>road)&(nh(x,y)>2.5)
    for bx in KEEP: ok&=~((np.abs(x-bx[0])<bx[2])&(np.abs(y-bx[1])<bx[3]))
    if dens: ok&=r.random(len(x))<dens(x,y)
    x,y=x[ok][:n],y[ok][:n]; z=nh(x,y)-.05; s2=r.uniform(*size,len(x))*r.uniform(.7,1.2,len(x)); a=r.uniform(0,6.283,len(x)); e=s2/2; co=np.stack([np.c_[x+e*np.cos(a+t),y+e*np.sin(a+t),z] for t in (math.pi/4,3*math.pi/4,5*math.pi/4,7*math.pi/4)],1)*1.; g=np.arange(len(x)*4).reshape(-1,4); o=mesh('sc',co.reshape(-1,3),g,['suelo']); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.show_instancer_for_render=False; proto.parent=o; proto.location=(0,0,0)
KEEP=[]
def blob(name,mt,sub=3,am=.45,fl=.8,seed=1,leaf=0):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=.5); r=np.random.default_rng(seed)
    v=np.array([q.co for q in b.verts]); d=v/np.linalg.norm(v,axis=1,keepdims=True); f=1+am*(fbm(d[:,0]*2.2+seed*7,d[:,1]*2.2+d[:,2]*3.1,seed,4))*2+(r.random(len(v))-.5)*leaf
    for q,w,k in zip(b.verts,d,f): q.co=Vector((w[0]*.5*k,w[1]*.5*k,max(-.05,w[2]*.5*k*fl+.28*fl)))
    m=bpy.data.meshes.new(name); b.to_mesh(m); m.materials.append(M[mt]); m.polygons.foreach_set('use_smooth',np.full(len(m.polygons),leaf==0 and mt!='roca')); o=bpy.data.objects.new(name,m); C.objects.link(o); return o
def tuft(name,seed=1,n=26):
    r=np.random.default_rng(seed); v=[];f=[]
    for k in range(n): a=r.uniform(0,6.28); q=r.uniform(0,.22); L=r.uniform(.5,1.); x,y=q*math.cos(a),q*math.sin(a); t=r.uniform(.05,.4); b=a+r.uniform(-1,1); w=.018; p=(math.cos(b)*t,math.sin(b)*t); o=len(v); v+=[(x-w*math.sin(b),y+w*math.cos(b),0),(x+w*math.sin(b),y-w*math.cos(b),0),(x+p[0]*.4,y+p[1]*.4,L*.65),(x+p[0],y+p[1],L)]; f+=[(o,o+1,o+2,o+2),(o,o+2,o+3,o+3)]
    v=np.array(v); f3=[]; 
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(q) for q in v],[],[(a,b,c) for a,b,c,_ in f]); m.materials.append(M['pasto']); o=bpy.data.objects.new(name,m); C.objects.link(o); return o
# ---------------------------------------------------------------- light, camera, render
def light(elev,az,strength=.17,sun=3.6,dens=.00005,air=1.6,dust=2.):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; t=n.new('ShaderNodeTexSky'); types=[e.identifier for e in t.bl_rna.properties['sky_type'].enum_items]
    try: t.sky_type='MULTIPLE_SCATTERING'
    except Exception: t.sky_type='NISHITA'
    t.sun_elevation=math.radians(elev); t.sun_rotation=math.radians(90-az)   # az: degrees from +x towards +y
    t.sun_disc=False
    for k,v_ in (('air_density',air),('dust_density',dust),('aerosol_density',dust)):
        try: setattr(t,k,v_)
        except Exception: pass
    # clouds: streaks of noise on a high plane
    tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); ad=n.new('ShaderNodeMath'); ad.operation='ADD'; ad.inputs[1].default_value=.10; l.new(sp.outputs[2],ad.inputs[0]); dv=n.new('ShaderNodeVectorMath'); dv.operation='DIVIDE'; l.new(tc.outputs['Generated'],dv.inputs[0]); cb=n.new('ShaderNodeCombineXYZ'); [l.new(ad.outputs[0],cb.inputs[k]) for k in range(3)]; l.new(cb.outputs[0],dv.inputs[1]); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.1,0); mp.inputs['Rotation'].default_value=(0,0,.5); l.new(dv.outputs[0],mp.inputs[0]); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.3; no.inputs['Detail'].default_value=11; no.inputs['Roughness'].default_value=.58; no.inputs['Distortion'].default_value=.35; l.new(mp.outputs[0],no.inputs[0]); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.52; r.inputs[2].default_value=.74; l.new(no.outputs['Fac'],r.inputs[0]); hz=n.new('ShaderNodeMapRange'); hz.inputs[1].default_value=.0; hz.inputs[2].default_value=.16; l.new(sp.outputs[2],hz.inputs[0]); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(r.outputs[0],mm.inputs[0]); l.new(hz.outputs[0],mm.inputs[1]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=.75; l.new(mm.outputs[0],m2.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(m2.outputs[0],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[6]); vm=n.new('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs[3].default_value=1.5; l.new(t.outputs[0],vm.inputs[0]); av=n.new('ShaderNodeVectorMath'); av.operation='ADD'; k_=min(1,max(.08,elev/20)); av.inputs[1].default_value=(1.5*k_+.5,.9*k_+.18,.75*k_+.12); l.new(vm.outputs[0],av.inputs[0]); l.new(av.outputs[0],mx.inputs[7]); bg=n['Background']; l.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=strength
    print(types); s_=bpy.data.lights.new('sol','SUN'); s_.energy=sun; s_.angle=.012; e=max(0,min(1,elev/25)); s_.color=(1,.52+.40*e,.26+.58*e); o=bpy.data.objects.new('sol',s_); C.objects.link(o); a,b=math.radians(az),math.radians(max(elev,2.)); global SUN; SUN=(math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)); o.rotation_euler=Vector((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))).to_track_quat('Z','Y').to_euler()
def shoot(pos,to,name,lens=28,exp=0.,spp=56,size=(1280,720),haze=(20000,(.95,.66,.46)),hs_=.36):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=30000; c.clip_start=.1; o=bpy.data.objects.new('c',c); C.objects.link(o); o.location=pos; o.rotation_euler=(Vector(to)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=size; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.adaptive_threshold=.03; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=exp; r.threads_mode='AUTO'; r.use_persistent_data=False
    q=mesh('mar',[(-9000,-14000,0),(20000,-14000,0),(20000,14000,0),(-9000,14000,0)],[(0,1,2,3)],['mar']) if True else None
    sd=(Vector(SUN)); D,hc=haze
    for m in bpy.data.materials:
        if not m.use_nodes or m.name in('cian','magenta','ambar','faro','cola'): continue
        n=m.node_tree.nodes; l=m.node_tree.links; out=next((k for k in n if k.type=='OUTPUT_MATERIAL'),None)
        if not out or not out.inputs[0].links: continue
        src=out.inputs[0].links[0].from_socket; cd=n.new('ShaderNodeCameraData'); a=n.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=-1/D; l.new(cd.outputs['View Distance'],a.inputs[0]); e=n.new('ShaderNodeMath'); e.operation='EXPONENT'; l.new(a.outputs[0],e.inputs[0]); q1=n.new('ShaderNodeMath'); q1.operation='SUBTRACT'; q1.inputs[0].default_value=1; l.new(e.outputs[0],q1.inputs[1]); lp=n.new('ShaderNodeLightPath'); q2=n.new('ShaderNodeMath'); q2.operation='MULTIPLY'; l.new(q1.outputs[0],q2.inputs[0]); l.new(lp.outputs['Is Camera Ray'],q2.inputs[1])
        g=n.new('ShaderNodeNewGeometry'); d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; l.new(g.outputs['Incoming'],d.inputs[0]); d.inputs[1].default_value=-sd; mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.2; mr.inputs[2].default_value=1.; mr.inputs[3].default_value=1.; mr.inputs[4].default_value=2.4; l.new(d.outputs['Value'],mr.inputs[0]); em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(*hc,1); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=hs_; l.new(mr.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],em.inputs[1]); mx=n.new('ShaderNodeMixShader'); l.new(q2.outputs[0],mx.inputs[0]); l.new(src,mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'
    r.filepath=f'/home/claude/campo/{name}.png'; bpy.ops.render.render(write_still=True); return o
