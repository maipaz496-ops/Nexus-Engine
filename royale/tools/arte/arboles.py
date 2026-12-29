"""Crowns, needles, barks, rock and old plaster of the island, all drawn here.  python3 royale/tools/arte/arboles.py"""
import math, os, sys, numpy as np, cv2, cairocffi as ca
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/..'); import assets; sys.path.insert(0, assets.R + '/pc/tools'); import telas
r = np.random.default_rng(77); K = assets.K2; N = 1024 * K; GROUND = assets.HD + '/suelo.c.png' if assets.HD else assets.O + '/textures/suelo.png'
def paint(n, w, h, draw, z=2):
    w *= K; h *= K; s = ca.ImageSurface(ca.FORMAT_ARGB32, w * z, h * z); c = ca.Context(s); c.scale(z * K, z * K); c.set_line_cap(1); draw(c); a = np.frombuffer(s.get_data(), 'u1').reshape(h * z, w * z, 4).astype('f4'); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); al = a[..., 3:] / 255; t = np.where(al > .02, a[..., :3] / np.maximum(al, .02), 0) * (al > .3); wt = (al[..., 0] > .3).astype('f4')
    for _ in range(9): B, W = cv2.GaussianBlur(t, (0, 0), 4 * K), cv2.GaussianBlur(wt, (0, 0), 4 * K); hole = wt < .5; t[hole] = (B / np.maximum(W, 1e-4)[..., None])[hole] * (W[hole] > 1e-4)[..., None]; wt = np.maximum(wt, (W > 1e-4).astype('f4'))
    t[wt < .5] = t[wt > .5].mean(0); assets.ktx(n, np.clip(t, 0, 255)[..., ::-1], True, a[..., 3])
def leaf(c, x, y, a, l, w, col):      # a leaf in two halves, one brighter, folded along its rib
    dx, dy = math.cos(a), math.sin(a); X, Y = x + dx * l, y + dy * l
    for s, k in ((-1, .86), (1, 1.14)): c.set_source_rgb(*[min(1, q * k) for q in col]); c.move_to(x, y); c.curve_to(x + dx * l * .25 - dy * w * s, y + dy * l * .25 + dx * w * s, x + dx * l * .7 - dy * w * .8 * s, y + dy * l * .7 + dx * w * .8 * s, X, Y); c.line_to(x, y); c.fill()
def crown(cx, cy, cols, l, w, count, twig):      # a round spray of leaves seen from outside: dark ones behind, bright ones on top, ragged outline
    def f(c):
        arms = [(i * .5712 + r.uniform(-.2, .2), r.uniform(.70, 1.)) for i in range(11)]
        for a, R in arms: c.set_source_rgb(*twig); c.set_line_width(3); c.move_to(cx, cy); c.curve_to(cx + math.cos(a) * 80 * R, cy + math.sin(a) * 80 * R + 10, cx + math.cos(a) * 150 * R, cy + math.sin(a) * 150 * R + 6, cx + math.cos(a) * 205 * R, cy + math.sin(a) * 205 * R); c.stroke()
        for i in range(count):
            t = i / count; a, R = arms[r.integers(len(arms))]; q = r.random() ** .62 * 215 * R; b = a + r.normal(0, .30) * (1.25 - .5 * q / 215); x, y = cx + math.cos(b) * q, cy + math.sin(b) * q; g = (.42 + .72 * t) * r.uniform(.84, 1.14) * (1.10 - .22 * (y - cy) / 215); col = cols[r.integers(len(cols))]; e = b + r.normal(0, .8); L = l * r.uniform(.7, 1.15); m = min(1, max(.3, (246 - max(abs(x - cx), abs(y - cy))) / L)); leaf(c, x, y, e, L * m, w * r.uniform(.8, 1.15) * m, [k * g for k in col])
    return f
def crowns(c):
    crown(256, 256, [(.29, .38, .14), (.33, .41, .16), (.25, .34, .13)], 27, 9.5, 1500, (.20, .15, .10))(c); crown(768, 256, [(.38, .45, .18), (.43, .47, .20), (.34, .42, .16)], 20, 7.5, 1900, (.26, .21, .15))(c)
    crown(256, 768, [(.56, .43, .74), (.62, .49, .80), (.50, .37, .68), (.66, .55, .82)], 18, 7.5, 2100, (.24, .18, .15))(c); crown(768, 768, [(.56, .46, .18), (.52, .37, .15), (.44, .43, .17), (.58, .40, .16)], 22, 8.5, 1700, (.22, .16, .11))(c)
