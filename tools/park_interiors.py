"""Furniture and rooms of Nexus Park (used by gen_park_models.py). Everything is made of coloured faces whose light is computed here, at build time, and stored as the
brightness axis of one small palette picture: interiors cost the phone one texture read and no lighting."""
import math, contextlib
import numpy as np, cv2
V = lambda *a: np.array(a, np.float64)
COL = dict(white=(236,233,226), cream=(222,208,184), grey=(150,150,150), dark=(48,49,53), black=(24,24,27), oak=(178,132,86), walnut=(112,74,48), terracotta=(186,96,66), mustard=(208,160,56), teal=(44,112,116), navy=(44,60,98),
    blush=(214,160,150), green=(66,112,58), leaf=(92,146,70), leaf2=(52,96,50), red=(176,50,46), blue=(66,118,186), violet=(126,92,164), steel=(168,172,178), glow=(255,240,212), screen=(120,180,220), sand=(200,184,156), pot=(214,208,198), rug=(168,152,136), concrete=(176,174,170), brass=(196,158,92), pink=(218,118,150), shadow=(70,60,52))
ROW = {k: i for i, k in enumerate(COL)}; NR = 32; TOP = 1.3
def palette(path):
    im = np.zeros((NR * 16, 256, 3), np.float32); t = (np.arange(256) + .5) / 256 * TOP
    for k, c in COL.items(): lin = (np.array(c) / 255) ** 2.2; im[ROW[k] * 16:ROW[k] * 16 + 16] = np.clip((lin[None] * t[:, None]) ** (1 / 2.2), 0, 1)[None] * 255
    cv2.imwrite(path, im[..., ::-1])
