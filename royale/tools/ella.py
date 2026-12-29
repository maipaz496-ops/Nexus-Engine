"""Her near version for the battle royale: assets/models/callejera.glb with what a close look asks for.  python3 royale/tools/ella.py [out.glb]
 - shade worked out with rays (under the chin, the arms, the hem, between the fingers, in the folds) for skin (blue of its metal-rough picture), dress and trainers (red)
 - skin that is not one flat colour: blood at knees, elbows, knuckles, heels, shoulders, cheeks, nose; a mottle in space, so body, legs and head meet without a seam
 - legs with knees, shins, ankles and tendons in a normal picture (they had none)
 - locks of hair with round bends instead of corners, and gaps in the fringe that end in a point
Needs numpy, scipy, opencv, numba, trimesh, embreex, Pillow."""
import io, json, os, struct, sys, numpy as np, cv2, numba as nb, trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D = os.path.dirname(os.path.abspath(__file__)); SRC = D + '/../../assets/models/callejera.glb'; OUT = sys.argv[1] if len(sys.argv) > 1 else D + '/../assets/models/callejera.glb'; HD = 2 if os.environ.get('NX_2K') else 1      # tools/pack2k.py: legs and head painted at 2048
CT = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
raw = open(SRC, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); BIN = raw[20 + n + 8:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = NC[a['type']]; t = np.dtype('<' + CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or t.itemsize * c
    return np.lib.stride_tricks.as_strided(np.frombuffer(BIN, 'u1')[o:], shape=(a['count'], t.itemsize * c), strides=(s, 1)).copy().view(t).reshape(a['count'], c)
def picture(i): v = J['bufferViews'][J['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(BIN[o:o + v['byteLength']]))).astype('f4') / 255
prims = {}
for q in J['meshes'][0]['primitives']:
    d = {k: acc(v) for k, v in q['attributes'].items()}; d['F'] = acc(q['indices']).reshape(-1, 3).astype('i8'); d['q'] = q; prims[J['materials'][q['material']]['name']] = d
def whole(name, path):      # the skin of the arms is cut away inside the sleeves of the dress, and the cut shows: take it whole from the undressed body
    global BIN, J
    d = prims[name]; keep_ = BIN, J; b = open(path, 'rb').read(); k = struct.unpack('<I', b[12:16])[0]; mine = [J['nodes'][i]['name'] for i in J['skins'][0]['joints']]; J = json.loads(b[20:20 + k]); BIN = b[20 + k + 8:]
    for m in J['meshes']:
        for q in m['primitives']:
            if J['materials'][q['material']]['name'] == name: new = {a: acc(v) for a, v in q['attributes'].items() if a in d}; new['F'] = acc(q['indices']).reshape(-1, 3).astype('i8'); names = [J['nodes'][i]['name'] for i in J['skins'][0]['joints']]
    to = np.array([mine.index(n) if n in mine else 0 for n in names], 'u1'); new['JOINTS_0'] = to[new['JOINTS_0']]; BIN, J = keep_; print(name, len(d['F']), '->', len(new['F']), 'triangles'); d.update(new)
whole('calle_piel', D + '/../../assets/models/callejera_cuerpo.glb')
def tuck():      # the upper half of the skin goes in under the lower one where they overlap, or its edge shows as a step on the outline
    a, b = prims['calle_piel'], prims['calle_piel_piernas']; P = a['POSITION'].astype('f8'); m = np.where((P[:, 1] < 1.262) & (abs(P[:, 0]) < .15) & (P[:, 1] > 1.1))[0]; M = trimesh.Trimesh(b['POSITION'], b['F'], process=False); q, _, t = trimesh.proximity.closest_point(M, P[m]); k = np.clip((1.262 - P[m, 1]) / .045, 0, 1); k = (k * k * (3 - 2 * k) * (np.linalg.norm(q - P[m], axis=1) < .012))[:, None]
    P[m] += (q - M.face_normals[t] * .0008 - P[m]) * k; a['POSITION'] = P.astype('f4'); print('tucked in', len(m), 'points')
tuck()
def rolled(name, low=.3, out=.0011, thick=.0030, back=.0075):
    """Cloth is not paper: every open edge (neck, arms, cut, hem, straps) turns over a round border and goes back a little inside. Same weights, same place on the picture."""
    d = prims[name]; P, N, F = d['POSITION'].astype('f8'), d['NORMAL'].astype('f8'), d['F']; _, inv = np.unique(np.round(P * 5e3).astype('i8'), axis=0, return_inverse=True); inv = inv.ravel(); e = F[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); third = F[:, [2, 0, 1]].reshape(-1); key = np.sort(inv[e], 1); _, back_, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); m = (cnt[back_.ravel()] == 1) & (P[e].mean(1)[:, 1] > low); e, third = e[m], third[m]
    way = np.zeros((inv.max() + 1, 3)); nor = np.zeros_like(way); t = P[e[:, 1]] - P[e[:, 0]]; ln = np.linalg.norm(t, axis=1, keepdims=True); ok = ln[:, 0] > 1e-7; e, third, t = e[ok], third[ok], (t / np.maximum(ln, 1e-9))[ok]; n = N[e].mean(1); o = np.cross(t, n); o *= np.where(((P[third] - P[e[:, 0]]) * o).sum(1, keepdims=True) > 0, -1, 1); o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)      # o: away from the cloth, along its surface
    for q in range(2): np.add.at(way, inv[e[:, q]], o); np.add.at(nor, inv[e[:, q]], N[e[:, q]])
    M = inv.max() + 1; ends = inv[e]; A_ = coo_matrix((np.ones(2 * len(ends)), (np.r_[ends[:, 0], ends[:, 1]], np.r_[ends[:, 1], ends[:, 0]])), shape=(M, M)).tocsr(); deg = np.asarray(A_.sum(1)).ravel(); pos = np.zeros((M, 3)); pos[inv] = P; line = pos.copy(); on_ = (deg > 0)[:, None]; dv = np.maximum(deg, 1)[:, None]
    nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9); way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    for _ in range(14): way = np.where(on_, .5 * way + .5 * (A_ @ way) / dv, way); nor = np.where(on_, .5 * nor + .5 * (A_ @ nor) / dv, nor); line = np.where(on_, .5 * line + .5 * (A_ @ line) / dv, line) if _ < 6 else line
    shift = line - pos      # the turned border follows the smooth line of the edge, not the teeth of its triangles
    nl, lab = connected_components(A_, directed=False); hits = np.zeros(nl); size = np.zeros(nl); mesh_ = RayMeshIntersector(trimesh.Trimesh(P, F, process=False)); hid = mesh_.intersects_first(pos[deg > 0] + nor[deg > 0] * .0006, nor[deg > 0]); near__ = np.zeros(len(hid), bool)
    for q, h_ in enumerate(hid):
        if h_ >= 0: near__[q] = np.linalg.norm(P[F[h_]].mean(0) - pos[deg > 0][q]) < .02
    np.add.at(hits, lab[deg > 0], near__); np.add.at(size, lab[deg > 0], 1); skip = (hits / np.maximum(size, 1) > .5) | (size < 9); print('   loops', [(int(a), round(float(h / a), 2)) for a, h in zip(size, hits) if a > 1]); go = ~skip[lab[ends[:, 0]]]; e, third = e[go], third[go]
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9); nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9); vs = np.unique(e); w, v = way[inv[vs]], nor[inv[vs]]; pic = picture(J['materials'][d['q']['material']]['pbrMetallicRoughness']['baseColorTexture']['index']); H_ = pic.shape[0]; g_ = pic.mean(2); mu = cv2.blur(g_, (41, 41)); sd = cv2.blur((g_ - mu) ** 2, (41, 41)); uv = d['TEXCOORD_0']; X_ = np.clip((uv * H_).astype(int), 0, H_ - 1); tone_ = mu[X_[:, 1], X_[:, 0]]; calm = sd[X_[:, 1], X_[:, 0]]; plain = {c: uv[np.where(sel, calm, 9).argmin()] for c, sel in (('white', tone_ > .80), ('black', tone_ < .15))}; near_ = np.array([g_[max(y - 3, 0):y + 4, max(x - 3, 0):x + 4].mean() for x, y in X_[vs]])
    for _ in range(3): z = np.zeros(M); z[inv[vs]] = near_; near_ = (.5 * z + .5 * (A_ @ z) / dv[:, 0])[inv[vs]]
    UVs = np.where((near_ > .4)[:, None], plain['white'], plain['black']).astype('f4')      # the border takes one calm spot of its cloth: the rim of an island on the picture is full of odd colours
    rings = [(0, 0, .15, 1.), (out * .75, -thick * .18, .7, .7), (out, -thick * .5, 1., 0.), (out * .55, -thick * .86, .6, -.8), (-back, -thick, .1, -1.)]; base = len(P); at = np.full(len(P), -1); at[vs] = np.arange(len(vs)); new = {k: [d[k]] for k in d if k not in ('F', 'q')}; T = [F]
    for i, (a, b, c, f) in enumerate(rings):
        for k in new: new[k].append((P[vs] + shift[inv[vs]] * (0. if i == 0 else .6 if i == 1 else 1.) + w * a + v * b).astype('f4') if k == 'POSITION' else (lambda z: (z / np.linalg.norm(z, axis=1, keepdims=True)).astype('f4'))(w * c + v * f) if k == 'NORMAL' else UVs if k == 'TEXCOORD_0' else d[k][vs])
        if i == 0: continue
        A = base + (i - 1) * len(vs) + at[e]; B = base + i * len(vs) + at[e]; T += [np.stack([A[:, 1], A[:, 0], B[:, 0]], 1), np.stack([A[:, 1], B[:, 0], B[:, 1]], 1)]
    d.update({k: np.concatenate(x) for k, x in new.items()}); d['F'] = np.concatenate(T); print(name, 'edges rolled', len(e), 'triangles', len(F), '->', len(d['F']))
