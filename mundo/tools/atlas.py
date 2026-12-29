"""The world of the new game, 43 x 63 km, out of its plan: the coast, eleven lands with a shape of their own, rivers that cut their valleys, cities, roads, portals, the lands underneath.
python3 mundo/tools/atlas.py out_dir   ->  mundo.npz (height, land, water: one value every 50 m), mundo.json (places), mapa.png
Everything follows from the numbers in this file and one seed: the same world every time, on every phone."""
import json, math, os, sys, heapq, numpy as np, cv2
from numba import njit
from scipy import ndimage as nd
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); KX, KY, C = 43, 63, 50.; W, H = int(KX * 1000 / C), int(KY * 1000 / C); rng = np.random.default_rng(2027)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); yy, xx = np.mgrid[0:H, 0:W].astype('f4'); X, Y = (xx + .5) * C / 1000, (yy + .5) * C / 1000      # km from the north-west corner
def noise(km, seed, octaves=5, gain=.5, ridge=False):      # -1..1; ridge: crests
    o, a, t = np.zeros((H, W), 'f4'), 1., 0.
    for k in range(octaves):
        n = max(3, int(KX / (km / 2 ** k)) + 3); m = max(3, int(KY / (km / 2 ** k)) + 3); g = np.random.default_rng(seed * 31 + k).standard_normal((m, n)).astype('f4'); s = km / 2 ** k
        v = cv2.remap(g, X / s + 1, Y / s + 1, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT) * .75; v = np.clip(v, -1.4, 1.4); v = 1 - 2 * np.abs(v) if ridge else v; o += a * v; t += a; a *= gain
    return o / t
# ---------------------------------------------------------------- the lands: name, culture, middle (km), size, ground (m), hills, crests, colour of the map
T = [('Prados de Alba', 'aldeas, molinos y trigales; aquí empieza todo', 20, 38, 1.05, 60, 55, 20, (146, 178, 92)),
     ('Sakurami', 'cultura japonesa: cerezos, templos y arrozales', 35.5, 29, 1.0, 90, 120, 330, (224, 160, 176)),
     ('Skaldheim', 'cultura nórdica: fiordos, nieve y auroras', 10, 9, 1.05, 260, 160, 1050, (222, 230, 238)),
     ('Kuntur', 'cultura andina: cumbres, terrazas y ciudades de piedra', 8.5, 27, .98, 620, 220, 1500, (176, 150, 112)),
     ('Qamar', 'cultura árabe: dunas, oasis y palacios', 10, 51.5, 1.08, 120, 95, 90, (232, 200, 128)),
     ('Yaxkin', 'cultura maya: selva, pirámides y cenotes', 33.5, 52, 1.05, 70, 130, 170, (62, 128, 74)),
     ('Nemora', 'cultura celta: árboles gigantes y piedras antiguas', 22, 23.5, .95, 150, 130, 140, (74, 126, 88)),
     ('Corven', 'reino medieval: castillos, catedrales y la capital', 24.5, 10.5, 1.0, 170, 120, 260, (128, 154, 120)),
     ('Tierras de Brasa', 'volcanes, ceniza y ríos de lava', 36, 10, .9, 330, 190, 1150, (112, 78, 74)),
     ('Marismas de Bruma', 'pantanos, faroles y casas sobre pilotes', 27.5, 42.5, .72, 8, 16, 0, (112, 132, 106)),
     ('Zuberi', 'cultura africana: sabana, baobabs y grandes manadas', 21.5, 57, .95, 110, 60, 60, (202, 176, 92))]
