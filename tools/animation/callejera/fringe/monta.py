import bpy,sys,math,numpy as np,collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter
bpy.ops.wm.open_mainfile(filepath='/home/claude/v13/callejera13.blend');rig=bpy.data.objects['Rig'];o=bpy.data.objects['Callejera'];me=o.data;g=[x.name for x in o.vertex_groups];rng=np.random.default_rng(6)
S=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1));nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
V0=np.array([v.co for v in me.vertices]);hm=[i for i,m in enumerate(me.materials) if m.name=='calle_cabeza'];HB=BVHTree.FromPolygons([Vector(v) for v in V0],[list(p.vertices) for p in me.polygons if p.material_index in hm])
# old fringe away
par=list(range(len(V0)))
def f(x):
    while par[x]!=x:par[x]=par[par[x]];x=par[x]
    return x
hair=[p for p in me.polygons if me.materials[p.material_index].name.startswith('pelo')]
for p in hair:
    for v in p.vertices[1:]:par[f(v)]=f(p.vertices[0])
C_=collections.defaultdict(list)
for p in hair:C_[f(p.vertices[0])].append(p)
kill=set();rest=[]
for c,ps in C_.items():
    vs={v for p in ps for v in p.vertices};s={g[q.group] for v in vs for q in me.vertices[v].groups if q.weight>.01}
    if any('fringe' in x for x in s) and not any('front' in x or 'long' in x for x in s):kill|=vs
    else:rest+=[list(p.vertices) for p in ps]
import bmesh
RB=BVHTree.FromPolygons([Vector(v) for v in V0],rest)
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in kill],context='VERTS');bm.to_mesh(me);bm.free();print('removed',len(kill))
# skull radius, as when the hair was made
C=np.array([0,-.004,1.605]);TH=np.radians(np.arange(0,360,4));PH=np.radians(np.arange(0,125,4));dr=lambda th,ph:np.stack([np.sin(th)*np.sin(ph),-np.cos(th)*np.sin(ph),np.cos(ph)],-1);RM=np.zeros((len(TH),len(PH)))
for i,t in enumerate(TH):
    for j,p in enumerate(PH):h=HB.ray_cast(Vector(C+dr(t,p)*.3),Vector(-dr(t,p)));RM[i,j]=(np.array(h[0])-C)@dr(t,p)
RM=gaussian_filter(RM,(1.6,1.2),mode=('wrap','nearest'))
def rad(d):
    th=np.degrees(np.arctan2(d[...,0],-d[...,1]))%360/4;ph=np.degrees(np.arccos(np.clip(d[...,2],-1,1)))/4;i=np.floor(th).astype(int);j=np.clip(np.floor(ph).astype(int),0,len(PH)-2);a=th-i;b=np.clip(ph-j,0,1);n=len(TH);return (RM[i%n,j]*(1-a)+RM[(i+1)%n,j]*a)*(1-b)+(RM[i%n,j+1]*(1-a)+RM[(i+1)%n,j+1]*a)*b
ext=lambda d:.030*S(d[...,2],-.05,1.0)
PX=.010
def tipz(x):
    """lower edge: a touch over the brows, falls to the temples and joins the side locks"""
    a=abs(x-PX);return 1.5975-6.5*a*a-.030*float(S(a,.050,.092))
