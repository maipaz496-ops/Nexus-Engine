"""Her body modelled in Blender the way big games do it: a heavy mesh (millions of triangles) gets the shapes of a real body - knee cap, calf, tendons, shoulder, elbow, wrist, collar bones, shoulder blades, the furrow of the back, veins, folds -
and Cycles bakes them into the relief picture of the light one, whose own points move too, so the outline changes as well.
python3 royale/tools/esculpe.py in.glb out.glb [fine 0/1] [size of the picture] [picture of the clay.png]   fine: the skin gets four times the triangles (phones with power).   Needs bpy (Blender as a module)."""
import io, json, os, struct, sys, numpy as np, cv2
from PIL import Image
SRC, OUT = sys.argv[1:3]; FINE = int(sys.argv[3]) if len(sys.argv) > 3 else 0; SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 1024; CLAY = sys.argv[5] if len(sys.argv) > 5 else ''
CT = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
raw = open(SRC, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); BIN = raw[28 + n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = NC[a['type']]; t = np.dtype('<' + CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or t.itemsize * c
    return np.lib.stride_tricks.as_strided(np.frombuffer(BIN, 'u1')[o:], shape=(a['count'], t.itemsize * c), strides=(s, 1)).copy().view(t).reshape(a['count'], c)
def picture(i): v = J['bufferViews'][J['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(BIN[o:o + v['byteLength']])).convert('RGB')).astype('f4') / 255
S = J['skins'][0]; ibm = acc(S['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); joint = {J['nodes'][k]['name'].replace('mixamorig:', ''): np.linalg.inv(ibm[i])[:3, 3] for i, k in enumerate(S['joints'])}
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12); G = lambda x, m, w: np.exp(-((x - m) / w) ** 2 * .5)
ball = lambda P, c, r: np.exp(-(((P - c) / r) ** 2).sum(1) * .5)
def cord(P, pts, r):      # 1 on a line through some points, falling to its sides
    d = np.full(len(P), 1e9)
    for a, b in zip(pts[:-1], pts[1:]): a, b = np.array(a, float), np.array(b, float); q = b - a; t = np.clip((P - a) @ q / (q @ q), 0, 1); d = np.minimum(d, ((P - a - t[:, None] * q) ** 2).sum(1))
    return np.exp(-d / (2 * r * r))
# ---------------------------------------------------------------- shapes: metres outwards, worked out in space, so every part of her agrees where they meet
def body(P, n):
    v = np.zeros(len(P)); up = lambda *a: np.clip(n @ unit(np.array(a, float)), 0, 1)
    for s, o in (('Left', 1), ('Right', -1)):
        k, a, u = (joint[s + q] for q in ('Leg', 'Foot', 'UpLeg')); g = lambda c, r, w: w * ball(P, k + np.array(c) * [o, 1, 1], np.array(r)); near = (P[:, 0] * o > -.01) & (P[:, 1] < .95) & (abs(P[:, 0] - k[0]) < .12)
        w = g([0, .010, .048], [.019, .023, .035], .0046) - g([-.029, .006, .036], [.009, .025, .03], .0034) - g([.029, .006, .036], [.009, .025, .03], .0034) - g([0, -.027, .046], [.018, .008, .035], .0010) + g([0, -.044, .044], [.010, .016, .035], .0026) - g([0, .042, .046], [.024, .012, .035], .0010)      # knee cap, hollows beside it, tendon
        w += g([-.030, .068, .030], [.016, .032, .026], .0040) + g([.032, .095, .026], [.017, .045, .028], .0030) - g([0, .088, .050], [.010, .030, .035], .0010)      # the two heads of the thigh over the knee
        w += g([-.026, -.105, -.042], [.018, .050, .030], .0058) + g([.026, -.088, -.042], [.017, .044, .030], .0046) - g([0, -.110, -.055], [.005, .050, .025], .0016)      # calf: inner head lower and larger
        w += -g([0, .004, -.050], [.013, .024, .025], .0026) + g([-.026, .012, -.040], [.006, .040, .022], .0024) + g([.026, .012, -.040], [.006, .040, .022], .0026)      # behind the knee: a hollow between two cords
        t = np.clip((k[1] - .06 - P[:, 1]) / (k[1] - .06 - a[1]), 0, 1); on = ss(0, .12, t) * ss(1, .86, t); x = P[:, 0] - (k[0] + (a[0] - k[0]) * t); ax = k[2] + (a[2] - k[2]) * t; fr = ss(0, .02, P[:, 2] - ax); bk = ss(0, .02, ax - P[:, 2])
        w += .0020 * G(x, -o * .002, .0060) * on * fr - .0010 * G(x, o * .014, .007) * on * fr      # the edge of the shin, the muscle beside it
        lo = ss(.60, .85, t) * ss(.0, .3, 1.35 - t); w += (.0032 * G(x, 0, .0062) - .0030 * G(abs(x), .0165, .0062)) * lo * bk      # cord of the heel
        for side in (-1, 1): w += .0042 * ball(P, a + [side * .032, .004 if side == o else .012, -.006], [.018, .0105, .0100]) - .0018 * ball(P, a + [side * .030, -.004, -.026], [.018, .014, .008])      # ankles
        hp = P - k; w -= .0016 * G(hp[:, 0] * o, .040, .007) * ss(.03, .10, hp[:, 1]) * ss(.34, .20, hp[:, 1])      # the outer line of the thigh
        v += w * near
        # arm
        A, E, W = (joint[s + q] for q in ('Arm', 'ForeArm', 'Hand')); d = unit(E - A); f = unit(np.array([0, 0, 1.]) - d * d[2]); l = np.cross(f, d); l *= np.sign(l[0] * o); t = (P - A) @ d / np.linalg.norm(E - A); q = P - A - np.outer((P - A) @ d, d); arm = ss(.074, .052, np.linalg.norm(q, axis=1)) * ss(.090, .125, P[:, 0] * o) * ss(-.25, -.05, t) * ss(1.12, 1.02, t); nl, nf = np.clip(n @ l, 0, 1), n @ f
        v += arm * (.0036 * G(t, .24, .15) * nl ** .7 - .0022 * G(t, .53, .065) * nl ** 1.5 + .0034 * G(t, .64, .15) * np.clip(nf, 0, 1) + .0032 * G(t, .52, .17) * np.clip(-nf, 0, 1) - .0016 * G(t, .70, .13) * G(nf, 0, .22) * (n @ l > 0) - .0012 * G(t, .70, .15) * G(nf, .05, .22) * (n @ l < 0))      # shoulder, its point, front and back of the arm, the line between
        v += .0036 * ball(P, E - f * .032, .0095) - .0020 * ball(P, E - f * .028 + l * .018, .008) - .0020 * ball(P, E - f * .028 - l * .018, .008) + .0024 * ball(P, E - l * .034 - f * .006, .010) - .0016 * ball(P, E + f * .034 + d * .004, [.018, .008, .012])      # elbow: the tip, its two hollows, the inner bone, the fold in front
        d2 = unit(W - E); f2 = unit(np.array([0, 0, 1.]) - d2 * d2[2]); l2 = np.cross(f2, d2); l2 *= np.sign(l2[0] * o); L = np.linalg.norm(W - E); t = (P - E) @ d2 / L; q = P - E - np.outer((P - E) @ d2, d2); fore = ss(.066, .048, np.linalg.norm(q, axis=1)) * ss(.15, .18, P[:, 0] * o) * ss(-.02, .08, t) * ss(1.05, .97, t)
        v += fore * (.0034 * G(t, .20, .12) * np.clip(n @ unit(f2 * .8 + l2 * .6), 0, 1) + .0026 * G(t, .28, .14) * np.clip(-(n @ l2), 0, 1) - .0012 * G(t, .34, .18) * G(n @ unit(f2 * .6 - l2 * .8), .95, .12) + .0008 * (G(q @ f2, .0045, .0022) + G(q @ f2, -.0050, .0022)) * ss(.62, .86, t) * np.clip(-(n @ l2), 0, 1))      # the thick part under the elbow, two tendons at the wrist
        v += .0030 * ball(P, W - f2 * .022 + l2 * .012 - d2 * .014, .0068)      # the bone of the wrist
        # trunk
        x, y = P[:, 0] * o, P[:, 1]; line = 1.386 + .16 * np.maximum(x - .02, 0) - .85 * np.maximum(x - .09, 0) ** 1.5; on = ss(.010, .026, x) * ss(.150, .125, x) * np.clip(n[:, 2] * 1.6 + .25 + .5 * n[:, 1], 0, 1); v += on * (.0032 * G(y, line, .0050) - .0028 * G(y, line + .018, .0085) * ss(.10, .05, x) - .0018 * G(y, line - .017, .0080))      # collar bones
        back = np.clip(-n[:, 2] * 1.5, 0, 1) * ss(0, -.03, P[:, 2]) * ss(.142, .112, x); v += back * (.0034 * G(x, .060 + .10 * (1.30 - y), .010) * ss(1.20, 1.24, y) * ss(1.36, 1.32, y) - .0024 * G(x, .040, .010) * ss(1.20, 1.25, y) * ss(1.37, 1.33, y) + .0026 * cord(P * [o, 1, 0], [(.055, 1.325, 0), (.125, 1.352, 0)], .0075) + .0024 * G(x, .026, .011) * ss(1.30, 1.18, y) * ss(.98, 1.04, y))      # shoulder blade, the two columns
    back = np.clip(-n[:, 2] * 1.5, 0, 1) * (P[:, 2] < 0); x, y = P[:, 0], P[:, 1]; v -= back * .0036 * G(x, .001, .0075) * ss(.97, 1.03, y) * ss(1.41, 1.36, y); front = np.clip(n[:, 2] * 1.4, 0, 1) * (P[:, 2] > 0); v -= front * .0016 * G(x, .001, .0055) * ss(1.06, 1.10, y) * ss(1.23, 1.20, y); v += front * .0016 * G(y, 1.232 - 1.1 * np.maximum(abs(x) - .015, 0), .007) * (abs(x) < .10)      # furrow of the back, the middle line of the belly, the edge of the ribs
    return v
def like(P):
    """her face after the drawing she was given (measured on it, the distance between the pupils being 1): eyes wide and slanting, nose small and high, mouth narrow and level, a short pointed chin. One smooth pull of space, so lids, lashes, eyes and rings go along."""
    P = np.array(P, 'f8'); x, y, z = P.T; o = np.sign(x); f = ss(-.015, .050, z) * ss(1.405, 1.470, y); t_ = np.linspace(1.38, 1.62, 481); up = cv2.GaussianBlur(np.interp(t_, [1.40, 1.462, 1.4975, 1.5107, 1.5225, 1.540, 1.555, 1.575], [0, .0270, .0215, .0165, .0140, .0085, .0040, 0])[None], (0, 0), 8.)[0]; lift = np.interp(y, t_, up) * f
    wide = np.interp(y, [1.44, 1.462, 1.485, 1.511, 1.535, 1.560, 1.585], [1., .86, .85, .885, .935, .975, 1.]); X = x * (1 + (wide - 1) * ss(-.03, .03, z)); Z = z + .0030 * np.exp(-((y - 1.470) / .014) ** 2) * ss(.03, .07, z) * G(x, 0, .03)
    m = ball(P * [0, 1, 1], np.array([0, 1.5105, .100]), np.array([1, .0125, .035])) * ss(.050, .020, abs(x)); X = X * (1 - .36 * m); lift = lift + (y - 1.5107) * -.16 * m; Z = Z - .0022 * m * ss(.03, .0, abs(x))      # the mouth: narrower, not so full
    n = ball(P, np.array([0, 1.540, .112]), np.array([.017, .017, .018])); X = X * (1 - .27 * n); Z = Z - .0046 * n; lift = lift + (y - 1.538) * -.16 * n + .0008 * n
    for q, s in (('L', 1), ('R', -1)):
        c = joint['face_eye_' + q]; d = P - c; k = np.exp(-np.maximum(np.sqrt((d[:, 0] / .030) ** 2 + (d[:, 1] / .021) ** 2 + ((d[:, 2] - .012) / .05) ** 2) - .75, 0) ** 2 / .55) * ss(.0, .017, x * s); X = X + d[:, 0] * .17 * k; lift = lift + d[:, 1] * .17 * k + .085 * (d[:, 0] * s) * k * ss(-.022, .022, d[:, 0] * s)
    return np.stack([X, y + lift, Z], 1)
EYE = .5 * (joint['face_eye_L'] + joint['face_eye_R'])
def calm(P):      # 1 far from the opening of the eyes, 0 at it: lids, lashes and tear line are pieces of their own and must go on fitting
    d = np.minimum(*(np.sqrt((((P - joint['face_eye_' + q] - [0, .001, .014]) / [.027, .0135, .024]) ** 2).sum(1)) for q in 'LR')); return ss(.92, 1.45, d)
def face(P, n, lip, rim):
    """the head: bones first, then what lies on them. lip: how far inside the painted lips, rim: their border"""
    x, y, z = abs(P[:, 0]), P[:, 1], P[:, 2]; M = P * [1, 1, 1]; M[:, 0] = x; g = lambda c, r, w: w * ball(M, np.array(c), np.array(r)); fw = np.clip(n[:, 2] * 1.6 + .1, 0, 1); e = EYE[1]
    v = g([.056, e - .031, .066], [.018, .0110, .022], .0009) - g([.050, e - .062, .062], [.014, .016, .024], .0007) - g([.074, e + .012, .040], [.010, .017, .022], .0006) + g([.034, e + .0245, .092], [.017, .0065, .016], .0005) + g([0, e + .056, .105], [.030, .018, .03], .0006)      # cheekbone, hollow under it, temple, brow, forehead
    v += .0011 * cord(P, [(0, e + .002, .106), (0, 1.556, .113), (0, 1.543, .121)], .0032) - g([.0098, 1.562, .098], [.0036, .014, .010], .0009)      # bridge of the nose and its two walls
    v += g([.0034, 1.5385, .1215], [.0036, .0038, .006], .0009) - g([0, 1.5475, .121], [.006, .0026, .006], .0004) + g([.0125, 1.5335, .104], [.0036, .0042, .006], .0010) - .0008 * cord(M, [(.0118, 1.5435, .108), (.0165, 1.5385, .099), (.0170, 1.5315, .096)], .0021)      # tip, wing, the groove behind the wing
    v += fw * (.0004 * G(x, .0044, .0017) - .0006 * G(x, 0, .0022)) * ss(1.5275, 1.525, y) * ss(1.512, 1.516, y) * (1 - lip)      # the furrow from nose to lip
    v += .0017 * lip + g([.0075, 1.5015, .105], [.0065, .0035, .01], .0007) * lip + g([0, 1.5135, .110], [.0032, .0026, .01], .0007) * lip - g([0, 1.5015, .107], [.0020, .004, .01], .00022) * lip + .00026 * rim - g([.0255, 1.5085, .090], [.0036, .0036, .007], .0002)      # fullness, two cushions below, one above, the raised border, the corners
    v += -g([0, 1.4895, .098], [.013, .0036, .014], .0016) + g([0, 1.4745, .092], [.0125, .0080, .016], .0016) - g([.022, 1.482, .084], [.007, .010, .014], .0007)      # under the lip, the chin
    v -= .0002 * cord(M, [(.0205, 1.537, .092), (.029, 1.522, .086), (.0315, 1.511, .080)], .0026); v -= .0003 * cord(M, [(.017, e - .011, .088), (.027, e - .0185, .087), (.041, e - .021, .081)], .0026); v += .0006 * cord(M, [(.024, e - .0125, .090), (.036, e - .0150, .090), (.047, e - .0125, .085)], .0020)      # beside the mouth, under the eye
    jaw = [(.076, 1.520, -.004), (.071, 1.502, .006), (.052, 1.482, .036), (.030, 1.4685, .064), (.014, 1.4630, .080)]; v += .0016 * cord(M, jaw, .0042) - .0014 * cord(M, [(a * .90, b - .0085, c - .002) for a, b, c in jaw], .0050)      # the line of the jaw
    v += (.0022 * cord(M, [(.060, 1.492, -.018), (.040, 1.445, .004), (.018, 1.405, .026)], .0055) - .0014 * cord(M, [(.030, 1.470, .030), (.014, 1.415, .036)], .0070)) * ss(1.492, 1.476, y)      # the cord of the neck
    return v * calm(P)
rs = np.random.default_rng(5); _g = rs.random((64, 64, 64)).astype('f4')
def noise(P, k):
    q = P * k + 100; i = np.floor(q).astype('i8'); t = q - i; t = t * t * (3 - 2 * t); v = 0
    for c in range(8): o = np.array([c & 1, c >> 1 & 1, c >> 2]); w = np.prod(np.where(o, t, 1 - t), 1); g = (i + o) % 64; v = v + w * _g[g[:, 0], g[:, 1], g[:, 2]]
    return v * 2 - 1
def small(P, n):      # what only the heavy mesh carries: folds of the skin at the joints, veins
    v = .00016 * noise(P, 55) + .00010 * noise(P, 130)
    for s, o in (('Left', 1), ('Right', -1)):
        k = joint[s + 'Leg']; bend = noise(P, 45) * .0022
        for y, w in ((.030, .55), (.037, .8), (-.016, .35)): v -= .00026 * w * G(P[:, 1] + bend - .10 * (P[:, 0] - k[0]) ** 2 / .04, k[1] + y, .0013) * G(P[:, 0], k[0], .015) * ss(.018, .034, P[:, 2] - k[2])
        for y in (-.004, .010): v -= .00045 * G(P[:, 1] + bend, k[1] + y, .0014) * G(P[:, 0], k[0], .026) * ss(-.018, -.032, P[:, 2] - k[2])
        A, E, W = (joint[s + q] for q in ('Arm', 'ForeArm', 'Hand')); d = unit(W - A); t = (P - E) @ d
        for y in (-.012, -.005, .003, .011): v -= .00050 * G(t + bend, y, .0012) * ball(P, E - [0, 0, .035], .017)
        v -= .00050 * G(t + bend, .002, .0014) * ball(P, E + [0, 0, .036], .018); dw = unit(W - E); tw = (P - W) @ dw
        for y in (-.006, .001): v -= .00040 * G(tw + bend * .5, y, .0010) * ball(P, W, .034) * (P[:, 0] * o < W[0] * o + .004)
        K = {f: joint[f'{s}Hand{f}1'] for f in ('Index', 'Middle', 'Ring', 'Pinky')}; out = unit(np.array([.75 * o, .65, 0])); top = np.clip(n @ out, 0, 1) ** .5
        for f, c in K.items(): v += .00055 * cord(P, [c + out * .010, W + (c - W) * .30 + out * .018], .0022) * top      # the cords of the fingers
        m = lambda a, b, u: K[a] * (1 - u) + K[b] * u
        for a, b, c in ((m('Index', 'Middle', .5), m('Middle', 'Ring', .3), .55), (m('Middle', 'Ring', .5), m('Middle', 'Ring', .4), .45), (m('Ring', 'Pinky', .5), m('Ring', 'Pinky', .2), .5)): v += .00042 * cord(P, [a + out * .012, W + (b - W) * c + out * .016 + [0, 0, .003], W + out * .020 + [0, .004, .006]], .0013) * top      # veins
        v += .00030 * cord(P, [W + [0, .01, .012], W + (E - W) * .35 + [-.018 * o, 0, .016], E + [-.020 * o, -.02, .020]], .0016)
        for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
            for i in (2, 3):
                c, e = joint[f'{s}Hand{f}{i}'], joint[f'{s}Hand{f}{i + 1}']; q = unit(e - c); u = (P - c) @ q; r = ball(P, c, .0105)
                for y in (-.0022, 0, .0022): v -= .00026 * G(u, y, .00055) * r
    return v
# ---------------------------------------------------------------- one mesh, cut finer
class Mesh:
    """points welded by place; every corner keeps its own place in the picture"""
    def __init__(s, P, W, F, U): s.P, s.W, s.F, s.U = P, W, F, U      # U: triangles x 3 x 2
    def normals(s): a = s.P[s.F]; f = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); m = np.zeros_like(s.P); [np.add.at(m, s.F[:, i], f) for i in range(3)]; return unit(m)
    def finer(s, smooth=True):      # Loop's rule; an open edge stays where it is, or a gap would show beside the cloth
        F, P, k = s.F, s.P, len(s.P); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); far = np.concatenate([F[:, 2], F[:, 0], F[:, 1]]); u, inv, cn = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); mid = .5 * (P[u[:, 0]] + P[u[:, 1]]); W = .5 * (s.W[u[:, 0]] + s.W[u[:, 1]]); Q = P
        if smooth:
            op = np.zeros((len(u), 3)); np.add.at(op, inv, P[far]); two = cn == 2; mid[two] = .75 * mid[two] + .125 * op[two]; rim = np.zeros(k, bool); rim[u[cn != 2].ravel()] = True; ring = np.zeros((k, 3)); c = np.zeros(k); [(np.add.at(ring, u[:, i], P[u[:, 1 - i]]), np.add.at(c, u[:, i], 1)) for i in (0, 1)]; b = (5 / 8 - (3 / 8 + .25 * np.cos(2 * np.pi / np.maximum(c, 3))) ** 2) / np.maximum(c, 1); Q = np.where(rim[:, None], P, P * (1 - c * b)[:, None] + ring * b[:, None])
        m = inv.reshape(3, -1).T + k; a, b_, c_ = F.T; U = s.U; h = lambda i, j: .5 * (U[:, i] + U[:, j]); F2 = np.concatenate([np.stack([a, m[:, 0], m[:, 2]], 1), np.stack([m[:, 0], b_, m[:, 1]], 1), np.stack([m[:, 2], m[:, 1], c_], 1), m]); U2 = np.concatenate([np.stack([U[:, 0], h(0, 1), h(2, 0)], 1), np.stack([h(0, 1), U[:, 1], h(1, 2)], 1), np.stack([h(2, 0), h(1, 2), U[:, 2]], 1), np.stack([h(0, 1), h(1, 2), h(2, 0)], 1)])
        return Mesh(np.concatenate([Q, mid]), np.concatenate([s.W, W]), F2, U2)
def melt(m, rounds=60, w=None):      # the brush that smooths: the mesh she came with has a hard rim cut under each knee and a step behind it
    e = np.unique(np.sort(np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1), axis=0)
    if w is None: w = np.zeros(len(m.P))
    for s in ('Left', 'Right') if w.max() == 0 else (): k = joint[s + 'Leg']; w = np.maximum(w, ss(.105, .070, np.linalg.norm((m.P - k - [0, -.018, 0]) * [1, 1, .7], axis=1)))
    P = m.P.copy(); L = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1); h = 1 / np.maximum(L, 1e-5); c = np.zeros(len(P)); [np.add.at(c, e[:, i], h) for i in (0, 1)]
    for r in range(rounds):
        for f in (.6, -.62):      # in and out again: smooth, not thinner
            a = np.zeros_like(P); [np.add.at(a, e[:, i], P[e[:, 1 - i]] * h[:, None]) for i in (0, 1)]; P += (a / np.maximum(c, 1e-9)[:, None] - P) * (w * f)[:, None]
    return Mesh(P, m.W, m.F, m.U)
def parts(m):      # the head itself, and what is stuck on it (lashes, tear line, earrings)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(m.P),) * 2), directed=False); big = l[m.F[:, 0]] == np.bincount(l[m.F[:, 0]]).argmax(); cut = lambda k: (lambda u, i: Mesh(m.P[u], m.W[u], i.reshape(-1, 3), m.U[k]))(*np.unique(m.F[k], return_inverse=True)); return cut(big), cut(~big)
def lips_of(P, n):      # fullness and border of the lips: the three lines of her painted mouth, measured on the mesh
    x = abs(P[:, 0]) * 1e3; X = np.arange(0, 28, 3.); line = lambda v: np.interp(x, X, cv2.GaussianBlur(np.interp(np.arange(0, 28, .25), X, v)[None].astype('f8'), (0, 0), 5.)[0][::12]); top, low = line([1.5160, 1.5164, 1.5166, 1.5153, 1.5133, 1.5124, 1.5119, 1.5116, 1.5111, 1.5107]), line([1.4973, 1.4972, 1.4981, 1.4995, 1.5016, 1.5041, 1.5065, 1.5091, 1.5104, 1.5107]); slit = 1.5107; y = P[:, 1]; on = ss(.0, .35, n[:, 2]) * ss(.080, .090, P[:, 2])
    a, b = (y - slit) / np.maximum(top - slit, 6e-4), (slit - y) / np.maximum(slit - low, 6e-4); up = ss(.02, .38, a) * ss(1.12, .50, a) * np.clip((top - slit) / .0055, 0, 1) * .62; dn = ss(.02, .40, b) * ss(1.10, .55, b) * np.clip((slit - low) / .0125, 0, 1); return (up + dn) * on, (G(y, top, .0008) * (a > 0) + .5 * G(y, low, .0010) * (b > 0)) * on * ss(.0245, .018, x * 1e-3)
def mould(m, skin, detail):      # the brush on one mesh
    n = m.normals(); m = Mesh(m.P + n * (face(m.P, n, *lips_of(m.P, n)) if skin is not None else body(m.P, n))[:, None], m.W, m.F, m.U)
    if detail and skin is None: n = m.normals(); m = Mesh(m.P + n * small(m.P, n)[:, None], m.W, m.F, m.U)
    return m
def drawn(m):      # after like(): a drawn face has no folds and few planes. What is left between eyes, nose and mouth runs smooth; lids, lips and the tip of the nose stay
    P = like(m.P); e = np.unique(np.sort(np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1), axis=0); h = 1 / np.maximum(np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1), 1e-5); c = np.zeros(len(P)); [np.add.at(c, e[:, i], h) for i in (0, 1)]; o = m.P; x = abs(o[:, 0]); y = o[:, 1]
    lips = ss(1.5, .85, np.sqrt((x / .0235) ** 2 + ((y - 1.5075) / .0112) ** 2)); nose = ss(1.7, .9, np.sqrt((x / .0150) ** 2 + ((y - 1.5365) / .0120) ** 2)); w = ss(.035, .060, o[:, 2]) * ss(1.474, 1.498, y) * ss(1.660, 1.630, y) * (1 - lips) * (1 - nose) * calm(o);
    for i in range(int(90 * (len(P) / 11000.) if len(P) > 6000 else 26)): a = np.zeros_like(P); [np.add.at(a, e[:, i], P[e[:, 1 - i]] * h[:, None]) for i in (0, 1)]; P = P + (a / np.maximum(c, 1e-9)[:, None] - P) * (w * .6)[:, None]
    return Mesh(P, m.W, m.F, m.U)
