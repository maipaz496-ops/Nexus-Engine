import bpy,numpy as np,math,sys;from mathutils import Vector,Matrix
q=float(sys.argv[1]);cams=sys.argv[2].split(',');bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context.collection;sc=bpy.context.scene
XF,XR,RF,RR=1.40,-1.36,.345,.362
def mat(n,c,r=.4,m=0.,coat=0.,em=None,es=1.):
    k=bpy.data.materials.new(n);k.use_nodes=True;b=k.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.02
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    return k
P=mat('pintura',(.030,.006,.055),.24,.85,1.);n=P.node_tree.nodes;l=P.node_tree.links;lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.38;rp=n.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].color=(.045,.010,.105,1);e[1].color=(.02,.16,.30,1);e[1].position=.85;k=e.new(.45);k.color=(.13,.02,.17,1);l.new(lw.outputs['Facing'],rp.inputs[0]);l.new(rp.outputs[0],n['Principled BSDF'].inputs['Base Color'])
Cb=mat('carbono',(.02,.02,.022),.32,.3,.8);n=Cb.node_tree.nodes;l=Cb.node_tree.links;g=n.new('ShaderNodeNewGeometry');w=n.new('ShaderNodeTexChecker');w.inputs['Scale'].default_value=90;w.inputs[1].default_value=(.012,.012,.013,1);w.inputs[2].default_value=(.045,.045,.05,1);l.new(g.outputs['Position'],w.inputs[0]);l.new(w.outputs[0],n['Principled BSDF'].inputs['Base Color'])
Vd=mat('vidrio',(.004,.005,.007),.03,.0,1.);Vd.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.9
M=[P,Cb,Vd,mat('oro',(.90,.55,.20),.18,1.),mat('luz',(1,1,1),em=(.75,.92,1),es=32),mat('negro',(.008,.008,.009),.45),mat('rojo',(1,0,0),em=(1,.02,.03),es=20),mat('linea',(.002,.002,.002),.8)]
goma=mat('goma',(.012,.012,.012),.75);disco=mat('disco',(.25,.24,.24),.3,.8);cian=mat('cian',(0,.5,.6),em=(.05,.8,1),es=14);osc=mat('llanta',(.03,.03,.034),.25,.9,.6)
def mesh(name,v,f,ms,mi=None,smooth=True):
    v=np.asarray(v,'f4');m=bpy.data.meshes.new(name)
    if isinstance(f,np.ndarray):
        m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i4').ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1]))
    else:m.from_pydata(v.tolist(),[],f)
    for q_ in ms:m.materials.append(q_)
    if mi is not None:m.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    m.update(calc_edges=True);m.polygons.foreach_set('use_smooth',np.full(len(m.polygons),smooth));o=bpy.data.objects.new(name,m);C.objects.link(o);return o
import os;V=os.environ.get('FRENTE','A');D=np.load(f'auto{V}.npz');v,f,nn=D['v'],D['f'],D['n']
BM=M[0];n=BM.node_tree.nodes;l=BM.node_tree.links;b=n['Principled BSDF'];lk=lambda p:b.inputs[p].links[0].from_socket if b.inputs[p].links else None
def spec(m):
    c=m.node_tree.nodes['Principled BSDF'];return [tuple(c.inputs[p].default_value) if hasattr(c.inputs[p].default_value,'__len__') else c.inputs[p].default_value for p in('Base Color','Roughness','Metallic','Coat Weight','Emission Color','Emission Strength')]
