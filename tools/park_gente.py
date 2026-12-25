"""Where people walk, stand and work (gente.json) and the drawing of the minimap (mapa.txt). Reads the finished layouts. usage: park_gente.py <models/park dir>"""
import json, sys, math, numpy as np
O = sys.argv[1]; L1 = json.load(open(f'{O}/park_layout.json')); L2 = json.load(open(f'{O}/ciudad2.json')); rng = np.random.default_rng(5)
NI, NJ, X0, Z0, C_ = 20, 15, 1200., -550., 100.; AVI, AVJ = {0, 4, 9, 14, 19}, {0, 3, 7, 11, 14}; RI, RJ = 4, 7; PARK = (9, 14, 7, 11); PLAZA = {(2, 2), (6, 5), (11, 4), (16, 2), (17, 8), (6, 11), (12, 12), (16, 12), (7, 1)}; SOLO = {(2, 9)}      # as park_ciudad2.py
cx = lambda i: X0 + C_ * (i + .5); cz = lambda j: Z0 + C_ * (j + .5); inpark = lambda i, j: PARK[0] <= i < PARK[1] and PARK[2] <= j < PARK[3]
kind = lambda i, j: 'W' if not (0 <= i < NI - 1 and 0 <= j < NJ - 1) else 'P' if inpark(i, j) else 'Z' if (i, j) in PLAZA else 'A' if (i, j) in SOLO else 'L'
hv = lambda i: 10 if i in AVI else 5; hh = lambda j: 10 if j in AVJ else 5
def arms(i, j): q = (kind(i - 1, j - 1), kind(i, j - 1), kind(i - 1, j), kind(i, j)); f = lambda a, b: not (a == b and a in 'PW'); return f(q[0], q[2]) or (i == 0 and j == 7), f(q[1], q[3]), f(q[0], q[1]), f(q[2], q[3])
# ---------------------------------------------------------------- pavements as a graph
N, E, ID = [], [], {}; OFF = 3.5
def node(k, x, z, y=.14):
    if k not in ID: ID[k] = len(N); N.append([round(x, 2), round(z, 2), y])
    return ID[k]
for j in range(NJ):
    for i in range(NI):
        if (i, j) == (RI, RJ): continue
        w, e, n, s = arms(i, j)
        for sx, sz, q, a, b in ((-1, -1, kind(i - 1, j - 1), w, n), (1, -1, kind(i, j - 1), e, n), (-1, 1, kind(i - 1, j), w, s), (1, 1, kind(i, j), e, s)):
            if q != 'W' and (a or b): node((i, j, sx, sz), cx(i) + sx * (hv(i) + OFF), cz(j) + sz * (hh(j) + OFF))
def edge(a, b, cross):
    if a in ID and b in ID: E.append([ID[a], ID[b], int(cross)])
for j in range(NJ):
    for i in range(NI):
        w, e, n, s = arms(i, j)
        for sz in (-1, 1):
            if e: edge((i, j, 1, sz), (i + 1, j, -1, sz), 0)
            if n if sz < 0 else s: edge((i, j, -1, sz), (i, j, 1, sz), 1)
        for sx in (-1, 1):
            if s: edge((i, j, sx, 1), (i, j + 1, sx, -1), 0)
            if w if sx < 0 else e: edge((i, j, sx, -1), (i, j, sx, 1), 1)
# the car dealership: people come in from the pavement, go round the stage and leave
for _, x0, z0, q in L2['solo']:
    g = lambda x, z: (x0 - x, z0 - z) if q == 2 else (x0 + x, z0 + z); P_ = {k: node(('solo', k), *g(*p), y) for k, p, y in (('calle', (0., 29.5), .14), ('puerta', (0., 2.), .165), ('A', (0., -4.8), .165), ('B', (-6.2, -8.), .165), ('C', (-6.2, -17.5), .165), ('D', (0., -20.), .165), ('E', (6.2, -17.5), .165), ('F', (6.2, -8.), .165))}
    near_ = sorted((k for k in ID if k[0] != 'solo'), key=lambda k: math.dist(N[ID[k]][:2], g(0., 29.5)))[:2]; [E.append([P_['calle'], ID[k], 0]) for k in near_]; [E.append([P_[a], P_[b], 0]) for a, b in ('calle puerta', 'puerta A', 'A B', 'B C', 'C D', 'D E', 'E F', 'F A') and [w.split() for w in ('calle puerta', 'puerta A', 'A B', 'B C', 'C D', 'D E', 'E F', 'F A')]]
