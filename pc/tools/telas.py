"""Surfaces of the new city, painted by numbers: every one tiles, and carries colour, roughness, relief, metal and height. telas() -> name: (A, B)"""
import math, os, numpy as np, cv2, cairocffi as ca
Q = 2 if os.environ.get('NX_2K') else 1; N = 1024 * Q      # twice as fine for royale/tools/pack2k.py
def fbm(seed, lo=1, hi=512, beta=1.6, n=N, ax=1., ay=1.):
    if n > 1024 and hi >= 150: hi *= n // 1024      # the finest grain goes on down to the texel
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; fy, fx = np.meshgrid(f, f, indexing='ij'); k = np.hypot(fx * ax, fy * ay); k[0, 0] = 1; a = np.where((k >= lo) & (k <= hi), k ** -beta, 0); a[0, 0] = 0; v = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real; return (v / v.std()).astype('f4')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def worley(seed, cells, n=N, jitter=.9, second=False):
    r = np.random.default_rng(seed); g = n // cells; P = (np.stack(np.meshgrid(np.arange(cells), np.arange(cells), indexing='ij'), -1) + .5 + (r.random((cells, cells, 2)) - .5) * jitter) * g; P = P.reshape(-1, 2); Q = np.concatenate([P + (i * n, j * n) for i in (-1, 0, 1) for j in (-1, 0, 1)]); Q = Q[(Q > -2 * g).all(1) & (Q < n + 2 * g).all(1)]
    from scipy.spatial import cKDTree
    yx = np.stack(np.mgrid[0:n, 0:n], -1).reshape(-1, 2); d, i = cKDTree(Q).query(yx, k=2, workers=-1); return (d[:, 0].reshape(n, n) / g).astype('f4'), (d[:, 1].reshape(n, n) / g).astype('f4'), (i[:, 0] % 9973).reshape(n, n)
def maps(col, rough, h, depth, metal=0., size=1.):
    """depth: metres between height 0 and 1; size: metres of the picture"""
    n = h.shape[0]; k = depth * n / size / 2; gx = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; l = np.sqrt(gx * gx + gy * gy + 1); u = lambda x: np.round(np.clip(x, 0, 1) * 255).astype('u1'); one = np.ones_like(h); col = np.clip(np.broadcast_to(np.asarray(col, 'f4'), (n, n, 3)), 0, 1)
    A = np.dstack([u(col ** .74), u(rough * one)]); B = np.dstack([u(gx / l * .5 + .5), u(-gy / l * .5 + .5), u(metal * one), u(h)]); return A, B