cur={p:lk(p) or (tuple(b.inputs[p].default_value) if hasattr(b.inputs[p].default_value,'__len__') else b.inputs[p].default_value) for p in('Base Color','Roughness','Metallic','Coat Weight')};cur['Em']=(0,0,0,1)
ck=n.new('ShaderNodeTexChecker');ck.inputs['Scale'].default_value=90;ck.inputs[1].default_value=(.012,.012,.013,1);ck.inputs[2].default_value=(.045,.045,.05,1);gg=n.new('ShaderNodeNewGeometry');l.new(gg.outputs['Position'],ck.inputs[0])
for i,kk in enumerate(D['k']):
    at=n.new('ShaderNodeAttribute');at.attribute_name=f'd{i}';gt=n.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=0;l.new(at.outputs['Fac'],gt.inputs[0]);S=spec(M[kk]) if kk else None;tg={'Base Color':ck.outputs[0] if kk==1 else S[0],'Roughness':S[1],'Metallic':S[2],'Coat Weight':S[3],'Em':tuple(q*S[5] for q in S[4][:3])+(1,) if M[kk].name[:3] in('luz','roj') else (0,0,0,1)}
    for p,t in tg.items():
        col=p in('Base Color','Em');x=n.new('ShaderNodeMix');x.data_type='RGBA' if col else 'FLOAT';A,B_,O=(x.inputs[6],x.inputs[7],x.outputs[2]) if col else (x.inputs[2],x.inputs[3],x.outputs[0]);x.clamp_result=False;l.new(gt.outputs[0],x.inputs[0])
        for sk,vl in((A,cur[p]),(B_,t)):
            if isinstance(vl,bpy.types.NodeSocket):l.new(vl,sk)
            else:sk.default_value=vl
        cur[p]=O
for p in('Base Color','Roughness','Metallic','Coat Weight'):l.new(cur[p],b.inputs[p])
l.new(cur['Em'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.
PA=mat('pintura2',(.05,.01,.10),.24,.85,1.)
for s in(1,-1):
    o=mesh('cuerpo',v*[1,s,1],f if s>0 else f[:,::-1],[BM])
    for i,dv in enumerate(D['d']):o.data.attributes.new(f'd{i}','FLOAT','POINT').data.foreach_set('value',dv)
    o.data.normals_split_custom_set_from_vertices((nn*[1,s,1]).tolist())
M[0]=PA
def box(p,d,m,rot=(0,0,0),bev=.004):
    x,y,z=np.array(d)/2;o=mesh('b',[(a*x,b*y,c*z) for c in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[m],smooth=False);o.location=p;o.rotation_euler=rot
    if bev:t=o.modifiers.new('b','BEVEL');t.width=bev;t.segments=3
    return o
def prism(pts,y0,y1,m,bev=.003):                                         # outline in x,z between two y
    k=len(pts);o=mesh('p',[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)],[m],smooth=False)
    import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data)
    if bev:t=o.modifiers.new('b','BEVEL');t.width=bev;t.segments=2
    return o
def lathe(prof,at,m,n=96,axis='y'):
    a=np.linspace(0,2*np.pi,n,endpoint=False);pr=np.array(prof);V_=np.concatenate([np.c_[r*np.cos(a),np.full(n,y),r*np.sin(a)] for r,y in pr]);i=np.arange(n);j=(i+1)%n;F_=np.concatenate([np.c_[k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i] for k in range(len(pr)-1)]);o=mesh('t',V_,F_,[m]);o.location=at;return o
def wheel(x,s,R,W):
    y=s*(.955-W/2-.01);r=R-.075;g=lambda rr,d:(rr,s*d);h=W/2
    lathe([g(r-.01,-h),g(R-.035,-h),g(R-.008,-h+.02),g(R,-h+.05),g(R,h-.05),g(R-.008,h-.02),g(R-.035,h),g(r+.004,h-.002)],(x,y,R),goma);[lathe([g(R+.0006,q_-.004),g(R+.0006,q_+.004)],(x,y,R),M[7]) for q_ in(-.06,-.02,.02,.06)]
    lathe([g(r+.006,h-.004),g(r+.004,h+.004),g(r-.008,h+.002),g(r-.016,h-.03),g(r-.03,-h)],(x,y,R),osc);lathe([g(r-.0075,h+.003),g(r-.0125,h-.010)],(x,y,R),M[3])
    lathe([g(.055,h-.10),g(.205,h-.10),g(.205,h-.125),g(.055,h-.125)],(x,y,R),disco);lathe([g(.2055,h-.103),g(.2055,h-.122)],(x,y,R),mat('brasa',(1,.3,.05),em=(1,.22,.03),es=2.5))
    box((x+(-.17 if x>0 else .17),y+s*(h-.112),R+.02),(.085,.09,.20),M[3],bev=.015)
    for k in range(18):                                                  # turbine: thin twisted blades
        a=k*2*math.pi/18;V_=[];nq=12
        for i in range(nq+1):
            u=i/nq;rr=.045+(r-.058)*u;t=a+.55*u**1.4;wd=(.010+.018*u);dy=h-.030-.018*(1-u)**2+.022*u**3
            for e,d in((-1,0),(1,-.022)):V_.append((rr*math.cos(t)-e*wd*math.sin(t),s*(dy+d),rr*math.sin(t)+e*wd*math.cos(t)))
        o=mesh('aspa',V_,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(nq)],[M[3] if k%3==0 else osc]);o.location=(x,y,R);t=o.modifiers.new('s','SOLIDIFY');t.thickness=.006
    lathe([g(0,h-.008),g(.026,h-.008),g(.034,h-.018),g(.050,h-.034),g(.055,h-.06)],(x,y,R),M[3],6 if 0 else 48)
