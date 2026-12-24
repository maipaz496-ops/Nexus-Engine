# City centre (south-west quadrant) and neighbourhood (north-west quadrant) of Nexus Park. Runs inside gen_park_models.py (exec): Mesh, Bld, PI, tiling, glb, CITY... are defined there.
# Leaves its streets, buildings and street furniture in CN / CNODES / URB for park_zonas.py; writes one piso_<kind>.glb per kind of storey, the lift and the doors, and the data the game needs (CENTRO).
import functools, importlib
import park_pisos as PP
FL = .055; Yb = K                                                                 # thickness of the indoor floor; height of the paved blocks
CN = {}; CNODES = []; CSOL = []; CROOMS = []; PLACES = []
def rotbox(b, x, y, z, yaw):
    c, s = round(math.cos(yaw)), round(math.sin(yaw)); P = [(x + a * c + e * s, z - a * s + e * c) for a in b[:2] for e in b[4:6]]; X = [p[0] for p in P]; Z = [p[1] for p in P]; return [round(float(v), 3) for v in (min(X), max(X), b[2] + y, b[3] + y, min(Z), max(Z))]
def beam(me, mat, p, q, w=.08, d=None):
    """square bar between two points"""
    p, q = V(*p), V(*q); d = d or w; u = unit(q - p); a = unit(np.cross(u, V(0, 1, 0) if abs(u[1]) < .95 else V(1, 0, 0))) * w / 2; b = unit(np.cross(u, a)) * d / 2
    for n, t in ((a, b), (b, -a), (-a, -b), (-b, a)): me.rect(mat, p + n - t, 2 * t, q - p, unit(n))
def tube(me, mat, c, r, h, n=10, r1=None, cap=True, uv=1.):
    """upright round column"""
    r1 = r if r1 is None else r1; c = V(*c); A = np.linspace(0, 2 * math.pi, n + 1); D = lambda t: V(math.cos(t), 0, -math.sin(t))
    for a, b in zip(A, A[1:]): me.quad(mat, [c + D(a) * r, c + D(b) * r, c + D(b) * r1 + V(0, h, 0), c + D(a) * r1 + V(0, h, 0)], [D(a), D(b), D(b), D(a)], unit(D(b) - D(a)), [(a / 6.283 * uv, 1), (b / 6.283 * uv, 1), (b / 6.283 * uv, 0), (a / 6.283 * uv, 0)])
    if cap:
        for i in range(0, n - 1, 2): P = [c + V(0, h, 0)] + [c + D(A[min(i + j, n)]) * r1 + V(0, h, 0) for j in range(3)]; me.quad(mat, P, V(0, 1, 0), V(1, 0, 0), [(.5, .5)] * 4)
def plate(me, mat, c, u, v, w, h, uv, n=None):
    """picture: centre c, unit vectors right u and up v"""
    c, u, v = V(*c), V(*u), V(*v); x0, y0, x1, y1 = uv; me.quad(mat, [c - u * w / 2 - v * h / 2, c + u * w / 2 - v * h / 2, c + u * w / 2 + v * h / 2, c - u * w / 2 + v * h / 2], n if n is not None else np.cross(u, v), u, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])
