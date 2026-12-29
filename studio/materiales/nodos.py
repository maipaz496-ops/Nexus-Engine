"""Small language to write node materials of Blender as sums, and to turn one into a tileable picture.

Everything repeats by construction: noise is taken in four dimensions along two circles (going once round a circle is
going once across the tile), and cells (bricks, stones, threads) are numbered modulo how many fit in the tile.
u goes right, v goes up, 0..1 over the tile. Heights are metres.
"""
import math, os, tempfile
import bpy
import numpy as np

T = None          # the node tree that is being written
_x = [0]


def _new(kind, **props):
    n = T.nodes.new(kind)
    for k, v in props.items(): setattr(n, k, v)
    return n


def _in(n, i, v):
    if isinstance(v, V): T.links.new(v.s, n.inputs[i])
    elif v is not None: n.inputs[i].default_value = v


class V:
    """a number (or a colour / vector) that a node gives"""
    def __init__(self, s): self.s = s
    def __add__(a, b): return m('ADD', a, b)
    def __sub__(a, b): return m('SUBTRACT', a, b)
    def __mul__(a, b): return m('MULTIPLY', a, b)
    def __truediv__(a, b): return m('DIVIDE', a, b)
    def __radd__(a, b): return m('ADD', b, a)
    def __rsub__(a, b): return m('SUBTRACT', b, a)
    def __rmul__(a, b): return m('MULTIPLY', b, a)
    def __rtruediv__(a, b): return m('DIVIDE', b, a)
    def __pow__(a, b): return m('POWER', m('MAXIMUM', a, 0.0), b)
    def __neg__(a): return m('MULTIPLY', a, -1.0)


def m(op, a, b=None, c=None):
    n = _new('ShaderNodeMath', operation=op); _in(n, 0, a); _in(n, 1, b); _in(n, 2, c); return V(n.outputs[0])
def vm(op, a, b=None, scale=None):
    n = _new('ShaderNodeVectorMath', operation=op); _in(n, 0, a); _in(n, 1, b)
    if scale is not None: _in(n, 3, scale)
    return V(n.outputs['Value' if op in ('LENGTH', 'DISTANCE', 'DOT_PRODUCT') else 'Vector'])
def xyz(x, y, z=0.0):
    n = _new('ShaderNodeCombineXYZ'); _in(n, 0, x); _in(n, 1, y); _in(n, 2, z); return V(n.outputs[0])
def parts(v):
    n = _new('ShaderNodeSeparateXYZ'); _in(n, 0, v); return V(n.outputs[0]), V(n.outputs[1]), V(n.outputs[2])
def floor(a): return m('FLOOR', a)
def frac(a): return m('FRACT', a)
def mod(a, b): return m('FLOORED_MODULO', a, b)
def sin(a): return m('SINE', a)
def cos(a): return m('COSINE', a)
def ab(a): return m('ABSOLUTE', a)
def low(a, b): return m('MINIMUM', a, b)
def high(a, b): return m('MAXIMUM', a, b)
def sqrt(a): return m('SQRT', high(a, 0.0))
def less(a, b): return m('LESS_THAN', a, b)
def clamp(a, lo=0.0, hi=1.0): return low(high(a, lo), hi)
def lerp(a, b, t): return a + (b - a) * t if isinstance(a, V) or isinstance(b, V) else t * (b - a) + a
def step(a, b, x):
    """0 under a, 1 over b, soft between (a may be over b)"""
    n = _new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True); _in(n, 0, x); _in(n, 1, a); _in(n, 2, b); return V(n.outputs[0])


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1.0,)
def rgb(h):
    n = _new('ShaderNodeRGB'); n.outputs[0].default_value = lin(h); return V(n.outputs[0])
def ramp(t, stops, mode='LINEAR'):
    n = _new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = mode
    while len(r.elements) < len(stops): r.elements.new(.5)
    for e, (p, c) in zip(r.elements, stops): e.position = p
    for e, (p, c) in zip(r.elements, stops): e.color = lin(c)
    _in(n, 0, t); return V(n.outputs[0])
def mix(a, b, t, how='MIX'):
    n = _new('ShaderNodeMix', data_type='RGBA', blend_type=how, clamp_factor=True)
    ins = [s for s in n.inputs if s.enabled]
    for s, v in zip(ins, (t, a, b)):
        if isinstance(v, str): v = lin(v)
        if isinstance(v, V): T.links.new(v.s, s)
        else: s.default_value = v
    return V([o for o in n.outputs if o.enabled][0])
def shade(c, k): return mix(c, xyz(k, k, k) if isinstance(k, V) else (k, k, k, 1), 1.0, 'MULTIPLY')
def hue(c, h=.5, s=1.0, v=1.0):
    n = _new('ShaderNodeHueSaturation'); _in(n, 0, h); _in(n, 1, s); _in(n, 2, v); _in(n, 3, 1.0); _in(n, 4, c); return V(n.outputs[0])


