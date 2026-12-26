# walk + cloth of the dress; writes the position of the dress for each frame
import bpy,numpy as np,bmesh,sys,time
from scipy.spatial import cKDTree
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
bpy.ops.wm.open_mainfile(filepath='/home/claude/nueva/vestida.blend');S=bpy.context.scene
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];body=bpy.data.objects['BodyRef'];d=bpy.data.objects['Vestido'];her=[o for o in bpy.data.objects if o.type=='MESH' and o not in(body,d)][0]
sys.path.insert(0,'/home/claude/nueva');import pose;end=int(sys.argv[2]) if len(sys.argv)>2 else 340;clip=sys.argv[3] if len(sys.argv)>3 else 'CJ_Walk';wk,MS=pose.moves(end,int(clip[5:] or 2)) if clip.startswith('MOVES') else pose.series(end,clip);P_=wk.dur*30;print('walk',wk.dur)
# skin that is under the one of the game goes in a bit
B=np.array([v.co for v in body.data.vertices]);N=np.array([v.normal[:] for v in body.data.vertices])
pi=[i for i,m in enumerate(her.data.materials) if m and m.name.startswith(('calle_piel','calle_cabeza'))];hv=np.array([v.co for v in her.data.vertices]);fs=[p for p in her.data.polygons if p.material_index in pi]
q=np.concatenate([np.concatenate([hv[list(p.vertices)],hv[list(p.vertices)].mean(0)[None]]) for p in fs]);dist,_=cKDTree(q).query(B);hid=(sm(.016,.007,dist))[:,None]
# proxy: outer side only
bf=np.array([v.co for v in d.data.vertices]);bm=bmesh.new();bm.from_mesh(d.data);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5);bm.normal_update();T=cKDTree(B)
dl=[]
for f in bm.faces:
    c=np.array(f.calc_center_median());_,i=T.query(c,k=6);n=N[i].mean(0)
    if np.dot(n/np.linalg.norm(n),f.normal)<.1:dl.append(f)
bmesh.ops.delete(bm,geom=dl,context='FACES')
# small islands away
seen=set();k_=[]
for v in bm.verts:
    if v in seen:continue
    q=[v];seen.add(v);isl=[v]
    while q:
        for e in q.pop().link_edges:
            for w in e.verts:
                if w not in seen:seen.add(w);q.append(w);isl.append(w)
    if len(isl)<150:k_+=isl
bmesh.ops.delete(bm,geom=k_,context='VERTS');me=bpy.data.meshes.new('px');bm.to_mesh(me);bm.free();px=bpy.data.objects.new('px',me);S.collection.objects.link(px);bpy.context.view_layer.objects.active=px;px.select_set(True)
m=px.modifiers.new('d','DECIMATE');m.ratio=9000/len(me.polygons);bpy.ops.object.modifier_apply(modifier='d');print('proxy',len(px.data.vertices),len(px.data.polygons))
V=np.array([v.co for v in px.data.vertices])
# weights of the body, without arms
g=[x.name for x in body.vertex_groups];W=np.zeros((len(B),len(g)))
for v in body.data.vertices:
    for q in v.groups:W[v.index,q.group]=q.weight
bad=[i for i,x in enumerate(g) if ('Arm' in x or 'Hand' in x)];arm=W[:,bad].sum(1);W[:,bad]=0;ok=np.where((arm<.6)&(W.sum(1)>.2))[0];W=W/np.maximum(W.sum(1,keepdims=True),1e-6)
def weights(V):
    dd,i=cKDTree(B[ok]).query(V,k=16);w=1/(dd+.004)**2;w/=w.sum(1,keepdims=True);return (W[ok][i]*w[:,:,None]).sum(1)
X=weights(V);sk=sm(1.02,.86,V[:,2])  # the skirt follows the hips, not each leg
leg=[i for i,x in enumerate(g) if 'Leg' in x or 'Foot' in x];h=g.index('mixamorig:Hips');mv=X[:,leg]*(.9*sk)[:,None];X[:,leg]-=mv;X[:,h]+=mv.sum(1)
for j,x in enumerate(g):
    r=np.where(X[:,j]>.002)[0]
    if len(r):
        y=px.vertex_groups.new(name=x)
        for i in r:y.add([int(i)],float(X[i,j]),'REPLACE')
pin=np.where(V[:,2]>1.02,1.,sm(.90,1.02,V[:,2])*.9);y=px.vertex_groups.new(name='pin')
for i,p in enumerate(pin):
    if p>.001:y.add([i],float(p),'REPLACE')
m=px.modifiers.new('A','ARMATURE');m.object=rig;c=px.modifiers.new('C','CLOTH');s=c.settings
s.quality=12;s.mass=.35;s.air_damping=2.;s.tension_stiffness=float(sys.argv[1]) if len(sys.argv)>1 else 9;s.compression_stiffness=s.tension_stiffness;s.shear_stiffness=4;s.bending_stiffness=.6;s.tension_damping=6;s.compression_damping=6;s.shear_damping=5;s.vertex_group_mass='pin';s.pin_stiffness=1
c.collision_settings.collision_quality=5;c.collision_settings.distance_min=.0035;c.collision_settings.use_self_collision=False;c.collision_settings.use_collision=True;c.point_cache.frame_start=1;c.point_cache.frame_end=400
if clip.startswith('MOVES'):   # the arms would be in the way of the knees
    bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(arm>.6)[0]],context='VERTS');bm.to_mesh(body.data);bm.free();B=np.array([v.co for v in body.data.vertices])
bpy.context.view_layer.objects.active=body;m=body.modifiers.new('K','COLLISION');body.collision.thickness_outer=.0035;body.collision.thickness_inner=.02;body.collision.cloth_friction=8;body.collision.damping=.5
end=int(sys.argv[2]) if len(sys.argv)>2 else 340;out=[];t=time.time();depth=[]
for f in range(1,end+1):
    pose.apply(rig,wk.names,MS[f]);S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();e=px.evaluated_get(dg).data;a=np.empty(len(V)*3,np.float32);e.vertices.foreach_get('co',a);out.append(a.reshape(-1,3).copy())
    if f%20==0:
        E=body.evaluated_get(dg).data;b=np.empty(len(B)*3,np.float32);E.vertices.foreach_get('co',b);b=b.reshape(-1,3);n=np.array([v.normal[:] for v in E.vertices]);di,i=cKDTree(b).query(out[-1]);hh=((out[-1]-b[i])*n[i]).sum(1);print(f,'min gap mm',(hh.min()*1000).round(1),'inside',(hh<-.001).sum(),'z low',out[-1][:,2].min().round(3),'max',np.abs(out[-1]).max().round(2),'feet y',[round((rig.matrix_world@rig.pose.bones['mixamorig:'+q+'Foot'].head)[1],2) for q in('Left','Right')],round(time.time()-t),flush=True)
np.savez('/home/claude/nueva/tela%s.npz'%('' if clip=='CJ_Walk' else '_'+clip),out=np.array(out),V=V,F=np.array([p.vertices[:] for p in px.data.polygons]),hid=hid,period=P_)
