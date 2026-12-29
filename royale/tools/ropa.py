"""The clothes of the drawing she was given, modelled over her body: leather jacket with collar, lapels, zips, pins and spikes; torn shirt; tartan skirt with pleats; two belts with chains and safety pins; choker, wrist bands, mitts; fishnets with holes; laced boots.
python3 royale/tools/ropa.py in.glb out.glb [fine 0/1] [size of the picture 2048]
How: her body becomes a field of distances, every piece of cloth is a skin at its own distance of it (so it falls over her as cloth does, bridging the hollows), folded, cut to its pattern, thinned by Blender and baked by Cycles; hardware is built part by part and laid on it.
in.glb: her with the old dress (used as the shape of the waist, then taken off). Needs bpy, scikit-image, scipy, trimesh, embreex, cairocffi."""
import os, sys
_a = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); IN, DST = _a[1:3]; FINE = int(_a[3]) if len(_a) > 3 else 1; N_ = int(_a[4]) if len(_a) > 4 else 2048
sys.argv = ['x', IN, DST]; _s = open(HERE + '/esculpe.py').read(); exec(_s[:_s.index('new = {}; pics = {}; shown = []')])      # its mesh, bake and file tools
sys.argv = _a; FINE = int(_a[3]) if len(_a) > 3 else 1; N_ = int(_a[4]) if len(_a) > 4 else 2048; import math, cairocffi as ca, trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; from skimage.measure import marching_cubes; from scipy import ndimage as ND; from scipy.spatial import cKDTree
bones = list(joint); bone = bones.index; NB = len(S['joints']); prim = {J['materials'][q['material']]['name']: q for q in J['meshes'][0]['primitives']}; Q = {k: load(prim[k]) for k in ('calle_piel', 'calle_piel_piernas', 'calle_vestido')}
X = lambda cx: (cx - 650) * .000393 * .83; Y = lambda cy: 1.4734 - cy * .000393      # from the drawing (torso at 1300 wide) to metres of her
def merge(*m): k = np.cumsum([0] + [len(a.P) for a in m]); return Mesh(np.concatenate([a.P for a in m]), np.concatenate([a.W for a in m]), np.concatenate([a.F + b for a, b in zip(m, k)]), np.concatenate([a.U for a in m]))
body = merge(Q['calle_piel'], Q['calle_piel_piernas']); dress = Q['calle_vestido']; nd = dress.normals(); keepd = (dress.P[:, 1] > .74) & (dress.P[:, 1] < 1.30)
# ---------------------------------------------------------------- the field
h = .003; lo = np.array([-.375, .70, -.19]); hi = np.array([.375, 1.47, .21]); GN = ((hi - lo) / h).astype(int) + 1; grid = np.stack(np.meshgrid(*[lo[i] + h * np.arange(GN[i]) for i in range(3)], indexing='ij'), -1).astype('f4')
def disc(c, n, r): n = unit(np.array(n, float)); t = unit(np.cross(n, [.3, .5, .8])); w = np.cross(n, t); g = np.arange(-r, r, .003); A, B = np.meshgrid(g, g); m = A ** 2 + B ** 2 < r * r; return np.array(c) + A[m][:, None] * t + B[m][:, None] * w
dense = dress.finer(False); dn_ = dense.normals(); kd = (dense.P[:, 1] > .74) & (dense.P[:, 1] < 1.30); fine_ = body.finer(False).finer(False); IS_ARM = fine_.W[:, [k for k, b in enumerate(bones) if any(q in b for q in ('LeftArm', 'RightArm', 'ForeArm', 'Hand'))]].sum(1); ball_ = np.hypot(*np.mgrid[-9:10, -9:10]) <= 9
plug = [disc(joint[q + 'Arm'] + (joint[q + 'ForeArm'] - joint[q + 'Arm']) * .02 + [0, -.012, 0], unit(joint[q + 'ForeArm'] - joint[q + 'Arm']) + [.9 if q == 'Left' else -.9, 0, 0], .058) for q in ('Left', 'Right')]
def field_of(cloud, wide_):      # distance to a body, < 0 in it; slice by slice the outline is closed where dress and skin leave gaps
    d = cKDTree(cloud).query(grid.reshape(-1, 3), distance_upper_bound=.05, workers=-1)[0]; d[~np.isfinite(d)] = .05; d = d.reshape(GN); m_ = d < .0065; full = np.zeros_like(m_)
    for j in range(GN[1]):
        q_ = ND.binary_fill_holes(m_[:, j]); full[:, j] = q_ | ND.binary_fill_holes(ND.binary_closing(np.pad(m_[:, j], 12), ball_)[12:-12, 12:-12]) if wide_ else q_
        if wide_ and .955 < lo[1] + j * h < 1.27:      # the waist was only the dress, cut open at a side: its outline is taken round
            pts = np.argwhere(m_[:, j])[:, ::-1].astype('i4'); im_ = np.zeros(full[:, j].shape, 'u1'); cv2.fillConvexPoly(im_, cv2.convexHull(pts), 1); full[:, j] |= im_ > 0
    out_ = ~(m_ | full); return np.where(out_, np.maximum(np.minimum(d, ND.distance_transform_edt(out_) * h + .0050), .0065), .0065 - ND.distance_transform_edt(~out_) * h).astype('f4')
FD = field_of(np.concatenate([fine_.P[IS_ARM < .5], (dense.P - dn_ * .0035)[kd], disc([0, 1.402, -.005], [0, 1, 0], .046), disc([0, .72, 0], [0, 1, 0], .20)] + plug), True); FA = field_of(np.concatenate([fine_.P[IS_ARM > .35]] + plug), False); print('fields', GN, flush=True)
def skin(dist, soft, extra=None, of=None): f = ND.gaussian_filter(FD if of is None else of, soft); f = f if extra is None else f - extra(grid); V, F, _, _ = marching_cubes(f, dist); return V * h + lo, F.astype('i8')
def cut(P, F, g):      # what is on the wrong side goes; the edge is exact
    k = g > 0; P, g = list(P), list(g); made = {}; out = []
    def on(i, j):
        q = (min(i, j), max(i, j))
        if q not in made: t = np.clip(g[i] / (g[i] - g[j]), .02, .98); made[q] = len(P); P.append(P[i] + (P[j] - P[i]) * t); g.append(0.)
        return made[q]
    s = k[F]; c = s.sum(1); out = [F[c == 3]]; more = []
    for t, q in zip(F[(c == 1) | (c == 2)], s[(c == 1) | (c == 2)]):
        r = next(i for i in range(3) if q[i] != q[i - 1] and q[i] != q[(i + 1) % 3]); a, b, e = t[r], t[(r + 1) % 3], t[(r + 2) % 3]; ab, ae = on(a, b), on(a, e); more += [(a, ab, ae)] if q[r] else [(ab, b, e), (ab, e, ae)]
    F = np.concatenate(out + ([np.array(more)] if more else [])); u, i = np.unique(F, return_inverse=True); return np.array(P)[u], i.reshape(-1, 3)