class Tile:
    """the tile: where we are on it, its noises and its cells"""
    def __init__(self, metres):
        self.metres = metres; c = _new('ShaderNodeTexCoord'); self.u, self.v, _ = parts(V(c.outputs['UV'])); self._n = 0

    def noise(self, fu, fv=None, det=6.0, rough=.5, seed=None, at=None, kind='FBM', plus=None, dist=0.0, lac=2.0):
        """0..1 (middle .5). fu, fv: how many bumps across the tile; at: (u, v) moved by something that repeats; plus: a number of its own for every cell"""
        self._n += 1; seed = self._n * 7.31 if seed is None else seed * 13.7 + 3.1; fv = fv or fu; u, v = at or (self.u, self.v); a, b = u * (2 * math.pi), v * (2 * math.pi); ru, rv = fu / (2 * math.pi), fv / (2 * math.pi)
        px, py, pz, pw = cos(a) * ru + seed, sin(a) * ru + seed * 1.7, cos(b) * rv - seed, sin(b) * rv + seed * .6
        if plus is not None: px, pz = px + plus * 97.0, pz + plus * 53.0
        n = _new('ShaderNodeTexNoise', noise_dimensions='4D', noise_type=kind); 
        if hasattr(n, 'normalize'): n.normalize = True
        _in(n, 'Vector', xyz(px, py, pz)); _in(n, 'W', pw)
        for k, x in (('Scale', 1.0), ('Detail', det), ('Roughness', rough), ('Lacunarity', lac), ('Distortion', dist)): _in(n, k, x)
        return V(n.outputs[0])

    def warp(self, f, amount, det=3.0, at=None, fv=None):
        """(u, v) pushed about by up to amount (of the tile)"""
        u, v = at or (self.u, self.v); return u + (self.noise(f, fv, det, at=at) - .5) * (2 * amount), v + (self.noise(f, fv, det, at=at) - .5) * (2 * amount)

    def dice(self, i, j, seed=0.0):
        """three numbers 0..1 of a cell"""
        n = _new('ShaderNodeTexWhiteNoise', noise_dimensions='4D'); _in(n, 'Vector', xyz(i, j, seed)); _in(n, 'W', seed * 1.37 + .5); return parts(V(n.outputs['Color']))

    def bricks(self, nx, ny, shift=.5, at=None, loose=False):
        """rows of blocks. gives (three dice of the block, metres to its nearest edge, x and y inside it in metres from its middle). loose: every row begins where it likes"""
        u, v = at or (self.u, self.v); y = v * ny; row = floor(y); k = mod(row, ny); off = self.dice(k, 3.0, 41.0)[0] if loose else mod(k, 2.0) * shift
        x = u * nx + off; col = mod(floor(x), nx); w, h = self.metres / nx, self.metres / ny; fx, fy = frac(x) - .5, frac(y) - .5
        dx, dy = (.5 - ab(fx)) * w, (.5 - ab(fy)) * h; return self.dice(col, k, 11.0), low(dx, dy), fx * w, fy * h, dx, dy

    def cells(self, nu, nv=None, seed=0.0, jit=1.0, at=None, long=False):
        """stones: nearest points on a grid that repeats. long: stones as long as their place, not round. gives (d1, d2: to the nearest and to the second, in cells; three dice of the stone; x, y from its middle)"""
        nv = nv or nu; u, v = at or (self.u, self.v); x, y = u * nu, v * nv; i, j = floor(x), floor(y); fx, fy = x - i, y - j; ax = nv / nu if nu < nv else 1.0; ay = nu / nv if nv < nu else 1.0; ax, ay = (1.0, 1.0) if long else (ax, ay)
        d1 = d2 = None; r = px = py = None
        for b in (-1, 0, 1):
            for a in (-1, 0, 1):
                e, f, g = self.dice(mod(i + a, nu), mod(j + b, nv), seed + 5.0); q, w, z = self.dice(mod(i + a, nu), mod(j + b, nv), seed + 9.0)
                dx = (fx - a - .5 - (e - .5) * jit) * ax; dy = (fy - b - .5 - (f - .5) * jit) * ay; d = sqrt(dx * dx + dy * dy); c = xyz(g, q, w)
                if d1 is None: d1, d2, r, p = d, 9.0, c, xyz(dx, dy)
                else:
                    t = less(d, d1); d2 = low(d2, high(d, d1)); d1 = low(d1, d); r = mix(r, c, t); p = mix(p, xyz(dx, dy), t)
        px, py, _ = parts(p); return d1, d2, parts(r), px, py


