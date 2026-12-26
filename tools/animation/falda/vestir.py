# the girl of the game with the white dress and the trainers, ready for a phone: few triangles, detail baked into pictures, skirt that follows what the cloth did
import bpy,bmesh,numpy as np,sys,collections,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.optimize import nnls
import scipy.sparse as sp
sys.path.insert(0,'/home/claude/nueva');import pose
N='/home/claude/nueva/';OUT=N+'juego/';os.makedirs(OUT,exist_ok=True)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def co(o):a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
bpy.ops.wm.open_mainfile(filepath='/home/claude/flequillo/unida.blend');S=bpy.context.scene;her=bpy.data.objects['Callejera'];rig=bpy.data.objects['Rig'];link=S.collection.objects.link
def dec(o,n):
    m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/len(o.data.polygons));bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d')
# ---- old clothes away
bm=bmesh.new();bm.from_mesh(her.data);mi=[m.name for m in her.data.materials];cl=mi.index('calle_ropa');pi=mi.index('calle_piel');key=lambda v:tuple(round(c,4) for c in v.co);par={}
def find(x):
    while par[x]!=x:par[x]=par[par[x]];x=par[x]
    return x
for f in bm.faces:
    if f.material_index==cl:
        k=[key(v) for v in f.verts]
        for q in k:par.setdefault(q,q)
        for q in k[1:]:par[find(q)]=find(k[0])
comp=collections.defaultdict(list)
for f in bm.faces:
    if f.material_index==cl:comp[find(key(f.verts[0]))].append(f)
drop=[]
for fs in comp.values():
    p=np.array([v.co for f in fs for v in f.verts])
    if not(np.abs(p[:,0]).min()>.24 and p[:,2].max()>.7):drop+=fs
bmesh.ops.delete(bm,geom=drop,context='FACES')
fz=[f for f in bm.faces if f.material_index==pi and abs(f.calc_center_median().x)<.165 and f.calc_center_median().z>.98]
bmesh.ops.bisect_plane(bm,geom=list({v for f in fz for v in f.verts})+list({e for f in fz for e in f.edges})+fz,plane_co=(0,0,1.262),plane_no=(0,0,1))
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==pi and abs(f.calc_center_median().x)<.158 and .98<f.calc_center_median().z<1.262],context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(her.data);bm.free()
# ---- body and high dress as fitted before
with bpy.data.libraries.load(N+'vestida.blend') as(a,b):b.objects=['BodyRef','Vestido']
body,hi=b.objects;link(body);link(hi)
for o in(body,hi):
    o.parent=None;o.matrix_world.identity()
    for m in list(o.modifiers):o.modifiers.remove(m)
B=co(body);BN=np.array([v.normal[:] for v in body.data.vertices]);g=[x.name for x in body.vertex_groups];W=np.zeros((len(B),len(g)))
for v in body.data.vertices:
    for q in v.groups:W[v.index,q.group]=q.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-6);t0=np.load(N+'tela.npz');V,F=t0['V'],t0['F']
# ---- dress, low
me=bpy.data.meshes.new('v');me.from_pydata(V.tolist(),[],F.tolist());bm=bmesh.new();bm.from_mesh(me);
left={e for e in bm.edges if e.is_boundary};small=[]
while left:
    q=[left.pop()];lp=list(q)
    while q:
        for v in q.pop().verts:
            for e in v.link_edges:
                if e in left:left.discard(e);q.append(e);lp.append(e)
    L_=sum(e.calc_length() for e in lp);zz=np.mean([e.verts[0].co.z for e in lp])
    if len(lp)<=16 or (L_<.20 and zz<1.25):small+=lp
r_=bmesh.ops.holes_fill(bm,edges=small,sides=0);print('holes closed',len(r_['faces']));bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]) if False else None;bm.to_mesh(me);bm.free();lo=bpy.data.objects.new('VestidoJuego',me);link(lo);dec(lo,5600)
bm=bmesh.new();bm.from_mesh(lo.data);left={e for e in bm.edges if e.is_boundary}
while left:
    q=[left.pop()];lp=list(q)
    while q:
        for v in q.pop().verts:
            for e in v.link_edges:
                if e in left:left.discard(e);q.append(e);lp.append(e)
    zs=[v.co.z for e in lp for v in e.verts];print('open edge: %d edges, %.3f m, z %.3f-%.3f'%(len(lp),sum(e.calc_length() for e in lp),min(zs),max(zs)))
    if min(zs)>.75 and max(zs)<1.15:
        r_=bmesh.ops.holes_fill(bm,edges=lp,sides=0)['faces'];lf=[e for e in lp if e.is_boundary]
        if lf:   # not a clean ring: sew what is left, edge by edge, to its neighbour
            r_+=[f for f in bmesh.ops.triangle_fill(bm,edges=lf,use_beauty=True)['geom'] if isinstance(f,bmesh.types.BMFace)];bmesh.ops.recalc_face_normals(bm,faces=r_)
        print('  closed with',len(r_),'left',sum(e.is_boundary for e in lp))
bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.normal_update()
fl=[f for f in bm.faces if f.normal.dot(f.calc_center_median()-Vector((0,.012,f.calc_center_median().z)))<0 and .75<f.calc_center_median().z<1.0 and f.normal.dot(Vector((f.calc_center_median().x,f.calc_center_median().y-.012,0)).normalized())<-.5];print('turned',len(fl));bmesh.ops.reverse_faces(bm,faces=fl);bm.to_mesh(lo.data);bm.free();P=co(lo);print('dress',len(P),len(lo.data.polygons))
bad=[i for i,x in enumerate(g) if 'Arm' in x or 'Hand' in x];arm=W[:,bad].sum(1);W2=W.copy();W2[:,bad]=0;W2/=np.maximum(W2.sum(1,keepdims=True),1e-6);ok=np.where(arm<.6)[0]
def near(P,k=16):d,i=cKDTree(B[ok]).query(P,k=k);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);return (W2[ok][i]*w[:,:,None]).sum(1)
X=near(P)
# what the cloth did: P follows the proxy
tv=cKDTree(V);dq,iq=tv.query(P,k=6);wq=1/(dq+.002)**2;wq/=wq.sum(1,keepdims=True);_,nb=tv.query(V,k=22);X0=V[nb]-V[nb].mean(1)[:,None]
def follow(p):
    X1=p[nb]-p[nb].mean(1)[:,None];H=np.einsum('nki,nkj->nij',X0,X1);U,_,Vt=np.linalg.svd(H);D=np.sign(np.linalg.det(np.einsum('nji,nkj->nik',Vt,U)));Vt[:,2]*=D[:,None];R=np.einsum('nji,nkj->nik',Vt,U);return ((p[iq]+np.einsum('nkij,nkj->nki',R[iq],P[:,None]-V[iq]))*wq[:,:,None]).sum(1)
import falda
lk=np.where((B[:,2]>.50)&(B[:,2]<1.06)&(arm<.3))[0]
def skin(M,nm):
    gb=[i for i,x in enumerate(g) if x in nm];Mv=np.einsum('nb,bij->nij',W[lk][:,gb],M[[nm.index(g[i]) for i in gb]]);n=np.einsum('nij,nj->ni',Mv[:,:3,:3],BN[lk]);return np.einsum('nij,nj->ni',Mv[:,:3,:3],B[lk])+Mv[:,:3,3],n/np.linalg.norm(n,axis=1)[:,None]
gb=None;rig0={b.name:np.array(b.head_local) for b in rig.data.bones};D=falda.data();FW,K,place,goal=falda.fit(P,follow,rig0,D,skin);falda.write(K);cg=falda.cage(P);cn=['skirt_%02d'%i for i in range(len(cg))]
lb=np.where((B[:,2]>.50)&(B[:,2]<.80)&(arm<.3))[0]
for c in dict.fromkeys(d[0] for d in D):
    fs=[i for i,d in enumerate(D) if d[0]==c][::3];worst=0;cnt=0
    for f in fs:
        M=D[f][2];nm=D[f][3];gb=[i for i,x in enumerate(g) if x in nm];Mv=np.einsum('nb,bij->nij',W[lb][:,gb],M[[nm.index(g[i]) for i in gb]]);Bp=np.einsum('nij,nj->ni',Mv[:,:3,:3],B[lb])+Mv[:,:3,3];Bn=np.einsum('nij,nj->ni',Mv[:,:3,:3],BN[lb]);p=place(f)[P[:,2]<.80];d,i=cKDTree(Bp).query(p,k=4);h=((p[:,None]-Bp[i])*Bn[i]).sum(2).mean(1);h=h[d[:,0]<.05];worst=min(worst,h.min()) if len(h) else worst;cnt+=(h<-.003).mean() if len(h) else 0
    print('skirt %-9s inside a leg: worst %.1f mm, %.1f%% of the points'%(c,worst*1e3,100*cnt/len(fs)))
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT');eb=rig.data.edit_bones
for n_,p_ in zip(cn,cg):
    q_=eb.new(n_);q_.head=Vector(p_);q_.tail=Vector(p_)+Vector((0,0,.03));q_.parent=eb['mixamorig:Hips'];q_.use_connect=False;q_.use_deform=True