def load(q):
    a = {k: acc(v) for k, v in q['attributes'].items()}; F = acc(q['indices']).reshape(-1, 3).astype('i8'); W = np.zeros((len(a['POSITION']), len(S['joints'])), 'f4'); np.add.at(W, (np.arange(len(W))[:, None], a['JOINTS_0']), a['WEIGHTS_0']); _, i, inv = np.unique(np.round(a['POSITION'] / 2e-5).astype('i8'), axis=0, return_index=True, return_inverse=True); G_ = inv.ravel()[F]; ok = (G_[:, 0] != G_[:, 1]) & (G_[:, 1] != G_[:, 2]) & (G_[:, 0] != G_[:, 2]); return Mesh(a['POSITION'][i].astype('f8'), W[i], G_[ok], a['TEXCOORD_0'][F][ok].astype('f8'))
import bpy
def blender(m, name):
    me = bpy.data.meshes.new(name); P = m.P[:, [0, 2, 1]] * [1, -1, 1]; me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); k = len(m.F); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', m.F.astype('i4').ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(k, dtype='i4') * 3); me.polygons.foreach_set('loop_total', np.full(k, 3, 'i4')); me.update(calc_edges=True); me.shade_smooth()
    uv = me.uv_layers.new(name='uv'); t = m.U.reshape(-1, 2).copy(); t[:, 1] = 1 - t[:, 1]; uv.data.foreach_set('uv', t.astype('f4').ravel()); me.normals_split_custom_set_from_vertices((m.normals()[:, [0, 2, 1]] * [1, -1, 1]).tolist()); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; return s
