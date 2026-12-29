"""The ground of RAGON: mud, sand and snow as nodes; grass, forest floor and gravel with thousands of blades, leaves and stones that are really there, seen from straight above. What sticks out over one edge comes in at the other."""
import math
import numpy as np
from nodos import *
from recetas import material, veins


class Things:
    """many small shapes in one: x, y in tiles, z in metres; colour (linear), a place of their own (for grain), roughness"""
    def __init__(self, metres, seed): self.metres, self.rng, self.p, self.f, self.c, self.l, self.q, self.n = metres, np.random.default_rng(seed), [], [], [], [], [], 0

    def add(self, P, F, C, L, Q):
        """P (k, n, 3) in metres round the tile, F (m, 3) of one shape, C (k, n, 3), L (k, n, 3), Q (k,)"""
        P = P.astype(np.float32).copy(); P[..., :2] /= self.metres; k, n, _ = P.shape; lo, hi = P[..., :2].min(1), P[..., :2].max(1)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                w = (lo[:, 0] + dx < 1) & (hi[:, 0] + dx > 0) & (lo[:, 1] + dy < 1) & (hi[:, 1] + dy > 0); m = int(w.sum())
                if not m: continue
                self.p.append((P[w] + np.array([dx, dy, 0], np.float32)).reshape(-1, 3)); self.f.append((F[None] + (np.arange(m) * n)[:, None, None] + self.n).reshape(-1, 3)); self.c.append(np.broadcast_to(C[w], (m, n, 3)).reshape(-1, 3)); self.l.append(np.broadcast_to(L[w], (m, n, 3)).reshape(-1, 3)); self.q.append(np.repeat(Q[w], n)); self.n += m * n

    def arrays(self): return [np.concatenate(a) for a in (self.p, self.f, self.c, self.l, self.q)]


def turn(P, a):
    """each shape turned about z by its own angle"""
    c, s = np.cos(a)[:, None], np.sin(a)[:, None]; return np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)
def tone(rng, k, stops, spread=.12):
    """k colours along a row of colours, each a little brighter or darker"""
    c = np.array([lin(h)[:3] for h in stops], np.float32); x = rng.random(k) * (len(c) - 1); i = np.minimum(x.astype(int), len(c) - 2); f = (x - i)[:, None]; return (c[i] * (1 - f) + c[i + 1] * f) * (1 + spread * rng.normal(size=(k, 1))).clip(.5, 1.6)
def field(rng, waves=5, top=5):
    """a slow pattern that repeats, about -1..1"""
    k = [(int(rng.integers(-top, top + 1)), int(rng.integers(-top, top + 1)), rng.random() * 6.283) for _ in range(waves)]; return lambda x, y: sum(np.sin(6.2832 * (a * x + b * y) + p) for a, b, p in k) / waves ** .5
def spots(rng, sizes, tries, keep=1.0):
    """places on the tile (0..1, repeating) for discs, the large first, that hardly touch"""
    X, Y, R = np.zeros(len(sizes)), np.zeros(len(sizes)), np.zeros(len(sizes)); n = 0; G = 64; grid = {}
    for r in sizes:
        for _ in range(tries):
            x, y = rng.random(2); g = int(math.ceil((r + sizes[0]) * G)); ok = True; i, j = int(x * G), int(y * G)
            for a in range(-g, g + 1):
                for b in range(-g, g + 1):
                    for q in grid.get(((i + a) % G, (j + b) % G), ()):
                        dx, dy = abs(x - X[q]), abs(y - Y[q]); dx, dy = min(dx, 1 - dx), min(dy, 1 - dy)
                        if dx * dx + dy * dy < ((r + R[q]) * keep) ** 2: ok = False; break
                    if not ok: break
                if not ok: break
            if ok: X[n], Y[n], R[n] = x, y, r; grid.setdefault((i, j), []).append(n); n += 1; break
    return X[:n], Y[:n], R[:n]


