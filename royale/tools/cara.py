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
WIDE = curve([1.470, 1.4925, 1.500, 1.510, 1.523, 1.545, 1.570, 1.600, 1.630, 1.660, 1.685, 1.700, 1.710, 1.7135], [.008, .0110, .0215, .0375, .0530, .0705, .0785, .0830, .0850, .0800, .0640, .0455, .022, .001])
FRONT = curve([1.470, 1.4925, 1.500, 1.510, 1.523, 1.540, 1.560, 1.580, 1.600, 1.625, 1.650, 1.675, 1.695, 1.708, 1.7135], [.0830, .0880, .0945, .0965, .0985, .0990, .0985, .0990, .1020, .1030, .0965, .0790, .0520, .021, .001])
BACK = curve([1.470, 1.500, 1.530, 1.560, 1.600, 1.640, 1.670, 1.695, 1.710, 1.7135], [-.030, -.040, -.068, -.085, -.098, -.096, -.080, -.054, -.022, -.004])
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
def field(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; w, f, b = WIDE(y), FRONT(y), BACK(y); mid = .012 + .030 * ss(1.55, 1.49, y); p = 2.35 - .25 * ss(1.52, 1.495, y)
    d = np.where(z > mid, (z - mid) / np.maximum(f - mid, 1e-3), (mid - z) / np.maximum(mid - b, 1e-3)); q = np.where(z > mid, p, 2.1); s = (np.maximum(x / np.maximum(w, 1e-3), 1e-6) ** q + np.maximum(d, 1e-6) ** q) ** (1 / q); head = (s - 1) * np.minimum(w, .06)
    jaw = 1.4930 + .034 * ss(.085, .012, z) + .010 * ss(.02, -.04, z) + .10 * np.maximum(x - .035, 0) - y      # the underside, rising to the ears
    neck = np.sqrt((x / .0355) ** 2 + ((z - (.003 + .09 * (y - 1.45))) / .0350) ** 2) - 1; neck = neck * .035 + .5 * np.maximum(y - 1.535, 0); h = smax(head, jaw, .009); k = .010; t = np.clip(.5 + .5 * (neck - h) / k, 0, 1); v = neck * (1 - t) + h * t - k * t * (1 - t)
    fz = ss(.05, .08, z); u = y - EY      # what stands out of it: nose, lips, chin; the hollows of the eyes
    ridge = np.interp(u, [-.0415, -.0385, -.0355, -.0320, -.0260, -.0170, -.0060, .004], [0, .0022, .0066, .0084, .0056, .0024, .0008, 0]); wd = np.interp(u, [-.040, -.034, -.024, 0], [.0052, .0050, .0040, .0046]); v = v - fz * ridge * np.exp(-(x / wd) ** 2 * .75)
    v = v - fz * (.0016 * G(u, -.0585, .0026) * G(x, 0, .0070) + .0011 * G(u, -.0525, .0018) * G(x, 0, .0085) - .0005 * G(u, -.0553, .0012) * G(x, 0, .0080) - .0009 * G(u, -.0660, .0030) * G(x, 0, .009)); v = v + fz * .0034 * np.exp(-(((x - EX - .001) / .019) ** 2 + ((u + .001) / .0125) ** 2) ** 1.3)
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
UP = np.array([(-13.4, -4.8), (-11.6, 1.0), (-8.6, 5.0), (-3.0, 7.9), (4.4, 8.5), (11.4, 7.1), (17.2, 3.9), (21.0, -.6)]); DOWN = np.array([(-13.4, -4.8), (-9.6, -8.0), (-4.4, -10.2), (2.6, -11.1), (10.4, -10.0), (16.6, -6.6), (21.0, -.6)])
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
def normals(P, F): k = np.round(P / 1e-6).astype('i8'); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); m = np.zeros((inv.max() + 1, 3)); [np.add.at(m, inv[F[:, i]], f) for i in range(3)]; return unit(m)[inv]
def smooth_normals(P):      # from the surface itself; the nose and the hollows count half, as a painter would light them
    e = 4e-4; g = np.stack([(field(P + e * np.eye(3)[i]) - field(P - e * np.eye(3)[i])) for i in range(3)], -1); return unit(g)