class Kit:
    def __init__(s, seed=1): s.f = []; s.st = [(V(0, 0, 0), 0.)]; s.r = np.random.default_rng(seed); s.solids = []
    @contextlib.contextmanager
    def at(s, x, y, z, yaw=0.):
        o, a = s.st[-1]; c, q = math.cos(a), math.sin(a); s.st.append((o + V(x * c + z * q, y, -x * q + z * c), a + yaw)); yield s; s.st.pop()
    def w(s, p): o, a = s.st[-1]; c, q = math.cos(a), math.sin(a); return o + V(p[0] * c + p[2] * q, p[1], -p[0] * q + p[2] * c)
    def quad(s, col, P, glow=0): P = [s.w(p) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0]); s.f.append((P, n / max(1e-9, np.linalg.norm(n)), col, glow))
    def box(s, col, x0, x1, y0, y1, z0, z1, faces='xXzZY', glow=0, top=None):
        a = lambda x, y, z: V(x, y, z)
        for f, P in dict(Z=[a(x0,y0,z1),a(x1,y0,z1),a(x1,y1,z1),a(x0,y1,z1)], z=[a(x1,y0,z0),a(x0,y0,z0),a(x0,y1,z0),a(x1,y1,z0)], x=[a(x0,y0,z0),a(x0,y0,z1),a(x0,y1,z1),a(x0,y1,z0)], X=[a(x1,y0,z1),a(x1,y0,z0),a(x1,y1,z0),a(x1,y1,z1)],
                         Y=[a(x0,y1,z1),a(x1,y1,z1),a(x1,y1,z0),a(x0,y1,z0)], y=[a(x0,y0,z0),a(x1,y0,z0),a(x1,y0,z1),a(x0,y0,z1)]).items():
            if f in faces: s.quad(top if top and f == 'Y' else col, P, glow)
    def solid(s, x0, x1, h, z0, z1):
        P = [s.w(V(x, 0, z)) for x in (x0, x1) for z in (z0, z1)]; X = [p[0] for p in P]; Z = [p[2] for p in P]; y = s.st[-1][0][1]; s.solids.append((min(X), max(X), y, y + h, min(Z), max(Z)))
    def legs(s, col, w, d, h, t=.04):
        for x in (-w / 2, w / 2 - t):
            for z in (-d / 2, d / 2 - t): s.box(col, x, x + t, 0, h, z, z + t, 'xXzZ')
    def under(s, w, d): s.quad('shadow', [V(-w/2, .012, d/2), V(w/2, .012, d/2), V(w/2, .012, -d/2), V(-w/2, .012, -d/2)])
    # ---- furniture (front looks to +z)
    def rug(s, w, d, c='rug'): s.quad(c, [V(-w/2, .014, d/2), V(w/2, .014, d/2), V(w/2, .014, -d/2), V(-w/2, .014, -d/2)]); b = .12; s.quad('cream', [V(-w/2+b, .02, d/2-b), V(w/2-b, .02, d/2-b), V(w/2-b, .02, -d/2+b), V(-w/2+b, .02, -d/2+b)])
    def sofa(s, c='teal', w=2.1):
        s.under(w + .1, 1.0); s.box(c, -w/2, w/2, .12, .42, -.45, .42); s.box(c, -w/2, w/2, .42, .86, -.45, -.22); s.box(c, -w/2, -w/2+.18, .42, .62, -.22, .42); s.box(c, w/2-.18, w/2, .42, .62, -.22, .42); n = 3 if w > 1.8 else 1
        for i in range(n): u = (w - .4) / n; x = -w/2 + .2 + i * u; s.box(c, x + .02, x + u - .02, .42, .52, -.22, .40)
        s.box('mustard', -w/2+.24, -w/2+.62, .52, .86, -.24, -.12); s.solid(-w/2, w/2, .8, -.45, .42)
    def chair(s, c='oak'): s.legs('dark', .42, .42, .45); s.box(c, -.22, .22, .45, .49, -.22, .22); s.box(c, -.22, .22, .52, .88, -.22, -.18)
    def table(s, w=1.2, d=.8, h=.74, c='oak', chairs=2, cc='walnut'):
        s.under(w + .5, d + .7); s.box(c, -w/2, w/2, h - .04, h, -d/2, d/2, 'xXzZYy'); s.legs('dark', w - .1, d - .1, h - .04)
        for i in range(chairs):
            x = -w/2 + (i + .5) * w / chairs
            with s.at(x, 0, -d/2 - .22): s.chair(cc)
            with s.at(x, 0, d/2 + .22, math.pi): s.chair(cc)
        s.box('white', -.06, .02, h, h + .10, -.05, .05); s.solid(-w/2, w/2, h, -d/2, d/2)
    def coffee(s): s.under(1.1, .7); s.box('walnut', -.5, .5, .3, .35, -.3, .3, 'xXzZYy'); s.legs('dark', .9, .5, .3); s.box('red', -.2, .1, .35, .38, -.12, .1); s.box('blue', -.16, .08, .38, .41, -.1, .1)
    def plant(s, h=1.5, seed=0):
        s.under(.6, .6); s.box('pot', -.2, .2, 0, .42, -.2, .2); r = np.random.default_rng(seed + 5)
        for i in range(12):
            a = i * 2.4; l = h * r.uniform(.55, .9); o = .25 + .45 * r.random(); d = V(math.cos(a), 0, math.sin(a)); q = V(-d[2], 0, d[0]) * (.07 + .05 * h); b = V(0, .4, 0); m = b + d * o * .5 + V(0, l * .7, 0); e = b + d * o * 1.25 + V(0, l * .72, 0); c = 'leaf' if i % 2 else 'leaf2'
            for P in ([b, m - q, e, m + q], [b, m + q, e, m - q]): s.quad(c, P)
    def shelf(s, w=2.4, h=2.2, d=.34, seed=0, c='oak', dense=.8):
        r = np.random.default_rng(seed); s.under(w + .1, d + .3); s.box(c, -w/2, w/2, 0, h, -d/2, -d/2 + .03, 'Z'); s.box(c, -w/2, -w/2+.04, 0, h, -d/2, d/2); s.box(c, w/2-.04, w/2, 0, h, -d/2, d/2); n = max(2, int(h / .42)); keys = ['red', 'blue', 'mustard', 'teal', 'white', 'navy', 'terracotta', 'green', 'cream', 'violet']
        for i in range(n + 1): y = i * h / n; s.box(c, -w/2, w/2, y - .03, y, -d/2, d/2, 'ZYy')
        for i in range(n):
            x = -w/2 + .07; y = i * h / n
            while x < w/2 - .2:
                k = r.uniform(.10, .34); q = r.random()
                if q < dense: s.box(keys[r.integers(len(keys))], x, min(x + k, w/2 - .05), y, y + h / n * r.uniform(.55, .82), -d/2 + .05, d/2 - .05, 'XZY')
                x += k + (.02 if q < dense else .1)
        s.box(c, -w/2, w/2, 0, h, -d/2 - .001, -d/2, 'z'); s.solid(-w/2, w/2, h, -d/2, d/2)
    def pendant(s, y, drop=.9, c='black', r=.17): s.box('black', -.008, .008, y - drop, y, -.008, .008, 'xXzZ'); s.box(c, -r, r, y - drop - .16, y - drop, -r, r); s.box('glow', -r*.8, r*.8, y - drop - .17, y - drop - .165, -r*.8, r*.8, 'yxXzZ', 1)
    def floorlamp(s): s.box('brass', -.012, .012, 0, 1.5, -.012, .012, 'xXzZ'); s.box('brass', -.14, .14, 0, .03, -.14, .14); s.box('glow', -.19, .19, 1.42, 1.72, -.19, .19, 'xXzZYy', .8)
    def art(s, w, h, y=1.55, seed=0):
        """an original abstract picture hanging at z = 0"""
        r = np.random.default_rng(seed + 77); k = ['terracotta', 'teal', 'mustard', 'navy', 'blush', 'red', 'blue', 'violet', 'green', 'pink']; r.shuffle(k); s.box('black', -w/2 - .04, w/2 + .04, y - h/2 - .04, y + h/2 + .04, 0, .04, 'xXyYZ'); s.box('cream', -w/2, w/2, y - h/2, y + h/2, .04, .055, 'Z')
        for i in range(6): a, b = np.sort(r.uniform(-.46, .46, 2)) * w; c, d = np.sort(r.uniform(-.46, .46, 2)) * h; s.box(k[i], a, b + .05 * w, y + c, y + d + .05 * h, .055, .064 + i * .008, 'Z') if b + .05 * w < w/2 and d + .05 * h < h/2 else None
    def sculpture(s, seed=0):
        r = np.random.default_rng(seed); s.under(.9, .9); s.box('white', -.35, .35, 0, .9, -.35, .35); y = .9; c = ['brass', 'terracotta', 'navy', 'steel', 'violet'][seed % 5]
        for i in range(5): w = r.uniform(.12, .28); h = r.uniform(.12, .3); (cm := s.at(r.uniform(-.06, .06), y, r.uniform(-.06, .06), r.uniform(0, 3))).__enter__(); s.box(c, -w, w, 0, h, -w * .5, w * .5, 'xXzZYy'); cm.__exit__(None, None, None); y += h
        s.solid(-.35, .35, 1.6, -.35, .35)
    def reception(s, w=4., c='oak', t='white'):
        s.under(w + .3, 1.2); s.box(c, -w/2, w/2, 0, 1.06, .1, .4, top=t); s.box(t, -w/2 - .05, w/2 + .05, 1.06, 1.12, .05, .46, 'xXzZYy'); s.box('glow', -w/2, w/2, .06, .10, .4, .41, 'Z', .9); s.box('dark', -w/2, w/2, .70, .74, -.5, .1, 'xXzZYy')
        for x in (-w * .25, w * .25): s.box('black', x - .28, x + .28, .95, 1.30, -.12, -.09, 'xXzZY'); s.box('screen', x - .26, x + .26, .97, 1.28, -.125, -.121, 'z', .7)
        s.solid(-w/2, w/2, 1.1, -.5, .45)
    def elevator(s, h=2.4): s.box('dark', -.75, .75, 0, h + .15, 0, .05, 'xXZY'); s.box('steel', -.6, -.01, 0, h, .05, .07, 'xXZY'); s.box('steel', .01, .6, 0, h, .05, .07, 'xXZY'); s.box('glow', -.12, .12, h + .03, h + .1, .05, .06, 'Z', .9)
    def turnstile(s): s.under(.5, 1.4); s.box('steel', -.12, .12, 0, .98, -.6, .6, top='black'); s.box('leaf', -.05, .05, .981, .985, .35, .5, 'Y', .9); s.box('screen', .12, .62, .35, .9, -.02, .02, 'zZ', .35); s.solid(-.12, .12, 1., -.6, .6)
    def treadmill(s, c='black'): s.under(1., 2.0); s.box('dark', -.4, .4, .05, .2, -.9, .8, top='grey'); s.box('steel', -.42, -.36, .2, 1.3, .55, .62); s.box('steel', .36, .42, .2, 1.3, .55, .62); s.box(c, -.42, .42, 1.2, 1.45, .56, .64); s.box('screen', -.25, .25, 1.25, 1.42, .555, .56, 'z', .8); s.solid(-.42, .42, 1.3, -.9, .8)
    def weights(s):
        s.under(2.2, .8); [s.box('steel', x, x + .06, 0, 1.0, -.25, .25) for x in (-1., .94)]
        for y in (.35, .75): s.box('dark', -1, 1, y, y + .04, -.2, .25, 'xXzZYy'); [s.box(['black', 'red', 'black', 'blue'][i % 4], -.9 + i * .23, -.76 + i * .23, y + .04, y + .2, -.16, .2, 'xXzZY') for i in range(8)]
        s.solid(-1, 1, 1, -.25, .25)
    def desk(s, c='white'): s.under(1.7, 1.4); s.box(c, -.8, .8, .70, .74, -.38, .38, 'xXzZYy'); s.legs('dark', 1.5, .7, .7); s.box('black', -.32, .32, .92, 1.30, .10, .13); s.box('screen', -.30, .30, .94, 1.28, .095, .099, 'z', .75); s.box('black', -.04, .04, .74, .95, .1, .14); s.box('grey', -.2, .2, .74, .755, -.15, 0, 'zZxXY'); s.box('dark', -.24, .24, .44, .5, -.95, -.5, 'xXzZYy'); s.box('dark', -.22, .22, .5, 1.0, -1.0, -.94); s.box('steel', -.03, .03, .05, .44, -.75, -.69, 'xXzZ'); s.solid(-.8, .8, .8, -.38, .38)
    def clothes(s, seed=0):
        r = np.random.default_rng(seed); s.under(1.8, .6); [s.box('brass', x, x + .03, 0, 1.55, -.015, .015, 'xXzZ') for x in (-.85, .82)]; s.box('brass', -.85, .85, 1.52, 1.55, -.015, .015, 'xXzZYy'); k = ['navy', 'cream', 'terracotta', 'dark', 'blush', 'green', 'mustard', 'white']; x = -.78
        while x < .72: d = r.uniform(.05, .1); s.box(k[r.integers(len(k))], x, x + d, 1.5 - r.uniform(.7, 1.1), 1.46, -.24, .24, 'xXzZY'); x += d + .03
        s.solid(-.85, .85, 1.5, -.25, .25)
    def folded(s, seed=0):
        r = np.random.default_rng(seed); s.table(1.6, .9, .8, 'oak', 0); k = ['navy', 'cream', 'terracotta', 'blush', 'green', 'white', 'grey']
        for i in range(4): [s.box(k[r.integers(len(k))], -.7 + i * .37, -.42 + i * .37, .80 + j * .05, .845 + j * .05, -.3, .1) for j in range(r.integers(2, 5))]
    def counter(s, w=4.):
        s.under(w + .2, 1.); s.box('walnut', -w/2, w/2, 0, 1.0, -.35, .35, top='white'); s.box('steel', -w*.3, -w*.3 + .7, 1.0, 1.45, -.25, .2); s.box('red', -w*.3 + .05, -w*.3 + .65, 1.3, 1.42, .2, .21, 'Z'); s.box('screen', w*.05, w*.32, 1.0, 1.35, -.2, .3, 'xXzZY', .45)
        for i in range(4): s.box(['terracotta', 'mustard', 'cream', 'pink'][i], w*.07 + i * .25, w*.07 + .18 + i * .25, 1.05, 1.16, .301, .305, 'Z', .3)
        s.solid(-w/2, w/2, 1.1, -.35, .35)
    def bed(s, c='navy'): s.under(1.8, 2.2); s.box('walnut', -.85, .85, .1, .3, -1., 1.); s.box('white', -.83, .83, .3, .52, -.98, .98); s.box(c, -.86, .86, .34, .56, -.35, 1.); s.box('walnut', -.9, .9, .1, 1.15, -1.06, -1.); [s.box('white', x, x + .6, .52, .66, -.92, -.5) for x in (-.7, .1)]
    def tv(s, w=1.5): s.box('walnut', -w*.65, w*.65, .1, .5, -.2, .2); s.box('black', -w/2, w/2, .75, .75 + w*.58, -.18, -.14); s.box('screen', -w/2 + .03, w/2 - .03, .78, .72 + w*.58, -.139, -.135, 'Z', .7)
    def kitchen(s, w=2.8, c='teal'):
        s.box(c, -w/2, w/2, .08, .9, -.3, .3, top='white'); s.box(c, -w/2, w/2, 1.5, 2.2, -.3, .05, 'xXyZ'); s.box('white', -w/2, w/2, .9, 1.5, -.3, -.29, 'Z'); [s.box('brass', x, x + .2, .72, .74, .3, .32) for x in np.arange(-w/2 + .15, w/2 - .2, .55)]; s.box('black', -.35, .25, .901, .91, -.2, .2, 'Y'); s.box('steel', w/2 - .62, w/2, .08, 2.1, -.3, .34); s.box('glow', -w/2, w/2, 1.48, 1.5, -.05, 0, 'yZ', .9)
    # ---- light
    def bake(s, me, mat, lamps, amb=.30, power=1.0, contact=True):
        P = np.array([f[0] for f in s.f]).reshape(-1, 3); N = np.repeat(np.array([f[1] for f in s.f]), 4, 0); L = np.zeros(len(P)); Q = np.array(lamps)
        for i in range(0, len(P), 4096):
            d = Q[None, :, :3] - P[i:i+4096, None]; r2 = (d ** 2).sum(-1); c = np.clip((d * N[i:i+4096, None]).sum(-1) / np.sqrt(r2), 0, 1); L[i:i+4096] = (c * Q[None, :, 3] / (r2 + 1.2)).sum(1)
        A = amb * (.80 + .20 * N[:, 1] - .12 * np.abs(N[:, 0])); T = A + power * L; T = T / (1 + .25 * T); G = np.repeat([f[3] for f in s.f], 4); T = np.where(G > 0, G * TOP, T); q = me.part(mat)
        for i, (p, n, col, g) in enumerate(s.f):
            b = len(q['p']); v = (ROW[col] * 16 + 8) / (NR * 16)
            for k in range(4): q['p'].append(p[k]); q['n'].append(n); q['t'].append((1., 0., 0., 1.)); q['u'].append((min(.994, max(.006, T[i * 4 + k] / TOP)), v))
            q['i'] += [b, b + 1, b + 2, b, b + 2, b + 3]