# ---------------------------------------------------------------- shapes
def strip(rows, cols):
    i = np.arange((rows - 1) * (cols - 1)); a = i // (cols - 1) * cols + i % (cols - 1); return np.concatenate([np.stack([a, a + 1, a + cols], 1), np.stack([a + 1, a + cols + 1, a + cols], 1)])


def blades(T, x, y, long, wide, stops, tall=.8, dry=0.0, z0=0.0):
    g = T.rng; k = len(x); s = np.linspace(0, 1, 6, dtype=np.float32)[None, :, None]; w = np.array([-1, 0, 1], np.float32)[None, None, :]; lean = g.uniform(.35, 1.0, k)[:, None, None]; bend = g.normal(0, .35, k)[:, None, None]; L, W = long[:, None, None], wide[:, None, None]; X = L * lean * (s * .75 + .25 * s * s) + 0 * w; Y = w * W * .5 * np.sqrt(np.clip(1 - s ** 2.2, 0, 1)) + bend * L * s * s * .5; Z = z0 + L * tall * np.sqrt(np.clip(1 - lean * lean * .85, .02, 1)) * (s - .42 * lean * s * s) + W * .35 * np.abs(w)
    P = turn(np.stack([X, Y, Z], -1).reshape(k, -1, 3), g.random(k) * 6.2832); P[..., 0] += x[:, None] * T.metres; P[..., 1] += y[:, None] * T.metres; c = tone(g, k, stops)[:, None, None, :]; tip = (.34 + .86 * s ** .8)[..., None]; brown = np.array(lin('#b59a5a')[:3], np.float32); d = (g.random(k) < dry)[:, None, None, None] * np.clip((s - .35) * 1.6, 0, 1)[..., None]; C = (c * tip * (1 - .16 * (1 - np.abs(w)))[..., None]) * (1 - d) + brown * tip * d
    lo = np.stack([X * 1 + g.random(k)[:, None, None] * 9, Y * 6, 0 * X + g.random(k)[:, None, None] * 9], -1); T.add(P, strip(6, 3), C.reshape(k, -1, 3), lo.reshape(k, -1, 3), g.uniform(.45, .62, k).astype(np.float32))


def leaves(T, x, y, size, z, stops, lobes=0.0, fat=.30, curl=.10):
    g = T.rng; k = len(x); s = np.linspace(0, 1, 29, dtype=np.float32)[None, :, None]; w = np.linspace(-1, 1, 7, dtype=np.float32)[None, None, :]; n = g.integers(3, 6, k)[:, None, None]; half = np.maximum(np.sin(np.pi * s ** .78), 0) ** .85 * (1 + lobes * np.sin(n * 6.2832 * s + 1.2)) * fat * g.uniform(.75, 1.2, k)[:, None, None]; stalk = np.maximum(half, .012); X = (s - .5) + .03 * np.abs(w) * lobes * 3; Y = w * stalk + .10 * g.normal(size=k)[:, None, None] * (s - .5) ** 2; a, b, c = (g.normal(0, 1, k)[:, None, None] * curl for _ in range(3)); Z = np.abs(a) * 1.6 * w * w * half * 2 + b * (s - .5) ** 2 * 1.8 + c * w * half * 2 + .012 * np.sin(s * 40 + np.abs(w) * 5) * np.abs(w); Z = Z - Z.min((1, 2), keepdims=True); S = size[:, None, None]
    P = turn(np.stack([X * S, Y * S, Z * S + z[:, None, None]], -1).reshape(k, -1, 3), g.random(k) * 6.2832); P[..., 0] += x[:, None] * T.metres; P[..., 1] += y[:, None] * T.metres; c = tone(g, k, stops, .16)[:, None, None, :]; rib = np.exp(-(w / .10) ** 2); vein = .5 + .5 * np.cos((s * 15 - np.abs(w) * 1.6) * 6.2832); shade = 1 + .26 * rib + .10 * (vein ** 4) - .16 * np.abs(w) ** 3; C = c * np.broadcast_to(shade, (k, 29, 7))[..., None]
    lo = np.stack([np.broadcast_to(X, (k, 29, 7)) * S + g.random(k)[:, None, None] * 9, Y * S, np.broadcast_to(g.random(k)[:, None, None] * 9, (k, 29, 7))], -1); T.add(P, strip(29, 7), C.reshape(k, -1, 3), lo.reshape(k, -1, 3), g.uniform(.55, .85, k).astype(np.float32))


