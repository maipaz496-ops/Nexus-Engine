"""TRAMA 9, techwear: sneaker wall on the left, hanging bays and steel mirrors on the right, tables in the middle, cash desk under a wall screen, fitting rooms in the corner, portals of light overhead."""
FLOOR = 'int_stone'
import math, subprocess, tempfile
from base import shell
import park_interiors as PI, numpy as np
V = PI.V; pi = math.pi
PI.PAL.update(cy='4fe0f5', mg='ff4f9e', ice='dff4ff', conc='8d939c', conc2='858c97', conc3='9aa0a8', joint='50545b', fl1='777b82', fl2='6f7379', fl3='80848a', coal='3a3f4a', iron='4a505c', hull='474d59', smoke='565b66', ash='8b909a', olive='5c6148', sandy='b9ab93', snow='e9ebee', petrol='2f5561', wine='6e3148', volt='d3f03c', warm='ffc98a', orange='ff7a3a', skin='c9ccd2')
A = dict(camp=(0, 0, 704, 352), neon=(704, 0, 320, 160), shoes=(704, 160, 320, 64), fit=(704, 224, 320, 64), new=(704, 288, 320, 64), p0=(0, 352, 176, 256), p1=(176, 352, 176, 256), mir=(352, 352, 128, 384), p2=(480, 352, 256, 256), tick=(0, 608, 352, 40), tick2=(0, 648, 352, 40), box0=(736, 352, 96, 64), box1=(832, 352, 96, 64), box2=(928, 352, 96, 64), tag=(736, 416, 64, 96), pos=(800, 416, 128, 96), chest=(480, 608, 128, 64), floor=(608, 608, 128, 128))
def uv(n): x, y, w, h = A[n]; e = 1.; return ((x + e) / 1024, (y + e) / 768, (x + w - e) / 1024, (y + h - e) / 768)
def pz(k, n, x0, x1, y0, y1, z): z += .008; k.poster([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], uv(n))
def limb(k, m, pts, R, n=6, sx=1., cap=False):
    """tapered tube through points; R: radius at each"""
    P = [V(*p) for p in pts]; C = []
    for i, p in enumerate(P):
        d = PI.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); x = PI.unit(np.cross(d, V(0, .05, 1))); y = np.cross(d, x); C.append([(p + (x * math.cos(t) * sx + y * math.sin(t)) * R[i], x * math.cos(t) + y * math.sin(t)) for t in np.arange(n) * 2 * pi / n])
    for a, b in zip(C, C[1:]):
        for i in range(n): j = (i + 1) % n; k.quad(m, [a[i][0], a[j][0], b[j][0], b[i][0]], [a[i][1], a[j][1], b[j][1], b[i][1]])
    if cap: q = C[-1]; k.quad(m, [q[0][0], q[1][0], q[2][0], q[3][0]]); k.quad(m, [q[0][0], q[3][0], q[4 % n][0], q[5 % n][0]])
def body(k, m, prof, n=8):
    """elliptic body: (y, half width, half depth, z)"""
    A_ = np.arange(n) * 2 * pi / n + pi / n; C = lambda q, t: V(q[1] * math.cos(t), q[0], q[3] + q[2] * math.sin(t)); N = lambda q, t: V(math.cos(t) / q[1], .4, math.sin(t) / q[2])
    for p, q in zip(prof, prof[1:]):
        for i in range(n): a, b = A_[(i + 1) % n], A_[i]; k.quad(m, [C(p, a), C(p, b), C(q, b), C(q, a)], [N(p, a), N(p, b), N(q, b), N(q, a)])
def mannequin(k, c=0):
    """faceless figure, 1.86 m; c chooses the outfit"""
    jk, pt, ac, tr = [('linen:coal', 'linen:iron', 'cy', 'smoke'), ('linen:snow', 'linen:coal', 'mg', 'ash'), ('linen:olive', 'linen:coal', 'orange', 'iron'), ('linen:petrol', 'linen:ash', 'volt', 'coal'), ('linen:wine', 'linen:iron', 'mg', 'coal'), ('linen:sandy', 'linen:coal', 'cy', 'iron')][c]; long = c in (0, 5, 4)
    for s in (-1, 1):
        z = .07 * s * (1 if c % 2 else -1); limb(k, pt, [(s * .10, .90, 0), (s * .125, .52, z * .6 + .03), (s * .13, .13, z)], [.105, .10, .072]); k.box(tr, *sorted((s * .20, s * .245)), .52, .70, z * .5 - .06, z * .5 + .08, 'xXZzYy')                        # cargo pocket
        k.box('coal', s * .13 - .05, s * .13 + .05, .0, .13, z - .10, z + .10, 'xXzZ'); k.box('coal', s * .13 - .05, s * .13 + .05, .0, .075, z + .10, z + .19, 'xXYZ'); k.box('snow', s * .13 - .056, s * .13 + .056, .0, .03, z - .11, z + .20, 'xXZz')
        H = [(s * .15, 1.485, -.01), (s * .225, 1.40, -.01), (s * .275, 1.18, .0 if c % 3 else -.03), (s * .25, .93, .10 if c % 3 else .0)]; limb(k, jk, H, [.04, .072, .068, .055]); h = H[3]; k.box('skin', h[0] - .03, h[0] + .03, h[1] - .13, h[1], h[2] - .035, h[2] + .045, 'xXzZy')
        k.box(ac, *sorted((s * (abs(H[2][0]) + .066), s * (abs(H[2][0]) + .076))), 1.20, 1.23, -.05, .05, 'xXZzYy', .9)
    b = .62 if long else .86; body(k, jk, [(b, .25 if long else .215, .17, 0), (1.05, .20, .135, 0), (1.32, .235, .15, 0), (1.47, .215, .115, -.01), (1.53, .10, .085, -.01)])
    body(k, jk, [(1.50, .105, .10, -.005), (1.63, .095, .095, .0)], 6)                                                                         # stand-up collar
    if c in (0, 4, 2): body(k, jk, [(1.58, .115, .12, -.02), (1.72, .125, .135, -.02), (1.84, .10, .11, -.03), (1.89, .03, .04, -.04)], 8); k.quad('black', [V(-.075, 1.62, .112), V(.075, 1.62, .112), V(.07, 1.80, .10), V(-.07, 1.80, .10)])                                 # hood, dark inside
    else: body(k, 'skin', [(1.60, .055, .06, .0), (1.68, .072, .088, .01), (1.77, .078, .098, .005), (1.85, .055, .07, 0), (1.875, .015, .02, 0)], 8)
    f = lambda y: .155 if y < 1.4 else .13
    k.box(ac, -.008, .008, b + .06, 1.48, .148, .176 if long else .165, 'xXZ', .85); [k.box(tr, *sorted((s * .06, s * .16)), 1.0, 1.13, .12, .165, 'xXZYy') for s in (-1, 1)]
    if c in (1, 3, 5):                                                                                                                      # chest bag on a strap
        k.box('coal', -.12, .10, 1.20, 1.36, .13, .215, 'xXZYy'); pz(k, 'chest', -.11, .09, 1.23, 1.33, .227); k.quad('black', [V(-.20, 1.44, .118), V(-.16, 1.47, .11), V(-.07, 1.35, .172), V(-.11, 1.32, .172)])
    else: k.box('black', -.215, .215, 1.10, 1.14, -.15, .172, 'xXZz'); k.box(ac, -.03, .03, 1.095, 1.145, .174, .182, 'ZxX', .7)