wx, wy = X + 2.3 * noise(9, 5) + .5 * noise(2.2, 6), Y + 2.3 * noise(9, 7) + .5 * noise(2.2, 8); d = np.stack([np.hypot(wx - t[2], wy - t[3]) / t[4] for t in T]); land = d.argmin(0).astype('u1'); w = np.exp(-(d - d.min(0)) / .95); w /= w.sum(0)
mix = lambda k: sum(w[i] * t[k] for i, t in enumerate(T))
# ---------------------------------------------------------------- coast: one continent, bays, fjords in the north, islands in the east and the west
e = np.minimum(np.minimum(X, KX - X), np.minimum(Y, KY - Y)); corner = np.hypot(np.maximum(np.abs(X - KX / 2) - KX / 2 + 9, 0), np.maximum(np.abs(Y - KY / 2) - KY / 2 + 9, 0)); coast = np.minimum(e, 9 - corner) - 3.6 + 5.2 * noise(13, 11, 4) + 1.5 * noise(4., 12) + .35 * noise(1., 13)
bay = lambda x, y, r, s=1.: s * np.maximum(0, 1 - np.hypot(X - x, (Y - y)) / r) * r; coast -= bay(43, 41, 9.5, 1.25) + bay(0, 40, 8.5, 1.2) + bay(43, 19.5, 5.5, 1.2) + bay(17.5, 0, 5, 1.05) + bay(31, 63, 6, 1.05) + bay(3, 17.5, 4.5, 1.)
fj = noise(3.0, 15, 3, .5, True); coast -= 2.2 * w[2] * ss(.35, .75, fj) * ss(7.5, 2.5, e); isl = np.full((H, W), -9., 'f4')
for x, y, r in ((40, 39.5, 1.5), (38.2, 42.2, 1.15), (41, 44.3, 1.0), (40.2, 35.6, .8), (36.6, 39.4, .6), (3.2, 38.4, 1.5), (4.6, 42, 1.15), (2.2, 42.4, .7), (6, 38.8, .55), (41.2, 20.4, .95), (17.4, 1.8, .8), (31.4, 60.6, 1.2)): isl = np.maximum(isl, r - np.hypot(X - x, Y - y) + .45 * noise(1.4, 16) + .2 * noise(.6, 17))
coast = np.minimum(np.maximum(coast, isl), (e - 1.0) * 1.6 + .5 * noise(1.6, 14)); sl, sn = nd.label(coast <= 0); outer = np.unique(np.r_[sl[0], sl[-1], sl[:, 0], sl[:, -1]]); coast = np.where((sl > 0) & ~np.isin(sl, outer), .6, coast)      # nothing touches the edge of the world; no sea without a way out
# ---------------------------------------------------------------- height
up = mix(5) + mix(6) * noise(5.5, 21, 7, .5) + mix(7) * (ss(-.10, .85, noise(8.5, 22, 7, .52, True)) ** 1.5); up = np.maximum(up, 9)
dune = w[4] * ss(.45, .8, w[4]) * 20 * np.abs(np.sin((X * 1.0 + Y * .55 + 2.2 * noise(4, 24)) * 5.2)) * ss(-.3, .5, noise(5, 25)); terr = w[3]
cone = sum(h * np.maximum(0, 1 - np.hypot(X - x, Y - y) / r) ** 1.7 for x, y, r, h in ((36.8, 9.2, 4.6, 1500), (33.8, 13.2, 2.6, 700), (38.9, 13.6, 2.2, 620), (36.6, 26.2, 4.2, 1700))); cone -= sum(h * np.maximum(0, 1 - np.hypot(X - x, Y - y) / r) for x, y, r, h in ((36.8, 9.2, .62, 460), (33.8, 13.2, .42, 240), (38.9, 13.6, .36, 200), (36.6, 26.2, .4, 200)))      # volcanoes and their craters; the great mountain of Sakurami
z = np.where(coast > 0, up * ss(0, 2.6, coast) ** .8 + cone * ss(0, .8, coast) + 2 + 10 * coast.clip(0, .5), -np.minimum(6 + 60 * (-coast) ** 1.2, 420)); basin = lambda x, y, r, h: h * np.maximum(0, 1 - (np.hypot(X - x, Y - y) / r) ** 2)
LAKES = ((23.0, 30.4, 1.9, 60), (14.6, 19.4, 1.3, 90), (28.8, 16.8, 2.0, 80), (14.6, 47.6, .8, 30), (25.4, 53.2, 1.5, 40), (31.0, 24.2, 1.3, 50), (18.0, 13.4, 1.2, 50), (31.0, 56.0, 1.3, 50), (11.2, 33.2, .9, 60))
hollow = sum(basin(x + .0, y, r * 1.0, 1.) for x, y, r, _ in LAKES) + .55 * noise(1.6, 26) + .25 * noise(.6, 28); hollow = np.where(hollow > .28, 1, 0) * (coast > .5); deep = sum(basin(x, y, r, dp) for x, y, r, dp in LAKES)
wet = (w[9] > .42) & (noise(1.5, 27, 4) > .10) & (coast > .5)      # the lakes there are, and the pools of the marsh; every other hollow is filled with soil
@njit(cache=True)
def flood(z, sea):      # water finds its way: every hollow filled to its lowest lip; the order in which the cells were reached
    H, W = z.shape; f = z.copy(); seen = np.zeros((H, W), np.uint8); to = np.full((H, W), -1, np.int64); order = np.empty(H * W, np.int64); n = 0; q = [(0.0, 0)]; q.pop()
    for i in range(H):
        for j in range(W):
            if z[i, j] <= sea or i == 0 or j == 0 or i == H - 1 or j == W - 1: heapq.heappush(q, (float(f[i, j]), i * W + j)); seen[i, j] = 1
    while q:
        v, k = heapq.heappop(q); order[n] = k; n += 1; i, j = k // W, k % W
        for a in range(-1, 2):
            for b in range(-1, 2):
                if a == 0 and b == 0: continue
                p, r = i + a, j + b
                if p < 0 or r < 0 or p >= H or r >= W or seen[p, r]: continue
                seen[p, r] = 1; to[p, r] = k; m = f[i, j] + (.0015 if a == 0 or b == 0 else .0021)
                if f[p, r] < m: f[p, r] = m
                heapq.heappush(q, (float(f[p, r]), p * W + r))
    return f, to, order