flat = {k: v for k, v in prims['calle_vestido'].items()}; rolled('calle_vestido')
def lashes():
    """Twice as many upper lashes, longer and curled up, those that grew out of one point spread along the lid; lower ones that can be seen, two rows of them."""
    d = prims['calle_cabeza']; U, P = d['TEXCOORD_0'], d['POSITION'].astype('f8'); i = np.where((abs(U[:, 0] - .275) < .004) & (U[:, 1] > .812) & (U[:, 1] < .836))[0].reshape(-1, 7); r = np.random.default_rng(5); s = np.array([0, 0, .36, .36, .7, .7, 1.]); more = {k: [d[k]] for k in d if k not in ('F', 'q')}; T = [d['F']]; n = len(P); one = d['F'][np.isin(d['F'][:, 0], i[0])] - i[0, 0]; count = 0
    lid = np.array([[.0311, 1.5873, .0980], [.0284, 1.5857, .0974], [.0262, 1.5826, .0962], [.0245, 1.5799, .0953]])
    for side in (-1, 1):
        for up in (True, False):
            g = [k for k in i if P[k[0], 0] * side > 0 and (P[k[6], 1] > P[k[0], 1]) == up]; g.sort(key=lambda k: abs(P[k[0], 0])); L = [P[k].copy() for k in g]
            if up:
                heap = [q for q, l in enumerate(L) if abs(abs(l[:2, 0].mean()) - .0311) < 2.5e-4]
                for m, q in enumerate(heap): t = (len(heap) - 1 - m) / max(len(heap) - 1, 1) * 2.9; a = min(int(t), 2); at = (lid[a] + (lid[a + 1] - lid[a]) * (t - a)) * [side, 1, 1]; root = L[q][:2].mean(0); L[q] = at + (L[q] - root) * (1 - .17 * t)
                L.sort(key=lambda l: abs(l[0, 0]))
            grown = []
            for q, l in enumerate(L):
                root = l[:2].mean(0); k = r.uniform(1.06, 1.24) if up else r.uniform(1.45, 1.95); w = root + (l - root) * k; w[:, 1] += (.0011 if up else -.0002) * s ** 2; w[:, 0] += side * (.0004 if up else .0002) * s; w[:, 2] += (0 if up else .0009) * np.minimum(s * 3, 1); grown.append((g[q], w))
                if q + 1 < len(L):
                    b = L[q + 1]; m = .5 * (l + b); root = m[:2].mean(0); w = root + (m - root) * k * r.uniform(.68, .92); w[:, 0] += r.normal(0, .0005 if up else .00025) * s; w[:, 1] += (.0014 if up else 0) * s ** 2; w[:, 2] += .0004 * s + (0 if up else .0009) * np.minimum(s * 3, 1); grown.append((g[q], w))
            for k, w in grown:
                axis = w[[0, 2, 4]] - w[[1, 3, 5]]; c = .5 * (w[[0, 2, 4]] + w[[1, 3, 5]]); f = (np.array([.62, .55, .38]) if up else np.array([.25, .22, .15])) * .001 / np.maximum(np.linalg.norm(axis, axis=1), 1e-9); w[[0, 2, 4]] = c + axis * f[:, None] * .5; w[[1, 3, 5]] = c - axis * f[:, None] * .5      # one breadth for all, thinner to the tip
                for a in more: more[a].append(w.astype('f4') if a == 'POSITION' else d[a][k])
                T.append(one + n); n += 7; count += 1
    old = np.isin(d['F'][:, 0], i); T[0] = d['F'][~old]; d.update({k: np.concatenate(v) for k, v in more.items()}); d['F'] = np.concatenate(T); print('lashes', len(i), '->', count)
lashes()
S = J['skins'][0]; ibm = acc(S['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); joint = {J['nodes'][k]['name'].replace('mixamorig:', ''): np.linalg.inv(ibm[i])[:3, 3] for i, k in enumerate(S['joints'])}
images = {i: None for i in range(len(J['images']))}
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)

# ---- where every texel of a picture lies on her
@nb.njit(cache=True)
def _raster(uv, F, N):
    who = np.full((N, N), -1, np.int64); bar = np.zeros((N, N, 3), np.float32)
    for t in range(len(F)):
        a, b, c = uv[F[t, 0]] * N - .5, uv[F[t, 1]] * N - .5, uv[F[t, 2]] * N - .5; det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-9: continue
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]))) - 1, int(np.ceil(max(a[0], b[0], c[0]))) + 1; y0, y1 = int(np.floor(min(a[1], b[1], c[1]))) - 1, int(np.ceil(max(a[1], b[1], c[1]))) + 1
        for y in range(max(0, y0), min(N - 1, y1) + 1):
            for x in range(max(0, x0), min(N - 1, x1) + 1):
                u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / det; v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / det; w = 1 - u - v
                if min(u, v, w) >= -1e-4: who[y, x] = t; bar[y, x, 0] = u; bar[y, x, 1] = v; bar[y, x, 2] = w
    return who, bar