SNOW = [0.]
def spray(c, x, y, a, l, w):      # a twig closed in needles; in winter most of the upper ones are white
    c.set_source_rgb(.23, .17, .11); c.set_line_width(1.6); c.move_to(x, y); c.line_to(x + math.cos(a) * l * .92, y + math.sin(a) * l * .92); c.stroke()
    for i in range(int(l * 2.1)):
        t = i / (l * 2.1); px, py = x + math.cos(a) * l * t, y + math.sin(a) * l * t; k = w * (1.08 - t) ** .5
        for s in (-1, 1): g = r.uniform(.5, 1.15) * (1.12 if s < 0 else .85); b = a + s * r.uniform(.45, 1.05); v = SNOW[0] * (r.random() < (.50 if s < 0 else .16)); c.set_source_rgb(*[q * g * (1 - v) + e * (.72 + .28 * g) * v for q, e in ((.20, .80), (.32, .85), (.17, .92))]); c.set_line_width(r.uniform(.9, 1.5)); c.move_to(px, py); c.line_to(px + math.cos(b) * k * r.uniform(.6, 1), py + math.sin(b) * k * r.uniform(.6, 1)); c.stroke()
def pine(c):      # left half: a branch that grows to the right; right half: the whole tree
    for i in range(15):
        t = i / 15
        for s in (-1, 1): L = (112 * (1 - t) ** .75 + 12) * r.uniform(.82, 1.05); a = s * (.98 - .35 * t); x = 8 + 214 * t; spray(c, x, 128, a, L, 8.5); [spray(c, x + math.cos(a) * L * q, 128 + math.sin(a) * L * q, a - s * r.uniform(.45, .75), L * .36 * (1.1 - q), 7) for q in (.35, .6)]
    spray(c, 4, 128, 0, 246, 11); c.set_source_rgb(.24, .17, .11); c.set_line_width(5); c.move_to(2, 128); c.line_to(120, 128); c.stroke()
    c.set_source_rgb(.22, .16, .11); c.set_line_width(7); c.move_to(384, 254); c.line_to(384, 40); c.stroke()
    for i in range(30):
        t = i / 30; y = 230 - 216 * t; w = 100 * (1 - t) ** .85 + 6
        for s in (-1, 1): [spray(c, 384, y + r.uniform(-3, 3), math.pi / 2 - s * r.uniform(1.12, 1.5), w * r.uniform(.45, 1) * (.8 + .2 * (i % 2)), 7) for _ in range(4)]
