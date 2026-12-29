"""Her drawn face: a clean head modelled anew after the picture she was given (every measure in it is taken there, the distance between the pupils being 72 mm), in place of the realistic one.
python3 royale/tools/cara.py in.glb out.glb [size 2048] [clay.png]
 - the head is one surface out of its profiles (front, side, jaw), smooth like porcelain: no folds that would catch dirt from the light
 - eyes as in drawings: an opening cut in it, a white that lies deeper, a painted iris of its own that turns with the eye bones, a thick lash line with a wing and points; the upper lid shuts with the lid bones
 - everything drawn (brows, lips, mole, blush, crease) is vector ink on the picture"""
import io, json, math, os, struct, sys, numpy as np, cv2, cairocffi as ca
from PIL import Image
SRC, OUT = sys.argv[1:3]; N_ = int(sys.argv[3]) if len(sys.argv) > 3 else 2048; CLAY = sys.argv[4] if len(sys.argv) > 4 else ''
CT = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
raw = open(SRC, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); BIN = raw[28 + n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = NC[a['type']]; t = np.dtype('<' + CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or t.itemsize * c
    return np.lib.stride_tricks.as_strided(np.frombuffer(BIN, 'u1')[o:], shape=(a['count'], t.itemsize * c), strides=(s, 1)).copy().view(t).reshape(a['count'], c)
def picture(i): v = J['bufferViews'][J['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(BIN[o:o + v['byteLength']])).convert('RGB')).astype('f4') / 255
bones = [J['nodes'][k]['name'].replace('mixamorig:', '') for k in J['skins'][0]['joints']]; bone = bones.index
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12); G = lambda x, m, w: np.exp(-((x - m) / w) ** 2 * .5)
def curve(ys, vs): from scipy.interpolate import PchipInterpolator as Q; f = Q(ys, vs, extrapolate=False); a, b, c, d = ys[0], ys[-1], vs[0], vs[-1]; return lambda y: np.where(y <= a, c, np.where(y >= b, d, np.nan_to_num(f(np.clip(y, a, b)))))
EX, EY = .036, 1.580      # the pupils
# ---------------------------------------------------------------- the surface: < 0 inside
WIDE = curve([1.470, 1.4925, 1.500, 1.510, 1.523, 1.545, 1.570, 1.600, 1.630, 1.660, 1.685, 1.700, 1.710, 1.7135], [.0055, .0078, .0172, .0320, .0480, .0660, .0772, .0828, .0850, .0800, .0640, .0455, .022, .001])
FRONT = curve([1.470, 1.4925, 1.4965, 1.5035, 1.510, 1.518, 1.526, 1.533, 1.545, 1.560, 1.580, 1.600, 1.625, 1.650, 1.675, 1.695, 1.708, 1.7135], [.0720, .0790, .0860, .0903, .0912, .0920, .0943, .0966, .0980, .0982, .0978, .1005, .1030, .0965, .0790, .0520, .021, .001])      # the profile, traced on the side view
BACK = curve([1.470, 1.500, 1.530, 1.560, 1.600, 1.640, 1.670, 1.695, 1.710, 1.7135], [-.026, -.034, -.050, -.067, -.0815, -.0800, -.0665, -.0440, -.0185, -.004])
JAW = curve([-.075, -.030, 0, .015, .033, .051, .070, .085], [.066, .052, .044, .036, .020, .0080, .0020, 0])
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
def field(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; w, f, b = WIDE(y), FRONT(y), BACK(y); mid = .012 + .030 * ss(1.55, 1.49, y); p = 1.97 + .26 * ss(1.602, 1.640, y)
    d = np.where(z > mid, (z - mid) / np.maximum(f - mid, 1e-3), (mid - z) / np.maximum(mid - b, 1e-3)); q = np.where(z > mid, p, 2.1); s = (np.maximum(x / np.maximum(w, 1e-3), 1e-6) ** q + np.maximum(d, 1e-6) ** q) ** (1 / q); head = (s - 1) * np.minimum(w, .06)
    jaw = 1.4930 + JAW(z) + .10 * np.maximum(x - .035, 0) - y      # the underside, rising to the ears
    nr = .0325 + .0060 * ss(1.462, 1.425, y); neck = np.sqrt((x / nr) ** 2 + ((z - (.014 + .33 * (y - 1.50))) / nr) ** 2) - 1; neck = neck * .035 + .5 * np.maximum(y - 1.535, 0); h = smax(head, jaw, .009); k = .007; t = np.clip(.5 + .5 * (neck - h) / k, 0, 1); v = neck * (1 - t) + h * t - k * t * (1 - t)
    fz = ss(.05, .08, z); u = y - EY      # what stands out of it: nose, lips, chin; the hollows of the eyes
    ridge = np.interp(u, [-.0420, -.0398, -.0365, -.0325, -.0285, -.0255, -.0225, -.0150, -.0060, .004], [0, .0010, .0046, .0088, .0114, .0117, .0100, .0050, .0012, 0]); wd = np.interp(u, [-.040, -.032, -.022, 0], [.0070, .0068, .0056, .0056]); v = v - fz * ridge * np.exp(-(x / wd) ** 2 * .75)
    v = v - fz * (.0028 * G(u, -.0502, .0034) * G(x, 0, .0085) + .0026 * G(u, -.0594, .0034) * G(x, 0, .0085)); v = v + fz * .0022 * np.exp(-(((x - EX - .001) / .021) ** 2 + ((u + .001) / .0125) ** 2) ** 1.3)
    return smax(v, y - 1.7128, .006)
C = np.array([0, 1.566, .012])
def reach(d):      # along rays from the middle of the head: where they leave it
    a, b = np.zeros(d.shape[:-1]), np.full(d.shape[:-1], .30); t = np.linspace(.02, .30, 57); out = np.stack([field(C + d * q) > 0 for q in t]); k = out.argmax(0); a, b = t[np.maximum(k - 1, 0)], t[k]
    for _ in range(24): m = .5 * (a + b); o = field(C + d * m[..., None]) > 0; a, b = np.where(o, a, m), np.where(o, m, b)
    return .5 * (a + b)
def warp(n, middle, tight):      # more columns where the face is
    t = np.linspace(-1, 1, n); return (t * (1 - tight) + tight * t ** 3) if middle else t
COL, ROW = (101, 91) if N_ > 1024 else (81, 73); tu = warp(COL, True, .55); th = tu * np.pi; vv = np.linspace(0, 1, ROW); lat = np.interp(vv, np.linspace(0, 1, 9), np.radians([90, 58, 36, 19, 4, -12, -30, -58, -84])); lat = cv2.GaussianBlur(np.concatenate([np.full(9, lat[0]), lat, np.full(9, lat[-1])])[None], (0, 0), 2.)[0][9:-9]; lat[0] = np.pi / 2
D = np.stack(np.broadcast_arrays(np.sin(th)[None] * np.cos(lat)[:, None], np.sin(lat)[:, None], np.cos(th)[None] * np.cos(lat)[:, None]), -1); T = reach(D); P = C + D * T[..., None]
low = 1.392; under = P[..., 1] < low; P[under] = (C + D * np.minimum(T, (low - C[1]) / np.minimum(D[..., 1], -1e-3))[..., None])[under]
u_, v_ = np.meshgrid(.5 + .5 * np.linspace(-1, 1, COL) * .996, .004 + .992 * vv); UV = np.stack([u_, v_], -1); idx = np.arange(COL * ROW).reshape(ROW, COL); a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(); F = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)]); P, UV = P.reshape(-1, 3), UV.reshape(-1, 2); F = F[(P[F][:, :, 1].max(1) > low + 1e-4)]
# ---------------------------------------------------------------- the eyes: curves in millimetres from the pupil, x outwards
UP = np.array([(-17.0, -2.0), (-14.2, .6), (-11.0, 2.8), (-6.3, 5.5), (-1.5, 7.0), (4.2, 7.9), (10.1, 7.9), (16.1, 6.8), (20.9, 4.9)]); DOWN = np.array([(-17.0, -2.0), (-13.4, -5.6), (-9.6, -8.9), (-4.9, -11.0), (1.3, -11.6), (7.5, -10.6), (12.8, -8.0), (16.1, -4.7), (18.9, -1.0), (20.4, 2.6), (20.9, 4.9)])      # traced dot by dot over the eye of the drawing
def spline(p, n=120): from scipy.interpolate import splprep, splev; q, _ = splprep(np.array(p, float).T, s=0, k=min(3, len(p) - 1)); return np.stack(splev(np.linspace(0, 1, n), q), 1)
U_, D_ = spline(UP), spline(DOWN); up = lambda x: np.interp(x, U_[:, 0], U_[:, 1], left=-60, right=-60); dn = lambda x: np.interp(x, D_[:, 0], D_[:, 1], left=60, right=60)
def eye_mm(P): s = np.where(P[..., 0] >= 0, 1, -1); return (P[..., 0] * s - EX) * 1e3, (P[..., 1] - EY) * 1e3
loop = np.concatenate([U_, D_[::-1][1:-1]])
def dist(x, y):      # to the edge of the opening; < 0 in it
    q = np.stack([x, y], -1).reshape(-1, 2); a, b = loop, np.roll(loop, -1, 0); e = b - a; r = np.full(len(q), 1e9)
    for A, E in zip(a, e): t = np.clip(((q - A) @ E) / (E @ E), 0, 1); r = np.minimum(r, ((q - A - t[:, None] * E) ** 2).sum(1))
    ins = (y.ravel() < up(x.ravel())) & (y.ravel() > dn(x.ravel())); return (np.sqrt(r) * np.where(ins, -1, 1)).reshape(x.shape)
def finer(P, UV, F, pick):      # triangles of the eye region cut in four, their neighbours made to fit
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); k = np.sort(e, 1); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); cut = np.zeros(len(u), bool); cut[inv.reshape(3, -1)[:, pick].ravel()] = True; new = np.full(len(u), -1); new[cut] = len(P) + np.arange(cut.sum()); d = unit(.5 * (P[u[cut][:, 0]] + P[u[cut][:, 1]]) - C); P = np.concatenate([P, C + d * reach(d)[:, None]]); UV = np.concatenate([UV, .5 * (UV[u[cut][:, 0]] + UV[u[cut][:, 1]])]); m = new[inv].reshape(3, -1).T; out = []
    for t, q in zip(F, m):
        c = (q >= 0).sum()
        if c == 0: out.append(t); continue
        if c == 3: out += [(t[0], q[0], q[2]), (q[0], t[1], q[1]), (q[2], q[1], t[2]), (q[0], q[1], q[2])]; continue
        r = 0
        while not (q[r] >= 0 and (c == 1 or q[(r + 1) % 3] >= 0)): r += 1
        t, q = np.roll(t, -r), np.roll(q, -r); out += [(t[0], q[0], t[2]), (q[0], t[1], t[2])] if c == 1 else [(q[0], t[1], q[1]), (t[0], q[0], t[2]), (q[0], q[1], t[2])]
    return P, UV, np.array(out)
