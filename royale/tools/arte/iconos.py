"""Icons of the lobby, modelled and lit here in Blender.  python3 royale/tools/arte/iconos.py  ->  /tmp/ic/*.png"""
import bpy, math, os, sys
from mathutils import Vector
os.makedirs('/tmp/ic', exist_ok=True); N = 192; D = bpy.data; O = bpy.ops
def reset():
    O.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 72; s.cycles.use_denoising = False; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = N * 2; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - High Contrast'; s.view_settings.exposure = .55
    w = D.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; g = t.nodes.new('ShaderNodeTexGradient'); c = t.nodes.new('ShaderNodeTexCoord'); m = t.nodes.new('ShaderNodeMapping'); m.inputs[2].default_value = (0, math.pi / 2, 0); m.inputs[1].default_value = (.5, 0, 0); r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.012, .010, .018, 1); e[1].color = (.75, .80, 1, 1); e.new(.52).color = (.10, .05, .06, 1); t.links.new(c.outputs[0], m.inputs[0]); t.links.new(m.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .8
    for loc, size, power, col in (((-3, -3.5, 4.5), 2.5, 330, (1, .95, .9)), ((4, -1, 1.5), 2, 190, (1, .22, .16)), ((0, 4, 3.5), 3, 260, (.65, .8, 1)), ((-4, 0, -1), 1.5, 40, (.6, .7, 1))): l = D.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = col; o = D.objects.new('l', l); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)
    cam = D.cameras.new('c'); cam.type = 'PERSP'; cam.lens = 85; o = D.objects.new('c', cam); o.location = (1.7, -6.6, 2.35); o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); s.camera = o
def mat(n, col, metal=0., rough=.4, coat=0., wear=.25, bump=.0, emit=0):
    m = D.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    q = t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 7; q.inputs['Detail'].default_value = 9; r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .75; r.inputs[3].default_value = max(.04, rough - wear * .45); r.inputs[4].default_value = min(1, rough + wear * .6); t.links.new(q.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Roughness'])
    mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (*[c * .72 for c in col], 1); mix.inputs[7].default_value = (*col, 1); t.links.new(q.outputs[0], mix.inputs[0]); t.links.new(mix.outputs[2], b.inputs['Base Color'])
    if bump: k = t.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = .02; q2 = t.nodes.new('ShaderNodeTexNoise'); q2.inputs['Scale'].default_value = 60; t.links.new(q2.outputs[0], k.inputs['Height']); t.links.new(k.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def done(o, m, bev=.03, seg=3, smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = .6
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    return o
def box(size, at, m, bev=.04, rot=(0, 0, 0)): O.mesh.primitive_cube_add(size=1, location=at, rotation=rot); o = bpy.context.object; o.scale = size; O.object.transform_apply(location=False, rotation=False); return done(o, m, bev)
def cyl(r, h, at, m, bev=.03, rot=(0, 0, 0), n=64, r2=None):
    if r2 is None: O.mesh.primitive_cylinder_add(radius=r, depth=h, location=at, rotation=rot, vertices=n)
    else: O.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=at, rotation=rot, vertices=n)
    return done(bpy.context.object, m, bev)
def lathe(prof, m, at=(0, 0, 0), rot=(0, 0, 0), n=72):
    v = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in [2 * math.pi * i / n for i in range(n)]]; f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]; me = D.meshes.new('l'); me.from_pydata(v, [], f); o = D.objects.new('l', me); o.location = at; o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o); return done(o, m, 0)
def tor(R, r, at, m, rot=(0, 0, 0)): O.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=at, rotation=rot, major_segments=72, minor_segments=20); return done(bpy.context.object, m, 0)
def ball(r, at, m, k=(1, 1, 1)): O.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=64, ring_count=40); o = bpy.context.object; o.scale = k; return done(o, m, 0)
def prism(pts, h, at, m, rot=(0, 0, 0), bev=.03):
    n = len(pts); v = [(x, y, z) for z in (-h / 2, h / 2) for x, y in pts]; f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; me = D.meshes.new('p'); me.from_pydata(v, [], f); o = D.objects.new('p', me); o.location = at; o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o); return done(o, m, bev)
UP = math.pi / 2
def M(): return dict(steel=mat('steel', (.55, .57, .60), 1, .28), dark=mat('dark', (.045, .047, .055), .85, .38), red=mat('red', (.52, .008, .012), .25, .28, .6), gold=mat('gold', (.95, .56, .14), 1, .20), brass=mat('brass', (.78, .45, .15), 1, .24), copper=mat('copper', (.75, .27, .12), 1, .26), white=mat('white', (.80, .78, .74), 0, .6, bump=.1), black=mat('black', (.012, .012, .014), 0, .5), olive=mat('olive', (.085, .10, .045), .2, .55, bump=.25), rubber=mat('rubber', (.02, .02, .022), 0, .75))
def tienda(m):
    lathe([(0, -1.15), (.50, -1.15), (.56, -1.10), (.56, -1.04), (.52, -1.0), (.52, .45), (.50, .52), (.40, .62), (.36, .66), (.36, .72)], m['red']); lathe([(.525, -.62), (.527, -.62), (.527, .10), (.525, .10)], m['white']); [tor(.535, .025, (0, 0, z), m['steel']) for z in (-1.05, .47)]
    lathe([(.0, .70), (.40, .70), (.41, .74), (.41, 1.10), (.36, 1.16), (0, 1.16)], m['dark'], (0, 0, 0)); prism([(-.30, -.05), (.05, .32), (-.02, .06), (.30, .06), (-.05, -.32), (.02, -.05)], .02, (.18, -.505, -.26), m['red'], (UP, 0, .33), .004); [ball(r, p, m['red']) for r, p in ((.16, (-.95, -.2, .55)), (.09, (-1.12, -.3, .88)), (.065, (-.78, -.35, .95)), (.05, (-1.22, -.1, .45)))]