# ---------------------------------------------------------------- 16 rooms behind the upper windows: 3 m wide, 3 m high, 4.5 m deep, seen in perspective through the glass
W, H, D = 3., 3., 4.5
def shell(k, wall, floor, back=None, side=None):
    n = 5; e = np.linspace(-D, 0, n + 1); x = np.linspace(-W/2, W/2, 7)
    for a, b in zip(e, e[1:]):
        for i in range(6): k.quad(floor if i % 2 else ('walnut' if floor == 'oak' else floor), [V(x[i], 0, b), V(x[i+1], 0, b), V(x[i+1], 0, a), V(x[i], 0, a)]) if False else k.quad(floor, [V(x[i], 0, b), V(x[i+1], 0, b), V(x[i+1], 0, a), V(x[i], 0, a)]); k.quad('white', [V(x[i], H, a), V(x[i+1], H, a), V(x[i+1], H, b), V(x[i], H, b)])
        for j in range(3): y0, y1 = j, j + 1; k.quad(side or wall, [V(-W/2, y0, b), V(-W/2, y0, a), V(-W/2, y1, a), V(-W/2, y1, b)]); k.quad(side or wall, [V(W/2, y0, a), V(W/2, y0, b), V(W/2, y1, b), V(W/2, y1, a)])
    for i in range(6):
        for j in range(3): k.quad(back or wall, [V(x[i], j, -D), V(x[i+1], j, -D), V(x[i+1], j + 1, -D), V(x[i], j + 1, -D)])
    if floor == 'oak':
        for q in np.arange(-W/2 + .25, W/2, .25): k.quad('walnut', [V(q, .004, 0), V(q + .012, .004, 0), V(q + .012, .004, -D), V(q, .004, -D)])
    k.box('white', -W/2, W/2, 0, .1, -D, -D + .02, 'Z')