for r in ((7., 2.6) if N_ > 1024 else (6.,)):
    x, y = eye_mm(P); front = P[:, 2] > .04; dd = np.where(front, dist(x, y), 99.); P, UV, F = finer(P, UV, F, (np.abs(dd[F]) < r).any(1))
def clip(P, UV, F, g):      # what lies in the opening goes, cut exactly along its edge
    keep = g > 0; P, UV, g = list(P), list(UV), list(g); made = {}; out = []; rim = []
    def on(i, j):
        k = (min(i, j), max(i, j))
        if k not in made: t = g[i] / (g[i] - g[j]); made[k] = len(P); P.append(P[i] + (P[j] - P[i]) * t); UV.append(UV[i] + (UV[j] - UV[i]) * t); g.append(0.)
        return made[k]
    for t in F:
        s = [keep[i] for i in t]
        if all(s): out.append(t); continue
        if not any(s): continue
        r = next(k for k in range(3) if s[k] != s[k - 1] and s[k] != s[(k + 1) % 3]); a, b, c = t[r], t[(r + 1) % 3], t[(r + 2) % 3]; ab, ac = on(a, b), on(a, c)
        if s[r]: out.append((a, ab, ac))
        else: out += [(ab, b, c), (ab, c, ac)]
    return np.array(P), np.array(UV), np.array(out), np.array(sorted(made.values()))