def plinth(k, w, d, h, c='cy'): k.box('plaster:iron', -w / 2, w / 2, .05, h, -d / 2, d / 2, 'xXzZ', top='plaster:ash'); k.box(c, -w / 2 + .03, w / 2 - .03, .03, .05, -d / 2 + .03, d / 2 - .03, 'xXzZ', 1.35); k.solid(-w / 2, w / 2, h, -d / 2, d / 2)
GAR = ['linen:coal', 'linen:iron', 'linen:snow', 'linen:olive', 'linen:petrol', 'linen:smoke', 'linen:sandy', 'leather:coal', 'linen:wine', 'linen:ash']
def hung(k, w, seed, y=1.72, step=.115):
    """a rail of jackets seen from the side; the rail runs along x"""
    r = np.random.default_rng(seed); k.tube('steel', [V(-w / 2, y, 0), V(w / 2, y, 0)], .013, 4); x = -w / 2 + .12; g = GAR[int(r.integers(10))]
    while x < w / 2 - .08:
        if r.random() < .5: g = GAR[int(r.integers(10))]
        l = r.uniform(.72, 1.12); t = r.uniform(.026, .040); q = r.uniform(.23, .27); a, b, c = y - .05, y - .15, y - l; z = q
        F = [(a, .07), (b, .20), (c, z)]
        for (y1, z1), (y0, z0) in zip(F, F[1:]):
            for s in (-1, 1): P = [V(x + s * t, y0, s * z0), V(x + s * t, y0, -s * z0), V(x + s * t, y1, -s * z1), V(x + s * t, y1, s * z1)]; k.quad(g, P)
            k.quad(g, [V(x - t, y0, z0), V(x + t, y0, z0), V(x + t, y1, z1), V(x - t, y1, z1)])
        k.quad(g, [V(x - t * .8, c + .22, z + .035), V(x + t * .8, c + .22, z + .035), V(x + t, b - .02, .215), V(x - t, b - .02, .215)])                                              # sleeve
        if r.random() < .45: yy = c + r.uniform(.24, .34); k.quad(('cy', 'mg', 'ice', 'volt')[int(r.integers(4))], [V(x - t * .8, yy, z + .037), V(x + t * .8, yy, z + .037), V(x + t * .8, yy + .025, z + .036), V(x - t * .8, yy + .025, z + .036)], None, .8)
        if r.random() < .25: k.quad('snow', [V(x + t + .004, b - .16, .24), V(x + t + .004, b - .16, .19), V(x + t + .004, b - .06, .20), V(x + t + .004, b - .06, .25)])
        k.tube('steel', [V(x, a, 0), V(x, y + .02, 0)], .004, 3); x += step + r.uniform(-.01, .02)
def jacket(k, m, ac, tr='iron'):
    """jacket shown from the front on a hanger; top at y = 0, back at z = 0"""
    X = [-.27, -.10, .10, .27]; Z = [.03, .11, .11, .03]
    for i in range(3): k.quad(m, [V(X[i] * .98, -.74, Z[i]), V(X[i + 1] * .98, -.74, Z[i + 1]), V(X[i + 1] * (.62 if i == 2 else 1), -.02 if i != 2 else -.06, Z[i + 1] * .8), V(X[i] * (.62 if i == 0 else 1), -.02 if i != 0 else -.06, Z[i] * .8)], [V(-.4 + i * .3, 0, 1), V(-.1 + i * .3, 0, 1), V(-.1 + i * .3, .2, 1), V(-.4 + i * .3, .2, 1)])
    for s in (-1, 1):
        for a, b in (((.18, -.05, .30, -.16), (.25, -.40, .37, -.42)), ((.25, -.40, .37, -.42), (.27, -.76, .36, -.77))): P = [V(s * b[0], b[1], .06), V(s * b[2], b[3], .03), V(s * a[2], a[3], .03), V(s * a[0], a[1], .06)]; k.quad(m, P if s > 0 else [P[1], P[0], P[3], P[2]])
        k.box(ac, *sorted((s * .28, s * .355)), -.70, -.68, .055, .062, 'Z', .9); k.box(tr, *sorted((s * .06, s * .19)), -.62, -.44, .09, .13, 'xXZYy')
    k.box(m, -.10, .10, -.06, .09, .0, .10, 'xXYZ'); k.box('black', -.06, .06, .0, .085, .101, .108, 'Z'); k.box(ac, -.007, .007, -.72, -.02, .104, .122, 'xXZ', .9); k.tube('steel', [V(-.02, .09, .04), V(.0, .20, .04)], .005, 3)