def big(P, F):      # the largest piece
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(P),) * 2), directed=False); k = l[F[:, 0]] == np.bincount(l[F[:, 0]]).argmax(); u, i = np.unique(F[k], return_inverse=True); return P[u], i.reshape(-1, 3)
bare = lambda P, F: Mesh(np.asarray(P, 'f8'), np.zeros((len(P), 1), 'f4'), np.asarray(F, 'i8'), np.zeros((len(F), 3, 2)))
def thin(P, F, want):      # Blender's decimate keeps what turns and drops what is flat
    s = setup(); ob = blender(bare(P, F), 't'); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1., want / len(F)); m.use_collapse_triangulate = True; e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.zeros(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', V); V = V.reshape(-1, 3); e.calc_loop_triangles(); T = np.zeros(len(e.loop_triangles) * 3, 'i4'); e.loop_triangles.foreach_get('vertices', T); return np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('f8'), T.reshape(-1, 3).astype('i8')
src_P = np.concatenate([body.P, dress.P[keepd]]); src_W = np.concatenate([body.W, dress.W[keepd]]); tree = cKDTree(src_P)
def weigh(P, k=8, only=None, calm=True):      # how each point follows the bones: as the body under it
    T, W = (tree, src_W) if only is None else (cKDTree(src_P[only]), src_W[only]); d, i = T.query(P, k=k); w = 1 / np.maximum(d, 1e-3) ** 2; w /= w.sum(1, keepdims=True); W = (W[i] * w[..., None]).sum(1)
    for b, to in ((b, to) for b in range(NB) for key, to in (('skirt_', 'Hips'), ('soft_breast', 'Spine2'), ('soft_thigh_L', 'LeftUpLeg'), ('soft_thigh_R', 'RightUpLeg'), ('soft_glute', 'Hips'), ('hairlong', 'Spine2'), ('hair_', 'Head'), ('face_', 'Head')) if calm and key in bones[b]): W[:, bone(to)] += W[:, b]; W[:, b] = 0
    return W / np.maximum(W.sum(1, keepdims=True), 1e-6)
arm = lambda P, o, frm='Arm', to='ForeArm': (lambda A, B: ((P - A) @ (B - A) / ((B - A) @ (B - A)), np.linalg.norm(P - A - np.outer(np.clip((P - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1), B - A), axis=1)))(joint[('Left' if o > 0 else 'Right') + frm], joint[('Left' if o > 0 else 'Right') + to])
# ---------------------------------------------------------------- the picture: a sheet in thirds of its own
SK, JT, JL, JR, TE, BS, BF, ART = (0, 1536, 2048, 512), (0, 0, 1024, 640), (1024, 0, 512, 640), (1536, 0, 512, 640), (0, 640, 640, 560), (640, 640, 640, 560), (1280, 640, 768, 560), (0, 1200, 2048, 336)      # skirt, jacket trunk, sleeves, shirt, boot shaft, boot foot, small drawings
uvbox = lambda b, u, v: np.stack([(b[0] + 6 + np.clip(u, 0, 1) * (b[2] - 12)) / 2048, (b[1] + 6 + np.clip(v, 0, 1) * (b[3] - 12)) / 2048], -1)
def around(P, F, c, axis, front):      # angle round an axis for every corner, without tearing triangles at the back
    a = np.arctan2((P - c) @ front, (P - c) @ np.cross(axis, front)); a = a[F]; a = np.where(a - a[:, :1] > np.pi, a - 2 * np.pi, np.where(a - a[:, :1] < -np.pi, a + 2 * np.pi, a)); return a
shells = []; bits = []      # baked skins (light, heavy, uv); hardware
def both_ways(a): return a
wild = lambda P, k, s=0: noise(P + s * 7.3, k)
# ---- jacket
gx_, gy_, gz_ = grid[..., 0], grid[..., 1], grid[..., 2]; boxy = (np.sqrt((gx_ / .150) ** 2 + ((gz_ - .004) / np.where(gz_ > .004, .112, .106)) ** 2) - 1) * .118; boxy = np.maximum(boxy, np.maximum(gy_ - 1.255, .99 - gy_)); k_ = .035; t_ = np.clip(.5 + .5 * (boxy + .0165 - FD) / k_, 0, 1); FJ = (boxy + .0165) * (1 - t_) + FD * t_ - k_ * t_ * (1 - t_)      # it hangs straight from the chest instead of following the waist
def folds(P):      # leather bends in few, long, sharp folds: across the elbow, out of the armpit, at the waist
    v = np.zeros(len(P))
    for o in (1, -1):
        t, r = arm(P, o); tf, rf = arm(P, o, 'ForeArm', 'Hand'); m = ss(.085, .070, np.minimum(r, rf)) * ss(.06, .30, np.where(tf > 0, 1., t)) * (P[:, 0] * o > .10); s = np.where((tf > 0) & (rf < r), 1 + tf * .95, t); side = 'Left' if o > 0 else 'Right'; ax_ = unit(joint[side + 'Hand'] - joint[side + 'Arm']); f0 = unit(np.array([0, 0, 1.]) - ax_ * ax_[2]); s0 = np.cross(ax_, f0); c0 = P - joint[side + 'Arm'] - np.outer((P - joint[side + 'Arm']) @ ax_, ax_); az = np.arctan2(c0 @ s0, c0 @ f0); q = s * 9 + 1.5 * np.sin(az + .6) + .9 * np.sin(2 * az + s * 5) + 1.7 * wild(P, 10, o); w = np.abs(np.sin(q)); v += m * (.0044 * (1 - w) ** 2.4 - .0010) * (.35 + .9 * np.exp(-((s - 1.0) / .30) ** 2)) + m * .0010 * wild(P, 26, 5)
    x, y = np.abs(P[:, 0]), P[:, 1]; tr = ss(.17, .145, x); q = (x * 36 + (y - 1.2) * 26) + 1.8 * wild(P, 8); v += tr * (.0034 * (1 - np.abs(np.sin(q))) ** 1.6 - .0012) * (ss(1.18, 1.05, y) + .55 * ss(1.24, 1.32, y) * ss(.06, .12, x) + .25) * ss(1.37, 1.33, y); return v + .0006 * wild(P, 60, 9)
def trunk_cut(P):
    x, y, z = P.T; r = np.linalg.norm(P[:, [0, 2]] - [0, -.012], axis=1); ang = np.arctan2(np.abs(x), z + .005); open_ = np.interp(y, [1.00, 1.08, 1.18, 1.26, 1.33, 1.38], [.72, .62, .50, .46, .47, .58]); return np.minimum.reduce([(ang - open_) * .10, y - (1.018 - .010 * np.cos(np.arctan2(x, z))), np.where(y > 1.33, r - .074, 1), np.where((np.abs(x) > .125) & (y > 1.275) & (np.where(x > 0, arm(P, 1)[1], arm(P, -1)[1]) < .085), (.13 - np.where(x > 0, arm(P, 1)[0], arm(P, -1)[0])) * .24, 1)])
AP, AF = skin(.0165, 2.6, of=FJ); AP, AF = cut(AP, AF, trunk_cut(AP)); AP, AF = big(AP, AF); AP = AP + bare(AP, AF).normals() * folds(AP)[:, None]
KP, KF = skin(.0150, 2.2, of=FA); tf = np.stack([arm(KP, np.where(KP[:, 0] > 0, 1, -1)[0] * 0 + o, 'ForeArm', 'Hand')[0] for o in (1, -1)]); tf = np.where(KP[:, 0] > 0, tf[0], tf[1]); ta = np.where(KP[:, 0] > 0, arm(KP, 1)[0], arm(KP, -1)[0]); KP, KF = cut(KP, KF, np.minimum((.40 - tf) * .24, (ta + .06) * .24)); keep_ = []
for o in (1, -1): k = (KP[KF].mean(1)[:, 0] * o > 0); u_, i_ = np.unique(KF[k], return_inverse=True); keep_.append(big(KP[u_], i_.reshape(-1, 3)))
KP, KF = np.concatenate([q[0] for q in keep_]), np.concatenate([keep_[0][1], keep_[1][1] + len(keep_[0][0])]); KP = KP + bare(KP, KF).normals() * folds(KP)[:, None]; NTR = len(AF); JP, JF = np.concatenate([AP, KP]), np.concatenate([AF, KF + len(AP)]); print('jacket', len(JF), flush=True)
def jacket_uv(P, F):
    c = P[F].mean(1); u = np.zeros((len(F), 3, 2)); part = np.zeros(len(F), int)
    for o in (1, -1): t, r = arm(c, o); part[(c[:, 0] * o > 0) & (r < .10) & (t > -.075) & (np.abs(c[:, 0]) > .118) & (cKDTree(KP).query(c)[0] < cKDTree(AP).query(c)[0])] = o
    k = part == 0; a = around(P, F[k], np.array([0, 0, -.01]), np.array([0, 1., 0]), np.array([1., 0, 0])); a = a - np.pi / 2; a = (a + np.pi) % (2 * np.pi) ; b = a[:, :1]; a = np.where(a - b > np.pi, a - 2 * np.pi, np.where(a - b < -np.pi, a + 2 * np.pi, a)); u[k] = uvbox(JT, 1 - a / (2 * np.pi), (1.42 - P[F[k]][..., 1]) / .42)
    for o, B in ((1, JL), (-1, JR)):
        k = part == o; A, E, W = (joint[('Left' if o > 0 else 'Right') + q] for q in ('Arm', 'ForeArm', 'Hand')); ax = unit(W - A); fr = unit(np.array([0, 0, 1.]) - ax * ax[2]); a = around(P, F[k], .5 * (A + E), ax, fr); t = ((P[F[k]] - A) @ ax) / .40 + .05; u[k] = uvbox(B, .5 + a / (2 * np.pi) * .92, .06 + t * .9)
    return u
def shell(P, F, want, uv, box, only=None):
    LP, LF = thin(P, F, want); shells.append((Mesh(LP, weigh(LP, only=only), LF, uv(LP, LF)), bare(P, F))); print(box, len(F), '->', len(LF), flush=True); return LP, LF
JLP, JLF = shell(JP, JF, 7000 if FINE else 3600, jacket_uv, 'jacket'); on_jacket = RayMeshIntersector(trimesh.Trimesh(JLP, JLF, process=False))
# ---- shirt
TP, TF = skin(.0075, 3.6); rag = lambda x: .006 * np.sin(x * 260) * np.abs(np.sin(x * 97)) + .007 * np.sign(np.sin(x * 143)) * np.abs(np.sin(x * 61)) + .004 * np.sin(x * 610)
def shirt_cut(P): x, y, z = P.T; hem = 1.071 + rag(x) + .014 * np.sin(x * 11 + 1); neck = 1.352 + 6.5 * x * x + .5 * rag(x * .8 + .3); hole = np.minimum(np.hypot((x + .040) * .55, (y - 1.345 + .5 * (x + .04)) * 2.2) - .0065, np.hypot((x + .052) * .6, (y - 1.088) * 1.8) - .0062); return np.minimum.reduce([y - hem, neck - y, .128 - np.abs(x), z - .012, hole])
TP, TF = cut(TP, TF, shirt_cut(TP)); TP, TF = big(TP, TF); x, y = TP[:, 0], TP[:, 1]; TP = TP + bare(TP, TF).normals() * (.0028 * (1 - np.abs(np.sin((x * 30 + (1.36 - y) * np.sign(x) * 22) + 1.6 * wild(TP, 9)))) ** 1.5 * ss(1.33, 1.10, y) + .0022 * (1 - np.abs(np.sin((1.40 - y - 3.5 * x * x) * 90))) ** 2 * ss(1.27, 1.33, y))[:, None]
SHIRT = ((-.128, .128), (1.40, 1.05)); shirt_uv = lambda P, F: uvbox(TE, (P[F][..., 0] - SHIRT[0][0]) / .256, (1.40 - P[F][..., 1]) / .35); TLP, TLF = shell(TP, TF, 2600 if FINE else 1400, shirt_uv, 'shirt')
# the strip of belly between shirt and belt: the dress was her waist until now
BP, BF_ = skin(.0025, 2.0); g = np.minimum(1.115 - BP[:, 1], BP[:, 1] - .985); BP, BF_ = cut(BP, BF_, np.minimum(g, .17 - np.abs(BP[:, 0]))); BP, BF_ = big(BP, BF_); y = BP[:, 1]; BP = BP + bare(BP, BF_).normals() * (-.0034 * np.exp(-((BP[:, 0] / .0055) ** 2 + ((y - 1.058) / .0075) ** 2)) * (BP[:, 2] > 0))[:, None]; BP, BF_ = thin(BP, BF_, 1600 if FINE else 800); BELLY = Mesh(BP, weigh(BP), BF_, np.zeros((len(BF_), 3, 2)))
# ---------------------------------------------------------------- hardware: parts with a place on the sheet of drawings
RL = None; CELL = {}      # name: x, y, w, h on the sheet
def cell(n, x, y, w, h): CELL[n] = (x, y, w, h); return n
for k, n in enumerate(('leather', 'edge', 'silver', 'steel', 'gold', 'dark', 'lace', 'sole')): cell(n, k * 32, 1200, 32, 32)
cell('zip', 0, 1240, 1024, 24); cell('belt1', 0, 1270, 1024, 56); cell('belt2', 0, 1330, 1024, 60); cell('strap', 0, 1394, 512, 40); cell('hang', 520, 1394, 256, 48); [cell(f'pin{k}', 1040 + k * 72, 1204, 64, 64) for k in range(8)]; [cell(f'patch{k}', 1040 + k * 104, 1276, 96, 96) for k in range(4)]; cell('pocket', 1460, 1276, 112, 112); cell('cuff', 0, 1440, 512, 48); cell('lapel', 1580, 1204, 200, 320); cell('collar', 1040, 1380, 400, 70); cell('yoke', 1790, 1204, 240, 90)
def at(n, u=.5, v=.5): x, y, w, h_ = CELL[n]; p = 2.; return np.stack(np.broadcast_arrays((x + p + np.clip(u, 0, 1) * (w - 2 * p)) / 2048, (y + p + np.clip(v, 0, 1) * (h_ - 2 * p)) / 2048), -1)
def bit(P, F, uv, W, N=None): P = np.asarray(P, 'f8'); F = np.asarray(F, 'i8'); bits.append((P, normals_of(P, F) if N is None else N, np.broadcast_to(uv, (len(P), 2)).copy(), np.broadcast_to(W, (len(P), NB)).copy(), F))
def normals_of(P, F): k = np.round(P / 2e-5).astype('i8'); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); m = np.zeros((inv.max() + 1, 3)); [np.add.at(m, inv[F[:, i]], f) for i in range(3)]; return unit(m)[inv]
def grid_bit(R, n, u=(0, 1), v=(0, 1), W=None, flip=False, uv=None):      # rows of points become a sheet
    P = np.stack(R); r, c = P.shape[:2]; i = np.arange(r * c).reshape(r, c); a, b, d, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); F = np.concatenate([np.stack([a, d, b], 1), np.stack([b, d, e], 1)]); F = F[:, ::-1] if flip else F; U, V = np.meshgrid(np.linspace(*u, c), np.linspace(*v, r)); P = P.reshape(-1, 3); bit(P, F, at(n, U, V).reshape(-1, 2) if uv is None else uv, weigh(P) if W is None else W)