x, y = eye_mm(P); g = np.where(P[:, 2] > .04, dist(x, y), 99.); P, UV, F, rim = clip(P, UV, F, np.where(np.abs(g) < 1e-3, 1e-3, g))
def blender_smooth(P, F):      # in Blender: the welded head, brushed smooth where chin, jaw and neck meet and over the cheeks; the rims of the eyes, the nose and the lips are masked
    import bpy; k = np.round(P / 1e-6).astype('i8'); _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); Q, T = P[first], inv[F]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('cabeza'); me.from_pydata(Q.tolist(), [], T.tolist()); ob = bpy.data.objects.new('cabeza', me); bpy.context.scene.collection.objects.link(ob); g = ob.vertex_groups.new(name='pincel'); x, y = eye_mm(Q); near = np.where(Q[:, 2] > .04, np.clip((np.hypot(x / 24, (y - 1) / 16) - 1) / .35, 0, 1), 1.); mid = 1 - np.exp(-(Q[:, 0] / .013) ** 2) * (Q[:, 2] > .06) * ss(1.507, 1.515, Q[:, 1]) * ss(1.585, 1.57, Q[:, 1]); w = near * mid * ss(1.40, 1.425, Q[:, 1])
    for i, v in enumerate(w): g.add([i], float(v), 'REPLACE')
    m = ob.modifiers.new('suave', 'SMOOTH'); m.factor = .5; m.iterations = 7; m.vertex_group = 'pincel'; d = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(d).to_mesh(); R = np.empty(len(Q) * 3); e.vertices.foreach_get('co', R); return R.reshape(-1, 3)[inv]
P = blender_smooth(P, F)
def normals(P, F): k = np.round(P / 1e-6).astype('i8'); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); m = np.zeros((inv.max() + 1, 3)); [np.add.at(m, inv[F[:, i]], f) for i in range(3)]; return unit(m)[inv]
def smooth_normals(P):      # from the surface itself; the nose and the hollows count half, as a painter would light them
    e = 4e-4; g = np.stack([(field(P + e * np.eye(3)[i]) - field(P - e * np.eye(3)[i])) for i in range(3)], -1); return unit(g)
NR = smooth_normals(P); q = smooth_normals(C + (P - C) * 1.10); e = unit((P - [0, 1.585, -.012]) / np.array([.086, .115, .100]) ** 2); f_ = (ss(.02, .055, P[:, 2]) * ss(1.488, 1.505, P[:, 1]))[:, None]; NR = unit(unit(NR * .45 + q * .55) * (1 - f_) + unit(NR * .10 + q * .25 + e * .65) * f_)      # the face takes the light of an egg
assert ((np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - C)).sum(1) > 0).mean() > .97, 'inside out'
W = np.zeros((len(P), len(bones)), 'f4'); t = ss(1.440, 1.490, P[:, 1]); W[:, bone('Head')] = t; W[:, bone('Neck')] = 1 - t
LID = np.radians(46); CZ = .0600      # where the lids hinge: pelo.py sets the bones there
def shut(x):      # how far of the full turn the lid has to go at this place to meet the lower one
    a, b = up(x) * 1e-3, dn(x) * 1e-3; q = np.where(b < a, (a - b + .0006) / np.maximum(a * (1 - np.cos(LID)) + np.interp(x, LX, LZ) * np.sin(LID), 1e-4), 0); return np.clip(q, 0, 1)
LX = np.linspace(-17, 21, 39); _p = np.stack([EX + LX * 1e-3, EY + up(np.clip(LX, -16.9, 20.8)) * 1e-3, np.zeros(39)], 1); _a, _b = np.full(39, .03), np.full(39, .14)
for _ in range(26): _p[:, 2] = .5 * (_a + _b); _q = field(_p) > 0; _a, _b = np.where(_q, _a, _p[:, 2]), np.where(_q, _p[:, 2], _b)
LZ = _p[:, 2] - CZ; print('lid turn', shut(LX).max().round(2), 'radius', LZ.min().round(4), LZ.max().round(4))
x, y = eye_mm(P); X = np.clip(x, -16.9, 20.8); h = y - up(X); w = shut(X) * ss(9.5, .0, h) * (h > -.6) * (P[:, 2] > .04) * ss(-19, -16.5, x) * ss(24, 20.8, x)
for s, o in (('L', 1), ('R', -1)): m = P[:, 0] * o > 0; j = bone('face_lid_' + s); W[m, j] = w[m]; W[m, bone('Head')] *= 1 - w[m]
parts = [(P, NR, UV, W, F)]
SW = lambda k: np.array([(k + .5) * 32 / N_, 1 - 16 / N_])      # below the neck nothing is seen: swatches there
if True:      # the line of ink round the face: the same head a hair larger, turned inside out, so that only its rim shows
    a, b = np.unique(np.r_[np.arange(0, COL, 2), COL - 1]), np.arange(0, ROW, 2); G_ = (C + D * T[..., None])[np.ix_(b, a)]; n_ = smooth_normals(G_); i = np.arange(G_.shape[0] * G_.shape[1]).reshape(G_.shape[:2]); q = [i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel()]; f_ = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[1], q[3], q[2]], 1)]); G_ = (G_ + n_ * .0007).reshape(-1, 3); m_ = G_[f_].mean(1); f_ = f_[(G_[f_][:, :, 1].min(1) > 1.487) & ~((m_[:, 2] < .056) & (m_[:, 1] < 1.506))]; w_ = np.zeros((len(G_), len(bones)), 'f4'); w_[:, bone('Head')] = 1; parts.append((G_, n_.reshape(-1, 3), np.broadcast_to(SW(2), (len(G_), 2)), w_, f_))
# ---------------------------------------------------------------- pieces laid over it: lid edges, lash line, points, whites, irises. Colours come from a strip of plain swatches in the picture
def skin_at(x, y, o, lift=0.):      # a point of the face over (x, y) millimetres of an eye
    p = np.stack([o * (EX + np.asarray(x) * 1e-3), EY + np.asarray(y) * 1e-3, np.full(np.shape(x), .0)], -1).astype('f8'); a, b = np.full(np.shape(x), .03), np.full(np.shape(x), .14)
    for _ in range(26): m = .5 * (a + b); p[..., 2] = m; q = field(p) > 0; a, b = np.where(q, a, m), np.where(q, m, b)
    p[..., 2] = .5 * (a + b); return p + smooth_normals(p) * np.asarray(lift)[..., None] * 1e-3
def strip(rows, col, o, lid=None, turn=False, who='Head', uv=None):      # a band out of rows of points
    P = np.stack(rows); r, c = P.shape[:2]; i = np.arange(r * c).reshape(r, c); a, b, d, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); F = np.concatenate([np.stack([a, d, b], 1), np.stack([b, d, e], 1)]); P = P.reshape(-1, 3); n = normals(P, F)
    if n[:, 2].sum() < 0 or turn: F = F[:, ::-1]; n = -n if n[:, 2].sum() < 0 else n
    W = np.zeros((len(P), len(bones)), 'f4'); W[:, bone(who)] = 1
    if lid is not None: k = np.broadcast_to(lid, (r, c)).ravel(); W[:, bone('Head')] = 1 - k; W[:, bone('face_lid_' + ('L' if o > 0 else 'R'))] = k
    parts.append((P, n, np.broadcast_to(SW(col), (len(P), 2)) if uv is None else uv, W, F)); return len(parts) - 1
