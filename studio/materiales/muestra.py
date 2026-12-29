"""Pictures to judge the materials: a rounded block under sun and sky for each, all on one sheet.
python3 muestra.py <folder with fotos> <sheet.jpg> [--px 460] [--col 6] [--rayos 48] [--cerca] [id ...]      --cerca: from close by"""
import argparse, json, math, os, sys, tempfile
import bpy, cv2
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))


def scene(px, rays, near):
    s = bpy.context.scene
    for o in list(s.objects): bpy.data.objects.remove(o)
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = rays; c.use_denoising = True; c.max_bounces = 4; c.use_adaptive_sampling = True; r = s.render; r.resolution_x, r.resolution_y = px, px; r.threads_mode = 'FIXED'; r.threads = 2; r.image_settings.file_format = 'PNG'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .1
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; n = w.node_tree.nodes; sky = n.new('ShaderNodeTexSky'); sky.sun_disc = False; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(-50); w.node_tree.links.new(sky.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = .062
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 5.2; l.angle = .02; l.color = (1, .93, .82); o = bpy.data.objects.new('s', l); o.rotation_euler = (math.radians(52), 0, math.radians(-62)); s.collection.objects.link(o)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .5)); b = bpy.context.object; m = b.modifiers.new('b', 'BEVEL'); m.width = .17; m.segments = 10; m.limit_method = 'NONE'; bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_smooth(); me = b.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data
    for p in me.polygons:
        q = p.normal; k = max(range(3), key=lambda i: abs(q[i])); g = 1 if q[k] > 0 else -1
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = [(v.y * g, v.z), (-v.x * g, v.z), (v.x * g, v.y)][k]
    bpy.ops.mesh.primitive_plane_add(size=60); f = bpy.context.object; g = bpy.data.materials.new('g'); g.use_nodes = True; d = g.node_tree.nodes['Principled BSDF']; d.inputs['Base Color'].default_value = (.115, .12, .13, 1); d.inputs['Roughness'].default_value = .8; f.data.materials.append(g)
    cam = bpy.data.cameras.new('c'); cam.lens = 70 if not near else 85; o = bpy.data.objects.new('c', cam); s.collection.objects.link(o); s.camera = o; o.location = (1.75, -2.75, 1.75) if not near else (.75, -1.55, 1.0); at = Vector((0, 0, .47) if not near else (.10, -.5, .52)); o.rotation_euler = (at - o.location).to_track_quat('-Z', 'Y').to_euler(); return s, b


def dress(b, folder, m, scale):
    mt = bpy.data.materials.new('m'); mt.use_nodes = True; T = mt.node_tree; N = T.nodes; L = T.links; p = N['Principled BSDF']; uv = N.new('ShaderNodeUVMap'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); mp.inputs['Location'].default_value = (.37, .21, 0); L.new(uv.outputs[0], mp.inputs[0]); ims = []
    def tex(f, data): n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(folder, f), check_existing=False); n.interpolation = 'Cubic'; ims.append(n.image); L.new(mp.outputs[0], n.inputs[0]); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return n
    c, n, o = tex(m['id'] + '_color.jpg', 0), tex(m['id'] + '_normal.jpg', 1), tex(m['id'] + '_orm.png', 1); s = N.new('ShaderNodeSeparateColor'); L.new(o.outputs[0], s.inputs[0]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = .85; ins = [i for i in x.inputs if i.enabled]; L.new(c.outputs[0], ins[1]); L.new(s.outputs[0], ins[2]); L.new([k for k in x.outputs if k.enabled][0], p.inputs['Base Color']); L.new(s.outputs[1], p.inputs['Roughness']); L.new(s.outputs[2], p.inputs['Metallic']); nm = N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = m['normal']; L.new(n.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], p.inputs['Normal']); b.data.materials.clear(); b.data.materials.append(mt); return mt, ims


def main():
    a = argparse.ArgumentParser(); a.add_argument('folder'); a.add_argument('out'); a.add_argument('ids', nargs='*'); a.add_argument('--px', type=int, default=460); a.add_argument('--col', type=int, default=6); a.add_argument('--rayos', type=int, default=48); a.add_argument('--cerca', action='store_true'); a.add_argument('--libro'); a = a.parse_args()
    book = a.libro or next(p for p in (os.path.join(a.folder, 'materiales.json'), os.path.join(a.folder, '..', 'materiales.json')) if os.path.exists(p)); ms = [m for m in json.load(open(book))['materiales'] if not a.ids or m['id'] in a.ids]; s, b = scene(a.px, a.rayos, a.cerca); f = os.path.join(tempfile.gettempdir(), 'ragon_m%d.png' % os.getpid()); font = os.path.join(HERE, '../../royale/android/app/src/main/res/font/rajdhani_bold.ttf'); big, small = ImageFont.truetype(font, a.px // 13), ImageFont.truetype(font, a.px // 20); bar = a.px // 7; rows = -(-len(ms) // a.col); sheet = Image.new('RGB', (a.col * a.px, rows * (a.px + bar)), (24, 26, 32)); d = ImageDraw.Draw(sheet)
    for i, m in enumerate(ms):
        mt, ims = dress(b, a.folder, m, .8 if not a.cerca else .55); s.render.filepath = f; bpy.ops.render.render(write_still=True); x, y = i % a.col * a.px, i // a.col * (a.px + bar); sheet.paste(Image.open(f).convert('RGB'), (x, y)); d.text((x + a.px * .5, y + a.px + bar * .30), m['nombre'], (255, 236, 190), big, 'mm'); d.text((x + a.px * .5, y + a.px + bar * .74), f"{m['name']}  ·  {m['metros']:g} m", (170, 178, 192), small, 'mm'); bpy.data.materials.remove(mt); [bpy.data.images.remove(q) for q in ims]; os.remove(f)
    sheet.save(a.out, quality=92)


if __name__ == '__main__': main()