P_=[];F_=[];U_=[];N_=[];X_=[]
def card(xc,w,lay,var,nv,n,dz=0.,root=.44,yr=-.030,bulge=.0035,sweep=1.,tw=0.,flip=None,xo=0.):
    fl=(rng.random()<.5) if flip is None else flip;b=len(P_);G=np.zeros((n,nv,3))
    for j,u in enumerate(np.linspace(-1,1,nv)):
        x=xc+u*w;r=nrm(np.array([(x-PX)*root+PX*.8+xo,yr,1.72])-C);z=tipz(x)+dz+tw*u;y=-.115+x*x*4.2;d1=nrm(np.array([x,y,z])-C);wa=math.acos(np.clip(r@d1,-1,1))
        for i,t in enumerate(np.linspace(0,1,n)**.92):
            d=(math.sin((1-t)*wa)*r+math.sin(t*wa)*d1)/math.sin(wa);a=(x-PX);d=nrm(d+np.array([1,0,0])*(sweep*(.55*a*math.sin(math.pi*t)*.5+.35*a*float(S(t,.6,1)))))
            G[i,j]=C+d*(rad(d)+float(ext(d))*.86+lay*(.55+.45*float(S(t,0,.25)))+bulge*math.sin(math.pi*min(1,t*1.05))*float(S(t,.2,.6))-.0020*float(S(t,.82,1))-.0012*u*u*(w/.015))
    H=G.reshape(-1,3)
    for k in range(len(H)):     # never closer than 2.5 mm to the forehead, and over the hair that is already there at the root
        co,nn,_,dd=HB.find_nearest(Vector(H[k]),.05)
        if co is not None:
            s=(Vector(H[k])-co).dot(nn)
            if s<.0025+lay*.35:H[k]+=np.array(nn)*(.0025+lay*.35-s)
    G=H.reshape(n,nv,3);dt=np.gradient(G,axis=0);du=np.gradient(G,axis=1);gn=nrm(np.cross(du,dt));out=nrm(G-C);sg=np.sign((gn*out).sum(-1,keepdims=True));gn*=sg;nn=nrm(gn*.45+out*.55)
    ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,nv//2],axis=0),axis=1))];ln/=ln[-1]
    for i in range(n):
        for j in range(nv):
            u=j/(nv-1);u=1-u if fl else u;P_.append(G[i,j]);N_.append(nn[i,j]);U_.append((((var%4)*256+5+u*246)/1024,1-((var//4)*512+3+ln[i]*506)/1024));X_.append(G[i,j])
    for i in range(n-1):
        for j in range(nv-1):
            q=[b+i*nv+j,b+i*nv+j+1,b+(i+1)*nv+j+1,b+(i+1)*nv+j];fn=np.cross(P_[q[1]]-P_[q[0]],P_[q[3]]-P_[q[0]])@out[i,j];F_.append(q if fn>0 else q[::-1])
Rn=rng.uniform
for i,x in enumerate(np.linspace(-.080,.092,9)):card(x,.0155,.0040+.0006*(i%2),i%3,5,11,dz=(.007,.001,.009,.003,.010,.002,.008,.000,.006)[i])
for i,x in enumerate(np.linspace(-.086,.098,10)):card(x+Rn(-.002,.002),.0135,.0066+.0008*(i%2),3+i%3,4,11,dz=(.004,-.003,.006,-.002,.003,-.004,.005,.000,.006,-.002)[i],bulge=.0050,tw=Rn(-.002,.002))
for i,x in enumerate((-.071,-.047,-.020,.018,.041,.066,.083)):card(x,.0115,.0092,3+(i*2)%3,4,10,dz=(-.006,.003,-.005,-.002,.004,-.006,.002)[i],bulge=.0062,sweep=1.3)
for i,x in enumerate((-.078,-.058,-.035,-.012,.004,.029,.052,.076)):card(x,.0125,.0108,6+i%2,3,10,dz=(-.010,-.004,-.009,-.003,-.006,-.010,-.003,-.009)[i],bulge=.0070,sweep=1.5)
# sides: longer and longer until they meet the locks of the face
for sd in(1,-1):
    for x,dz,w,v,l in((.084,-.012,.011,4,.0080),(.090,-.026,.011,5,.0092),(.093,-.044,.010,3,.0104)):card(sd*x,w,l,v,4,12,dz=dz,yr=-.026,bulge=.006,sweep=.8)
P=np.array(P_);N=np.array(N_);U=np.array(U_);print('new fringe tris',2*len(F_),'verts',len(P))
fm=bpy.data.meshes.new('Flequillo');fm.from_pydata(P.tolist(),[],F_);ob=bpy.data.objects.new('Flequillo',fm);bpy.context.scene.collection.objects.link(ob);uv=fm.uv_layers.new(name='UVMap');li=np.array([l.vertex_index for l in fm.loops]);uv.data.foreach_set('uv',U[li].astype(np.float32).ravel());fm.polygons.foreach_set('use_smooth',[True]*len(F_));fm.normals_split_custom_set_from_vertices(N.tolist())
m=bpy.data.materials.new('pelo_flequillo');t=m.node_tree;q=t.nodes['Principled BSDF'];im=lambda f,cs:(lambda i:(setattr(i.colorspace_settings,'name',cs),i)[1])(bpy.data.images.load(f'/home/claude/flequillo/{f}'))
def tx(f,cs):n=t.nodes.new('ShaderNodeTexImage');n.image=im(f,cs);return n
a=tx('fleq_base.png','sRGB');t.links.new(a.outputs[0],q.inputs['Base Color']);k=t.nodes.new('ShaderNodeMath');k.operation='GREATER_THAN';k.inputs[1].default_value=.42;t.links.new(a.outputs[1],k.inputs[0]);t.links.new(k.outputs[0],q.inputs['Alpha']);b=tx('fleq_orm.png','Non-Color');s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(b.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],q.inputs['Roughness']);t.links.new(s.outputs[2],q.inputs['Metallic']);n=tx('fleq_normal.png','Non-Color');r=t.nodes.new('ShaderNodeNormalMap');r.inputs[0].default_value=.8;t.links.new(n.outputs[0],r.inputs[1]);t.links.new(r.outputs[0],q.inputs['Normal']);fm.materials.append(m);m.use_backface_culling=False
# weights: the root with the head, the ends with the three little chains
Z=[1.690,1.645,1.600]
def seg(z):
    if z>1.716:return[(-1,1.)]
    if z>1.686:w=float(S(-z,-1.716,-1.686));return[(-1,1-w),(0,w)]
    if z>1.663:return[(0,1.)]
    if z>1.627:w=float(S(-z,-1.663,-1.627));return[(0,1-w),(1,w)]
    return[(1,1.)]
gs={}
for i,p in enumerate(P):
    a_=float(np.clip(p[0]/.055,-1,1));sd='L' if a_>0 else 'R';a_=float(S(abs(a_),.15,.85));w={}
    for c,k in((sd,a_),('C',1-a_)):
        for s_,q_ in seg(p[2]):n='mixamorig:Head' if s_<0 else f'spring_hair_fringe_{c}_{s_+1}';w[n]=w.get(n,0)+q_*k
    for n,x in w.items():
        if x>.004:(gs.get(n) or gs.setdefault(n,ob.vertex_groups.new(name=n))).add([i],x,'REPLACE')
ob.parent=rig;ob.modifiers.new('Armature','ARMATURE').object=rig
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/flequillo/nueva.blend')
for x in me.materials:x.name=x.name.replace('.001','')
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();print('tris',sum(len(p.vertices)-2 for p in o.data.polygons),[m.name for m in o.data.materials])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/flequillo/unida.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/flequillo/raw.glb',export_format='GLB',export_animations=False,export_tangents=False,export_image_format='AUTO',export_yup=True,export_skins=True,export_influence_nb=4,export_def_bones=False)
sys.path.insert(0,'/home/claude/v13/perf');import post;post.run('/home/claude/flequillo/raw.glb','/home/claude/flequillo/callejera.glb')