class Chart:
    def __init__(s, name, N):
        d = prims[name]; s.N = N; who, bar = _raster(d['TEXCOORD_0'].astype('f8'), d['F'], N); s.y, s.x = np.where(who >= 0); s.t = who[s.y, s.x]; b = bar[s.y, s.x][..., None]; f = d['F'][s.t]
        s.P = (d['POSITION'][f] * b).sum(1); n = (d['NORMAL'][f] * b).sum(1); s.n = n / np.linalg.norm(n, axis=1, keepdims=True); s.f = f; s.d = d
        p, u = d['POSITION'][f], d['TEXCOORD_0'][f]; e1, e2, a, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; det = a[:, 0] * c[:, 1] - c[:, 0] * a[:, 1]; det = np.where(abs(det) < 1e-12, 1e-12, det); T = (e1 * c[:, 1:] - e2 * a[:, 1:]) / det[:, None]; s.B = (e2 * a[:, :1] - e1 * c[:, :1]) / det[:, None]; T -= s.n * (T * s.n).sum(1, keepdims=True); s.T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    def spread(s, v, back, grow=10):      # values back into a picture, with a margin round every island
        im = np.array(back, 'f4'); on = np.zeros((s.N, s.N), 'u1'); im[s.y, s.x] = v; on[s.y, s.x] = 1; k = np.ones((3, 3), 'f4')
        for _ in range(grow): w = cv2.filter2D(on.astype('f4'), -1, k); c = cv2.filter2D(im * (on[..., None] if im.ndim == 3 else on), -1, k); new = (w > 0) & (on == 0); im[new] = (c / np.maximum(w, 1e-6)[..., None] if im.ndim == 3 else c / np.maximum(w, 1e-6))[new]; on[new] = 1
        return im

# ---- shade
solid = [k for k in prims if not k.startswith('pelo') and k != 'calle_ojos']; tri = lambda ks: trimesh.Trimesh(np.concatenate([prims[k]['POSITION'] for k in ks]), np.concatenate([prims[k]['F'] + sum(len(prims[a]['POSITION']) for a in ks[:i]) for i, k in enumerate(ks)]), process=False)
body, hair = RayMeshIntersector(tri(solid)), RayMeshIntersector(tri(['pelo', 'pelo_alfa', 'pelo_flequillo'])); rng = np.random.default_rng(4)
skins_ = np.concatenate([np.full(len(prims[k]['F']), k in ('calle_piel', 'calle_piel_piernas', 'calle_cabeza')) for k in solid])
def shade(P, n, far, rays=72, scene=body, lift=.0025):
    """0 open .. 1 shut, by what stands nearer than `far` metres."""
    a = np.where(abs(n[:, :1]) < .8, np.array([[1., 0, 0]]), np.array([[0, 1., 0]])); t = np.cross(n, a); t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(n, t); s = np.zeros(len(P))
    for i in range(rays):
        r, w = np.sqrt((i + rng.random(len(P))) / rays), (i * .61803 + rng.random(len(P)) * .08) * 2 * np.pi; d = t * (r * np.cos(w))[:, None] + b * (r * np.sin(w))[:, None] + n * np.sqrt(np.maximum(0, 1 - r * r))[:, None]; o = P + n * lift
        hit = scene.intersects_first(o, d); on = hit >= 0; tr = scene.mesh.triangles[hit[on]]; m = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); q = ((tr[:, 0] - o[on]) * m).sum(1) / np.where(abs((d[on] * m).sum(1)) < 1e-12, 1e-12, (d[on] * m).sum(1)); g = np.clip(1 - np.maximum(q, 0) / far, 0, 1) ** .7
        if scene is body: g *= ~(skins_[hit[on]] & (q < .02) & ((m * n[on]).sum(1) > .55 * np.linalg.norm(m, axis=1)))      # where two halves of the skin overlap, one is no shade for the other
        s[on] += g
    return (s / rays).astype('f4')
def soft(ch, v, sigma):      # smooth over the picture without crossing the edge of an island
    a = np.zeros((ch.N, ch.N), 'f4'); w = a.copy(); a[ch.y, ch.x] = v; w[ch.y, ch.x] = 1; return (cv2.GaussianBlur(a, (0, 0), sigma) / np.maximum(cv2.GaussianBlur(w, (0, 0), sigma), 1e-6))[ch.y, ch.x]

# ---- noise in space
_g = np.random.default_rng(11).random((48, 48, 48)).astype('f4')
def noise(P, k):
    q = P * k + 100; i = np.floor(q).astype('i8'); t = q - i; t = t * t * (3 - 2 * t); v = 0
    for c in range(8): o = np.array([c & 1, c >> 1 & 1, c >> 2]); w = np.prod(np.where(o, t, 1 - t), 1); g = (i + o) % 48; v = v + w * _g[g[:, 0], g[:, 1], g[:, 2]]
    return v * 2 - 1

# ---- skin
ball = lambda P, c, r: np.exp(-(((P - c) / r) ** 2).sum(1) * .5)
front = np.array([0, 0, 1.])
def blood(P, n):      # how near the blood is: 0..1
    v = np.zeros(len(P), 'f4')
    for s in ('Left', 'Right'):
        knee, ankle, elbow, wrist, arm = (joint[s + k] for k in ('Leg', 'Foot', 'ForeArm', 'Hand', 'Arm')); fw = np.clip(n @ front, 0, 1)
        v += .85 * ball(P, knee + [0, -.005, .045], [.034, .036, .04]) * (.3 + .7 * fw) + .40 * ball(P, knee + [0, -.075, .04], [.022, .035, .03]) * fw + .45 * ball(P, ankle, [.045, .035, .055]) + .30 * ball(P, knee + [0, -.02, -.05], [.03, .05, .03]); v += .75 * ball(P, elbow + [0, 0, -.025], .026) + .40 * ball(P, arm + [0, .03, 0], .040)
        for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
            for i, a in ((1, .55), (2, .45), (3, .30), (4, .55)):
                k = f'{s}Hand{f}{i}'; v += a * ball(P, joint[k], .0085) if k in joint else 0
        v += .30 * ball(P, wrist, .03)
    return np.clip(v, 0, 1)
def tone(rgb, P, n, sh, face=0.):
    c = lin(rgb); c = c * (1 + np.reshape(face, (-1, 1)) * np.array([.02, -.18, -.10])); b = blood(P, n); m1, m2, m3 = noise(P, 14), noise(P, 45), noise(P, 130) + (.7 * noise(P, 420) + .5 * noise(P, 1100) if HD > 1 else 0); b = np.clip(b + .10 * m1 + .10 * np.maximum(m2, 0), 0, 1.2)[:, None]
    c = c * (1 + b * np.array([-.06, -.27, -.27])) * (1 + .035 * m1 + .030 * m2 + .022 * m3)[:, None] * np.array([1.01, 1.04, 1.06]); return srgb(np.clip(c * (1 - sh[:, None] * np.array([.10, .22, .26])), 0, 1))