eyes = []
def follow(p):      # a piece on the lid moves with it: wholly at the upper edge, not at all at the lower one
    x = np.clip(p[..., 0], -16.9, 20.8); a, b = up(x), dn(x); return shut(x) * np.clip((p[..., 1] - b) / np.maximum(a - b, .8), 0, 1)
def flat(poly, o, lift, col=2):      # an inked shape: its outline, filled with triangles, laid on the face
    from trimesh.creation import triangulate_polygon; from shapely.geometry import Polygon; q = np.array(poly); g = Polygon(q).buffer(0); V, T = triangulate_polygon(g, engine='triangle', triangle_args='pq25a.9') if HAVE_TRI else triangulate_polygon(g, engine='earcut'); P = skin_at(V[:, 0], V[:, 1], o, np.full(len(V), lift)); T = np.asarray(T); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = np.where((fn[:, 2] < 0)[:, None], T[:, ::-1], T); k = follow(V); W = np.zeros((len(P), len(bones)), 'f4'); W[:, bone('Head')] = 1 - k; W[:, bone('face_lid_' + ('L' if o > 0 else 'R'))] = k; parts.append((P, normals(P, T), np.broadcast_to(SW(col), (len(P), 2)), W, T))
try: import triangle as _t; HAVE_TRI = True
except ImportError: HAVE_TRI = False
SHUT_IN = .0030      # how deep the white lies under the skin: little, or the eye turns into a hole from the side
for o in (1, -1):
    n = 64; u = spline(UP, n); w = follow(u); back = skin_at(u[:, 0], u[:, 1], o); back[:, 2] -= SHUT_IN + .0012; strip([skin_at(u[:, 0], u[:, 1], o, .25), back], 0, o, w); q = spline(DOWN, n); back = skin_at(q[:, 0], q[:, 1], o); back[:, 2] -= SHUT_IN + .0012; strip([skin_at(q[:, 0], q[:, 1], o, .05), back], 1, o, follow(q))
    under_ = [(20.9, 4.9), (20.4, 2.6), (18.9, -1.0), (16.1, -4.7)]; topline = spline([(-17.0, -2.1), (-15.8, .8), (-11, 5.4), (-6.3, 8.7), (-.1, 11.3), (5.6, 12.4), (11.8, 12.7), (17.5, 11.8), (22.3, 10.5), (26.6, 9.2)], 60); tip = [(31.2, 10.0)]; low_ = spline([(27.6, 7.3), (24.2, 3.1), (20.4, -1.7), (16.1, -4.9)], 20)      # the thick line over the eye, its wing, and the arm that comes down round the outer corner
    flat(np.concatenate([topline, tip, low_, spline(under_, 16)[::-1], spline(UP, 60)[::-1][1:]]), o, .55)
    for a_, b_, m_, t_ in (((6.0, 12.2), (10.6, 12.4), (9.6, 15.0), (12.6, 18.0)), ((13.0, 12.4), (17.0, 11.6), (17.2, 13.4), (18.5, 15.8)), ((22.6, 10.2), (24.4, 9.8), (24.8, 12.6), (25.2, 15.2)), ((-1.0, 10.8), (.4, 11.2), (-.4, 12.4), (-1.0, 13.6)), ((-7.4, 7.9), (-6.0, 8.7), (-7.4, 9.4), (-8.6, 10.2))): flat(np.concatenate([spline([a_, ((a_[0] + m_[0]) / 2, (a_[1] + m_[1]) / 2 + .1), t_], 8), spline([t_, (m_[0] + .55, m_[1] - .7), b_], 8)[1:]]), o, .75)
    for a_, t_, wd in (((7.2, -11.0), (11.0, -13.9), 1.0), ((12.4, -8.6), (16.6, -12.2), 1.2), ((14.5, -7.0), (17.6, -8.8), .9)): d = unit(np.array(t_) - a_); s_ = np.array([-d[1], d[0]]) * wd / 2; flat([np.array(a_) + s_, np.array(t_), np.array(a_) - s_], o, .3)
    c_ = spline([(-9.6, -9.6), (-4.0, -11.6), (1.3, -12.1), (7, -11.2), (12.8, -8.4), (16.1, -4.9)], 40); th_ = np.interp(np.linspace(0, 1, 40), [0, .3, .7, 1], [.05, .30, .55, .9]); d = unit(np.gradient(c_, axis=0)); s_ = np.stack([d[:, 1], -d[:, 0]], 1) * th_[:, None]; flat(np.concatenate([c_, (c_ + s_)[::-1]]), o, .2)
    # the white, and the iris on its own small bowl
    r = np.linspace(0, 1, 9)[:, None]; mid = np.array([2.5, -1.8]); ring = loop[::3] * 1.0; X = mid[0] + (ring[:, 0] - mid[0]) * r * 1.22; Y = mid[1] + (ring[:, 1] - mid[1]) * r * 1.30; Q = skin_at(X, Y, o); Q[..., 2] -= SHUT_IN + .0008; Q = np.concatenate([Q, Q[:, :1]], 1); uv = np.stack([.25 + X / 110, .5 - Y / 60], -1); uv = np.concatenate([uv, uv[:, :1]], 1).reshape(-1, 2); eyes.append((strip(list(Q), 0, o, uv=uv), o))
    r = np.linspace(0, 1, 7)[:, None]; an = np.linspace(0, 2 * np.pi, 41)[None]; R = 10.8; X, Y = R * r * np.cos(an), R * r * np.sin(an); cz = skin_at(np.zeros(1), np.zeros(1), o)[0]; Q = skin_at(X, Y, o); Q[..., 2] += .0007 - SHUT_IN + .0006 * (1 - r ** 2);      # it lies on the white, wherever that leans
    uv = np.stack([.75 + X * o / R * .235, .5 - Y / R * .47], -1).reshape(-1, 2); eyes.append((strip(list(Q), 0, o, who='face_eye_' + ('L' if o > 0 else 'R'), uv=uv), o))
def solid(P, F, uv, o=1):
    n = normals(P, F); W = np.zeros((len(P), len(bones)), 'f4'); W[:, bone('Head')] = 1; parts.append((P, n, uv, W, F))