def tube(path, r, n, sides=6, closed=False, W=None, flat=1., up=None):      # a wire
    p = np.asarray(path, 'f8'); m = len(p); t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else unit(np.gradient(p, axis=0)); u0 = np.array(up if up is not None else [0, 0, 1.]) if up is not None or abs(t[0][2]) < .8 else np.array([1., 0, 0]); a = unit(np.cross(t, u0)); b = np.cross(t, a); an = np.arange(sides) * 2 * np.pi / sides; r = np.broadcast_to(r, (m,)); R = p[:, None] + (a[:, None] * np.cos(an)[None, :, None] * flat + b[:, None] * np.sin(an)[None, :, None]) * r[:, None, None]; P = R.reshape(-1, 3); i = np.arange(m * sides).reshape(m, sides); j = np.roll(i, -1, 0) if closed else i[1:]; i0 = i if closed else i[:-1]; k0, k1 = np.roll(i0, -1, 1), np.roll(j, -1, 1); F = np.concatenate([np.stack([i0.ravel(), j.ravel(), k0.ravel()], 1), np.stack([k0.ravel(), j.ravel(), k1.ravel()], 1)])
    N = ((R - p[:, None]) / np.maximum(r, 1e-6)[:, None, None]).reshape(-1, 3); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if (fn * N[F[:, 0]]).sum() > 0 else F[:, ::-1]; bit(P, F, at(n), weigh(P) if W is None else W, unit(N))
def turned(c, n, prof, name, sides=10, W=None, uv=None):      # a spike, a stud, a badge: (radius, height) turned about the direction n
    n = unit(np.asarray(n, 'f8')); a = unit(np.cross(n, [.21, .93, .31])); b = np.cross(n, a); an = np.arange(sides) * 2 * np.pi / sides; P = [np.asarray(c) + n * h_ + (a * np.cos(q) + b * np.sin(q)) * r for r, h_ in prof for q in an]; i = np.arange(len(P)).reshape(-1, sides); x0, x1 = i[:-1], i[1:]; F = np.concatenate([np.stack([x0.ravel(), np.roll(x0, -1, 1).ravel(), x1.ravel()], 1), np.stack([np.roll(x0, -1, 1).ravel(), np.roll(x1, -1, 1).ravel(), x1.ravel()], 1)]); P = np.array(P); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-12; F = F[ok]; bit(P, F, at(name) if uv is None else uv(P, a, b), weigh(P[:1] * 0 + np.asarray(c)) if W is None else W)
spike = lambda c, n, r=.0042, L=.012, W=None: turned(c, n, [(r * 1.12, -.0006), (r * 1.12, .0008), (r * .92, .0016), (.0002, L)], 'silver', 8, W)
stud = lambda c, n, r=.0036, name='silver', W=None: turned(c, n, [(r, -.0005), (r * .92, .0010), (r * .55, .0020), (.0001, .0023)], name, 8, W)
ring = lambda c, n, r, w=.0011, name='silver', W=None, sides=5, m=16: (lambda a: tube(np.asarray(c) + r * (np.cos(np.arange(m) * 2 * np.pi / m)[:, None] * a[0] + np.sin(np.arange(m) * 2 * np.pi / m)[:, None] * a[1]), w, name, sides, True, W, up=n))((lambda n_: (unit(np.cross(n_, [.13, .97, .2])), np.cross(n_, unit(np.cross(n_, [.13, .97, .2])))))(unit(np.asarray(n, 'f8'))))
def drop(x, y, ray=on_jacket, lift=0., mesh=None, back=False):      # points of the drawing laid on the cloth, from the front
    x, y = np.broadcast_arrays(np.asarray(x, 'f8'), np.asarray(y, 'f8')); o = np.stack([x.ravel(), y.ravel(), np.full(x.size, -.3 if back else .3)], 1); d = np.tile([0, 0, 1. if back else -1.], (len(o), 1)); loc, i, t = ray.intersects_location(o, d, multiple_hits=False); P = np.full((len(o), 3), np.nan); N = np.tile([0, 0, 1.], (len(o), 1)); P[i] = loc; N[i] = ray.mesh.face_normals[t]
    bad = np.isnan(P[:, 0])
    if bad.any(): q = cKDTree(ray.mesh.vertices[:, :2]).query(o[bad][:, :2])[1]; P[bad] = np.stack([o[bad][:, 0], o[bad][:, 1], ray.mesh.vertices[q][:, 2]], 1)
    return (P + N * np.asarray(lift).reshape(-1, 1) if np.ndim(lift) else P + N * lift).reshape(x.shape + (3,)), N.reshape(x.shape + (3,))