def twigs(T, x, y, long, thick, z, stops):
    g = T.rng; k = len(x); s = np.linspace(0, 1, 12, dtype=np.float32)[None, :, None]; a = np.linspace(0, np.pi, 6, dtype=np.float32)[None, None, :]; L, R = long[:, None, None], thick[:, None, None] * .5; wob = sum(g.normal(0, .05 / (i + 1), k)[:, None, None] * np.sin(s * (i + 1) * 3.1416 + g.random(k)[:, None, None] * 6) for i in range(4)); rr = R * (1 - .5 * s) * (1 + .12 * np.sin(s * 37 + g.random(k)[:, None, None] * 6)); X = (s - .5) * L + 0 * a; Y = wob * L + np.cos(a) * rr; Z = z[:, None, None] + np.sin(a) * rr
    P = turn(np.stack([X, Y, Z], -1).reshape(k, -1, 3), g.random(k) * 6.2832); P[..., 0] += x[:, None] * T.metres; P[..., 1] += y[:, None] * T.metres; C = np.broadcast_to(tone(g, k, stops)[:, None, None, :] * (.7 + .4 * np.sin(a))[..., None], (k, 12, 6, 3)); lo = np.stack([X * .3 + g.random(k)[:, None, None] * 9, Y * 3, Z * 3], -1); T.add(P, strip(12, 6), C.reshape(k, -1, 3), lo.reshape(k, -1, 3), np.full(k, .8, np.float32))


def ball(n):
    """a ball of about n x n: the upper half and a little more is enough from above"""
    a, b = np.meshgrid(np.arange(n * 2 + 1) / (n * 2) * 2 * np.pi, np.linspace(0, 1, n) ** 1.0 * np.pi * .62); d = np.stack([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)], -1); return d.reshape(-1, 3).astype(np.float32), strip(n, n * 2 + 1)


def stones(T, x, y, r, z, stops, angular=1.0, detail=12, flat=.70):
    """each cut by its own planes, their edges rubbed round"""
    g = T.rng; k = len(x); D, F = ball(detail); N = g.normal(size=(k, 14, 3)); N /= np.linalg.norm(N, axis=-1, keepdims=True); off = g.uniform(.62, .98, (k, 14)); q = np.einsum('kpi,ni->knp', N, D) / off[:, None, :]; e = 14.0 if angular > .5 else 5.0; rad = 1 / np.maximum((np.maximum(q, 0) ** e).sum(-1) ** (1 / e), .55); rad = rad * (1 + .030 * np.sin(np.einsum('ki,ni->kn', g.normal(size=(k, 3)), D) * 3.1 + g.random((k, 1)) * 6)); sc = np.stack([g.uniform(.95, 1.25, k), g.uniform(.72, .98, k), np.full(k, flat) * g.uniform(.8, 1.15, k)], -1); B = D[None] * rad[..., None] * sc[:, None, :] * (r * T.metres)[:, None, None] / 1.02; t = g.normal(0, .25, k)[:, None]; B = np.stack([B[..., 0], B[..., 1], B[..., 2] + t * B[..., 0]], -1); P = turn(B, g.random(k) * 6.2832); P[..., 2] += z[:, None]; P[..., 0] += x[:, None] * T.metres; P[..., 1] += y[:, None] * T.metres
    c = np.broadcast_to(tone(g, k, stops, .14)[:, None, :], (k, len(D), 3)); lo = B + g.random((k, 1, 3)) * 9; T.add(P, F, c, lo, g.uniform(.62, .86, k).astype(np.float32))