# first city: the pavements of the two avenues and of the streets
S1 = np.array([b for b in L1['solids'] if b[3] > .35 and b[2] < 1.7 and b[3] - b[2] > .3]); TR = L1['trunks']; LA = L1['lamps']
def clear(x, z, r): return not ((S1[:, 0] - r < x) & (S1[:, 1] + r > x) & (S1[:, 4] - r < z) & (S1[:, 5] + r > z)).any() and all((x - t[0]) ** 2 + (z - t[1]) ** 2 > (r + t[2]) ** 2 for t in TR) and all((x - t[0]) ** 2 + (z - t[1]) ** 2 > (r + .1) ** 2 for t in LA)
def way(ax, c, cuts):
    """a straight pavement: ax 'x' runs along x at z = c; cuts = its nodes, and which stretches are crossings"""
    P = [(t, c) if ax == 'x' else (c, t) for t in cuts]
    for a, b in zip(P, P[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); road = lambda v: 95 < v < 105 or 190 < v < 210 or 295 < v < 305; cr = road(m[0] if ax == 'x' else m[1]) and math.dist(a, b) < 32; n_ = int(math.dist(a, b) * 2) + 1
        bad = [t for t in np.linspace(0, 1, n_) if not clear(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .32)]
        if bad and not cr: print('  blocked', ax, c, a, b, len(bad), '/', n_); continue
        E.append([node(('c1', *a), *a, .175 if 0 else .14), node(('c1', *b), *b), int(cr)])
C1 = [4, 45, 93, 107, 150, 186.2, 213.8, 260, 330, 396]
for c in (186.2, 213.8): way('x', c, C1); way('z', c, [q for q in C1])
print('walks', len(N), 'nodes', len(E), 'edges')
for a, b, c in E:                                                                              # nothing solid of the second city on the way
    pass
# ---------------------------------------------------------------- shops of the second city (room axes: +z is the street) and storeys of the first
SH = {'ramen': dict(e=[-.8, -9.76, 0, 'kenji', 'trabaja']), 'arcade': dict(e=[.3, -9.74, 0, 'pixel', 'quieto']), 'ropa': dict(e=[.2, -9.94, 0, 'vera', 'quieto']), 'farma': dict(e=[.4, -9.55, 0, 'irina', 'quieto']), 'lobby': dict(e=[0., -9.2, 0, 'bruno', 'quieto']), 'autos': dict(e=[13.2, -21.55, 0, 'don', 'quieto'])}
def spots(sol, x0, x1, z0, z1, n, seed, avoid=(), r=.42, pairs=.5, step=.25, gap=1.5):
    """free places to stand: singles beside something, and couples that face each other"""
    g = np.random.default_rng(seed); s = np.array([b for b in sol if b[2] < 1.7 and b[3] > .12]); G = [(x, z) for x in np.arange(x0 + r, x1 - r + .01, step) for z in np.arange(z0 + r, z1 - r + .01, step)]; out = []
    d = lambda x, z: np.hypot(np.maximum(0, np.maximum(s[:, 0] - x, x - s[:, 1])), np.maximum(0, np.maximum(s[:, 4] - z, z - s[:, 5]))) if len(s) else np.array([9.])
    free = [p for p in G if d(*p).min() > r and all(math.dist(p, a[:2]) > a[2] for a in avoid)]; taken = []; g.shuffle(free)
    for x, z in free:
        if len(out) >= n: break
        if any(math.dist((x, z), t) < gap for t in taken): continue
        if g.random() < pairs and len(out) + 2 <= n:
            for a in g.permutation(8) * math.pi / 4:
                q = (x + .95 * math.sin(a), z + .95 * math.cos(a))
                if x0 + r < q[0] < x1 - r and z0 + r < q[1] < z1 - r and d(*q).min() > r and all(math.dist(q, t) > gap for t in taken) and all(math.dist(q, b[:2]) > b[2] for b in avoid): out += [[round(x, 2), round(z, 2), round(a, 2), 1], [round(q[0], 2), round(q[1], 2), round(a + math.pi, 2), 1]]; taken += [(x, z), q]; break
        else:
            k = d(x, z)
            if k.min() > 1.6: continue
            b = s[k.argmin()]; tx, tz = min(max(x, b[0]), b[1]), min(max(z, b[4]), b[5]); a = math.atan2(tx - x, tz - z); a = a if b[3] > 1.3 or g.random() < .4 else a + math.pi; out.append([round(x, 2), round(z, 2), round(a, 2), 0]); taken.append((x, z))
    return out
for k, v in SH.items(): s = json.load(open(f'{O}/local_{k}.json'))['solids']; v['c'] = [spots(s, -17., 17., -23.5, -2., 6, 500 + q * 7, avoid=((13.2, -18.9, 1.7), (0, -2.5, 2.4), (0, -5, 1.8), (-6.2, -8, 1.2), (6.2, -8, 1.2), (-6.2, -17.5, 1.2), (6.2, -17.5, 1.2)), r=.5, pairs=.6, gap=4.) if k == 'autos' else spots(s, -5.6, 5.6, -7.9 if k != 'lobby' else -7., -.9, 3, q * 7 + len(k), avoid=((0, 0, 2.0), (0, -2, 1.1), (0, -4, 1.0), (0, -6, 1.0), (0, -7.8, 1.7))) for q in range(4)]
ST = {}
for k in 'ABC':
    q = L1['storeys'][k]; w, dp = q['w'], q['d']; hall = (-w + .4, w - .4, -1.45, 1.45) if k != 'C' else (-w + .5, w - .5, -1.4, 6.); dz = [(d[0], d[1], 1.05) for d in q['doors']]; ST[k] = [spots(q['solids'], *hall, 5, 40 + n * 3, avoid=dz + [(0, -1.5, 1.7)], r=.40, pairs=.6, gap=2.) + spots(q['solids'], -w + .4, w - .4, -dp + .4, -1.8, 2, 90 + n, avoid=dz, pairs=.8) + spots(q['solids'], -w + .4, w - .4, 1.8, dp - .4, 2, 120 + n, avoid=dz, pairs=.8) for n in range(4)]; print(k, ST[k][0])
# ground floors of the first city: whoever serves stands behind a counter with its back to a wall
RO = []
for n, (x0, x1, z0, z1, h) in enumerate(L1['rooms']):
    s = [b for b in L1['solids'] if b[0] < x1 and b[1] > x0 and b[4] < z1 and b[5] > z0 and b[2] < 1.7 and b[3] > .3]; a = np.array(s); serve = []
    for b in s:
        w, d, t = b[1] - b[0], b[5] - b[4], b[3]
        if not (.85 < t < 1.25 and max(w, d) > 1.8 and .3 < min(w, d) < 1.3): continue
        for ax, sg in (((1, -1), (1, 1)) if w > d else ((0, -1), (0, 1))):
            p = [(b[0] + b[1]) / 2, (b[4] + b[5]) / 2]; p[ax] = (b[4 + (sg > 0)] if ax else b[int(sg > 0)]) + sg * .48; o = [((q[0] - .30 < p[0] < q[1] + .30) and (q[4] - .30 < p[1] < q[5] + .30)) for q in s]
            if any(o): continue
            back = 9.
            for t_ in np.arange(.3, 2.6, .1):
                c = list(p); c[ax] += sg * t_
                if any(q[0] < c[0] < q[1] and q[4] < c[1] < q[5] and q[3] > .8 for q in s) or not (x0 + .1 < c[0] < x1 - .1 and z0 + .1 < c[1] < z1 - .1): back = t_; break
            if back < 1.7: serve.append((back, [round(p[0], 2), round(p[1], 2), round({(1, 1): math.pi, (1, -1): 0., (0, 1): -math.pi / 2, (0, -1): math.pi / 2}[(ax, sg)], 2)]))
    serve = [q for _, q in sorted(serve)][:1]; big = (x1 - x0) * (z1 - z0); c = spots(s, x0 + .8, x1 - .8, z0 + .8, z1 - .8, 2 if big < 200 else 4 if big < 900 else 7, 200 + n, avoid=[(q[0], q[1], 1.6) for q in serve], r=.5, pairs=.55, step=.5, gap=2.5); RO.append(dict(r=[x0, x1, z0, z1], e=serve, c=c)); print('room', n, 'staff', len(serve), 'people', len(c))
json.dump(dict(nodes=N, edges=E, shops=SH, storeys=ST, rooms=RO), open(f'{O}/gente.json', 'w'), separators=(',', ':'))
# ---------------------------------------------------------------- minimap: one shape per line
M = []; f = lambda *a: ' '.join(('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, (float, np.floating)) else str(v) for v in a)
M += [f('L', 0., 0., 400., 400.), f('L', X0, Z0, X0 + 2000, Z0 + 1500), f('L', 400., 185.4, 1200., 214.6)]                     # land
for g in L1['grass']: M.append(f('P', *[float(q) for q in (g[0], g[2], g[1], g[3])]))
for q in ((215., 0., 400., 185.), (215., 215., 400., 400.)): M.append(f('P', *q))
M.append(f('P', cx(PARK[0]) + 10, cz(PARK[2]) + 10, cx(PARK[1]) - 10, cz(PARK[3]) - 10))
for i, j in PLAZA: M.append(f('P', cx(i) + hv(i) + 4, cz(j) + hh(j) + 4, cx(i + 1) - hv(i + 1) - 4, cz(j + 1) - hh(j + 1) - 4))
R = [(0., 190., 400., 210.), (190., 0., 210., 400.), (95., 0., 105., 392.), (10., 95., 190., 105.), (10., 295., 190., 305.), (400., 190., 1200., 210.), (1200., 190., 1250., 210.)]
def runs(ok):
    a = None; out = []
    for k, v in enumerate(ok + [False]):
        if v and a is None: a = k
        if not v and a is not None: out.append((a, k)); a = None
    return out
for j in range(NJ):
    for a, b in runs([arms(i, j)[1] for i in range(NI - 1)]): R.append((cx(a) - hv(a), cz(j) - hh(j), cx(b) + hv(b), cz(j) + hh(j)))
for i in range(NI):
    for a, b in runs([arms(i, j)[3] for j in range(NJ - 1)]): R.append((cx(i) - hv(i), cz(a) - hh(a), cx(i) + hv(i), cz(b) + hh(b)))
M += [f('R', *[float(v) for v in q]) for q in R]; M.append(f('O', cx(RI), cz(RJ), 34., 15.))
def turned(x, z, q):
    for _ in range(q): x, z = z, -x
    return x, z
for k, x, z, t in L2['lots']:
    K = L2['kinds'][k]
    for a, b, c, d in [q[:4] for q in K['solids']]: p, q = turned(a, c, t), turned(b, d, t); M.append(f('B', *[float(v) for v in (x + min(p[0], q[0]), z + min(p[1], q[1]), x + max(p[0], q[0]), z + max(p[1], q[1]))], int(K['top'])))
    for a, c, r, s_ in K['loc']: p = turned(a, c, t); M.append(f('K', round(x + p[0], 1), round(z + p[1], 1), int(s_)))
for q in L2['solo']: M.append(f('B', q[1] - 20.2, q[2] - (26.6 if q[3] == 0 else 0), q[1] + 20.2, q[2] + (26.6 if q[3] == 2 else 0), 7)); M.append(f('K', q[1], q[2] + (13. if q[3] == 2 else -13.), q[0]))
SEEN = set()
for (x0, x1, z0, z1, h) in L1['rooms']: M.append(f('B', *[float(v) for v in (x0, z0, x1, z1)], next((int(p['roof']) for p in L1['places'] if x0 < p['x'] < x1 and z0 < p['z'] < z1), int(h) + 2)))
for k in ('motorway', 'railway'): q = L2['elev'][k]; M.append(f('M' if k == 'motorway' else 'T', *q['loop'], q['bend']))
M += [f('S', *q) for q in L2['elev']['stops']]
for n, (x, z) in enumerate(((2350, -400), (2350, 0), (2980, -200), (1580, -180), (1580, 560), (2350, 640), (2980, 640))): M.append(f('D', float(x), float(z), n, L2['districts'][n].replace(' ', '_')))
open(f'{O}/mapa.txt', 'w').write('\n'.join(M) + '\n'); print('map', len(M), 'shapes')