def misiones(m):
    r = (0, 0, .30); box((1.6, .12, 2.1), (0, 0, -.05), m['copper' if 0 else 'dark'], .06, r); c, s = math.cos(.3), math.sin(.3); P = lambda x, y, z: (x * c - y * s, x * s + y * c, z); box((1.38, .04, 1.8), P(0, -.09, -.12), m['white'], .01, r); box((.75, .16, .22), P(0, -.10, .98), m['steel'], .06, r); cyl(.13, .12, P(0, -.12, 1.10), m['gold'], .03, (UP, 0, .3))
    for i, z in enumerate((.42, -.10, -.62)):
        box((.30, .03, .30), P(-.42, -.115, z), m['black'], .01, r); box((.22, .02, .22), P(-.42, -.13, z), m['white'], .01, r); box((.62, .02, .085), P(.24, -.115, z + .05), m['black'], .01, r); box((.40, .02, .06), P(.13, -.115, z - .09), m['rubber'], .01, r)
        if i < 2: box((.10, .06, .24), P(-.47, -.16, z), m['red'], .02, (0, -.75, .3)); box((.10, .06, .42), P(-.34, -.16, z + .07), m['red'], .02, (0, .62, .3))
def carrera(m):
    lathe([(0, .0), (.10, .0), (.16, -.10), (.10, -.42), (.12, -.50), (.30, -.56), (.33, -.62), (0, -.62)], m['gold']); lathe([(.10, -.04), (.30, .06), (.52, .32), (.64, .70), (.68, 1.06), (.72, 1.10), (.70, 1.15), (.64, 1.12), (.58, .72), (.44, .36), (.2, .14), (0, .10)], m['gold']); [tor(.27, .055, (x * .70, 0, .70), m['gold'], (UP, 0, 0)) for x in (-1, 1)]
    cyl(.48, .16, (0, 0, -.70), m['dark'], .03); cyl(.58, .34, (0, 0, -.95), m['dark'], .05); box((.46, .05, .16), (.12, -.565, -.95), m['gold'], .02, (0, 0, .2)); prism([(.24 * math.cos(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .42), .24 * math.sin(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .42)) for i in range(10)], .07, (.14, -.64, .66), m['red'], (UP + .18, 0, .22), .02)
def entrenar(m):
    r = (UP, 0, .34); d = Vector((math.sin(.34), -math.cos(.34), 0)); [cyl(R, .12 + i * .035, tuple(d * (i * .02)), m[k], .02, r) for i, (R, k) in enumerate(((1.14, 'dark'), (1.06, 'white'), (.84, 'red'), (.60, 'white'), (.37, 'red'), (.15, 'gold')))]; tor(1.10, .06, (0, 0, 0), m['steel'], r)
    for x, z in ((.16, .10), (-.30, .34), (.42, -.22)): p = Vector((x * math.cos(.34), x * math.sin(.34), z)) + d * .15; cyl(.075, .06, tuple(p), m['black'], .01, r); tor(.085, .022, tuple(p + d * .02), m['steel'], r)
def ajustes(m):
    pts = []; n = 10
    for i in range(n): a = 2 * math.pi * i / n; w = math.pi / n; pts += [(R * math.cos(a + o * w), R * math.sin(a + o * w)) for R, o in ((.82, -.62), (1.10, -.40), (1.10, .40), (.82, .62))]
    r = (UP, 0, .36); d = Vector((math.sin(.36), -math.cos(.36), 0)); prism(pts, .34, (0, 0, 0), m['steel'], r, .035); tor(.60, .05, tuple(d * .18), m['dark'], r); cyl(.52, .40, (0, 0, 0), m['dark'], .04, r); cyl(.30, .50, (0, 0, 0), m['gold'], .05, r); cyl(.15, .54, (0, 0, 0), m['black'], .02, r)
    for i in range(6): a = i * math.pi / 3 + .2; p = Vector((.42 * math.cos(a) * math.cos(.36), .42 * math.cos(a) * math.sin(.36), .42 * math.sin(a))) + d * .21; cyl(.055, .05, tuple(p), m['steel'], .012, r, 6)