for s in(1,-1):wheel(XF,s,RF,.265);wheel(XR,s,RR,.335)
# fin, wing on swan necks, diffuser, splitter blades, cameras
prism([(-.75,1.02),(-1.10,1.045),(-1.75,1.065),(-2.22,1.05),(-2.30,.80),(-2.22,.70),(-1.4,.86)],-.006,.006,M[1],.002);prism([(-2.225,1.045),(-2.31,.80),(-2.300,.80),(-2.215,1.048)],-.0075,.0075,M[6],0)
af=lambda c,t,x0,z0,a:[(x0-math.cos(a)*u*c-math.sin(a)*w_,z0-math.sin(a)*-u*c*1.+w_*math.cos(a)) for u,w_ in [(u,t*(1.48*math.sqrt(u)-.63*u-1.76*u*u+1.42*u**3-.5*u**4)) for u in np.linspace(0,1,14)]+[(u,-.9*t*(1.48*math.sqrt(u)-.63*u-1.76*u*u+1.42*u**3-.5*u**4)-.05*c*math.sin(u*math.pi)) for u in np.linspace(1,0,14)[1:-1]]]
prism(af(.30,.055,-1.98,1.015,.10),-.80,.80,M[1],0);prism(af(.13,.05,-2.25,1.062,.42),-.80,.80,M[0],0)
for s in(1,-1):
    prism([(-1.93,1.10),(-2.40,1.13),(-2.42,.97),(-2.30,.93),(-1.95,.965)],s*.80-.007,s*.80+.007,M[1],.002);prism([(-1.70,.80),(-1.78,1.03),(-1.92,1.095),(-2.10,1.085),(-2.12,1.050),(-1.95,1.055),(-1.86,1.0),(-1.84,.80)],s*.40-.008,s*.40+.008,M[3],.002)
    prism([(-1.95,1.107),(-2.395,1.137),(-2.395,1.131),(-1.95,1.101)],s*.80-.0085,s*.80+.0085,M[6],0)
    for y in(.12,.30,.48,.66):prism([(-1.85,.115),(-2.16,.125),(-2.27,.21),(-2.25,.40),(-2.05,.40)],s*y-.006,s*y+.006,M[1],.002)
    box((.93,s*.80,.845),(.10,.15,.035),M[1],(0,0,-s*.12),.012);box((.945,s*.745,.80),(.03,.20,.012),M[1],(s*.55,0,0),.004);box((.985,s*.83,.845),(.012,.05,.016),cian,bev=0)
    prism([(2.30,.16),(1.95,.16),(1.80,.34),(2.05,.33)],s*.875-.006,s*.875+.006,M[1],.002);prism([(2.31,.156),(1.93,.156),(1.93,.163),(2.31,.163)],s*.875-.0075,s*.875+.0075,M[3],0)
    box((.1,s*.945,.125),(1.5,.012,.012),cian,bev=0)