sign_uv = lambda i: (i % 2 * .5 + .002, .5 + i // 2 * .0625 + .001, i % 2 * .5 + .498, .5 + i // 2 * .0625 + .0615)
tile_uv = lambda i: (i * .125 + .001, .8755, i * .125 + .124, .9995)
def sign(s, i, c, d, n, w, lit=True):
    """name board: dark box with a lit face; c = centre on the wall"""
    h = w / 8; c, d, n = V(*c), V(*d), V(*n); s.obox('metal', c - V(0, h / 2, 0), d, n, -w / 2 - .06, w / 2 + .06, -.06, h + .06, 0, .22); plate(s.me, 'cartel', c + n * .225, d, (0, 1, 0), w, h, sign_uv(i))
def antenna(me, x, y, z, h, seed=0, lod=0):
    """lattice mast with panels, dishes and a warning light"""
    R0 = [V(math.cos(a), 0, math.sin(a)) for a in (.5, .5 + 2.094, .5 + 4.189)]; o = V(x, y, z); w = lambda t: .62 - .42 * t
    if lod: beam(me, 'metal', o, o + V(0, h, 0), .35); return
    for r in R0: beam(me, 'metal', o + r * w(0), o + r * w(1) + V(0, h, 0), .07)
    n = int(h / 1.1)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for j in range(3): beam(me, 'metal', o + R0[j] * w(a) + V(0, h * a, 0), o + R0[(j + 1) % 3] * w(b) + V(0, h * b, 0), .035)
    beam(me, 'metal', o + V(0, h, 0), o + V(0, h + 2.2, 0), .05); tube(me, 'baliza', o + V(0, h + 2.2, 0), .11, .22, 6); tube(me, 'baliza', o + V(.5, h * .5, 0), .09, .18, 6)
    for i in range(3): a = .5 + 1.047 + i * 2.094; q = o + V(math.cos(a) * .55, h * .80, math.sin(a) * .55); me.box('white', q - V(.13, .75, .13), q + V(.13, .75, .13)); q = q - V(0, h * .22, 0); me.box('white', q - V(.12, .5, .12), q + V(.12, .5, .12))
    for i, (yy, a) in enumerate(((.38, 0.), (.52, 2.2))): dish(me, o + V(math.cos(a) * .8, h * yy, math.sin(a) * .8), V(math.cos(a), .05, math.sin(a)), .55)
def dish(me, c, n, r, foot=None):
    c, n = V(*c), unit(V(*n)); u = unit(np.cross(V(0, 1, 0), n)); v = np.cross(n, u); A = np.linspace(0, 2 * math.pi, 11); P = lambda q, t, d: c + (u * math.cos(t) + v * math.sin(t)) * q + n * d
    for a, b in zip(A, A[1:]): me.quad('white', [P(.02, a, 0), P(.02, b, 0), P(r, b, r * .32), P(r, a, r * .32)], n, u, [(0, 0), (.1, 0), (.1, .1), (0, .1)]); me.quad('white', [P(r, a, r * .32), P(r, b, r * .32), P(.02, b, -.02), P(.02, a, -.02)], -n, u, [(0, 0), (.1, 0), (.1, .1), (0, .1)])
    beam(me, 'metal', c, c + n * r * .8, .03)
    if foot is not None: beam(me, 'metal', c, V(*foot), .07)
def deck(s, W, D, y, name, seed, mast=9., tall=True):
    """walkable roof: paved deck with a glass rail, lift house, lounge, plants, solar field, tanks, antennas"""
    x0, x1, z0, z1 = -W, W, -D, D; me = s.me; lod = s.lod; tiling(me, y, x0, x1, z0, z1, 'pavers', [(-1.45, 1.45, -PP.CW - PP.LIFT[1], -PP.CW, 'band'), (x0, x1, z0, -5.4, 'gravel')]); s.solid(x0, x1, y - .4, y, z0, z1)
    for (o, d, n, L) in s.sides(x0, x1, z0, z1): s.obox('concrete', o, d, n, 0, L, y - .4, y + .28, -.28, 0, 'ftb'); s.obox('concrete', o, d, n, 0, L, y - .4, y + .28, -.28, 0, 'l'); s.me.rect('concrete', o + d * L - n * .28 + V(0, y, 0), -d * L, V(0, .28, 0), -n); s.obox('vidrio', o, d, n, 0, L, y + .28, y + 1.30, -.16, -.12, 'f') if not lod else None; s.me.rect('vidrio', o + d * L - n * .16 + V(0, y + .28, 0), -d * L, V(0, 1.02, 0), -n) if not lod else None; s.obox('metal', o, d, n, 0, L, y + 1.30, y + 1.36, -.18, -.10, 'ftb'); s.me.rect('metal', o + d * L - n * .18 + V(0, y + 1.30, 0), -d * L, V(0, .06, 0), -n); p, q = o, o + d * L - n * .28; s.solid(min(p[0], q[0]), max(p[0], q[0]), y, y + 1.9, min(p[2], q[2]), max(p[2], q[2]))
    a, dp = PP.LIFT; zc = -PP.CW; H = 3.1; w = 2.2                                                                                       # lift house
    s.box('white', -w, w, y, y + H, zc - dp - .3, zc, 'xXzY', top='gravel'); [s.box('wood', u, v, y, y + H, zc - .05, zc + .02, 'Zx' if u > 0 else 'ZX') for u, v in ((-w, -.78), (.78, w))]; s.box('wood', -.78, .78, y + 2.3, y + H, zc - .05, zc + .02, 'Zy'); s.box('white', -w - .3, w + .3, y + H, y + H + .22, zc - dp - .6, zc + 1.6, 'xXzZYy'); s.box('led', -w, w, y + H - .03, y + H, zc + .9, zc + .96, 'y')
    for u, v, p, q in ((-w, -.78, zc - .15, zc), (.78, w, zc - .15, zc), (-w, -a, zc - dp - .3, zc), (a, w, zc - dp - .3, zc), (-w, w, zc - dp - .3, zc - dp)): s.solid(u, v, y, y + H, p, q)
    antenna(me, -W + 5.0, y, -D + 2.6, mast, seed, lod); s.solid(-W + 4.3, -W + 5.7, y, y + 3, -D + 1.9, -D + 3.3)
    if lod: return
    for x in np.arange(-W + 9, W - 2, 3.9):                                                                                              # solar field and air handlers behind the lift
        if abs(x) < 2.6: continue
        me.rect('solar', V(x - 1.7, y + .35, -D + 3.4), V(3.4, 0, 0), V(0, .8, -1.8), unit(V(0, 1.8, .8))); s.box('metal', x - 1.6, x + 1.6, y, y + .35, -D + 3.2, -D + 3.3); s.solid(x - 1.7, x + 1.7, y, y + 1.2, -D + 1.5, -D + 3.5)
    s.box('concrete', 5.0, 8.2, y, y + 1.5, -5.0, -3.4); s.solid(5, 8.2, y, y + 1.5, -5, -3.4); [tube(me, 'metal', (5.9 + i * 1.4, y + 1.5, -4.2), .5, .12, 10) for i in range(2)]; dish(me, (3.6, y + 1.7, -4.6), (.5, .6, -.6), .75, (3.6, y, -4.6)); dish(me, (-3.9, y + 1.5, -4.4), (-.5, .7, -.5), .6, (-3.9, y, -4.4))
    P0, P1 = W * .28, W * .28 + 6.; zz = min(D - 1.2, 6.4)                                                                               # pergola with sofas
    for x in (P0, P1):
        for z in (1.4, zz): s.box('metal', x - .07, x + .07, y, y + 2.7, z - .07, z + .07, 'xXzZ'); s.solid(x - .1, x + .1, y, y + 2.7, z - .1, z + .1)
    for z in (1.4, zz): s.box('metal', P0 - .3, P1 + .3, y + 2.7, y + 2.84, z - .06, z + .06, 'xXzZYy')
    for x in np.arange(P0, P1 + .1, .5): s.box('wood', x - .04, x + .04, y + 2.84, y + 2.98, 1.0, zz + .4, 'xXzZYy')
    s.box('wood', P0 - .2, P1 + .2, y, y + .06, 1.2, zz + .2, 'xXzZY'); s.box('led', P0, P1, y + 2.66, y + 2.69, 1.36, 1.40, 'zZy')
    def couch(x, z, w, dz): s.box('wood', x - w / 2, x + w / 2, y + .06, y + .30, z - .42, z + .42); s.box('white', x - w / 2 + .05, x + w / 2 - .05, y + .30, y + .46, z - .38, z + .38, 'xXzZY'); s.box('white', x - w / 2 + .05, x + w / 2 - .05, y + .46, y + .85, *((z + .2, z + .38) if dz > 0 else (z - .38, z - .2)), 'xXzZY'); s.solid(x - w / 2, x + w / 2, y, y + .7, z - .42, z + .42)
    couch((P0 + P1) / 2, zz - .7, 3.2, 1); couch((P0 + P1) / 2, 2.0, 2.4, -1) if zz > 5 else None; s.box('concrete', (P0 + P1) / 2 - .6, (P0 + P1) / 2 + .6, y + .06, y + .36, (zz + 1.4) / 2 - .35 + .1, (zz + 1.4) / 2 + .35 + .1)
    for i, x in enumerate(np.arange(-W + 2.2, -W * .28, 2.6)): lounge(s, x, y, D - 3.2)
    for (o, d, n, L), (p, q) in zip(s.sides(x0, x1, z0, z1), ((None, None), (1, 2 * W - 1), (6.5, 2 * D - 1), (1, 2 * D - 6.5))):
        if p is not None: s.green(o, d, n, p, q, y, -.35, .85, 1.3); a0, a1 = o + d * p - n * .8, o + d * q - n * .3; s.solid(min(a0[0], a1[0]), max(a0[0], a1[0]), y, y + .5, min(a0[2], a1[2]), max(a0[2], a1[2]))
def lounge(s, x, y, z): s.box('wood', x - .34, x + .34, y + .22, y + .30, z - .9, z + .5, 'xXzZYy'); [s.box('metal', x + a - .03, x + a + .03, y, y + .22, z + b - .03, z + b + .03, 'xXzZ') for a in (-.28, .28) for b in (-.8, .4)]; s.me.quad('white', [V(x - .34, y + .30, z + .5), V(x + .34, y + .30, z + .5), V(x + .34, y + .72, z + 1.05), V(x - .34, y + .72, z + 1.05)][::1], unit(V(0, .8, -.6)), V(1, 0, 0), [(0, 0), (.3, 0), (.3, .3), (0, .3)]); s.box('white', x - .32, x + .32, y + .30, y + .36, z - .88, z + .5, 'xXzZY'); s.solid(x - .34, x + .34, y, y + .4, z - .9, z + 1.0)
def shell(s, W, D, h, top):
    """hollow building above the ground floor: only its outer walls stop anybody"""
    for (o, d, n, L) in s.sides(-W, W, -D, D): p, q = o, o + d * L - n * .1; s.solid(min(p[0], q[0]), max(p[0], q[0]), h, top, min(p[2], q[2]), max(p[2], q[2]))
def ground(s, W, D, h, theme, name, mat='metal', w=9.):
    s.solid(-W, W, h - .06, h, -D, D); s.lobby(-W, W, -D, D, h, 1, w, mat, theme=theme); s.solid(-W, W, -.2, FL, -D, D)
    if name is not None: sign(s, name, (0, h - .72 + 1.0, D + 3.62), (1, 0, 0), (0, 0, 1), 6.4)
H1 = dict(A=5.0, B=4.2, C=5.6); FHT = 3.4
def tower(l, N, style, name, seed):
    W, D, h = 15., 11., H1['A']; s = Bld(seed, l); ground(s, W, D, h, PP.lobby('torre' if style == 'mirador' else 'alba', W, D, name), name); top = h + .05 + N * FHT; shell(s, W, D, h, top)
    s.glass(-W, W, h, top - .35, -D, D, fh=FHT)
    for f in range(N + 1):
        y = h + .05 + f * FHT - (.04 if f == N else 0)
        if style == 'mirador':
            out = (1.7, 1.25, 1.95, 1.4)[f % 4] if 0 < f < N else .7; s.slab('white', -W, W, -D, D, y - .32, y, out)
            if f < N and not l:
                for q, (o, d, n, L) in enumerate(s.sides(-W, W, -D, D)):
                    c = 6 if q < 2 else 4; w = L / c
                    for j in range(c):
                        if f: (s.obox('rail', o, d, n, j * w + .1, (j + 1) * w - .1, y, y + 1.05, out - .12, out - .06, 'ft') if (j * 3 + f + q) % 4 else s.green(o, d, n, j * w + .3, (j + 1) * w - .3, y, out - .05, .8, 1.3))
                        if (j + f) % 2 == 0: s.obox('wood', o, d, n, j * w - .10 + (.1 if j == 0 else 0), j * w + .10, y, y + FHT - .32, 0, .9, 'flr')
        else:
            s.slab('metal', -W, W, -D, D, y - .30, y - .02, .34 if f % 4 else .75, 'xXzZYy')
            if f < N:
                for q, (o, d, n, L) in enumerate(s.sides(-W, W, -D, D)):
                    c = 10 if q < 2 else 7; w = L / c
                    for j in range(c + 1):
                        if not l or j % 3 == 0: s.obox('fin', o, d, n, max(0, j * w - .07), min(L, j * w + .07), y - .02, y + FHT - .3, 0, .34, 'flr')
                    if not l:
                        for j in range(c):
                            if (j * 5 + f * 3 + q) % 7 == 0: s.obox('brick', o, d, n, j * w + .07, (j + 1) * w - .07, y - .02, y + FHT - .3, 0, .12, 'f')
                            elif (j * 2 + f + q) % 6 == 0: s.obox('metal', o, d, n, j * w, (j + 1) * w, y - .30, y - .02, .3, 1.5, 'flrtb'); s.obox('rail', o, d, n, j * w + .05, (j + 1) * w - .05, y, y + 1.05, 1.42, 1.48, 'ft'); [s.obox('rail', o, d, n, u, u + .05, y, y + 1.05, .3, 1.46, 'lr') for u in (j * w + .05, (j + 1) * w - .1)]
    for a in (-1, 1):                                                                                                                     # a line of light up two corners
        for b in (-1, 1): s.box('led', a * (W + .06) - .05, a * (W + .06) + .05, h + 1, top + .2, b * (D + .06) - .05, b * (D + .06) + .05, 'xXzZ')
    deck(s, W, D, top, name, seed, 11. if N > 12 else 8.)
    if style == 'mirador': screen(s, (W + 2.3, h + 9 * FHT / 2, 0), (0, 0, -1), (1, 0, 0), 15., 7.5)
    return s
def screen(s, c, u, n, w, h, src=0, leg=None):
    """giant LED screen in a slim black frame"""
    c, u, n = V(*c), V(*u), V(*n); s.obox('metal', c - V(0, h / 2, 0), u, n, -w / 2 - .25, w / 2 + .25, -.25, h + .25, -.45, 0, 'flrtb'); s.me.rect('metal', c + u * (w / 2 + .25) - n * .45 - V(0, h / 2 + .25, 0), -u * (w + .5), V(0, h + .5, 0), -n); plate(s.me, 'pantalla', c + n * .02, u, (0, 1, 0), w, h, (.002, .002, .498, .248))
def bank(l, N):
    W, D, h = 17., 12., H1['C']; s = Bld(41, l); ground(s, W, D, h, PP.lobby('banco', W, D, 0), 0, 'fin', 11.); top = h + .05 + N * 3.6; shell(s, W, D, h, top); s.glass(-W, W, h, top - .3, -D, D, 'office', fh=3.6); s.slab('fin', -W, W, -D, D, h, h + .35, .45)
    for f in range(1, N + 1): s.slab('metal', -W, W, -D, D, h + .05 + f * 3.6 - .30, h + .05 + f * 3.6 - .06, .10, 'xXzZ')
    m = 2 if not l else 3                                                                                                                 # white diagonal net over the glass
    for (o, d, n, L) in s.sides(-W, W, -D, D):
        c = round(L / 5.7); w = L / c; r = max(1, N // 3); H = (top - h - .6) / r
        for i in range(c):
            for j in range(r): y = h + .5 + j * H; p = lambda a, yy: o + d * a + n * .30 + V(0, yy, 0); a0, a1 = (i * w, (i + 1) * w) if (i + j) % 2 else ((i + 1) * w, i * w); beam(s.me, 'fin', p(a0, y), p(a1, y + H), .26, .3)
        for a in (.0, L): beam(s.me, 'fin', o + d * a + n * .25 + V(0, h, 0), o + d * a + n * .25 + V(0, top + .4, 0), .5)
    s.slab('fin', -W, W, -D, D, top - .30, top - .04, .45, 'xXzZyY'); deck(s, W, D, top, 0, 5, 9.); screen(s, (-W - .95, h + 10.5, 1), (0, 0, 1), (-1, 0, 0), 14, 7); sign(s, 0, (0, top - 2.6, D + .45), (1, 0, 0), (0, 0, 1), 17.)
    return s
def block(l, N, style, name, seed):
    W, D, h = 13., 8.2, H1['B']; s = Bld(seed, l); ground(s, W, D, h, PP.lobby('barrio', W, D, name), name, 'white' if style != 1 else 'metal', 8.); top = h + .05 + N * 3.25; shell(s, W, D, h, top); s.glass(-W, W, h, top - .3, -D, D, fh=3.25); skin = ('brick', 'white', 'concrete')[style]; tr = ('concrete', 'wood', 'brick')[style]
    for f in range(N + 1): y = h + .05 + f * 3.25 - (.04 if f == N else 0); [s.obox(skin if f < N else 'white', o, d, n, -.3, L + .3, y - .55, y + (.35 if f < N else 0), 0, .30, 'ftb') for o, d, n, L in s.sides(-W, W, -D, D)]
    for q, (o, d, n, L) in enumerate(s.sides(-W, W, -D, D)):
        c = 8 if q < 2 else 5; w = L / c
        for j in range(c + 1): s.obox(skin, o, d, n, max(-.3, j * w - (.55 if j % 2 else .22)), min(L + .3, j * w + (.55 if j % 2 else .22)), h, top - .5, 0, .30, 'flr')
        if l: continue
        for j in range(c):
            for f in range(N):
                y = h + .05 + f * 3.25
                if q < 2 and j % 2 == (f + (style == 2)) % 2:
                    a0, a1 = j * w + .15, (j + 1) * w - .15; s.obox('white' if style else 'concrete', o, d, n, a0, a1, y - .18, y, .3, 1.75, 'flrtb'); s.obox('rail', o, d, n, a0, a1, y, y + 1.0, 1.66, 1.72, 'ft'); [s.obox('rail', o, d, n, u, u + .05, y, y + 1.0, .3, 1.7, 'lr') for u in (a0, a1 - .05)]
                    if (j + f) % 3 == 0: s.green(o, d, n, a0 + .2, a1 - .2, y, 1.55, .6, .9)
                elif (j * 3 + f) % 4 == 1: s.obox(tr, o, d, n, j * w + .55, j * w + 1.35, y + .35, y + 2.7, .02, .12, 'flr')
                elif (j + f * 2) % 5 == 0: s.obox('metal', o, d, n, j * w + 1., j * w + 1.9, y + .4, y + 1.0, .3, .62)                      # air conditioner
    deck(s, W, D, top, name, seed, 6.5); return s
def house(l, style):
    """one-storey house with a carport; the rooms behind the one-sided walls come from piso_H"""
    W, D, h = 6.5, 5., 3.0; s = Bld(60 + style, l); ac = ('wood', 'brick', 'concrete')[style]; me = s.me; T = PP.DH + .06
    def face(o, d, n, L, holes, mat='white'):
        """wall with windows / a doorway: (a0, a1, y0, y1, kind)"""
        xs = sorted({0, L, *[v for q in holes for v in q[:2]]}); 
        for a, b in zip(xs, xs[1:]):
            m = (a + b) / 2; hh = [q for q in holes if q[0] < m < q[1]]; y = 0.
            if hh:
                q = hh[0]
                if q[2] > 0: me.rect(mat, o + d * a, d * (b - a), V(0, q[2], 0), n)
                if q[4]: s.r.integers(0, 8); u0 = (a * 3 // 1) / 8; me.quad('windows', [o + d * a - n * .1 + V(0, q[2], 0), o + d * b - n * .1 + V(0, q[2], 0), o + d * b - n * .1 + V(0, q[3], 0), o + d * a - n * .1 + V(0, q[3], 0)], n, d, [(u0, 1), (u0 + round((b - a) / 1.45) / 8, 1), (u0 + round((b - a) / 1.45) / 8, .75), (u0, .75)]); [s.obox('metal', o, d, n, v - .04, v + .04, q[2], q[3], -.1, .05, 'flr') for v in (a, b)]; [s.obox('metal', o, d, n, a, b, v - .04, v + .04, -.1, .05, 'ftb') for v in (q[2], q[3])]
                me.rect(mat, o + d * a + V(0, q[3], 0), d * (b - a), V(0, h - q[3], 0), n)
            else: me.rect(mat, o + d * a, d * (b - a), V(0, h, 0), n)
    S = s.sides(-W, W, -D, D); face(*S[1], [(.6, 4.9, .05, 2.5, 1), (W - .04, W + .90, 0, T, 0), (W + 2.6, W + 5.4, .7, 2.3, 1)]); face(*S[0], [(W - 5.4, W - 2.6, .7, 2.3, 1), (W + .2, W + 5.9, .05, 2.5, 1)]); face(*S[2], [], ac if ac != 'wood' else 'white'); face(*S[3], [], ac)
    o, d, n, L = S[1]; s.obox(ac, o, d, n, W + 1.1, W + 2.4, 0, h, 0, .12, 'flr'); [s.obox('wood', o, d, n, W + u, W + u + .06, 0, T + .06, -.1, .14, 'flr') for u in (-.10, .90)]; s.obox('wood', o, d, n, W - .10, W + .96, T, T + .08, -.1, .14, 'ftb'); s.obox('led', o, d, n, W + 1.5, W + 1.56, 1.5, 2.2, .12, .17)
    s.box('white', -W - .7, W + .5, h, h + .32, -D - .7, D + 1.5, 'xXzZYy', top='gravel'); s.box('wood', -W - .6, W + .4, h - .02, h, D + .05, D + 1.4, 'y'); s.box('led', -W + 1, W - 1, h - .03, h - .02, D + 1.1, D + 1.15, 'y')
    s.box('white', -W - 4.6, -W - .7, h - .25, h, -D + 1, D + 1.0, 'xXzZYy', top='gravel'); [s.box('metal', x - .06, x + .06, 0, h - .25, z - .06, z + .06, 'xXzZ') for x in (-W - 4.4,) for z in (-D + 1.2, D + .8)]; [s.solid(x - .08, x + .08, 0, h, z - .08, z + .08) for x in (-W - 4.4,) for z in (-D + 1.2, D + .8)]
    s.box(ac, W - 2.6, W - 1.2, h, h + 1.1, -3.2, -2.2)
    if not l: [me.rect('solar', V(-5.4 + i * 1.8, h + .42, 1.2), V(1.7, 0, 0), V(0, .5, -1.6), unit(V(0, 1.6, .5))) for i in range(4)]; s.green(o, d, n, .3, W - .5, .0, 1.0, .75, .9); s.green(o, d, n, W + 2.5, L - .2, .0, 1.0, .75, .9); s.green(*S[3][:3], .6, 9.4, 0, .9, .9, 1.1)
    for u, v in ((.3, W - .5), (W + 2.5, L - .2)): s.solid(-W + u, -W + v, 0, .8, D + .5, D + 1.0)
    s.solid(-W, -.04, 0, h, D - .15, D); s.solid(.90, W, 0, h, D - .15, D); s.solid(-.04, .90, T, h, D - .15, D); s.solid(-W, W, 0, h, -D, -D + .15); s.solid(-W, -W + .15, 0, h, -D, D); s.solid(W - .15, W, 0, h, -D, D); s.solid(-W, W, -.2, FL, -D, D); s.solid(-W - .7, W + .5, h, h + .3, -D - .7, D + 1.5); return s
def store(l, kind, name, accent, tv):
    W, D, h = 9., 7., 4.5; s = Bld(80 + name, l); s.lobby(-W, W, -D, D, h, 1, 7., accent, theme=PP.shop(kind)); s.solid(-W, W, -.2, FL, -D, D); s.solid(-W, W, h - .06, h + 1, -D, D); s.box(accent, -W - .3, W + .3, h, h + 1.25, -D - .3, D + .5, 'xXzZyY', top='gravel'); sign(s, name, (0, h + .66, D + .5), (1, 0, 0), (0, 0, 1), 8.4); plate(s.me, 'cartel', (W - 1.1, 1.75, D + .06), (1, 0, 0), (0, 1, 0), 1.2, 1.2, tile_uv(tv)); s.box('led', -W, W, h - .02, h + .0, D + .42, D + .47, 'y')
    if not l: s.box('metal', -5, -2.4, h + 1.2, h + 2.3, -3.4, -1.6); s.box('metal', 2, 3.2, h + 1.2, h + 2.9, -4.4, -3.2); dish(s.me, (6., h + 2.1, -3), (.6, .7, -.4), .5, (6., h + 1.2, -3))
    return s
def pieces(nm, hi):
    """furniture of a ground floor cut into quarters, like the older buildings"""
    q = hi.me.m.pop('interior'); P3 = np.array(q['p']).reshape(-1, 4, 3); C = P3.mean(1); four = (C[:, 0] > 0) * 2 + (C[:, 2] > 0); box = np.concatenate([np.array(v['p']) for v in hi.me.m.values()]); out = []
    for w in range(4):
        me = Mesh(); d = me.part('interior'); keep = [v for t in np.nonzero(four == w)[0] for v in range(t * 4, t * 4 + 4)]
        if not keep: continue
        for key in 'pntul': d[key] = [q[key][v] for v in keep]
        d['i'] = [v for t in range(len(keep) // 4) for v in (t * 4, t * 4 + 1, t * 4 + 2, t * 4, t * 4 + 2, t * 4 + 3)]
        for c in (box.min(0), box.max(0)):
            b = len(d['p'])
            for key in 'ntul': d[key] += d[key][:4]
            d['p'] += [c, c + V(.01, 0, 0), c + V(.01, .01, 0), c + V(0, .01, 0)]; d['i'] += [b, b + 1, b + 2, b, b + 2, b + 3]
        far = Mesh(); c = np.array(d['p']).mean(0); far.quad('interior', [c, c + V(.01, 0, 0), c + V(.01, .01, 0), c + V(0, .01, 0)], V(0, 0, 1), V(1, 0, 0), [(.1, .1)] * 4); key = f'{nm}Interior{w}'; CN[key] = me; CN[key + '_LOD1'] = far; out.append(key)
    return out
def add(nm, f, spots, kind=None, floors=0, fh=3.4, h1=0., names=()):
    """f(lod) -> Bld about its own centre; spots: (x, z, yaw)"""
    hi, lo = f(0), f(1); keys = pieces(nm, hi) if 'interior' in hi.me.m else []; pad(hi.me, lo.me); CN[nm] = hi.me; CN[nm + '_LOD1'] = lo.me
    turn = spots[0][2] if abs(abs(spots[0][2]) - pi / 2) < .1 else 0.                  # tints travel in the tangents, which a node would rotate: quarter turns go into the mesh
    if turn:
        c, q = round(math.cos(turn)), round(math.sin(turn)); rot3 = lambda a: [V(v[0] * c + v[2] * q, v[1], -v[0] * q + v[2] * c) for v in a]
        for k in [nm, nm + '_LOD1'] + [b for a in keys for b in (a, a + '_LOD1')]:
            for m_, d in CN[k].m.items():
                d['p'] = rot3(d['p']); d['n'] = rot3(d['n'])
                if m_[:3] != 'int': d['t'] = [(*rot3([t])[0], 1.) for t in d['t']]
    for i, (x, z, yaw) in enumerate(spots):
        for k in [nm] + keys: CNODES.append((f'{k}_{i}', k, (x, Yb, z), 0. if turn else yaw, 1))
        CSOL.extend(rotbox(b, x, Yb, z, yaw) for b in hi.sol)
        if keys: r = rotbox((*[v for q in (hi.me and (0, 0),) for v in q][:0], *ROOM_[nm][:2], 0, ROOM_[nm][4], *ROOM_[nm][2:4]), x, Yb, z, yaw); CROOMS.append([r[0], r[1], r[4], r[5], ROOM_[nm][4]])
        if kind == 'H': r = rotbox((-6.5, 6.5, 0, 3, -5, 5), x, Yb, z, yaw); CROOMS.append([r[0], r[1], r[4], r[5], 2.8])
        if kind: PLACES.append(dict(kind=kind, name=names[i] if names else nm, x=x, z=z, yaw=round(yaw, 5), y=Yb + FL, floors=floors, first=round(Yb + h1 + .03, 3) if floors else 0, fh=fh, roof=round(Yb + h1 + floors * fh, 3) if floors else 0))
    print(f'  {nm}: {hi.me.tris()} + {sum(CN[k].tris() for k in keys)} tris, {len(hi.me.m)} materials, far {lo.me.tris()}, {len(hi.sol)} solids')
ROOM_ = {}
def _room(nm, W, D, h): ROOM_[nm] = [-W, W, -D, D, h]
pi = math.pi; _r0 = len(ROOMS)
_room('TorreMirador', 15, 11, 5.); add('TorreMirador', lambda l: tower(l, 14, 'mirador', 1, 31), [(52, 256, 0.)], 'A', 14, 3.4, 5.05, ['Torre Mirador'])
_room('BancoNexus', 17, 12, 5.6); add('BancoNexus', lambda l: bank(l, 9), [(148, 256, 0.)], 'C', 9, 3.6, 5.65, ['Banco Nexus'])
_room('TorreAlba', 15, 11, 5.); add('TorreAlba', lambda l: tower(l, 11, 'alba', 2, 32), [(148, 348, pi)], 'A', 11, 3.4, 5.05, ['Torre Alba'])
for i, (nm, k, n, m, t, p) in enumerate((('LocalBrasa', 'brasa', 3, 'metal', 1, (24, 352, pi)), ('LocalKaiyo', 'kaiyo', 4, 'metal', 7, (48, 352, pi)), ('LocalLento', 'lento', 5, 'wood', 6, (72, 352, pi)), ('LocalFarmacia', 'farmacia', 7, 'white', 4, (118, 236, -pi / 2)), ('LocalVerde', 'verde', 6, 'wood', 5, (122, 28, -pi / 2)))):
    _room(nm, 9, 7, 4.5); add(nm, functools.partial(lambda l, a: store(l, *a), a=(k, n, m, t)), [p])
for nm, N, st, name, p in (('LosFresnos', 5, 0, 8, (150, 52, 0.)), ('ElCeibo', 6, 1, 9, (148, 124, pi)), ('LasLavandas', 4, 2, 10, (148, 160, 0.))):
    _room(nm, 13, 8.2, 4.2); add(nm, functools.partial(lambda l, a: block(l, *a), a=(N, st, name, 50 + st)), [p], 'B', N, 3.25, 4.25, [nm])
HS = [[(30, 30, 0.), (66, 66, pi)], [(66, 30, 0.), (30, 66, pi)], [(30, 124, pi), (66, 124, pi)]]
for st in range(3): add(f'Casa{st}', functools.partial(lambda l, st: house(l, st), st=st), HS[st], 'H', 0, 0, 0, ['Casa'] * 2)
del ROOMS[_r0:]
# ---------------------------------------------------------------- streets: two crossings of 10 m that join the older avenue, raised blocks around them
def quarter(tag, z0, z1, zs, xs0, blocks):
    """roads x 95..105 and z zs-5..zs+5 inside z0..z1; blocks: (x0, x1, z0, z1)"""
    for k, (a, b) in enumerate(zip(np.linspace(z0, z1, 5), np.linspace(z0, z1, 5)[1:])):
        R = [(99.9, 100.1, a, b, 'yellow')] + [(x, x + .12, a, b, 'paint') for x in (95.35, 104.53)] + [(95 + .4 + i * 1.12, 95 + .96 + i * 1.12, q, q + 2.6, 'paint') for i in range(9) for q in (zs - 8.4, zs + 5.8, ZC[tag])] + [(95, 105, zs - 5, zs + 5, 'asphalt')]
        me = Mesh(); tiling(me, 0, 95, 105, a, b, 'asphalt', R); CN[f'Calle{tag}V{k}_NOLOD'] = me
    for k, (a, b) in enumerate(((xs0, 52.), (52., 95.), (105., 148.), (148., 190.))):
        R = [(a, b, zs - .1, zs + .1, 'yellow')] + [(a, b, z, z + .12, 'paint') for z in (zs - 4.65, zs + 4.53)] + [(q, q + 2.6, zs - 4.6 + i * 1.12, zs - 4.04 + i * 1.12, 'paint') for i in range(9) for q in (89.0, 108.4, 182.)]
        me = Mesh(); tiling(me, 0, a, b, zs - 5, zs + 5, 'asphalt', R); CN[f'Calle{tag}H{k}_NOLOD'] = me
    for k, (a, b, c, e, holes) in enumerate(blocks):
        s_ = Bld(9, 0); me = s_.me; R = [(a, a + .32, c, e, 'kerb'), (b - .32, b, c, e, 'kerb'), (a, b, c, c + .32, 'kerb'), (a, b, e - .32, e, 'kerb')] + [(a + .32, b - .32, z, z + .3, 'band') for z in (c + 4.2, e - 4.5)] + [(x, x + .3, c + .32, e - .32, 'band') for x in (a + 4.2, b - 4.5)]
        for (p, q, m) in ((b if b == 95 else a, 1, 'x'),): R += [(*((p - .75, p - .35) if b == 95 else (p + .35, p + .75)), zs - 9 if e < zs else zs + 5.6, zs - 5.6 if e < zs else zs + 9, 'tactile')]
        R = [(*q[:4], 'kerb' if q[4] == 'band' else q[4]) for q in R + holes]; nx, nz = max(1, round((b - a) / 42)), max(1, round((e - c) / 42)); gx = np.linspace(a, b, nx + 1); gz = np.linspace(c, e, nz + 1)
        for i in range(nx):                                                       # pieces of some 40 m: each one is lit by the lamps next to it
            for j in range(nz):
                x0, x1, z0_, z1_ = gx[i], gx[i + 1], gz[j], gz[j + 1]; me = Mesh(); tiling(me, Yb, x0, x1, z0_, z1_, 'pavers', [q for q in R if q[0] < x1 and q[1] > x0 and q[2] < z1_ and q[3] > z0_])
                for q, (o, d, n, L) in enumerate(s_.sides(x0, x1, z0_, z1_)):
                    if (j == 0, j == nz - 1, i == 0, i == nx - 1)[q]: me.rect('kerb', o + V(0, -.08, 0), d * L, V(0, Yb + .08, 0), n)
                CN[f'Manzana{tag}{k}{i}{j}_NOLOD'] = me
        CSOL.append([a, b, -.2, Yb, c, e])
ZC = {'C': 217.5, 'B': 179.}
soil = lambda x, z, w=1.0: (x - w, x + w, z - w, z + w, 'soil')
TREES2 = []
def alley(xs, zs, sp): TREES2.extend((x, z, sp) for x in xs for z in zs)
alley(np.arange(18, 94, 15.), (290.5, 309.5), 'Jacaranda'); alley(np.arange(114, 182, 15.), (290.5, 309.5), 'Jacaranda'); alley((90.5,), (228, 244, 272, 324, 340, 356, 372), 'Fresno'); alley((108.,), (224, 248, 272, 324, 340, 356, 372), 'Fresno')
alley(np.arange(16, 94, 15.), (90.5, 109.5), 'Fresno'); alley(np.arange(114, 182, 15.), (90.5, 109.5), 'Fresno'); alley((90.5, 109.5), (14, 30, 46, 62, 126, 142, 158), 'Platano')
NPIT = len(TREES2)
def pitsin(a, b, c, e): return [soil(x, z) for x, z, _ in TREES2[:NPIT] if a < x < b and c < z < e]
LAWN = [(14, 32, 219, 240), (72, 90, 219, 240), (110, 127, 268, 285), (169, 182, 268, 285), (14, 34, 366, 388), (62, 86, 366, 388), (14, 28, 312.5, 334), (110, 128, 366, 388), (168, 182, 366, 388), (168, 182, 312, 322)]
for a_, b_, c_, e_ in LAWN:
    for x_ in np.arange(a_ + 4, b_ - 2, 8.): TREES2.append((float(x_), (c_ + e_) / 2 + (2.5 if int(x_) % 2 else -2.5), ('Platano', 'Jacaranda', 'Fresno')[int(x_ + c_) % 3]))
lawns = lambda a, b, c, e: [q for x0, x1, z0, z1 in LAWN if a < x0 < b and c < z0 < e for q in ((x0 - .3, x1 + .3, z0 - .3, z1 + .3, 'kerb'), (x0, x1, z0, z1, 'hole'))]
quarter('C', 210., 392., 300., 10., [(a, b, c, e, pitsin(a, b, c, e) + lawns(a, b, c, e)) for a, b, c, e in ((10., 95., 215., 295.), (105., 185., 215., 295.), (10., 95., 305., 392.), (105., 185., 305., 392.))])
quarter('B', 8., 190., 100., 8., [(105., 185., 8., 95., pitsin(105, 185, 8, 95)), (105., 185., 105., 185., pitsin(105, 185, 105, 185)), (8., 95., 88., 95., pitsin(8, 95, 88, 95)), (8., 95., 105., 112., pitsin(8, 95, 105, 112)), (88., 95., 8., 88., pitsin(88, 95, 8, 88)), (88., 95., 112., 185., pitsin(88, 95, 112, 185))])
GRASS = [(*q, Yb + .02) for q in LAWN] + [(0, 180, 0, 8), (0, 8, 8, 185), (8, 88, 8, 48), (8, 88, 48, 88), (8, 88, 112, 148), (8, 88, 148, 185), (0, 10, 215, 392), (0, 185, 392, 400)]
for i, (x, z, yaw) in enumerate(HS[0] + HS[1] + HS[2]):                           # paved plot under each house, path to the street and drive for the car
    me = CN.setdefault('Lotes_NOLOD', Mesh()); s_ = 1 if yaw == 0 else -1; zs = {30: 48, 66: 48, 124: 112}[z]; bx = lambda x0, x1, a, b, m='pavers': (me.box(m, V(x0, -.05, min(a, b)), V(x1, Yb, max(a, b)), 'xXzZY'), CSOL.append([x0, x1, -.1, Yb, min(a, b), max(a, b)]))
    bx(x - 11.6 if s_ > 0 else x - 7.4, x + 7.4 if s_ > 0 else x + 11.6, z - 6.2, z + 6.2)
me = CN['Lotes_NOLOD']
for a, b, c, e in ((8., 88., 46.4, 49.6),): bx(a, b, c, e)                        # lane between the two rows of houses
for x, z, yaw in HS[0][:1] + HS[1][:1]: bx(x + -.6, x + 1.6, z + 6.2, 46.4); bx(x - 11.4, x - 7.4, z + 6.2, 46.4)
for x, z, yaw in HS[0][1:] + HS[1][1:]: bx(x - 1.6, x + .6, 49.6, z - 6.2); bx(x + 7.4, x + 11.4, 49.6, z - 6.2)
for x, z, yaw in HS[2]: bx(x - 1.6, x + .6, 112., z - 6.2); bx(x + 7.4, x + 11.4, 112., z - 6.2)
# ---------------------------------------------------------------- street furniture (one mesh each, instanced)
def piece(nm, f, far=True): m = Mesh(); f(m); CN[nm + '_NOLOD'] = m
def B_(m, mat, *b, f='xXzZY', top=None): m.box(mat, V(b[0], b[2], b[4]), V(b[1], b[3], b[5]), f, top)
def bench2(m):
    for x in (-.8, .8): B_(m, 'metal', x - .04, x + .04, 0, .42, -.24, .24)
    [B_(m, 'wood', -1.05, 1.05, .42, .47, -.27 + i * .14, -.15 + i * .14, f='xXzZYy') for i in range(4)]; [B_(m, 'wood', -1.05, 1.05, .60 + i * .15, .72 + i * .15, -.32 - i * .03, -.28 - i * .03, f='xXzZYy') for i in range(2)]; [B_(m, 'metal', x - .025, x + .025, .42, .88, -.36, -.30) for x in (-.8, .8)]; B_(m, 'led', -.7, .7, .40, .42, -.02, .02, f='yzZ')
def bin2(m): B_(m, 'metal', -.28, .28, .05, 1.0, -.22, .22); B_(m, 'wood', -.285, .285, .15, .85, -.225, .225, f='xXzZ'); [B_(m, c, -.24 + i * .26, -.02 + i * .26, 1.0, 1.012, -.12, .12, f='xXzZY') for i, c in enumerate(('paint', 'yellow'))]
def rack2(m):
    for x in (-.9, 0, .9): beam(m, 'fin', (x, 0, -.3), (x, .8, -.3), .06); beam(m, 'fin', (x, .8, -.3), (x, .8, .3), .06); beam(m, 'fin', (x, .8, .3), (x, 0, .3), .06)
def boll(m): tube(m, 'metal', (0, 0, 0), .07, .86, 8); tube(m, 'led', (0, .78, 0), .075, .05, 8, cap=False)
def planter(m): s_ = Bld(17, 0); s_.me = m; B_(m, 'concrete', -1.5, 1.5, 0, .5, -.5, .5, top='soil'); s_.green(V(-1.5, 0, 0), V(1, 0, 0), V(0, 0, 1), .1, 2.9, .0, .3, .95, .75); s_.green(V(1.5, 0, 0), V(-1, 0, 0), V(0, 0, -1), .1, 2.9, .0, .3, .85, .75)
def totem(m): B_(m, 'metal', -.62, .62, 0, 2.7, -.10, .10); plate(m, 'cartel', (0, 1.65, .102), (1, 0, 0), (0, 1, 0), 1.1, 1.1, tile_uv(2)); plate(m, 'cartel', (0, .72, .102), (1, 0, 0), (0, 1, 0), 1.1, .55, tile_uv(3)); plate(m, 'cartel', (0, 1.65, -.102), (-1, 0, 0), (0, 1, 0), 1.1, 1.1, tile_uv(6)); plate(m, 'cartel', (0, 2.42, .102), (1, 0, 0), (0, 1, 0), 1.1, .1375, sign_uv(11))
def stop(m):
    [B_(m, 'metal', x - .05, x + .05, 0, 2.6, -.75, -.65) for x in (-2, 2)]; B_(m, 'white', -2.3, 2.3, 2.6, 2.74, -.95, .95, f='xXzZYy', top='solar'); B_(m, 'wood', -2.2, 2.2, 2.585, 2.60, -.85, .85, f='y'); B_(m, 'led', -2., 2., 2.57, 2.585, -.05, .05, f='yzZxX'); B_(m, 'rail', -1.9, .7, .15, 2.4, -.72, -.70, f='zZxXY'); B_(m, 'wood', -1.7, .5, .42, .48, -.6, -.2, f='xXzZYy'); [B_(m, 'metal', x - .03, x + .03, 0, .42, -.5, -.3) for x in (-1.5, .3)]
    B_(m, 'metal', .85, 2.0, .3, 2.4, -.80, -.62); plate(m, 'pantalla', (1.42, 1.45, -.615), (1, 0, 0), (0, 1, 0), 1.05, .525, (.002, .002, .498, .248)); plate(m, 'cartel', (1.42, 2.02, -.615), (1, 0, 0), (0, 1, 0), .55, .55, tile_uv(3)); plate(m, 'cartel', (1.42, .85, -.615), (1, 0, 0), (0, 1, 0), .6, .6, tile_uv(2))
def billboard(m):
    for x in (-3.2, 3.2): B_(m, 'metal', x - .16, x + .16, 0, 4.0, -.16, .16)
    s_ = Bld(1, 0); s_.me = m; screen(s_, (0, 6.6, .3), (1, 0, 0), (0, 0, 1), 10., 5.); plate(m, 'pantalla', (0, 6.6, -.16), (-1, 0, 0), (0, 1, 0), 10., 5., (.002, .002, .498, .248)); B_(m, 'led', -5, 5, 3.75, 3.80, .02, .10, f='zZy'); B_(m, 'concrete', -4, 4, 0, .5, -.8, .8)
def fountain(m):
    tube(m, 'concrete', (0, 0, 0), 5.2, .45, 28); tube(m, 'fuente', (0, .452, 0), 4.7, .004, 28); [tube(m, 'metal', (3.1 * math.cos(a), .45, 3.1 * math.sin(a)), .07, .10, 6) for a in np.arange(12) * pi / 6]; tube(m, 'led', (0, .30, 0), 5.22, .05, 28, cap=False)
    B = [(0, 0, 3.6, .5), (.9, .3, 2.7, .42), (-.7, .7, 2.1, .46)]
    for i, (x, z, h, w) in enumerate(B): B_(m, 'fin', x - w / 2, x + w / 2, .45, .45 + h, z - w / 2, z + w / 2)
def swing(m):
    for x in (-2.2, 2.2): beam(m, 'yellow', (x, 0, -1.1), (x, 2.5, 0), .1); beam(m, 'yellow', (x, 0, 1.1), (x, 2.5, 0), .1)
    beam(m, 'yellow', (-2.3, 2.5, 0), (2.3, 2.5, 0), .1)
    for x in (-1., 1.): [beam(m, 'metal', (x + e, 2.45, 0), (x + e, .5, 0), .025) for e in (-.24, .24)]; B_(m, 'metal', x - .26, x + .26, .46, .51, -.12, .12, f='xXzZYy')
def slide(m): B_(m, 'wood', -.8, .8, 1.5, 1.6, -.8, .8, f='xXzZYy'); [B_(m, 'metal', x - .05, x + .05, 0, 2.9, z - .05, z + .05, f='xXzZ') for x in (-.75, .75) for z in (-.75, .75)]; B_(m, 'brick', -1., 1., 2.9, 3.0, -1., 1., f='xXzZYy'); beam(m, 'fin', (0, 1.6, .8), (0, .35, 3.4), .9, .06); beam(m, 'fin', (0, .35, 3.4), (0, .30, 4.2), .9, .06); [beam(m, 'yellow', (x, 0, -1.6), (x, 1.6, -.8), .07) for x in (-.4, .4)]; [beam(m, 'yellow', (-.4, .25 + i * .3, -1.48 + i * .15), (.4, .25 + i * .3, -1.48 + i * .15), .05) for i in range(5)]
def charger(m): B_(m, 'white', -.24, .24, 0, 1.75, -.15, .15); B_(m, 'metal', -.20, .20, 1.05, 1.6, .15, .16); B_(m, 'led', -.24, .24, 1.70, 1.74, .15, .165); tube(m, 'metal', (.30, .8, 0), .05, .35, 6)
for nm, f in dict(Banco=bench2, Cesto=bin2, Bicis=rack2, Bolardo=boll, Cantero=planter, Totem=totem, Parada=stop, Cartelera=billboard, Fuente=fountain, Hamaca=swing, Tobogan=slide, Cargador=charger).items(): piece(nm, f)
URB = []
SIZEB = dict(Banco=(1.05, .35, .8), Cesto=(.3, .25, 1.), Bicis=(1., .35, .8), Bolardo=(.09, .09, .9), Cantero=(1.5, .5, .9), Totem=(.65, .15, 2.7), Parada=(2.1, .2, 2.4), Cartelera=(4., .8, 3.), Fuente=(4.9, 4.9, .9), Hamaca=None, Tobogan=(.9, .9, 2.), Cargador=(.28, .2, 1.7))
def urb(nm, x, z, yaw=0., y=Yb):
    URB.append((f'{nm}{len(URB)}', nm + '_NOLOD', (x, y, z), yaw, 1)); q = SIZEB[nm]
    if q: dz = -.7 if nm == 'Parada' else 0; CSOL.append(rotbox((-q[0], q[0], 0, q[2], dz - q[1], dz + q[1]), x, y, z, yaw))
urb('Fuente', 50, 325)
for x in (33, 40, 62, 76): urb('Banco', x, 318, 0.); urb('Banco', x, 330, pi)
for x in (28, 40, 60, 72): urb('Cantero', x, 336.5)
for x in (32, 80): urb('Totem', x, 313, 0.); urb('Bicis', x + (4 if x < 50 else -4), 313.5)
for x in np.arange(12, 95, 9.): urb('Bolardo', x, 306.6); urb('Cesto', x + 3, 307.5, pi) if int(x) % 2 == 0 else None
for x, z, yaw in ((30, 287.5, 0), (75, 287.5, 0), (120, 287.5, 0), (170, 287.5, 0), (118, 313, pi), (176, 313, pi), (40, 88.8, pi), (70, 88.8, pi), (120, 88.0, pi), (172, 88.0, pi), (45, 111.2, 0), (75, 111.2, 0)): urb('Banco', x, z, yaw); urb('Cesto', x + 1.8, z, yaw)
urb('Parada', 40, 293.6, 0.); urb('Parada', 126, 306.6, pi); urb('Parada', 60, 106.6, pi); urb('Parada', 160, 93.4, 0.)
urb('Cartelera', 112, 284, pi * .5); urb('Cartelera', 88, 380, 0.); urb('Cartelera', 112, 172, 0. + pi); urb('Totem', 111, 224, pi / 2); urb('Totem', 111, 86, pi / 2)
for x in (124, 130, 166, 172): urb('Cantero', x, 277); urb('Cantero', x, 326)
for x in (30, 74): urb('Cantero', x, 276)
for i in range(4): urb('Cargador', 160 + i * 3.4, 228.6)
urb('Hamaca', 26, 160, 0., 0.); urb('Tobogan', 36, 160, 0., 0.); urb('Hamaca', 62, 164, pi / 2, 0.); [urb('Banco', x, z, y, 0.) for x, z, y in ((30, 153, 0), (44, 160, -pi / 2), (56, 170, pi))]
for x in (124, 134, 164, 174): urb('Cantero', x, 72); urb('Cantero', x, 143)
CNODES += [(k, k, (0, 0, 0), 0, 1) for k in CN if k.split('_')[0][:5] in ('Calle', 'Manza', 'Lotes')]
CMAT = dict(CITY); CMAT.update(cartel=dict(tex='carteles.jpg', emisTex='carteles.jpg', base=(.10, .10, .10), emis=(1, 1, 1), power=1, rough=.6), pantalla=dict(tex='carteles.jpg', emisTex='carteles.jpg', base=(.04, .04, .04), emis=(1, 1, 1), power=1.4, rough=.35), baliza=dict(base=(.3, .02, .02), emis=(1, .05, .04), power=1, rough=.5), fuente=dict(base=(.10, .24, .27), rough=.05, metal=0, ior=1.9))
OWN = {'cartel', 'pantalla'}
def borrow(mats, used):
    """materials whose pictures already are in park_comun.glb travel without them; the game lends them the same textures (PlayHost::scenery)"""
    return {k: (m if k in OWN else {a: b for a, b in m.items() if a not in ('tex', 'normal', 'emisTex')}) for k, m in mats.items() if k in used}
used = lambda M_: {k for m in M_.values() for k in m.m}
# ---------------------------------------------------------------- typical storeys, lift and doors
MODS = {}
def storey(kind, s, floors):
    W, D = s.W, s.D; me = Mesh(); s.k.bake(me, 'interior', [[V(-W, 0, D), V(W, 0, D), V(W, 0, -D), V(-W, 0, -D)]]); fm = Mesh()
    for mat, x0, x1, z0, z1 in floors: PI.floor(s.k, fm, mat, x0, x1, z0, z1, s.H, 0., core=False)
    q = me.m['interior']; C = np.array(q['p']).reshape(-1, 4, 3).mean(1); M_ = {}; four = (C[:, 0] > 0) * 2 + (C[:, 2] > 0)
    for w in range(4):
        m = Mesh(); d = m.part('interior'); keep = [v for t in np.nonzero(four == w)[0] for v in range(t * 4, t * 4 + 4)]
        for key in 'pntul': d[key] = [q[key][v] for v in keep]
        d['i'] = [v for t in range(len(keep) // 4) for v in (t * 4, t * 4 + 1, t * 4 + 2, t * 4, t * 4 + 2, t * 4 + 3)]; M_[f'Piso{kind}{w}_NOLOD'] = m
    M_[f'Piso{kind}Suelo_NOLOD'] = fm; glb(f'{O}/piso_{kind.lower()}.glb', borrow(CMAT, used(M_)), M_, [(k, k, (0, 0, 0), 0, 1) for k in M_]); MODS[kind] = dict(floors=[[5 if q_[0] == 'int_wood' else 6, *[round(float(v), 2) for v in q_[1:]]] for q_ in floors], w=W, d=D, h=s.H, solids=[[round(float(v), 3) for v in b] for b in s.k.solids] + [[-W, W, -.30, 0, -D, D], [-W, W, s.H, s.H + .25, -D, D]], doors=[list(d) for d in s.doors])
c_ = PP.CW
def split(W, D, x1, zb): return [('int_stone', -W, W, -c_, c_)] + [r for a in (-1, 1) for b in (-1, 1) for r in ((('int_wood', *sorted((0, a * x1)), *sorted((b * c_, b * D)))), ('int_wood', *sorted((a * x1, a * W)), *sorted((b * zb, b * D))), ('int_stone', *sorted((a * x1, a * W)), *sorted((b * c_, b * zb))))]
storey('A', PP.housing(15., 11., 2.95, 8.5, 5.6, 2.6, 1, True), split(15., 11., 8.5, 5.6)); storey('B', PP.housing(13., 8.2, 2.8, 7.6, 4.1, 2.3, 2, False), split(13., 8.2, 7.6, 4.1))
storey('C', PP.offices(17., 12., 3.1, 3), [('int_stone', -17, 17, -12, 12)]); storey('H', PP.house(6.5, 5., 2.8, 4), [('int_wood', -6.5, 1.7, -5, 5), ('int_wood', 1.7, 6.5, 1.1, 5), ('int_wood', 1.7, 6.5, -5, -1.3), ('int_stone', 1.7, 6.5, -1.3, 1.1)])
MODS['H']['doors'].append([-.02, 4.88, 0., 1])
def kitmesh(k, out, nm):
    m = Mesh(); k.bake(m, 'interior'); M_ = {nm + '_NOLOD': m}; glb(f'{O}/{out}.glb', borrow(CMAT, used(M_)), M_, [(nm, nm + '_NOLOD', (0, 0, 0), 0, 1)]); return m
a, dp = PP.LIFT; k = PI.Kit(1); k.amb = .75; z0, z1 = -dp + .1, -.14                 # cabin, about the middle of its doorway
for x in (-a + .06, a - .10): k.box('plaster:white', x, x + .04, 0, 2.4, z0, z1, 'X' if x < 0 else 'x'); k.box('walnut', x + (.04 if x < 0 else -.03), x + (.07 if x < 0 else 0), .15, 1.0, z0 + .1, z1 - .1, 'XY' if x < 0 else 'xY')
k.box('steel:greige', -a + .1, a - .1, 0, 2.4, z0 - .02, z0, 'Z'); k.tube('steel', [V(-1.0, .95, z0 + .07), V(1.0, .95, z0 + .07)], .02, 6); k.box('nero', -a + .1, a - .1, -.02, .008, z0, 0.02, 'YZ'); k.box('white', -a + .1, a - .1, 2.4, 2.45, z0, z1, 'y'); k.box('glow', -.9, .9, 2.385, 2.395, z0 + .2, z0 + .26, 'y', 1.5); k.box('glow', -.9, .9, 2.385, 2.395, z1 - .5, z1 - .44, 'y', 1.5); k.lamp(0, 2.3, (z0 + z1) / 2, .9, .7, 4.2)
for s_ in (-1, 1): k.box('steel', *sorted((s_ * .78, s_ * (a - .1))), 0, 2.4, z1 - .04, z1, 'zxX')
k.box('steel', -.78, .78, 2.3, 2.4, z1 - .04, z1, 'zy'); k.box('black', a - .13, a - .115, 1.0, 1.75, -1.15, -.75, 'xyYzZ')
for i in range(12): k.box('cool' if i % 5 else 'glow', a - .136, a - .131, 1.10 + i // 2 * .1, 1.15 + i // 2 * .1, -1.06 + i % 2 * .13, -1.01 + i % 2 * .13, 'x', 1.2)
kitmesh(k, 'ascensor', 'Cabina')
k = PI.Kit(2); k.amb = .75; k.box('steel', -.004, .79, .01, 2.31, -.02, .02, 'xXzZY'); [k.box('greige', .05, .066, .2, 2.1, z, z + .001, 'zZ') for z in (-.0215, .0205)]; k.lamp(.4, 2.6, 1.2, .8, .2, 1.6); k.lamp(.4, 2.2, -1.2, .8, .2, 1.6); kitmesh(k, 'ascensor_hoja', 'Hoja')
for nm, m1, m2 in (('puerta', 'white', 'steel'), ('puerta_casa', 'walnut', 'brass')):                                                   # hinge at the origin, leaf along +x
    k = PI.Kit(3); k.amb = .8; w = PP.DW - .05; k.box(m1, 0, w, .012, PP.DH - .02, -.022, .022, 'xXzZYy')
    for z, f in ((.0225, 1), (-.0225, -1)):
        for y0, y1 in ((.18, .95), (1.08, 1.98)) if m1 == 'white' else ((.012, 2.10),):
            for u in ((.12, .132), (w - .132, w - .12)) if m1 == 'white' else [(q, q + .012) for q in np.arange(.12, w, .15)]: k.box('greige' if m1 == 'white' else 'black', u[0], u[1], y0, y1, *sorted((z, z + f * .001)), 'Z' if f > 0 else 'z')
            if m1 == 'white': [k.box('greige', .12, w - .12, y, y + .012, *sorted((z, z + f * .001)), 'Z' if f > 0 else 'z') for y in (y0, y1)]
        k.box(m2, w - .10, w - .05, .96, 1.12, *sorted((z, z + f * .008)), 'xXyYzZ'); k.box(m2, w - .19, w - .06, 1.03, 1.055, *sorted((z + f * .045, z + f * .062)), 'xXyYzZ'); k.box(m2, w - .085, w - .065, 1.03, 1.055, *sorted((z, z + f * .05)), 'xXyYzZ')
    if m1 == 'walnut': k.box('black', w / 2 - .02, w / 2 + .02, 1.52, 1.56, .022, .03, 'xXyYZ')
    k.lamp(.45, 2.7, 1.4, .7, .3, 2.2); k.lamp(.45, 2.7, -1.4, .7, .3, 2.2); kitmesh(k, nm, 'Puerta')
m = Mesh(); plate(m, 'numeros', (0, 0, 0), (1, 0, 0), (0, 1, 0), .30, .30, (.001, .002, .124, .248)); glb(f'{O}/piso_numero.glb', dict(numeros=dict(tex='numeros.jpg', emisTex='numeros.jpg', base=(.04, .04, .04), emis=(1, 1, 1), power=1.6, rough=.5)), {'Numero_NOLOD': m}, [('Numero', 'Numero_NOLOD', (0, 0, 0), 0, 1)])
LAMPS2 = [(x, z, yaw) for z, yaw in ((294.0, -pi / 2), (306.0, pi / 2), (94.0, -pi / 2), (106.0, pi / 2)) for x in ((26, 71, 128, 172) if z in (294., 94.) else (48, 84, 116, 150))] + [(x, z, yaw) for x, yaw in ((94., 0.), (106., pi)) for z in ((236, 266, 332, 366, 24, 56, 136, 166) if x == 94. else (222, 252, 280, 350, 40, 72, 120, 152))]
