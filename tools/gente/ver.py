import bpy,sys,math,numpy as np
from mathutils import Vector
def ver(ch,out,views=((0,.98,1.95),(.7,.98,1.95),(3.14,.98,1.95),(0,1.57,.42),(.8,1.57,.42)),w=260,h=560,clay=False):
    """ch: list of (p,uv,t,image path); pictures side by side, a row for each"""
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; s=sc.display.shading; s.light='STUDIO'; s.color_type='TEXTURE'; s.show_cavity=True; s.cavity_type='WORLD'; s.show_shadows=False
    wd=bpy.data.worlds.new('w'); sc.world=wd; s.background_type='WORLD'; wd.color=(.18,.18,.2); sc.view_settings.view_transform='Standard'; c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; sc.render.resolution_x=w; sc.render.resolution_y=h; rows=[]
    for k,(p,n,uv,t,im) in enumerate(ch):
        me=bpy.data.meshes.new('m'); me.from_pydata((p[:,[0,2,1]]*[1,-1,1]).tolist(),[],t.tolist()); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',(uv[t.ravel()]*[1,-1]+[0,1]).ravel()); me.normals_split_custom_set_from_vertices((n[:,[0,2,1]]*[1,-1,1]).tolist()); o=bpy.data.objects.new('o',me); sc.collection.objects.link(o)
        m=bpy.data.materials.new('x'); m.use_nodes=True; q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(im); m.node_tree.nodes.active=q; m.use_backface_culling=True; s.show_backface_culling=False; me.materials.append(m); I=[]
        for a,z,sca in views: c.ortho_scale=sca*max(1,h/w)/1.0 if 0 else sca; co.location=(math.sin(a)*5,-math.cos(a)*5,z); co.rotation_euler=(math.pi/2,0,a); sc.render.filepath='/tmp/np/q.png'; bpy.ops.render.render(write_still=True); I.append(np.asarray(Image.open('/tmp/np/q.png').convert('RGB')))
        rows.append(np.hstack(I)); bpy.data.objects.remove(o)
    Image.fromarray(np.vstack(rows)).save(out,quality=88)