# ---------------------------------------------------------------- what is laid out
def lay_grass():
    T = Things(1.5, 11); g = T.rng; thick = field(g, 6, 4); old = field(g, 6, 3); n = 62000; x, y = g.random(n), g.random(n); d = thick(x, y); w = g.random(n) < np.clip(.93 + .16 * d, .62, 1); x, y, d = x[w], y[w], d[w]; o = old(x, y); L = g.uniform(.035, .085, len(x)) * (1 + .25 * d); W = g.uniform(.0026, .0048, len(x)); a = o + g.normal(0, .9, len(x)) > 1.25; m = g.random(len(x)) < .10
    blades(T, x[~a & ~m], y[~a & ~m], L[~a & ~m], W[~a & ~m], ['#3d6426', '#56822f', '#6f983c', '#8dab50'], dry=.05); blades(T, x[a], y[a], L[a], W[a], ['#55802e', '#8a9c45', '#a8a358'], dry=.35); blades(T, x[m & ~a], y[m & ~a], L[m & ~a] * 1.15, W[m & ~a] * 1.7, ['#36652f', '#4b7f3c', '#669a50'], dry=.02); k = 2600; blades(T, g.random(k), g.random(k), g.uniform(.03, .08, k), g.uniform(.0016, .003, k), ['#9b8a55', '#c2ae74', '#d8c88f'], tall=.10, z0=.002)
    k = 420; cx, cy = g.random(k), g.random(k); w = field(g, 5, 3)(cx, cy) > .35; cx, cy = np.repeat(cx[w], 3), np.repeat(cy[w], 3); q = np.tile(np.arange(3) * 2.094, int(w.sum())) + np.repeat(g.random(int(w.sum())) * 6, 3); s = np.repeat(g.uniform(.010, .017, int(w.sum())), 3); leaves(T, (cx + np.cos(q) * s * .55 / 1.5) % 1, (cy + np.sin(q) * s * .55 / 1.5) % 1, s * 1.15, g.uniform(.045, .060, len(s)), ['#3f7a34', '#5c9a47', '#78ae5c'], fat=.46, curl=.05); return T


def lay_forest():
    T = Things(1.5, 23); g = T.rng; n = 1500; needles = 5200; twigs(T, g.random(needles), g.random(needles), g.uniform(.025, .06, needles), g.uniform(.0012, .0020, needles), g.uniform(.001, .006, needles), ['#5b3a1f', '#8a5a2e', '#b07a40']); m = 2600; blades(T, g.random(m), g.random(m), g.uniform(.02, .05, m), g.uniform(.002, .004, m), ['#33501f', '#587a34', '#7f9448'], dry=.2)
    old, new = ['#2c1d13', '#432b1b', '#5a3a22', '#6b4a2f'], ['#5f3c20', '#805328', '#9c713a', '#763d22', '#ab8c56', '#6d543a']
    for i, (k, z, st, lob, fat) in enumerate(((1900, .002, old, .22, .30), (1300, .008, old + new[:1], .0, .27), (900, .014, new, .24, .31), (520, .020, new, .0, .25), (150, .026, new + ['#8f9a45'], .26, .32))): leaves(T, g.random(k), g.random(k), g.uniform(.035, .085, k), z + g.uniform(0, .006, k), st, lob, fat, .07 + .02 * i)
    k = 130; twigs(T, g.random(k), g.random(k), g.uniform(.06, .32, k), g.uniform(.003, .009, k), g.uniform(.012, .030, k), ['#3a2a1e', '#57432f', '#7d6a50', '#9a8b74']); x, y, r = spots(g, np.sort(g.uniform(.005, .015, 60))[::-1], 20); stones(T, x, y, r, np.full(len(x), .004), ['#55524c', '#7a756b', '#9b958a'], 0, 12); return T