def bake(light, heavy, size):
    s = setup(); a, b = blender(light, 'light'), blender(heavy, 'heavy'); im = bpy.data.images.new('n', size, size, float_buffer=True, is_data=True); mt = bpy.data.materials.new('m'); mt.use_nodes = True; nd = mt.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; mt.node_tree.nodes.active = nd; a.data.materials.append(mt)
    for o in (a, b): o.select_set(True)
    bpy.context.view_layer.objects.active = a; bpy.ops.object.bake(type='NORMAL', use_selected_to_active=True, cage_extrusion=.0016, max_ray_distance=.0040, margin=int(size / 128), normal_space='TANGENT'); px = np.zeros(size * size * 4, 'f4'); im.pixels.foreach_get(px); px = px.reshape(size, size, 4)[::-1]; return np.where(px[..., :3].sum(2, keepdims=True) < .2, np.array([.5, .5, 1.], 'f4'), px[..., :3])      # nothing hit: as it was
def clay(ms, f):      # to look at the shapes without colour
    s = setup(); mt = bpy.data.materials.new('c'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .42, .36, 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .45; s.cycles.samples = 24
    for i, m in enumerate(ms): blender(m, f'c{i}').data.materials.append(mt)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .38, .45, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5; L = bpy.data.lights.new('l', 'SUN'); L.energy = 3.5; L.angle = .1; lo = bpy.data.objects.new('l', L); lo.rotation_euler = (.9, .25, -1.0); s.collection.objects.link(lo); C = bpy.data.cameras.new('c'); C.type = 'ORTHO'; co = bpy.data.objects.new('c', C); s.collection.objects.link(co); s.camera = co; s.render.resolution_x, s.render.resolution_y = 560, 760; out = []
    for i, (x, y, z, scale, turn) in enumerate(((0, 0, .50, .24, 15), (0, 0, .42, .62, 180), (0, 0, 1.28, .40, 180), (.20, 0, 1.18, .40, 60), (.27, 0, 1.03, .36, -150), (.38, -.03, .84, .17, 95))):
        t = np.radians(turn); C.ortho_scale = scale * 1.2; co.location = (x + 3 * np.sin(t), y - 3 * np.cos(t), z); co.rotation_euler = (np.pi / 2, 0, t); lo.rotation_euler = (.9, .25, -1.0 + t); s.render.filepath = f'/tmp/clay{i}.png'; bpy.ops.render.render(write_still=True); out.append(cv2.imread(f'/tmp/clay{i}.png'))
    cv2.imwrite(f, np.hstack(out))
new = {}; pics = {}; shown = []
for q in J['meshes'][0]['primitives']:
    name = J['materials'][q['material']]['name']
    if name not in ('calle_piel', 'calle_piel_piernas', 'calle_cabeza'): continue
    m = load(q); mt = J['materials'][q['material']]; skin = rest = None
    if name == 'calle_piel_piernas': m = melt(m)
    if name == 'calle_cabeza':      # its lips and the foot of the nose are lumpy: smoothed first, shaped after
        skin = picture(J['textures'][mt['pbrMetallicRoughness']['baseColorTexture']['index']]['source']); m, rest = parts(m); y = m.P[:, 1]; w = np.maximum(.85 * ball(m.P, np.array([0, 1.508, .100]), np.array([.022, .010, .02])) ** .5, .55 * ball(m.P, np.array([0, 1.528, .100]), np.array([.016, .006, .02])) ** .5); w = np.maximum(w, .35 * ss(.055, .075, m.P[:, 2]) * ss(1.462, 1.475, y)) * calm(m.P) * (ss(.066, .058, abs(m.P[:, 0]))); m = melt(m, 3, w)
    base = m.finer() if FINE else m; heavy = base
    while len(heavy.F) < 1.2e6: heavy = heavy.finer()
    heavy, light = mould(heavy, skin, True), mould(base, skin, False); shown.append(heavy); print(name, len(m.F), '->', len(light.F), 'triangles; heavy', len(heavy.F), flush=True)
    if rest is not None and CLAY: shown.append(rest)
    if not CLAY.startswith('only'): i = J['textures'][mt['normalTexture']['index']]['source']; r = bake(light, heavy, SIZE) * 2 - 1; pics[i] = (r, name); k = len(light.P); new[name] = light if rest is None else Mesh(np.concatenate([light.P, rest.P]), np.concatenate([light.W, rest.W]), np.concatenate([light.F, rest.F + k]), np.concatenate([light.U, rest.U]))
if CLAY: clay(shown, CLAY.replace('only:', ''))
if not new: sys.exit()
old = {i: cv2.resize(picture(i), (SIZE, SIZE), interpolation=cv2.INTER_AREA if SIZE < 2048 else cv2.INTER_CUBIC) * 2 - 1 for i in pics}
for i, (r, name) in pics.items():      # the fine relief her picture had already lies on top of the new shapes; the legs' own was these same shapes
    o = old[i] if name != 'calle_piel_piernas' else np.zeros_like(r) + [0, 0, 1]; mt = next(m for m in J['materials'] if m['name'] == name)['normalTexture']; o = o - cv2.GaussianBlur(o, (0, 0), 5. * SIZE / 1024) * [1, 1, 0] * (name == 'calle_cabeza'); o = unit(o * [mt.get('scale', 1.), mt.get('scale', 1.), 1]); mt['scale'] = 1.;      # of the old face only pores and lines stay, not its shapes
    r = np.dstack([r[..., 0] + o[..., 0], r[..., 1] + o[..., 1], np.maximum(r[..., 2] * o[..., 2], .1)]); pics[i] = unit(r) * .5 + .5
# ---------------------------------------------------------------- the file again
out = bytearray(); views, accs = [], []
def add(b, target=None): out.extend(b'\0' * (-len(out) % 4)); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), **({'target': target} if target else {}))); out.extend(b); return len(views) - 1
def put(v, kind, target, **k): v = np.ascontiguousarray(v); accs.append(dict(bufferView=add(v.tobytes(), target), componentType={'f4': 5126, 'u1': 5121, 'u2': 5123, 'u4': 5125}[v.dtype.str[1:]], count=len(v), type=kind, **k)); return len(accs) - 1
remap = {}
def keep(i):
    if i not in remap: a = dict(J['accessors'][i]); v = J['bufferViews'][a['bufferView']]; a['bufferView'] = add(acc(i).tobytes(), v.get('target')); a.pop('byteOffset', None); accs.append(a); remap[i] = len(accs) - 1
    return remap[i]
