"""The seven arms in detail: modelled part by part with rounded edges, unwrapped, and baked in Cycles (colour with worn edges and dirt in the corners, roughness and metal, small relief). Shapes of our own, each after a kind of arm.
python3 royale/tools/forja.py [name ...]  -> tools/forja/<name>.npz + textures; then  python3 royale/tools/forja.py junta  puts them together in assets.   Needs Blender as a module (bpy).
Axes as in arms.py: z to the muzzle, y up, origin in the middle of the grip; +x is her left."""
import bpy, bmesh, math, os, sys, numpy as np, cv2, struct
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/../assets'; C = os.environ.get('FORJA', '/tmp/fj'); pi = math.pi; S = math.sin; K = math.cos
# ---------------------------------------------------------------- materials: colour (linear), roughness, metal, worn colour, how easily it wears, relief
MAT = dict(steel=((.030, .031, .036), .36, .85, (.42, .41, .40), .9, 'fine'), park=((.016, .0165, .019), .50, .70, (.30, .295, .29), 1., 'fine'), bright=((.46, .455, .45), .26, 1., (.62, .61, .60), .4, 'brush'), polymer=((.020, .021, .024), .58, 0, (.060, .062, .066), .55, 'grain'), grip=((.017, .018, .020), .70, 0, (.05, .052, .055), .5, 'checker'),
           tan=((.330, .240, .140), .60, 0, (.46, .37, .25), .5, 'grain'), olive=((.082, .098, .045), .60, 0, (.17, .185, .11), .5, 'grain'), wood=((.165, .046, .012), .34, 0, (.30, .13, .05), .7, 'wood'), gripwood=((.150, .042, .011), .36, 0, (.30, .13, .05), .7, 'woody'), rubber=((.013, .013, .014), .85, 0, (.03, .03, .03), .3, 'grain'), glass=((.010, .016, .030), .05, .25, (.01, .016, .03), 0, None), hole=((.004, .004, .005), .9, 0, (.004, .004, .005), 0, None),
           brass=((.56, .36, .11), .28, 1., (.75, .55, .25), .5, None), copper=((.50, .20, .09), .30, 1., (.6, .3, .15), .3, None), red=((.42, .022, .015), .40, 0, (.55, .10, .07), .4, None), orange=((.75, .17, .010), .5, 0, (.8, .3, .08), .5, None), cyan=((.02, .55, .70), .4, 0, (.02, .55, .70), 0, None), canvas=((.105, .110, .055), .88, 0, (.18, .18, .11), .4, 'cloth'), white=((.7, .7, .7), .5, 0, (.7, .7, .7), 0, None))