def sheet_(P):      # a grid of points as triangles, wound to the side its rows and columns say
    r, c = P.shape[:2]; i = np.arange(r * c).reshape(r, c); a, b, d, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); return np.concatenate([np.stack([a, d, b], 1), np.stack([b, d, e], 1)])
def ring(c, ax, up_, R, t, k, squash=1., n=18, m=8):      # a small hoop: middle, axis, radius, thickness
    ax = unit(np.array(ax, float)); u = unit(np.array(up_, float) - ax * np.dot(up_, ax)); w = np.cross(ax, u); a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 2 * np.pi, m + 1), indexing='ij'); d = np.cos(a)[..., None] * u + np.sin(a)[..., None] * w * squash; P = np.array(c) + d * (R + t * np.cos(b))[..., None] + ax * (t * np.sin(b))[..., None]; F = sheet_(P); P = P.reshape(-1, 3); out_ = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if (out_ * np.repeat((ax * (t * np.sin(b))[..., None] + d * (t * np.cos(b))[..., None]).reshape(-1, 3)[F[:, :1]], 1, 1)[:, 0]).sum() > 0 else F[:, ::-1]; solid(P, F, np.broadcast_to(SW(k), (len(P), 2)))
def drop(c, h, w, k):      # a small stone hung by its point
    a, b = np.meshgrid(np.linspace(0, np.pi, 9), np.linspace(0, 2 * np.pi, 11), indexing='ij'); rr = np.sin(a) * (1 - .35 * np.cos(a)); P = np.array(c) + np.stack([rr * np.cos(b) * w, np.cos(a) * h, rr * np.sin(b) * w], -1); F = sheet_(P); P = P.reshape(-1, 3); o_ = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if (o_ * (P[F].mean(1) - c)).sum() > 0 else F[:, ::-1]; solid(P, F, np.broadcast_to(SW(k), (len(P), 2)))
def ball(c, R, o, stone=False):
    a, b = np.meshgrid(np.linspace(0, np.pi, 11), np.linspace(0, 2 * np.pi, 15), indexing='ij'); d = np.stack([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)], -1); P = (np.array(c) + d * R).reshape(-1, 3); F = sheet_(d); d = d.reshape(-1, 3); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if (f * d[F[:, 0]]).sum() > 0 else F[:, ::-1]; k = d @ unit(np.array([o * .80, .50, .33])); t = .5 + .22 * k + .28 * ss(.86, .95, k); W = np.zeros((len(P), len(bones)), 'f4'); W[:, bone('Head')] = 1; parts.append((P, d, np.stack([((10 if not stone else 13) * 32 + 4 + 88 * np.clip(t, 0, 1)) / N_, np.full(len(P), 1 - 16 / N_)], 1), W, F))
# the ear, traced on the side view (dots of an enlarged cutting of it): broad above, a lobe of its own below; a rolled rim that begins over the canal and dies in the lobe, the inner fold that forks at the top, the hollow, the little flap before the canal
em = lambda p: (np.array(p, float) - [190, 605]) * [.0600, -.0600]      # millimetres: backwards, up
E_OUT = spline(em([(205, 340), (300, 232), (410, 190), (500, 215), (567, 290), (610, 390), (627, 500), (622, 600), (590, 695), (520, 790), (430, 885), (330, 968), (240, 1018), (185, 990), (168, 900), (178, 750), (186, 550), (195, 430), (205, 340)]), 73)[:-1]
E_IN = spline(em([(206, 800), (262, 668), (258, 590), (240, 500), (285, 375), (345, 300), (402, 266), (470, 288), (540, 356), (572, 450), (570, 540), (545, 620)]), 60)      # the inner edge of the rim
E_FOLD = spline(em([(206, 832), (330, 765), (415, 680), (430, 610), (405, 530), (350, 462), (318, 432)]), 40); E_HOLE = np.concatenate([spline(em([(206, 800), (262, 668), (258, 590), (240, 500), (285, 375), (345, 300), (402, 266)]), 40), spline(em([(402, 266), (440, 320), (428, 372), (370, 398), (318, 432)]), 16)[1:], E_FOLD[::-1][1:]])
def near(q, c):      # distance of points to a line
    a, b = c[:-1], c[1:]; e = b - a; t = np.clip(((q[:, None] - a) * e).sum(2) / np.maximum((e * e).sum(1), 1e-9), 0, 1); return np.linalg.norm(q[:, None] - a - t[..., None] * e, axis=2).min(1)