C = lambda *c: np.array(c, 'f4')[None, None]
mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
def drips(seed, n=N, k=60):
    """water marks that run down from the edge"""
    r = np.random.default_rng(seed); a = np.zeros((n, n), 'f4'); yy = np.arange(n)[:, None]
    for _ in range(k): x = int(r.integers(n)); w = int(r.integers(4, 26)) * (n // 1024); L = r.uniform(.2, .95) * n; v = np.exp(-yy / L * 2.2) * r.uniform(.2, 1); xs = (np.arange(x - w, x + w)) % n; a[:, xs] = np.maximum(a[:, xs], v * np.cos(np.linspace(-1.5, 1.5, 2 * w))[None])
    w = fbm(seed + 1, 2, 60, 1.); return np.clip(a * (.75 + .3 * w), 0, 1)
def telas():
    T = {}; yy, xx = np.mgrid[0:N, 0:N].astype('f4') / N
    # asphalt, 3 m: stones in tar, cracks, a patch, oil
    d1, d2, i1 = worley(1, 128); st = 1 - ss(.25, .55, d1); tone = np.random.default_rng(2).random(9973)[i1]; w1, w2, _ = worley(3, 5); cr = 1 - ss(.0, .02 + .012 * np.abs(fbm(4, 2, 40)), (w2 - w1) + .02 * fbm(5, 8, 200, 1.)); big = fbm(6, 1, 8); h = .55 + .30 * st * tone + .05 * big - .55 * cr + .02 * fbm(7, 60, 500, .3); c = mix(C(.055, .057, .064), C(.17, .17, .18), st * tone * .8) * (1 + .10 * big[..., None]); c = mix(c, C(.02, .02, .024), np.clip(cr, 0, 1)); oil = ss(1.1, 2., fbm(8, 1, 10, 1.4)); c = mix(c, C(.03, .03, .035), oil * .7); T['asfalto'] = maps(c, .92 - .25 * oil - .10 * st, h, .012, 0, 3.)
    # pavement: slabs of 50 x 25 cm, worn, 2 m
    def slabs(nx, ny, off, seed, gap):
        r = np.random.default_rng(seed); v = yy * ny; row = np.floor(v); u = xx * nx + (row % 2) * off; col = np.floor(u) % nx; fu, fv = u - np.floor(u), v - row; e = np.minimum(np.minimum(fu, 1 - fu) / nx, np.minimum(fv, 1 - fv) / ny); idx = (row * 37 + col).astype(int) % 997; R = r.random((997, 4)); return ss(gap * .4, gap, e), R[idx]
    e, R = slabs(4, 8, .5, 11, .006); n1 = fbm(12, 2, 300, 1.2); n2 = fbm(13, 40, 500, .4); tilt = (R[..., 0] - .5) * .16 + (R[..., 1] - .5) * .1 * (xx * 4 % 1); h = e * (.8 + tilt + .03 * n1 + .015 * n2); c = C(.30, .295, .30) * (.72 + .45 * R[..., 2:3]) * (1 + .10 * n1 + .05 * n2)[..., None]; c = mix(C(.055, .052, .05), c, e); gum = np.zeros((N, N), 'f4'); r = np.random.default_rng(14); [cv2.circle(gum, tuple(int(v) for v in r.integers(0, N, 2)), int(r.integers(5, 13)) * Q, 1., -1, cv2.LINE_AA) for _ in range(34)]; c = mix(c, C(.10, .10, .105), gum * .75); T['vereda'] = maps(c, .82 + .06 * n1 - .15 * gum, np.clip(h, 0, 1), .014, 0, 2.)
    # concrete cast in boards, with marks of water, 4 m
    n1, n2 = fbm(21, 1, 200, 1.5), fbm(22, 30, 512, .5); b1, _, _ = worley(23, 40); pore = (1 - ss(.05, .16, b1)) * (np.random.default_rng(24).random(9973)[worley(23, 40)[2]] > .55); pan = np.minimum(np.abs((xx * 2) % 1 - .5), np.abs((yy * 2) % 1 - .5)); jo = 1 - ss(.0, .006, .5 - np.maximum(np.abs((xx * 2) % 1 - .5), np.abs((yy * 2) % 1 - .5))); tie = np.zeros((N, N), 'f4'); [cv2.circle(tie, (int((a + .5) * N / 4), int((b + .5) * N / 4)), 9 * Q, 1., -1, cv2.LINE_AA) for a in range(4) for b in range(4)]; dr = drips(25, k=90); h = .8 + .04 * n1 + .02 * n2 - .4 * pore - .6 * jo - .7 * tie; c = C(.40, .39, .385) * (1 + .12 * n1 + .05 * n2)[..., None]; c = mix(c, C(.13, .125, .12), np.clip(dr * .75 + jo * .5 + tie * .6 + .25 * ss(.8, 2, fbm(26, 1, 12)), 0, .92)); T['hormigon'] = maps(c, .86 - .12 * dr, np.clip(h, 0, 1), .012, 0, 4.)
    # small glazed tiles, 1 m
    for name, col, sd in (('azulejo', (.09, .20, .20), 31), ('azulejo2', (.36, .33, .30), 41)):
        r = np.random.default_rng(sd); k = 20; u, v = xx * k, yy * k; fu, fv = u % 1, v % 1; e = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)); idx = (np.floor(v) * k + np.floor(u)).astype(int); R = r.random((k * k, 3))[idx]; miss = R[..., 2] > .975; t = ss(.03, .10, e) * ~miss; h = t * (.85 + (R[..., 0] - .5) * .22 + .04 * np.cos((fu - .5) * 3) * np.cos((fv - .5) * 3)); g = fbm(sd + 1, 1, 60, 1.3); dr = drips(sd + 2, k=40); c = C(*col) * (.65 + .75 * R[..., 1:2]); c = mix(C(.14, .13, .12), c, t); c = mix(c, C(.05, .048, .045), np.clip(.25 + .22 * g + .5 * dr, 0, .85) * (.45 + .55 * (1 - t))); T[name] = maps(c, np.where(t > .5, .20 + .10 * np.clip(g, 0, 2) + .25 * dr, .9), np.clip(h, 0, 1), .004, 0, 1.)
    # painted metal with rust that starts at the scratches, 2 m (white: the model tints it)
    n1, n2, n3 = fbm(51, 1, 80, 1.4), fbm(52, 20, 512, .7), fbm(53, 2, 400, 1.1, ay=.12); chip = ss(1.15, 1.45, n1 + .55 * n2); halo = ss(.55, 1.3, n1 + .4 * n2); sc = ss(2.4, 2.9, n3); chip = np.clip(chip + sc * .6, 0, 1); rust = mix(C(.20, .075, .028), C(.38, .17, .07), ss(-1, 1, n2)); c = mix(C(.86, .86, .86) * (1 + .03 * n2)[..., None], C(.55, .42, .33), halo * .5); dr = drips(54, k=50); c = mix(c, C(.32, .28, .25), dr * .45); c = mix(c, rust, chip); T['chapa'] = maps(c, np.clip(.42 + .06 * n2 + .45 * chip + .15 * dr, 0, 1), np.clip(.7 - .45 * chip + .02 * n2, 0, 1), .0035, .0, 2.)
    c = mix(rust, C(.10, .05, .03), ss(.3, 1.8, fbm(55, 1, 60))); T['oxido'] = maps(c * (1 + .12 * n2)[..., None], .88, np.clip(.5 + .12 * n1 + .1 * n2, 0, 1), .006, .15, 2.)
    # bare steel, brushed, 1 m
    n4 = fbm(61, 2, 512, .5, ax=1., ay=.03); n5 = fbm(62, 1, 60, 1.4); T['acero'] = maps(C(.56, .57, .59) * (1 + .05 * n4 + .05 * n5)[..., None], np.clip(.34 + .07 * n4 + .09 * np.abs(n5), 0, 1), np.clip(.5 + .05 * n4, 0, 1), .0008, 1., 1.)
    # shutter: ribs of 8 cm, 1.28 m; tinted
    v = (yy * 16) % 1; rib = .5 + .5 * np.cos((v - .5) * 2 * math.pi); h = rib ** .6; c = mix(C(.72, .72, .73), C(.25, .22, .20), np.clip(ss(.55, 1.6, n1) * .6 + (1 - h) * .45 + drips(56, k=40) * .5, 0, .9)); T['persiana'] = maps(c, .50 + .2 * (1 - h), h, .02, .35, 1.28)
    # plaster, 3 m
    n1, n2 = fbm(71, 1, 120, 1.5), fbm(72, 30, 512, .6); fall = ss(1.25, 1.35, fbm(73, 1, 40, 1.3)); dr = drips(74, k=80); c = mix(C(.66, .63, .58) * (1 + .06 * n1)[..., None], C(.36, .28, .23) * (1 + .15 * n2)[..., None], fall); c = mix(c, C(.16, .15, .14), dr * .65); T['revoque'] = maps(c, .93, np.clip(.8 + .03 * n1 + .05 * n2 - .45 * fall, 0, 1), .012, 0, 3.)
    # old boards, 1.2 m
    k = 6; u = xx * k; b = np.floor(u).astype(int) % k; r = np.random.default_rng(81); of = r.integers(0, N, k)[b]; g = fbm(82, 2, 512, .9, ax=1., ay=.05); g = g[(np.arange(N)[:, None] + of) % N, np.arange(N)[None]]; e = ss(.0, .05, np.minimum(u % 1, 1 - u % 1)); c = C(.26, .155, .085) * (.6 + .7 * r.random(k)[b] + .16 * g)[..., None]; c = mix(C(.03, .022, .018), c, e); T['madera'] = maps(c, .62 + .10 * g, np.clip(e * (.8 + .07 * g), 0, 1), .006, 0, 1.2)
    # cloth, cardboard, plastic bag, rubber, food-stall steel: little pictures are enough
    we = np.sin(xx * 128 * math.pi) * np.sin(yy * 128 * math.pi); n1 = fbm(91, 1, 60, 1.4); T['tela'] = maps(C(.8, .8, .8) * (1 + .05 * we + .06 * n1)[..., None], .92, .5 + .3 * we + .05 * n1, .0012, 0, .6)
    fl = np.sin(xx * 2 * math.pi * 60); T['carton'] = maps(mix(C(.46, .32, .19) * (1 + .05 * n1 + .02 * fl)[..., None], C(.22, .15, .09), ss(.9, 2, fbm(92, 1, 20)) * .7), .9, np.clip(.5 + .06 * fl + .08 * n1, 0, 1), .003, 0, .8)
    fo = np.abs(fbm(93, 2, 40, 1.2)); T['bolsa'] = maps(C(.022, .022, .026), .22 + .10 * np.clip(fo, 0, 2), np.clip(1 - .4 * fo, 0, 1), .03, 0, .7)
    return T
