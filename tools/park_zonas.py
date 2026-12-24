# Loading zones of Nexus Park (exec by gen_park_models.py, last). The 400 x 400 m map is a grid of 16 zones of 100 m, A..P (A north-west, D north-east, P south-east).
#   park_comun.glb       always loaded: every street and pavement (lines, kerbs and planters apart, by zone), and one hidden sample of each material with its pictures (the zones borrow them)
#   zona_x.glb           buildings, furnished ground floors, street furniture: only while the player is near
#   park_arboles.glb     trees and lamps: four small models, so all of them stay loaded and the game only shows the ones of the near zones
#   zona_x_lejos.glb     the whole zone as one mesh per material (coarse buildings, picture trees): shown whenever the detailed one is not
ALLM = {**CMAT, **TM}; LET = 'ABCDEFGHIJKLMNOP'; SRC = {**city, **CN, **trees}
road = lambda n: n.split('_')[0].rstrip('0123456789')[:5] in ('Calle', 'Cruce', 'Vered', 'Sende', 'Manza', 'Lotes')
def lend(mats, used): return {k: {a: b for a, b in m.items() if a not in ('tex', 'normal', 'emisTex')} for k, m in mats.items() if k in used}
every = nodes + CNODES + URB; com = [n for n in every if road(n[0])]; CM = {}; sample = Mesh(); BIG = ('asphalt', 'pavers'); roads = []; marks = {k: [] for k in LET}
# A street piece keeps its large surfaces for ever (each one picks its own lamps); its lines, kerbs, planters and covers are a second node 'DetF_...' of zone F, and far away they are part of that zone's single mesh
for n in com:
    m = SRC[n[1]]; A, D_ = Mesh(), Mesh(); A.m = {k: q for k, q in m.m.items() if k in BIG}; D_.m = {k: q for k, q in m.m.items() if k not in BIG}
    if A.m: CM[n[1]] = A; roads.append(n)
    if D_.m:
        P = np.concatenate([np.asarray(q['p']) for q in D_.m.values()]); c = (P.min(0) + P.max(0)) / 2 + np.asarray(n[2], float); assert n[3] == 0; f = lambda v: int(min(3, max(0, v // 100))); z = LET[f(c[2]) * 4 + f(c[0])]
        CM['Det' + n[1]] = D_; d = (f'Det{z}_{n[0]}', 'Det' + n[1], *n[2:]); roads.append(d); marks[z].append(d); SRC[d[1]] = D_
for k in ALLM: sample.quad(k, [V(200, -60, 200), V(200.01, -60, 200), V(200.01, -59.99, 200), V(200, -59.99, 200)], V(0, 0, 1), V(1, 0, 0), [(0, 0)] * 4)
for q in sample.m.values(): q['i'] = q['i'][:len(q['i']) // 2]      # a single triangle: that is how the game tells a sample from a real piece of street
CM['Muestras_NOLOD'] = sample; glb(f'{O}/park_comun.glb', ALLM, CM, roads + [('Muestras', 'Muestras_NOLOD', (0, 0, 0), 0, 1)])
def bounds(name): P = np.concatenate([np.asarray(q['p']) for q in SRC[name].m.values()]); return P.min(0), P.max(0)
BB = {n[1]: bounds(n[1]) for n in every + tn + L if not road(n[0])}
def place(n):
    """centre and extent of a node on the map"""
    lo, hi = BB[n[1]]; c, s = math.cos(n[3]), math.sin(n[3]); P = [(n[2][0] + (x * c + z * s) * n[4], n[2][2] + (-x * s + z * c) * n[4]) for x in (lo[0], hi[0]) for z in (lo[2], hi[2])]; X = [p[0] for p in P]; Z = [p[1] for p in P]; return min(X), max(X), min(Z), max(Z), hi[1] - lo[1]
def cell(n): a, b, c, e, _ = place(n); f = lambda v: int(min(3, max(0, v // 100))); return LET[f((c + e) / 2) * 4 + f((a + b) / 2)]
cells = {k: ([], []) for k in LET}
for n in every:
    if not road(n[0]): cells[cell(n)][0].append(n)
for n in tn + L: f = lambda v: int(min(3, max(0, v // 100))); cells[LET[f(n[2][2]) * 4 + f(n[2][0])]][1].append(n)
def merge(into, me, n):
    """adds a transformed copy of a mesh, without the coin-sized stand-ins of pad()"""
    c, s = math.cos(n[3]), math.sin(n[3]); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for k, q in me.m.items():
        P = np.asarray(q['p'], float); I = np.asarray(q['i']).reshape(-1, 3); area = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1); I = I[area > .003]
        if not len(I): continue
        used_, inv = np.unique(I.reshape(-1), return_inverse=True); d = into.part(k); b = len(d['p']); N_ = np.asarray(q['n'], float) @ R.T; T4 = np.asarray(q['t'], float); T4 = np.concatenate([T4[:, :3] @ R.T, T4[:, 3:]], 1); W_ = P @ R.T * n[4] + np.asarray(n[2], float)
        for v in used_: d['p'].append(W_[v]); d['n'].append(N_[v]); d['t'].append(tuple(T4[v])); d['u'].append(q['u'][v])
        d['i'] += (inv + b).tolist()
ZONES = []; FAR1 = {}
for z in LET:
    build, green = cells[z]
    if not build and not green: print('empty zone', z, len(marks[z])); continue
    R4 = [place(n) for n in build + green]; rect = [min(r[0] for r in R4), max(r[1] for r in R4), min(r[2] for r in R4), max(r[3] for r in R4)]; far = Mesh(); near = ['', 0]
    for n in build + green:
        k = next((n[1] + e for e in ('_LOD2', '_LOD1') if n[1] + e in SRC), None)
        if k and 'Interior' not in n[1]: merge(far, SRC[k], n)
    for n in marks[z]: merge(far, SRC[n[1]], n)
    def lods(ns): return {m: SRC[m] for n in ns for m in (n[1], n[1] + '_LOD1', n[1] + '_LOD2') if m in SRC}
    if build:
        M_ = lods(build); big = max([.5 * float(np.linalg.norm(BB[n[1]][1] - BB[n[1]][0])) for n in build if n[1] + '_LOD1' in SRC] or [0.]); glb(f'{O}/zona_{z.lower()}.glb', lend(ALLM, used(M_)), M_, build); near = [f'zona_{z.lower()}.glb', round(max(.55, big * 1.73 / 58), 3)]
    FAR1[z] = far; fn = f'Lejos{z}_NOLOD'; glb(f'{O}/zona_{z.lower()}_lejos.glb', lend(ALLM, set(far.m)), {fn: far}, [(f'Lejos{z}', fn, (0, 0, 0), 0, 1)]); ZONES.append(dict(id=z, rect=[round(float(v), 1) for v in rect], file=near[0], lod=near[1], far=f'zona_{z.lower()}_lejos.glb'))
glb(f'{O}/park_arboles.glb', lend(ALLM, used(trees)), trees, tn + L); print('zones', [(q['id'], q['file'], q['lod']) for q in ZONES])
