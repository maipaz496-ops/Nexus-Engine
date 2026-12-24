#!/usr/bin/env python3
"""Original procedural textures of Nexus Park (trees, facades, street). Everything tiles; nothing is taken from photos.
usage: gen_park_textures.py <out dir>"""
import sys, os, math
import numpy as np, cv2, cairocffi as cairo
O = sys.argv[1]; os.makedirs(O, exist_ok=True)
R = np.random.default_rng(26)

def noise(n, lo, hi, beta=0.0, seed=None, aspect=1.0):
    """periodic band-limited noise, 0 mean / 1 std; lo..hi in cycles per tile; aspect stretches it vertically"""
    r = np.random.default_rng(seed) if seed is not None else R
    f = np.fft.fftfreq(n) * n; fy, fx = np.meshgrid(f, f, indexing='ij'); k = np.hypot(fx, fy * aspect); k[0, 0] = 1
    a = np.where((k >= lo) & (k <= hi), k ** (-beta), 0); a[0, 0] = 0
    v = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real
    return (v / v.std()).astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(name, rgb, q=90): cv2.imwrite(f'{O}/{name}.jpg', np.clip(rgb, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])
def normal(name, h, strength):
    """glTF normal map (+Y up) from a tiling height field"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    l = np.sqrt(dx * dx + dy * dy + 1); save(name, np.stack([-dx / l, dy / l, 1 / l], -1) * 127.5 + 127.5, 92)
def tint(c, v): return np.asarray(c, np.float32)[None, None, :] * v[..., None]

# ---------------------------------------------------------------- asphalt (4 m) and worn road paint
n = 1024
stones = noise(n, 90, 260, 0.3, 1); fine = noise(n, 200, 500, 0, 2); big = noise(n, 1, 7, 1.0, 3); mid = noise(n, 8, 40, .8, 4)
v = 1 + .10 * np.clip(stones, -1.6, 2.4) + .07 * fine + .028 * big + .022 * mid
light = smooth(1.75, 2.4, stones + .35 * fine)                       # pale aggregate polished by the tyres
asp = tint((70, 70, 71), v) + light[..., None] * np.array([46, 45, 42], np.float32)
h = np.clip(stones, -2, 2) + .5 * fine
save('asphalt', asp); normal('asphalt_n', h, .13)
wear = smooth(-.2, 1.5, .8 * noise(n, 3, 30, .7, 5) + .9 * stones - 1.35)
p = tint((226, 226, 220), 1 + .03 * fine + .03 * mid) * (1 - .75 * wear[..., None]) + asp * .75 * wear[..., None]
save('paint', cv2.resize(p, (512, 512), interpolation=cv2.INTER_AREA))

# ---------------------------------------------------------------- pavers: honed granite in three widths, courses of 40 / 80 / 40 cm, thin joints and a few dark inlays (3.2 m)
n = 1024; img = np.zeros((n, n, 3), np.float32); h = np.zeros((n, n), np.float32); r = np.random.default_rng(8)
speck = noise(n, 150, 500, .1, 9); cloud = noise(n, 2, 14, 1.1, 10); mica = smooth(2.0, 2.9, noise(n, 200, 500, 0, 11)); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); y0 = 0
for j, ph in enumerate((128, 256, 128, 256, 128, 128)):
    x0 = int(r.integers(0, n)); left = n
    while left > 0:
        pw = int(r.choice((192, 256, 384))); pw = left if left - pw < 160 else pw; x = (xx - x0) % n; y = yy - y0; m = (x < pw) & (y >= 0) & (y < ph); d = np.minimum(np.minimum(x, pw - 1 - x), np.minimum(y, ph - 1 - y))[m]
        dark = r.random() < .10; t = 1 + r.normal(0, .028); warm = r.normal(0, .010); c = (np.array([110, 110, 112]) if dark else np.array([142 * (1 + warm), 140, 136 * (1 - warm)])).astype(np.float32) * t
        a = c[None] * (1 + .045 * speck[m] + .022 * cloud[m])[:, None] + 34 * mica[m][:, None]; e = smooth(.6, 2.6, d); img[m] = a * (.42 + .58 * e)[:, None]; h[m] = 2.4 * smooth(.4, 4, d) + .08 * speck[m] + r.normal(0, .06); x0 += pw; left -= pw
    y0 += ph
img *= (1 - .06 * smooth(1.2, 2.6, noise(n, 2, 9, .8, 12)))[..., None]
save('pavers', img); normal('pavers_n', h, .35)
# tactile strip: 40 cm tile with 6 x 6 domes
n = 256; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); c = n / 6; dd = np.hypot((xx % c) - c / 2, (yy % c) - c / 2) / c; dome = smooth(.36, .24, dd); shade = ((yy % c) - c / 2) / c
edge = smooth(0, 4, np.minimum(np.minimum(xx, n - 1 - xx), np.minimum(yy, n - 1 - yy)))
save('tactile', tint((196, 160, 62), (1 + .05 * noise(n, 20, 90, 0, 13)) * (.55 + .45 * edge) * (1 + .16 * dome - .5 * np.where(dd < .42, shade, 0))))
# cast-iron cover
im = np.full((n, n), 1.0, np.float32); rr = np.hypot(xx - 127.5, yy - 127.5); grid = ((xx // 10 + yy // 10) % 2) * .22
im = np.where(rr < 108, .8 + grid, .62); im *= 1 - .6 * np.exp(-((rr - 111) / 3) ** 2); im *= 1 - .35 * np.exp(-((rr - 62) / 2.4) ** 2)
save('manhole', tint((86, 84, 82), im * (1 + .06 * noise(n, 10, 90, .2, 14))))

# ---------------------------------------------------------------- facade materials
n = 512
c1 = noise(n, 1, 9, 1.0, 20); c2 = noise(n, 60, 230, 0, 21); streak = noise(n, 6, 60, .6, 22, 16)
pores = smooth(2.3, 3.0, noise(n, 60, 160, 0, 23))
save('concrete', tint((214, 212, 206), 1 + .022 * c1 + .018 * c2 + .007 * streak - .20 * pores))
save('plaster', cv2.resize(tint((236, 235, 231), 1 + .012 * c1 + .010 * c2), (256, 256), interpolation=cv2.INTER_AREA))
img = np.zeros((n, n, 3), np.float32); h = np.zeros((n, n), np.float32); r = np.random.default_rng(30); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)   # long thin bricks, 1.2 m tile
rows, cols = 24, 4; bh, bw = n / rows, n / cols; sp = noise(n, 60, 250, 0, 31); cl = noise(n, 5, 40, .6, 32)
for j in range(rows):
    off = [0, .5, .25, .75][j % 4] * bw
    for i in range(cols):
        x = (xx - off - i * bw) % n; y = (yy - j * bh) % n; m = (x < bw) & (y < bh); d = np.minimum(np.minimum(x, bw - 1 - x), np.minimum(y, bh - 1 - y))[m]
        k = r.random(); c = np.array([150, 84, 62]) * (1 - k) + np.array([176, 112, 84]) * k; c = c * (r.normal(1, .07) if r.random() > .1 else .68); e = smooth(.6, 2.6, d)
        img[m] = c[None] * (1 + .06 * sp[m] + .05 * cl[m])[:, None] * e[:, None] + np.array([118, 108, 100])[None] * (1 - e)[:, None]; h[m] = 2.4 * e + .2 * sp[m]
save('brick', img); normal('brick_n', h, .45)
img = np.zeros((n, n, 3), np.float32); r = np.random.default_rng(40); grain = noise(n, 8, 200, .7, 41, 26); ring = noise(n, 2, 30, .9, 42, 12)          # vertical timber slats, 1.6 m tile
for i in range(16):
    x0, x1 = i * 32, i * 32 + 32; x = np.arange(32, dtype=np.float32); t = r.normal(1, .08); prof = smooth(3, 7, np.minimum(x, 31 - x)) * (1.06 - .0055 * x)
    c = np.array([172, 116, 70]) * t; o = r.integers(0, n); g = np.roll(grain[:, x0:x1], o, 0); q = np.roll(ring[:, x0:x1], o, 0)
    img[:, x0:x1] = c[None, None] * (1 + .08 * g + .06 * q)[..., None] * (.16 + .84 * prof)[None, :, None]
save('wood', img)

# street-level shop windows: 4 tall panes, one floor
S = 512; pw = S // 4; gx = np.arange(S) / S; gy = np.arange(S) / S; r = np.random.default_rng(51)
a = tint((74, 78, 80), np.repeat((.55 + .6 * gy)[:, None], S, 1)); L = tint((255, 214, 160), np.repeat((.95 - .45 * gy)[:, None], S, 1))
def shape(x0, x1, y0, y1, c, g):
    m = ((gx >= x0) & (gx < x1))[None] & ((gy >= y0) & (gy < y1))[:, None]; a[m] = np.array(c, float); L[m] = np.array(c, float) * g
shape(0, 1, .90, 1, (96, 92, 86), 1.3)
for x, w in ((.03, .19), (.53, .17)): shape(x, x + w, .50, .90, (120, 82, 54), 1.2); [shape(x + .012, x + w - .012, y, y + .012, (60, 42, 30), 1) for y in (.58, .66, .74, .82)]; [shape(x + .014 + k * w / 7, x + .012 + k * w / 7 + w / 12, y - .045 - .012 * ((k * 5) % 3), y, r.integers(70, 200, 3), 1.2) for k in range(6) for y in (.58, .66, .74, .82)]
for x in (.29, .40): shape(x, x + .075, .74, .78, (150, 112, 76), 1.2); shape(x + .034, x + .041, .78, .92, (40, 40, 42), 1)
shape(.77, .97, .70, .92, (168, 160, 148), 1.2); shape(.77, .97, .68, .70, (64, 50, 40), 1)
for x in np.arange(.06, 1, .125):                                                                                     # hanging lamps
    d = np.hypot((gx[None] - x), (gy[:, None] - .22)); L += 210 * np.exp(-(d / .035) ** 2)[..., None]; a += 70 * np.exp(-(d / .02) ** 2)[..., None]; shape(x - .002, x + .002, 0, .2, (34, 34, 36), .6)
fr = np.minimum(np.arange(S) % pw, pw - 1 - np.arange(S) % pw)[None] * np.ones((S, 1)); fr = np.minimum(fr, np.minimum(np.arange(S), S - 1 - np.arange(S))[:, None]); g = smooth(2, 4, fr)[..., None]
save('lobby', a * g + np.array([30, 31, 34.]) * (1 - g)); save('lobby_e', cv2.resize(np.clip(L * g, 0, 255).astype(np.float32), (256, 256), interpolation=cv2.INTER_AREA))
# interior floors (2.4 m): wide pale oak boards and large honed stone slabs (120 x 120 cm)
n = 512; img = np.zeros((n, n, 3), np.float32); r = np.random.default_rng(70); gr = noise(n, 8, 200, .7, 71, 20); wv = noise(n, 1, 8, 1, 75, 5); w = n // 12
for i in range(12):
    x0 = i * n // 12; x1 = (i + 1) * n // 12; o = r.integers(0, n)
    for a in range(2):
        m = (np.arange(n) - o - a * n // 2) % n < n // 2; g = np.roll(gr[:, x0:x1], r.integers(0, n), 0) * .030 + np.roll(wv[:, x0:x1], r.integers(0, n), 0) * .035; c = np.array([190, 160, 124]) * r.normal(1, .035); img[m, x0:x1] = (c[None, None] * (1 + g)[..., None])[m]; img[(o + a * n // 2) % n, x0:x1] *= .72
    img[:, x0] *= .72
save('floor_wood', img)
wv = noise(n, 1, 7, 1.3, 72); yv, xv = np.mgrid[0:n, 0:n] / n; v = np.abs(np.sin((xv + yv) * np.pi + noise(n, 1, 14, 2.2, 73) * .5)); base = tint((206, 201, 192), 1 + .022 * wv + .010 * noise(n, 40, 200, 0, 74)); m = smooth(.05, 0, v)[..., None] * .16; base = base * (1 - m) + np.array([150, 142, 132]) * m
e = np.minimum(np.arange(n) % 256, 255 - np.arange(n) % 256); g = smooth(0, 1.6, np.minimum(e[None], e[:, None]))[..., None]; save('floor_stone', base * (.80 + .20 * g))

# ---------------------------------------------------------------- bark (1 m, vertical plates)
n = 512; b = noise(n, 5, 34, .5, 60, 3.4); f2 = noise(n, 40, 220, .3, 61, 2.4); rid = 1 - np.abs(np.clip(b, -1.6, 1.6)) / 1.6; h = smooth(.95, .45, rid) + .10 * f2; lich = smooth(1.0, 2.2, noise(n, 3, 24, .6, 62))
bk = tint((124, 110, 95), .50 + .55 * np.clip(h, 0, 1.2) + .06 * noise(n, 1, 6, .8, 63)); bk = bk * (1 - .35 * lich[..., None]) + np.array([142, 146, 120]) * .35 * lich[..., None]
save('bark', bk); normal('bark_n', h, 1.6)
g = noise(n, 30, 250, .4, 64); save('soil', tint((82, 64, 48), 1 + .20 * g + .08 * noise(n, 2, 12, .8, 65)))

# ---------------------------------------------------------------- foliage atlases: three sprays of leaves (bright, bright, shaded inner) and a free quarter for the distant tree picture
def spray(ctx, seed, S, pal, kind, dark):
    """a branch end seen from outside the crown: forking twigs that fill a rounded, broken outline with leaves of 6 to 9 cm, dark ones inside and light ones on top"""
    r = np.random.default_rng(seed); ctx.set_line_cap(cairo.LINE_CAP_ROUND); C = S / 2; leaves = []; k0 = .60 if dark else 1.
    def twig(x, y, a, L, w, lvl):
        n = max(4, int(L / (S * .018))); b = r.normal(0, .5); P = []
        for t in np.linspace(0, 1, n): aa = a + b * t; P.append((x, y, aa)); x += math.cos(aa) * L / n; y += math.sin(aa) * L / n
        ctx.set_source_rgb(*(np.array([98, 82, 64]) / 255 * k0 * .85)); ctx.set_line_width(w); ctx.move_to(P[0][0], P[0][1]); [ctx.line_to(p[0], p[1]) for p in P]; ctx.stroke()
        for i, (px, py, pa) in enumerate(P):
            t = i / (n - 1)
            if lvl or i < n * .45:
                for sg in (-1, 1): leaves.append((.55 * max(lvl, .8) / 2 + .45 * r.random(), px, py, pa + sg * r.uniform(.5, 1.15), r.uniform(.75, 1.15)))
            if lvl < 2 and i and i % (3 if lvl == 0 else 4) == 0:
                for sg in (-1, 1): twig(px, py, pa + sg * r.uniform(.55, .95), L * r.uniform(.34, .52) * (1.1 - .45 * t), w * .6, lvl + 1)
        leaves.append((1, *P[-1][:2], P[-1][2], 1.1))
    for k in range(7): a = k / 7 * 2 * math.pi + r.normal(0, .16); twig(C, C, a, S * r.uniform(.29, .37), 3., 0)
    leaves = [q for q in leaves if math.hypot(q[1] - C, q[2] - C) < S * .465]; leaves.sort()
    for i, (z, x, y, a, s) in enumerate(leaves):
        f = i / len(leaves); c = pal[r.integers(len(pal))] * r.uniform(.86, 1.12); c = np.clip(c * (.46 + .60 * f) * k0, 0, 255) / 255; ctx.save(); ctx.translate(x, y); ctx.rotate(a); fl = kind == 'flower' and r.random() < .88
        if fl:                                                                                                            # jacaranda: small bells in loose bunches
            l = S * .040 * s; ctx.rotate(r.uniform(-1, 1)); w = l * .42; ctx.move_to(0, -w * .2); ctx.curve_to(l * .5, -w * .5, l * .7, -w, l, -w * .9); ctx.curve_to(l * .92, -w * .3, l * .92, w * .3, l, w * .9); ctx.curve_to(l * .7, w, l * .5, w * .5, 0, w * .2); ctx.close_path(); ctx.set_source_rgb(*c); ctx.fill()
            ctx.arc(l * .9, 0, w * .38, 0, 6.3); ctx.set_source_rgb(*np.clip(c * 1.22 + .03, 0, 1)); ctx.fill()
        else:
            if kind == 'flower': c = np.array([84, 98, 62.]) / 255 * (.5 + .5 * f) * k0
            l = S * dict(leaf=.056, fern=.044, flower=.036)[kind] * s; w = l * dict(leaf=.34, fern=.24, flower=.26)[kind]; fold = r.uniform(.80, .95)
            for sg, m in ((1, fold), (-1, 1.05)): ctx.move_to(0, 0); ctx.curve_to(l * .25, sg * w * 1.2, l * .65, sg * w * 1.05, l, 0); ctx.close_path(); ctx.set_source_rgb(*np.clip(c * m, 0, 1)); ctx.fill()
        ctx.restore()
def atlas(name, pal, kind, seed):
    A = 1024; S = A // 2; out = np.zeros((A, A, 4), np.uint8); mean = np.mean(pal, 0)
    for q, (ox, oy, dark) in enumerate([(0, 0, False), (S, 0, False), (0, S, True)]):
        su = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); spray(cairo.Context(su), seed + q, S, pal, kind, dark)
        a = np.frombuffer(su.get_data(), np.uint8).reshape(S, S, 4).astype(np.float32); al = a[..., 3:4]; rgb = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 0)
        w = (al / 255).repeat(3, 2); fill = np.zeros_like(rgb); acc = np.zeros_like(rgb)                                 # bleed colour outside the leaves: no dark halo in the mip levels
        for s in (3, 9, 31, 121): bl = cv2.GaussianBlur(rgb * w, (0, 0), s); bw = cv2.GaussianBlur(w, (0, 0), s); fill += np.where(acc < .02, bl / np.maximum(bw, 1e-5), 0); acc = np.maximum(acc, bw * (bw > .02))
        fill = np.where(acc < .02, (mean * (.5 if dark else .8))[::-1], fill)
        out[oy:oy + S, ox:ox + S] = np.concatenate([rgb * w + fill * (1 - w), al], -1).clip(0, 255).astype(np.uint8)
    cv2.imwrite(f'{O}/{name}.png', out)
P = lambda *c: [np.array(x, np.float32) for x in c]
atlas('leaf_platano', P((76, 100, 50), (88, 112, 56), (66, 90, 46), (98, 118, 62), (84, 102, 48)), 'leaf', 100)
atlas('leaf_fresno', P((88, 114, 56), (100, 124, 62), (78, 104, 50), (110, 128, 68), (92, 110, 52)), 'fern', 200)
atlas('leaf_jacaranda', P((136, 114, 178), (150, 128, 192), (122, 100, 166), (164, 144, 200), (142, 116, 176)), 'flower', 300)