for name, base, orm, N in (('calle_piel', 1, 2, 2048), ('calle_piel_piernas', 4, 5, 1024 * HD)):
    ch = Chart(name, 1024); sh = .75 * shade(ch.P, ch.n, .16) + .25 * shade(ch.P, ch.n, .035); sh = np.clip(soft(ch, sh, 2.6) * 1.25 - .06, 0, .9); hr = soft(ch, shade(ch.P, ch.n, .12, 32, hair, .004), 3.) * .35 * (ch.P[:, 1] > 1.28); shut = np.maximum(sh, hr) if name == 'calle_piel' else np.minimum(np.maximum(sh, hr), .45); O = picture(orm);      # of the legs the darkest part is never seen, and next to a shin in the picture it bled into it
    o = O[ch.y, ch.x].copy(); b = blood(ch.P, ch.n)
    if name == 'calle_piel_piernas': o[:] = np.median(O[:600].reshape(-1, 3), 0)      # no shorts in the picture of the legs: under the hem there is skin
    lap = ss(1.17, 1.21, ch.P[:, 1]) * ss(1.33, 1.29, ch.P[:, 1]) * (abs(ch.P[:, 0]) < .15); o[:, 2] = np.maximum(o[:, 2] * (1 - lap), shut); o[:, 1] = np.clip(o[:, 1] * (.565 / np.median(o[:, 1])) * (1 + .10 * b + .05 * noise(ch.P, 60)), 0, 1); images[orm] = ch.spread(o, O)
    big = Chart(name, N); I = picture(base); I = I if len(I) == N else cv2.resize(I, (N, N), interpolation=cv2.INTER_CUBIC); own = I[big.y, big.x]; s2 = cv2.resize(ch.spread(shut, np.zeros((1024, 1024))), (N, N), interpolation=cv2.INTER_LINEAR)[big.y, big.x]
    if name == 'calle_piel': waist = np.median(lin(own[(big.P[:, 1] > 1.255) & (big.P[:, 1] < 1.285) & (abs(big.P[:, 0]) < .14)]), 0)      # the two halves of the body meet here
    if name == 'calle_piel_piernas':      # one colour, the same as the arms
        ref = np.median(lin(picture(1)[:900, :600]).reshape(-1, 3), 0); up_ = ss(1.12, 1.24, big.P[:, 1])[:, None]; own = srgb(ref * (1 - up_) + waist * up_)
        # relief: height in metres, worked out in space
        def h(P):
            v = 0
            for s in ('Left', 'Right'):
                k, a, u = joint[s + 'Leg'], joint[s + 'Foot'], joint[s + 'UpLeg']; o_ = 1 if k[0] > 0 else -1; g = lambda c, r, w: w * ball(P, k + c, r)
                v = v + g([0, .012, .05], [.019, .021, .05], .0042) - g([-.030, .008, .04], [.010, .026, .04], .0026) - g([.030, .008, .04], [.010, .026, .04], .0026) - g([0, -.026, .05], [.016, .007, .05], .0014) + g([0, -.046, .05], [.011, .016, .05], .0018) + g([0, .062, .05], [.012, .035, .05], .0010)
                t = np.clip((k[1] - .06 - P[:, 1]) / (k[1] - .06 - a[1]), 0, 1); on = ss(0, .12, t) * ss(1, .86, t); x = P[:, 0] - (k[0] + (a[0] - k[0]) * t); fr = ss(0, .02, P[:, 2] - (k[2] + (a[2] - k[2]) * t)); v = v + .0016 * np.exp(-(x / .0065) ** 2 / 2) * on * fr * (abs(x) < .06)      # the bone of the shin
                bk = ss(0, .02, (k[2] + (a[2] - k[2]) * t) - P[:, 2]); lo = ss(.62, .85, t); v = v + (.0024 * np.exp(-(x / .006) ** 2 / 2) - .0014 * np.exp(-((abs(x) - .016) / .006) ** 2 / 2)) * lo * bk * (abs(x) < .05); v = v - .0010 * np.exp(-(x / .004) ** 2 / 2) * ss(.02, .10, t) * ss(.42, .30, t) * bk * (abs(x) < .05)      # the cord of the heel, the line of the calf
                for side in (-1, 1): v = v + .0034 * ball(P, a + [side * .032, .004 if side == o_ else .012, -.006], [.02, .011, .010])      # ankles
                hp = P - k; v = v - .0010 * np.exp(-((hp[:, 0] - .040 * o_) / .007) ** 2 / 2) * ss(.03, .10, hp[:, 1]) * ss(.30, .20, hp[:, 1]) * (abs(P[:, 0] - k[0]) < .09)      # the outer line of the thigh
            return v + .00012 * noise(P, 90)
        e = 6e-4; gr = np.stack([(h(big.P + e * np.eye(3)[i]) - h(big.P - e * np.eye(3)[i])) / (2 * e) for i in range(3)], 1); gr -= big.n * (gr * big.n).sum(1, keepdims=True); m = big.n - gr * 1.15; m /= np.linalg.norm(m, axis=1, keepdims=True); bt = big.B - big.n * (big.B * big.n).sum(1, keepdims=True); bt -= big.T * (bt * big.T).sum(1, keepdims=True); bt /= np.maximum(np.linalg.norm(bt, axis=1, keepdims=True), 1e-9); images[3] = big.spread(np.stack([(m * big.T).sum(1), -(m * bt).sum(1), (m * big.n).sum(1)], 1) * .5 + .5, np.full((N, N, 3), (.5, .5, 1.), 'f4'))      # +Y up, v runs downwards
        dip = np.clip(-h(big.P) / .0026, 0, 1); s2 = np.maximum(s2, .35 * dip)
    images[base] = big.spread(tone(own, big.P, big.n, s2 * .55), I)
    print(name, 'shade', float(shut.mean()).__round__(3))