lathe([(0,0),(.060,0)],(0,0,0),M[5])
def tor(p,R,r,m,ax=(0,math.pi/2,0)):bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=64,minor_segments=14,location=p,rotation=ax);bpy.context.object.data.materials.append(m);[setattr(k_,'use_smooth',True) for k_ in bpy.context.object.data.polygons]
for y in(-.17,0,.17):tor((-2.13,y,.50),.062 if y else .070,.006,M[3]);tor((-2.10,y,.50),.045,.006,cian)
box((-2.10,0,.50),(.01,.55,.14),M[5],bev=0);box((-2.235,0,.700),(.012,1.02,.010),M[6],(0,0,0),0)
if V=='C':
    for k in range(-8,9):box((2.10,k*.050,.265),(.10,.006,.12),M[3],bev=0)
if V=='A':
    for s in(1,-1):[box((1.99-.05*k,s*(.50+k*.09),.26),(.16,.006,.13),M[1],(0,0,s*-.5),0) for k in range(4)]
if V=='B':
    for s in(1,-1):[box((2.08-.03*k,s*.44,.225+k*.036),(.10,.62,.006),M[3],(s*.06,0,s*-.40),0) for k in range(3)]
# emblem: a small gold facet, no letters
zE=dict(A=(0,.035),B=(.04,.045),C=(0,.012))[V]
o=mesh('e',[(a_+zE[0],b_,c_+zE[1]) for a_,b_,c_ in((2.22,0,.445),(2.19,.018,.449),(2.13,0,.464),(2.19,-.018,.449),(2.19,0,.459))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[M[3]],smooth=False)
# showroom
fl=mat('piso',(.022,.022,.026),.09,.0);mesh('p',[(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[(0,1,2,3)],[fl]);wl=mat('pared',(.030,.030,.036),.6);[box(p,d,wl,bev=0) for p,d in(((0,-9,4),(40,.3,9)),((0,9,4),(40,.3,9)),((-13,0,4),(.3,20,9)),((13,0,4),(.3,20,9)))]
tb=mat('tubo',(1,1,1),em=(1,.93,.85),es=9);tb2=mat('tubo2',(1,1,1),em=(.45,.7,1),es=7);tb3=mat('tubo3',(1,1,1),em=(1,.3,.75),es=5)
for k in range(5):box((-6+k*3,0,4.6),(.14,9,.05),tb,bev=0)
[box((-10+k*2.5,s*8.8,2.2),(.05,.05,4.2),(tb2 if k%2 else tb3),bev=0) for k in range(9) for s in(-1,1)];[box((-12.8,-6+k*2,2.2),(.05,.05,4.2),tb2,bev=0) for k in range(7)];[box((12.8,-6+k*2,2.2),(.05,.05,4.2),tb3,bev=0) for k in range(7)]
tor((0,0,.004),3.5,.012,M[3],(0,0,0))
def area(p,to,s,e,c=(1,1,1)):l_=bpy.data.lights.new('a','AREA');l_.shape='RECTANGLE';l_.size,l_.size_y=s;l_.energy=e;l_.color=c;o=bpy.data.objects.new('a',l_);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
area((0,0,4.4),(0,0,0),(6,2.2),420);area((5,-6,2.6),(0,0,.5),(4,1.),200,(1,.9,.8));area((-5,6,2.6),(0,0,.5),(4,1.),200,(.6,.8,1));area((-6,-5,2.2),(-1,0,.6),(3,1),170,(.9,.8,1));area((6,5,2.2),(1,0,.6),(3,1),170,(.9,.9,1))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.022,.03,1)
r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=(1280,720) if q>=1 else (720,405);sc.cycles.samples=int(42*q);sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=6;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35
CAM=dict(cara=((6.2,0,1.0),(1.4,0,.46),62),tres=((4.7,-2.6,1.15),(1.15,-.05,.46),42),cerca=((4.2,-1.9,.95),(1.4,-.15,.45),42),frente=((5.1,-3.7,1.25),(.25,.0,.50),38),atras=((-5.1,-3.3,1.35),(-.35,0,.50),37),lado=((0,-7.4,.95),(0,0,.56),50),arriba=((3.6,-3.2,4.0),(0,0,.4),32))
for k in cams:
    p,t,ln=CAM[k];c=bpy.data.cameras.new('c');c.lens=ln;o=bpy.data.objects.new('c',c);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();sc.camera=o;r.filepath=f'/home/claude/auto2/{k}{V}.png';bpy.ops.render.render(write_still=True)
