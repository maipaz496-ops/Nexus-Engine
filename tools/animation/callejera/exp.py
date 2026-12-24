import bpy
bpy.ops.wm.open_mainfile(filepath='/home/claude/calle/base.blend')
b=bpy.data.objects['BodyRef'];h=bpy.data.objects['HeadRef'];r=bpy.data.objects['Rig']
bpy.context.view_layer.objects.active=b
for o,n in((b,9000),(h,3000)):
    m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(o.data.polygons);bpy.context.view_layer.objects.active=o
    if len(o.modifiers)>1:bpy.ops.object.modifier_move_to_index(modifier='d',index=0)
    bpy.ops.object.modifier_apply(modifier='d')
vg=h.vertex_groups.new(name='mixamorig:Head');vg.add(range(len(h.data.vertices)),1,'REPLACE')
bpy.ops.object.select_all(action='DESELECT');h.select_set(True);b.select_set(True);bpy.context.view_layer.objects.active=b;bpy.ops.object.join()
mt=bpy.data.materials.new('m');mt.use_nodes=True;b.data.materials.clear();b.data.materials.append(mt);mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.35,.42,.55,1)
b.parent=r;bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath='/home/claude/calle/anim/maniqui.glb',export_format='GLB',export_animations=False,export_yup=True,export_skins=True)