NR = smooth_normals(P); q = smooth_normals(C + (P - C) * 1.10); NR = unit(NR * .45 + q * .55)
assert ((np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - C)).sum(1) > 0).mean() > .97, 'inside out'
W = np.zeros((len(P), len(bones)), 'f4'); t = ss(1.440, 1.490, P[:, 1]); W[:, bone('Head')] = t; W[:, bone('Neck')] = 1 - t
LID = np.radians(46); CZ = .072
def shut(x):      # how far of the full turn the lid has to go at this place to meet the lower one
    a, b = up(x), dn(x); q = np.where(b < a, np.arctan2(a * 1e-3, .0245) - np.arctan2(b * 1e-3, .0245), 0); return np.clip(q / LID, 0, 1)
x, y = eye_mm(P); X = np.clip(x, -13.3, 20.9); h = y - up(X); w = shut(X) * ss(9.5, .0, h) * (h > -.6) * (P[:, 2] > .04) * ss(-15.5, -13, x) * ss(24, 20.9, x)
for s, o in (('L', 1), ('R', -1)): m = P[:, 0] * o > 0; j = bone('face_lid_' + s); W[m, j] = w[m]; W[m, bone('Head')] *= 1 - w[m]
parts = [(P, NR, UV, W, F)]
# ---------------------------------------------------------------- pieces laid over it: lid edges, lash line, points, whites, irises. Colours come from a strip of plain swatches in the picture
SW = lambda k: np.array([(k + .5) * 32 / N_, 1 - 16 / N_])      # below the neck nothing is seen: swatches there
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
for o in (1, -1):
    n = 64; u = spline(UP, n); w = shut(np.clip(u[:, 0], -13.3, 20.9)); w = np.where(u[:, 0] > 20.5, shut(np.array(20.5)), w); t = np.linspace(0, 1, n); tan = unit(np.gradient(u, axis=0)); nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
    back = skin_at(u[:, 0], u[:, 1], o); back[:, 2] -= .0068; strip([skin_at(u[:, 0], u[:, 1], o, .25), back], 0, o, w); q = spline(DOWN, n); back = skin_at(q[:, 0], q[:, 1], o); back[:, 2] -= .0068; strip([skin_at(q[:, 0], q[:, 1], o, .05), back], 1, o)      # the thickness of the lids: dark above, rosy below
    thick = np.interp(t, [0, .12, .4, .75, 1], [.5, 1.5, 3.0, 4.3, 4.6]); inner = u - nor * np.interp(t, [0, .3, 1], [.1, .7, .9])[:, None]; outer = u + nor * thick[:, None]; wing = spline([(20.4, -1.0), (22.6, 2.2), (25.4, 5.6), (28.6, 8.8)], 12); e0 = np.concatenate([inner, spline([(20.7, -1.9), (23.4, 1.2), (26.0, 4.9), (28.7, 8.9)], 12)[1:]]); e1 = np.concatenate([outer, np.linspace(outer[-1], (28.7, 9.1), 12)[1:]]); ww = np.concatenate([w, np.full(11, w[-1])]); ed = np.linspace(0, 1, len(e0))
    strip([skin_at(*(e0 * (1 - k) + e1 * k).T, o, np.full(len(e0), l)) for k, l in ((0, .30), (.3, 1.0), (.7, .9), (1, .22))], 2, o, ww)
    for x0, lean, L, wd in ((-6.5, -.30, 3.6, 1.0), (-1.0, .02, 4.8, 1.3), (5.0, .32, 6.0, 1.6), (10.6, .62, 7.0, 1.8), (15.2, .92, 7.6, 2.0)):      # points of the upper lashes
        k = np.interp(x0, u[:, 0], t); b = np.array([np.interp(k, t, u[:, 0]), np.interp(k, t, u[:, 1])]) + np.array([np.interp(k, t, nor[:, 0]), np.interp(k, t, nor[:, 1])]) * np.interp(k, t, thick) * .55; d = np.array([math.sin(lean), math.cos(lean)]); s = np.linspace(0, 1, 7); side = np.array([d[1], -d[0]]); c = b + np.outer(s * L, d) + np.outer(s ** 2 * L * .22, side); hw = wd * (1 - s) ** .8; strip([skin_at(*(c + np.outer(g_, side)).T, o, .4 + 2.4 * s) for g_ in (-hw, hw)], 2, o, np.interp(b[0], u[:, 0], w))
    for x0, lean, L, wd in ((5.0, 2.86, 2.0, .5), (10.0, 2.60, 2.6, .6), (14.6, 2.30, 3.0, .7)):      # and of the lower ones
        b = np.array([x0, dn(x0) - .1]); d = np.array([math.sin(lean), math.cos(lean)]); s = np.linspace(0, 1, 5); side = np.array([d[1], -d[0]]); c = b + np.outer(s * L, d); hw = wd * (1 - s); strip([skin_at(*(c + np.outer(g_, side)).T, o, .25 + .5 * s) for g_ in (-hw, hw)], 2, o)
    q = spline(DOWN, n); m = q[:, 0] > 3.; q = q[m]; lw = np.interp(q[:, 0], [3, 9, 18, 21], [.1, .5, .9, 1.1]); strip([skin_at(q[:, 0], q[:, 1] + .25, o, .2), skin_at(q[:, 0], q[:, 1] - lw, o, .2)], 2, o)      # the thin line under the outer corner
    # the white, and the iris on its own small bowl
    r = np.linspace(0, 1, 9)[:, None]; mid = np.array([3.5, -1.5]); ring = loop[::3] * 1.0; X = mid[0] + (ring[:, 0] - mid[0]) * r * 1.22; Y = mid[1] + (ring[:, 1] - mid[1]) * r * 1.30; Q = skin_at(X, Y, o); Q[..., 2] -= .0066 - .0012 * r; Q = np.concatenate([Q, Q[:, :1]], 1); uv = np.stack([.25 + X / 110, .5 - Y / 60], -1); uv = np.concatenate([uv, uv[:, :1]], 1).reshape(-1, 2); eyes.append((strip(list(Q), 0, o, uv=uv), o))
    r = np.linspace(0, 1, 7)[:, None]; an = np.linspace(0, 2 * np.pi, 41)[None]; R = 10.9; X, Y = R * r * np.cos(an), R * r * np.sin(an); cz = skin_at(np.zeros(1), np.zeros(1), o)[0]; Q = np.stack([o * (EX + X * 1e-3), EY + Y * 1e-3, cz[2] - .0036 - .0011 * r ** 2 * np.ones_like(an)], -1); uv = np.stack([.75 + X * o / R * .235, .5 - Y / R * .47], -1).reshape(-1, 2); eyes.append((strip(list(Q), 0, o, who='face_eye_' + ('L' if o > 0 else 'R'), uv=uv), o))
