# The second city of Nexus Park and the bridge to it (exec by gen_park_models.py after park_zonas.py). 2000 x 1500 m of streets, blocks of 100 m, no buildings yet.
# Nothing here is a big model: ciudad2.glb is a KIT. The city is a grid of 20 x 15 cells of 100 m, one per street corner; equal corners share one mesh, so the same few meshes are drawn many times (instanced).
#   N<k>_<q>  corner k in full: lines, crossings, tactile paving, kerbs; four quarters of 50 m, each lit by the lamps next to it
#   F<k>      the same corner from afar: surfaces, picture trees and simple lamps in one mesh
#   S<k>      25 corners (500 x 500 m) as one mesh, for the horizon
#   PN<k>, PF<k>, PS, PT   bridge: 100 m stretches near and far, the whole deck from afar, the two towers with their cables
# ciudad2.json says which corner goes where, its trees and lamps, and the solid boxes. platform/play/City2 puts the pieces around the player.
import mapbox_earcut
from shapely.geometry import box as sbox, Polygon, Point, MultiPolygon
from shapely.ops import unary_union
SIZE['pavers'] = SIZE['losa'] = 3.125; SIZE['cesped'] = 6.25; SIZE['concrete'] = SIZE['kerb'] = 2.5          # whole repeats in 100 m: no seam from one corner to the next
NI, NJ, X0, Z0, C_ = 20, 15, 1200., -550., 100.; AVI, AVJ = {0, 4, 9, 14, 19}, {0, 3, 7, 11, 14}; RI, RJ = 4, 7; PARK = (9, 14, 7, 11)      # avenues; roundabout; park between those avenues
PLAZA = {(2, 2), (6, 5), (11, 4), (16, 2), (17, 8), (6, 11), (12, 12), (16, 12), (7, 1)}; SOLO = {(2, 9)}; YB = .14; WALK = 4.6; RC = 4.5
KM = {'losa': dict(tex='pavers.jpg', normal='pavers_n.jpg', base=(.46, .47, .52), rough=.62), **{k: v for k, v in ALLM.items()}, 'cesped': dict(tex='cesped.jpg', base=(.80, .80, .73), rough=.95)}; KM.update({k: v for k, v in ALLM.items() if k in ('asphalt', 'paint', 'yellow', 'manhole', 'pavers', 'tactile', 'kerb', 'soil', 'concrete', 'white', 'metal', 'fin', 'led', 'bark', 'mastil') or k.startswith('hojas_')})
cv2.imwrite(f'{T}/cesped.jpg', cv2.resize(cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/textures/terrain/proc_grass_1k.jpg')), (512, 512), interpolation=cv2.INTER_AREA), [1, 90])
inpark = lambda i, j: PARK[0] <= i < PARK[1] and PARK[2] <= j < PARK[3]                       # block (i, j) lies between lines i, i+1 and j, j+1
def kind(i, j): return 'W' if not (0 <= i < NI - 1 and 0 <= j < NJ - 1) else 'P' if inpark(i, j) else 'Z' if (i, j) in PLAZA else 'A' if (i, j) in SOLO else 'L'
def signature(i, j):
    """half widths, arms (west, east, north, south), kinds of the four quarters (nw, ne, sw, se), roundabout"""
    q = (kind(i - 1, j - 1), kind(i, j - 1), kind(i - 1, j), kind(i, j)); arm = lambda a, b: not (a == b and a in 'PW')
    w = (arm(q[0], q[2]) or (i == 0 and j == 7), arm(q[1], q[3]), arm(q[0], q[1]), arm(q[2], q[3])); return (10 if i in AVI else 5, 10 if j in AVJ else 5, w, q, (i, j) == (RI, RJ))
def parts(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if isinstance(p, Polygon) and p.area > 1e-4]
def fill(me, mat, g, y):
    k = SIZE.get(mat, 2)
    for p in parts(g):
        p = Polygon([(round(a, 4), round(b, 4)) for a, b in p.exterior.coords], [[(round(a, 4), round(b, 4)) for a, b in r.coords] for r in p.interiors]); rings = [np.array(p.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in p.interiors]; v = np.concatenate(rings); I = mapbox_earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
        q = me.part(mat); b = len(q['p'])
        for a, c in v: q['p'].append(V(a, y, c)); q['n'].append(V(0, 1, 0)); q['t'].append((1., 0., 0., 1.)); q['u'].append((a / k, c / k))
        for t in I:
            a, c, d = v[t]; cr = (c[0] - a[0]) * (d[1] - a[1]) - (c[1] - a[1]) * (d[0] - a[0]); q['i'] += [b + int(t[0]), b + int(t[1]), b + int(t[2])] if cr < 0 else [b + int(t[0]), b + int(t[2]), b + int(t[1])]
def paint(me, layers, y, win):
    """layers in order, later ones win; the parts left are written per material"""
    top = Polygon(); out = {}
    for m, g in reversed(layers):
        v = g.intersection(win).difference(top); top = top.union(g.intersection(win))
        if m and not v.is_empty: out[m] = out[m].union(v) if m in out else v
    for m, g in out.items(): fill(me, m, g, y)
def kerbs(me, road, win):
    """the vertical face of the kerb all along the road, without the edge of the cell"""
    for p in parts(road):
        for ring in [p.exterior] + list(p.interiors):
            P = np.array(ring.coords); s = 1 if ring.is_ccw else -1; s = s if ring is p.exterior else s
            for a, b in zip(P, P[1:]):
                m = (a + b) / 2
                if max(abs(m)) > 49.99 or not win.contains(Point(*m)): continue
                d = b - a; L_ = np.linalg.norm(d)
                if L_ < 1e-3: continue
                n = V(-d[1], 0, d[0]) / L_; pr = Point(*(m + V(n[0], n[2]) * .05)); n = n if p.contains(pr) else -n                         # looks at the road
                me.rect('kerb', V(a[0], -.03, a[1]), V(d[0], 0, d[1]), V(0, YB + .03, 0), n)
def corner(sig):
    hv, hh, (w, e, n, s), Q, ring = sig; A_ = [sbox(-hv, -hh, hv, hh)] + [g for f, g in ((w, sbox(-50, -hh, -hv, hh)), (e, sbox(hv, -hh, 50, hh)), (n, sbox(-hv, -50, hv, -hh)), (s, sbox(-hv, hh, hv, 50))) if f]
    if not any((w, e, n, s)): A_ = []
    road = unary_union(A_ + ([Point(0, 0).buffer(34, 24)] if ring else [])) if A_ else Polygon(); cell = sbox(-50, -50, 50, 50)
    if A_: r_ = 7 if ring else RC; big = road.union(unary_union([sbox(*b) for b in ((-60, -hh, -50, hh), (50, -hh, 60, hh), (-hv, -60, hv, -50), (-hv, 50, hv, 60)) if road.intersects(sbox(*b))])); road = big.buffer(r_, 8).buffer(-r_, 8).intersection(cell) if all((w, e, n, s)) or ring else big.buffer(RC, 8).buffer(-RC, 8).intersection(cell); road = road.simplify(.02)
    isl = Point(0, 0).buffer(15, 16) if ring else Polygon(); road = road.difference(isl); grow = lambda d: road.buffer(d, 6) if A_ else Polygon()
    up = [('cesped', cell)]                                                                     # raised part: lawn, then what each quarter adds, then the pavement along the streets
    for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        bx = lambda a, b, c, d: sbox(min(sx * a, sx * b), min(sz * c, sz * d), max(sx * a, sx * b), max(sz * c, sz * d))
        if Q[k] in 'LA': up.append(('losa', bx(0, 50, 0, 50)))                              # A: the block of a building of its own (the car dealership, tools/locales/autos.py)
        if Q[k] == 'Z': up += [('pavers', bx(47.5, 50, 0, 50)), ('pavers', bx(0, 50, 47.5, 50)), ('kerb', Point(sx * 50, sz * 50).buffer(13, 16).intersection(bx(0, 50, 0, 50))), ('pavers', Point(sx * 50, sz * 50).buffer(12.6, 16).intersection(bx(0, 50, 0, 50)))]
    if Q == ('P',) * 4: up += [('pavers', sbox(-2, -50, 2, 50)), ('pavers', sbox(-50, -2, 50, 2)), ('kerb', Point(0, 0).buffer(9.4, 12)), ('pavers', Point(0, 0).buffer(9, 12)), ('cesped', Point(0, 0).buffer(4, 10))]
    else:
        for f, a, g in ((w, Q[0], sbox(-50, -2, 0, 2)), (e, Q[1], sbox(0, -2, 50, 2)), (n, Q[0], sbox(-2, -50, 2, 0)), (s, Q[2], sbox(-2, 0, 2, 50))):
            if not f and a == 'P': up.append(('pavers', g))
    W_ = [Q[0] == Q[2] == 'W', Q[1] == Q[3] == 'W', Q[0] == Q[1] == 'W', Q[2] == Q[3] == 'W']                                                                                      # seafront: a promenade of 14 m
    for f, g in zip(W_, (lambda d: sbox(-hv - d, -50, 0, 50), lambda d: sbox(0, -50, hv + d, 50), lambda d: sbox(-50, -hh - d, 50, 0), lambda d: sbox(-50, 0, 50, hh + d))):
        if f: up += [('kerb', g(14.3)), ('pavers', g(14))]
    if A_: up += [('kerb', grow(WALK + .3)), ('pavers', grow(WALK))]
    far_up = list(up)
    if ring: up += [('pavers', isl), ('kerb', Point(0, 0).buffer(13, 16)), ('cesped', Point(0, 0).buffer(12.7, 16))]; far_up += [('cesped', isl)]
    marks = []; TREE = []; LAMP = []; side = lambda k, a, b: {'w': (-a, b), 'e': (a, b), 'n': (b, -a), 's': (b, a)}[k]
    for f, k, h, o in ((w, 'w', hh, hv), (e, 'e', hh, hv), (n, 'n', hv, hh), (s, 's', hv, hh)):
        if not f: continue
        r0 = 34.5 if ring else o + (RC if h == 5 or o == 5 else RC) * .55; B2 = lambda a, b, c, d: sbox(*(lambda p, q: (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])))(side(k, a, c), side(k, b, d)))
        for z in np.arange(-h + .5, h - .5, 1.12): marks.append(('paint', B2(r0 + .3, r0 + 3.6, z, z + .56)))
        arr = 1 if k in 'en' else -1; marks.append(('paint', B2(r0 + 4.8, r0 + 5.3, *((.35, h - .5) if arr > 0 else (-h + .5, -.35))))); a = r0 + 6.2
        if h == 10:
            marks += [('yellow', B2(a, 50, u, u + .14)) for u in (-.28, .14)] + [('paint', B2(a, 50, u, u + .12)) for u in (-9.6, 9.48)]
            for u in (-5.06, 4.94): marks += [('paint', B2(max(a, d), d + 3, u, u + .12)) for d in np.arange(23, 49, 9.) if d + 3 > a and d + 3 < 50.1]
        else: marks += [('yellow', B2(a, 50, -.09, .09))] + [('paint', B2(a, 50, u, u + .11)) for u in (-4.7, 4.59)]
        if h == 10 or k in 'en': marks.append(('manhole', B2(33 if not ring else 44, (33 if not ring else 44) + .8, h * .45, h * .45 + .8)))
        for sg in (-1, 1): up.append(('tactile', B2(r0 + .2, r0 + 3.7, *sorted((sg * (h + .35), sg * (h + .75))))))
        first = sg_ = 1 if k in 'es' else -1; big = h == 10
        for sg in (-1, 1):
            q = Q[{'w': 0 if sg < 0 else 2, 'e': 1 if sg < 0 else 3, 'n': 0 if sg < 0 else 1, 's': 2 if sg < 0 else 3}[k]]
            for d in (((41., 50.) if ring else (25., 32., 50.)) if big else (26.,)):
                if d == 50 and k in 'wn': continue
                TREE.append((side(k, d, sg * (h + 1.75)), 'Platano' if big else 'Fresno' if k in 'ns' else 'Jacaranda'))
        for d, sg in ((17. if not ring else 38.5, first), (38. if not ring else 45., -first)):
            x, z = side(k, d, sg * (h + .85)); hx, hz = side(k, d, sg * (h - .85)); LAMP.append((x, z, hx, hz, math.atan2(-(hz - z), hx - x)))
    soil_ = [(p, sp) for p, sp in TREE]
    for (x, z), sp in soil_: up += [('kerb', sbox(x - .92, z - .92, x + .92, z + .92)), ('soil', sbox(x - .8, z - .8, x + .8, z + .8))]
    for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        if Q[k] == 'Z': TREE += [((sx * 30, sz * 42), 'Jacaranda'), ((sx * 42, sz * 30), 'Jacaranda'), ((sx * 27, sz * 27), 'Platano')]
        if Q[k] == 'P': TREE += [((sx * 24, sz * 19), 'Platano'), ((sx * 42, sz * 33), 'Jacaranda'), ((sx * 30, sz * 44), 'Fresno')] + ([((sx * 12, sz * 40), 'Platano')] if Q == ('P',) * 4 else [])
    if Q == ('P',) * 4: LAMP += [(sx * 3.2, sz * 30., sx * 1.6, sz * 30., 0. if sx < 0 else math.pi) for sx, sz in ((-1, -1), (1, 1))]
    for f, (ax, sg, h) in zip(W_, (('x', -1, hv), ('x', 1, hv), ('z', -1, hh), ('z', 1, hh))):                     # two rows of trees along the sea
        if f:
            for u in (-37., -12., 12., 37.) if any((w, e, n, s)) else ():
                p = (sg * (h + 18.5), u) if ax == 'x' else (u, sg * (h + 18.5))
                if max(abs(p[0]), abs(p[1])) < 49: TREE.append((p, 'Jacaranda' if u in (-12., 37.) else 'Platano'))
    if ring: TREE += [((9 * math.cos(a), 9 * math.sin(a)), 'Jacaranda') for a in np.arange(6) * math.pi / 3 + .3]
    if W_[0] and w: TREE = [t for t in TREE if not (t[0][0] < -hv and abs(t[0][1]) < 16)]                          # where the bridge arrives
    TREE = [t for i_, t in enumerate(TREE) if all(math.hypot(t[0][0] - u[0][0], t[0][1] - u[0][1]) > 5 for u in TREE[:i_]) and all(math.hypot(t[0][0] - l[0], t[0][1] - l[1]) > 3 for l in LAMP) and not road.buffer(.6).contains(Point(*t[0]))]
    lawn_edge = [f for f in W_]; near = []; raised = cell.difference(road)
    def edge(me, win):
        for f, (a, b, nrm) in zip(lawn_edge, ((V(-50, 0, -50), V(-50, 0, 50), V(-1, 0, 0)), (V(50, 0, 50), V(50, 0, -50), V(1, 0, 0)), (V(50, 0, -50), V(-50, 0, -50), V(0, 0, -1)), (V(-50, 0, 50), V(50, 0, 50), V(0, 0, 1)))):
            if not f: continue
            for u, v in ((0, .5), (.5, 1)):
                p, q = a + (b - a) * u, a + (b - a) * v; m = (p + q) / 2
                if win.buffer(.01).contains(Point(m[0], m[2])): me.rect('kerb', V(p[0], -.6, p[2]), q - p, V(0, YB + .6, 0), nrm)
    def sculpture(me, lod):
        for a in np.arange(3) * 2 * math.pi / 3:
            c, s_ = math.cos(a), math.sin(a); beam(me, 'white', (5 * c, 0, 5 * s_), (1.2 * math.cos(a + 1.9), 22, 1.2 * math.sin(a + 1.9)), .9, .45)
            if not lod: beam(me, 'led', (5.5 * c, .2, 5.5 * s_), (1.75 * math.cos(a + 1.9), 21, 1.75 * math.sin(a + 1.9)), .12, .12)
    def cables(me, win):
        """narrow streets: cables with small lamps from wall to wall, and yellow posts where the crossings begin"""
        for f, k, h, o, qa, qb in ((w, 'w', hh, hv, 0, 2), (e, 'e', hh, hv, 1, 3), (n, 'n', hv, hh, 0, 1), (s, 's', hv, hh, 2, 3)):
            if not f: continue
            if h == 5 and not ring and Q[qa] == Q[qb] == 'L':
                for d, y_ in ((33., 9.2), (43.5, 8.3)):
                    if not win.contains(Point(*side(k, d, .01))): continue
                    P_ = [(t, y_ - 1.5 * (1 - (t / 15.6) ** 2)) for t in np.linspace(-15.6, 15.6, 9)]
                    for (a, ya), (b, yb) in zip(P_, P_[1:]): p, q = side(k, d, a), side(k, d, b); beam(me, 'fin', (p[0], ya, p[1]), (q[0], yb, q[1]), .035, .035)
                    for a, ya in P_[1:-1]: p = side(k, d, a); me.box('led', V(p[0] - .09, ya - .30, p[1] - .09), V(p[0] + .09, ya - .04, p[1] + .09), 'xXzZy')
            r1 = 34.5 if ring else o + RC * .55
            for sg in (-1, 1):
                if Q[qa if sg < 0 else qb] != 'L': continue
                for d in (r1 + 4.6, r1 + 6.2, r1 + 7.8):
                    p = side(k, d, sg * (h + .5))
                    if win.contains(Point(*p)): me.box('yellow', V(p[0] - .07, YB, p[1] - .07), V(p[0] + .07, YB + .85, p[1] + .07), 'xXzZY')
    for win in (sbox(-50, -50, 0, 0), sbox(0, -50, 50, 0), sbox(-50, 0, 0, 50), sbox(0, 0, 50, 50)):
        me = Mesh(); paint(me, up + [(None, road)], YB, win); edge(me, win)
        if A_: paint(me, [('asphalt', road)] + [(m, g.intersection(road)) for m, g in marks], 0., road.intersection(win)); kerbs(me, road, win)
        cables(me, win)
        if ring and win.bounds[0] < 0 and win.bounds[1] < 0: sculpture(me, 0)
        near.append(me)
    F_ = Mesh(); keep = [(m, g.simplify(.15)) for m, g in far_up if m != 'kerb']; rf = road.simplify(.12); paint(F_, keep + [(None, rf)], YB, cell); edge(F_, sbox(-51, -51, 51, 51))
    if A_: fill(F_, 'asphalt', rf, 0.); kerbs(F_, rf, sbox(-51, -51, 51, 51))
    if ring: sculpture(F_, 1)
    H = Mesh(); paint(H, [(m, g.simplify(.6)) for m, g in far_up if m != 'kerb'] + [('asphalt', road.simplify(.6))], .02, cell); edge(H, sbox(-51, -51, 51, 51))       # for the horizon: one level, no kerbs
    return dict(near=near, far=F_, hor=H, trees=TREE, lamps=LAMP)
def far_trees(me, trees_, off, tall=1.):
    for (x, z), sp in trees_: a = (x * 7.3 + z * 3.1) % 3; merge(me, trees[sp + '_LOD2'], (None, None, (x + off[0], YB - .04, z + off[1]), a, 1.))
def far_lamp(me, l, y=0., mast=True):
    x, z, hx, hz, _ = l; d = V(hx - x, 0, hz - z); d = d / np.linalg.norm(d)
    if mast: me.box('mastil', V(x - .07, y, z - .07), V(x + .07, y + 7.3, z + .07), 'xXzZ')
    if not mast: me.box('led', V(hx - .5, y + 7.1, hz - .5), V(hx + .5, y + 7.4, hz + .5), 'xXzZ'); return
    a, b = V(x, y + 7.2, z) + d * .7, V(x, y + 7.36, z) + d * 2.7; p = np.minimum(a, b) - V(.12, 0, .12) * V(abs(d[2]), 0, abs(d[0])) * 1.4; q = np.maximum(a, b) + V(.12, 0, .12) * V(abs(d[2]), 0, abs(d[0])) * 1.4; me.box('led', p, q, 'xXzZy')
sigs = {}; CELL = []; c2 = {}; made = []
for j in range(NJ):
    for i in range(NI): CELL.append(sigs.setdefault(signature(i, j), len(sigs)))
for sg, k in sigs.items():
    m = corner(sg); made.append(m); far_trees(m['far'], m['trees'], (0, 0)); [far_lamp(m['far'], l) for l in m['lamps']]
    for q, me in enumerate(m['near']): c2[f'N{k}_{q}_NOLOD'] = me
    c2[f'F{k}_NOLOD'] = m['far']
def put_in(into, me, ox, oz):
    for k, q in me.m.items(): d = into.part(k); b = len(d['p']); d['p'] += [p + V(ox, 0, oz) for p in q['p']]; d['n'] += q['n']; d['t'] += q['t']; sz = SIZE.get(k, 2); d['u'] += [(u[0], u[1]) for u in q['u']]; d['i'] += [b + i_ for i_ in q['i']]
cx = lambda i: X0 + C_ * (i + .5); cz = lambda j: Z0 + C_ * (j + .5)
for J_ in range(3):
    for I_ in range(4):
        me = Mesh()
        for j in range(J_ * 5, J_ * 5 + 5):
            for i in range(I_ * 5, I_ * 5 + 5):
                m = made[CELL[j * NI + i]]; put_in(me, m['hor'], (i - I_ * 5 - 2) * 100., (j - J_ * 5 - 2) * 100.); far_trees(me, m['trees'][::2], ((i - I_ * 5 - 2) * 100., (j - J_ * 5 - 2) * 100.)); [far_lamp(me, (l[0] + (i - I_ * 5 - 2) * 100., l[1] + (j - J_ * 5 - 2) * 100., l[2] + (i - I_ * 5 - 2) * 100., l[3] + (j - J_ * 5 - 2) * 100., 0), 0, False) for l in m['lamps'][::2]]
        c2[f'S{J_ * 4 + I_}_NOLOD'] = me
# ---------------------------------------------------------------- the bridge: 800 m, cable-stayed, two towers; four lanes and a walkway on each side
BX0, BX1, BH, RAMP = 400., 1200., 15., 320.
def by(x): t = min(x - BX0, BX1 - x) / RAMP; return BH if t >= 1 else BH * .5 * (1 - math.cos(math.pi * max(0, t)))
st_ = np.arange(BX0, BX1 + 1, 20.); byl = lambda x: float(np.interp(x, st_, [by(v) for v in st_]))                   # straight stretches of 20 m: the solid boxes follow exactly the same line
def nrm(x): s_ = (byl(min(BX1, x + 10)) - byl(max(BX0, x - 10))) / (min(BX1, x + 10) - max(BX0, x - 10)); return unit(V(-s_, 1, 0))
def strip(me, mat, xa, xb, z0, z1, dy, up=1):
    """a band of the deck from xa to xb, bent every 20 m"""
    X_ = [xa] + [float(v) for v in st_ if xa + .01 < v < xb - .01] + [xb]; k = SIZE.get(mat, 2)
    for a, b in zip(X_, X_[1:]):
        P = [V(a, byl(a) + dy, z1), V(b, byl(b) + dy, z1), V(b, byl(b) + dy, z0), V(a, byl(a) + dy, z0)]; na, nb = nrm(a) * up, nrm(b) * up; me.quad(mat, P, [na, nb, nb, na], unit(P[1] - P[0]), [(q[0] / k - xa // k, q[2] / k) for q in P])
def wall(me, mat, xa, xb, z, y0, y1, sg):
    X_ = [xa] + [float(v) for v in st_ if xa + .01 < v < xb - .01] + [xb]; k = SIZE.get(mat, 2)
    for a, b in zip(X_, X_[1:]): P = [V(a, byl(a) + y0, z), V(b, byl(b) + y0, z), V(b, byl(b) + y1, z), V(a, byl(a) + y1, z)]; me.quad(mat, P, V(0, 0, sg), V(1, 0, 0), [(a / k - xa // k, y0 / k), (b / k - xa // k, y0 / k), (b / k - xa // k, y1 / k), (a / k - xa // k, y1 / k)])
def deck(me, a, b, lod):
    strip(me, 'asphalt', a, b, 190., 210., 0)
    for s_ in (-1, 1):
        z = lambda v: 200 + s_ * v; zz = lambda u, v: (min(z(u), z(v)), max(z(u), z(v)))
        strip(me, 'pavers', a, b, *zz(10.45, 14.2), YB); wall(me, 'concrete', a, b, z(14.6), -1.7, .30, s_); strip(me, 'concrete', a, b, *zz(14.2, 14.6), .30); wall(me, 'concrete', a, b, z(14.2), YB, .30, -s_)
        wall(me, 'concrete', a, b, z(10), 0, .82, -s_); wall(me, 'concrete', a, b, z(10.45), YB, .82, s_); strip(me, 'concrete', a, b, *zz(10., 10.45), .82)
        if lod < 2: strip(me, 'fin', a, b, *zz(14.34, 14.46), 1.32); wall(me, 'fin', a, b, z(14.46), 1.24, 1.32, s_); wall(me, 'fin', a, b, z(14.34), 1.24, 1.32, -s_)
        if lod == 0:
            for dy in (.55, .80, 1.05): wall(me, 'metal', a, b, z(14.42), dy, dy + .035, s_); wall(me, 'metal', a, b, z(14.38), dy, dy + .035, -s_)
            for x in np.arange(a + 1.25, b, 2.5): me.box('metal', V(x - .035, byl(x) + .30, z(14.4) - .04), V(x + .035, byl(x) + 1.25, z(14.4) + .04), 'xXzZ')
            wall(me, 'led', a, b, z(10.46), .62, .66, s_)
    strip(me, 'concrete', a, b, 185.4, 214.6, -1.7, -1)
def lines(me, a, b):
    R_ = [('yellow', 199.72, 199.86, a, b), ('yellow', 200.14, 200.28, a, b), ('paint', 190.4, 190.52, a, b), ('paint', 209.48, 209.6, a, b)] + [('paint', zz - .06, zz + .06, x, x + 3) for zz in (195., 205.) for x in np.arange(a + 1, b - 3, 9.)]
    return R_
class Deck(Mesh): pass
PIECE = [(float(a), float(a) + 50.) for a in np.arange(BX0, BX1, 50.)]
for k, (a, b) in enumerate(PIECE):
    me = Mesh(); deck(me, a, b, 0); q = me.m.pop('asphalt')                                        # the road again, cut around its lines so nothing is stacked
    L_ = lines(me, a, b); E_ = sorted({190., 210., *[v for r_ in L_ for v in r_[1:3]]})
    for z0, z1 in zip(E_, E_[1:]):
        c_ = (z0 + z1) / 2; hit_ = [r_ for r_ in L_ if r_[1] < c_ < r_[2]]
        if not hit_: strip(me, 'asphalt', a, b, z0, z1, 0); continue
        x = a
        for m, _, _, u, v in sorted(hit_, key=lambda r_: r_[3]):
            if u > x + .01: strip(me, 'asphalt', x, u, z0, z1, 0)
            strip(me, m, u, v, z0, z1, 0); x = v
        if x < b - .01: strip(me, 'asphalt', x, b, z0, z1, 0)
    c2[f'PN{k}_NOLOD'] = me
BL = []
for n_, x in enumerate(np.arange(BX0 + 12, BX1, 21.)):                              # one every 21 m, on alternate sides
    for s_ in ((-1, 1)[n_ % 2],): BL.append((float(x), 200 + s_ * 10.22, float(x), 200 + s_ * 6.6, math.pi / 2 * s_, byl(x) + .80))
for k in range(8):
    a, b = BX0 + k * 100, BX0 + k * 100 + 100; me = Mesh(); deck(me, a, b, 1); [far_lamp(me, l[:5], l[5]) for l in BL if a <= l[0] < b]; c2[f'PF{k}_NOLOD'] = me
me = Mesh(); deck(me, BX0, BX1, 2); [far_lamp(me, l[:5], l[5], False) for l in BL]; c2['PS_NOLOD'] = me
me = Mesh(); TOW = (620., 980.); PH = 92.
for tx in TOW:
    leg = lambda s_, y: V(tx, y, 200 + s_ * (22 - 15.5 * max(0., (y + 6)) / (PH + 6)))
    for s_ in (-1, 1): beam(me, 'white', tuple(leg(s_, -6)), tuple(leg(s_, PH)), 4.2, 3.0); beam(me, 'led', tuple(leg(s_, 24) + V(0, 0, s_ * 1.52)), tuple(leg(s_, PH - 4) + V(0, 0, s_ * 1.52)), .5, .08)
    for y, h_ in ((byl(tx) - 3.4, 3.), (62., 2.6), (PH - 1.5, 3.)): p, q = leg(-1, y), leg(1, y); me.box('white', V(tx - 1.6, y - h_ / 2, p[2]), V(tx + 1.6, y + h_ / 2, q[2]), 'xXyY')
    for s_ in (-1, 1): me.box('concrete', V(tx - 6, -8, 200 + s_ * 22 - 5), V(tx + 6, 1.4, 200 + s_ * 22 + 5), 'xXzZY')
    for n_ in range(11):
        for d_ in (-1, 1):
            x = tx + d_ * (18 + n_ * 15.); top = 48 + n_ * 4.
            for s_ in (-1, 1): p = leg(s_, top); tube(me, 'fin', (tx, p[1], p[2]), .15, 1, 3, .15, cap=False) if False else beam(me, 'fin', tuple(p), (x, byl(x) + .2, 200 + s_ * 14.95), .24, .24)
for x in [440., 480., 520., 560., 1040., 1080., 1120., 1160.]:
    for s_ in (-1, 1): me.box('concrete', V(x - 1.2, -6, 200 + s_ * 8 - 1.6), V(x + 1.2, byl(x) - 1.7, 200 + s_ * 8 + 1.6), 'xXzZ')
c2['PT_NOLOD'] = me
# ---------------------------------------------------------------- the first city as one mesh, seen from the bridge and from the other side
me = Mesh(); g1 = lambda a, b, c, e: sbox(a, c, b, e)
paint(me, [('pavers', g1(0, 400, 0, 400))] + [('cesped', g1(*g[:4])) for g in GRASS] + [('cesped', g1(215, 400, *q)) for q in ((0, 185), (215, 400))] + [('asphalt', g1(*q)) for q in ((0, 400, 190, 210), (190, 210, 0, 400), (95, 105, 0, 392), (10, 190, 95, 105), (10, 190, 295, 305))], 0., g1(-1, 401, -1, 401))
for k, m in FAR1.items():
    for a, q in m.m.items():
        if a in ('paint', 'yellow', 'kerb', 'band', 'soil', 'tactile', 'manhole', 'mastil', 'metal', 'gravel', 'rail', 'led'): continue
        d = me.part(a); b = len(d['p']); [d[c].extend(q[c]) for c in 'pntu']; d['i'] += [b + v for v in q['i']]
c2['C1_NOLOD'] = me; print('first city from afar', me.tris(), {a: len(q['i']) // 3 for a, q in me.m.items()})
S2 = []; lx = lambda i: cx(i); hw = lambda i, s: 10 if i in s else 5
def xr(i): return (X0 if i < 0 else lx(i) + hw(i, AVI), X0 + 2000 if i >= NI - 1 else lx(i + 1) - hw(i + 1, AVI))
def zr(j): return (Z0 if j < 0 else cz(j) + hw(j, AVJ), Z0 + 1500 if j >= NJ - 1 else cz(j + 1) - hw(j + 1, AVJ))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'park_cyber.py')).read()); exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'park_elevados.py')).read()); LOTS = lots(); KM.update(CM2); OWN2 = {'cesped', 'losa', 'distrito', *CM2}
used2 = {k for m in c2.values() for k in m.m}; glb(f'{O}/ciudad2.glb', {k: ({a: b for a, b in m.items() if a not in ('tex', 'normal', 'emisTex')} if k not in OWN2 else m) for k, m in KM.items() if k in used2}, c2, [(n.replace('_NOLOD', ''), n, (0, 0, 0), 0, 1) for n in c2])
# ---------------------------------------------------------------- solid parts: raised blocks, merged where no street separates them
rx, rz = cx(RI), cz(RJ)
def arc(b):
    """a block with its corner cut by the roundabout"""
    a0, a1, c0, c1 = b; sx = 1 if a0 > rx else -1; sz = 1 if c0 > rz else -1; out = []; n_ = 8; ed = np.linspace(10, 34, n_ + 1)
    for u, v in zip(ed, ed[1:]):
        w_ = max(10., math.sqrt(max(0, 34 ** 2 - ((u + v) / 2) ** 2))); far_ = (c1 if sz > 0 else c0) - rz; out.append((rx + sx * u, rx + sx * v, rz + sz * w_, rz + far_))
    out.append((rx + sx * 34, a1 if sx > 0 else a0, c0, c1)); return [(min(a, b_), max(a, b_), min(c, d), max(c, d)) for a, b_, c, d in out]
for j in range(NJ - 1):
    for i in range(NI - 1):
        if inpark(i, j): continue
        b = (*xr(i), *zr(j)); S2 += arc(b) if i in (RI - 1, RI) and j in (RJ - 1, RJ) else [b]
S2.append((xr(PARK[0])[0], xr(PARK[1] - 1)[1], zr(PARK[2])[0], zr(PARK[3] - 1)[1]))
xw, xe, zn, zs_ = lx(0) - 10, lx(NI - 1) + 10, cz(0) - 10, cz(NJ - 1) + 10; S2 += [(X0, xw, Z0, 190.), (X0, xw, 210., Z0 + 1500), (xe, X0 + 2000, Z0, Z0 + 1500), (xw, xe, Z0, zn), (xw, xe, zs_, Z0 + 1500)]
ed = np.linspace(-15, 15, 9); S2 += [(rx + a, rx + b, rz - w_, rz + w_) for a, b in zip(ed, ed[1:]) for w_ in (math.sqrt(max(.1, 225 - ((a + b) / 2) ** 2)),)]
bs = [[round(float(v), 2) for v in (x, byl(x), byl(x + 20))] for x in st_[:-1]]
r_ = np.random.default_rng(77); CHIPS = []                                                    # cyberbits lying about: x, y, z, worth. One on most street corners, some on the bridge and in the first city
worth = lambda: int(r_.choice([100, 200, 500], p=[.62, .27, .11]))
for j in range(NJ):
    for i in range(NI):
        hv, hh, arms, Q, ring = signature(i, j); L_ = [k for k in range(4) if Q[k] == 'L']
        if ring or not all(arms) or not L_ or r_.random() < .15: continue
        k = int(r_.choice(L_)); sx, sz = ((-1, -1), (1, -1), (-1, 1), (1, 1))[k]; CHIPS.append([round(cx(i) + sx * (hv + 3.5), 2), YB, round(cz(j) + sz * (hh + 3.5), 2), worth()])
for x in np.arange(470., 1150., 110.): CHIPS.append([float(x), round(byl(x) + YB, 2), 212.3 if int(x) // 110 % 2 else 187.7, worth()])
for a, b in ((186.2, 60.), (186.2, 128.), (213.8, 92.), (213.8, 168.), (186.2, 262.), (213.8, 330.), (60., 186.2), (128., 213.8), (262., 186.2), (330., 213.8)): CHIPS.append([a, .12, b, worth()])
rd = lambda q: [round(float(v), 3) for v in q]; SPN = ['Platano', 'Fresno', 'Jacaranda']
with open(f'{O}/ciudad2.json', 'w') as f: json.dump(dict(x0=X0, z0=Z0, cell=C_, ni=NI, nj=NJ, cells=CELL, corners=[dict(trees=[[SPN.index(sp), *rd(p)] for p, sp in m['trees']], lamps=[rd(l) for l in m['lamps']]) for m in made], solids=[rd(b) for b in S2], top=YB, kinds=[dict(solids=[rd(q) for q in e['solids']], occ=[rd(q) for q in e['occ']], luz=[rd(q) for q in e['luz']], muros=[rd(q) for q in e['muros']], loc=[rd(q) for q in e['loc']], top=e['top']) for e in EK], districts=DIS, chips=CHIPS, locales=LOCALES + ['autos'], solo=[[5, 1500., 438., 2]], lots=LOTS, elev=dict(units=ELEV, feet=[rd(q) for q in PIL], motorway=dict(loop=HLOOP, y=HY, bend=BEND), railway=dict(loop=TLOOP, y=TY, bend=BEND), stops=[list(q) for q in sorted(EST)]), bridge=dict(x0=BX0, x1=BX1, step=20, spans=bs, lamps=[rd(l) for l in BL], towers=TOW)), f)
print('lots', len(LOTS), 'mega', sum(q[0] < NM for q in LOTS), 'tall', sum(NM <= q[0] < NM + NT for q in LOTS)); print('ciudad2:', len(sigs), 'corners', sum(len(made[c]['trees']) for c in CELL), 'trees', sum(len(made[c]['lamps']) for c in CELL), 'lamps', len(S2), 'solids', 'far tris', sum(m['far'].tris() for m in made) // len(made), 'near', sum(q.tris() for m in made for q in m['near']) // len(made), 'horizon', sum(c2[f'S{k}_NOLOD'].tris() for k in range(12)))