def curve(a, b, c, k):      # through three points of the picture
    t = np.linspace(0, 1, k)[:, None]; m = 2 * np.array(b) - .5 * (np.array(a) + np.array(c)); return (1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * m + t * t * np.array(c)
def paint(im):      # what a brush adds on the picture of the face: brows in the colour of the hair, lower lashes, the line of the lids, rosy lips
    im = im.copy(); H, W = im.shape[:2]; k_ = W // 1024; B = 1024; Z = 6; r = np.random.default_rng(12); lum = im @ np.array([.3, .55, .15]); yy, xx = np.mgrid[0:H, 0:W].astype('f4') / k_      # k_: how many texels to one of the small picture, in whose places everything is written
    brow = ss(.62, .42, lum) * (yy > 114) * (yy < 146) * (xx > 296) * (xx < 728); hole = cv2.dilate((brow > .02).astype('u1'), np.ones((9 * k_, 13 * k_), 'u1')); im = np.where(cv2.GaussianBlur(hole.astype('f4'), (0, 0), 1. * k_)[..., None] > .02, cv2.GaussianBlur(cv2.inpaint((im[..., :3] * 255).clip(0, 255).astype('u1'), hole * 255, 7 * k_, cv2.INPAINT_TELEA).astype('f4') / 255, (0, 0), .8 * k_), im)
    spots = ss(212, 228, yy) * ss(320, 306, yy) * (abs(xx - 512) < 260); q = im.astype('f4'); q = cv2.GaussianBlur(cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((9 * k_, 9 * k_), 'u1')), (0, 0), 3. * k_) + (q - cv2.GaussianBlur(q, (0, 0), 1.2 * k_)) * .35; im = im * (1 - spots[..., None]) + q * spots[..., None]      # no freckles
    band = np.zeros((B * 4, B * 4), 'f4')
    for o in (-1, 1):      # thin low brows that come down to the nose
        w = curve((512 + o * 66, 134), (512 + o * 118, 118.5), (512 + o * 196, 107), 40)
        for k in range(39): cv2.line(band, tuple(int(v * 64) for v in w[k]), tuple(int(v * 64) for v in w[k + 1]), 1., max(2, int(4 * np.interp(k, [0, 6, 20, 39], [5.5, 7.5, 6, 2.2]))), cv2.LINE_AA, 4)
    brow = cv2.resize(band, (W, H), interpolation=cv2.INTER_AREA)
    hairs = np.zeros((B * Z, B * Z), 'f4'); soft = cv2.GaussianBlur(brow.astype('f4'), (0, 0), 1.6 * k_); brow = cv2.resize(brow.astype('f4'), (B, B), interpolation=cv2.INTER_AREA); X = np.arange(B); mass = brow.sum(0)      # the brows again, hair by hair, along the old ones
    for x in np.concatenate([np.repeat(X[(mass > 1.5) & (X < 512)], 3), np.repeat(X[(mass > 1.5) & (X > 512)], 3)]):
        rows = np.where(brow[:, x] > .4)[0]
        if len(rows) < 2: continue
        o = -1 if x < 512 else 1; span = X[(mass > 1.5) & ((X < 512) == (x < 512))]; t = np.clip((x - span[-1]) / (span[0] - span[-1]) if o < 0 else (x - span[0]) / (span[-1] - span[0]), 0, 1); y = r.uniform(rows[0], rows[-1] + 1); L = r.uniform(6, 10) * (1 - .35 * t); d = np.array([o * (.45 + .55 * min(t * 2.2, 1)), -.85 + 1.25 * min(t * 1.6, 1)]) + r.normal(0, .09, 2); d /= np.hypot(*d); a = np.array([x, y]) - d * L * .5; w = curve(a, a + d * L * .5 + np.array([0, -.35]), a + d * L, 6)
        for k in range(5): cv2.line(hairs, tuple(int(v * Z * 16) for v in w[k]), tuple(int(v * Z * 16) for v in w[k + 1]), float(r.uniform(.55, .9)), max(1, int(round((.62 - .45 * k / 5) * Z))), cv2.LINE_AA, 4)
    hairs = cv2.resize(hairs, (W, H), interpolation=cv2.INTER_AREA); brow = np.clip(np.maximum(hairs, soft * .58), 0, 1)[..., None]; im = im * (1 - brow) + np.array([.36, .17, .215]) * brow
    red = ss(1.38, 1.60, im[..., 0] / np.maximum(im[..., 1], .05)) * (yy > 366) * (yy < 442) * (xx > 418) * (xx < 606) * ss(.25, .45, lum); im *= 1 - cv2.GaussianBlur(red.astype('f4'), (0, 0), 1. * k_)[..., None] * np.array([.02, .15, .07]); red = cv2.GaussianBlur(red.astype('f4'), (0, 0), 1.6 * k_)[..., None] * .72 * ss(.42, .60, lum)[..., None]; im = im * (1 - red) + np.array([.90, .62, .60]) * red      # paler lips
    ink = np.zeros((B * Z, B * Z), 'f4'); y0, x0 = 150 * Z, 300 * Z
    for a, b, c, o in (((325, 178), (388, 208.5), (436, 203.5), -1), ((700, 178), (634, 208.5), (588, 203.5), 1)):
        line = curve(a, b, c, 60); cv2.polylines(ink, [np.round(line[2:46] * Z * 16).astype(int)], False, .16, int(1.6 * Z), cv2.LINE_AA, 4)
    ink = cv2.resize(ink, (W, H), interpolation=cv2.INTER_AREA)[..., None]; im = im * (1 - ink) + np.array([.16, .075, .085]) * ink
    line = np.zeros((B * Z, B * Z), 'f4')
    for o in (-1, 1):      # the line over the lashes, thicker outwards, ending in a wing; a thin one under the outer corner; the mole
        X = lambda x: 512 + o * (512 - x); lid = np.array([(434, 199), (424, 183), (410, 168), (392, 161.5), (370, 162.5), (348, 169), (329, 178)]); t = np.linspace(0, 6, 80); lx, ly = (cv2.GaussianBlur(np.interp(t, np.arange(7), lid[:, k])[None], (0, 0), 3.)[0] for k in (0, 1)); wide_ = np.interp(t, [0, 2, 4, 6], [1.5, 4.5, 8.5, 12.]); up = np.stack([X(lx), ly + 2.5], 1); top = np.stack([X(lx - np.interp(t, [0, 6], [-1, 4])), ly + 2.5 - wide_], 1); tip = np.array([(X(299), 157.5)]); poly = np.concatenate([up, tip, top[::-1]]); cv2.fillPoly(line, [np.round(poly * Z * 16).astype(int)], .96, cv2.LINE_AA, 4)
        w = curve((X(329), 180), (X(352), 194), (X(378), 203), 30); [cv2.line(line, tuple(int(v * Z * 16) for v in w[k]), tuple(int(v * Z * 16) for v in w[k + 1]), .75 * (1 - k / 32), max(1, int(Z * (2.4 - k * .06))), cv2.LINE_AA, 4) for k in range(29)]
    cv2.circle(line, (int(585 * Z), int(440 * Z)), int(2.9 * Z), .86, -1, cv2.LINE_AA); line = cv2.GaussianBlur(cv2.resize(line, (W, H), interpolation=cv2.INTER_AREA), (0, 0), .5 * k_)[..., None]; return im * (1 - line) + np.array([.085, .045, .06]) * line
# the head: cheeks, nose, chin, ears; the shade the hair throws on the forehead and the neck
ch = Chart('calle_cabeza', 1024); I, O = picture(10), picture(11); small_ = I; o = O[ch.y, ch.x].copy(); own = I[ch.y, ch.x]; eye = .5 * (joint['face_eye_L'] + joint['face_eye_R']); half = abs(joint['face_eye_L'][0] - joint['face_eye_R'][0]) / 2; P = ch.P; skin = ss(.30, .55, own[:, 1]) * ss(1.9, 1.35, own[:, 0] / np.maximum(own[:, 1], .05))
sh = np.clip(soft(ch, shade(P, ch.n, .05), 2.) * .8 - .05, 0, .6); hr = np.clip(soft(ch, shade(P, ch.n, .075, 64, hair, .003), 4.) * .85 - .06, 0, .62); shut = np.maximum(o[:, 2], np.maximum(sh * .7, hr))
def bloom(P, own):
    mx = abs(P[:, 0]); cheek = sum(ball(P, eye + [s * half * 1.25, -.034, .012], [.017, .012, .03]) for s in (-1, 1)); face = .62 * cheek + .50 * ball(P, eye + [0, -.032, .040], [.009, .009, .02]) + .22 * ball(P, eye + [0, -.090, .02], [.014, .009, .03]) + .35 * ss(half * 1.9, half * 2.4, mx) * (P[:, 1] < eye[1] + .03) * (P[:, 1] > eye[1] - .05)
    return face, ss(1.42, 1.62, own[:, 0] / np.maximum(own[:, 1], .05)) * ball(P, eye + [0, -.065, .03], [.020, .010, .04])
