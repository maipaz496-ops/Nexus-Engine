"""Scenes of Nexus Engine 2 (.nxs): meshes with materials, instances, BC7 pictures, boxes that stop the player, columns of steam.  x right, y up, z towards the south; metres."""
import ctypes, math, os, struct, subprocess, tempfile, contextlib
import numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); _so = tempfile.mkdtemp() + '/bc7.so'; subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', H + '/bc7.c', '-o', _so, '-lm']); _bc = ctypes.CDLL(_so)
ALPHA, GLASS, WET = 1, 2, 4
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def bc7(im):
    """uint8 RGBA, sides multiple of 4"""
    im = np.ascontiguousarray(im, np.uint8); h, w = im.shape[:2]; out = np.zeros((h // 4 * (w // 4), 16), np.uint8); _bc.encode(im.ctypes.data_as(ctypes.c_void_p), w, h, out.ctypes.data_as(ctypes.c_void_p)); return out.tobytes()
def mips(im, srgb, normal=False):
    f = im.astype(np.float32) / 255; f[..., :3] = f[..., :3] ** 2.2 if srgb else f[..., :3]; data = b''; n = 0
    while True:
        q = f.copy(); q[..., :3] = np.clip(q[..., :3], 0, 1) ** (1 / 2.2) if srgb else q[..., :3]; u = np.round(np.clip(q, 0, 1) * 255).astype(np.uint8); h, w = u.shape[:2]
        if min(h, w) < 4: u = np.pad(u, ((0, max(0, 4 - h)), (0, max(0, 4 - w)), (0, 0)), mode='edge')
        data += bc7(u); n += 1
        if h == 1 and w == 1: return data, n
        f = cv2.resize(f, (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA)
def octa(n):
    n = np.asarray(n, float); n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-12); p = n[:, :2].copy(); m = n[:, 2] < 0; p[m] = (1 - np.abs(n[m][:, ::-1][:, 1:])) * np.where(n[m, :2] >= 0, 1, -1); q = np.round(np.clip(p, -1, 1) * 32767).astype(np.int16).astype(np.uint16).astype(np.uint32); return q[:, 0] | q[:, 1] << 16
class Mesh:
    def __init__(s): s.m = {}; s.st = [np.eye(4)]; s.tint = (1., 1., 1.); s.dirt = 0.
    @contextlib.contextmanager
    def at(s, x=0, y=0, z=0, yaw=0, pitch=0, roll=0, scale=1.):
        a, b, c = yaw, pitch, roll; Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); M = np.eye(4); M[:3, :3] = Y @ X @ Z * scale; M[:3, 3] = (x, y, z); s.st.append(s.st[-1] @ M)
        try: yield s
        finally: s.st.pop()
    def add(s, mat, p, n, t, uv, f, col=None):
        """raw triangles; col: (k, 4) with 1 - dirt in the last"""
        M = s.st[-1]; q = s.m.setdefault(mat, [[], [], [], [], [], [], 0]); p = np.asarray(p, float); k = len(p); q[0].append(p @ M[:3, :3].T + M[:3, 3]); q[1].append(unit(np.asarray(n, float) @ M[:3, :3].T)); q[2].append(unit(np.broadcast_to(np.asarray(t, float), (k, 3)) @ M[:3, :3].T)); q[3].append(np.asarray(uv, float)); q[4].append(np.asarray(f, int).reshape(-1, 3) + q[6]); c = np.empty((k, 4)); c[:, :3] = s.tint; c[:, 3] = 1 - s.dirt; q[5].append(c if col is None else np.asarray(col, float) * c); q[6] += k
    def quad(s, mat, P, uv=None, dirt=None, size=1.):
        """corners against the clock seen from the front; uv in metres unless given"""
        P = np.asarray(P, float); u = unit(P[1] - P[0]); n = unit(np.cross(P[1] - P[0], P[3] - P[0])); v = np.cross(n, u)
        if uv is None: w = P @ s.st[-1][:3, :3].T + s.st[-1][:3, 3]; U = s.st[-1][:3, :3] @ u; V_ = s.st[-1][:3, :3] @ v; o = np.array([w[0] @ U, w[0] @ V_]); o -= np.floor(o); uv = np.stack([(P - P[0]) @ u + o[0], -((P - P[0]) @ v) - o[1]], 1) / size
        s.add(mat, P, [n] * 4, u, uv, [[0, 1, 2], [0, 2, 3]], None if dirt is None else np.c_[np.ones((4, 3)), 1 - np.asarray(dirt, float)])
    def box(s, mat, x0, x1, y0, y1, z0, z1, faces='xXyYzZ', bevel=0., dirt=None, size=1.):
        """dirt: (at the foot, at the top)"""
        if bevel > 0 and set(faces) >= set('xXzZ'): return s.bevel(mat, x0, x1, y0, y1, z0, z1, bevel, dirt, size)
        a = lambda *q: np.array(q, float); F = dict(Z=[a(x0,y0,z1),a(x1,y0,z1),a(x1,y1,z1),a(x0,y1,z1)], z=[a(x1,y0,z0),a(x0,y0,z0),a(x0,y1,z0),a(x1,y1,z0)], x=[a(x0,y0,z0),a(x0,y0,z1),a(x0,y1,z1),a(x0,y1,z0)], X=[a(x1,y0,z1),a(x1,y0,z0),a(x1,y1,z0),a(x1,y1,z1)], Y=[a(x0,y1,z1),a(x1,y1,z1),a(x1,y1,z0),a(x0,y1,z0)], y=[a(x0,y0,z0),a(x1,y0,z0),a(x1,y0,z1),a(x0,y0,z1)])
        for f in faces: s.quad(mat, F[f], None, None if dirt is None else [dirt[int(q[1] > y0)] for q in F[f]], size)
    def bevel(s, mat, x0, x1, y0, y1, z0, z1, r, dirt=None, size=1.):
        """a box with broken edges: light catches them, which is what tells a thing from a drawing"""
        r = min(r, (x1 - x0) * .49, (y1 - y0) * .49, (z1 - z0) * .49); lo = np.array([x0, y0, z0], float); hi = np.array([x1, y1, z1], float); D = lambda y: 0 if dirt is None else dirt[0] + (dirt[1] - dirt[0]) * (y - y0) / max(1e-6, y1 - y0)
        def face(ax, sg):
            u, v = (ax + 1) % 3, (ax + 2) % 3; P = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): p = np.zeros(3); p[ax] = hi[ax] if sg > 0 else lo[ax]; p[u] = hi[u] - r if a else lo[u] + r; p[v] = hi[v] - r if b else lo[v] + r; P.append(p)
            P = P if sg > 0 else P[::-1]; s.quad(mat, P, None, [D(p[1]) for p in P], size)
        for ax in range(3): face(ax, 1); face(ax, -1)
        c = (lo + hi) / 2
        for ax in range(3):                                                 # twelve edges, smooth across
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for su in (-1, 1):
                for sv in (-1, 1):
                    A, B, C, E = [np.zeros(3) for _ in range(4)]
                    for q, e in ((A, 0), (B, 0), (C, 1), (E, 1)): q[ax] = hi[ax] - r if e else lo[ax] + r
                    U = lambda k: (hi[u] if su > 0 else lo[u]) - su * r * k; V_ = lambda k: (hi[v] if sv > 0 else lo[v]) - sv * r * k
                    A[u], A[v] = U(0), V_(1); B[u], B[v] = U(1), V_(0); C[u], C[v] = U(1), V_(0); E[u], E[v] = U(0), V_(1); nu, nv = np.zeros(3), np.zeros(3); nu[u] = su; nv[v] = sv; P = [A, B, C, E]; N = [nu, nv, nv, nu]
                    if np.dot(np.cross(P[1] - P[0], P[3] - P[0]), nu + nv) < 0: P = [B, A, E, C]; N = [nv, nu, nu, nv]
                    N = [unit(n * .8 + (nu + nv) * .25) for n in N]; L = np.linalg.norm(P[3] - P[0]); s.add(mat, P, N, unit(P[1] - P[0]), np.array([[0, 0], [r * 1.4, 0], [r * 1.4, L], [0, L]]) / size, [[0, 1, 2], [0, 2, 3]], np.c_[np.ones((4, 3)), [1 - D(p[1]) for p in P]])
        for sx in (0, 1):
            for sy in (0, 1):
                for sz in (0, 1):
                    k = np.array([sx, sy, sz]); e = np.where(k, hi, lo); d = np.where(k, -1, 1) * r; P = [e + d * np.array(q) for q in ((0, 1, 1), (1, 0, 1), (1, 1, 0))]; n = unit(-d); P = P if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), n) > 0 else P[::-1]; s.add(mat, P, [n] * 3, unit(P[1] - P[0]), np.zeros((3, 2)), [[0, 1, 2]])
    def tube(s, mat, pts, r, n=8, cap=True, size=1., dirt=None, closed=False):
        P = np.asarray(pts, float); k = len(P); R = np.broadcast_to(np.asarray(r, float), (k,)); T = np.zeros_like(P)
        for i in range(k): T[i] = unit(P[(i + 1) % k if closed else min(i + 1, k - 1)] - P[(i - 1) % k if closed else max(i - 1, 0)])
        up = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0]); x = unit(np.cross(up, T[0])); L = 0.; V_, N, U, Tn, C = [], [], [], [], []
        for i in range(k):
            x = unit(x - T[i] * (x @ T[i])); y = np.cross(T[i], x); L += np.linalg.norm(P[i] - P[i - 1]) if i else 0
            for j in range(n + 1): a = 2 * math.pi * j / n; d = x * math.cos(a) + y * math.sin(a); V_.append(P[i] + d * R[i]); N.append(d); U.append((j / n * 2 * math.pi * R[i] / size, L / size)); Tn.append(y * math.cos(a) - x * math.sin(a)); C.append((1, 1, 1, 1 - (0 if dirt is None else dirt)))
        F_ = []; m = n + 1
        for i in range(k - 1 + int(closed)):
            for j in range(n): a, b = i * m + j, ((i + 1) % k) * m + j; F_ += [[a, a + 1, b + 1], [a, b + 1, b]]
        if s.st[-1][:3, :3].trace() is not None: s.add(mat, V_, N, np.array([1., 0, 0]), U, F_, C)
        if cap and not closed:
            for i, sg in ((0, -1), (k - 1, 1)): b = i * m; ring = V_[b:b + n]; f = [[0, j, j + 1] for j in range(1, n - 1)]; f = f if sg > 0 else [q[::-1] for q in f]; s.add(mat, ring, [T[i] * sg] * n, x, np.array(ring)[:, :2] / size, f)
    def lathe(s, mat, prof, n=24, size=1., dirt=None):
        """profile (radius, height) from the bottom to the top"""
        pr = np.asarray(prof, float); d = np.gradient(pr, axis=0) if len(pr) > 2 else np.array([pr[1] - pr[0]] * 2); N2 = unit(np.stack([d[:, 1], -d[:, 0]], 1)); a = np.linspace(0, 2 * math.pi, n + 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; V_, N, U, T = [], [], [], []
        for (r, y), (nr, ny), l in zip(pr, N2, L):
            for t in a: V_.append((r * math.cos(t), y, -r * math.sin(t))); N.append((nr * math.cos(t), ny, -nr * math.sin(t))); U.append((t * max(pr[:, 0]) / size, l / size)); T.append((-math.sin(t), 0, -math.cos(t)))
        m = n + 1; F_ = [q for i in range(len(pr) - 1) for j in range(n) for q in ([i * m + j, i * m + j + 1, (i + 1) * m + j + 1], [i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j])]; M = s.st[-1]; q = s.m; s.add(mat, V_, N, np.array(T), U, F_)
    def sheet(s, mat, G, uv=None, both=False, size=1.):
        """a grid of points (rows, columns, 3) with smooth normals"""
        G = np.asarray(G, float); r, c = G.shape[:2]; du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); n = unit(np.cross(du, dv)); f = [q for i in range(r - 1) for j in range(c - 1) for q in ([i * c + j, i * c + j + 1, (i + 1) * c + j + 1], [i * c + j, (i + 1) * c + j + 1, (i + 1) * c + j])]
        if uv is None: uv = np.stack([np.cumsum(np.linalg.norm(du, axis=2), 1), -np.cumsum(np.linalg.norm(dv, axis=2), 0)], 2) / size
        s.add(mat, G.reshape(-1, 3), n.reshape(-1, 3), unit(du).reshape(-1, 3), np.asarray(uv).reshape(-1, 2), f)
        if both: s.add(mat, G.reshape(-1, 3) - n.reshape(-1, 3) * .004, -n.reshape(-1, 3), unit(du).reshape(-1, 3), np.asarray(uv).reshape(-1, 2), [q[::-1] for q in f])
    def tris(s): return sum(len(f) for q in s.m.values() for f in q[4])