for q in J['meshes'][0]['primitives']:
    name = J['materials'][q['material']]['name']
    if name == 'calle_ojos': P, N = acc(q['attributes']['POSITION']).astype('f8'), acc(q['attributes']['NORMAL']); P = like(P).astype('f4'); N = unit(N).astype('f4'); q['attributes'] = {k: put(P, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()) if k == 'POSITION' else keep(v) for k, v in q['attributes'].items()}; q['indices'] = keep(q['indices']); continue
    if name not in new: q['attributes'] = {k: keep(v) for k, v in q['attributes'].items()}; q['indices'] = keep(q['indices']); continue
    m = new[name]; N = m.normals(); key = np.concatenate([m.F.reshape(-1, 1), np.round(m.U.reshape(-1, 2) * 2 ** 18).astype('i8')], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); at = m.F.ravel()[first]; w = m.W[at]; k = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, k, 1); ww /= ww.sum(1, keepdims=True); P = m.P[at].astype('f4'); F = inv.ravel()
    if name == 'calle_cabeza': m = drawn(m); N = m.normals(); P = m.P[at].astype('f4')
    q['attributes'] = dict(POSITION=put(P, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=put(N[at].astype('f4'), 'VEC3', 34962), TEXCOORD_0=put(m.U.reshape(-1, 2)[first].astype('f4'), 'VEC2', 34962), JOINTS_0=put(k.astype('u1'), 'VEC4', 34962), WEIGHTS_0=put(ww.astype('f4'), 'VEC4', 34962)); q['indices'] = put(F.astype('u2' if len(P) < 65535 else 'u4'), 'SCALAR', 34963)
for s in J['skins']: s['inverseBindMatrices'] = keep(s['inverseBindMatrices'])
for i, im in enumerate(J['images']):
    v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); b = BIN[o:o + v['byteLength']]
    if i in pics: f = io.BytesIO(); Image.fromarray((np.clip(pics[i], 0, 1) * 255 + .5).astype('u1')).save(f, 'PNG', optimize=True); b = f.getvalue(); im['mimeType'] = 'image/png'
    im['bufferView'] = add(b)
J['accessors'], J['bufferViews'], J['buffers'] = accs, views, [dict(byteLength=len(out))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.extend(b'\0' * (-len(out) % 4)); open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out); print('written', OUT, os.path.getsize(OUT) // 1024, 'KB')