def sneaker(k, c, s, a):
    """toe towards +x, 0.30 long"""
    B = [(-.15, .035, .045, .16), (-.06, .040, .05, .165), (.03, .045, .045, .105), (.12, .043, .04, .075), (.155, .025, .045, .055)]                                      # x, half width, sole, top
    for (x, w, h, t), (x1, w1, h1, t1) in zip(B, B[1:]):
        for q in (1, -1):
            P = [V(x, 0, q * (w + .008)), V(x1, 0, q * (w1 + .008)), V(x1, h1, q * (w1 + .006)), V(x, h, q * (w + .006))]; Q = [V(x, h, q * w), V(x1, h1, q * w1), V(x1, t1, q * w1 * .62), V(x, t, q * w * .62)]
            if q > 0: k.quad(s, P); k.quad(c, Q)
            else: k.quad(c, [Q[1], Q[0], Q[3], Q[2]])
        k.quad(a if x == -.06 else c, [V(x, t, w * .62), V(x1, t1, w1 * .62), V(x1, t1, -w1 * .62), V(x, t, -w * .62)])
    k.quad(a, [V(-.10, .06, .041), V(-.05, .06, .043), V(-.005, .13, .036), V(-.045, .13, .034)]); k.quad(s, [V(-.15, 0, -.043), V(-.15, 0, .043), V(-.15, .16, .022), V(-.15, .16, -.022)]); k.quad(s, [V(.155, 0, .033), V(.155, 0, -.033), V(.155, .055, -.016), V(.155, .055, .016)])
def shoewall(k, w=4.5):
    h = w / 2; r = np.random.default_rng(8); k.box('plaster:hull', -h, h, .1, 3.02, 0, .06, 'xXYZ'); k.box('coal', -h, h, 0, .30, .06, .42, 'xXYZ'); k.box('cy', -h, h, .02, .035, .42, .426, 'Z', 1.2)
    for i in range(4): x = -h + i * w / 3; k.box('steel:smoke', x - .02, x + .02, .30, 2.98, .06, .12, 'xXZ')
    for j, y in enumerate((.72, 1.16, 1.60, 2.04)):
        k.box('steel:ash', -h, h, y - .025, y, .06, .36, 'yYZxX'); k.box('ice', -h + .04, h - .04, y - .034, y - .026, .28, .32, 'y', 1.4); k.box(('cy', 'warm', 'warm', 'mg')[j], -h, h, y - .019, y - .007, .361, .366, 'Z', 1.1); k.lamp(0, y - .05, .28, h * .95, .03, .42)
        for i in range(9):
            if r.random() < .80:
                c = ('snow', 'coal', 'ash', 'petrol', 'olive', 'sandy', 'wine', 'iron')[int(r.integers(8))]
                with k.at(-h + .27 + i * (w - .54) / 8, y, .21, r.uniform(-.35, .1)): sneaker(k, 'leather:' + c, 'snow' if c != 'snow' or r.random() < .5 else 'coal', ('cy', 'mg', 'volt', 'orange', 'coal')[int(r.integers(5))])
    for i in range(12):                                                                                                                      # boxes under the shelves
        x = -h + .10 + i * (w - .2) / 12; n = 1 + int(r.integers(3)) % 2; [k.box(('coal', 'ash', 'snow')[(i + u) % 3], x + .01, x + .34, .30 + u * .13, .425 + u * .13, .10, .36, 'xXYZ') for u in range(n)]; u = n - 1; pz(k, f'box{(i + u) % 3}', x + .10, x + .26, .32 + u * .13, .41 + u * .13, .372)
    k.box('black', -1.45, 1.45, 2.42, 2.96, .06, .11, 'xXyYZ'); pz(k, 'shoes', -1.40, 1.40, 2.42, 2.96, .125); k.solid(-h, h, 3., 0, .43)
def bay(k, w, seed, c):
    """hanging bay on a wall: steel frame, light, rail, shelf with bags; back at z = 0"""
    h = w / 2; r = np.random.default_rng(seed); k.box('plaster:hull', -h, h, .1, 3.02, 0, .05, 'xXYZ'); [k.box('black', x - .025, x + .025, 0, 3.02, .05, .62, 'xXZ') for x in (-h, h)]; k.box('black', -h, h, 2.02, 2.06, .05, .62, 'yYZ'); k.box('warm', -h + .04, h - .04, 2.008, 2.016, .50, .55, 'y', 1.4); k.lamp(0, 1.99, .60, h * .9, .03, 1.1); k.box(c, -h, h, 2.03, 2.048, .621, .627, 'Z', 1.25)
    k.box('black', -h, h, 0, .16, .05, .60, 'YZ')
    with k.at(0, 0, .34): hung(k, w - .06, seed)
    x = -h + .16                                                                                                                             # bags and boxes above, boots below
    for i in range(3):
        with k.at(-h + (i + .5) * w / 3, 2.06, .34):
            if (i + seed) % 2: k.rbox('leather:' + ('coal', 'olive', 'petrol')[int(r.integers(3))], -.17, .17, 0, .42, -.12, .12, .07); k.box('coal', -.12, .12, .06, .22, .12, .16, 'xXYZ'); k.box(c, -.10, .10, .165, .18, .161, .165, 'Z', .9)
            else: [k.box(('snow', 'coal', 'ash')[(u + i) % 3], -.24 + .02 * u, .22, u * .14, u * .14 + .135, -.16, .16, 'xXYZ') for u in range(3)]; pz(k, f'box{i}', -.10, .10, .16, .26, .172)
    for i in range(4):
        with k.at(-h + .3 + i * (w - .6) / 3, .16, .36, -.2 + .1 * i): sneaker(k, 'leather:' + ('coal', 'snow', 'olive', 'iron')[(i + seed) % 4], 'coal' if i % 2 else 'snow', c)
    k.solid(-h, h, 3., 0, .64)
def mirror(k, w=.86, c='cy'):
    h = w / 2; k.box('steel', -h, h, .05, 3.02, 0, .10, 'xXY'); k.box('steel:smoke', -h, h, 2.62, 3.02, .09, .10, 'Z'); k.box('steel:smoke', -h, h, .05, .14, .09, .10, 'Z'); pz(k, 'mir', -h + .02, h - .02, .14, 2.62, .092); [k.box(c, x - .008, x + .008, .10, 2.98, .10, .122, 'xXZ', 1.3) for x in (-h + .022, h - .022)]; k.solid(-h, h, 3., 0, .12)