paint('hojas_copa', 1024, 1024, crowns); paint('hojas_pino', 1024, 1024, lambda c: (c.scale(2, 2), pine(c), c.translate(0, 256), SNOW.__setitem__(0, 1.), pine(c)))
f = lambda *a, **k: telas.fbm(*a, **k)[::telas.N // N, ::telas.N // N]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); yy, xx = np.mgrid[0:N, 0:N].astype('f4') / N
def relief(h, k): k *= K; gx, gy = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; return np.clip(1 + (-gx * .5 - gy * .85), .35, 1.7)
def norm(n, h, k): k *= K; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(gx * gx + gy * gy + 1); assets.ktx(n, (np.dstack([-gx / l, gy / l, 1 / l]) * .5 + .5) * 255, False)
n1, n2, n3 = f(401, 2, 60, 1.6), f(402, 10, 300, 1.1), f(403, 60, 512, .5)
# bark: plates parted by long furrows
w = f(404, 3, 40, 1.5, ax=.22, ay=1.); g = np.abs(f(405, 5, 90, 1.1, ax=.13, ay=1.) + .25 * w); h = ss(.02, .55, g) * (.82 + .18 * ss(.0, .25, np.abs(f(406, 6, 60, 1., ax=1., ay=.35)))); h = cv2.GaussianBlur(h.astype('f4'), (0, 0), 1); col = np.array([.40, .33, .26]) * ((.22 + .95 * h) * relief(h, 2.2) * (1 + .10 * n2 + .07 * n3))[..., None]; assets.ktx('corteza', np.clip(col + np.array([-.02, .02, -.03]) * ss(.6, 1.8, n1)[..., None], 0, 1) * 255)
# birch: white skin, dark dashes across
d = f(407, 3, 120, 1., ax=1., ay=.16); m = ss(1.25, 1.6, d + .2 * n2) ; col = np.array([.83, .81, .76]) * (1 + .05 * n1 + .04 * n3)[..., None] * (1 - m)[..., None] + np.array([.13, .12, .11]) * m[..., None]; assets.ktx('abedul', np.clip(col, 0, 1)[::3 - K, ::3 - K] * 255)
# rock: beds one over another, broken by cracks; lichen
bed = np.sin((yy * 9 + .10 * n1 + .02 * n2) * 2 * math.pi) * .5 + .5; ridge = 1 - np.abs(f(408, 2, 40, 1.9)) ; crack = ss(.0, .07, np.abs(f(409, 2, 60, 1.5) + .08 * n2)) * ss(0, .05, np.abs(f(410, 3, 60, 1.4, ax=1., ay=.5) + .08 * n2)); h = .16 * bed + 1.1 * ridge + .035 * n2 + .22 * crack; h = cv2.GaussianBlur(h.astype('f4'), (0, 0), 2.); lum = (.80 + .12 * bed + .05 * n3 + .08 * n1) * (.42 + .58 * crack) * relief(h, 7.0); lich = ss(.9, 1.7, f(411, 5, 90, 1.2))
col = np.array([.50, .475, .44]) * lum[..., None]; col = col * (1 - .35 * lich)[..., None] + np.array([.47, .48, .33]) * (.35 * lich * lum)[..., None]; assets.ktx('roca', np.clip(col, 0, 1) * 255); norm('roca_n', h, 1.4)
s = cv2.imread(GROUND, -1).astype('f4') / 255; l = lum / cv2.GaussianBlur(np.tile(lum.astype('f4'), (3, 3)), (0, 0), 90 * K)[N:2 * N, N:2 * N]; s[..., 0] = np.clip(.5 * (1 + (cv2.GaussianBlur(l.astype('f4'), (0, 0), 1.2) - 1) * .95), 0, 1); cv2.imwrite(GROUND, (s * 255).round().astype('u1'))      # and its grain for the cliffs of the land
# plaster that has seen rain: blotches, hair cracks, runs, places where the coat has come off
st = f(412, 1, 14, 1.3); run = np.clip(f(413, 3, 300, 1.1, ax=.045, ay=1.), 0, 3); hair = 1 - ss(.0, .022, np.abs(f(414, 2, 90, 1.35) + .02 * n3)) * 1.; hair *= ss(.1, .9, f(415, 1, 8, 1.2)); off = ss(1.62, 1.72, f(416, 2, 120, 1.45)); rim = ss(1.52, 1.62, f(416, 2, 120, 1.45)) * (1 - off)
c = np.array([.80, .79, .77]) * (1 + .035 * st + .028 * n2 + .015 * n3 - .040 * run - .34 * hair + .06 * rim)[..., None]; c = c * (1 - off)[..., None] + np.array([.60, .56, .51]) * (1 + .10 * n2 + .07 * n3)[..., None] * off[..., None]; assets.ktx('estuco', np.clip(c, 0, 1) * 255); norm('estuco_n', cv2.GaussianBlur((.5 + .10 * n2 + .05 * n3 - .7 * off - .30 * hair).astype('f4'), (0, 0), 1.), .8)
# the wall of a room: painted with a roller, scuffed, here and there a stain
sc = ss(1.9, 2.3, f(420, 8, 200, 1., ax=1., ay=.18)); stn = ss(.9, 2.2, f(421, 1, 10, 1.6)); c = np.array([.80, .785, .75]) * (1 + .022 * f(422, 40, 300, .8, ax=.4, ay=1.) + .02 * n1 - .10 * sc)[..., None] * (1 - np.array([.05, .08, .13]) * stn[..., None]); assets.ktx('pared', np.clip(c, 0, 1) * 255); norm('pared_n', cv2.GaussianBlur((.05 * n3 + .05 * n2).astype('f4'), (0, 0), 1.2), .5)
def palm(c):      # a frond from left to right: long blades folded along their rib
    for i in range(92):
        t = i / 92; x = 4 + 488 * t; l = 60 * math.sin(math.pi * min(1, .16 + t * .86)) ** .6 + 5
        for s in (-1, 1): g = r.uniform(.62, 1.08) * (1.1 if s < 0 else .9); d = r.random() < .06; leaf(c, x, 64, s * (1.02 - .45 * t) + r.normal(0, .05), l, 2.9, (.52 * g, .47 * g, .24 * g) if d else (.27 * g, .40 * g, .14 * g))
    c.set_source_rgb(.44, .44, .22); c.set_line_width(4); c.move_to(0, 64); c.line_to(494, 64); c.stroke()
paint('hojas_palma', 1024, 256, lambda c: (c.scale(2, 2), palm(c)))