def edge_of(P, F): e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); u, i, c = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True); return e[i[c == 1]]
def hem(P, F, t=.0036, name='edge', pick=None):      # cloth has a thickness: its open edges turn in
    e = edge_of(P, F); e = e if pick is None else e[pick(P[e].mean(1))]; n = normals_of(P, F); a, b = e.T; q = P - n * t; V = np.concatenate([P[a], P[b], q[a], q[b]]); k = len(e); i = np.arange(k); T = np.concatenate([np.stack([i + k, i, i + 2 * k], 1), np.stack([i + k, i + 2 * k, i + 3 * k], 1)]); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); o = V[T].mean(1) - P.mean(0); bit(V, T, at(name), weigh(V))
hem(JLP, JLF, .0040)
def smooth_line(p, n): from scipy.interpolate import splprep, splev; q, _ = splprep(np.array(p, float).T, s=0, k=min(3, len(p) - 1)); return np.stack(splev(np.linspace(0, 1, n), q), 1)
def ribbon(line, w, n, lift=.0012, ray=on_jacket, u=(0, 1), bulge=.0008, rows=3):      # a zip, a strap: a band that follows a line of the drawing
    p = smooth_line(line, max(6, int(np.linalg.norm(np.diff(np.array(line), axis=0), axis=1).sum() / .010))); t = unit(np.gradient(p, axis=0)); s = np.stack([-t[:, 1], t[:, 0]], 1); R = [drop(*(p + s * q * w).T, ray, lift + bulge * (1 - (2 * q) ** 2))[0] for q in np.linspace(-.5, .5, rows)]; grid_bit(R, n, u, flip=True)
xy = lambda *c: [(X(a), Y(b)) for a, b in c]
_v = JLP[(JLP[:, 2] > .03) & (np.abs(JLP[:, 0]) < .13)]; XO = lambda y, o: float(np.interp(y, _yb, _xo[o]))      # where the jacket opens
_yb = np.arange(1.03, 1.40, .01); _xo = {o: ND.gaussian_filter1d(np.array([np.abs(_v[(np.abs(_v[:, 1] - q) < .012) & (_v[:, 0] * o > 0)][:, 0]).min() if ((np.abs(_v[:, 1] - q) < .012) & (_v[:, 0] * o > 0)).any() else .07 for q in _yb]), 1.5) for o in (1, -1)}; PLATES = {}
def plate(poly, n, lift, ray=on_jacket, m=18, puff=.0016, t=.0030, turn=False):      # lapel, collar flap, pocket: a piece of leather cut to a shape and laid on
    poly = np.array(poly); a, b = poly.min(0), poly.max(0); PLATES.setdefault(n, [(((b[0] - q[0]) if turn else (q[0] - a[0])) / (b[0] - a[0]), (b[1] - q[1]) / (b[1] - a[1])) for q in poly]); gx, gy = np.meshgrid(np.linspace(a[0], b[0], m), np.linspace(b[1], a[1], m)); q = np.stack([gx.ravel(), gy.ravel()], 1); i = np.arange(m * m).reshape(m, m); f = np.concatenate([np.stack([i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[:-1, 1:].ravel()], 1), np.stack([i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel()], 1)]); e = np.roll(poly, -1, 0) - poly; d_ = np.full(len(q), 1e9); ins = np.zeros(len(q), bool)
    def dist(q):
        d_ = np.full(len(q), 1e9); ins = np.zeros(len(q), bool)
        for A, E in zip(poly, e): s = np.clip(((q - A) @ E) / (E @ E), 0, 1); d_ = np.minimum(d_, np.linalg.norm(q - A - s[:, None] * E, axis=1)); B = A + E; ins ^= ((A[1] > q[:, 1]) != (B[1] > q[:, 1])) & (q[:, 0] < (B[0] - A[0]) * (q[:, 1] - A[1]) / ((B[1] - A[1]) or 1e-9) + A[0])
        return np.where(ins, d_, -d_)
    P, F = cut(np.concatenate([q, np.zeros((len(q), 1))], 1), f, dist(q)); w = dist(P[:, :2]); R, N = drop(P[:, 0], P[:, 1], ray, lift + puff * ss(0, .007, w)); uu = (P[:, 0] - a[0]) / (b[0] - a[0]); uv = at(n, 1 - uu if turn else uu, (b[1] - P[:, 1]) / (b[1] - a[1])); fn = np.cross(R[F[:, 1]] - R[F[:, 0]], R[F[:, 2]] - R[F[:, 0]]); F = F if (fn * N[F[:, 0]]).sum() > 0 else F[:, ::-1]; bit(R, F, uv, weigh(R)); hem(R, F, t + lift * .8)
    return RayMeshIntersector(trimesh.Trimesh(R, F, process=False)), poly
mir = lambda p: [(-x, y) for x, y in p]
for o in (-1, 1):      # lower flap, upper flap
    f = (lambda p: p) if o < 0 else mir; e_ = lambda y, d=0.: (o * (XO(y, o) + .0045 + d), y); w_ = lambda x, y: (o * x, y); low = [e_(1.378), w_(.094, 1.372), w_(.134, 1.330), w_(.104, 1.262), e_(1.186, .001), e_(1.23), e_(1.28), e_(1.33)]; rl, _ = plate(low, 'lapel', .0052, puff=.0026, m=22, turn=o > 0); ribbon([(q[0] + o * .0012, q[1]) for q in low[2:5]],   .0085, 'zip', .0072, rl, (0, .55)); top = [e_(1.412), w_(.092, 1.428), w_(.132, 1.386), w_(.086, 1.366), e_(1.372)]; rt, _ = plate(top, 'collar', .0100, m=18, turn=o > 0, puff=.003)
    for c in ((.090, 1.414), (.081, 1.404), (.103, 1.402), (.091, 1.388), (.117, 1.388)): (P, N) = drop(np.array([o * c[0]]), np.array([c[1]]), rt, .001); spike(P[0], N[0], .0040, .0105)
    for c, k in (((.120, 1.332), 'stud'), ((.096, 1.340), 'pin0' if o < 0 else 'pin4'), ((.088, 1.303), 'pin1' if o < 0 else 'pin5')) + ((((.109, 1.306), 'pin2'),) if o < 0 else ()):
        (P, N) = drop(np.array([o * c[0]]), np.array([c[1]]), rl, .0008)
        if k == 'stud': stud(P[0], N[0], .0046)
        else: r = .0112 if k in ('pin1', 'pin5', 'pin0') else .0085; turned(P[0], N[0], [(r, -.0005), (r, .0012), (r * .86, .0022), (r * .45, .0028), (.0001, .0030)], k, 16, None, lambda V, a, b, C=P[0], r=r, k=k: at(k, .5 + (V - C)[:, 0] / r / 2 * .98, .5 - (V - C)[:, 1] / r / 2 * .98))
def safety(a, b, s, ray=on_jacket, W=None, put=None):      # a safety pin from a to b, s: how far it gapes
    a, b = np.array(a), np.array(b); d = unit(b - a); n = np.array([-d[1], d[0]]); L = np.linalg.norm(b - a); e = [a + n * s, a + d * L * .5 + n * s, b - d * .003 + n * s, b + d * .001, b - d * .003 - n * s, a + d * L * .5 - n * s * .9, a - n * s * .9, a - d * .004, a - d * .001 + n * s * .6]; p = smooth_line(e, 26); P = drop(*p.T, ray, .0022)[0] if put is None else put(p); tube(P, .0009, 'silver', 5, W=W); h_ = np.stack([a - n * s - d * .004, a + d * .004, a + n * s - d * .004]); tube(drop(*smooth_line(h_, 6).T, ray, .0024)[0] if put is None else put(smooth_line(h_, 6)), .0022, 'silver', 5, W=W)
safety(*xy((262, 300), (346, 270)), .0036); safety(*xy((352, 660), (360, 786)), .0042); safety(*xy((450, 722), (356, 800)), .0042); safety(*xy((1012, 856), (1048, 930)), .0032)
for a, b in (((282, 470), (398, 626)), ((292, 684), (210, 900)), ((1010, 676), (1092, 904))): ribbon(xy(a, b), .0062, 'zip', .0014, u=(0, .24)); (P, N) = drop(*np.array(xy(a)).T, on_jacket, .003); ring(P[0], N[0], .0030, .0009); q = xy(a)[0]; ribbon([(q[0], q[1] + .002), (q[0] - .0006, q[1] - .022)], .0052, 'steel', .0034)
ribbon([(.098, 1.262), (.099, 1.20), (.101, 1.12), (.104, 1.026)], .0078, 'zip', .0020, u=(0, .75)); ribbon([(-XO(y, -1) - .0062, y) for y in (1.186, 1.14, 1.09, 1.03)], .0078, 'zip', .0020, u=(.4, .9)); q = (.104, 1.040); ribbon([(q[0], q[1] + .004), (q[0] + .0012, q[1] - .030)], .0074, 'steel', .0036)
for c, k, r in (((268, 596), 'pin3', .0110), ((1016, 502), 'pin6', .0125), ((1006, 278), 'pin7', .0085)): (P, N) = drop(*np.array(xy(c)).T, on_jacket, .0006); turned(P[0], N[0], [(r, -.0005), (r, .0012), (r * .86, .0022), (r * .45, .0028), (.0001, .0030)], k, 16, None, lambda V, a, b, C=P[0], r=r, k=k: at(k, .5 + (V - C)[:, 0] / r / 2 * .98, .5 - (V - C)[:, 1] / r / 2 * .98))
plate(xy((282, 832), (400, 868), (374, 938), (306, 958), (252, 906)), 'pocket', .0018, m=9, puff=.001); (P, N) = drop(*np.array(xy((308, 914))).T, on_jacket, .0036); stud(P[0], N[0], .0040)
# collar standing round the neck
def standing():
    R = []; a = np.linspace(-2.35, 2.35, 36)
    for q, (r, y, z) in enumerate(((.077, 1.372, .000), (.0755, 1.395, .000), (.0765, 1.420, .000), (.083, 1.4335, -.001), (.091, 1.424, -.002), (.0955, 1.404, -.002))): R.append(np.stack([np.sin(a) * r * 1.0, y - .020 * ss(1.1, 2.35, np.abs(a)) * (q < 6), -np.cos(a) * r * .92 - .016 + z], 1))
    grid_bit(R, 'collar', (0, 1), (.1, .9)); grid_bit([R[2] * 1, R[1] * [.965, 1, 1] + [0, 0, .002], R[0] * [.955, 1, 1] + [0, 0, .002]], 'edge')