def lay_gravel():
    T = Things(1.2, 37); g = T.rng; st = ['#4f4e50', '#77736d', '#8f8579', '#a59a8a', '#6a6e73', '#b9b1a4', '#7d6a5a', '#97999b']; sizes = np.concatenate([np.sort(g.uniform(.0125, .021, 640))[::-1], np.sort(g.uniform(.0070, .0125, 2600))[::-1], np.sort(g.uniform(.0035, .0070, 7000))[::-1]]); x, y, r = spots(g, sizes, 14, .80); a, b = r >= .0125, (r >= .0070) & (r < .0125); c = r < .0070
    stones(T, x[a], y[a], r[a], r[a] * 1.2 * g.uniform(.30, .75, a.sum()), st, 1, 17); stones(T, x[b], y[b], r[b], r[b] * 1.2 * g.uniform(.2, .9, b.sum()), st, 1, 12); stones(T, x[c], y[c], r[c], r[c] * 1.2 * g.uniform(.1, .8, c.sum()), st, 1, 8); k = 9000; stones(T, g.random(k), g.random(k), g.uniform(.0014, .0034, k), g.uniform(-.001, .002, k), st, 1, 5); return T


def skin(t, col, lo, rough):
    """grain of what is laid out, by its own place"""
    def n(scale, det=4.0): q = new_noise(lo, scale, det); return q
    a, b = n(55.0, 6.0), n(420.0, 3.0); return shade(col, .66 + .42 * a + .26 * b), .0010 * (a - .5) + .0004 * (b - .5), clamp(rough + .18 * (a - .5))


@material('pasto', 'Pasto', 'Grass', 'Suelo', 1.5, things=lay_grass, skin=skin, soft=1.5, relief=.30, dirt=('#101a08', .50, 9))
def grass(t):
    g = t.noise(70, det=7, rough=.66); return ramp(g, [(.25, '#1b140c'), (.5, '#33281a'), (.8, '#57472f')]), .006 * (g - .5), .95, 0.0, 0.0


@material('bosque', 'Suelo de bosque', 'Forest floor', 'Suelo', 1.5, things=lay_forest, skin=skin, soft=1.0, relief=.75, dirt=('#120c07', .60, 10))
def forest(t):
    g = t.noise(60, det=8, rough=.68); moss = step(.50, .60, t.noise(4, det=6, rough=.6)); fur = t.noise(330, det=3); col = ramp(g, [(.25, '#17100a'), (.5, '#2f2115'), (.8, '#523d28')]); col = mix(col, ramp(fur, [(.3, '#2c3d14'), (.55, '#4f6a22'), (.8, '#86983e')]), moss); return col, .008 * (g - .5) + moss * (.004 + .003 * fur), .95, 0.0, 0.0


@material('grava', 'Grava', 'Gravel', 'Suelo', 1.2, things=lay_gravel, skin=skin, soft=1.0, relief=.75, dirt=('#231d16', .50, 8), worn=(.15, 5))
def gravel(t):
    g = t.noise(110, det=7, rough=.68); return ramp(g, [(.25, '#2c241b'), (.5, '#4f4436'), (.8, '#7f7260')]), .003 * (g - .5), .92, 0.0, 0.0


@material('barro', 'Barro', 'Mud', 'Suelo', 1.8, dirt=('#1a120b', .45, 9))
def mud(t):
    at = t.warp(4, .040, 5); at = t.warp(24, .008, 5, at); big = t.noise(4, det=6, rough=.48, at=at); lump = t.noise(15, det=6, rough=.55, at=at); clod = t.noise(46, det=6, rough=.62); grit = t.noise(330, det=5, rough=.72); d1, d2, (a, b, c), _, _ = t.cells(16, seed=3.0, at=at); lumps = step(.02, .26, (d2 - d1) * .5 + (clod - .5) * .16); drag = t.noise(5, 60, 5, .6, at=t.warp(3, .07, 4)); h = .040 * (big - .5) + .017 * (lump - .5) + .0085 * lumps * step(.44, .58, big + (a - .5) * .15) + .0065 * (clod - .5) + .0030 * (drag - .5) + .0015 * (grit - .5)
    level = -.0085; wet = 1.0 - step(level, level + .0030, h); damp = 1.0 - step(level, level + .0130, h); flat = high(h, level + .0004 * (t.noise(9, det=2) - .5)); col = ramp(clod * .5 + grit * .5, [(.28, '#3f2f21'), (.48, '#604a35'), (.68, '#86694c')]); col = hue(col, .5, .85, .82 + .36 * a * lumps); col = mix(col, ramp(grit, [(.3, '#2b1e14'), (.7, '#493521')]), damp * .85); col = mix(col, '#33271b', wet * .75)
    peb = t.cells(60, seed=6.0); size = .07 + .16 * peb[2][1]; edge = peb[0] + (t.noise(150, det=2) - .5) * .10; stone = (1.0 - step(size, size + .05, edge)) * less(.93, peb[2][0]) * (1.0 - wet); col = mix(col, ramp(peb[2][2], [(0, '#5a5247'), (1, '#8f8576')]), stone * .8); return col, flat + stone * .0025, clamp(.90 - .36 * damp - .47 * wet), 0.0, 0.0