old = next(q for q in J['meshes'][0]['primitives'] if J['materials'][q['material']]['name'] == 'calle_cabeza'); eP, eF = acc(old['attributes']['POSITION']).astype('f8'), acc(old['indices']).reshape(-1, 3).astype('i8'); eN = acc(old['attributes']['NORMAL']); m = (np.abs(eP[:, 0]) > .0745) & (eP[:, 1] > 1.532) & (eP[:, 1] < 1.612) & (eP[:, 2] > -.050) & (eP[:, 2] < .026); eF = eF[m[eF].all(1)]; k, i = np.unique(eF, return_inverse=True); q = eP[k]; q[:, 0] -= np.sign(q[:, 0]) * .0030; W = np.zeros((len(k), len(bones)), 'f4'); W[:, bone('Head')] = 1; parts.append((q, eN[k].astype('f8'), np.broadcast_to([.25, .55], (len(k), 2)), W, i.reshape(-1, 3))); print('ears', len(eF))      # the ears stay her own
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
brow = draw(both(lambda c: band(c, spline([(-17.4, 17.6), (-7, 21.6), (5, 24.4), (26, 25.4)], 60), np.interp(k, [0, .06, .35, 1], [1.2, 2.5, 2.1, .35]))), .05)
crease = draw(both(lambda c: band(c, spline([(-10.5, 8.2), (-3, 12.0), (6, 13.0), (15, 11.4), (21.5, 8.4)], 60), .42 * np.sin(k * np.pi) ** .5)), .04)
lash_shade = draw(both(lambda c: band(c, spline(UP + [0, 1.5], 60), np.full(60, 5.5))), 1.6)
mouth = draw(lambda c: band(c, spline([(-13.4, e - 55.3), (-7, e - 55.0), (0, e - 55.4), (7, e - 55.0), (13.4, e - 55.3)], 60), np.interp(k, [0, .10, .5, .9, 1], [.25, .85, .55, .85, .25])), .05)
lip = draw(lambda c: shape(c, np.concatenate([spline([(-11.5, e - 55.5), (-6, e - 53.7), (-2.0, e - 52.9), (0, e - 53.5), (2.0, e - 52.9), (6, e - 53.7), (11.5, e - 55.5)], 60), spline([(11.5, e - 55.5), (6.5, e - 59.2), (0, e - 60.6), (-6.5, e - 59.2), (-11.5, e - 55.5)], 60)])), .75)
shine = draw(lambda c: (c.save(), c.translate(-1.2, e - 57.6), c.scale(2.6, .7), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill()), .35); below = draw(lambda c: (c.save(), c.translate(0, e - 63.4), c.scale(4.6, .9), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill()), .9)
nose = draw(lambda c: band(c, spline([(.9, e - 33.6), (.35, e - 35.2), (.3, e - 36.6)], 60), .62 * np.sin(k * np.pi) ** .5 + .05), .06); nose_soft = draw(lambda c: shape(c, np.array([(.6, e - 26), (3.6, e - 33.5), (.4, e - 36.2)])), .9); nose_light = draw(lambda c: (c.save(), c.translate(-1.1, e - 31), c.scale(1.1, 2.4), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill()), .4)
mole = draw(lambda c: (c.arc(15.2, e - 61.3, .75, 0, 7), c.fill()), .08); blush = draw(both(lambda c: (c.save(), c.translate(8.5, -21), c.scale(14, 6.5), c.arc(0, 0, 1, 0, 7), c.restore(), c.fill())), 5.); lines = draw(both(lambda c: [(c.set_line_width(.38), c.move_to(q, -23.6), c.line_to(q + 1.5, -19.6), c.stroke()) for q in (4.5, 7.8, 11.1)]), .1)
# where each texel lies on her
def place(N):
    gx = (np.arange(N) + .5) / N; gu = np.interp((gx - .5) / .498, np.linspace(-1, 1, COL), th); gl = np.interp((gx - .004) / .992, vv, lat); d = np.stack(np.broadcast_arrays(np.sin(gu)[None] * np.cos(gl)[:, None], np.sin(gl)[:, None], np.cos(gu)[None] * np.cos(gl)[:, None]), -1); s = 4; t = reach(d[::s, ::s]); t = cv2.resize(t, (N, N), interpolation=cv2.INTER_CUBIC); return C + d * t[..., None]
