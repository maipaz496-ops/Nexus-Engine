"""Walls, roofs, wood, bark and rock seen from close by, drawn here and repeating. Each picture carries its own relief (light from above and the left, dirt in the hollows) so it also has shape on phones that skip the normal map.
The mean colour of each one stays where it was: the tints in src/island.cpp and the picture for afar count on it.   python3 royale/tools/arte/paredes.py [name ...]"""
import math, os, sys, numpy as np, cv2
from scipy.spatial import cKDTree
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/..'); import assets; sys.path.insert(0, assets.R + '/pc/tools'); import telas
N = 2048; rng = np.random.default_rng(66); yy, xx = np.mgrid[0:N, 0:N].astype('f4') / N; ONLY = sys.argv[1:]
MEAN = dict(estuco=(.60, .585, .555), ladrillo=(.334, .113, .074), teja=(.436, .388, .344), madera=(.219, .129, .069), hormigon=(.559, .549, .538), roca=(.17, .155, .135), corteza=(.150, .100, .064))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def f(*a, **k): q = telas.fbm(*a, **k).astype('f4'); z = N // telas.N; m = 8; q = np.pad(q, m, mode='wrap'); return cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)[m * z:-m * z, m * z:-m * z] if z > 1 else q[m:-m, m:-m]
def blur(a, s):
    p = min(N // 2, int(s * 3) + 2); return cv2.GaussianBlur(np.pad(a.astype('f4'), ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), mode='wrap'), (0, 0), s)[p:-p, p:-p]
def cells(n, sx=1., sy=1., warp=0., seed=0, w=(301, 2, 24, 1.7)):
    """Nearest two of n points that repeat: distance to the border between them, and which one it is."""
    r = np.random.default_rng(seed); p = r.random((n, 2)); q = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]) * (sx, sy); t = cKDTree(q); M = 1024; Y, X = np.mgrid[0:M, 0:M].astype('f4') / M
    if warp: a, b = telas.fbm(w[0], *w[1:])[::telas.N // M, ::telas.N // M], telas.fbm(w[0] + 1, *w[1:])[::telas.N // M, ::telas.N // M]; X, Y = X + a * warp, Y + b * warp
    d, i = t.query(np.stack([X.ravel() * sx, Y.ravel() * sy], 1), k=2, workers=-1); g = q[i]; e = ((d[:, 1] ** 2 - d[:, 0] ** 2) / np.maximum(2 * np.linalg.norm(g[:, 1] - g[:, 0], axis=1), 1e-6)).reshape(M, M).astype('f4'); k = (i[:, 0] % n if False else i[:, 0] % n).reshape(M, M); dx = ((X.ravel() * sx - g[:, 0, 0]) / sx).reshape(M, M).astype('f4'); dy = ((Y.ravel() * sy - g[:, 0, 1]) / sy).reshape(M, M).astype('f4')
    up = lambda a, m=cv2.INTER_LINEAR: cv2.resize(np.pad(a, 1, mode='wrap').astype('f4'), None, fx=N // M, fy=N // M, interpolation=m)[N // M:-(N // M), N // M:-(N // M)]
    return up(e), up(k, cv2.INTER_NEAREST).astype(int), up(dx), up(dy)
def relief(h, k, dirt=.9, wide=14, low=.42, high=1.55):      # h in metres of the picture
    g = blur(h, 1.); gx, gy = (np.roll(g, -1, 1) - np.roll(g, 1, 1)) * .5, (np.roll(g, -1, 0) - np.roll(g, 1, 0)) * .5; l = 1 + (gx * .55 + gy * .84) * k; hollow = np.clip((h - blur(h, wide)) * dirt * k / 14, -.45, .22); return np.clip(l, low, high) * (1 + hollow), gx, gy
def out(n, rgb, h, k, nk=2.2, big=True, normal=True, dirt=.9, wide=14, keep=True):
    """rgb as seen (0..1), h height in thousandths of the picture"""
    s, gx, gy = relief(h, k, dirt, wide); L = lin(np.clip(rgb, 0, 1)) * s[..., None]
    if n in MEAN and keep: L *= np.array(MEAN[n]) / L.reshape(-1, 3).mean(0)
    L = np.clip(L, 0, 1).astype('f4'); z = 2048 if assets.HD else 1024; half = L if assets.HD else cv2.resize(L, (1024, 1024), interpolation=cv2.INTER_AREA); assets.ktx(n, np.clip(srgb(half), 0, 1) * 255)
    if big and n != 'roca' and not assets.HD: assets.ktx(n + '_2k', np.clip(srgb(L), 0, 1) * 255)
    if n == 'roca': cv2.imwrite('/tmp/arte_roca_2k.png', np.clip(srgb(L), 0, 1)[..., ::-1] * 255)
    if normal: x, y = [cv2.resize(q * nk, (z, z), interpolation=cv2.INTER_AREA) for q in (-gx, gy)]; l = np.sqrt(x * x + y * y + 1); assets.ktx(n + '_n', (np.dstack([x / l, y / l, 1 / l]) * .5 + .5) * 255, False)
    cv2.imwrite(f'/tmp/arte_{n}.jpg', np.clip(srgb(half), 0, 1)[..., ::-1] * 255); print(n)
want = lambda n: not ONLY or n in ONLY
def bricks(rows, cols, seed, wob):
    r = np.random.default_rng(seed); v = yy * rows + f(seed + 400, 4, 34, 1.2) * wob; q = np.floor(v); u = xx * cols + (q % 2) * .5 + f(seed + 401, 4, 34, 1.2) * wob * .6; p = np.floor(u); jx = r.uniform(-.02, .02, (rows, cols))[q.astype(int) % rows, p.astype(int) % cols]; a, b = np.minimum(u % 1, 1 - u % 1) * cols, np.minimum(v % 1, 1 - v % 1) * rows; W = N / cols, N / rows
    ex, ey = np.minimum(u % 1, 1 - u % 1) * W[0], np.minimum(v % 1, 1 - v % 1) * W[1]; return ex + jx * 40, ey, q.astype(int) % rows, p.astype(int) % cols      # pixels to the edges
if want('ladrillo'):
    R, C = 24, 8; r = np.random.default_rng(7); ex, ey, q, p = bricks(R, C, 7, .022); n1, n2, n3 = f(610, 40, 512, .5), f(611, 8, 120, 1.), f(612, 2, 20, 1.3); rag = n2 * 1.6 + n1 * 1.2; e = np.minimum(ex, ey) - 5.0 + rag; co = np.hypot(np.maximum(14 - ex, 0), np.maximum(14 - ey, 0)); e = np.minimum(e, 15.5 - co + rag); k = ss(0, 4.5, e)
    tone = r.random((R, C))[q, p]; kind = r.random((R, C))[q, p]; tilt = r.normal(0, 1, (R, C))[q, p] * (yy * R % 1 - .5) + r.normal(0, 1, (R, C))[q, p] * .5; pit = ss(1.15, 1.7, f(613, 30, 300, .8)); chip = ss(1.35, 1.6, f(614, 10, 90, 1.) + .35 * (tone - .5)) * (r.random((R, C))[q, p] < .5)
    h = k * (7 + 1.5 * tilt) + 1.0 * n1 * (.4 + .6 * k) + .8 * n2 - 3.2 * pit * k - 5 * chip * k
    pal = np.array([[.66, .31, .22], [.58, .25, .18], [.72, .38, .26], [.47, .22, .18], [.62, .36, .29]])[(kind * 4.999).astype(int)]; b = pal * (.86 + .26 * tone + .055 * n1 + .05 * n2)[..., None]; b = b * (1 - .10 * chip)[..., None] + np.array([.10, .05, .03]) * chip[..., None]; m = np.array([.66, .62, .56]) * (1 + .07 * n1 + .07 * n2)[..., None]; c = m * (1 - k[..., None]) + b * k[..., None]
    lime = ss(1.05, 2.1, n3 + .45 * n2) * .30; c = c * (1 - lime[..., None]) + np.array([.80, .77, .72]) * lime[..., None]; run = np.clip(f(615, 2, 300, 1.1, ax=.05, ay=1.), 0, 3); c *= (1 - .05 * run)[..., None]; out('ladrillo', c, h, .17, 1.0)
if want('estuco'):
    n1, n2, n3, n4 = f(620, 60, 512, .4), f(621, 10, 160, 1.), f(622, 2, 14, 1.3), f(623, 25, 300, .7); m = f(627, 1, 5, 1.5) * .95 + n3 * .38 + n2 * .20 + n4 * .10; gone = ss(1.62, 1.68, m); deep = ss(2.02, 2.09, m + .05 * n1); e, *_ = cells(26, 1, 1, .016, 3); cr = 1 - ss(.0004, .0019, e + .0006 * n4); cr *= ss(.25, 1.1, f(624, 2, 9, 1.2)); e2, *_ = cells(110, 1, 1, .010, 4); cr2 = (1 - ss(.0003, .0012, e2)) * ss(1.0, 1.6, m); cr = np.maximum(cr, .7 * cr2)
    ex, ey, q, p = bricks(32, 10, 9, .05); bk = ss(0, 4, np.minimum(ex, ey) - 4 + n2); tone = np.random.default_rng(3).random((32, 10))[q, p]
    trowel = f(625, 6, 90, 1.2, ax=1., ay=.5); paint = np.array([.83, .82, .80]) * (1 + .018 * n1 + .030 * n2 + .022 * trowel + .012 * n3)[..., None]; under = np.array([.60, .55, .48]) * (1 + .06 * n1 + .06 * n2 + .03 * n4)[..., None]; wall = (np.array([.56, .38, .31]) * (.75 + .5 * tone)[..., None]) * bk[..., None] + np.array([.62, .58, .52]) * (1 - bk[..., None]); wall *= (1 + .08 * n1)[..., None]
    c = paint * (1 - gone[..., None]) + under * gone[..., None]; c = c * (1 - deep[..., None]) + wall * deep[..., None]; near = ss(1.25, 1.62, m) * (1 - gone); c *= (1 - .10 * near)[..., None]; run = np.clip(f(626, 2, 300, 1.1, ax=.04, ay=1.), 0, 3) * ss(-.4, 1., n3); c *= 1 - np.array([.030, .040, .052]) * run[..., None]; c *= (1 - .62 * cr)[..., None]
    h = (1 - gone) * 4.6 + (1 - deep) * 6.0 + bk * 3.5 * deep + .55 * n1 * (.35 + gone) + 1.0 * trowel + .8 * n2 + 1.4 * near * n4 - 5 * cr; out('estuco', c, h, .20, 1.0)
if want('hormigon'):
    n1, n2, n3, n4 = f(630, 70, 512, .4), f(631, 8, 140, 1.), f(632, 2, 12, 1.3), f(633, 20, 260, .8); board = np.floor(yy * 32); tb = np.random.default_rng(4).random(32)[board.astype(int) % 32]; line = ss(0, 3.0, np.minimum(yy * 32 % 1, 1 - yy * 32 % 1) * N / 32); grain = f(634, 3, 400, .9, ax=1., ay=.05)
    jx, jy = np.abs((xx * 2 + .5) % 1 - .5) * N / 2, np.abs((yy * 2 + .5) % 1 - .5) * N / 2; j = np.minimum(jx, jy) + .8 * n2; joint = 1 - ss(2.2, 5, j); hole = np.zeros((N, N), 'f4'); ring = np.zeros((N, N), 'f4')
    for a in range(4):
        for b in range(4): d = np.hypot(xx - (a + .5) / 4, yy - (b + .5) / 4) * N; hole = np.maximum(hole, 1 - ss(13, 15, d)); ring = np.maximum(ring, (1 - ss(19, 22, d)))
    pore = ss(2.0, 2.35, f(635, 60, 420, .7)); e, *_ = cells(9, 1, 1, .02, 12); cr = (1 - ss(.0004, .0017, e + .0005 * n4)) * ss(.2, 1., f(636, 2, 8, 1.2)); spall = ss(1.62, 1.72, f(637, 4, 60, 1.1) + .9 * (1 - ss(0, 60, j)))
    c = np.array([.72, .715, .705]) * (1 + .020 * n1 + .030 * n2 + .055 * n3 + .05 * (tb - .5) + .016 * grain)[..., None]; run = np.clip(f(638, 2, 260, 1.1, ax=.05, ay=1.), 0, 3) * (.45 + .55 * ss(-.5, 1.4, n3)); c *= 1 - np.array([.050, .054, .060]) * run[..., None]; c = c * (1 - spall[..., None]) + np.array([.60, .57, .53]) * (1 + .10 * n4 + .08 * n1)[..., None] * spall[..., None]; c *= (1 - .42 * joint - .72 * hole - .35 * pore - .55 * cr)[..., None].clip(.12, 1); h = -7 * joint - 9 * hole + 1.5 * (ring - hole) + 1.2 * line + 1.1 * (tb - .5) * 3 + .35 * grain + .5 * n1 + .8 * n2 - 3.5 * pore - 4 * cr - 6 * spall + 1.6 * spall * n4; out('hormigon', c, h, .17, 1.0)
if want('teja'):
    R, C = 6, 10; r = np.random.default_rng(8); n1, n2, n3 = f(640, 50, 512, .5), f(641, 8, 140, 1.), f(642, 2, 12, 1.3); v0 = yy * R; u = xx * C; col = np.floor(u).astype(int) % C; off = r.uniform(-.035, .035, (R + 1, C)); x = u % 1 * 2 - 1; bow = .055 * (1 - x * x); v = v0 - off[np.floor(v0).astype(int) % R, col] - bow; q = np.floor(v); row = q.astype(int) % R; t = v % 1
    tone, kind = r.random((R, C))[row, col], r.random((R, C))[row, col]; prof = np.sqrt(np.clip(1 - np.abs(x) ** 2.4, 0, 1)); gap = ss(.90, 1., np.abs(x)); lip = ss(.0, .05, 1 - t); h = prof * 30 + t * 15 * lip + .9 * n1 + 1.4 * n2 - 9 * gap - 6 * (1 - lip); under = 1 - .62 * (1 - ss(.0, .17, t)) * (.6 + .4 * prof)
    c = np.array([.80, .755, .71]) * (.74 + .34 * tone + .045 * n1 + .055 * n2)[..., None]; c = c * np.where(kind[..., None] < .12, .74, 1.); c *= (under * (1 - .55 * gap))[..., None]; moss = ss(.95, 1.9, n3 + .5 * n2 + .9 * (1 - ss(0, .30, t))) * .55; c = c * (1 - moss[..., None]) + np.array([.40, .42, .30]) * (1 + .2 * n1)[..., None] * moss[..., None]; dry = ss(1.2, 2., f(643, 14, 160, .9)) * .22; c = c * (1 - dry[..., None]) + np.array([.90, .88, .82]) * dry[..., None]; out('teja', c, h, .045, .34, dirt=1.4, wide=20)
if want('madera'):
    C = 7; r = np.random.default_rng(9); wob = f(650, 2, 30, 1.4, ax=.3, ay=1.) * 0; u = (xx + wob) * C; col = np.floor(u).astype(int) % C; x = u % 1; cut = r.random(C)[col]; piece = ((yy - cut) % 1 > .52).astype(int); sh = r.random((C, 2))[col, piece]; tone = r.random((C, 2))[col, piece]; ed = np.minimum(x, 1 - x) * N / C; en = np.minimum(np.abs((yy - cut) % 1), np.minimum(np.abs((yy - cut) % 1 - .52), 1 - (yy - cut) % 1)) * N
    knot = np.zeros((N, N), 'f4'); bend = np.zeros((N, N), 'f4')
    for i in range(9):
        cx, cy, R = (r.integers(0, C) + r.uniform(.3, .7)) / C, r.random(), r.uniform(9, 17); dx, dy = ((xx - cx + .5) % 1 - .5) * N, ((yy - cy + .5) % 1 - .5) * N; inside = np.floor((xx + wob) * C) % C == math.floor(cx * C); d = np.sqrt(dx * dx + (dy * .62) ** 2); knot = np.maximum(knot, np.clip(1.25 - d / R, 0, 1) * inside); bend += np.exp(-(d / (R * 3.2)) ** 2) * np.sign(dx) * R * 1.1 * inside
    U = (xx * N + bend + sh * 700) / N; g = f(651, 3, 60, 1.1, ax=.05, ay=1.); L = lambda a: cv2.remap(np.pad(a, ((0, 0), (0, 0)), mode='wrap'), (U * N % N).astype('f4'), ((yy + sh * .7) * N % N).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    fine, wide = L(f(652, 20, 512, .6, ax=.018, ay=1.)), L(f(653, 4, 90, 1., ax=.03, ay=1.)); ring = np.sin((U * C * 5.5 + .55 * L(f(654, 2, 16, 1.3, ax=.12, ay=1.))) * 2 * math.pi); split = ss(1.75, 2.05, L(f(655, 10, 300, .8, ax=.012, ay=1.))); n1, n2 = f(656, 60, 512, .4), f(657, 3, 40, 1.2)
    edge = ss(0, 4.5, ed) * ss(0, 3.5, en); c = np.array([.60, .435, .30]) * (.74 + .42 * tone + .075 * fine + .075 * wide + .055 * ring + .02 * n1)[..., None]; grey = ss(-.2, 1.8, n2 + .5 * wide) * .38; c = c * (1 - grey[..., None]) + np.array([.53, .49, .43]) * (.85 + .25 * tone + .08 * fine)[..., None] * grey[..., None]; c = c * (1 - .62 * knot[..., None]) + np.array([.17, .10, .06]) * .62 * knot[..., None]; c *= (1 - .60 * split)[..., None]
    nail = np.zeros((N, N), 'f4')
    for i in range(C):
        cx = (i + .5) / C
        for k in (0., .52): [nail.__iadd__((1 - ss(5, 7, np.hypot(((xx - cx - s * .042 + .5) % 1 - .5) * N, ((yy - r.random() * 0 - cutv - k - .018 + .5) % 1 - .5) * N))) * 1.) for s in (-1, 1) for cutv in (np.unique(cut[:, int((cx) * N) % N])[0],)]
    nail = np.clip(nail, 0, 1); c = c * (1 - nail[..., None]) + np.array([.20, .17, .15]) * nail[..., None]; c *= (.20 + .80 * edge)[..., None]; h = edge * 9 + (1 - np.abs(x * 2 - 1) ** 6) * 2 + tone * 4 + 1.1 * fine + 1.1 * wide + .7 * ring - 4 * split - 2 * knot + 1.5 * nail; out('madera', c, h, .16, 1.0)
def crag(seed, scale=1.):      # broken rock: flat faces with a slope of their own, in three sizes, cracks between them
    r = np.random.default_rng(seed); H = np.zeros((N, N), 'f4'); C = np.zeros((N, N), 'f4'); T = np.zeros((N, N), 'f4')
    for n, sx, sy, amp, warp, crack in ((14, 1, 1.9, 190, .020, .0050), (70, 1, 1.7, 84, .009, .0026), (420, 1, 1.4, 30, .004, .0013), (2600, 1, 1.2, 9, .0015, 0)):
        e, k, dx, dy = cells(n, sx, sy, warp, seed + n); g = r.normal(0, 1, (n, 2)) * (.8, 1.); o = r.normal(0, 1, n); s = math.sqrt(n); H += amp * (np.clip(g[k, 0], -1.7, 1.7) * dx * s * .55 + np.clip(g[k, 1], -1.7, 1.7) * dy * s * .55 + .40 * o[k]) * (.55 + .45 * ss(0, .10 / s, e)); T += r.normal(0, 1, n)[k] * (.5 if n < 100 else .3)
        if crack: C = np.maximum(C, (1 - ss(crack * .25, crack, e)) * (r.random(n)[k] < .75) * (1. if n < 100 else .6))
    return H, C, T
if want('roca'):
    H, C, T = crag(71); n1, n2, n3 = f(660, 60, 512, .4), f(661, 8, 160, 1.), f(662, 2, 14, 1.3); H = H + 2.2 * n2 + .55 * n1 - 7 * C; lay = f(663, 2, 40, 1.2, ax=1., ay=.12); c = np.array([.505, .485, .455]) * (1 + .055 * T + .045 * n1 + .055 * n2 + .05 * lay)[..., None]; warm = ss(-.3, 1.6, n3 + .3 * T) * .45; c *= 1 + (np.array([1.12, 1.0, .84]) - 1) * warm[..., None]; lich = ss(1.55, 1.8, f(664, 14, 200, 1.) + .25 * n3) * .55; c = c * (1 - lich[..., None]) + np.array([.60, .60, .47]) * (1 + .12 * n1)[..., None] * lich[..., None]; c *= (1 - .62 * C)[..., None]
    np.savez_compressed('/tmp/roca.npz', h=H.astype('f2')); out('roca', c, H, .85, .9, dirt=.10, wide=18)
if want('corteza'):
    e, k, dx, dy = cells(170, 4.0, 1., .010, 81); e2, k2, *_ = cells(800, 3.4, 1., .005, 82); n1, n2, n3 = f(670, 50, 512, .5, ax=.35, ay=1.), f(671, 8, 160, 1., ax=.3, ay=1.), f(672, 2, 12, 1.3); r = np.random.default_rng(5); p = ss(0, .030, e); q = ss(0, .010, e2); h = p * 26 + q * 6 * p + 2.6 * n1 + 3 * n2 + r.random(170)[k] * 7; c = np.array([.50, .40, .31]) * (.70 + .30 * r.random(170)[k] + .08 * r.random(800)[k2] + .06 * n1 + .05 * n2)[..., None]; c = c * (.34 + .66 * p)[..., None] * (.78 + .22 * q)[..., None]; moss = ss(.9, 2., n3 + .35 * n2) * .40 * p; c = c * (1 - moss[..., None]) + np.array([.40, .44, .24]) * (1 + .15 * n1)[..., None] * moss[..., None]; out('corteza', c, h, .055, 1., normal=False, big=False, wide=16)
