# everything of the top car but its painted body, from foto.py, as triangles by material (evaluated, light enough for a phone) -> partes.npz
import re,sys,os,numpy as np;os.environ['FRENTE']='B';sys.argv=['x','.3','tres']
s=open('foto.py').read();s=s[:s.index('# showroom')]
s=s.replace('n=96,axis','n=26,axis').replace('major_segments=64,minor_segments=14','major_segments=28,minor_segments=6').replace('t.segments=3','t.segments=1').replace('t.segments=2','t.segments=1').replace('nq=12','nq=4')
exec(s);dg=bpy.context.evaluated_depsgraph_get();out={}
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('cuerpo'):continue
    e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();W=np.array(o.matrix_world);P=np.array([v.co for v in m.vertices]);P=P@W[:3,:3].T+W[:3,3];Nm=np.array([q.vector for q in m.corner_normals])@np.linalg.inv(W[:3,:3]);nm=o.data.materials[0].name if o.data.materials else 'x'
    T=np.array([t.vertices[:] for t in m.loop_triangles]);Lp=np.array([t.loops[:] for t in m.loop_triangles])
    if len(T):out.setdefault(nm,[]).append((P[T].reshape(-1,3),Nm[Lp].reshape(-1,3)))
r={}
for k,q in out.items():p=np.concatenate([a for a,_ in q]);n_=np.concatenate([b for _,b in q]);r[k+'|p']=p.astype('f4');r[k+'|n']=(n_/np.linalg.norm(n_,axis=1,keepdims=True)).astype('f4');print(k,len(p)//3,tuple(bpy.data.materials[k].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]))
np.savez('partes.npz',**r)