def table(k, seed, c, w=1.7, d=.86):
    r = np.random.default_rng(seed); h = w / 2; k.rbox('steel:smoke', -h, h, .70, .76, -d / 2, d / 2, .02); [k.box('black', x - .03, x + .03, 0, .70, -d * .36, d * .36, 'xXzZ') for x in (-h + .16, h - .16)]; k.box('black', -h + .16, h - .16, .20, .235, -.28, .28, 'zZY'); k.box(c, -h + .05, h - .05, .685, .695, -d / 2 + .05, d / 2 - .05, 'xXzZ', 1.2)
    for i in range(4):
        x = -h + .26 + i * (w - .52) / 3
        for z in ((-.20, .20) if i != 3 else (-.20,)):
            n = int(r.integers(2, 5)); g = int(r.integers(10))
            for j in range(n): o = r.uniform(-.008, .008); k.box(GAR[(g + j * (j % 2)) % 10], x - .155 + o, x + .155 + o, .76 + j * .052, .806 + j * .052, z - .15, z + .15 + o, 'xXzZY')
            k.quad('snow', [V(x + .03, .772, z + .165), V(x + .09, .772, z + .165), V(x + .09, .80, z + .163), V(x + .03, .80, z + .163)])
    with k.at(h - .26, .76, .20, .3): k.rbox('leather:coal', -.15, .15, 0, .13, -.10, .10, .05); k.box(c, -.10, .10, .05, .06, .101, .106, 'Z', .9)
    with k.at(0, .76, .02): k.box('black', -.004, .004, 0, .28, -.004, .004, 'xXzZ'); [k.box('black', -.09, .09, .27, .53, a, b, 'xXYyZz') for a, b in ((-.006, .006),)]; pz(k, 'tag', -.08, .08, .28, .52, .018); k.poster([(.08, .28, -.018), (-.08, .28, -.018), (-.08, .52, -.018), (.08, .52, -.018)], uv('tag'))
    for i in range(3): x = -.45 + i * .45; k.box(('wine', 'ash', 'snow')[i], x - .17, x + .17, .235, .36, -.16, .16, 'xXzZY')
    k.solid(-h, h, .8, -d / 2, d / 2)
def curtain(k, x0, x1, y0, y1, z, m, n):
    X = np.linspace(x0, x1, n + 1)
    for i in range(n): a, b = [(.035 if j % 2 else -.035) + z for j in (i, i + 1)]; k.both(m[i % 2], [V(X[i], y0, a), V(X[i + 1], y0, b), V(X[i + 1], y1, b), V(X[i], y1, a)])
def fitting(k):
    """two cubicles, 2.8 wide, 1.45 deep; front at z = 0"""
    for x in (-1.40, 0, 1.36): k.box('plaster:coal', x, x + .05, 0, 2.55, -1.40, 0, 'xXZY')
    k.box('black', -1.40, 1.41, 2.32, 2.95, -.06, 0, 'yYzZxX'); pz(k, 'fit', -1.30, 1.30, 2.38, 2.90, .014); k.box('mg', -1.40, 1.41, 2.315, 2.33, .001, .012, 'Zy', 1.25)
    for i, a in enumerate((-1.35, .05)):
        b = a + 1.31; k.quad('plaster:conc', [V(a, 0, -1.39), V(b, 0, -1.39), V(b, 2.95, -1.39), V(a, 2.95, -1.39)]); pz(k, 'mir', a + .40, b - .40, .25, 2.0, -1.375); [k.box('warm', x, x + .02, .25, 2.0, -1.386, -1.37, 'xXZ', 1.3) for x in (a + .36, b - .38)]; k.lamp((a + b) / 2, 2.2, -.7, .3, .3, 1.0)
        k.tube('steel', [V(a, 2.22, -.10), V(b, 2.22, -.10)], .013, 4); curtain(k, a + (.0 if i else .30), a + (1.30 if i else 1.30), .12, 2.2, -.10, ('linen:petrol', 'linen:smoke') if i else ('linen:wine', 'linen:smoke'), 14 if i else 11)
        with k.at(a + .28, 0, -.95): k.box('steel:smoke', -.20, .20, .42, .46, -.18, .18, 'xXzZY'); k.box('black', -.16, -.13, 0, .42, -.15, .15, 'xXzZ'); k.box('black', .13, .16, 0, .42, -.15, .15, 'xXzZ')
    k.box('black', 1.36, 1.41, .0, 2.32, 0, .02, 'xXZ'); k.box('black', -.02, .07, 1.35, 1.80, 0, .02, 'xXyYZ')
    k.box('black', -1.425, -1.40, .75, 2.25, -1.22, -.18, 'xzZyY'); k.poster([(-1.44, .79, -1.21), (-1.44, .79, -.19), (-1.44, 2.21, -.19), (-1.44, 2.21, -1.21)], uv('p1')); k.box('cy', -1.41, -1.40, .12, 2.9, -.04, -.015, 'xzZ', 1.25)
    for a, c in ((-1.0, 'cy'), (.45, 'mg')): k.box(c, a, a + .5, 2.262, 2.275, .001, .012, 'Zy', 1.1)
    k.solid(-1.42, 1.41, 2.9, -1.40, 0.02)
def desk(k, w=3.6):
    h = w / 2; k.box('plaster:conc', -h, h, .08, 1.00, -.32, .30, 'xXzZ'); k.box('black', -h + .05, h - .05, 0, .08, -.28, .26, 'xXzZ'); k.box('steel:smoke', -h - .03, h + .03, 1.00, 1.05, -.36, .36, 'xXzZyY'); k.box('cy', -h, h, .975, .990, .301, .309, 'Z', 1.35); k.box('mg', -h, h, .05, .07, .27, .29, 'Z', 1.2); k.lamp(0, .97, .42, h * .9, .03, .4)
    for x in np.linspace(-h, h, 5)[1:-1]: k.box('coal', x - .005, x + .005, .08, .97, .300, .312, 'xXZ')
    k.box('black', -.75, .75, .32, .78, .30, .33, 'xXyYZ'); pz(k, 'tick', -.70, .70, .46, .64, .344)
    with k.at(-1.15, 1.05, -.05, .2): k.box('black', -.13, .13, 0, .02, -.10, .10, 'xXZY'); k.box('black', -.02, .02, .02, .16, -.02, .02, 'xXZz'); k.box('coal', -.21, .21, .14, .42, -.035, 0, 'xXyYzZ'); k.poster([(.19, .15, -.048), (-.19, .15, -.048), (-.19, .41, -.048), (.19, .41, -.048)], uv('pos')); pz(k, 'chest', -.12, .12, .22, .34, .012)
    with k.at(-.62, 1.05, .10): k.box('coal', -.05, .05, 0, .04, -.09, .09, 'xXzZY'); k.box('cy', -.035, .035, .041, .045, -.06, .02, 'Y', 1.)
    for x, c, t in ((.75, 'coal', 'cy'), (1.10, 'snow', 'mg')):                                                                                      # paper bags
        with k.at(x, 1.05, .05, .2 if x < 1 else -.15): k.box(c, -.14, .14, 0, .34, -.06, .06, 'xXzZ'); k.quad('black', [V(-.14, .33, .06), V(.14, .33, .06), V(.14, .33, -.06), V(-.14, .33, -.06)]); k.box(t, -.07, .07, .14, .18, .061, .066, 'Z', .9); k.tube(t, [V(-.06, .33, .06), V(-.05, .46, .05), V(.05, .46, .05), V(.06, .33, .06)], .006, 3)
    with k.at(.20, 1.05, .0): [k.box(GAR[(j * 3) % 10], -.17, .17, j * .05, j * .05 + .046, -.14, .14, 'xXzZY') for j in range(3)]
    with k.at(1.55, 1.05, -.12): k.cyl('snow', .036, 0, .10, 7); k.cyl('coal', .038, .10, .112, 7)
    k.tube('black', [V(-1.15, 1.05, -.30), V(-1.0, 1.045, -.37), V(-1.0, .5, -.35), V(-.9, .05, -.36)], .008, 3); k.solid(-h, h, 1.08, -.36, .36)
