# What is underfoot, for the footsteps (exec by gen_park_models.py, last): suelo.bin, one byte per half metre, painted from the very triangles the game draws.
#   first city 800 x 800, then one 200 x 200 square per corner of the second city (tools/park_ciudad2.py)
FLOORS = ['cesped', 'asfalto', 'vereda', 'tierra', 'grava', 'madera', 'piso', 'metal', 'arena']                       # same order as nx::editor::ParkAudio::Ground
UNDER = dict(cesped=0, asphalt=1, paint=1, yellow=1, pavers=2, losa=2, kerb=2, band=2, tactile=2, concrete=2, white=2, brick=2, soil=3, gravel=4, wood=5, int_wood=5, int_stone=6, lobby=6, manhole=7, metal=7, rail=7, fin=7)
def underfoot(img, me, n, x0, z0, top):
    c, s = math.cos(n[3]), math.sin(n[3]); out = []
    for k, q in me.m.items():
        if k not in UNDER or not q['i']: continue
        P = np.asarray(q['p'], float); P = np.stack([(P[:, 0] * c + P[:, 2] * s) * n[4] + n[2][0], P[:, 1] * n[4] + n[2][1], (-P[:, 0] * s + P[:, 2] * c) * n[4] + n[2][2]], 1); N = np.asarray(q['n'], float); I = np.asarray(q['i']).reshape(-1, 3)
        ok = (N[I[:, 0], 1] > .7) & (P[I, 1].max(1) < top) & (P[I, 1].min(1) > -.12); out += [(float(P[t, 1].mean()), UNDER[k], P[t][:, [0, 2]]) for t in I[ok]]
    return out
def paint_floor(img, tris_, x0, z0):
    for y, code, T_ in sorted(tris_, key=lambda t: t[0]): cv2.fillConvexPoly(img, np.round((T_ - (x0, z0)) * 2 * 256 - 128).astype(np.int32), int(code), shift=8)
SA = np.zeros((800, 800), np.uint8); acc_ = []
for n in every: acc_ += underfoot(SA, SRC[n[1]], n, 0, 0, .34)
paint_floor(SA, acc_, 0, 0); SB = []
for m in made:
    im = np.zeros((200, 200), np.uint8); acc_ = []
    for q in m['near']: acc_ += underfoot(im, q, (None, None, (0, 0, 0), 0., 1.), 0, 0, .3)
    paint_floor(im, acc_, -50, -50); SB.append(im)
open(f'{O}/suelo.bin', 'wb').write(b'SUE1' + struct.pack('<III', 800, len(SB), 200) + SA.tobytes() + b''.join(b.tobytes() for b in SB))
print('suelo', {FLOORS[k]: f'{(SA == k).mean():.3f}' for k in range(9)}, {FLOORS[k]: f'{(np.array(SB) == k).mean():.3f}' for k in range(9)})