def inside(q, c): d = np.roll(c, -1, 0); hit = ((c[None, :, 1] > q[:, None, 1]) != (d[None, :, 1] > q[:, None, 1])) & (q[:, None, 0] < (d[:, 0] - c[:, 0])[None] * (q[:, None, 1] - c[None, :, 1]) / np.where(np.abs(d[:, 1] - c[:, 1]) < 1e-9, 1e-9, d[:, 1] - c[:, 1])[None] + c[None, :, 0]); return hit.sum(1) % 2 == 1
def ear_height(q): o_ = near(q, E_OUT[np.r_[0:len(E_OUT), 0]]); i_ = near(q, E_IN); f_ = near(q, E_FOLD); hole = inside(q, E_HOLE) * near(q, E_HOLE[np.r_[0:len(E_HOLE), 0]]); lobe = ss(-13, -19, q[:, 1]); flap = np.exp(-((q[:, 0] - 2.4) / 2.2) ** 2 - ((q[:, 1] + 1.5) / 3.6) ** 2); return 1.2 + 2.6 * np.sqrt(np.clip(o_ / 1.7, 0, 1)) * (1 - .75 * ss(1.4, 4.2, o_) * (1 - lobe)) - 1.1 * np.exp(-(i_ / 1.0) ** 2) + 1.3 * np.exp(-(f_ / 1.8) ** 2) - 3.4 * ss(0, 3.2, hole) + 1.4 * flap
TILE = (64, 8, 400, 232)      # where its picture lies on the sheet of the head (dots of 2048): on the crown, which the hair always covers; lying on its side
def ear_uv(q): return np.stack([(TILE[0] + (q[:, 1] + 27) / 54 * TILE[2]) / 2048, (TILE[1] + (q[:, 0] + 3) / 32 * TILE[3]) / 2048], 1)
def ear_at(q, h, o): return np.stack([o * (.0772 + (h + .36 * q[:, 0]) * 1e-3), 1.5680 + q[:, 1] * 1e-3, -.0005 - q[:, 0] * .94e-3], 1)
for o in (1, -1):
    cen = em([(400, 590)])[0]; K_ = np.array([1., .985, .955, .91, .86, .80, .74, .67, .60, .52, .44, .35, .25, .14, .02]); q = (cen + (E_OUT[None] - cen) * K_[:, None, None]).reshape(-1, 2); P_ = ear_at(q, ear_height(q), o).reshape(len(K_), -1, 3); P_ = np.concatenate([P_, P_[:, :1]], 1); U_e = ear_uv(q).reshape(len(K_), -1, 2); U_e = np.concatenate([U_e, U_e[:, :1]], 1).reshape(-1, 2); F_ = sheet_(P_); P_ = P_.reshape(-1, 3); nn = np.cross(P_[F_[:, 1]] - P_[F_[:, 0]], P_[F_[:, 2]] - P_[F_[:, 0]]); F_ = F_ if nn[:, 0].sum() * o > 0 else F_[:, ::-1]; solid(P_, F_, U_e)
    rows = []      # its back, and the line of ink round it
    for k, h in ((1., 1.2), (1.0, .2), (.90, -1.4), (.72, -6.5)): q = cen + (E_OUT - cen) * k; rows.append(ear_at(q, np.full(len(q), h), o))
    P_ = np.stack(rows); P_ = np.concatenate([P_, P_[:, :1]], 1); F_ = sheet_(P_); P_ = P_.reshape(-1, 3); nn = np.cross(P_[F_[:, 1]] - P_[F_[:, 0]], P_[F_[:, 2]] - P_[F_[:, 0]]); m_ = np.r_[0, 0, 0] + P_.mean(0); F_ = F_ if (nn * (P_[F_].mean(1) - m_)).sum() > 0 else F_[:, ::-1]; solid(P_, F_, np.broadcast_to(np.array([4.4 * 32 / N_, 1 - 16 / N_]), (len(P_), 2)))
    P_ = np.stack([ear_at(cen + (E_OUT - cen) * .9, np.full(len(E_OUT), .4), o), ear_at(E_OUT + unit(E_OUT - cen) * .8, np.full(len(E_OUT), .1), o)]); P_ = np.concatenate([P_, P_[:, :1]], 1); F_ = sheet_(P_); P_ = P_.reshape(-1, 3); nn = np.cross(P_[F_[:, 1]] - P_[F_[:, 0]], P_[F_[:, 2]] - P_[F_[:, 0]]); F_ = F_ if nn[:, 0].sum() * o > 0 else F_[:, ::-1]; solid(P_, F_, np.broadcast_to(SW(2), (len(P_), 2)))
    for (a, b_), r_, c_ in (((602, 385), 2.9, 8), ((604, 492), 2.3, 8), ((590, 625), 2.7, 8), ((535, 708), 2.3, 8), ((440, 812), 2.6, 8), ((305, 925), 2.6, 9 if o > 0 else 8)): q = em([(a, b_)]); ball(ear_at(q, np.array([3.0]), o)[0], r_ * .98e-3, o, c_ == 9)      # balls of silver along the rim, each with its light; the one in her left lobe is turquoise
ey = [i for i, _ in eyes]; pack = lambda k: (lambda n: [np.concatenate([parts[i][a] for i in k]) for a in range(4)] + [np.concatenate([parts[i][4] + b for i, b in zip(k, n)])])(np.cumsum([0] + [len(parts[i][0]) for i in k])[:-1]); HEAD, EYES = pack([i for i in range(len(parts)) if i not in ey]), pack(ey); print('head', len(HEAD[4]), 'triangles, eyes', len(EYES[4]))
# ---------------------------------------------------------------- ink, on a sheet seen from the front: 20 dots to the millimetre
M = 20; X0, Y0 = -85., 1.72e3; SW_, SH = int(170 * M), int(330 * M)
def sheet(): s = ca.ImageSurface(ca.FORMAT_ARGB32, SW_, SH); c = ca.Context(s); c.scale(M, M); c.translate(-X0, Y0); c.scale(1, -1); return s, c      # now in millimetres of her, y up
def look(s): return np.frombuffer(s.get_data(), 'u1').reshape(SH, SW_, 4)[..., 3].astype('f4') / 255
def draw(f, blur=0.):
    s, c = sheet(); c.set_source_rgba(0, 0, 0, 1); c.set_line_cap(1); c.set_line_join(1); f(c); a = look(s); return cv2.GaussianBlur(a, (0, 0), blur * M) if blur else a
def shape(c, p): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()
def band(c, mid, w): t = unit(np.gradient(mid, axis=0)); n = np.stack([-t[:, 1], t[:, 0]], 1) * np.asarray(w)[:, None] * .5; shape(c, np.concatenate([mid + n, (mid - n)[::-1]]))
def both(f):
    def g(c):
        for o in (1, -1): c.save(); c.translate(o * 36, 1580); c.scale(o, 1); f(c); c.restore()
    return g
e = EY * 1e3; k = np.linspace(0, 1, 60)
brow = draw(both(lambda c: band(c, spline([(-17.6, 17.2), (-7, 21.2), (6, 24.6), (26, 25.0)], 60), np.interp(k, [0, .05, .35, 1], [1.4, 2.7, 2.2, .4]))), .05)
crease = draw(both(lambda c: band(c, spline([(-17.2, 6.6), (-11, 11), (-3.9, 14.1), (3.2, 15.6), (9.4, 15.9)], 60), .55 * np.sin(k * np.pi) ** .5)), .04)
lash_shade = draw(both(lambda c: band(c, spline(UP + [0, 1.5], 60), np.full(60, 5.5))), 1.6)
mouth = draw(lambda c: band(c, spline([(-13.4, e - 55.3), (-7, e - 55.0), (0, e - 55.4), (7, e - 55.0), (13.4, e - 55.3)], 60), np.interp(k, [0, .10, .5, .9, 1], [.25, .85, .55, .85, .25])), .05)
lip = draw(lambda c: shape(c, np.concatenate([spline([(-11.5, e - 55.5), (-6, e - 53.7), (-2.0, e - 52.9), (0, e - 53.5), (2.0, e - 52.9), (6, e - 53.7), (11.5, e - 55.5)], 60), spline([(11.5, e - 55.5), (6.5, e - 59.2), (0, e - 60.6), (-6.5, e - 59.2), (-11.5, e - 55.5)], 60)])), .75)
shine = draw(lambda c: (c.save(), c.translate(-1.2, e - 57.6), c.scale(2.6, .7), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill()), .35); below = draw(lambda c: (c.save(), c.translate(0, e - 63.4), c.scale(4.6, .9), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill()), .9)
nose = draw(lambda c: band(c, spline([(.9, e - 33.6), (.35, e - 35.2), (.3, e - 36.6)], 60), .80 * np.sin(k * np.pi) ** .5 + .05), .06); nose_soft = draw(lambda c: shape(c, np.array([(.6, e - 26), (3.6, e - 33.5), (.4, e - 36.2)])), .9); nose_light = draw(lambda c: (c.save(), c.translate(-1.1, e - 31), c.scale(1.1, 2.4), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill()), .4)
mole = draw(lambda c: (c.arc(15.2, e - 61.3, .75, 0, 7), c.fill()), .08); blush = draw(both(lambda c: (c.save(), c.translate(8.5, -21), c.scale(14, 6.5), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill())), 5.); lines = draw(both(lambda c: [(c.set_line_width(.38), c.move_to(q, -23.6), c.line_to(q + 1.5, -19.6), c.stroke()) for q in (4.5, 7.8, 11.1)]), .1)
# where each texel lies on her
def place(N):
    gx = (np.arange(N) + .5) / N; gu = np.interp((gx - .5) / .498, np.linspace(-1, 1, COL), th); gl = np.interp((gx - .004) / .992, vv, lat); d = np.stack(np.broadcast_arrays(np.sin(gu)[None] * np.cos(gl)[:, None], np.sin(gl)[:, None], np.cos(gu)[None] * np.cos(gl)[:, None]), -1); s = 4; t = reach(d[::s, ::s]); t = cv2.resize(t, (N, N), interpolation=cv2.INTER_CUBIC); return C + d * t[..., None]