def almacen(m):
    box((2.0, 1.25, .85), (0, 0, -.30), m['olive'], .05); box((2.06, 1.31, .34), (0, 0, .36), m['olive'], .06); [box((.10, 1.36, 1.30), (x, 0, .0), m['dark'], .03) for x in (-.72, .72)]; [box((.22, .08, .30), (x, -.67, .15), m['steel'], .03) for x in (-.36, .36)]; box((.50, .05, .22), (0, -.655, -.34), m['red'], .02); tor(.17, .03, (1.05, 0, -.18), m['steel'], (0, UP, 0)); [cyl(.045, .05, (x, -.69, z), m['steel'], .01, (UP, 0, 0), 12) for x in (-.72, .72) for z in (-.6, .05, .42)]
def armas(m):
    def shell(at, rot, k): o1 = lathe([(0, -1.02), (.24, -1.02), (.25, -.99), (.25, -.94), (.20, -.92), (.20, -.88), (.25, -.85), (.255, .22), (.17, .42), (.165, .62), (0, .62)], m['brass'], at, rot); o2 = lathe([(.155, .60), (.155, .78), (.13, 1.0), (.075, 1.20), (.02, 1.30), (0, 1.31)], m[k], at, rot); lathe([(0, -1.025), (.09, -1.025), (.09, -1.0)], m['copper'], at, rot)
    shell((0, .22, 0), (0, -.62, 0), 'copper'); shell((0, -.24, 0), (0, .62, 0), 'red')
def personaje(m):
    ball(.46, (0, 0, .66), m['steel'], (.84, .93, 1.12)); cyl(.19, .55, (0, .02, .08), m['steel'], .02); lathe([(.20, .02), (.34, -.12), (.62, -.24), (.94, -.36), (1.06, -.50), (1.08, -.72), (.98, -1.02), (.0, -1.06)], m['red']).scale = (1, .55, 1); lathe([(.21, .10), (.27, .02), (.31, -.10)], m['dark']); lathe([(.0, 1.30), (.18, 1.27), (.34, 1.17), (.46, .99), (.51, .78), (.52, .66), (.55, .62), (.55, .57), (.49, .57)], m['dark']).scale = (1, 1.08, 1); box((.70, .10, .17), (0, -.47, .62), m['red'], .05); box((.30, .05, .22), (-.46, -.44, -.62), m['gold'], .02); box((.16, 1.1, .05), (0, 0, 1.0), m['black'], .02).hide_render = True
def ficha(m):
    H = [(1.10 * math.sin(k * math.pi / 3), 1.10 * math.cos(k * math.pi / 3)) for k in range(6)]; r = (UP, 0, .42); d = Vector((math.sin(.42), -math.cos(.42), 0)); prism(H, .26, (0, 0, 0), m['gold'], r, .05); prism([(x * .80, y * .80) for x, y in H], .29, (0, 0, 0), m['dark'], r, .02); prism([(x * .74, y * .74) for x, y in H], .31, (0, 0, 0), m['gold'], r, .02); prism([(-.26, .46), (-.04, .46), (-.14, -.22), (.34, -.22), (.28, -.44), (-.42, -.44)], .12, tuple(d * .19), m['red'], r, .03)
def medalla(m):
    r = (UP, 0, .25); d = Vector((math.sin(.25), -math.cos(.25), 0)); box((.42, .05, 1.1), (-.26, .06, .72), m['red'], .01, (0, .30, .25)); box((.42, .05, 1.1), (.30, .04, .72), m['white'], .01, (0, -.30, .25)); cyl(.72, .16, (0, 0, -.38), m['gold'], .05, r); tor(.60, .04, tuple(d * .09 + Vector((0, 0, -.38))), m['gold'], r); prism([(.40 * math.cos(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .42), .40 * math.sin(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .42)) for i in range(10)], .10, tuple(d * .10 + Vector((0, 0, -.38))), m['steel'], r, .02)
def reloj(m):
    r = (UP, 0, .32); d = Vector((math.sin(.32), -math.cos(.32), 0)); cyl(.95, .30, (0, 0, -.15), m['steel'], .07, r); cyl(.80, .33, (0, 0, -.15), m['black'], .01, r); X = lambda x, z: tuple(Vector((x * math.cos(.32), x * math.sin(.32), z - .15)) + d * .175); [box((.05, .03, .15 if i % 3 else .24), X(.66 * math.sin(i * math.pi / 6), .66 * math.cos(i * math.pi / 6)), m['white'], .004, (0, i * math.pi / 6, .32)) for i in range(12)]; box((.06, .03, .62), X(.18, .25), m['red'], .01, (0, .62, .32)); cyl(.08, .08, X(0, 0), m['gold'], .02, r); cyl(.16, .28, (0, 0, .92), m['gold'], .03); cyl(.09, .2, X(.72, .72), m['steel'], .02, (0, .78, .32))
ALL = dict(tienda=tienda, misiones=misiones, carrera=carrera, entrenar=entrenar, ajustes=ajustes, almacen=almacen, armas=armas, personaje=personaje, ficha=ficha, medalla=medalla, reloj=reloj)
for n in sys.argv[1:] or ALL: reset(); ALL[n](M()); bpy.context.scene.render.filepath = f'/tmp/ic/{n}.png'; O.render.render(write_still=True); print(n, flush=True)