@njit(cache=True)
def gather(to, order, rain):
    a = rain.copy().ravel(); t = to.ravel()
    for n in range(len(order) - 1, -1, -1):
        k = order[n]
        if t[k] >= 0: a[t[k]] += a[k]
    return a.reshape(to.shape)
@njit(cache=True)
def carve(z, f, to, order, acc, k, cell):      # downstream first: a cell never falls under the one it runs into
    H, W = z.shape; Z = z.ravel(); F = f.ravel(); T = to.ravel(); A = acc.ravel()
    for n in range(len(order)):
        c = order[n]; t = T[c]
        if t < 0 or Z[c] <= 0: continue
        q = k * math.sqrt(A[c]) / cell * 50; b = max(Z[t], 0.4)
        if Z[c] > b: Z[c] = (Z[c] + q * b) / (1 + q)
    return Z.reshape(H, W)
rain = (1 - .75 * w[4] - .3 * w[10] + .5 * w[5] + .4 * w[2]).astype('f8'); z = z.astype('f8')
for it in range(26):
    f, to, order = flood(z, 0.); z = np.where(z > 0, f, z); acc = gather(to, order, rain); z = carve(z, f, to, order, acc, .0052 if it < 20 else .003, C); s = np.where(z > 0, z, 0); z = np.where(z > 0, z + .10 * (nd.gaussian_filter(s, 1.0) - s), z)
    if it % 6 == 0: print('erosion', it, 'top', round(z.max()), flush=True)
z = np.where(z > 0, z + dune * ss(.5, 1.5, coast) + 5 * noise(.7, 31, 3) * ss(.2, 1, coast), z); terrace = np.round(z / 26) * 26; tk = terr * ss(.5, .85, terr) * .55 * (z > 500) * (z < 1500); z = z * (1 - tk) + terrace * tk
f, to, order = flood(z, 0.); z = np.where(z > 0, f, z)
lb, k_ = nd.label((hollow > 0) & (z > 0)); lv = nd.minimum(z, lb, np.arange(k_ + 1)); lv[0] = 0; bed = lv[lb]; z = np.where(lb > 0, np.maximum(np.minimum(z, bed) - 1 - deep * .8, 1.), z); z = np.where(wet & (z > 0), np.maximum(z - 3.2, .6), z)
f, to, order = flood(z, 0.); acc = gather(to, order, rain); lake = nd.binary_opening((f - z > .8) & (z > 0) & ((lb > 0) | wet | nd.binary_dilation(lb > 0, iterations=3)), iterations=1); sea = z <= 0; lab, nl = nd.label(lake); big = np.bincount(lab.ravel(), minlength=nl + 1); lake = lake & (big[lab] > 60); river = (acc > 3200) & (z > 0) & ~lake
snow = ss(950, 1350, z + 160 * noise(2, 41) + 900 * w[2] ** 2) * (1 - ss(.25, .6, w[8]))
# ---------------------------------------------------------------- where things are
slope = np.hypot(*np.gradient(np.where(z > 0, z, 0), C)); ok = (z > 3) & ~lake & (acc < 1500); flat = nd.uniform_filter(slope, 9); near_water = nd.distance_transform_edt(~(river | lake | sea)) * C / 1000
def settle(x, y, reach, water=1.):      # the best place for people near a wish
    m = np.hypot(X - x, Y - y); s = np.where(ok & (m < reach), flat * 9 + m / reach * 1.0 + water * np.abs(near_water - .35), 1e9); k = int(s.argmin()); return [float(X.flat[k]), float(Y.flat[k])]
CITY = [('Alborada', 20.5, 40.5, 0), ('Hanazono', 34.5, 31.5, 1), ('Hravik', 13, 6.5, 2), ('Qosqa', 9.5, 29.5, 3), ('Al-Qamar', 12, 53.5, 4), ('Balamku', 34, 50.5, 5), ('Dun Nemor', 21.5, 25.5, 6), ('Corven', 24.5, 9.5, 7), ('Forja Negra', 34, 16.2, 8), ('Farolmar', 28.3, 42.8, 9), ('Kibanda', 21.5, 56.5, 10)]
cities = [dict(nombre=n, tierra=t, km=settle(x, y, 2.6)) for n, x, y, t in CITY]; villages = []; pts = [c['km'] for c in cities]
for t in range(len(T)):
    n = 0; cand = np.argwhere((land == t) & ok & (flat < (.16 if t not in (2, 3, 8) else .30)) & (near_water < 1.2)); rng.shuffle(cand)
    for i, j in cand:
        p = [float(X[i, j]), float(Y[i, j])]
        if min(math.dist(p, q) for q in pts) > 3.3: pts.append(p); villages.append(dict(tierra=t, km=p)); n += 1
        if n == 5: break
