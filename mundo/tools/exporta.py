"""mundo.npz + mundo.json -> what the game reads: mundo.bin (heights, water, lines of rivers and roads, places) and color.png (the painted colour of every land).  python3 mundo/tools/exporta.py data_dir assets_dir"""
import json, os, struct, sys, numpy as np, cv2
from scipy import ndimage as nd
D, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); Z = np.load(D + '/mundo.npz'); J = json.load(open(D + '/mundo.json')); z = Z['altura'].astype('f4'); H, W = z.shape; C = 50.; lake = Z['lago']; water = np.where(z <= 0, 0., np.where(lake, Z['agua'], -999.)).astype('f4')
near = nd.grey_dilation(water, size=(5, 5)); water = np.where(water > -900, water, near)      # the level is known a little way up the shore too
# rivers: every cell to the next one down, with width from what runs in it and a level that only falls
R = Z['rio']; ys, xs = np.nonzero(R > 0); f = Z['agua']; seg = []; lev = nd.gaussian_filter(np.where(z > 0, z, 0), 1.0)
idx = {}
for y, x in zip(ys, xs):
    best = None
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if (a or b) and 0 <= y + a < H and 0 <= x + b < W:
                s = (f[y, x] - f[y + a, x + b]) / np.hypot(a, b) if (R[y + a, x + b] > R[y, x] or lake[y + a, x + b] or z[y + a, x + b] <= 0) else -1
                if s >= 0 and (best is None or s > best[0]): best = (s, y + a, x + b)
    if best: idx[(y, x)] = best[1:]
rng = np.random.default_rng(1); jx, jy = nd.gaussian_filter(rng.standard_normal((H, W)), .9) * 34, nd.gaussian_filter(rng.standard_normal((H, W)), .9) * 34; pos = lambda y, x: ((x + .5) * C + float(np.clip(jx[y, x], -20, 20)), (y + .5) * C + float(np.clip(jy[y, x], -20, 20)))      # they wander
wide = lambda q: float(np.clip(1.6 + .030 * q ** .5, 2.5, 26))
for (y, x), (b, a) in idx.items():
    y1 = max(0., float(z[b, a])) if not lake[b, a] else float(f[b, a]); seg.append((*pos(y, x), float(z[y, x]) - .5, *pos(b, a), y1 - .5 if not lake[b, a] and z[b, a] > 0 else y1, wide(R[y, x]), 0.))
roads = []
for k, group in ((1, J['caminos']), (2, J['sendas'])):
    for P in group:
        q = nd.gaussian_filter1d(np.array(P, float), 1.6, axis=0, mode='nearest'); px, py = (q[:, 1] + .5) * C, (q[:, 0] + .5) * C; h = nd.map_coordinates(lev, [q[:, 0], q[:, 1]], order=1); h = nd.gaussian_filter1d(h, 1.2, mode='nearest')
        roads += [(px[i], py[i], h[i], px[i + 1], py[i + 1], h[i + 1], 3.2 if k == 1 else 1.7, float(k)) for i in range(len(q) - 1)]
S = np.array(seg + roads, 'f4'); places = [(0, c) for c in J['ciudades']] + [(1, c) for c in J['pueblos']] + [(2, c) for c in J['portales']] + [(3, c) for c in J['subterraneos']]
b = struct.pack('<4sIIIfII', b'NXW1', 1, W, H, C, len(S), len(places)) + np.clip((z + 500) * 16, 0, 65535).astype('<u2').tobytes() + np.where(water < -900, 0, np.clip((water + 500) * 16, 1, 65535)).astype('<u2').tobytes() + Z['tierra'].tobytes() + S.astype('<f4').tobytes()
for k, c in places: n = c.get('nombre', '').encode()[:47]; b += struct.pack('<iff48s', k, c['km'][0] * 1000, c['km'][1] * 1000, n)
open(O + '/mundo.bin', 'wb').write(b)
PAL = np.array([(134, 168, 86), (150, 172, 104), (206, 216, 222), (164, 152, 100), (228, 198, 138), (82, 138, 80), (84, 136, 92), (128, 160, 92), (112, 86, 82), (116, 138, 100), (198, 176, 96)], 'f4'); one = np.stack([nd.gaussian_filter((Z['tierra'] == i).astype('f4'), 7) for i in range(11)]); one /= one.sum(0); c = np.stack([(one * PAL[:, None, None, k]).sum(0) for k in range(3)], -1)
v = nd.gaussian_filter(rng.standard_normal((H, W)), 3.2) * 11; u = nd.gaussian_filter(rng.standard_normal((H, W)), 7) * 25; c = c * (1 + .055 * np.clip(v, -1.6, 1.6))[..., None] + np.clip(u, -1.5, 1.5)[..., None] * np.array([9, 3, -5]); s = Z['nieve'][..., None]; c = c * (1 - s) + np.array([238, 244, 250]) * s
cv2.imwrite(O + '/color.png', c.clip(0, 255).astype('u1')[..., ::-1]); print(len(seg), 'river pieces', len(roads), 'road pieces', os.path.getsize(O + '/mundo.bin') // 1024, 'KB', J['ciudades'][0])