def crisp(a):      # twice the size without the blur of enlarging: edges (lips, nostrils, freckles) are pulled together again
    q = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    for _ in range(2): lo, hi = cv2.erode(q, np.ones((3, 3), 'u1')), cv2.dilate(q, np.ones((3, 3), 'u1')); q = np.clip(q + .8 * (q - cv2.GaussianBlur(q, (0, 0), 1.6)), lo, hi)
    return np.clip(q, 0, 1).astype('f4')
face, lips = bloom(P, own); o[:, 2] = shut; o[:, 1] = np.clip(o[:, 1] * (1 - .08 * skin * ss(1.52, 1.44, P[:, 1])) * (1 - .22 * lips), 0, 1); images[11] = ch.spread(o, O, 2); print('calle_cabeza shade', float(shut.mean()).__round__(3)); big, s2, I2 = ch, shut, I
if HD > 1: big = Chart('calle_cabeza', 2048); I2 = crisp(I); s2 = cv2.resize(ch.spread(shut, np.zeros((1024, 1024))), (2048, 2048), interpolation=cv2.INTER_LINEAR)[big.y, big.x]; own = I2[big.y, big.x]; P = big.P; skin = ss(.30, .55, own[:, 1]) * ss(1.9, 1.35, own[:, 0] / np.maximum(own[:, 1], .05)); face, lips = bloom(P, own)
new = tone(own, P, big.n, s2 * .30, face); new = own + (new - own) * skin[:, None]; new = new * (1 - lips[:, None] * np.array([.02, .20, .14]))
if HD > 1:      # what only fits in the big picture: the lines of the lips, the pores of nose, cheeks and forehead
    a_ = np.arctan2(P[:, 0], .030 + (P[:, 2] - .070)); fold = np.zeros(len(P)); rl = np.random.default_rng(31)
    for c in np.linspace(-.62, .62, 74): fold = np.maximum(fold, rl.uniform(.35, 1) * np.exp(-((a_ - c - rl.normal(0, .003) - .0009 * noise(P, 700)) / .0032) ** 2))
    new = new * (1 - (lips * fold)[:, None] * np.array([.07, .13, .11])); pit = np.clip(noise(P, 1500) - .34, 0, 1) * 2.2; oily = np.clip(ball(P, eye + [0, -.030, .030], [.016, .022, .03]) * 1.1 + .55 * sum(ball(P, eye + [q * half * .9, -.034, .01], [.018, .014, .03]) for q in (-1, 1)) + .30 * ball(P, eye + [0, .045, .02], [.04, .02, .03]), 0, 1); new = new * (1 - (pit * oily * skin * (1 - lips))[:, None] * np.array([.026, .044, .044]))
    e = 1.2e-4; hh_ = lambda P: 5.5e-5 * noise(P, 620) + 2.6e-5 * noise(P, 1400); N9 = cv2.resize(picture(9), (2048, 2048), interpolation=cv2.INTER_CUBIC); nn = N9[big.y, big.x] * 2 - 1; bt = big.B - big.n * (big.B * big.n).sum(1, keepdims=True); bt /= np.maximum(np.linalg.norm(bt, axis=1, keepdims=True), 1e-9); w = (skin * (1 - lips) * (.35 + .65 * oily)); gu, gv = ((hh_(P + e * ax) - hh_(P - e * ax)) / (2 * e) * w for ax in (big.T, bt)); nn[:, 0] -= gu; nn[:, 1] += gv; nn /= np.linalg.norm(nn, axis=1, keepdims=True); images[9] = big.spread(nn * .5 + .5, N9, 3)
images[10] = paint(big.spread(new, I2, 2 * HD))
# the iris
E_ = picture(18); y_, x_ = np.mgrid[0:E_.shape[0], 0:E_.shape[1]] / E_.shape[0] - .5; r_ = np.hypot(x_, y_) / .204; i_ = ss(1.04, .94, r_)[..., None]; ring = (ss(.70, .98, r_) * ss(1.06, .98, r_))[..., None]; L_ = np.clip((E_ @ np.array([.3, .59, .11])) / .62, 0, 1.3)[..., None]; t_ = ss(-.6, .8, y_ / .204)[..., None]; hue_ = np.array([.30, .22, .33]) * (1 - t_) + np.array([.80, .62, .70]) * t_; images[18] = (E_ * (1 - i_) * np.array([1.06, 1.08, 1.09]) + i_ * hue_ * (.25 + .95 * L_)) * (1 - .45 * ring)      # a grey violet, dark under the lid, light below
# dress and trainers: red = how open; the white is a cloth in the sun, not a lamp, and its folds hold a little colour
ch = Chart('calle_vestido', 1024); O = picture(8); sh = .55 * shade(ch.P, ch.n, .14) + .45 * shade(ch.P, ch.n, .025); sh = np.clip(soft(ch, sh, 1.4) * 1.3 - .06, 0, .92); o = O[ch.y, ch.x].copy()
own = lin(cv2.resize(picture(7), (1024, 1024), interpolation=cv2.INTER_AREA))[ch.y, ch.x]; white = ss(.25, .5, own[:, 1]); shoe = ss(.17, .14, ch.P[:, 1]); o[:, 1] = np.where(shoe > .5, o[:, 1] * .72, white * .85 + (1 - white) * .86)      # matt cloth, elastic a little smoother, trainers smoother still
V = picture(6)[::2, ::2]; g = V[..., :2] * 2 - 1; bend = cv2.GaussianBlur(np.gradient(g[..., 0], axis=1) - np.gradient(g[..., 1], axis=0), (0, 0), 3.); valley = np.clip(bend[ch.y, ch.x] * 9, -.5, 1.); o[:, 0] = np.clip((1 - sh) * (1 - .45 * np.maximum(valley, 0)), .06, 1); images[8] = ch.spread(o, np.where(np.ones_like(O) > 0, O * [0, 1, 1] + [1, 0, 0], O).astype('f4'))
# seams: a line of thread beside every open edge of the cloth (neck, arms, cut, hem)
d_ = flat; w_, inv = np.unique(np.round(d_['POSITION'] * 5e3).astype('i8'), axis=0, return_inverse=True); inv = inv.ravel(); fw = inv[d_['F']]; ed = np.sort(np.concatenate([fw[:, [0, 1]], fw[:, [1, 2]], fw[:, [2, 0]]]), 1); u_, cn = np.unique(ed, axis=0, return_counts=True); rim_ = u_[cn == 1]; pt = w_ / 5e3; seg = np.concatenate([pt[rim_[:, 0]] * (1 - t) + pt[rim_[:, 1]] * t for t in np.linspace(0, 1, 9)]); seg = seg[seg[:, 1] > .3]
from scipy.spatial import cKDTree
big = Chart('calle_vestido', 2048); far_, _ = cKDTree(seg).query(big.P); I = picture(7); cloth = ss(.25, .5, lin(I[big.y, big.x])[:, 1]) * (big.P[:, 1] > .3); line = np.exp(-((far_ - .0085) / .0009) ** 2) * cloth; ridge = np.exp(-((far_ - .0060) / .0022) ** 2) * cloth; print('open edge', len(rim_), 'pieces; seam on', int((line > .5).sum()), 'texels')
Nn = picture(6); nn = Nn[big.y, big.x] * 2 - 1; e = 3e-4; tr = cKDTree(seg); hh = lambda P: (lambda q: -.00055 * np.exp(-((q - .0085) / .0010) ** 2) + .00035 * np.exp(-((q - .0050) / .0024) ** 2))(tr.query(P)[0]); near_ = np.where((far_ < .016) & (cloth > .5))[0]; bt = big.B - big.n * (big.B * big.n).sum(1, keepdims=True); bt /= np.maximum(np.linalg.norm(bt, axis=1, keepdims=True), 1e-9); gu, gv = ((hh(big.P[near_] + e * ax[near_]) - hh(big.P[near_] - e * ax[near_])) / (2 * e) for ax in (big.T, bt)); nn[near_, 0] -= gu * 1.2; nn[near_, 1] += gv * 1.2; nn /= np.linalg.norm(nn, axis=1, keepdims=True); images[6] = big.spread(nn * .5 + .5, Nn, 3)
I = I.copy(); I[big.y, big.x] *= (1 - .13 * line)[:, None]; a = cv2.resize(images[8][..., 0], (2048, 2048), interpolation=cv2.INTER_LINEAR)[..., None]; w = ss(.35, .6, I[..., 1:2]); L = lin(I); L = L * (1 + w * (np.array([.665, .672, .672]) * (1 - (1 - a) * np.array([.30, .28, .24])) - 1)); 
put_ = lambda v: big.spread(np.asarray(v, 'f4'), np.zeros((2048, 2048), 'f4'), 8)[..., None]      # with a margin round every island, or their borders show as cracks
black = put_(ss(.20, .10, lin(I[big.y, big.x])[:, 1]) * (big.P[:, 1] > 1.)); band = put_(ss(.0105, .0085, far_)); thread = put_(np.exp(-((far_ - .0098) / .0007) ** 2)); grain_ = put_(noise(big.P, 320) * .5 + noise(big.P, 60) * .5)
L = L * (1 - black) + black * np.array([.0215, .0205, .0235]) * (1 + .22 * grain_) * (1 + .55 * band - .60 * thread) * (1 - (1 - a) * .45)      # a black cloth is a dark grey: what makes it cloth is seen in it
low = put_(ss(.150, .135, big.P[:, 1])); foot = put_(ss(.040, .004, big.P[:, 1]) * np.clip(.55 + .8 * noise(big.P, 70) + .4 * noise(big.P, 200), 0, 1)); L = L * (1 - low * (1 - np.array([.90, .885, .855]))) * (1 - low * foot * np.array([.30, .36, .44]))      # trainers that have walked: a warmer white, dust at the sole
images[7] = srgb(np.clip(L, 0, 1)).astype('f4'); print('dress open', float(o[:, 0].mean()).__round__(3))