# ---------------------------------------------------------------- signs: names and words of our own
def cuadro(w, h, bg=(.01, .01, .014)): a = np.zeros((h, w, 4), 'u1'); s = ca.ImageSurface.create_for_data(memoryview(a).cast('B'), ca.FORMAT_ARGB32, w, h); c = ca.Context(s); c.set_source_rgb(*bg); c.paint(); return a, s, c
def letras(c, s, x, y, size, col, font='Michroma', bold=False, tr=0., al='c', outline=0, vertical=False, step=1.05):
    c.select_font_face(font, 0, 1 if bold else 0); c.set_font_size(size); c.set_source_rgb(*col)
    if vertical:
        for i, k in enumerate(s): e = c.text_extents(k); c.move_to(x - e[2] / 2 - e[0], y + i * size * step); c.text_path(k)
    else:
        w = [c.text_extents(k)[4] + tr for k in s]; X = x - (sum(w) - tr) * dict(c=.5, l=0, r=1)[al]
        for k, q in zip(s, w): c.move_to(X, y); c.text_path(k); X += q
    if outline: c.set_line_width(outline); c.set_line_join(1); c.stroke()
    else: c.fill()
def rgba(a): o = a[..., [2, 1, 0, 3]].copy(); o[..., 3] = 255; return o