standing()
# yokes with spikes on the shoulders, cuffs, patches
for o in (1, -1):
    s_ = np.linspace(0, 1, 9); A = np.array([o * .088, 1.42, -.012]); B = np.array([o * .176, 1.38, -.022]); L = A + (B - A) * s_[:, None]; ort = np.stack([L[:, 0], np.full(9, 1.6), L[:, 2]], 1); W_ = np.array([0, 0, 1.])
    down = lambda P, l: (lambda loc, i, t: (lambda R: (R.__setitem__(i, loc + on_jacket.mesh.face_normals[t] * l), R)[1])(P * [1, 0, 1] + [0, 1.38, 0]))(*on_jacket.intersects_location(P, np.tile([0, -1., 0], (len(P), 1)), multiple_hits=False)); R = [down(ort + W_ * w, .0030 if abs(w) < .015 else .0008) for w in (-.0175, -.012, 0, .012, .0175)]; grid_bit(R, 'yoke', flip=o < 0)
    for k in (2, 4, 6): c = R[2][k]; spike(c, [o * .25, 1, 0], .0058, .0195)
    sd = 'Left' if o > 0 else 'Right'; A, E, W = (joint[sd + q] for q in ('Arm', 'ForeArm', 'Hand')); ax = unit(W - E); t = ((JLP - E) @ ax) / np.linalg.norm(W - E); m = (t > .24) & (t < .42) & (JLP[:, 0] * o > .17); c0 = E + ax * np.linalg.norm(W - E) * .33; q = JLP[m] - c0; q -= np.outer(q @ ax, ax); mid = c0 + .5 * (q.max(0) + q.min(0)); fr = unit(np.array([0, 0, 1.]) - ax * ax[2]); sdv = np.cross(ax, fr); an = np.linspace(0, 2 * np.pi, 29); rf, rs_ = np.abs(q @ fr).max() + .0005, np.abs(q @ sdv).max() + .0005; R = [mid + ax * h_ + np.cos(an)[:, None] * fr * (rf + g_) + np.sin(an)[:, None] * sdv * (rs_ + g_) for h_, g_ in ((-.020, -.002), (-.021, .0045), (.0, .0062), (.024, .0060), (.027, .0035), (.026, -.0015), (.010, -.0030))]; grid_bit(R, 'cuff', flip=False); print('cuff', rf.round(3), rs_.round(3))
    ray = on_jacket; n0 = unit(np.cross(unit(E - A), fr)) ; n0 = n0 * np.sign(n0[0] * o)
    for k, (t, tilt) in enumerate(((.20, .10), (.40, -.06), (.60, .30))):
        c = A + (E - A) * t; n1 = unit(n0 + fr * .55); u = unit(E - A); v = np.cross(n1, u); g = np.linspace(-1, 1, 5); G1, G2 = np.meshgrid(g, g); w = .0155 if k != 2 else .016; q = c + (u * np.cos(tilt) + v * np.sin(tilt)) * G1[..., None] * w + (-u * np.sin(tilt) + v * np.cos(tilt)) * G2[..., None] * w; org = (q + n1 * .15).reshape(-1, 3); loc, i, tr = ray.intersects_location(org, np.tile(-n1, (25, 1)), multiple_hits=False)
        if len(i) < 25: continue
        P = np.zeros((25, 3)); P[i] = loc + ray.mesh.face_normals[tr] * .0016; P = P.reshape(5, 5, 3); name = ('patch0', 'patch1', 'patch2') if o < 0 else ('patch0', 'patch3', 'patch1'); f_ = np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]) @ n1 > 0; grid_bit(list(P), name[k], flip=f_)
# ---------------------------------------------------------------- rings about the body: choker, belts
radial = RayMeshIntersector(trimesh.Trimesh(*skin(.0040, 3.0), process=False))
def loop(y, n, lift, tilt=0., c=(0, -.008), smooth_=2.5):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); d = np.stack([np.sin(a), np.zeros(n), np.cos(a)], 1); o = np.stack([np.full(n, c[0]), y + tilt * np.sin(a) * .16, np.full(n, c[1])], 1); r = np.full(n, 9.); loc, i, t = radial.intersects_location(o, d, multiple_hits=True); np.minimum.at(r, i, np.linalg.norm(loc - o[i], axis=1)); r = np.where(r > 1, np.median(r[r < 1]), r); r = ND.gaussian_filter1d(np.maximum(r, ND.gaussian_filter1d(r, 3, mode='wrap')), smooth_, mode='wrap'); return o + d * (r + lift)[:, None], d
hips = lambda P: (lambda W: W)(np.eye(NB, dtype='f4')[bone('Hips')][None].repeat(len(P), 0))
def over_skirt(y, lift, tilt, n=60):      # a loop that lies on the pleats
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); yy = y + tilt * np.sin(a) * .16; T = np.linspace(0, .5, 26); RR = np.stack([np.linalg.norm((skirt_ring(t) - O)[:, [0, 2]], axis=1) for t in T]); RR = np.stack([ND.gaussian_filter1d(ND.maximum_filter1d(q, per, mode='wrap'), per * .6, mode='wrap') for q in RR]); q = np.clip((1.036 - yy) / .330, 0, .5) / .5 * 25; k = a / (2 * np.pi) * na; r = ND.map_coordinates(np.concatenate([RR, RR[:, :2]], 1), [q, k], order=1, mode='nearest'); return np.stack([np.sin(a) * (r + lift), yy, np.cos(a) * (r + lift) - .008], 1), np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
def belt(y, w, lift, tilt, name, n=60, W=None):
    R = []; loop_ = over_skirt; c_ = lambda p: np.concatenate([p, p[:1]])
    for dy, g_ in ((w * .5, -.0022), (w * .5, .0012), (w * .25, .0022), (-w * .25, .0022), (-w * .5, .0012), (-w * .5, -.0022)): p, d_ = loop_(y + dy, lift + g_, tilt, n); R.append(c_(p))
    m = .5 * (R[2] + R[3]); grid_bit(R, name, (0, 1), (0, 1), None if W is None else W(np.stack(R).reshape(-1, 3))); return m, c_(d_)
def buckle(P, d, hgt, wid, W, name='silver', prongs=2):      # frame and tongue on the front of a belt; P, d: place and outward direction
    t = unit(np.cross([0, 1., 0], d)); u = np.cross(d, t); q = np.linspace(0, 2 * np.pi, 21)[:-1]; e = .42; fx = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e * wid; fy = np.sign(np.sin(q)) * np.abs(np.sin(q)) ** e * hgt; tube(P + d * .0045 + np.outer(fx, t) + np.outer(fy, u), .0024, name, 6, True, W, up=d)
    for k in range(prongs): v = (k - (prongs - 1) / 2) * hgt * .85; tube([P + d * .0058 - t * wid + u * v, P + d * .0066 - t * wid * .4 + u * v, P + d * .0052 + t * wid * .15 + u * v], .0015, name, 5, False, W)
SB = {k: bone(k) for k in bones if k.startswith('skirt_')}; YS = [.94, .85, .76, .672]; ANG = [np.arctan2(joint[f'skirt_{k:02d}'][0], joint[f'skirt_{k:02d}'][2] + .015) for k in range(8)]
def swing(P):      # the skirt hangs from its own bones, four rows of eight; over the hips it belongs to them
    W = np.zeros((len(P), NB), 'f4'); a = np.arctan2(P[:, 0], P[:, 2] + .015); y = P[:, 1]; o = np.argsort(ANG); A = np.array(ANG)[o]; A2 = np.concatenate([[A[-1] - 2 * np.pi], A, [A[0] + 2 * np.pi]]); ID = np.concatenate([[o[-1]], o, [o[0]]]); j = np.clip(np.searchsorted(A2, a) - 1, 0, 8); f = (a - A2[j]) / (A2[j + 1] - A2[j]); r = np.interp(-y, [-v for v in YS], [0, 1, 2, 3]); r0 = np.clip(np.floor(r).astype(int), 0, 2); g_ = r - r0; top = ss(.930, .985, y)
    for q, wa in ((j, 1 - f), (j + 1, f)):
        for rr, wr in ((r0, 1 - g_), (r0 + 1, g_)): np.add.at(W, (np.arange(len(P)), [bone(f'skirt_{int(b) * 8 + int(c):02d}') for b, c in zip(rr, ID[q])]), (wa * wr * (1 - top)).astype('f4'))
    W[:, bone('Hips')] += top; return W