# ---- from nodes to numbers
def _scene(side):
    s = bpy.context.scene
    for o in list(s.objects): bpy.data.objects.remove(o)
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = 1; c.use_denoising = False; c.pixel_filter_type = 'BOX'; c.use_adaptive_sampling = False; c.max_bounces = 0
    try: c.filter_width = .01
    except Exception: pass
    r = s.render; r.resolution_x = r.resolution_y = side; r.resolution_percentage = 100; r.film_transparent = False; r.threads_mode = 'FIXED'; r.threads = 2; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '32'; r.image_settings.exr_codec = 'NONE'; s.view_settings.view_transform = 'Raw'
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1; o = bpy.data.objects.new('c', cam); o.location = (0, 0, 1); s.collection.objects.link(o); s.camera = o; return s, p


def _render(s, f):
    s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[..., :3]; bpy.data.images.remove(im); os.remove(f); return a      # row 0 is v = 0


def _lay(s, things, metres):
    """the shapes as one mesh over the tile"""
    P, F, C, L, Q = things.arrays(); P = P.copy(); P[:, :2] -= .5; P[:, 2] /= metres; me = bpy.data.meshes.new('things'); n, m = len(P), len(F); me.vertices.add(n); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(m * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(0, m * 3, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(m, 3, np.int32))
    for name, a in (('col', C), ('lo', L)): me.attributes.new(name, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.astype(np.float32).ravel())
    me.attributes.new('rough', 'FLOAT', 'POINT').data.foreach_set('value', Q.astype(np.float32)); me.update(); o = bpy.data.objects.new('things', me); s.collection.objects.link(o); return o


def bake(recipe, metres, side=2048, things=None, skin=None):
    """recipe(tile) -> (colour, height in metres, roughness, metallic, mask); gives them as pictures of numbers, first row v = 0. things: shapes that lie on it (suelos.py), skin: their grain"""
    global T
    s, plane = _scene(side); out = []; laid = _lay(s, things(), metres) if things else None
    if laid:      # nine looks for every point; the ground goes a little over the edge, so that none misses it
        s.cycles.samples = 9; s.cycles.filter_width = 1.0; plane.scale = (1.1, 1.1, 1)
        for q in plane.data.uv_layers.active.data: q.uv = ((q.uv[0] - .5) * 1.1 + .5, (q.uv[1] - .5) * 1.1 + .5)
    for part in range(2):
        def write(o, make):
            global T
            mt = bpy.data.materials.new('m'); mt.use_nodes = True; T = mt.node_tree; T.nodes.clear(); c, h, r, me, mask = make(); e = _new('ShaderNodeEmission'); u = _new('ShaderNodeOutputMaterial'); T.links.new(e.outputs[0], u.inputs[0]); _in(e, 0, c if part == 0 else xyz(h + 1.0, r, 0.0 if laid else xyz_pack(me, mask))); o.data.materials.clear(); o.data.materials.append(mt); return mt
        def on():
            c, h, r = skin(None, V(attr('col').outputs['Vector']), V(attr('lo').outputs['Vector']), V(attr('rough').outputs['Fac'])); z = parts(V(_new('ShaderNodeNewGeometry').outputs['Position']))[2]; return c, h + z * metres, r, 0.0, 0.0
        used = [write(plane, lambda: recipe(Tile(metres)))] + ([write(laid, on)] if laid else []); out.append(_render(s, os.path.join(tempfile.gettempdir(), 'ragon_%d_%d.exr' % (os.getpid(), part)))); [bpy.data.materials.remove(q) for q in used]
    c, q = out; k = np.floor(q[..., 2] / 4.0); return np.maximum(c, 0), q[..., 0] - 1.0, np.clip(q[..., 1], 0, 1), np.clip(k / 255.0, 0, 1), np.clip(q[..., 2] - k * 4.0, 0, 1)


def xyz_pack(me, mask):
    """two numbers in one: metallic in steps of 1/255, and the mask under it"""
    a = floor(clamp(me) * 255.0 + .5) * 4.0 if isinstance(me, V) else float(math.floor(me * 255 + .5) * 4); b = clamp(mask) if isinstance(mask, V) else float(mask); r = a + b; return r


def new_noise(where, scale, det=4.0, rough=.6):
    """noise in the place of a thing itself (it need not repeat: the copy over the edge has the same place)"""
    n = _new('ShaderNodeTexNoise', noise_dimensions='3D'); _in(n, 'Vector', where); _in(n, 'Scale', scale); _in(n, 'Detail', det); _in(n, 'Roughness', rough); return V(n.outputs[0])
def attr(name):
    n = _new('ShaderNodeAttribute', attribute_type='GEOMETRY'); n.attribute_name = name; return n