class Scene:
    def __init__(s): s.tex = []; s.mat = []; s.name = {}; s.mesh = []; s.inst = []; s.boxes = []; s.steam = []; s.start = (0, 1.65, 0, 0, 0)
    def picture(s, im, srgb=True): s.tex.append((im.shape[1], im.shape[0], 0 if srgb else 1, im)); return len(s.tex) - 1
    def material(s, name, base=(1, 1, 1), rough=1., metal=0., emit=None, power=0., A=None, B=None, E=None, bump=1., size=1., flags=0):
        """A: colour + roughness, B: normal xy + metal + height (or opacity), E: light. size: metres one picture covers. power: brightness"""
        a = s.picture(A) if A is not None else -1; b = s.picture(B, False) if B is not None else -1; e = s.picture(E) if E is not None else -1; mean = 1.
        if E is not None: mean = float((((E[..., :3] / 255.) ** 2.2) @ np.array([.2126, .7152, .0722])).mean())
        em = np.array(emit if emit is not None else (0, 0, 0), float) * power; s.name[name] = len(s.mat); s.mat.append(struct.pack('<4f4f4f3iI', *base, 0, *em, mean if em.sum() > 0 else 0, rough, metal, bump, 1 / size, a, b, e, flags)); s.flags = getattr(s, 'flags', []) + [flags]; return name
    def put(s, me, at=None):
        """a mesh and where its copies stand: list of (x, y, z, yaw) or matrices"""
        solid = {k: q for k, q in me.m.items() if not s.flags[s.name[k]] & GLASS}; glass = {k: q for k, q in me.m.items() if s.flags[s.name[k]] & GLASS}
        for part in (solid, glass):
            if not part: continue
            s.mesh.append(part)
            for a in at or [(0, 0, 0, 0)]:
                M = np.eye(4)
                if np.ndim(a) == 1: x, y, z, w = a[:4]; k = a[4] if len(a) > 4 else 1; M[:3, :3] = np.array([[math.cos(w), 0, math.sin(w)], [0, 1, 0], [-math.sin(w), 0, math.cos(w)]]) * k; M[:3, 3] = (x, y, z)
                else: M = np.asarray(a)
                s.inst.append((len(s.mesh) - 1, M))
    def save(s, path):
        V_, I, G, Ms = [], [], [], []; nv = ni = 0
        for part in s.mesh:
            Ms.append((len(G), len(part)))
            for k, q in part.items():
                p, n, t, uv, f, c = (np.concatenate(z) for z in q[:6]); w = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); f = f[np.linalg.norm(w, axis=1) > 1e-10]; a = np.zeros(len(p), dtype=[('p', '<f4', 3), ('n', '<u4'), ('t', '<u4'), ('uv', '<f4', 2), ('c', 'u1', 4)]); a['p'] = p; a['n'] = octa(n); a['t'] = octa(unit(t - n * (t * n).sum(1, keepdims=True))); a['uv'] = uv; a['c'] = np.round(np.clip(np.c_[np.sqrt(np.clip(c[:, :3], 0, 1)), c[:, 3]], 0, 1) * 255); fl = s.flags[s.name[k]]
                V_.append(a.tobytes()); I.append(f.astype('<u4').tobytes()); G.append((ni, f.size, nv, s.name[k] | (0x80000000 if fl & ALPHA else 0) | (0x40000000 if fl & GLASS else 0))); nv += len(p); ni += f.size
        with open(path, 'wb') as o:
            o.write(b'NXS1' + struct.pack('<9I', len(s.tex), len(s.mat), nv, ni, len(G), len(Ms), len(s.inst), len(s.boxes), len(s.steam)) + struct.pack('<5f', *s.start))
            for w, h, k, im in s.tex: d, n = mips(im, k == 0); o.write(struct.pack('<5I', w, h, n, k, len(d)) + d)
            o.write(b''.join(s.mat) + b''.join(V_) + b''.join(I) + b''.join(struct.pack('<4I', *g) for g in G) + b''.join(struct.pack('<2I', *m) for m in Ms) + b''.join(struct.pack('<I12f', i, *M[:3].ravel()) for i, M in s.inst) + np.array(s.boxes, '<f4').tobytes() + np.array(s.steam, '<f4').tobytes())
        print(path, os.path.getsize(path) // 1048576, 'MB', len(s.tex), 'pictures', ni // 3, 'triangles', len(s.inst), 'instances')