# ---- skirt
PL = 18; per = 8 if FINE else 5; na = PL * per; ys = np.linspace(0, 1, 11 if FINE else 7); base_, dirs = loop(1.030, na, .004); hipr, _ = loop(.925, na, .0075); a = np.linspace(0, 2 * np.pi, na, endpoint=False); ph = (np.arange(na) % per) / per; O = np.array([0, 0, -.008]); r0 = np.linalg.norm((base_ - O)[:, [0, 2]], axis=1); r1 = np.linalg.norm((hipr - O)[:, [0, 2]], axis=1); r1 = np.maximum(r1, ND.gaussian_filter1d(r1, 6, mode='wrap')); rh = np.sqrt((.232 * np.sin(a)) ** 2 + (.200 * np.cos(a)) ** 2) * 1.0; knife = np.where(ph < .82, ph / .82, (1 - ph) / .18); wave = .5 * np.sin(a * 3 + .7) + .5 * np.sin(a * 5 + 2)
_ly = np.linspace(.872, 1.034, 12); _lr = ND.gaussian_filter1d(np.stack([np.linalg.norm((loop(q, na, .0055)[0] - O)[:, [0, 2]], axis=1) for q in _ly]), 1., axis=0)      # her own outline, row by row: the cloth never goes into it
def body_r(y): k = np.clip((y - _ly[0]) / (_ly[1] - _ly[0]), 0, 11); i = min(int(k), 10); f = k - i; return _lr[i] * (1 - f) + _lr[i + 1] * f
def skirt_ring(t): y = 1.036 - t * .330; r = np.interp(t, [0, .32, 1.], [0, 1, 2]); q = np.where(r < 1, r0 + (r1 - r0) * ss(0, 1, r), r1 + (rh - r1) * (r - 1) ** .92); amp = np.interp(t, [0, .2, .36, 1.], [.0015, .003, .006, .017]); q = np.maximum(q, body_r(y)) if y > .87 else np.maximum(q, body_r(.872) + 0 * a); r = q + amp * (knife * .9 + .02) * (1 if y > .87 else 1) - amp * .43 * ss(.93, .86, y) + .004 * wave * ss(.3, 1, t); sw = a + np.interp(t, [0, 1], [0, .0]); return np.stack([np.sin(sw) * r, np.full(na, y) - (.006 * np.cos(a * 2) - .004) * ss(.5, 1, t), np.cos(sw) * r - .008], 1)
R = np.stack([skirt_ring(t) for t in ys]); R = np.concatenate([R, R[:, :1]], 1); nr, nc = R.shape[:2]; i = np.arange(nr * nc).reshape(nr, nc); A_, B_, C_, D_ = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); SF = np.concatenate([np.stack([A_, C_, B_], 1), np.stack([B_, C_, D_], 1)]); SP = R.reshape(-1, 3); SU = np.stack(np.meshgrid(np.linspace(0, 1, nc), ys), -1).reshape(-1, 2)
fn = np.cross(SP[SF[:, 1]] - SP[SF[:, 0]], SP[SF[:, 2]] - SP[SF[:, 0]]); SF = SF if (fn * (SP[SF[:, 0]] * [1, 0, 1])).sum() > 0 else SF[:, ::-1]; suv = uvbox(SK, SU[:, 0], SU[:, 1]); sn = normals_of(SP, SF); sw_ = swing(SP); bits.append((SP, sn, suv, sw_, SF)); print('skirt', len(SF))
# ---- belts
b1, d1 = belt(1.0165, .040, .0022, 0., 'belt1'); f_ = np.argmin(np.abs(np.arctan2(b1[:, 0], b1[:, 2] + .008) - .02)); buckle(b1[f_], unit(d1[f_]), .0235, .0300, weigh(b1[f_:f_ + 1]))
b2, d2 = belt(.950, .040, .0030, .15, 'belt2', W=lambda P: (lambda s: s * .5 + hips(P) * .5)(swing(P))); g0 = lambda x, B: np.argmin(np.abs(B[:, 0] - x) + 9 * (B[:, 2] < 0)); f_ = g0(-.018, b2); buckle(b2[f_], unit(d2[f_]), .0225, .0245, hips(b2[f_:f_ + 1]))
hw = lambda P: swing(np.atleast_2d(P))      # what hangs swings with the cloth behind it
def chain(a, b, sag, n=None, out=.0):      # links between two points, falling in a bow round the skirt
    t = np.linspace(0, 1, 80); p = np.outer(1 - t, a) + np.outer(t, b); p[:, 1] -= sag * 4 * t * (1 - t); ang = np.arctan2(p[:, 0], p[:, 2] + .008); an_ = np.linspace(np.arctan2(a[0], a[2] + .008), np.arctan2(b[0], b[2] + .008), 80); tt = np.clip((1.036 - p[:, 1]) / .330, 0, 1); rr = np.array([np.interp(q % (2 * np.pi), np.linspace(0, 2 * np.pi, na + 1), np.append(*(lambda v: (v, v[:1]))(np.linalg.norm((skirt_ring(k) - O)[:, [0, 2]], axis=1)))) for q, k in zip(an_, tt)]); p = np.stack([np.sin(an_) * (rr + .0045), p[:, 1], np.cos(an_) * (rr + .0045) - .008], 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); m = int(s[-1] / .0098); c = np.stack([np.interp(np.linspace(0, s[-1], m), s, p[:, k]) for k in range(3)], 1); T = unit(np.gradient(c, axis=0))
    for k in range(m): nrm = unit(np.array([c[k][0], 0, c[k][2] + .008])); f = nrm if k % 2 else unit(np.cross(T[k], nrm)); v = np.cross(T[k], f); q = np.arange(8 if FINE else 6) * 2 * np.pi / (8 if FINE else 6); tube(c[k] + np.outer(np.cos(q) * .0072, T[k]) + np.outer(np.sin(q) * .0040, v), .0012, 'silver', 3, True, hw(c[k]), up=f)
loopr = []
for x, dy in ((-.108, 0), (.104, 0)):
    k = g0(x, b2); c = b2[k]; dd = unit(d2[k]); tt = unit(np.cross([0, 1., 0], dd)); grid_bit([c + dd * g_ + np.array([0, v, 0]) + tt[None] * np.linspace(-.0055, .0055, 3)[:, None] for v, g_ in ((.0225, -.001), (.021, .0042), (0, .0050), (-.021, .0042), (-.0245, -.001))], 'leather', W=np.repeat(hips(c[None]), 15, 0)); q = c + dd * .0030 + [0, -.033, 0]; ring(q, unit(np.cross(tt, [0, .2, 0]) + dd), .0105, .0013, W=hw(q)); loopr.append((q, dd, tt))
q, dd, tt = loopr[0]; lk = q + [0, -.010, 0]; side = np.array([-.196, .930, -.055]); chain(lk, side, .040); chain(lk, np.array([-.200, .915, -.075]), .075); k_ = q + dd * .006 + [0, -.024, 0]; ring(k_, dd, .0095, .0012, W=hw(k_)); tube([k_ + [0, -.0095, 0], k_ + [0, -.026, 0], k_ + [0, -.046, 0]], [.0030, .0026, .0030], 'silver', 6, W=hw(k_)); tube([k_ + [0, -.046, 0] - tt * .0042, k_ + [0, -.046, 0] + tt * .0042], .0022, 'silver', 5, W=hw(k_))
q, dd, tt = loopr[1]; chain(q + [0, -.008, 0], np.array([.196, .955, -.030]), .030); k_ = q + dd * .005 + [0, -.020, 0]; ring(k_, dd, .0078, .0011, W=hw(k_))
for s in (-1, 1): safety(np.array([0, 0.]), np.array([s * .012, -.040]), .0034, W=hw(k_), put=lambda p, k_=k_, dd=dd, tt=tt: k_ + dd * .004 + np.outer(p[:, 0], tt) + np.outer(p[:, 1] - .007, [0, 1, 0]))
for o in (-1, 1):      # the ends of the jacket's own belt
    x = X(290) if o < 0 else X(1068); p = [(x, Y(985)), (x + o * -.004, Y(1080)), (x + o * -.002, Y(1190) if o > 0 else Y(1255))]; n_ = 8; q = smooth_line(p, n_); fr = drop(q[:, 0], np.maximum(q[:, 1], 1.034), on_jacket, .004)[0]; fr[:, 1] = q[:, 1]; fr[:, 2] = fr[:, 2] + .014 * ss(1.05, .99, q[:, 1]); w = np.array([1.] * (n_ - 1) + [.25 if o < 0 else 1.]) * .0118; W_ = weigh(drop(np.array([x]), np.array([1.045]), on_jacket)[0]); t_ = np.array([1., 0, -.45 * o]); t_ = unit(t_); grid_bit([fr + t_ * v * w[:, None] + np.array([0, 0, 1.]) * g_ for v, g_ in ((-1, 0), (-.8, .0016), (.8, .0016), (1, 0))], 'hang', W=np.repeat(W_, 4 * n_, 0), flip=False)
    if o > 0: c = fr[-1] + [0, -.012, .002]; buckle(c, unit(np.array([.45, 0, .9])), .0150, .0150, W_, prongs=1)