# ---- the fringe: a gap opens little by little from a point
F16 = picture(16)
@nb.njit(cache=True)
def taper(a, L):
    H, W = a.shape; out = a.copy(); run = np.zeros(W)
    for y in range(H):
        x = 0; half = 1 if y >= H // 2 else 0
        if y == H // 2: run[:] = 0
        while x < W:
            if a[y, x] >= .5: run[x] = 0; x += 1; continue
            e = x
            while e < W and a[y, e] < .5: e += 1
            r = run[x:e].min() if y else 0
            r = np.median(run[x:e]) + 1; run[x:e] = r; w = e - x; k = min(1., (r / L)) ** .8
            if w < W * .055:
                c = (x + e - 1) * .5
                for q in range(x, e): out[y, q] = max(a[y, q], min(1., .5 + (abs(q - c) - w * .5 * k) * .5)) if k < 1 else a[y, q]
            x = e
    return out
F16[..., 3] = taper(F16[..., 3].astype('f8'), 85.); O17 = picture(17); r16 = np.random.default_rng(6)
for cell in range(8):      # fine hairs that come loose and cross the gaps, each to its own length
    x0, y0 = cell % 4 * 256, cell // 4 * 512; on = np.where(F16[y0 + 40:y0 + 60, x0:x0 + 256, 3].mean(0) > .6)[0]
    if len(on) < 8: continue
    reach = np.where(F16[y0:y0 + 512, x0:x0 + 256, 3].max(1) > .5)[0].max(); low = (F16[y0:y0 + 512, x0:x0 + 256, 3] > .5).mean(1)
    for i in range(46):
        x = float(r16.choice(on[(on > on[0] + 6) & (on < on[-1] - 6)])); L = reach * (r16.uniform(.62, .90) if i % 5 else r16.uniform(.90, 1.02)); drift, wave, ph, w0 = r16.normal(0, 9), r16.uniform(0, 3), r16.random() * 6.28, r16.uniform(1.5, 2.9); y = np.arange(int(L * .25), int(L)); t = y / L; cx = np.clip(x + drift * t * t + wave * np.sin(ph + t * 4), on[0] + 3, on[-1] - 3); w = w0 * (1 - ss(.60, 1., t) * .72) * .5; k = r16.uniform(.84, 1.16); idv = r16.random()
        for q in range(-4, 5):
            X = np.floor(cx).astype(int) + q; ok = (X >= 0) & (X < 256); a = np.clip(w + .5 - abs(X + .5 - cx - .5), 0, 1)[ok]; yy, xx = y0 + y[ok], x0 + X[ok]; new = a > F16[yy, xx, 3]; src = F16[y0 + 60, x0 + int(x), :3]; F16[yy[new], xx[new], :3] = src * k; O17[yy[new], xx[new]] = (idv, .56, .12); F16[yy, xx, 3] = np.maximum(F16[yy, xx, 3], a)
