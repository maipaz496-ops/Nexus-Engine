"""Skin of the burnt-out cars: six, each with what is left of another colour. Unwrapped as in src/street.cpp (car): 1024 x 512, u = length (rear left), v: side 0..215, top 215..430, front and back 430..512.
python3 royale/tools/arte/autos.py"""
import os, sys, numpy as np, cv2, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/..'); import assets
K = assets.K2; W, H, S, T = 1024 * K, 512 * K, 215 * K, 430 * K; LEN, HI, WID = 4.8, 2.05, 2.0
def noise(r, w, h, s, o=4):
    a = np.zeros((h, w), 'f4'); k = 1.; s *= K
    for i in range(o + K - 1):
        if i == o: r = np.random.default_rng(int(s * 100) + o)      # finer than the small picture: the rest stays where it was
        a += k * cv2.resize(r.normal(size=(int(h / s) + 3, int(w / s) + 3)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); k *= .55; s = max(1.5 * (K if i < o - 1 else 1), s / 2.1)
    return a / a.std()
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
Z = np.linspace(-LEN / 2, LEN / 2, W)[None]; COL = [(214, 160, 44), (150, 34, 30), (46, 92, 132), (196, 194, 186), (52, 54, 58), (62, 108, 84)]
def paint(i):
    r = np.random.default_rng(140 + i); n1, n2, n3 = noise(r, W, H, 110), noise(r, W, H, 26), noise(r, W, H, 5, 2); n4 = noise(r, W, H, 60); mix = lambda a, b, k: a * (1 - k[..., None]) + np.array(b) * k[..., None]
    J = np.arange(H)[:, None]; side, top, end = J < S, (J >= S) & (J < T), J >= T; y = np.where(side, HI * (1 - J / S), np.where(top, 1., 1.3 - 1.1 * (J - T) / (H - T))).astype('f4') * np.ones((1, W), 'f4'); across = np.where(top, np.abs((J - S) / (T - S) - .5) * 2, 0).astype('f4'); z = Z * np.ones((H, 1), 'f4')
    # bare sheet after the fire: brown rust, orange where it is fresh, pale where it was hottest
    a = np.ones((H, W, 3), 'f4') * np.array([.330, .225, .165], 'f4'); a *= (1 + .16 * n1 + .15 * n2 + .13 * n3)[..., None]; a = mix(a, [.480, .285, .165], .70 * ss(.35, 1.5, n2 + .35 * n3 + .25 * n4)); a = mix(a, [.185, .135, .112], .7 * ss(.3, 1.4, -n2 + .4 * n1))
    hot = np.where(top, 1.05 - .8 * across, np.where(side, .45 * ss(.55, .95, y), .35)) + .32 * n4 + .18 * n2 + .25 * ss(.3, 1.6, z); a = mix(a, [.585, .545, .500], .80 * ss(.42, 1.25, hot)); a = mix(a, [.70, .67, .63], .55 * ss(1.35, 1.9, hot + .15 * n3))
    # what the fire did not reach keeps its paint, blistered: the back, the foot of the sides
    c = np.array(COL[i], 'f4') / 255; g = c.mean(); c = (c * .62 + g * .38) * .72; safe = ss(-1.0, -2.2, z) * 1.15 + np.where(side, .75 * ss(.70, .35, y), 0) - .30 * ss(.5, 2, z) + .30 * n1 + .34 * n2 + .20 * n3 - .72; k = ss(0, .14, safe); rim = ss(-.20, 0, safe) * (1 - k); a = mix(a, [.05, .044, .040], .85 * rim); a = a * (1 - k[..., None]) + (c * (1 + .08 * n2 + .05 * n3)[..., None]) * k[..., None]; pit = ss(1.0, 1.3, n3 + .5 * n2) * k; a = mix(a, [.33, .16, .08], pit)
    # soot: over the openings, round the engine, in the wheel arches
    near = np.full((H, W), 9., 'f4'); [np.minimum(near, np.where(side, np.abs(np.hypot(z - q, y - .32) - .42), 9), out=near) for q in (-1.32, 1.32)]
    soot = np.where(side, 1.0 * ss(.62, .95, y) * ss(1.3, 1.0, y) + .55 * ss(1.2, 1.5, y), 0) + .9 * ss(.17, 0, near) + np.where(top, .75 * np.exp(-((z - 1.0) / .22) ** 2) + .6 * ss(.7, 1, across), 0) + .28 * n1 + .30 * n4 + .15 * n2 - .28; a = mix(a, [.042, .038, .036], .82 * ss(.12, .85, soot))
    run = np.zeros((H, W), 'f4'); line = np.clip(cv2.GaussianBlur(np.repeat(r.random((1, W // K)), K, 1).astype('f4') ** 5, (0, 0), 1.6 * K) * 5, 0, 1); run[:S] = line * ss(1.0, .4, y[:S]); a = mix(a, [.40, .20, .10], .40 * run)
    seams = np.zeros((H, W), 'f4'); v = lambda q: int((1 - q / HI) * S); u = lambda q: int((q / LEN + .5) * W)
    for q in (-1.12,): cv2.line(seams, (u(q), v(.95)), (u(q), v(.36)), 1, 2 * K, cv2.LINE_AA)
    for q in (1.03, -1.72): cv2.line(seams, (u(q), S + 12 * K), (u(q), T - 12 * K), 1, 2 * K, cv2.LINE_AA)
    for q in (-.62, .62): cv2.line(seams, (u(1.03), int(S + (q / WID + .5) * (T - S))), (u(2.2), int(S + (q * .9 / WID + .5) * (T - S))), 1, 2 * K, cv2.LINE_AA)
    a = mix(a, [.02, .02, .02], .85 * np.clip(seams, 0, 1)); foot = np.where(side, ss(.42, .18, y), 0); a = mix(a, [.30, .27, .23], .5 * foot); return np.clip(a, 0, 1) * 255
P = [paint(i) for i in range(6)]; [assets.ktx(f'auto{i}', a) for i, a in enumerate(P)]
cv2.imwrite('/tmp/autos.jpg', np.vstack([np.hstack([P[0], P[1]]), np.hstack([P[2], P[3]])])[..., ::-1].astype('u1'))