bpy.ops.object.mode_set(mode='OBJECT');k=sm(1.12,falda.TOP,P[:,2])[:,None];hp=np.zeros((len(P),len(g)));hp[:,g.index('mixamorig:Hips')]=1;X=X*(1-k)+hp*k
lw=P[:,2]<falda.TOP;X[lw]=0;X[lw,g.index('mixamorig:Hips')]=FW[lw,0];X=np.c_[X,np.where(lw[:,None],FW[:,1:],0)];g0=len(g);g=g+cn
def weigh(o,X):
    o.vertex_groups.clear();vg={}
    for i,r in enumerate(X):
        t=np.argsort(-r)[:4];r=r[t];z=r[r>.004].sum()
        for j,w in zip(t,r):
            if w>.004:(vg.get(j) or vg.setdefault(j,o.vertex_groups.new(name=g[j]))).add([i],float(w/z),'REPLACE')
weigh(lo,X)
if '--fit' in sys.argv:sys.exit()
# ---- skin that shows: legs, waist on the open side
T=BVHTree.FromPolygons([Vector(p) for p in P],[p.vertices[:] for p in lo.data.polygons]);bm=bmesh.new();bm.from_mesh(body.data);bm.normal_update();hid=set()
for v in bm.verts:
    if v.co.z>.70 and T.ray_cast(v.co+v.normal*.0005,v.normal,.06)[0] is not None:hid.add(v)
for _ in range(3):hid={v for v in hid if all(e.other_vert(v) in hid for e in v.link_edges)}
ka=cKDTree(np.array([v.co for p_ in her.data.polygons if p_.material_index==pi for v in [her.data.vertices[i] for i in p_.vertices]]))
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v in hid and v.co.z>1.0) or (v.co.z>1.0 and ka.query(np.array(v.co))[0]<.012) or (v.co.z>1.0 and abs(v.co.x)>.135) or v.co.z>1.30 or abs(v.co.x)>.215 and v.co.z>.6 or v.co.z<.045 or v.co.z<.095 and v.co.y<-.045],context='VERTS');isl=[];seen=set()
for v in bm.verts:
    if v in seen:continue
    q=[v];seen.add(v);c=[v]
    while q:
        for ed in q.pop().link_edges:
            w=ed.other_vert(ed.verts[0]) if False else None
            for w in ed.verts:
                if w not in seen:seen.add(w);q.append(w);c.append(w)
    if len(c)<60:isl+=c
bmesh.ops.delete(bm,geom=isl,context='VERTS');bm.to_mesh(body.data);bm.free();dec(body,4400);bm=bmesh.new();bm.from_mesh(body.data);bmesh.ops.triangulate(bm,faces=bm.faces[:])
for z in(.728,):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z),plane_no=(0,0,1))
bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.normal_update()
for v in bm.verts:
    if v.co.z>.7279:v.co+=v.normal*.0012*sm(.728,.733,v.co.z)
bm.to_mesh(body.data);bm.free();P2=co(body);d,i=cKDTree(B).query(P2,k=4);w=1/(d+1e-4);w/=w.sum(1,keepdims=True);weigh(body,np.c_[(W[i]*w[:,:,None]).sum(1),np.zeros((len(P2),len(cn)))]);print('legs',len(body.data.polygons))
# ---- trainers
with bpy.data.libraries.load(N+'zapas.blend') as(a,b):b.objects=['Zapas']
zh=b.objects[0];link(zh);zh.parent=None
for m in list(zh.modifiers):zh.modifiers.remove(m)
zl=zh.copy();zl.data=zh.data.copy();link(zl);m=zl.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.0024;bpy.context.view_layer.objects.active=zl;bpy.ops.object.modifier_apply(modifier='r');dec(zl,1500)
bm=bmesh.new();bm.from_mesh(zl.data);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(zl.data);bm.free();zp=co(zh);zg=[x.name for x in zh.vertex_groups];d,i=cKDTree(zp).query(co(zl),k=3);zl.vertex_groups.clear();vg={}
for v,(a,b) in enumerate(zip(d,i)):
    c=collections.Counter()
    for q,j in zip(a,b):
        for x in zh.data.vertices[int(j)].groups:c[zg[x.group]]+=x.weight/(q+1e-4)
    s=sum(c.values())
    for x,w in c.items():
        if w/s>.004:(vg.get(x) or vg.setdefault(x,zl.vertex_groups.new(name=x))).add([v],w/s,'REPLACE')