class Arm:
    def __init__(s, name): bpy.ops.wm.read_factory_settings(use_empty=True); s.name = name; s.parts = []; s.mats = {}
    def mat(s, n):
        if n not in s.mats: m = bpy.data.materials.new(n); s.mats[n] = m
        return s.mats[n]
    def put(s, me, mat, bevel=0, seg=2, mag=False, angle=32):
        ob = bpy.data.objects.new('p%d' % len(s.parts), me); bpy.context.scene.collection.objects.link(ob); me.materials.append(s.mat(mat)); ob['mag'] = mag; ob['bev'] = (bevel, seg, angle); s.parts.append(ob); return ob
    def mesh(s, v, f):
        me = bpy.data.meshes.new('m'); me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(q) for q in f]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me
    # ---- shapes
    def side(s, mat, prof, x0, x1, bevel=.0015, seg=2, r=0, **k):
        """seen from the side: (z, y[, corner radius]) pushed from x0 to x1"""
        p = rounded(prof, r); n = len(p); v = [(x0, y, z) for z, y in p] + [(x1, y, z) for z, y in p]; f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; return s.put(s.mesh(v, f), mat, bevel, seg, **k)
    def bar(s, mat, prof, z0, z1, bevel=.0015, seg=2, r=0, **k):
        """seen from the front: (x, y[, radius]) pushed from z0 to z1"""
        p = rounded(prof, r); n = len(p); v = [(x, y, z0) for x, y in p] + [(x, y, z1) for x, y in p]; f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; return s.put(s.mesh(v, f), mat, bevel, seg, **k)
    def box(s, mat, x0, x1, y0, y1, z0, z1, bevel=.0012, seg=2, **k): return s.side(mat, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)], x0, x1, bevel, seg, **k)
    def lathe(s, mat, prof, c=(0, 0), n=24, axis='z', sx=1., sy=1., **k):
        """(along, radius) turned round an axis through c; ends closed"""
        v, f = [], []; m = len(prof)
        for a, r in prof:
            for i in range(n): t = 2 * pi * i / n; p, q = r * K(t) * sx, r * S(t) * sy; v.append(dict(z=(c[0] + p, c[1] + q, a), x=(a, c[0] + q, c[1] + p), y=(c[0] + p, a, c[1] + q))[axis])
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]; f += [tuple(range(n)), tuple(range((m - 1) * n, m * n))]; ob = s.put(s.mesh(v, f), mat, 0, **k); return ob
    def loft(s, mat, rings, cap=True, **k):
        """rings of points, one after another"""
        n = len(rings[0]); v = [p for r in rings for p in r]; m = len(rings); f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]; f += [tuple(range(n)), tuple(range((m - 1) * n, m * n))] if cap else []; return s.put(s.mesh(v, f), mat, 0, **k)
    def sweep(s, mat, path, prof, up=(1, 0, 0), bevel=0, **k):
        """a section (a across `up`, b along the inside) carried along a path of (x, y, z)"""
        P = [Vector(p) for p in path]; U = Vector(up); R = []
        for i, p in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); b = t.cross(U).normalized(); R.append([p + U * a + b * c for a, c in prof])
        ob = s.loft(mat, R, **k); ob['bev'] = (bevel, 2, 32); return ob
    def cut(s, ob, *tools):
        for t in tools: s.parts.remove(t); m = ob.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = t; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(t)
        return ob
    def hollow(s, ob, r, z0, z1, c=(0, 0), n=20): return s.cut(ob, s.lathe('hole', [(z0, r), (z1, r)], c, n))
    # ---- small parts
    def screw(s, x, y, z, r=.0035, mat='steel', side=1, h=.0012):
        q = s.lathe(mat, [(x, r), (x + side * h * .6, r), (x + side * h, r * .8)], (y, z), 12, 'x'); s.box('hole', min(x + side * h * .7, x + side * h * 1.08), max(x + side * h * .7, x + side * h * 1.08), y - r * .62, y + r * .62, z - r * .16, z + r * .16, 0); return q
    def pin(s, w, y, z, r=.0028, mat='steel'): s.lathe(mat, [(-w - .0008, r * .8), (-w - .0004, r), (w + .0004, r), (w + .0008, r * .8)], (y, z), 12, 'x')
    def rail(s, y, z0, z1, mat='park', w=.0105):
        s.bar(mat, [(-w * .78, y - .003), (w * .78, y - .003), (w * .78, y + .0032), (-w * .78, y + .0032)], z0, z1, .0004, 1); z = z0 + .001
        while z + .0052 < z1: s.bar(mat, [(-w * .76, y + .0028), (w * .76, y + .0028), (w, y + .0050), (w, y + .0062), (w * .80, y + .0086), (-w * .80, y + .0086), (-w, y + .0062), (-w, y + .0050)], z, z + .0052, .0004, 1); z += .0100
    def handle(s, mat='grip', tilt=.20, top=.030, low=-.088, w=.0150, d=.0225, cap='polymer', back=0.):
        """for a hand: narrow where the web sits, a swell for the palm, waves for the fingers"""
        R = []; N = 15
        for i in range(N + 1):
            t = i / N; y = top + (low - top) * t; zc = back - (top - y) * tilt + .003; ww = w * (1 + .10 * S(pi * min(1, t * 1.15)) - .06 * (1 - t)); dd = d * (1.02 - .10 * S(pi * t) + .04 * t); ring = []
            for j in range(20): a = 2 * pi * j / 20; cx, cz = K(a), S(a); e = .72; px = math.copysign(abs(cx) ** e, cx) * ww; pz = math.copysign(abs(cz) ** e, cz) * dd; pz += (cz > 0) * cz * .0016 * S(t * 3 * 2 * pi - .6); ring.append((px, y - pz * tilt * .35, zc + pz))
            R.append(ring)
        s.loft(mat, R); y0 = low; z0 = back - (top - low) * tilt + .003; s.loft(cap, [[(p[0] * k, y0 - .0005 - h - (p[2] - z0) * tilt * .35, z0 + (p[2] - z0) * k) for p in R[-1]] for k, h in ((1.02, -.003), (1.05, .0005), (1.05, .004), (.96, .0062))])
    def guard(s, mat='polymer', z1=.080, y0=.030, y1=-.030, t=.0026, w=.0052, square=0.):
        q = curve([(0, y0 - .004, .026), (0, y0 - .034, .0295), (0, y1 + .002, .040), (0, y1 - .001, .056), (0, y1 + .003 - square * .004, z1 - .006), (0, y1 + .018, z1 + square * .002), (0, y0 + .001, z1 + .002)], 4); s.sweep(mat, q, [(-w, -t / 2), (w, -t / 2), (w, t / 2), (-w, t / 2)], bevel=.0008)
    def trigger(s, y=.028, z=.050, mat='bright'): s.sweep(mat, curve([(0, y, z), (0, y - .012, z + .0015), (0, y - .024, z + .0055), (0, y - .034, z + .0125)], 4), [(-.0035, -.0025), (.0035, -.0025), (.0035, .0018), (-.0035, .0018)], bevel=.0008)
    def lever(s, x, y, z, L=.022, a=0., mat='steel', side=1): c, d = K(a), S(a); q = [(0, -.0042), (L, -.0026), (L + .003, 0), (L, .0026), (0, .0042), (-.0042, 0)]; s.side(mat, [(z + u * c - v * d, y + u * d + v * c) for u, v in q], min(x, x + side * .0036), max(x, x + side * .0036), .0008); s.screw(x + side * .0034, y, z, .0030, mat, side)
    def dot(s, y, z):      # red dot sight: a short tube on a clamp
        s.bar('park', [(-.0135, y - .001), (.0135, y - .001), (.0145, y + .006), (.0095, y + .014), (-.0095, y + .014), (-.0145, y + .006)], z - .020, z + .020, .0012); b = s.lathe('park', [(z - .034, .0148), (z - .032, .0168), (z - .024, .0168), (z - .021, .0158), (z + .018, .0158), (z + .022, .0172), (z + .036, .0172), (z + .038, .0158)], (0, y + .029), 26); s.hollow(b, .0136, z - .05, z + .05, (0, y + .029), 24); [s.lathe('glass', [(q, .0137), (q + .0012, .0137)], (0, y + .029), 24) for q in (z - .027, z + .029)]
        s.lathe('park', [(y + .042, .0062), (y + .049, .0062), (y + .050, .0052)], (0, z - .004), 16, 'y'); s.lathe('park', [(-.022, .0052), (-.0215, .0062), (-.014, .0062)], (y + .029, z - .004), 16, 'x'); s.screw(.0145, y + .005, z - .010, .0036); s.screw(.0145, y + .005, z + .010, .0036)
    def scope(s, y, z0, z1, r0, r1, rt, mid, rings=(), mat='park'):
        L = z1 - z0; b = s.lathe(mat, [(z0, r0 * .93), (z0 + .003, r0), (z0 + L * .10, r0), (z0 + L * .12, r0 * .95), (z0 + L * .13, r0 * .95), (z0 + L * .15, r0), (z0 + L * .20, r0 * .98), (z0 + L * .28, rt), (mid - .021, rt), (mid - .019, rt * 1.18), (mid + .019, rt * 1.18), (mid + .021, rt), (z0 + L * .70, rt), (z0 + L * .82, r1 * .97), (z0 + L * .84, r1), (z1 - .004, r1), (z1 - .002, r1 * .97), (z1, r1 * .93)], (0, y), 30)
        s.hollow(b, r1 * .86, z1 - .010, z1 + .01, (0, y), 28); s.hollow(b, r0 * .84, z0 - .01, z0 + .007, (0, y), 28); s.lathe('glass', [(z1 - .010, r1 * .87), (z1 - .008, r1 * .84), (z1 - .0072, r1 * .5)], (0, y), 28); s.lathe('glass', [(z0 + .0072, r0 * .5), (z0 + .008, r0 * .82), (z0 + .010, r0 * .85)], (0, y), 28)
        s.knob((0, mid), y + rt, 'y', 1, rt * .78); s.knob((y, mid), -rt, 'x', -1, rt * .74); s.knob((y, mid), rt, 'x', 1, rt * .74)
        for i in range(14): a = 2 * pi * i / 14; s.lathe(mat, [(z0 + L * .155, .0011), (z0 + L * .195, .0011)], (r0 * K(a), y + r0 * S(a)), 5)
        for q in rings:
            s.lathe(mat, [(q - .007, rt * 1.02), (q - .0065, rt + .0036), (q + .0065, rt + .0036), (q + .007, rt * 1.02)], (0, y), 26); [s.box(mat, x - .0042, x + .0042, y - .004, y + .004, q - .006, q + .006, .0008) for x in (-rt - .0050, rt + .0050)]; [s.lathe('steel', [(y + .0035, .0026), (y + .0058, .0026)], (x, q), 8, 'y') for x in (-rt - .0052, rt + .0052)]
    def knob(s, c, a, axis, d, r):
        s.lathe('park', sorted([(a - d * .002, r), (a + d * .010, r), (a + d * .0115, r * .88)]), c, 18, axis)
        for i in range(12): t = 2 * pi * i / 12; p = (c[0] + r * K(t), c[1] + r * S(t)); s.lathe('park', sorted([(a + d * .001, .0010), (a + d * .010, .0010)]), p, 5, axis)
    def ribs(s, mat, z0, z1, n, y0, y1, x, w=.0016, t=.0012, slant=0):      # raised bars on both sides
        for i in range(n):
            z = z0 + (z1 - z0) * i / max(1, n - 1)
            for sx in (-1, 1): s.side(mat, [(z, y0), (z + w, y0), (z + w + slant, y1), (z + slant, y1)], min(sx * x, sx * (x + t)), max(sx * x, sx * (x + t)), .0004, 1)