Q = place(N_); mx, my = ((Q[..., 0] * 1e3 - X0) * M).astype('f4'), ((Y0 - Q[..., 1] * 1e3) * M).astype('f4'); front = ss(.035, .055, Q[..., 2]); on = lambda a: cv2.remap(cv2.GaussianBlur(a, (0, 0), 2048 / N_ * 2.2), mx, my, cv2.INTER_LINEAR) * front
i_piel = J['textures'][next(m for m in J['materials'] if m['name'] == 'calle_piel')['pbrMetallicRoughness']['baseColorTexture']['index']]['source']; SKIN = np.median(picture(i_piel)[:900, :600].reshape(-1, 3), 0); print('skin', SKIN.round(3))
A = np.ones((N_, N_, 3), 'f4') * SKIN; lay = lambda a, c, k=1.: A.__setitem__(slice(None), A * (1 - (a * k)[..., None]) + np.array(c, 'f4') * (a * k)[..., None])
lay(on(blush), (.93, .56, .52), .42); lay(on(lines), (.86, .42, .42), .30); lay(on(lash_shade), (.72, .42, .42), .42); lay(on(nose_soft), (.90, .60, .55), .38); lay(on(nose_light), (1., .93, .88), .55); lay(on(lip), (.90, .52, .53), .72); lay(on(shine), (1., .88, .87), .75); lay(on(below), (.80, .50, .46), .35); lay(on(nose), (.45, .20, .20), .85); lay(on(mouth), (.33, .10, .13), .95); lay(on(crease), (.50, .24, .26), .85); lay(on(brow), (.47, .22, .30), .96); lay(on(mole), (.16, .08, .09), .95)
for k, c in enumerate(((.13, .06, .09), (.88, .58, .56), (.055, .030, .045), (.95, .93, .93))): A[N_ - 32:, k * 32:(k + 1) * 32] = c
hood = np.clip(.42 * ss(1.598, 1.625, Q[..., 1]) * front + .55 * ss(1.4965, 1.482, Q[..., 1]) * ss(-.06, 0, Q[..., 2]) + .35 * ss(.072, .083, np.abs(Q[..., 0])), 0, .6); O = np.dstack([np.ones_like(hood), np.full_like(hood, .62) - .16 * on(lip), hood]); O[N_ - 32:] = (1, .55, 0)
def iris(S=1024):      # left half: the white; right half: iris, pupil, lights
    im = np.ones((S, 2 * S, 3), 'f4') * np.array([.93, .915, .925]); y, x = np.mgrid[0:S, 0:2 * S].astype('f4') / S; my = (.5 - y) * 60; mx_ = (x - .5) * 60 * 2 / 2; mm = (x / 2 - .25) * 110; top = np.interp(mm, U_[:, 0], U_[:, 1]); im *= (1 - .42 * ss(-6.5, 0., my - top))[..., None] * np.array([1, .96, 1.]) ** ss(-6.5, 0., my - top)[..., None]
    X, Y = (x / 2 - .75) / .235, (.5 - y) / .47; r = np.hypot(X, Y); a = np.arctan2(Y, X); rg = np.random.default_rng(3); ray = np.zeros_like(r)
    for q in range(5): k = rg.integers(9, 60); ray += np.sin(a * k + rg.uniform(0, 6)) / 5
    t = ss(-.85, .75, -Y); col = np.array([.185, .125, .205]) * (1 - t)[..., None] + np.array([.70, .54, .63]) * t[..., None]; col = col * (1 + .16 * ray * ss(.3, .6, r))[..., None]; glow = np.exp(-((X / .62) ** 2 + ((Y + .56) / .30) ** 2) * 1.6); col = col + glow[..., None] * np.array([.26, .20, .24]); col = col * (1 - .80 * ss(.84, .93, r))[..., None] + np.array([.06, .03, .06]) * (.8 * ss(.84, .93, r))[..., None]; pu = ss(.36, .33, np.hypot(X, Y * .92)); col = col * (1 - pu)[..., None] + np.array([.045, .025, .05]) * pu[..., None]; shade = ss(.05, .80, Y); col = col * (1 - .50 * shade)[..., None]
    for cx, cy, rx, ry, k in ((-.34, .36, .20, .25, 1.), (.36, -.44, .10, .12, .85), (-.10, .62, .07, .07, .6)): d = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2); m = ss(1.08, .92, d) * k; col = col * (1 - m)[..., None] + m[..., None]
    h = (x > 1.0)[..., None]; return np.where(h, np.clip(col, 0, 1), im)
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