# ---- choker
def tight(c, ax, r, w, name, n=28, W=None, t=.0028, fr=np.array([0, 0, 1.])): f = unit(fr - ax * (fr @ ax)); s = np.cross(ax, f); a = np.linspace(0, 2 * np.pi, n + 1); r = np.broadcast_to(r, (2,)); R = [c + ax * v + np.outer(np.cos(a) * (r[0] + g_), f) + np.outer(np.sin(a) * (r[1] + g_), s) for v, g_ in ((w / 2, -.001), (w / 2, t * .8), (0, t), (-w / 2, t * .8), (-w / 2, -.001))]; grid_bit(R, name, W=W, flip=True); return f, s
c = np.array([0, 1.440, .0035]); ax = unit(np.array([0, 1., -.10])); nk = np.zeros((1, NB), 'f4'); nk[0, bone('Neck')] = 1; f, s = tight(c, ax, (.0385, .0378), .026, 'strap', W=nk)
for k, q in enumerate(np.radians([-96, -72, -48, -24, 0, 24, 48, 72, 96])): d_ = f * np.cos(q) + s * np.sin(q); p = c + f * np.cos(q) * .0411 + s * np.sin(q) * .0404; (stud(p, d_, .0056, W=nk) if k == 4 else spike(p, d_, .0044, .0108, nk))
ring(c + f * .0442 - ax * .0265, f, .0105, .0016, W=nk, m=20); tube([c + f * .0427 - ax * .004, c + f * .0457 - ax * .010, c + f * .0442 - ax * .0165], .0020, 'silver', 5, W=nk)
# ---- wrists and mitts
gl = Q['calle_piel']; gn = gl.normals()
for o in (1, -1):
    sd = 'Left' if o > 0 else 'Right'; E, W = joint[sd + 'ForeArm'], joint[sd + 'Hand']; ax = unit(E - W); wr = np.zeros((1, NB), 'f4'); wr[0, bone(sd + 'ForeArm')] = 1
    def size(t): c0 = W + ax * t; q = gl.P[(np.abs((gl.P - c0) @ ax) < .006) & (np.linalg.norm(gl.P - c0, axis=1) < .05)]; f = unit(np.array([0, 0, 1.]) - ax * ax[2]); s = np.cross(ax, f); a, b = (q - c0) @ f, (q - c0) @ s; return c0 + f * (a.max() + a.min()) / 2 + s * (b.max() + b.min()) / 2, ((a.max() - a.min()) / 2 + .0022, (b.max() - b.min()) / 2 + .0022)
    c, r = size(.052); f, s = tight(c, ax, r, .026, 'strap', 24, wr)
    for k in range(8): q = k * np.pi / 4; d_ = f * np.cos(q) + s * np.sin(q); p = c + f * np.cos(q) * (r[0] + .0024) + s * np.sin(q) * (r[1] + .0024); (spike(p, d_, .0050, .0145, wr) if k % 2 == 0 else stud(p, d_, .0042, W=wr))
    c, r = size(.020); tight(c, ax, (r[0] - .0004, r[1] - .0004), .014, 'leather', 24, .5 * wr + .5 * np.eye(NB, dtype='f4')[bone(sd + 'Hand')][None], .0022)
    g = (gl.P - W) @ -ax + .022; far = np.full(len(gl.P), 9.)      # up to the first joint of the fingers
    for n_, k in (('Index', .60), ('Middle', .60), ('Ring', .60), ('Pinky', .55), ('Thumb', 1.35)):
        j = [joint[f'{sd}Hand{n_}{i}'] for i in (1, 2, 3)]; e = j[1] - j[0]; mine = gl.W[:, [bone(f'{sd}Hand{n_}{i}') for i in (1, 2, 3, 4)]].sum(1) > .30; far = np.where(mine, np.minimum(far, k * np.linalg.norm(e) - (gl.P - j[0]) @ unit(e)), far)
    back_ = unit(np.array([.75 * o, .65, 0])); key = np.maximum(np.hypot((gl.P - (W * .55 + joint[sd + 'HandMiddle1'] * .45)) @ unit(np.array([0, 0, 1.])) / .017, (gl.P - (W * .55 + joint[sd + 'HandMiddle1'] * .45)) @ unit(W - joint[sd + 'HandMiddle1']) / .0125) - 1, 0 * g) * .012; key = np.where((gn @ back_ > .25) & (np.hypot((gl.P - (W * .55 + joint[sd + 'HandMiddle1'] * .45))[:, 2] / .017, ((gl.P - (W * .55 + joint[sd + 'HandMiddle1'] * .45)) @ unit(W - joint[sd + 'HandMiddle1'])) / .0125) < 1), -.004, key + .004); g = np.where(np.linalg.norm(gl.P - W, axis=1) < .19, np.minimum.reduce([g, far, key]), -1)
    P, F = cut(gl.P + gn * (.0013 + .0003 * noise(gl.P, 90))[:, None], gl.F, g); bit(P, F, at('leather'), weigh(P, 3, calm=False)); hem(P, F, .0016)
# ---------------------------------------------------------------- boots: one modelled, the other its mirror
bh = .0032; bl = np.array([-.075, -.004, -.105]); bg = np.stack(np.meshgrid(*[np.arange(a_, b_, bh) for a_, b_ in zip(bl, (.075, .372, .225))], indexing='ij'), -1).astype('f8'); x, y, z = bg[..., 0], bg[..., 1], bg[..., 2]
smin = lambda a, b, k: (lambda t: b * (1 - t) + a * t - k * t * (1 - t))(np.clip(.5 + .5 * (b - a) / k, 0, 1)); ell = lambda c, r: (np.sqrt((((bg - c) / r) ** 2).sum(-1)) - 1) * min(r)
wide_ = np.interp(z, [-.088, -.075, -.04, 0, .05, .11, .16, .195, .212], [.0, .028, .037, .036, .042, .0515, .049, .034, .0]); shift = .004 * ss(0, .12, z)      # the plan of the sole
plan = np.abs(x + shift) - wide_; ends = np.maximum(-.090 - z, z - .213); teeth = .0032 * (ss(.35, .75, np.sin(np.arctan2(x, z - .06) * 26 + 0.4)) + 0); sole = np.maximum(np.maximum(plan - .002, ends), np.maximum(y - .036, -.001 - y)); sole = np.maximum(sole, -(.9 * (y - .0165)) * 0 - 1); lug = np.where(y < .0135, teeth, 0) + .0026 * np.exp(-((y - .0305) / .0016) ** 2) * 1.0; sole = sole + lug + np.where((z > .005) & (z < .050) & (y < .012), .006, 0)
toe = ell(np.array([-.004, .046, .128]), (.0495, .047, .080)); mid = ell(np.array([-.001, .062, .055]), (.0405, .056, .095)); heel = ell(np.array([0, .058, -.030]), (.0375, .075, .053)); up_ = smin(smin(toe, mid, .022), heel, .022); up_ = np.maximum(up_, .030 - y); cz = np.interp(y, [.06, .10, .15, .22, .30, .36], [-.012, -.014, -.017, -.022, -.026, -.027]); rx = np.interp(y, [.06, .10, .14, .20, .27, .33, .36], [.0400, .0395, .0410, .0465, .0545, .0590, .0600]); rz = np.interp(y, [.06, .10, .14, .20, .27, .33, .36], [.0470, .0465, .0450, .0470, .0530, .0590, .0605]); cx = np.interp(y, [.06, .20, .34], [.0, .004, .009])
shaft = (np.sqrt(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2) - 1) * rx; shaft = np.maximum(shaft, np.maximum(y - .356, .05 - y)); upper = smin(up_, shaft, .024); wr_ = (.0028 * np.abs(np.sin(y * 210 + 4 * z / .05 + 1.4 * np.sin(x * 60))) * ss(.075, .10, y) * ss(.185, .15, y) + .0014 * np.sin(y * 95 + x * 40) * ss(.17, .2, y) * ss(.30, .26, y)); upper = upper + wr_ + .0022 * np.exp(-((z - .118 + 2.6 * (np.abs(x) - 0) ** 2 / .05 * 0 - .012 * np.cos(x / .05 * 1.5)) / .0018) ** 2) * (y > .036); boot = np.minimum(upper, sole); V, F, _, _ = marching_cubes(ND.gaussian_filter(boot, .7), 0.); V = V * bh + bl; F = F[:, ::-1].astype('i8'); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); print('boot', len(F), 'volume sign', np.einsum('ij,ij->i', V[F[:, 0]], fn).sum() > 0); F = F if np.einsum('ij,ij->i', V[F[:, 0]], fn).sum() > 0 else F[:, ::-1]
V, F = cut(V, F, .343 + .004 * np.cos(np.arctan2(V[:, 0], V[:, 2] + .026)) - V[:, 1]); BV, BT = thin(V, F, 3800 if FINE else 2000)
def boot_uv(P, F):
    c = P[F].mean(1); u = np.zeros((len(F), 3, 2)); k = c[:, 1] > .118; a = around(P, F[k], np.array([.003, 0, -.02]), np.array([0, 1., 0]), np.array([1., 0, 0])); u[k] = uvbox(BS, .5 + (a - np.pi / 2 + 2 * np.pi * (a.mean(1, keepdims=True) < -np.pi / 2)) / (2 * np.pi), (.358 - P[F[k]][..., 1]) / .245); q = P[F[~k]]; nrm = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); s = np.where(np.abs(nrm[:, 1]) > .75 * np.linalg.norm(nrm, axis=1), 0, np.where(nrm[:, 0] > 0, 1, 2))[:, None]; zz, xx, yy = (q[..., 2] + .095) / .315, (q[..., 0] + .056) / .112, q[..., 1] / .125; dn_ = (nrm[:, 1] < 0)[:, None]; u[~k] = uvbox(BF, np.where(s == 0, zz * .5 + .5 * dn_, zz * .5 + .5 * (s == 2)), np.where(s == 0, .5 + .49 * xx, .49 * (1 - yy))); return u