def rooms():
    out = []
    def room(f, wall, floor='oak', back=None, side=None, lamp=True, power=1.5):
        k = Kit(len(out) + 1); shell(k, wall, floor, back, side); f(k)
        if lamp:
            with k.at(0, 0, -2.2): k.pendant(H, .55)
        out.append((k, [(0, 2.2, -2.2, 2.6 * power), (0, 2.6, -.6, 1.0), (.9, 1.5, -3.6, .7)]))
    def put(k, x, z, fn, *a, yaw=0., y=0., **q):
        with k.at(x, y, z, yaw): fn(*a, **q)
    def living(c, a):
        def f(k): put(k, 0, -2.0, k.rug, 2.2, 1.8); put(k, -.1, -3.6, k.sofa, c); put(k, -.1, -2.4, k.coffee); put(k, 0, -D, k.art, 1.3, .8, seed=a, y=.25); put(k, 1.15, -3.9, k.plant, 1.6, a); put(k, -1.25, -3.2, k.floorlamp)
        return f
    def tvroom(k): put(k, 0, -4.2, k.tv, 1.7); put(k, -1.2, -4.1, k.plant, 1.4, 3); put(k, 0, -1.4, k.rug, 2.2, 1.6, 'teal'); put(k, 1.2, -4.2, k.shelf, .5, 2.2, seed=4)
    def bedroom(c, a):
        def f(k): put(k, 0, -3.3, k.bed, c); put(k, 0, -D, k.art, 1.0, .6, seed=a, y=.35); put(k, 1.2, -4.1, k.floorlamp); put(k, -1.25, -4.1, k.box, 'oak', -.22, .22, 0, .5, -.2, .2)
        return f
    def kitchen(c):
        def f(k): put(k, 0, -4.15, k.kitchen, 2.8, c); put(k, -.2, -2.2, k.table, 1.4, .8, .74, 'oak', 2)
        return f
    def dining(k): put(k, 0, -2.6, k.table, 1.6, .9, .74, 'walnut', 3, 'mustard'); put(k, 0, -4.3, k.shelf, 2.6, 1.0, seed=6, dense=.4); put(k, 0, -D, k.art, 1.6, .7, seed=9, y=.6)
    def office(k): put(k, -.4, -3.2, k.desk, yaw=math.pi); put(k, .9, -4.25, k.shelf, 1.1, 2.3, seed=7); put(k, -1.2, -4.1, k.plant, 1.3, 8); put(k, -.5, -D, k.art, .8, .8, seed=3, y=.35)
    def office2(k): [put(k, x, z, k.desk, yaw=math.pi) for x, z in ((-.7, -1.9), (.75, -1.9), (-.7, -3.8), (.75, -3.8))]
    def meeting(k): put(k, 0, -2.5, k.table, 2.0, 1.0, .74, 'white', 3, 'dark'); put(k, 0, -4.3, k.tv, 1.8)
    def library(k): put(k, 0, -4.28, k.shelf, 2.9, 2.7, seed=11); put(k, -1.3, -2.8, k.shelf, 2.2, 2.7, seed=12, yaw=math.pi/2); put(k, .5, -2.6, k.sofa, 'terracotta', .9); put(k, 1.2, -3.2, k.floorlamp)
    def gym(k): put(k, -.7, -2.8, k.treadmill, yaw=math.pi); put(k, .6, -2.8, k.treadmill, yaw=math.pi); put(k, 0, -4.2, k.weights)
    def garden(k): [put(k, x, z, k.plant, h, i) for i, (x, z, h) in enumerate(((-1.1, -4, 2.2), (-.3, -4.1, 1.7), (.6, -3.9, 2.3), (1.2, -3.2, 1.5), (-1.2, -2.7, 1.2)))]; put(k, .1, -2.7, k.sofa, 'cream', 1.4)
    def studio(k): put(k, -.8, -3.6, k.art, .9, 1.2, y=0, seed=21); put(k, .5, -4.4, k.art, 1.2, 1.5, seed=22); put(k, .9, -2.8, k.sculpture, 1); put(k, -.9, -2.2, k.table, .8, .5, .74, 'oak', 0)
    room(living('teal', 1), 'white'); room(bedroom('navy', 2), 'blush'); room(kitchen('teal'), 'white', 'concrete'); room(office, 'cream'); room(tvroom, 'grey', back='navy'); room(living('terracotta', 5), 'cream', back='green'); room(library, 'cream'); room(dining, 'white', back='terracotta')
    room(office2, 'white', 'grey', lamp=False, power=2.); room(bedroom('mustard', 7), 'white', back='teal'); room(meeting, 'white', 'grey', back='oak'); room(kitchen('white'), 'sand'); room(gym, 'grey', 'dark', lamp=False, power=2.2); room(garden, 'white', 'concrete', back='sand'); room(studio, 'white', 'concrete'); room(living('blush', 9), 'white', back='mustard')
    return out