def led(k, a, b, y, c, w=.05, d=.05):
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz) / 2
    with k.at((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2, math.atan2(-dz, dx)): k.box('black', -L, L, .004, d, -w / 2 - .012, w / 2 + .012, 'zZy'); k.box(c, -L, L, -.006, 0, -w / 2, w / 2, 'yzZ', 1.35)
def wash(k, S, base=.8):
    """coloured spill: every face leans towards the tubes near it (its brightness stays with the baked lamps)"""
    S = [(V(*p), PI.hexc(PI.PAL[c]), w) for p, c, w in S]
    for i, (P, N, tint, u, g) in enumerate(k.f):
        if g: continue
        c = sum(P) / 4; n = N[0]; a = V(.93, .98, 1.10) * base
        for p, col, w in S: d = p - c; l2 = float(d @ d); a = a + col * (w / (l2 + 2.5) * max(.18, float(d @ n) / math.sqrt(l2 + 1e-6)))
        k.f[i] = (P, N, tint * (a / a.max()), u, g)
def build(k):
    k.amb = .60; shell(k, V, 'plaster:conc', back='plaster:conc2', ceil='plaster:smoke', side='plaster:conc')
    # ---- floor of concrete slabs with dark joints
    k.lift = .10; nx, nz = 10, 9; g = np.random.default_rng(3); a, b = 11.68 / nx, 10.56 / nz
    for i in range(nx):
        for j in range(nz): x, z = -5.84 + i * a, -10.84 + j * b; k.quad('plaster:' + ('fl1', 'fl2', 'fl3')[int(g.integers(3))], [V(x, .024, z + b), V(x + a, .024, z + b), V(x + a, .024, z), V(x, .024, z)])
    k.lift = 0.; [k.box('joint', -5.84 + i * a - .012, -5.84 + i * a + .012, 0, .035, -10.8, -.3, 'Y') for i in range(1, nx)]; [k.box('joint', -5.8, 5.8, 0, .035, -10.84 + j * b - .012, -10.84 + j * b + .012, 'Y') for j in range(1, nz)]
    for s, c in ((-1, 'cy'), (1, 'mg')): k.box(c, s * .78 - .015, s * .78 + .015, 0, .047, -7.7, -2.7, 'Y', 1.1)
    k.poster([(-.5, .047, -2.75), (.5, .047, -2.75), (.5, .047, -3.75), (-.5, .047, -3.75)], uv('floor'))
    # ---- concrete joints, ceiling: beams, duct, trays, portals of light
    for s in (-1, 1):
        [k.box('joint', *sorted((s * 5.85, s * 5.836)), .1, 4.2, z - .012, z + .012, 'xX') for z in (-1.55, -3.15, -8.45, -9.6)]; k.box('joint', *sorted((s * 5.85, s * 5.836)), 3.04, 3.064, -10.8, -.4, 'xX'); k.box('joint', *sorted((s * 5.85, s * 5.836)), 1.5, 1.524, -3.1 if s < 0 else -1.5, -.4, 'xX')
        [k.box('joint', *sorted((s * 5.85, s * 5.832)), y - .03, y + .03, z - .03, z + .03, 'xX') for z in (-1.75, -2.95, -5.0, -7.2) for y in ((3.3,) if z < -3 else (.5, 1.25, 3.3))]
        k.box(('cy', 'mg')[s > 0], *sorted((s * 5.84, s * 5.80)), 3.16, 3.19, -10.6, -.6, 'xXyY', 1.3); k.box('black', *sorted((s * 5.85, s * 5.79)), 3.36, 3.76, -8.2, -4.68, 'xXzZyY'); k.poster(([(-5.775, 3.38, -4.70), (-5.775, 3.38, -8.18), (-5.775, 3.74, -8.18), (-5.775, 3.74, -4.70)] if s < 0 else [(5.775, 3.38, -8.18), (5.775, 3.38, -4.70), (5.775, 3.74, -4.70), (5.775, 3.74, -8.18)]), uv('tick' if s < 0 else 'tick2'))
    for z in (-1.35, -3.65, -5.95, -8.25): k.box('steel:iron', -5.85, 5.85, 4.02, 4.24, z - .07, z + .07, 'yzZ')
    for s in (-1, 1):
        k.tube('steel:ash', [V(s * 4.35, 3.78, -.5), V(s * 4.35, 3.78, -10.84)], .20, 8); [k.tube('steel', [V(s * 4.35, 3.78, z), V(s * 4.35, 3.78, z - .07)], .22, 8) for z in (-2.3, -4.9, -7.5)]; k.box('black', *sorted((s * 3.55, s * 3.85)), 3.92, 3.97, -10.8, -.5, 'yxX')
        for i, z in enumerate((-2.0, -4.0, -6.0, -8.0)):                                                                                           # spots on a track
            with k.at(s * 3.2, 3.62, z): k.box('black', -.05, .05, 0, .20, -.05, .05, 'xXzZ'); k.box('ice', -.035, .035, -.004, .0, -.035, .035, 'y', 1.5); k.box('black', -.008, .008, .20, .62, -.008, .008, 'xXzZ')
            k.lamp(s * 3.35, 3.55, z, .1, .1, 1.7)
    for i, z in enumerate((-2.55, -4.35, -6.15, -7.95)):
        c = ('cy', 'ice', 'mg', 'ice')[i]; x, y0, y = 2.55, 2.95, 3.72; led(k, (-x, z), (x, z), y, c, .06, .07)
        for s in (-1, 1): k.box('black', *sorted((s * (x - .03), s * (x + .05))), y0, y + .07, z - .042, z + .042, 'xXzZy'); k.box(c, *sorted((s * (x - .036), s * (x - .03))), y0 + .02, y, z - .03, z + .03, 'zZ' + ('X' if s < 0 else 'x'), 1.35); k.tube('black', [V(s * x, y + .07, z), V(s * x, 4.24, z)], .007, 3)
        k.lamp(0, y - .06, z, x, .04, 4.0)
    for x, z in ((-3, -3), (3, -3), (-3, -8), (3, -8)): k.lamp(x, 2.9, z, 1., 1., 3.6, 0)
    # ---- windows: figures on lit plinths
    for x, z, c, h, y, l in ((-4.55, -1.45, 0, .34, .25, 'cy'), (-3.05, -1.35, 1, .20, -.15, 'mg'), (3.05, -1.35, 3, .20, .2, 'cy'), (4.55, -1.45, 4, .34, -.3, 'mg')):
        with k.at(x, 0, z):
            plinth(k, 1.0, .9, h, l)
            with k.at(0, h, 0, y): mannequin(k, c)
        k.lamp(x, 3.6, z + .5, .1, .1, 2.0)
    # ---- left: neon, sneakers, bench, hero figure
    with k.at(-5.83, 0, -6.05, pi / 2): shoewall(k)
    with k.at(-5.83, 0, -2.75, pi / 2): k.box('black', -.90, .90, 1.95, 2.85, 0, .06, 'xXyYZ'); pz(k, 'neon', -.87, .87, 1.97, 2.83, .075)
    with k.at(-4.05, 0, -6.2, pi / 2): k.rbox('leather:iron', -.85, .85, .36, .46, -.20, .20, .04); [k.box('black', x - .02, x + .02, 0, .36, -.16, .16, 'xXzZ') for x in (-.65, .65)]; k.box('cy', -.80, .80, .345, .357, -.15, .15, 'xXzZ', 1.1); k.solid(-.85, .85, .46, -.2, .2); k.box('snow', .42, .68, .46, .74, -.07, .07, 'xXzZ'); k.box('mg', .48, .62, .57, .61, .071, .076, 'Z', .9); k.quad('black', [V(.42, .73, .07), V(.68, .73, .07), V(.68, .73, -.07), V(.42, .73, -.07)]); k.cyl('snow', .035, .46, .55, 6)
    with k.at(-3.63, .026, -5.75, 2.1): sneaker(k, 'leather:snow', 'coal', 'cy')
    with k.at(-3.55, .026, -6.0, 1.3): sneaker(k, 'leather:snow', 'coal', 'cy')
    with k.at(-4.35, 0, -9.75):
        plinth(k, 1.5, 1.2, .24, 'mg'); k.box('plaster:coal', -1.35, 1.30, .1, 3.3, -1.05, -.98, 'xXYZ'); pz(k, 'p2', -1.05, 1.05, .85, 2.95, -.965)
        with k.at(0, .24, .05, .35): mannequin(k, 5)
        [k.box('mg', a, b, .1, 3.28, -.98, -.96, 'xXZ', 1.25) for a, b in ((-1.33, -1.31), (1.26, 1.28))]; k.lamp(0, 3.3, .7, .2, .2, 2.4)
    for z, n in ((-8.95, 'p0'), (-10.05, 'p1')):                                                                                              # campaign posters in steel frames
        with k.at(-5.83, 0, z, pi / 2): k.box('black', -.47, .47, 1.12, 2.46, 0, .035, 'xXyYZ'); pz(k, n, -.44, .44, 1.15, 2.43, .05)
    # ---- middle: tables with folded clothes, a free rail
    for x, i, c in ((-1.95, 3, 'cy'), (1.95, 7, 'mg')):
        with k.at(x, 0, -4.35): table(k, i, c)
    with k.at(2.15, 0, -7.45, .12):
        hung(k, 1.5, 9, 1.62); [k.tube('steel', [V(x, .02, 0), V(x, 1.62, 0)], .016, 4) for x in (-.76, .76)]; [k.box('black', x - .03, x + .03, 0, .045, -.30, .30, 'xXzZY') for x in (-.76, .76)]; k.box('black', -.76, .76, .14, .165, -.17, .17, 'zZY'); k.solid(-.78, .78, 1.65, -.28, .28)
        for i in range(3):
            with k.at(-.45 + i * .45, .165, .02, -.3): sneaker(k, 'leather:' + ('olive', 'snow', 'coal')[i], 'snow', ('mg', 'cy', 'volt')[i])
    # ---- right: hanging bays and steel mirrors
    for z, f in ((-3.62, lambda: mirror(k, .86, 'cy')), (-5.20, lambda: bay(k, 2.2, 2, 'cy')), (-6.80, lambda: mirror(k, .86, 'mg')), (-8.10, lambda: bay(k, 1.66, 5, 'mg'))):
        with k.at(5.83, 0, z, -pi / 2): f()
    with k.at(5.83, 0, -2.35, -pi / 2):
        k.box('black', -.75, .75, 2.62, 2.66, 0, .22, 'xXyYZ'); k.tube('steel', [V(-.75, 2.45, .16), V(.75, 2.45, .16)], .012, 4)
        for x, m, a in ((-.38, 'linen:olive', 'orange'), (.38, 'linen:snow', 'mg')):
            with k.at(x, 2.26, .10): jacket(k, m, a)
        pz(k, 'new', -.75, .75, 2.70, 3.0, .10); k.box('black', -.78, .78, 2.67, 3.03, .0, .085, 'xXyYZ')
    # ---- back: wall screen, desk, fitting rooms
    with k.at(0, 0, -10.83): k.box('black', -2.72, 2.72, 1.22, 3.98, 0, .10, 'xXyYZ'); pz(k, 'camp', -2.62, 2.62, 1.30, 3.90, .115); k.box('cy', -2.72, 2.72, 1.19, 1.21, .05, .10, 'yZ', 1.3); k.box('steel:smoke', -2.72, 2.72, .1, 1.17, 0, .36, 'xXYZ'); [k.box('black', x - .004, x + .004, .14, 1.14, .361, .366, 'Z') for x in np.linspace(-2.72, 2.72, 7)[1:-1]]; k.solid(-2.72, 2.72, 1.2, 0, .36)
    for i, x in enumerate((-2.2, -1.5, 1.4, 2.2)): k.box(('coal', 'snow', 'ash', 'coal')[i], x - .2, x + .2, 1.171, 1.18, -10.75, -10.5, 'Y')
    with k.at(0, 0, -9.05): desk(k)
    with k.at(4.36, 0, -9.40): fitting(k)
    wash(k, [((0, 3.6, -2.5), 'cy', 2.4), ((0, 3.6, -6.1), 'mg', 2.4), ((-5.4, 1.4, -6), 'cy', .5), ((5.4, 2, -5.2), 'cy', .7), ((5.4, 2, -8), 'mg', .7), ((-4.4, 1.5, -10.6), 'mg', 1.1), ((-5.5, 2.4, -2.7), 'cy', .9), ((5.5, 2.8, -2.3), 'mg', .8), ((0, 2.5, -10.4), 'cy', 1.2)])
JP = "font-family='Noto Sans CJK JP' font-weight='900'"; LA = "font-family='Montserrat' font-weight='900'"; PO = "font-family='Poppins' font-weight='500'"
def art():
    r = np.random.default_rng(5); O = {}; T = lambda s, x, y, z, c, f=LA, a='middle', e='': f"<text x='{x}' y='{y}' font-size='{z}' fill='{c}' {f} text-anchor='{a}' {e}>{s}</text>"; B = lambda x, y, w, h, c, e='': f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{c}' {e}/>"
    G = lambda a, b, w, h, i, d="x2='0' y2='1'": f"<linearGradient id='{i}' {d}><stop stop-color='{a}'/><stop offset='1' stop-color='{b}'/></linearGradient>" + B(0, 0, w, h, f'url(#{i})')
    N = lambda s, x, y, z, c, f=LA, a='middle': T(s, x, y, z, c, f, a, "filter='url(#g)'") + T(s, x, y, z, '#fff', f, a)
    # a hooded figure without a face, 200 wide, 300 high, feet cut
    fig = lambda x, y, s, c, d, l, v, m=1: f"<g transform='translate({x} {y}) scale({s*m} {s})'><path d='M-92 300C-96 210-92 150-66 124L-30 106-34 60C-34 18 34 18 34 60L30 106 66 124C92 150 96 210 92 300z' fill='{c}'/><path d='M34 60L30 106 66 124C92 150 96 210 92 300H40L20 120z' fill='{d}'/><path d='M-24 66C-24 34 24 34 24 66L18 98H-18z' fill='#06070c'/><path d='M-21 66h42l-2 9h-38z' fill='{v}'/><path d='M-30 106L0 128 30 106 24 98 0 114-24 98z' fill='{d}'/><path d='M0 128V300' stroke='{l}' stroke-width='3'/><path d='M-62 190h42v46h-42zM20 190h42v46H20z' fill='none' stroke='{l}' stroke-width='2' opacity='.8'/><path d='M-66 124L40 250M-56 118L52 246' stroke='#06070c' stroke-width='7'/><path d='M-20 172l34-6 6 34-34 6z' fill='#0a0c14' stroke='{l}' stroke-width='2'/><path d='M-90 230l24-4M66 226l24 4' stroke='{v}' stroke-width='5'/></g>"
    rain = lambda w, h, n, c, o=.5: ''.join(f"<path d='M{(x:=int(r.integers(w)))} {(y:=int(r.integers(h)))}l-{(q:=int(r.integers(6, 26)))*.35:.0f} {q}' stroke='{c}' stroke-width='1.3' opacity='{o}'/>" for _ in range(n))
    m = G('#0c2a3e', '#5a1444', 704, 352, 'c0', "x2='1' y2='.4'") + "<circle cx='250' cy='170' r='150' fill='#ff4f9e' opacity='.85'/><circle cx='250' cy='170' r='118' fill='none' stroke='#0c1a2a' stroke-width='2'/>" + ''.join(B(i * 26, h, 20, 352 - h, '#081420', "opacity='.75'") for i, h in enumerate(r.integers(150, 290, 28))) + rain(704, 352, 110, '#bff4ff')
    m += fig(112, 92, .92, '#1d3c4c', '#12242f', '#4fe0f5', '#4fe0f5') + fig(392, 86, .95, '#3a2036', '#221222', '#ff8ac0', '#ffd0e4', -1) + fig(250, 34, 1.12, '#262a36', '#151823', '#dff4ff', '#4fe0f5')
    O['camp'] = m + T('SEGUNDA', 690, 92, 47, '#fff', a='end') + T('PIEL', 690, 140, 47, '#4fe0f5', a='end') + T('第二の皮膚', 690, 188, 32, '#fff', JP, 'end') + B(536, 206, 154, 3, '#ff4f9e') + T('Colección lluvia 09', 690, 232, 16, '#fff', PO, 'end') + T('TRAMA 9', 690, 330, 24, '#fff', a='end') + T('雨具 / 都市 / 夜', 16, 28, 16, '#dff4ff', JP, 'start')
    O['neon'] = B(0, 0, 320, 160, '#0b0d12') + ''.join(B(0, i * 20, 320, 1, '#1a1e28') for i in range(8)) + N('TRAMA', 116, 84, 50, '#4fe0f5') + N('9', 268, 112, 108, '#ff4f9e') + N('都市装備', 116, 130, 32, '#ff4f9e', JP)
    O['shoes'] = B(0, 0, 320, 64, '#0c0f16') + T('CALZADO', 14, 43, 34, '#fff', a='start') + T('靴', 226, 47, 38, '#4fe0f5', JP) + T('36 — 46', 308, 40, 15, '#ff8ac0', PO, 'end')
    O['fit'] = B(0, 0, 320, 64, '#0c0f16') + T('PROBADORES', 14, 41, 24, '#fff', a='start') + T('試着室', 308, 44, 30, '#ff4f9e', JP, 'end')
    O['new'] = G('#ff4f9e', '#7a2cc0', 320, 64, 'nw', "x2='1' y2='0'") + T('NUEVA CÁPSULA', 14, 40, 22, '#fff', a='start') + T('新作', 308, 45, 32, '#fff', JP, 'end')
    O['p0'] = G('#4fe0f5', '#0c2a3e', 176, 256, 'p0') + fig(88, 60, .68, '#1a1e28', '#0c0f16', '#fff', '#ff4f9e') + T('-10°', 88, 44, 38, '#0b0d12')
    O['p1'] = G('#ff4f9e', '#2a0c2a', 176, 256, 'p1') + fig(88, 60, .68, '#e9ebee', '#b8bcc6', '#0b0d12', '#4fe0f5') + T('夜行', 88, 46, 36, '#fff', JP)
    c = B(0, 0, 256, 256, '#10131c') + ''.join(f"<path d='M0 {i*16}H256M{i*16} 0V256' stroke='#1f2636'/>" for i in range(17)) + "<circle cx='128' cy='128' r='96' fill='none' stroke='#ff4f9e' stroke-width='10' filter='url(#g)'/><circle cx='128' cy='128' r='96' fill='none' stroke='#ffd0e4' stroke-width='5'/><circle cx='128' cy='128' r='78' fill='none' stroke='#4fe0f5' stroke-width='2' stroke-dasharray='30 8'/>"
    O['p2'] = c + T('CAPA 09', 14, 28, 20, '#fff', a='start') + T('防水', 242, 32, 26, '#ff4f9e', JP, 'end') + T('20 000 mm', 14, 244, 15, '#4fe0f5', PO, 'start') + T('全天候', 242, 246, 20, '#fff', JP, 'end')
    # what polished steel would give back: soft bands of the room
    O['mir'] = "<linearGradient id='mi' x2='0' y2='1'><stop stop-color='#3a4656'/><stop offset='.32' stop-color='#8b98a8'/><stop offset='.55' stop-color='#68727f'/><stop offset='.74' stop-color='#3c434d'/><stop offset='1' stop-color='#70767f'/></linearGradient>" + B(0, 0, 128, 384, 'url(#mi)') + "<g filter='url(#s)'>" + ''.join(f"<path d='M{20+i*9} {120-i*16}V{40+i*8}H{108-i*9}V{120-i*16}' fill='none' stroke='{q}' stroke-width='5'/>" for i, q in enumerate(('#4fe0f5', '#dff4ff', '#ff4f9e'))) + B(6, 150, 20, 130, '#22262e') + B(96, 160, 26, 120, '#2a2f38') + B(44, 176, 14, 100, '#4a4048') + B(0, 292, 128, 6, '#b8c4d0', "opacity='.5'") + "</g><path d='M-10 330L90 0h26L10 384h-20z' fill='#fff' opacity='.10'/><path d='M60 384L140 110v50L76 384z' fill='#fff' opacity='.08'/>"
    for n, a, b, q in (('tick', 'TRAMA 9 — ARREGLOS EN EL DÍA', '', '#4fe0f5'), ('tick2', '本日入荷 — LLUVIA 09 — 限定', '', '#ff8ac0')): O[n] = B(0, 0, 352, 40, '#07090d') + T(a, 176, 27, 17, q, f="font-family='Montserrat, Noto Sans CJK JP' font-weight='900'")
    for i, (a, b, q) in enumerate((('T9', '42', '#4fe0f5'), ('雨09', '40', '#ff4f9e'), ('VÍA', '38', '#d3f03c'))): O[f'box{i}'] = B(0, 0, 96, 64, '#f2f3f5') + B(0, 0, 96, 14, q) + T(a, 8, 44, 24, '#14161c', "font-family='Montserrat, Noto Sans CJK JP' font-weight='900'", 'start') + T(b, 88, 56, 14, '#14161c', PO, 'end') + ''.join(B(56 + j * 4, 20, 1 + j % 3, 14, '#14161c') for j in range(8))
    O['tag'] = B(0, 0, 64, 96, '#0c0f16') + T('CAPAS', 32, 22, 14, '#fff') + T('重ね着', 32, 42, 14, '#4fe0f5', JP) + T('¥ 8900', 32, 70, 15, '#ff8ac0') + B(12, 80, 40, 3, '#fff')
    O['pos'] = B(0, 0, 128, 96, '#101522') + T('VENTA 0412', 8, 18, 12, '#4fe0f5', a='start') + ''.join(B(8, 28 + i * 13, 60 + i * 7 % 20, 6, '#8b98a8') + B(100, 28 + i * 13, 20, 6, '#dff4ff') for i in range(4)) + B(76, 80, 44, 12, '#ff4f9e')
    O['chest'] = B(0, 0, 128, 64, '#14161c') + T('T—9', 64, 32, 26, '#fff') + T('都市装備', 64, 54, 15, '#4fe0f5', JP)
    O['floor'] = B(0, 0, 128, 128, '#14161c') + "<circle cx='64' cy='64' r='56' fill='none' stroke='#4fe0f5' stroke-width='3'/><path d='M64 22l26 28H74v28H54V50H38z' fill='#dff4ff'/>" + T('ENTRA', 64, 100, 15, '#ff8ac0')
    return O
def picture(path):
    s = "<svg xmlns='http://www.w3.org/2000/svg' width='1024' height='768'><defs><filter id='g' x='-20%' y='-40%' width='140%' height='180%'><feGaussianBlur stdDeviation='7'/></filter><filter id='s'><feGaussianBlur stdDeviation='4'/></filter></defs><rect width='1024' height='768' fill='#0b0d12'/>" + ''.join(f"<svg x='{A[n][0]}' y='{A[n][1]}' width='{A[n][2]}' height='{A[n][3]}' overflow='hidden'>{b}</svg>" for n, b in art().items()) + '</svg>'
    import cv2; d = tempfile.mkdtemp(); open(d + '/a.svg', 'w').write(s); subprocess.check_call(['rsvg-convert', d + '/a.svg', '-o', d + '/a.png']); cv2.imwrite(path, cv2.imread(d + '/a.png'), [cv2.IMWRITE_JPEG_QUALITY, 90])