print('shoes',len(zl.data.polygons))
# ---- pictures
# the dress is a thick shell: only its outer side may be photographed
bm=bmesh.new();bm.from_mesh(hi.data);bm.normal_update();c_=np.array([f.calc_center_median() for f in bm.faces]);n_=np.array([f.normal for f in bm.faces]);_,i=cKDTree(B).query(c_,k=6);bn_=BN[i].mean(1);inner=(n_*bn_).sum(1)<-.05*np.linalg.norm(bn_,axis=1);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[j] for j in np.where(inner)[0]],context='FACES');bm.to_mesh(hi.data);bm.free();print('outer side',len(hi.data.polygons))
for h_ in(hi,zh):
    for m_ in h_.data.materials:
        b_=[x for x in m_.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]
        for l_ in list(b_.inputs['Metallic'].links):m_.node_tree.links.remove(l_)
        b_.inputs['Metallic'].default_value=0
for o in(lo,zl,body):
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.clear()
def unwrap(objs,margin,scale={}):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        for l in list(o.data.uv_layers):o.data.uv_layers.remove(l)
        o.data.uv_layers.new(name='UVMap');o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(76),island_margin=margin,area_weight=.6,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
unwrap([lo,zl],.004);unwrap([body],.006)
S.render.engine='CYCLES';S.cycles.samples=8;S.render.bake.margin=10;S.render.bake.use_selected_to_active=True
def target(name,size,data):
    i=bpy.data.images.new(name,size,size,alpha=False,is_data=data);return i
def bake(lows,highs,typ,name,size,data,**k):
    img=target(name,size,data);img.generated_color=(.5,.5,1,1) if typ=='NORMAL' else (.9,.9,.9,1);S.render.bake.use_clear=False
    for l,h in zip(lows,highs):
        m=bpy.data.materials.new('b');n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;m.node_tree.nodes.active=n;l.data.materials.clear();l.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');h.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l;h.hide_render=l.hide_render=False
        bpy.ops.object.bake(type=typ,**k)
    img.filepath_raw=OUT+name+'.png';img.file_format='PNG';img.save();return img
