import bpy,numpy as np,sys
D=np.load('/home/claude/auto2/autoB.npz');v,f=D['v'],D['f']
import fast_simplification as fs
a,b=fs.simplify(v.astype('f4'),f.astype('i4'),target_count=120000,agg=3);print(len(b))
m=bpy.data.meshes.new('a');m.from_pydata(a.tolist(),[],b.tolist());m.update();o=bpy.data.objects.new('a',m);bpy.context.collection.objects.link(o)
import bmesh;bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4);bm.to_mesh(m);print('welded',len(m.polygons))
for n in(9000,3000):
    o.modifiers.clear();d=o.modifiers.new('d','DECIMATE');d.ratio=n/len(m.polygons);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();q.calc_loop_triangles();np.savez(f'/tmp/dec{n}.npz',a=np.array([x.co for x in q.vertices]),b=np.array([t.vertices[:] for t in q.loop_triangles]));print(n,len(q.loop_triangles))