images[16], images[17] = F16, O17
# ---- the locks: rows of a ribbon through a curve, more of them where it turns
def ribbons(name, most=4, turn=.17):
    d = prims[name]; P = d['POSITION']; F = d['F']; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); nc, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(P),) * 2), directed=False); U = d['TEXCOORD_0']; W = np.zeros((len(P), len(S['joints'])), 'f4'); np.add.at(W, (np.arange(len(P))[:, None], d['JOINTS_0']), d['WEIGHTS_0']); A = np.concatenate([P, d['NORMAL'], U, d['TEXCOORD_1'], W], 1).astype('f8'); V, T, base, kept = [], [], 0, 0; fl = l[F[:, 0]]; order = np.argsort(l, kind='stable'); cut = np.searchsorted(l[order], np.arange(nc + 1)); fo = np.argsort(fl, kind='stable'); fc = np.searchsorted(fl[fo], np.arange(nc + 1))
    for c in range(nc):
        i = order[cut[c]:cut[c + 1]]; f = F[fo[fc[c]:fc[c + 1]]]; key = np.round(U[i, 1], 4); rows = np.unique(key); cols = np.unique(np.round(U[i, 0], 4)); R, C = len(rows), len(cols); grid = None
        if R * C == len(i) and R > 2:
            o = np.lexsort((np.round(U[i, 0], 4), key)); g = i[o].reshape(R, C); grid = g if np.allclose(U[g, 1], U[g, 1][:, :1], atol=2e-4) else None
        if grid is None: V.append(A[i]); m = np.full(len(P), -1); m[i] = np.arange(len(i)) + base; T.append(m[f]); base += len(i); kept += 1; continue
        X = A[grid]; Q = X[:, :, 10:]      # the pull of the bones changes little by little down the lock, not from one row to the next
        for _ in range(2): Q[1:-1] = .25 * Q[:-2] + .5 * Q[1:-1] + .25 * Q[2:]
        mid = X[:, :, :3].mean(1); s = np.diff(mid, axis=0); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); ang = np.arccos(np.clip((s[1:] * s[:-1]).sum(1), -1, 1)); an = np.concatenate([[0], ang, [0]]); Y = [X[0]]
        for r in range(R - 1):
            k = int(np.clip(np.ceil(max(an[r], an[r + 1]) / turn), 1, most)); p0, p1, p2, p3 = X[max(r - 1, 0)], X[r], X[r + 1], X[min(r + 2, R - 1)]; d1, d0, d2 = (np.linalg.norm((b - a)[:, :3], axis=1).mean() + 1e-6 for a, b in ((p1, p2), (p0, p1), (p2, p3)))
            m1 = ((p2 - p1) / d1 * d0 + (p1 - p0) / max(d0, 1e-5) * d1) / (d0 + d1) if r else (p2 - p1) / d1; m2 = ((p3 - p2) / max(d2, 1e-5) * d1 + (p2 - p1) / d1 * d2) / (d1 + d2) if r < R - 2 else (p2 - p1) / d1
            for q in range(1, k + 1):
                t = q / k; y = p1 * (1 - t) + p2 * t; h00, h10, h01, h11 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t; y[:, :6] = (h00 * p1 + h10 * d1 * m1 + h01 * p2 + h11 * d1 * m2)[:, :6]; Y.append(y)
        Y = np.stack(Y); n_ = len(Y); a, b = grid[0, 0], grid[1, 0]; v0 = f[0]; pos = {int(g): (r, c_) for r, row in enumerate(grid) for c_, g in enumerate(row)}; q3 = np.array([pos[int(k)] for k in v0], 'f8'); flip = (q3[1, 1] - q3[0, 1]) * (q3[2, 0] - q3[0, 0]) - (q3[2, 1] - q3[0, 1]) * (q3[1, 0] - q3[0, 0]) < 0
        ii = np.arange(n_ * C).reshape(n_, C); a_, b_, c_, d_ = ii[:-1, :-1].ravel(), ii[:-1, 1:].ravel(), ii[1:, :-1].ravel(), ii[1:, 1:].ravel(); t = np.concatenate([np.stack([a_, b_, d_], 1), np.stack([a_, d_, c_], 1)]); t = t[:, ::-1] if flip else t; V.append(Y.reshape(-1, A.shape[1])); T.append(t + base); base += n_ * C
    V, T = np.concatenate(V), np.concatenate(T); w = V[:, 10:]; k = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, k, 1); ww /= ww.sum(1, keepdims=True); N_ = V[:, 3:6]; N_ /= np.linalg.norm(N_, axis=1, keepdims=True); print(name, len(F), '->', len(T), 'triangles;', kept, 'of', nc, 'ribbons left as they were')
    d.update(POSITION=V[:, :3].astype('f4'), NORMAL=N_.astype('f4'), TEXCOORD_0=V[:, 6:8].astype('f4'), TEXCOORD_1=V[:, 8:10].astype('f4'), JOINTS_0=k.astype('u1'), WEIGHTS_0=ww.astype('f4'), F=T)
for i in (13, 14, 12, 15, 16, 17):      # smoothed along the strands only: no dots
    q = images[i] if images[i] is not None else picture(i); q = np.array(q, 'f4'); k = 7. if q.shape[0] == 1024 else 9.; images[i] = cv2.GaussianBlur(q, (0, 0), sigmaX=1.1, sigmaY=k) if i in (12, 14, 15, 17) else np.concatenate([cv2.GaussianBlur(q[..., :3], (0, 0), sigmaX=.65, sigmaY=k), cv2.GaussianBlur(q[..., 3], (1, 0), sigmaX=.01, sigmaY=k)[..., None]], 2) if i not in (16,) else np.concatenate([cv2.GaussianBlur(q[..., :3], (1, 0), sigmaX=.01, sigmaY=k), cv2.GaussianBlur(q[..., 3], (1, 0), sigmaX=.01, sigmaY=2.5)[..., None]], 2)
def close(a, w):      # slits thinner than w texels would only flicker as dark dots
    k = np.ones((1, w), 'u1'); return cv2.erode(cv2.dilate(a, k, borderType=cv2.BORDER_REPLICATE), k, borderType=cv2.BORDER_REPLICATE)
for i, w, parts in ((13, 9, 1), (16, 7, 2)):
    A = images[i][..., 3]; H = A.shape[0] // parts
    for q in range(parts): B_ = A[q * H:(q + 1) * H]; v = (np.arange(H) / H)[:, None]; k = ss(.80, .45, v).astype('f4'); B_[:] = B_ * (1 - k) + close(B_, w) * k
ribbons('pelo_alfa'); ribbons('pelo_flequillo', 2)

# ---- the file again
out = bytearray(); views, accs = [], []
def add(b, target=None): out.extend(b'\0' * (-len(out) % 4)); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), **({'target': target} if target else {}))); out.extend(b); return len(views) - 1
remap = {}
def keep(i):
    if i not in remap: a = dict(J['accessors'][i]); a['bufferView'] = add(acc(i).tobytes()); a.pop('byteOffset', None); accs.append(a); remap[i] = len(accs) - 1
    return remap[i]
for name, d in prims.items():
    q = d['q']
    for k in list(q['attributes']):
        v = np.ascontiguousarray(d[k]); a = dict(bufferView=add(v.tobytes(), 34962), componentType={'f4': 5126, 'u1': 5121}[v.dtype.str[1:]], count=len(v), type=f'VEC{v.shape[1]}')
        if k == 'POSITION': a.update(min=v.min(0).tolist(), max=v.max(0).tolist())
        accs.append(a); q['attributes'][k] = len(accs) - 1
    f = d['F'].astype('u2' if len(d['POSITION']) < 65535 else 'u4').ravel(); accs.append(dict(bufferView=add(f.tobytes(), 34963), componentType=5123 if f.dtype == np.uint16 else 5125, count=len(f), type='SCALAR')); q['indices'] = len(accs) - 1
for s in J['skins']: s['inverseBindMatrices'] = keep(s['inverseBindMatrices'])
for i, im in enumerate(J['images']):
    v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); b = BIN[o:o + v['byteLength']]
    if images[i] is not None:
        p = Image.fromarray((np.clip(images[i], 0, 1) * 255 + .5).astype('u1')); s = io.BytesIO(); png = p.mode == 'RGBA' or 'normal' in im['name']; p.save(s, 'PNG', optimize=True) if png else p.save(s, 'JPEG', quality=94, subsampling=0); b = s.getvalue(); im['mimeType'] = 'image/png' if png else 'image/jpeg'
    im['bufferView'] = add(b)
J.pop('animations', None); J['accessors'], J['bufferViews'], J['buffers'] = accs, views, [dict(byteLength=len(out))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.extend(b'\0' * (-len(out) % 4)); os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(js) + 8 + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out); print('written', OUT, os.path.getsize(OUT) // 1024, 'KB')