def rounded(prof, r=0, n=4):
    out = []; m = len(prof)
    for i in range(m):
        p = prof[i]; q = p[2] if len(p) > 2 else r
        if q <= 0: out.append((p[0], p[1])); continue
        a, b, c = (np.array(prof[(i + k) % m][:2], float) for k in (-1, 0, 1)); u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; ang = math.acos(np.clip(u @ v, -1, 1)); d = min(q / math.tan(ang / 2), lu * .48, lv * .48); p0, p1 = b + u * d, b + v * d
        out += [tuple((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1) for t in np.linspace(0, 1, n + 1)]
    return out
def curve(pts, n=5):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); return [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for a, b, c, d in zip(p, p[1:], p[2:], p[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [tuple(p[-2])]
def oval(z, y, hx, hy, e=.8, n=24, cut=0.):      # a rounded section across the arm
    out = []
    for j in range(n): a = 2 * pi * j / n; cx, cy = K(a), S(a); out.append((math.copysign(abs(cx) ** e, cx) * hx, y + math.copysign(abs(cy) ** e, cy) * hy, z))
    return out
exec(open(H + '/forja_armas.py').read())
# ---------------------------------------------------------------- putting together, unwrapping, baking
def finish(A):
    for ob in A.parts:
        b, seg, ang = ob['bev']; bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        if b > 0: m = ob.modifiers.new('b', 'BEVEL'); m.width = b; m.segments = int(seg); m.limit_method = 'ANGLE'; m.angle_limit = math.radians(ang); m.use_clamp_overlap = True; m.profile = .5; bpy.ops.object.modifier_apply(modifier='b')
        me = ob.data; at = me.attributes.new('mag', 'INT', 'FACE'); at.data.foreach_set('value', [int(bool(ob['mag']))] * len(me.polygons)); ob.select_set(False)
    for ob in A.parts: ob.select_set(True)
    bpy.context.view_layer.objects.active = A.parts[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); m = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 60; bpy.ops.object.modifier_apply(modifier='w')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0025, area_weight=.2, correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT'); return ob
def nodes(A, size):
    img = {k: bpy.data.images.new(k, size, size, float_buffer=(k == 'n')) for k in ('c', 'orm', 'n')}
    for k in ('orm', 'n'): img[k].colorspace_settings.name = 'Non-Color'
    for n, m in A.mats.items():
        base, rough, metal, worn, ease, relief = MAT[n]; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k, **q: (lambda x: ([setattr(x, a, b) for a, b in q.items()], x)[1])(t.nodes.new(k)); L = t.links.new; val = lambda v: (lambda x: (setattr(x.outputs[0], 'default_value', v), x.outputs[0])[1])(N('ShaderNodeValue')); rgb = lambda c: (lambda x: (setattr(x.outputs[0], 'default_value', (*c, 1)), x.outputs[0])[1])(N('ShaderNodeRGB'))
        def ma(op, a, b=None, c=None, clamp=False):
            x = N('ShaderNodeMath', operation=op, use_clamp=clamp)
            for i, q in enumerate((a, b, c)):
                if q is None: continue
                if isinstance(q, (int, float)): x.inputs[i].default_value = q
                else: L(q, x.inputs[i])
            return x.outputs[0]
        def mix(f, a, b): x = N('ShaderNodeMix', data_type='RGBA'); [L(q, x.inputs[i]) if not isinstance(q, (int, float)) else setattr(x.inputs[i], 'default_value', q) for i, q in ((0, f), (6, a), (7, b))]; return x.outputs[2]
        co = N('ShaderNodeTexCoord').outputs['Object']
        def noise(scale, det=4., rough_=.55, st=(1, 1, 1)): mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; L(co, mp.inputs[0]); x = N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = det; x.inputs['Roughness'].default_value = rough_; L(mp.outputs[0], x.inputs['Vector']); return x.outputs[0]
        ao = N('ShaderNodeAmbientOcclusion', samples=16); ao.inputs['Distance'].default_value = .018; inn = N('ShaderNodeAmbientOcclusion', samples=16, inside=True, only_local=True); inn.inputs['Distance'].default_value = .0030; edge = ma('SUBTRACT', 1., inn.outputs['AO']); big, mid_, tiny = noise(28), noise(150, 6), noise(900, 3)
        wear = ma('MULTIPLY', ma('SMOOTHSTEP' if False else 'MULTIPLY', ma('SUBTRACT', ma('ADD', ma('MULTIPLY', edge, 1.55), ma('MULTIPLY', ma('SUBTRACT', mid_, .5), 1.5)), .62), 3.2, clamp=True), ease, clamp=True); scr = ma('MULTIPLY', ma('SUBTRACT', noise(60, 8, .7, (6, 1, .35)), .66), 7., clamp=True); wear = ma('MAXIMUM', wear, ma('MULTIPLY', scr, .38 * ease))
        vary = ma('ADD', .80, ma('MULTIPLY', big, .40)); col = rgb(base); h = None; r = ma('ADD', rough, ma('MULTIPLY', ma('SUBTRACT', big, .5), .22))
        if relief in ('wood', 'woody'): long_ = relief == 'wood'; g = noise(34, 7, .62, (5., 5., .55) if long_ else (5., .55, 5.)); rings = N('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X'); rings.inputs['Scale'].default_value = 26; rings.inputs['Distortion'].default_value = 7.; rings.inputs['Detail'].default_value = 3.; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, .16) if long_ else (1.6, .16, 1.6); L(co, mp.inputs[0]); L(mp.outputs[0], rings.inputs['Vector']); grain = ma('ADD', ma('MULTIPLY', g, .75), ma('MULTIPLY', rings.outputs[1], .35)); col = mix(ma('MULTIPLY', ma('SUBTRACT', grain, .30), 1.7, clamp=True), rgb((base[0] * .22, base[1] * .16, base[2] * .14)), rgb((base[0] * 1.35, base[1] * 1.45, base[2] * 1.5))); h = ma('MULTIPLY', grain, .00016); r = ma('ADD', r, ma('MULTIPLY', grain, -.10))
        if relief == 'grain': h = ma('MULTIPLY', noise(1500, 2), .00012)
        if relief == 'fine': h = ma('MULTIPLY', tiny, .000035)
        if relief == 'brush': h = ma('MULTIPLY', noise(500, 3, .6, (1, 1, .05)), .00003)
        if relief in ('checker', 'cloth'):
            sp = N('ShaderNodeSeparateXYZ'); L(co, sp.inputs[0]); w = 2 * pi / (.0036 if relief == 'checker' else .0022); u, v = (ma('ADD', sp.outputs[1], sp.outputs[2]), ma('SUBTRACT', sp.outputs[1], sp.outputs[2])) if relief == 'checker' else (sp.outputs[1], ma('ADD', sp.outputs[2], sp.outputs[0])); q = ma('MULTIPLY', ma('ABSOLUTE', ma('SINE', ma('MULTIPLY', u, w / 2))), ma('ABSOLUTE', ma('SINE', ma('MULTIPLY', v, w / 2)))); h = ma('MULTIPLY', ma('POWER', q, .6), .00042 if relief == 'checker' else .00025); col = mix(q, rgb(tuple(c * .55 for c in base)), rgb(tuple(c * 1.25 for c in base)))
        dirt = ma('POWER', ao.outputs['AO'], 1.35); body = N('ShaderNodeVectorMath', operation='SCALE'); L(col, body.inputs[0]); L(ma('MULTIPLY', vary, ma('ADD', .16, ma('MULTIPLY', dirt, .84))), body.inputs[3]); final = mix(wear, body.outputs[0], rgb(worn)) if ease > 0 else body.outputs[0]
        worn_metal = 1. if metal > .5 else metal; orm = N('ShaderNodeCombineXYZ'); L(ao.outputs['AO'], orm.inputs[0]); wr = .30 if metal > .5 else rough * .9
        L(ma('ADD', ma('MULTIPLY', r, ma('SUBTRACT', 1., wear)), ma('ADD', ma('MULTIPLY', wear, wr), ma('MULTIPLY', ma('SUBTRACT', 1., dirt), .18)), clamp=True), orm.inputs[1]); L(ma('ADD', ma('MULTIPLY', metal, ma('SUBTRACT', 1., wear)), ma('MULTIPLY', wear, worn_metal)), orm.inputs[2])
        bv = N('ShaderNodeBevel', samples=6); bv.inputs['Radius'].default_value = .0007; nrm = bv.outputs[0]
        if h is not None: b = N('ShaderNodeBump'); b.inputs['Distance'].default_value = 1.; b.inputs['Strength'].default_value = 1.; L(h, b.inputs['Height']); L(nrm, b.inputs['Normal']); nrm = b.outputs[0]
        em = N('ShaderNodeEmission'); df = N('ShaderNodeBsdfDiffuse'); L(nrm, df.inputs['Normal']); out = N('ShaderNodeOutputMaterial'); im = N('ShaderNodeTexImage'); t.nodes.active = im; m['k'] = 1; A.__dict__.setdefault('w', []).append((t, em, df, out, im, final, orm.outputs[0]))
    return img
def bake(A, ob, size=1024):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.render.bake.use_selected_to_active = False; sc.view_settings.view_transform = 'Standard'; img = nodes(A, size); out = {}
    for k in ('c', 'orm', 'n'):
        for t, em, df, o, im, f, r in A.w: im.image = img[k]; t.links.new((em if k != 'n' else df).outputs[0], o.inputs[0]); t.links.new(f if k == 'c' else r, em.inputs[0]) if k != 'n' else None
        if k == 'n': sc.cycles.samples = 16; bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
        else: bpy.ops.object.bake(type='EMIT')
        a = np.empty(size * size * 4, 'f4'); img[k].pixels.foreach_get(a); out[k] = a.reshape(size, size, 4)[::-1, :, :3].copy()
    return out
def light(q, want):      # a version for afar and for the ground: the same skin on fewer triangles, small parts gone
    import ctypes as ct; from meshoptimizer._loader import lib; f = lib.meshopt_simplifyWithAttributes; V, Z, F = ct.c_void_p, ct.c_size_t, ct.c_float; f.argtypes = [V, V, Z, V, Z, Z, V, Z, V, Z, V, Z, F, ct.c_uint, V]; f.restype = Z; q = np.ascontiguousarray(np.round(q, 6).astype('f4')); u, ix = np.unique(q, axis=0, return_inverse=True); ix = ix.reshape(-1).astype('u4'); u = np.ascontiguousarray(u); at = np.ascontiguousarray(np.concatenate([u[:, 3:6], u[:, 6:]], 1)); err = .004
    while True:
        out = np.zeros(len(ix), 'u4'); w = np.array([.03, .03, .03, .3, .3], 'f4'); n = f(out.ctypes.data, ix.ctypes.data, len(ix), u.ctypes.data, len(u), 32, at.ctypes.data, 20, w.ctypes.data, 5, None, int(want) * 3, err, 8, None)      # 8: small separate parts may vanish
        if n // 3 <= want * 1.15 or err > .06: return u[out[:n]]
        err *= 1.5
def join_all():      # all of them into assets: armas3d.bin (whole, without magazine, magazine; near and far) and one skin of 3072 x 1536 in the GPU's own format
    import etcpak; names = list(ARMS); cell = 768; A = {k: np.zeros((2 * cell, 4 * cell, 3), 'f4') for k in ('c', 'orm', 'n')}; A['n'][:] = (.5, .5, 1); M = {}
    for i, n in enumerate(names):
        d = dict(np.load(f'{C}/{n}.npz')); x, y = i % 4, i // 4; k = len(d['q']) // 3; body, mag = (d['q'][d['mag'] == g] for g in (0, 1)); a, b = light(body, 2300), light(mag, 300) if len(mag) else mag; d['q_lo'] = np.concatenate([a, b]); d['mag_lo'] = np.repeat([0, 1], [len(a), len(b)]); print(n, k, len(d['q_lo']) // 3)
        for k in A: t = d[k].astype('f4'); A[k][y * cell:(y + 1) * cell, x * cell:(x + 1) * cell] = cv2.resize(t, (cell, cell), interpolation=cv2.INTER_AREA)
        for lod in ('', '_lo'):
            q = d['q' + lod].copy(); mg = d['mag' + lod]
            if n != 'chispa': z = q[:, 2] < -.12; q[z, 2] = -.12 + (q[z, 2] + .12) * .74      # stocks for her arms
            q[:, 6] = (np.clip(q[:, 6], 0, 1) + x) / 4; q[:, 7] = (np.clip(q[:, 7], 0, 1) + y) / 2; M[n, lod] = [q, q[mg == 0], q[mg == 1]]
    def ktx(name, a, kind):
        L = []; h, w = a.shape[:2]
        while True:
            c = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055) if kind == 'c' else (lambda v: v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-4) * .5 + .5)(a * 2 - 1) if kind == 'n' else a
            px = np.dstack([c, np.ones(c.shape[:2])]); P, Q = px.shape[:2]; raw = np.ascontiguousarray((np.clip(np.pad(px, ((0, -P % 4), (0, -Q % 4), (0, 0)), mode='edge'), 0, 1) * 255 + .5).astype('u1')); L.append(etcpak.compress_etc2_rgb(raw.tobytes(), raw.shape[1], raw.shape[0]))
            if max(P, Q) == 1: break
            k = (max(1, Q // 2), max(1, P // 2)); a = cv2.resize(a.astype('f4'), k, interpolation=cv2.INTER_AREA).reshape(k[1], k[0], 3)
        with open(f'{O}/textures/{name}.ktx', 'wb') as f:
            f.write(b'\xabKTX 11\xbb\r\n\x1a\n' + struct.pack('<13I', 0x04030201, 0, 1, 0, 0x9274, 0x1907, w, h, 0, 0, 1, len(L), 0)); [f.write(struct.pack('<I', len(b)) + b + b'\0' * (-len(b) % 4)) for b in L]
    [ktx('forja' + s, A[k], k) for k, s in (('c', ''), ('orm', '_orm'), ('n', '_n'))]; tot = {}
    with open(O + '/models/armas3d.bin', 'wb') as f:
        f.write(b'ARM1' + struct.pack('<I', len(names) * 6))
        for lod in ('', '_lo'):
            for part in range(3):
                for n in names:
                    q = M[n, lod][part]; u, ix = np.unique(np.round(q, 6), axis=0, return_inverse=True) if len(q) else (np.zeros((3, 8), 'f4'), np.zeros(3, int)); ix = ix.reshape(-1); f.write(struct.pack('<II', len(u), len(ix))); f.write(u.astype('<f4').tobytes()); f.write(ix.astype('<u4').tobytes()); tot[n, lod, part] = len(ix) // 3
    print({k: v for k, v in tot.items() if k[2] == 0}, os.path.getsize(O + '/models/armas3d.bin') // 1024, 'KB'); np.savez_compressed(C + '/skin.npz', **{k: v.astype('f2') for k, v in A.items()})
def take(ob):
    me = ob.data; n = len(me.loops); g = lambda k, d, t='f4', w=1: (lambda a: (d.foreach_get(k, a), a.reshape(-1, w) if w > 1 else a)[1])(np.empty(len(d) * w, t)); co = g('co', me.vertices, w=3); vi = g('vertex_index', me.loops, 'i4'); uv = g('uv', me.uv_layers[0].data, w=2); no = np.empty(n * 3, 'f4'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); mg = g('value', me.attributes['mag'].data, 'i4'); q = np.concatenate([co[vi], no, uv * [1, -1] + [0, 1]], 1).astype('f4'); mg = np.repeat(mg, 3); return q, mg
if __name__ == '__main__':
    os.makedirs(C, exist_ok=True); names = [a for a in sys.argv[1:] if a != 'junta']
    for n in names or ([] if 'junta' in sys.argv else list(ARMS)):
        A = Arm(n); ARMS[n](A); ob = finish(A); q, mg = take(ob); t = bake(A, ob, int(os.environ.get('SIZE', 1024))); np.savez(f'{C}/{n}.npz', q=q, mag=mg, **{k: v.astype('f2') for k, v in t.items()}); print(n, len(q) // 3, 'triangles', q[:, :3].min(0).round(3), q[:, :3].max(0).round(3), flush=True)
    if 'junta' in sys.argv: join_all()