S.render.bake.cage_extrusion=.006;S.render.bake.max_ray_distance=.016
SZ=2048;bake([lo,zl],[hi,zh],'DIFFUSE','cuerpo_vestido_base',SZ,False,pass_filter={'COLOR'});bake([lo,zl],[hi,zh],'NORMAL','cuerpo_vestido_normal',SZ,True);bake([lo,zl],[hi,zh],'ROUGHNESS','rough',1024,True)
S.cycles.samples=48;bake([lo,zl],[hi,zh],'AO','ao',1024,True);S.render.bake.use_selected_to_active=False
import cv2
nm=cv2.imread(OUT+'cuerpo_vestido_normal.png');bad_=cv2.dilate((nm[:,:,0]<150).astype(np.uint8),np.ones((5,5),np.uint8));fl_=nm.copy();fl_[bad_>0]=(255,128,128);a_=cv2.GaussianBlur(bad_.astype(np.float32),(0,0),1.5)[:,:,None];nm=(nm*(1-a_)*(1-bad_[:,:,None])+fl_*np.maximum(a_,bad_[:,:,None])+nm*0).clip(0,255)
nm=np.where(bad_[:,:,None]>0,fl_,cv2.imread(OUT+'cuerpo_vestido_normal.png')).astype(np.uint8);cv2.imwrite(OUT+'cuerpo_vestido_normal.png',nm);print('normal pixels repaired %.2f%%'%(bad_.mean()*100))
r=cv2.imread(OUT+'rough.png')[:,:,0];ao=cv2.GaussianBlur(cv2.imread(OUT+'ao.png')[:,:,0],(0,0),1.2);ao=np.clip(ao.astype(float)*.62+97,0,255).astype(np.uint8);cv2.imwrite(OUT+'cuerpo_vestido_orm.png',np.dstack([np.zeros_like(r),np.clip(r,120,255),ao]))
# skin of the legs: same tone as the arms, black shorts from the cut up
pm=bpy.data.materials['calle_piel'];im=[n for n in pm.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB'][0].image;px=np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],4);uv=her.data.uv_layers[0].data;k=her.data.materials.find('calle_piel')
U=np.array([uv[l].uv[:] for p in her.data.polygons if p.material_index==k and .95<p.center.z<1.30 for l in p.loop_indices]);c=np.median(px[((U[:,1]%1)*(im.size[1]-1)).astype(int),((U[:,0]%1)*(im.size[0]-1)).astype(int),:3],0);print('skin',c.round(3));q=1024;pic=np.zeros((q,q,3),np.float32);pic[:]=c[::-1]*255
rg=np.random.default_rng(3);nz=cv2.resize(rg.random((24,24)).astype(np.float32),(q,q),interpolation=cv2.INTER_CUBIC)-.5;pic*=(1+nz[:,:,None]*np.array([.10,.07,.02]));rf=np.full((q,q),135,np.uint8);ul=body.data.uv_layers[0].data
T_=lambda p:np.array([[ul[l].uv[0]*q,(1-ul[l].uv[1])*q] for l in p.loop_indices]);skn=pic.copy()
fine=lambda im,t,c:cv2.fillPoly(im,[np.round(t*16).astype(np.int32)],c,cv2.LINE_8,4)
dk=[p for p in body.data.polygons if .728<p.center.z<1.0];lt=[p for p in body.data.polygons if not .728<p.center.z<1.0]
mk=np.zeros((q,q),np.uint8)
for p in dk:fine(mk,T_(p),255);cv2.polylines(mk,[np.round(T_(p)).astype(np.int32)],True,255,5)
m2=np.zeros((q,q),np.uint8)
for p in lt:fine(m2,T_(p),255)
mk[m2>0]=0
for p in dk:fine(mk,T_(p),255)
pic[mk>0]=(26,25,24);rf[mk>0]=205
cv2.imwrite(OUT+'cuerpo_piernas_base.png',np.clip(pic,0,255).astype(np.uint8));cv2.imwrite(OUT+'cuerpo_piernas_orm.png',np.dstack([np.zeros_like(rf),rf,np.full_like(rf,235)]));cv2.imwrite(OUT+'cuerpo_piernas_normal.png',np.full((64,64,3),(255,128,128),np.uint8))
def material(name,stem):
    m=bpy.data.materials.new(name);m.use_backface_culling=False;t=m.node_tree;b=t.nodes['Principled BSDF']
    def tex(f,cs):x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(OUT+f);x.image.colorspace_settings.name=cs;return x
    t.links.new(tex(stem+'_base.png','sRGB').outputs[0],b.inputs['Base Color']);o=tex(stem+'_orm.png','Non-Color');s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(o.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness']);t.links.new(s.outputs[2],b.inputs['Metallic'])
    n=tex(stem+'_normal.png','Non-Color');q=t.nodes.new('ShaderNodeNormalMap');t.links.new(n.outputs[0],q.inputs[1]);t.links.new(q.outputs[0],b.inputs['Normal']);return m
mv=material('calle_vestido','cuerpo_vestido');mp=material('calle_piel_piernas','cuerpo_piernas')
for o,m in((lo,mv),(zl,mv),(body,mp)):
    o.data.materials.clear();o.data.materials.append(m)
    for p in o.data.polygons:p.material_index=0
for o in(hi,zh):bpy.data.objects.remove(o)
for o in(lo,zl,body):o.parent=rig;o.modifiers.new('Armature','ARMATURE').object=rig
bpy.ops.object.select_all(action='DESELECT')
for o in(lo,zl,body,her):o.select_set(True)
bpy.context.view_layer.objects.active=her;bpy.ops.object.join();print('all',sum(len(p.vertices)-2 for p in her.data.polygons),[m.name for m in her.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=OUT+'vestida_juego.blend')
bpy.ops.export_scene.gltf(filepath=OUT+'raw.glb',export_format='GLB',export_animations=False,export_tangents=False,export_image_format='AUTO',export_yup=True,export_skins=True,export_influence_nb=4,export_def_bones=False)
sys.path.insert(0,'/home/claude/v13/perf');import post;post.run(OUT+'raw.glb',OUT+'callejera.glb');print('size',os.path.getsize(OUT+'callejera.glb'))