BU = boot_uv(BV, BT); boot_light, boot_heavy = Mesh(BV, np.zeros((len(BV), 1), 'f4'), BT, BU), bare(V, F); on_boot = RayMeshIntersector(trimesh.Trimesh(BV, BT, process=False))
keep_bits = bits; bits = []; WB = lambda P, o=1: np.zeros((len(P), NB), 'f4'); one = WB(np.zeros((1, 3)))
def lay_boot(x, y, lift): o_ = np.stack([x, y, np.full(len(x), .4)], 1); loc, i, t = on_boot.intersects_location(o_, np.tile([0, 0, -1.], (len(x), 1)), multiple_hits=False); P = np.stack([x, y, np.interp(y, [.05, .1, .2, .34], [.10, .035, .025, .033])], 1); N = np.tile([0, 0, 1.], (len(x), 1)); P[i] = loc; N[i] = on_boot.mesh.face_normals[t]; return P + N * np.broadcast_to(lift, (len(x),))[:, None], N
rows = [.092, .120, .150, .180, .212, .246, .322]; ex = lambda y: np.interp(y, [.09, .15, .34], [.0215, .0190, .0205]); cxl = lambda y: np.interp(y, [.06, .20, .34], [.0, .004, .009])
for sx in (-1, 1): e_ = np.linspace(.080, .350, 14); q = [lay_boot(cxl(e_) + sx * (ex(e_) + g_), e_, l) for g_, l in ((-.0075, -.0010), (-.0065, .0024), (0, .0030), (.0068, .0022), (.0085, -.0008))]; grid_bit([p[0] for p in q], 'leather', W=one, flip=sx > 0)
tn = np.linspace(.085, .347, 12); grid_bit([lay_boot(cxl(tn) + g_, tn, l)[0] for g_, l in ((-.0125, .0002), (-.006, .0016), (.006, .0016), (.0125, .0002))], 'dark', W=one)
for k, y_ in enumerate(rows):
    for sx in (-1, 1): p, nn = lay_boot(np.array([cxl(y_) + sx * ex(y_)]), np.array([y_]), .0036); ring(p[0], nn[0], .0034, .0011, W=one, m=10, sides=4)
    y2 = rows[k + 1] if k + 1 < len(rows) else None; t = np.linspace(-1, 1, 7)
    if k == 0: tube(lay_boot(cxl(y_) + t * ex(y_), np.full(7, y_), .0048)[0], .0021, 'lace', 4, W=one)
    if y2 is None: tube(lay_boot(cxl(y_) + t * ex(y_), np.full(7, y_) - .004 * (1 - t * t), .0056)[0], .0021, 'lace', 4, W=one); continue
    if y2 - y_ > .05: ym = [(y_, y_ + .036), (y_ + .036, y2)]
    else: ym = [(y_, y2)]
    for a_, b_ in ym:
        for sx in (-1, 1): yy = a_ + (b_ - a_) * (t + 1) / 2; tube(lay_boot(cxl(yy) + sx * t * ex(yy) * (1 if len(ym) == 1 else .8), yy, .0050 + .0016 * (sx > 0) * np.exp(-(t / .4) ** 2))[0], .0021, 'lace', 4, W=one)
kn, _ = lay_boot(np.array([cxl(.318)]), np.array([.317]), .009); tube(kn[0] + np.array([[-.005, .003, 0], [0, 0, .001], [.005, -.003, 0]]), [.0036, .0044, .0036], 'lace', 6, W=one)
for sx in (-1, 1):
    p = smooth_line([(0, 0), (sx * .012, .004), (sx * .021, -.012), (sx * .020, -.034), (sx * .012, -.036), (sx * .006, -.018), (0, -.002)], 18); tube(lay_boot(p[:, 0] + kn[0][0], p[:, 1] + .317, .0086)[0], .0019, 'lace', 4, W=one); p = smooth_line([(0, 0), (sx * .005, -.030), (sx * .009, -.070)], 9); tube(lay_boot(p[:, 0] + kn[0][0], p[:, 1] + .317, .0082)[0], .0019, 'lace', 4, W=one)
def boot_band(y0, w, tilt=0., g=.0030):
    a = np.linspace(0, 2 * np.pi, 33); R = []
    for v, l in ((w / 2, -.001), (w / 2, g * .8), (0, g), (-w / 2, g * .8), (-w / 2, -.001)): yy = y0 + v + tilt * np.cos(a); c_ = np.stack([np.interp(yy, [.06, .20, .34], [0, .004, .009]), yy, np.interp(yy, [.06, .10, .15, .22, .30, .36], [-.012, -.014, -.017, -.022, -.026, -.027])], 1); d_ = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); loc, i, t = on_boot.intersects_location(c_, d_, multiple_hits=True); r = np.zeros(33); np.maximum.at(r, i, np.linalg.norm(loc - c_[i], axis=1)); R.append(c_ + d_ * (np.maximum(r, .03) + l)[:, None])
    grid_bit(R, 'strap', W=one); return R[2]
bnd = boot_band(.288, .030); k = 9; buckle(bnd[k], unit((bnd[k] - bnd.mean(0)) * [1, 0, 1]), .0165, .0105, one, prongs=1)
a = np.linspace(-1, 1, 12); q = np.array([np.sin(np.pi * .5 + 0 * a) * .06, .070 + .030 * -a, .030 * a + .012]).T; hit = lambda P, d_: (lambda loc, i, t: (lambda R: (R.__setitem__(i, loc + on_boot.mesh.face_normals[t] * .0022), R)[1])(P.copy()))(*on_boot.intersects_location(P + d_ * .1, np.tile(-d_, (len(P), 1)), multiple_hits=False)); dr = np.array([1., 0, 0]); st = unit(np.array([0, 1., 1.])); R = [hit(q * [0, 1, 1] + st * v, dr) for v in (-.0095, 0, .0095)]; grid_bit(R, 'strap', (0, .4), W=one, flip=True); buckle(R[1][5] + dr * .001, dr, .0130, .0100, one, prongs=1)
hem(BV, BT, .0042); P_, N_u, U_u, W_u, F_u = bits.pop(); bits.append((P_, N_u, U_u, np.zeros((len(P_), NB), 'f4'), F_u)); boot_bits = bits; bits = keep_bits
FT = {o: joint[('Left' if o > 0 else 'Right') + 'Foot'] for o in (1, -1)}
def foot_weights(P, o): s = 'Left' if o > 0 else 'Right'; W = np.zeros((len(P), NB), 'f4'); t = ss(.085, .175, P[:, 1]); z_ = ss(.085, .125, P[:, 2] - 0) * (P[:, 1] < .13); W[:, bone(s + 'Leg')] = t; W[:, bone(s + 'Foot')] = (1 - t) * (1 - z_); W[:, bone(s + 'ToeBase')] = (1 - t) * z_; return W
boots = []
for o in (1, -1):      # she leans her weight a little outwards: the pictures are shared, one is the mirror of the other
    mv = np.array([FT[o][0] + .001 * o, 0, .0]); T_ = lambda P: P * [o, 1, 1] + mv; fl = lambda F: F if o > 0 else F[:, ::-1]; boots.append(Mesh(T_(BV), foot_weights(T_(BV), o), fl(BT), BU if o > 0 else BU[:, ::-1]))
    for P, N, U, W, F in boot_bits: bits.append((T_(P), N * [o, 1, 1], U, foot_weights(T_(P), o), fl(F)))
print('pieces', len(bits), 'triangles', sum(len(b[4]) for b in bits), flush=True)
exec(open(HERE + '/ropa_dibujo.py').read())