@material('arena', 'Arena', 'Sand', 'Suelo', 2.0, dirt=('#8b6a42', .30, 7))
def sand(t):
    at = t.warp(3, .055, 3); at = t.warp(9, .010, 3, at); ph = frac(at[1] * 17.0 + (t.noise(4, det=3, at=at) - .5) * 1.4); wave = step(0, .68, ph) * (1.0 - step(.68, 1.0, ph)); amp = .35 + .65 * step(.34, .60, t.noise(3, det=3)); fine = frac(at[1] * 52.0 + (t.noise(12, det=3) - .5) * 2.2); small = sin(fine * math.pi); soft = t.noise(6, det=6, rough=.5); grain = t.noise(640, det=3, rough=.72); grain2 = t.noise(300, det=4, rough=.7); shell = t.cells(75, seed=2.0); bit = (1.0 - step(.10, .17, shell[0] + (grain2 - .5) * .15)) * less(.955, shell[2][0])
    col = ramp(soft * .30 + wave * amp * .30 + grain * .40, [(.25, '#a5824f'), (.45, '#c7a46c'), (.62, '#dcbf8a'), (.85, '#efdcb2')]); col = mix(col, '#6b5237', step(.68, .76, t.noise(520, det=2)) * .55); col = mix(col, '#fbf1d8', step(.70, .77, t.noise(560, det=2)) * .6); col = mix(col, ramp(shell[2][1], [(0, '#7a6754'), (.5, '#c9b7a0'), (1, '#efe7da')]), bit * .85); return col, .0135 * wave * amp + .0010 * small * amp + .012 * (soft - .5) + .0007 * (grain2 - .5) + .0005 * (grain - .5) + .0030 * bit, .84 + .12 * grain, 0.0, 0.0


@material('nieve', 'Nieve', 'Snow', 'Suelo', 2.0, dirt=('#9db4d6', .45, 14))
def snow(t):
    at = t.warp(4, .05, 4); drift = t.noise(4, det=3, rough=.42, at=at); lump = t.noise(14, det=5, rough=.5, at=at); crumb = t.noise(95, det=5, rough=.62); grain = t.noise(620, det=3, rough=.7); ice = step(.60, .72, t.noise(5, det=6, rough=.6)); d = t.cells(26, seed=4.0); size = .05 + .10 * d[2][1]; clod = (1.0 - step(size * .3, size, d[0] + (crumb - .5) * .09 + (lump - .5) * .08)) * less(.90, d[2][0]); spark = step(.74, .79, t.noise(700, det=1.0))
    col = ramp(drift * .4 + lump * .35 + crumb * .25, [(.28, '#c3d1e6'), (.45, '#dde6f1'), (.62, '#eef2f7'), (.85, '#fafbfc')]); col = shade(col, .94 + .08 * grain); col = mix(col, '#ffffff', spark * .8); return col, .085 * (drift - .5) + .024 * (lump - .5) + .0040 * (crumb - .5) + .0011 * (grain - .5) + .0045 * clod, clamp(.66 - .26 * ice + .14 * grain - .28 * spark), 0.0, 0.0