def render_rooms(path, pal, raster, MeshT):
    S = 256; Q = 768; atlas = np.zeros((S * 4, S * 4, 3), np.uint8); tx = cv2.cvtColor(cv2.imread(pal), cv2.COLOR_BGR2BGRA)
    for i, (k, lamps) in enumerate(rooms()):
        me = MeshT(); k.bake(me, 'r', lamps, .34); q = me.m['r']; p = np.array(q['p']); z = np.minimum(p[:, 2], 0); sc = D / (D - z); s = np.stack([(.5 + p[:, 0] / W * sc) * Q, (.5 - (p[:, 1] - H / 2) / H * sc) * Q, -z], -1); im = raster(Q, s, q, tx)
        atlas[i // 4 * S:i // 4 * S + S, i % 4 * S:i % 4 * S + S] = cv2.resize(im[..., :3], (S, S), interpolation=cv2.INTER_AREA).clip(0, 255)
    cv2.imwrite(path, atlas, [cv2.IMWRITE_JPEG_QUALITY, 92])
# ---------------------------------------------------------------- walk-in ground floors
def ground_floor(k, x0, x1, z0, z1, h, side, theme, sides):
    """furnishes the storey x0..x1, z0..z1 (floor at the current height); returns the lamps of the bake"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; w, d = x1 - x0, z1 - z0; cw, cd = w * .23, d * .23; core = dict(torre='walnut', oficina='navy', loft='terracotta', gym='dark', tienda='cream', museo='white')[theme]; lamps = []
    gx = np.linspace(x0, x1, max(2, round(w / 4)) + 1); gz = np.linspace(z0, z1, max(2, round(d / 4)) + 1)
    for a, b in zip(gx, gx[1:]):
        for c, e in zip(gz, gz[1:]): k.quad('white' if theme != 'loft' else 'concrete', [V(a, h, c), V(b, h, c), V(b, h, e), V(a, h, e)])
    for a in np.arange(x0 + 3, x1 - 2, 6.):  # lamps
        for c in np.arange(z0 + 3, z1 - 2, 6.):
            if abs(a - cx) < cw + .6 and abs(c - cz) < cd + .6: continue
            lamps.append((a, h - .5, c, 6.5 * (h / 5)));
            if theme in ('loft', 'torre', 'tienda'):
                with k.at(a, 0, c): k.pendant(h, h * .28, 'black' if theme == 'loft' else 'brass', .24)
            else: k.box('glow', a - 1.4, a + 1.4, h - .06, h - .02, c - .08, c + .08, 'xXzZy', 1)
    n = 4
    for a, b in zip(np.linspace(cx - cw, cx + cw, n + 1), np.linspace(cx - cw, cx + cw, n + 1)[1:]): k.box(core, a, b, 0, h, cz - cd, cz + cd, 'zZ')
    for a, b in zip(np.linspace(cz - cd, cz + cd, n + 1), np.linspace(cz - cd, cz + cd, n + 1)[1:]): k.box(core, cx - cw, cx + cw, 0, h, a, b, 'xX')
    k.solid(cx - cw, cx + cw, h, cz - cd, cz + cd)
    def cluster(name, seed):
        r = np.random.default_rng(seed); c = ['teal', 'terracotta', 'navy', 'mustard', 'green'][seed % 5]
        def put(x, z, fn, *a, yaw=0., **q):
            with k.at(x, 0, z, yaw): fn(*a, **q)
        if name == 'lounge': put(0, 0, k.rug, 3.6, 2.8); put(0, -1.1, k.sofa, c); put(0, .1, k.coffee); put(-1.7, .3, k.sofa, 'cream', .95, yaw=1.3); put(1.7, .3, k.sofa, 'cream', .95, yaw=-1.3); put(1.8, -1.4, k.plant, 1.9, seed); put(-1.7, -1.4, k.floorlamp)
        elif name == 'cafe': put(-1.3, .4, k.table, .8, .8, .74, 'oak', 1, c); put(1.3, .4, k.table, .8, .8, .74, 'oak', 1, c); put(0, -1.7, k.table, 1.6, .8, .74, 'walnut', 2, 'dark')
        elif name == 'barra': put(0, -.4, k.counter, 4.2); put(0, -1.9, k.shelf, 4.0, 2.4, seed=seed, dense=.65)
        elif name == 'libros': put(-1.2, -.2, k.shelf, 2.2, 2.2, seed=seed); put(1.2, -.2, k.shelf, 2.2, 2.2, seed=seed + 1); put(0, -1.6, k.shelf, 3.6, 2.2, seed=seed + 2); put(0, 1.4, k.sofa, c, 1.6, yaw=math.pi)
        elif name == 'oficina': [put(x, z, k.desk, yaw=y) for x, z, y in ((-.9, -.5, 0), (.9, -.5, 0), (-.9, .35, math.pi), (.9, .35, math.pi))]; put(2.1, -.2, k.plant, 1.5, seed)
        elif name == 'cintas': [put(x, 0, k.treadmill, yaw=0) for x in (-1.5, -.2, 1.1)]
        elif name == 'pesas': put(0, -.9, k.weights); put(-1, .8, k.box, 'dark', -.2, .2, .4, .5, -.7, .7, 'xXzZYy'); put(-1, .8, k.box, 'red', -.2, .2, 0, .4, -.6, -.5); put(1.2, .8, k.box, 'teal', -.35, .35, 0, .02, -.9, .9)
        elif name == 'ropa': put(-1.2, .5, k.clothes, seed); put(1.2, .5, k.clothes, seed + 1); put(0, -1.2, k.folded, seed)
        elif name == 'zapatos': put(0, -1, k.shelf, 3.4, 1.8, seed=seed, c='white', dense=.6); put(0, .8, k.box, 'cream', -.9, .9, 0, .45, -.3, .3)
        elif name == 'cuadros': k.box('white', -2, 2, 0, 3.2, -.12, .12); k.solid(-2, 2, 3.2, -.12, .12); put(-.95, .12, k.art, 1.4, 1.7, y=1.7, seed=seed); put(.95, .12, k.art, 1.4, 1.1, y=1.7, seed=seed + 1); put(0, -.12, k.art, 2.4, 1.6, y=1.7, seed=seed + 2, yaw=math.pi)
        elif name == 'escultura': put(-1, 0, k.sculpture, seed); put(1.2, -.5, k.sculpture, seed + 2); put(.1, 1.3, k.box, 'oak', -.8, .8, .38, .45, -.2, .2, 'xXzZYy')
    sets = dict(torre=['lounge', 'lounge', 'oficina', 'cafe'], oficina=['lounge', 'oficina', 'cafe', 'oficina'], loft=['cafe', 'libros', 'cafe', 'lounge', 'libros'], gym=['cintas', 'pesas', 'cintas', 'lounge'], tienda=['ropa', 'zapatos', 'ropa', 'lounge'], museo=['cuadros', 'escultura', 'cuadros'])[theme]; i = 0
    for q, (o, dr, nn, L) in enumerate(sides):
        yaw = math.atan2(nn[0], nn[2]); depth = (d / 2 - cd) if abs(nn[2]) > .5 else (w / 2 - cw); half = cw if abs(nn[2]) > .5 else cd; c = max(1, int((L - 5) // 6.4))
        for u in np.arange(-half + 1.6, half - 1.5, 3.2):                                                                        # the core wall: timber panels, pictures, shelves
            if q == side and abs(u) < 7.2: continue
            p = o + dr * (L / 2 + u) - nn * depth; v = int(abs(u) * 7 + q * 3)
            with k.at(p[0], 0, p[2], yaw):
                if v % 3 == 0: k.art(1.9, 1.3, 1.9, v)
                elif v % 3 == 1: [k.box('oak', x, x + .12, 0, min(h, 3.6), 0, .06, 'xXZ') for x in np.arange(-1.4, 1.35, .24)]
                elif theme in ('museo', 'gym'): k.art(1.2, 1.9, 1.9, v + 3)
                else:
                    with k.at(0, 0, .2): k.shelf(2.6, 2.4, seed=v)
        for j, e in [(j, e) for e in ([4.0] if depth < 11 else [3.6, 9.2]) for j in range(c)]:
            a = 2.5 + (j + .5) * (L - 5) / c + (0 if e < 5 else (L - 5) / c * .3); e = min(e, depth * .5) if depth < 11 else e
            if e > 5 and abs(a - L / 2) > half + 1: continue
            if q == side and abs(a - L / 2) < 4.6: continue
            if q > 1 and (a < 7 or a > L - 7): continue                                                                       # corners belong to the long sides
            p = o + dr * a - nn * e
            with k.at(p[0], 0, p[2], yaw): cluster(sets[i % len(sets)], i * 3 + 1)
            i += 1
        if q == side:                                                                                                            # what you meet when you walk in
            p = o + dr * (L / 2) - nn * (depth - 1.6)
            with k.at(p[0], 0, p[2], yaw):
                if theme == 'loft': cluster('barra', 3)
                else: k.reception(4.2, 'oak' if theme != 'gym' else 'red')
                for x in (-3.4, 3.4):
                    with k.at(x, 0, .3): k.plant(2.1, int(x) + 9)
            p = o + dr * (L / 2) - nn * depth
            with k.at(p[0], 0, p[2], yaw):
                for x in (-5.2, 5.2):
                    if abs(x) + .8 < (cw if abs(nn[2]) > .5 else cd):
                        with k.at(x, 0, 0): k.elevator()
                if theme != 'loft':
                    with k.at(0, 0, 0): k.art(3.2, 1.2, 2.6, 40 + len(theme))
            if theme == 'oficina':
                p = o + dr * (L / 2) - nn * min(5., depth * .55)
                with k.at(p[0], 0, p[2], yaw):
                    for x in (-2.4, -1.2, 1.2, 2.4):
                        with k.at(x, 0, 0): k.turnstile()
    return lamps