portals = [dict(km=c['km'], tipo='ciudad') for c in cities]; P = [p['km'] for p in portals]; cand = np.argwhere((z > 3) & ~lake & (flat < .55)); rng.shuffle(cand)
for i, j in cand:
    p = [float(X[i, j]), float(Y[i, j])]
    if min(math.dist(p, q) for q in P) > 3.6: P.append(p); portals.append(dict(km=p, tipo='campo'))
UNDER = [('Las Raíces', 'ciudad celta entre raíces gigantes', 24.3, 21.5, 6), ('Minas de Escarcha', 'túneles de hielo y runas', 8, 12.5, 2), ('Corazón de Brasa', 'ríos de lava y forjas perdidas', 37.6, 12, 8), ('Templo Hundido', 'cenotes unidos bajo la selva', 31.2, 53.8, 5), ('Palacio bajo la Arena', 'la ciudad que tapó el desierto', 9, 55, 4), ('Las Bóvedas del Cóndor', 'tumbas de piedra y puentes', 7.5, 24, 3), ('El Jardín Invertido', 'cavernas de cristal y cerezos', 37, 33.5, 1), ('Catacumbas de Corven', 'bajo la catedral del reino', 26.5, 12.5, 7)]
under = [dict(nombre=n, que=q, km=settle(x, y, 1.8, .1), tierra=t) for n, q, x, y, t in UNDER]
from skimage.graph import MCP_Geometric
cost = 1 + 60 * np.minimum(slope, 1.2) ** 1.6 + 12 * river + 1e4 * lake + 1e4 * sea; roads = np.zeros((H, W), bool); ij = lambda p: (min(H - 1, int(p[1] * 1000 / C)), min(W - 1, int(p[0] * 1000 / C)))
def road(a, b):
    m = MCP_Geometric(np.where(roads, .35, cost)); m.find_costs([ij(a)], [ij(b)])
    path = np.array(m.traceback(ij(b))); roads[path[:, 0], path[:, 1]] = True; return path[::3].tolist() + [path[-1].tolist()]
paths = []; done = [cities[0]]; rest = cities[1:]
while rest: a, b = min(((a, b) for a in done for b in rest), key=lambda q: math.dist(q[0]['km'], q[1]['km'])); paths.append(road(a['km'], b['km'])); done.append(b); rest.remove(b)
for a, b in ((0, 4), (1, 7), (2, 3), (5, 1), (8, 7)): paths.append(road(cities[a]['km'], cities[b]['km']))
minor = []
main, _ = nd.label(~sea); home = main[ij(cities[0]['km'])]
for v in villages:
    if main[ij(v['km'])] != home: v['isla'] = True; continue      # by boat
    q = min(cities + [u for u in villages if u is not v and u.get('ok')], key=lambda u: math.dist(u['km'], v['km'])); m = MCP_Geometric(np.where(roads, .35, cost)); m.find_costs([ij(v['km'])], [ij(q['km'])]); t = np.array(m.traceback(ij(q['km']))); minor.append(t[::3].tolist() + [t[-1].tolist()]); v['ok'] = True
[v.pop('ok', 0) for v in villages]; dry = float((~sea).mean() * KX * KY); names = [t[0] for t in T]; area = {t[0]: round(float(((land == i) & ~sea).sum() * C * C / 1e6)) for i, t in enumerate(T)}; print('land', round(dry), 'km2 of', KX * KY, area); print(len(cities), 'cities', len(villages), 'villages', len(portals), 'portals', 'lakes', int((np.bincount(lab[lake]) > 0).sum()), 'top', round(z.max()))
np.savez_compressed(OUT + '/mundo.npz', altura=z.astype('f4'), agua=f.astype('f4'), tierra=land, rio=acc.astype('f4') * (river > 0), lago=lake, camino=roads, nieve=snow.astype('f4')); json.dump(dict(km=[KX, KY], celda=C, tierras=[dict(nombre=t[0], que=t[1], km2=area[t[0]]) for t in T], ciudades=cities, pueblos=villages, portales=portals, subterraneos=under, caminos=paths, sendas=minor, tierra_firme_km2=round(dry)), open(OUT + '/mundo.json', 'w'), ensure_ascii=False)
