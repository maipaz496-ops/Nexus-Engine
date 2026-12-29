"""The ground seen from close by: a lawn blade by blade and earth with its stones, drawn here, repeating.
Colour is made even (mean .25 in linear light for red, green and blue: the shader multiplies the colour of the map by four times this), alpha = height.   python3 royale/tools/arte/suelos.py"""
import math, os, sys, numpy as np, cv2, cairocffi as ca
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/..'); import assets; sys.path.insert(0, assets.R + '/pc/tools'); import telas
r = np.random.default_rng(5); N = 2048; Z = 1; K = 2      # drawn at 2048 for phones with memory (…_2k), halved for the others
def f(*a, **k): q = telas.fbm(*a, **k).astype('f4'); m = 8; z = N // telas.N; q = np.pad(q, m, mode='wrap'); return cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)[m * z:-m * z, m * z:-m * z]
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
def canvas(back):
    s = ca.ImageSurface(ca.FORMAT_RGB24, N * Z, N * Z); c = ca.Context(s); c.scale(Z, Z); c.set_source_rgb(*back); c.paint(); return s, c
def grab(s): return cv2.resize(np.frombuffer(s.get_data(), 'u1').reshape(N * Z, N * Z, 4)[..., 2::-1], (N, N), interpolation=cv2.INTER_AREA).astype('f4') / 255
def wrap(x, y, m): return [(x + i * N, y + j * N) for i in (-1, 0, 1) for j in (-1, 0, 1) if -m < x + i * N < N + m and -m < y + j * N < N + m]
def both(n, L, h=None):
    for name, q in (((n, 1),) if assets.HD else ((n + '_2k', 1), (n, 2))): l = cv2.resize(L.astype('f4'), (N // q, N // q), interpolation=cv2.INTER_AREA); assets.ktx(name, np.clip(srgb(l), 0, 1) * 255, True, None if h is None else cv2.resize(h, (N // q, N // q), interpolation=cv2.INTER_AREA) * 255)
def save(n, rgb, h, soft):
    L = lin(np.clip(rgb, 0, 1)); big = np.stack([cv2.GaussianBlur(np.tile(L[..., k], (3, 3)), (0, 0), 120 * K)[N:2 * N, N:2 * N] for k in range(3)], -1); L = L / big * .25; L = .25 + (L - .25) * soft
    both(n, np.clip(L, 0, 1), np.clip(h, 0, 1).astype('f4'))
want = lambda n: len(sys.argv) < 2 or n in sys.argv[1:]
# lawn: four layers of blades, each brighter and higher than the one under it
if want('pasto'):
    s, c = canvas((.10, .13, .05)); sh, ch = canvas((0, 0, 0)); lean = f(501, 1, 6, 1.2)
    for layer, (count, l, w, g) in enumerate(((5200, 58, 5.2, .48), (5200, 62, 5., .68), (4600, 60, 4.6, .88), (3000, 54, 4.2, 1.08))):
        for _ in range(count):
            x, y = r.random(2) * N; a = lean[int(y), int(x)] * 1.6 + r.normal(0, .85) + (math.pi if r.random() < .3 else 0); L = l * K * r.uniform(.55, 1.15); W = w * K * r.uniform(.7, 1.2); b = r.normal(0, .45); q = r.random(); k = g * r.uniform(.82, 1.18)
            col = (.64, .55, .30) if q < .05 else (.52, .55, .22) if q < .17 else (.34, .52, .17) if q < .60 else (.27, .45, .15); dx, dy = math.cos(a), math.sin(a); ex, ey = math.cos(a + b), math.sin(a + b)
            for X, Y in wrap(x, y, 160):
                mx, my = X + dx * L * .5, Y + dy * L * .5; tx, ty = mx + ex * L * .5, my + ey * L * .5
                for t, m in ((-1, .80), (1, 1.16)): c.set_source_rgb(*[min(1, v * k * m) for v in col]); c.move_to(X, Y); c.line_to(X - dy * W * .5 * t, Y + dx * W * .5 * t); c.curve_to(mx - dy * W * .5 * t, my + dx * W * .5 * t, mx - ey * W * .4 * t, my + ex * W * .4 * t, tx, ty); c.curve_to(mx, my, mx, my, X, Y); c.fill()
                ch.set_source_rgb(*[(.25 + .22 * layer)] * 3); ch.set_line_width(W); ch.move_to(X, Y); ch.line_to(mx, my); ch.line_to(tx, ty); ch.stroke()
    for _ in range(46):      # clover and a few dry leaves
        x, y = r.random(2) * N; a = r.uniform(0, 6.28); k = r.uniform(.8, 1.15); R = r.uniform(7, 12) * K
        for X, Y in wrap(x, y, 80):
            for i in range(3): p = a + i * 2.094; cx, cy = X + math.cos(p) * R * .8, Y + math.sin(p) * R * .8; c.set_source_rgb(.10, .16, .06); c.arc(cx + 2, cy + 3, R * .8, 0, 6.3); c.fill(); c.set_source_rgb(.30 * k, .53 * k, .24 * k); c.arc(cx, cy, R * .78, 0, 6.3); c.fill(); c.set_source_rgb(.42 * k, .62 * k, .34 * k); c.arc(cx, cy, R * .40, 0, 6.3); c.fill()
    save('suelo_pasto', grab(s), cv2.GaussianBlur(grab(sh)[..., 0], (0, 0), K), .95)
# earth: packed, with clods, grit, stones that stand out of it, twigs
if want('tierra'):
    n1, n2, n3 = f(502, 2, 40, 1.4), f(503, 12, 260, 1.), f(504, 80, 512, .5); crack = np.clip(np.abs(f(505, 3, 70, 1.4) + .06 * n2) / .05, 0, 1); h = .45 + .10 * n1 + .055 * n2 + .02 * n3 - .16 * (1 - crack) * (f(506, 1, 6, 1.2) > .1); stone = np.zeros((N, N), 'f4'); tint = np.ones((N, N, 3), 'f4')
    yy, xx = np.mgrid[-80:81, -80:81].astype('f4')
    for i in range(1500):
        R = (3 + 26 * r.random() ** 11 + (4 * r.random())) * K; x, y = r.integers(0, N, 2); a = r.uniform(0, 3.14); e = r.uniform(.62, .95); u, v = xx * math.cos(a) + yy * math.sin(a), (yy * math.cos(a) - xx * math.sin(a)) / e; p = np.arctan2(v, u); d = np.hypot(u, v) / (R * (1 + .10 * np.sin(p * 3 + a * 5) + .07 * np.sin(p * 5 + a * 9))); m = np.clip((1 - d) * R * .7, 0, 1); dome = np.clip(1 - d ** 2.6, 0, 1) ** .5 * R * .022 / K
        ix, iy = (x + np.arange(-80, 81)) % N, (y + np.arange(-80, 81)) % N; g = np.ix_(iy, ix); h[g] = np.maximum(h[g], (.44 + dome) * (m > 0)); stone[g] = np.maximum(stone[g], m); k = r.uniform(.80, 1.35); col = np.array([.98, .97, .97]) * k * .84 if r.random() < .6 else np.array([1.06, .96, .86]) * k * .84; tint[g] = tint[g] * (1 - m[..., None]) + col * m[..., None]
    hs = cv2.GaussianBlur(h.astype('f4'), (0, 0), 1.2); gx, gy = (np.roll(hs, 1, 1) - np.roll(hs, -1, 1)), (np.roll(hs, 1, 0) - np.roll(hs, -1, 0)); light = np.clip(1 - (gx * .55 + gy * .85) * 5.5 * K * .85, .35, 1.7); low = np.clip((hs - cv2.GaussianBlur(np.tile(hs, (3, 3)), (0, 0), 9 * K)[N:2 * N, N:2 * N]) * 3.2, -.38, .25)
    rgb = np.array([.46, .37, .27]) * (light * (1 + low) * (1 + .05 * n3))[..., None] * tint * (1 - stone[..., None]) + np.array([.46, .41, .345]) * (light * (1 + .5 * low) * (1 + .06 * n2))[..., None] * tint * stone[..., None]; img = (np.clip(rgb, 0, 1) * 255).astype('u1').copy()
    for _ in range(120):
        x, y = r.integers(0, N, 2); a = r.uniform(0, 6.28); L = r.uniform(14, 46) * K; k = r.uniform(.7, 1.2)
        for X, Y in wrap(x, y, 120): p = (int(X), int(Y)); q = (int(X + math.cos(a) * L), int(Y + math.sin(a) * L)); cv2.line(img, (p[0] + 1, p[1] + 2), (q[0] + 1, q[1] + 2), (44, 34, 25), 4, cv2.LINE_AA); cv2.line(img, p, q, (int(150 * k), int(118 * k), int(78 * k)), 4, cv2.LINE_AA)
    save('suelo_tierra', img.astype('f4') / 255, np.clip((h - .2) / .9, 0, 1), .92)
# street: r tar with its grit, g concrete, b sand, a broken rock; mean .25 in linear light like the others
if want('calle'):
    grit = np.zeros((N, N), 'f4'); im = np.full((N, N), 92, 'u1')
    for i in range(26000):
        R = r.uniform(1.2, 4.4) * K; x, y = r.random(2) * N; g = int(np.clip(r.normal(118, 34), 40, 235))
        for X, Y in wrap(x, y, 12): cv2.ellipse(im, ((float(X), float(Y)), (R * 2, R * 2 * r.uniform(.6, 1)), float(r.uniform(0, 180))), g, -1, cv2.LINE_AA)
    im = im.astype('f4') / 255; ig = cv2.GaussianBlur(im, (0, 0), 1.4); rl = 1 + ((np.roll(ig, 1, 1) - np.roll(ig, -1, 1)) + (np.roll(ig, 1, 0) - np.roll(ig, -1, 0))) * -.9 * K * .85; m1, m2, m3 = f(510, 2, 30, 1.4), f(511, 10, 200, 1.), f(512, 90, 512, .4); cr = np.clip(np.abs(f(513, 2, 80, 1.5) + .04 * m2) / .022, 0, 1); tar = im * rl * (1 + .07 * m1) * (.45 + .55 * cr)
    por = np.clip((f(514, 60, 400, .8) - 2.0) / .5, 0, 1); hair = np.clip(np.abs(f(515, 2, 60, 1.5) + .03 * m2) / .012, 0, 1); hair = 1 - (1 - hair) * np.clip(f(516, 1, 5, 1.2), 0, 1); con = .5 * (1 + .045 * m1 + .05 * m2 + .045 * m3) * (1 - .35 * por) * (.62 + .38 * hair); sand = .5 * (1 + .05 * m2 + .07 * m3 + .05 * np.sin((np.mgrid[0:N, 0:N][0] / N * 14 + .35 * m1) * 2 * math.pi))
    rock = cv2.imread('/tmp/arte_roca_2k.png').astype('f4')[..., ::-1] / 255 if os.path.exists('/tmp/arte_roca_2k.png') else np.full((N, N, 3), .5, 'f4'); rock = lin(rock) @ np.array([.3, .55, .15], 'f4'); rock = np.sqrt(np.clip(rock / rock.mean() * .25, 0, 1))      # alpha: the broken rock of paredes.py (run that first), as a square root
    both('suelo_calle', np.stack([np.clip(lin(np.clip(v, 0, 1)) / lin(np.clip(v, 0, 1)).mean() * .25, 0, 1) for v in (tar, con, sand)], -1), rock)