Q = place(N_); mx, my = ((Q[..., 0] * 1e3 - X0) * M).astype('f4'), ((Y0 - Q[..., 1] * 1e3) * M).astype('f4'); front = ss(.035, .055, Q[..., 2]); on = lambda a: cv2.remap(cv2.GaussianBlur(a, (0, 0), 2048 / N_ * 2.2), mx, my, cv2.INTER_LINEAR) * front
i_piel = J['textures'][next(m for m in J['materials'] if m['name'] == 'calle_piel')['pbrMetallicRoughness']['baseColorTexture']['index']]['source']; SKIN = np.array([.985, .872, .832], 'f4')      # as painted; pelo.py brings the body to it; print('skin', SKIN.round(3))
A = np.ones((N_, N_, 3), 'f4') * SKIN; lay = lambda a, c, k=1.: A.__setitem__(slice(None), A * (1 - (a * k)[..., None]) + np.array(c, 'f4') * (a * k)[..., None])
lay(on(blush), (.93, .56, .52), .42); lay(on(lines), (.86, .42, .42), .30); lay(on(lash_shade), (.72, .42, .42), .42); lay(on(nose_soft), (.88, .53, .48), .85); lay(on(nose_light), (1., .97, .94), .85); lay(on(lip), (.90, .47, .48), .80); lay(on(shine), (1., .88, .87), .75); lay(on(below), (.80, .50, .46), .35); lay(on(nose), (.36, .14, .15), .95); lay(on(mouth), (.33, .10, .13), .95); lay(on(crease), (.50, .24, .26), .85); lay(on(brow), (.56, .30, .37), .92); lay(on(mole), (.16, .08, .09), .95)
for k, c in enumerate(((.16, .07, .09), (.90, .62, .58), (.210, .085, .095), (.95, .93, .93))): A[N_ - 32:, k * 32:(k + 1) * 32] = c
A[N_ - 32:, 128:256] = SKIN + (np.array([.72, .44, .42], 'f4') - SKIN) * np.clip((np.arange(128) - 16) / 92, 0, 1)[None, :, None]; A[N_ - 32:, 256:288] = (.62, .64, .69); A[N_ - 32:, 288:320] = (.22, .72, .78)
for k, ramp in ((10, ((.34, .35, .42), (.70, .72, .78), (1., 1., 1.))), (13, ((.06, .38, .46), (.20, .70, .77), (.90, 1., 1.)))): A[N_ - 32:, k * 32:(k + 3) * 32] = np.stack([np.interp(np.arange(96), [10, 58, 90], [c[i] for c in ramp]) for i in range(3)], 1)[None]
def ear_picture(w, h, S=4):
    s_ = ca.ImageSurface(ca.FORMAT_ARGB32, w * S, h * S); c = ca.Context(s_); c.set_source_rgb(*SKIN[::1].tolist()); c.paint(); T_ = lambda q: ((q[:, 1] + 27) / 54 * w * S, (q[:, 0] + 3) / 32 * h * S); m = w * S / 54; c.set_line_cap(1); c.set_line_join(1)
    def path(q, close=False): x, y = T_(q); c.move_to(x[0], y[0]); [c.line_to(a, b) for a, b in zip(x[1:], y[1:])]; close and c.close_path()
    c.set_source_rgba(.95, .74, .68, .55); path(np.concatenate([E_IN[24:], E_FOLD[::-1]]), True); c.fill()
    c.set_source_rgb(.880, .640, .580); path(E_HOLE, True); c.fill(); c.set_source_rgba(.76, .47, .44, .55); path(np.concatenate([E_HOLE[:30], (E_HOLE[:30] + [1.7, -.4])[::-1]]), True); c.fill()
    for q, wd_, al in ((E_IN[:46], .62, 1.), (E_FOLD[4:34], .38, .8), (spline(em([(415, 285), (438, 325), (428, 370)]), 12), .34, .8), (spline(em([(360, 470), (325, 445), (305, 432)]), 10), .30, .6)): c.set_source_rgba(.33, .12, .13, al); c.set_line_width(wd_ * m); path(q); c.stroke()
    return cv2.resize(np.frombuffer(s_.get_data(), 'u1').reshape(h * S, w * S, 4)[..., 2::-1].astype('f4') / 255, (w, h), interpolation=cv2.INTER_AREA)
f_ = N_ / 2048; tx, ty, tw, th_ = [int(round(v * f_)) for v in TILE]; pad = int(round(6 * f_)); A[max(ty - pad, 0):ty + th_ + pad, tx - pad:tx + tw + pad] = SKIN; A[ty:ty + th_, tx:tx + tw] = ear_picture(tw, th_)
hood = np.clip(.42 * ss(1.598, 1.625, Q[..., 1]) * front + .55 * ss(1.4965, 1.482, Q[..., 1]) * ss(-.06, 0, Q[..., 2]) + .35 * ss(.072, .083, np.abs(Q[..., 0])), 0, .6); O = np.dstack([np.zeros_like(hood), np.full_like(hood, .62) - .16 * on(lip), hood]); O[N_ - 32:] = (0, .55, 0); O[max(ty - pad, 0):ty + th_ + pad, tx - pad:tx + tw + pad] = (0, .62, 0)
def iris(S=1024):      # left half: the white; right half: iris, pupil, lights, each where the drawing has it
    y, x = np.mgrid[0:S, 0:2 * S].astype('f4') / S; my = (.5 - y) * 60; mm = (x / 2 - .25) * 110; im = np.ones((S, 2 * S, 3), 'f4') * np.array([.945, .955, .965]); top = np.interp(mm, U_[:, 0], U_[:, 1]); sh = ss(-5.6, -4.6, my - top); im = im * (1 - sh[..., None] * (1 - np.array([.70, .74, .79])))
    X, Y = (x / 2 - .75) / .235 * 10.8, (.5 - y) / .47 * 10.8; r = np.hypot(X, Y); mix = lambda c, k, m: c * (1 - m)[..., None] + np.array(k) * m[..., None]; col = np.ones((S, 2 * S, 3), 'f4') * np.array([.50, .385, .47]); a = np.degrees(np.arctan2(-Y, X))
    col = mix(col, (.70, .585, .64), ss(1.2, 1.8, X) * ss(8.6, 7.6, np.hypot(X, Y - .5)) * ss(2.8, 2.0, Y) * ss(-4.6, -3.6, Y)); col = mix(col, (.60, .47, .56), ss(-.5, -.1, np.sin(Y * 2.6 + X * .35)) * ss(1.6, 2.2, X) * ss(2.6, 1.8, Y) * ss(-4.6, -3.6, Y) * .55)
    crescent = ss(-2.0, -3.4, Y + .035 * X * X * .3) * ss(9.4, 8.6, r); col = mix(col, (.865, .765, .735), crescent); col = mix(col, (.93, .85, .82), ss(-6.0, -7.4, Y) * ss(9.4, 8.6, r) * .8)
    dark = ss(3.1, 4.3, Y - .10 * X + .6 * np.sin(X * .5)); col = mix(col, (.145, .105, .185), dark); col = mix(col, (.30, .20, .33), ss(1.0, 1.8, X) * ss(5.0, 4.0, X) * ss(5.8, 5.0, Y) * ss(2.6, 3.6, Y) * .8); col = mix(col, (.13, .10, .17), ss(5.4, 6.2, X) * ss(1.8, 3.0, Y))
    pu = ss(1.06, .97, np.hypot((X - .4) / 2.95, (Y + .2) / 3.35)); col = mix(col, (.085, .065, .105), pu); col = mix(col, (.085, .05, .085), ss(9.55, 9.9, r))
    sp = ss(1.08, .94, np.hypot((X + 3.7 + .35 * (Y - 2.6)) / 1.9, (Y - 2.6) / 1.75)); col = mix(col, (1., .985, .985), sp); col = mix(col, (.97, .93, .93), ss(1.1, .9, np.hypot((X - 4.6) / 1.0, (Y + 5.4) / .7)) * .75)
    return np.where((x > 1.0)[..., None], np.clip(col, 0, 1), im)
E_ = iris(1024 if N_ > 1024 else 512)
if CLAY:
    cv2.imwrite(CLAY + '.base.png', (np.clip(A, 0, 1)[..., ::-1] * 255).astype('u1')); cv2.imwrite(CLAY + '.iris.png', (E_[..., ::-1] * 255).astype('u1'))
# ---------------------------------------------------------------- the file again
out = bytearray(); views, accs = [], []
def add(b, target=None): out.extend(b'\0' * (-len(out) % 4)); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), **({'target': target} if target else {}))); out.extend(b); return len(views) - 1
def put(v, kind, target, **k): v = np.ascontiguousarray(v); accs.append(dict(bufferView=add(v.tobytes(), target), componentType={'f4': 5126, 'u1': 5121, 'u2': 5123, 'u4': 5125}[v.dtype.str[1:]], count=len(v), type=kind, **k)); return len(accs) - 1
remap = {}
def keep(i):
    if i not in remap: a = dict(J['accessors'][i]); v = J['bufferViews'][a['bufferView']]; a['bufferView'] = add(acc(i).tobytes(), v.get('target')); a.pop('byteOffset', None); accs.append(a); remap[i] = len(accs) - 1
    return remap[i]
def png(a): f = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f, 'PNG'); return f.getvalue()
new = {}; src = lambda t: J['textures'][t['index']]['source']
for m in J['materials']:
    if m['name'] == 'calle_cabeza': new[src(m['pbrMetallicRoughness']['baseColorTexture'])] = png(A); new[src(m['pbrMetallicRoughness']['metallicRoughnessTexture'])] = png(cv2.resize(O.astype('f4'), (N_ // 2, N_ // 2), interpolation=cv2.INTER_AREA)); new[src(m['normalTexture'])] = png(np.ones((16, 16, 3), 'f4') * (.5, .5, 1.))
    if m['name'] == 'calle_ojos': new[src(m['pbrMetallicRoughness']['baseColorTexture'])] = png(E_)
for q in J['meshes'][0]['primitives']:
    name = J['materials'][q['material']]['name']
    if name not in ('calle_cabeza', 'calle_ojos'): q['attributes'] = {k: keep(v) for k, v in q['attributes'].items()}; q['indices'] = keep(q['indices']); continue
    P, N, U, W, F = HEAD if name == 'calle_cabeza' else EYES; k = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, k, 1); ww = ww / ww.sum(1, keepdims=True); P = P.astype('f4')
    q['attributes'] = dict(POSITION=put(P, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=put(N.astype('f4'), 'VEC3', 34962), TEXCOORD_0=put(np.asarray(U).astype('f4'), 'VEC2', 34962), JOINTS_0=put(k.astype('u1'), 'VEC4', 34962), WEIGHTS_0=put(ww.astype('f4'), 'VEC4', 34962)); q['indices'] = put(F.astype('u2' if len(P) < 65535 else 'u4').ravel(), 'SCALAR', 34963)
for s in J['skins']: s['inverseBindMatrices'] = keep(s['inverseBindMatrices'])
for i, im in enumerate(J['images']):
    v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); b = new.get(i) or BIN[o:o + v['byteLength']]; im['mimeType'] = 'image/png' if i in new else im['mimeType']; im['bufferView'] = add(b)
J['accessors'], J['bufferViews'], J['buffers'] = accs, views, [dict(byteLength=len(out))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.extend(b'\0' * (-len(out) % 4)); open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out); print('written', OUT, os.path.getsize(OUT) // 1024, 'KB')
