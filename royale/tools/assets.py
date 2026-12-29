"""Pictures of the battle royale, all made here: surfaces (from pc/tools/telas.py) and the atlas of the interface (letters + icons).  python3 royale/tools/assets.py"""
import math, os, sys, numpy as np, cv2, cairocffi as ca
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = H + '/../..'; sys.path.insert(0, R + '/pc/tools'); O = H + '/../assets'; os.makedirs(O + '/textures', exist_ok=True)
HD = os.environ.get('NX_2K'); K2 = 2 if HD else 1      # tools/pack2k.py: everything drawn again at twice the size, kept as pictures in this folder, for phones with ASTC
def ktx(name, rgb, srgb=True, alpha=None):
    """A picture of the GPU's own format (ETC2, 4 or 8 bits a pixel) with its smaller copies. rgb: 0..255 as it is seen, or a normal map."""
    if HD:
        p = np.clip(rgb, 0, 255); p = p if alpha is None else np.dstack([p, np.clip(alpha, 0, 255)]); p = (p.astype('f4') + .5).astype('u1'); [os.remove(q) for q in (f'{HD}/{name}.c.png', f'{HD}/{name}.n.png') if os.path.exists(q)]; cv2.imwrite(f'{HD}/{name}.{"c" if srgb else "n"}.png', p[..., [2, 1, 0] + [3] * (alpha is not None)], [16, 1]); return
    import etcpak, struct
    a = rgb.astype('f4') / 255; lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) if srgb else a * 2 - 1; al = None if alpha is None else alpha.astype('f4') / 255; L = []; h, w = a.shape[:2]
    while True:
        c = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-6) ** (1 / 2.4) - .055) if srgb else lin / np.maximum(np.linalg.norm(lin, axis=2, keepdims=True), 1e-4) * .5 + .5
        px = np.dstack([c, np.ones(c.shape[:2]) if al is None else al]); H, W = px.shape[:2]; px = np.pad(px, ((0, -H % 4), (0, -W % 4), (0, 0)), mode='edge'); raw = (np.clip(px, 0, 1) * 255 + .5).astype('u1'); raw = np.ascontiguousarray(raw)
        L.append((etcpak.compress_etc2_rgb if al is None else etcpak.compress_etc2_rgba)(raw.tobytes(), raw.shape[1], raw.shape[0]))
        if max(H, W) == 1: break
        k = (max(1, W // 2), max(1, H // 2)); lin = cv2.resize(lin.astype('f4'), k, interpolation=cv2.INTER_AREA).reshape(k[1], k[0], 3); al = al if al is None else cv2.resize(al.astype('f4'), k, interpolation=cv2.INTER_AREA).reshape(k[1], k[0])
    gl = 0x9274 if al is None else 0x9278
    with open(f'{O}/textures/{name}.ktx', 'wb') as f:
        f.write(b'\xabKTX 11\xbb\r\n\x1a\n' + struct.pack('<13I', 0x04030201, 0, 1, 0, gl, 0x1907 if al is None else 0x1908, w, h, 0, 0, 1, len(L), 0))
        for b in L: f.write(struct.pack('<I', len(b)) + b + b'\0' * (-len(b) % 4))
def leaves():      # from the pictures of the park
    for n in ('hojas_fresno', 'hojas_jacaranda', 'hojas_platano'):
        p = f'{O}/textures/{n}.png'
        if os.path.exists(p): a = cv2.imread(p, -1); ktx(n, a[..., 2::-1], True, a[..., 3]); os.remove(p)
    p = f'{O}/textures/corteza.jpg'
    if os.path.exists(p): ktx('corteza', cv2.imread(p)[..., ::-1]); os.remove(p)
def surfaces():
    import telas; T = telas.telas()
    for n in ('hormigon', 'chapa', 'madera', 'asfalto', 'revoque', 'vereda', 'acero'):
        A, B = T[n]; rgb = (A[..., :3] / 255.) ** (1 / .74); rgb = np.clip(rgb * dict(hormigon=1.5, asfalto=2.1, vereda=1.35).get(n, 1.), 0, 1); s = np.where(rgb < .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)
        ktx(n, s * 255)
        x, y = B[..., 0] / 127.5 - 1, B[..., 1] / 127.5 - 1; z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1)); ktx(n + '_n', (np.dstack([x, y, z]) * .5 + .5) * 255, False)
def island():
    """Brick, roof tile, cloth, parquet; the four grains of the land; branches of the pine, the palm and the bush."""
    import telas; rng = np.random.default_rng(5); N = 1024 * K2; yy, xx = np.mgrid[0:N, 0:N].astype('f4') / N; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def out(n, c, h, k=2.2):
        h = cv2.GaussianBlur(np.tile(h.astype('f4'), (3, 3)), (0, 0), 1.)[N:2 * N, N:2 * N]; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / 512 * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / 512 * k; l = np.sqrt(gx * gx + gy * gy + 1)
        ktx(n, np.clip(c, 0, 1) * 255); ktx(n + '_n', (np.dstack([-gx / l, gy / l, 1 / l]) * .5 + .5) * 255, False)
    f = lambda *a, **k: telas.fbm(*a, **k)[::telas.N // N, ::telas.N // N] if telas.N > N else telas.fbm(*a, **k); n1, n2 = f(301, 1, 200, 1.4), f(302, 30, 500, .6)
    v = yy * 20; r = np.floor(v); u = xx * 6 + (r % 2) * .5; q = np.floor(u) % 6; e = np.minimum(np.minimum(u % 1, 1 - u % 1) * 3.3, np.minimum(v % 1, 1 - v % 1)); k = ss(.05, .12, e); tone = rng.random((20, 6))[r.astype(int), q.astype(int)]; b = np.array([.60, .29, .21]) * (.74 + .5 * tone)[..., None]; b = b * (1 + .10 * n2 + .05 * n1)[..., None]; out('ladrillo', b * k[..., None] + np.array([.62, .58, .53]) * (1 + .06 * n2)[..., None] * (1 - k)[..., None], k * .9 + .1 * n2, 1.6)
    st = f(304, 1, 12, 1.2); dr = np.clip(f(305, 2, 300, 1.1, ax=1., ay=.05), 0, 3); out('estuco', np.array([.80, .79, .77]) * (1 + .012 * n1 + .03 * n2 + .010 * st - .018 * dr)[..., None], .5 + .16 * n2 + .05 * n1, .28)
    v = yy * 6; r = np.floor(v); u = xx * 10; w = np.abs(u % 1 - .5) * 2; h = np.sqrt(np.clip(1 - w * w, 0, 1)) * .8 + (v % 1) * .7; tone = rng.random((6, 10))[r.astype(int), np.floor(u).astype(int) % 10]; sh = (.55 + .45 * np.sqrt(np.clip(1 - w ** 4, 0, 1))) * (.62 + .38 * ss(0, .16, v % 1)); out('teja', np.array([.78, .74, .70]) * ((.8 + .3 * tone) * sh * (1 + .08 * n1 + .05 * n2))[..., None], h, 1.4)
    we = np.sin(xx * 128 * math.pi) * np.sin(yy * 128 * math.pi); out('tela', np.full((N, N, 3), .78) * (1 + .07 * we + .06 * n1)[..., None], .5 + .3 * we, .5)
    v = yy * 8; r = np.floor(v); u = xx * 2 + rng.random(8)[r.astype(int)]; q = np.floor(u).astype(int) % 3; e = np.minimum(np.minimum(u % 1, 1 - u % 1) * 4, np.minimum(v % 1, 1 - v % 1)); tone = rng.random((8, 3))[r.astype(int), q]; g = f(303, 2, 500, .9, ax=1., ay=.06).T if False else f(303, 2, 500, .9, ax=.06, ay=1.); out('parquet', np.array([.62, .45, .30]) * ((.78 + .36 * tone) * (1 + .10 * g) * (.45 + .55 * ss(.0, .035, e)))[..., None], ss(0, .04, e), .8)
    from scipy.spatial import cKDTree
    def stones(seed, n, lo, hi):
        lo, hi = lo * K2, hi * K2   # pebbles with light from one side, on a soft floor
        r = np.random.default_rng(seed); a = np.zeros((N, N), 'f4'); m = np.zeros((N, N), 'f4')
        for _ in range(n):
            x, y, s, k = r.random() * N, r.random() * N, r.uniform(lo, hi) * r.random() ** .5 + 2, r.uniform(.75, 1.3); q = int(s * 1.6) + 2; X, Y = np.meshgrid(np.arange(-q, q + 1), np.arange(-q, q + 1)); an = r.random() * 3.14; u, v = X * np.cos(an) + Y * np.sin(an), (Y * np.cos(an) - X * np.sin(an)) * r.uniform(1.1, 1.7); d = np.sqrt(u * u + v * v) / s; c = np.clip((1 - d) * s * .5, 0, 1); sh = np.clip(1.05 + (-X * .7 - Y * .7) / s * .5, .4, 1.5) * k; iy, ix = np.ix_((np.arange(-q, q + 1) + int(y)) % N, (np.arange(-q, q + 1) + int(x)) % N); sd = np.clip(1 - np.hypot(X - s * .35, Y - s * .35) / (s * 1.25), 0, 1) * .5; a[iy, ix] = a[iy, ix] * (1 - c) + sh * c; m[iy, ix] = np.maximum(m[iy, ix] * 1., c); 
        return a, m
    f1, f2, f3 = f(310, 2, 60, 1.6), f(311, 8, 200, 1.2), f(312, 60, 512, .4); sa, sm = stones(9, 900, 2.5, 11)
    sb, sn = stones(10, 5200, 1.2, 4.5); earth = 1 + .05 * f1 + .07 * f2 + .085 * f3; earth = earth * (1 - sn) + sn * (sb * 1.10); earth = earth * (1 - sm) + sm * (sa * 1.12); con = 1 + .05 * f(313, 2, 80, 1.5) + .05 * f3 + .03 * f2
    P = lambda n: (lambda a: (lambda l: l / cv2.GaussianBlur(np.tile(l, (3, 3)), (0, 0), 90 * K2)[N:2 * N, N:2 * N])((a.astype('f4') / 255) ** 2.2 @ np.array([.11, .59, .30], 'f4')))(cv2.imread(f'{R}/assets/textures/terrain/proc_{n}_{K2}k.jpg'))
    A = telas.telas()['asfalto'][0][..., :3].astype('f4').mean(2); A = cv2.resize(A, (N, N)); A = (A / 255) ** 2.2; A /= cv2.GaussianBlur(np.tile(A, (3, 3)), (0, 0), 90 * K2)[N:2 * N, N:2 * N]; g = [np.clip(.5 * (1 + (x - 1) * k), 0, 1) for x, k in ((cv2.GaussianBlur(np.tile(P('grass'), (3, 3)), (0, 0), 1.1)[N:2 * N, N:2 * N], .72), (earth, .95), (cv2.GaussianBlur(np.tile(P('rock'), (3, 3)), (0, 0), 1.3)[N:2 * N, N:2 * N], .75), (.5 * con + .5 * cv2.GaussianBlur(np.tile(A, (3, 3)), (0, 0), 1.)[N:2 * N, N:2 * N], .7))]
    cv2.imwrite((HD + '/suelo.c.png') if HD else O + '/textures/suelo.png', (np.dstack([g[2], g[1], g[0], g[3]]).astype('f4') * 255).round().astype('u1'))
    if HD: return      # the leaves come from arte/arboles.py
    def sheet(n, w, h, draw):
        z = 2; s = ca.ImageSurface(ca.FORMAT_ARGB32, w * z, h * z); c = ca.Context(s); c.scale(z, z); c.set_line_cap(1); draw(c); a = np.frombuffer(s.get_data(), 'u1').reshape(h * z, w * z, 4).astype('f4'); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); al = a[..., 3:] / 255; col = np.where(al > .02, a[..., :3] / np.maximum(al, .02), 0); m = (al > .3).astype('f4'); t, wt = col * m, m[..., 0]
        for _ in range(7): B = cv2.GaussianBlur(t, (0, 0), 3); Wt = cv2.GaussianBlur(wt, (0, 0), 3); hole = wt < .5; t[hole] = (B / np.maximum(Wt, 1e-4)[..., None])[hole] * (Wt[hole] > 1e-4)[..., None]; wt = np.maximum(wt, (Wt > 1e-4).astype('f4'))
        ktx(n, np.clip(t, 0, 255)[..., ::-1], True, a[..., 3])
    def spray(c, x, y, a, l, w, hue=0.):   # a twig with needles
        for i in range(int(l * 1.5)):
            t = i / (l * 1.5); px, py = x + math.cos(a) * l * t, y + math.sin(a) * l * t; k = w * (1.05 - t) ** .5
            for sgn in (-1, 1):
                g = rng.uniform(.55, 1.05); c.set_source_rgb(.17 * g + hue, .30 * g + hue, .16 * g); c.set_line_width(rng.uniform(1.1, 2.)); b = a + sgn * rng.uniform(.55, 1.0); c.move_to(px, py); c.line_to(px + math.cos(b) * k * rng.uniform(.6, 1), py + math.sin(b) * k * rng.uniform(.6, 1)); c.stroke()
        c.set_source_rgb(.24, .17, .11); c.set_line_width(2.2); c.move_to(x, y); c.line_to(x + math.cos(a) * l * .9, y + math.sin(a) * l * .9); c.stroke()
    def pine(c):   # left half: a branch that grows to the right; right half: the whole tree
        for i in range(9): t = i / 9; [spray(c, 6 + 200 * t, 128, s * (.75 - .25 * t), 104 * (1 - t) ** .8 + 14, 15) for s in (-1, 1)]
        spray(c, 4, 128, 0, 244, 20)
        c.set_source_rgb(.22, .16, .11); c.set_line_width(7); c.move_to(384, 254); c.line_to(384, 30); c.stroke()
        for i in range(24):
            t = i / 24; y = 226 - 212 * t; w = 104 * (1 - t) ** .9 + 7
            for s in (-1, 1): [spray(c, 384, y + rng.uniform(-4, 4), math.pi / 2 - s * rng.uniform(1.05, 1.5), w * rng.uniform(.55, 1), 13) for _ in range(4)]
    def palm(c):   # a frond from left to right
        for i in range(58):
            t = i / 58; x = 8 + 480 * t; l = 62 * math.sin(math.pi * min(1, .12 + t * .92)) ** .7 + 6
            for s in (-1, 1): g = rng.uniform(.6, 1.05); c.set_source_rgb(.30 * g, .42 * g, .16 * g); c.set_line_width(4.6); c.move_to(x, 64); c.line_to(x + l * .75, 64 + s * l * .92); c.stroke()
        c.set_source_rgb(.46, .44, .22); c.set_line_width(5); c.move_to(2, 64); c.line_to(490, 64); c.stroke()
    def tuft(c):   # tall grass
        for i in range(210): x = 128 + rng.normal(0, 52); h = rng.uniform(70, 225) * math.exp(-((x - 128) / 92) ** 2); g = rng.uniform(.6, 1.1); c.set_source_rgb(.42 * g, .47 * g, .20 * g); c.set_line_width(rng.uniform(1.6, 3.2)); c.move_to(x, 256); b = rng.uniform(-34, 34); c.curve_to(x, 256 - h * .5, x + b * .4, 256 - h * .8, x + b, 256 - h); c.stroke()
    sheet('hojas_pino', 512, 256, pine); sheet('hojas_palma', 512, 128, palm)
    r = cv2.imread(f'{R}/assets/textures/terrain/proc_rock_1k.jpg'); ktx('roca', r[..., ::-1])
# ---------------------------------------------------------------- atlas: 1024 x 512, ink only
W, HH, PX = 1024, 1040, 44
def icon(draw, n=96):
    a = np.zeros((n, n), 'u1'); s = ca.ImageSurface.create_for_data(memoryview(np.zeros((n, n, 4), 'u1')).cast('B'), ca.FORMAT_ARGB32, n, n); c = ca.Context(s); c.scale(n / 96, n / 96); c.set_source_rgba(1, 1, 1, 1); c.set_line_cap(1); c.set_line_join(1); draw(c); s.flush(); return np.frombuffer(s.get_data(), 'u1').reshape(n, n, 4)[..., 3].copy()
def limb(c, w, *p):
    c.set_line_width(w); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.stroke()
def head(c, x, y, r=8.5): c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def jump(c): head(c, 52, 15); limb(c, 12, (50, 32), (46, 52)); limb(c, 8, (49, 32), (66, 22)); limb(c, 8, (49, 33), (32, 28)); limb(c, 9, (46, 52), (62, 60), (57, 75)); limb(c, 9, (46, 52), (36, 66), (22, 66)); limb(c, 5, (34, 88), (62, 88))
def crouch(c): head(c, 58, 24); limb(c, 13, (52, 40), (38, 58)); limb(c, 8, (52, 42), (64, 56), (74, 50)); limb(c, 10, (38, 60), (60, 62), (56, 84), (66, 84)); limb(c, 9, (38, 60), (36, 74), (22, 84))
def prone(c): head(c, 76, 44); limb(c, 13, (62, 56), (40, 63)); limb(c, 8, (62, 57), (70, 69), (84, 66)); limb(c, 9, (40, 64), (24, 67), (9, 66)); limb(c, 5, (8, 80), (88, 80))
def stand(c): head(c, 48, 16); limb(c, 14, (48, 34), (48, 54)); limb(c, 7, (40, 34), (33, 56)); limb(c, 7, (56, 34), (63, 56)); limb(c, 9, (45, 56), (42, 86)); limb(c, 9, (51, 56), (54, 86))
def run(c): head(c, 60, 15); limb(c, 12, (54, 31), (44, 51)); limb(c, 8, (54, 32), (66, 44), (78, 38)); limb(c, 8, (52, 32), (36, 34), (30, 46)); limb(c, 9, (44, 52), (60, 62), (54, 82)); limb(c, 9, (44, 52), (36, 68), (18, 70))
def again(c): c.set_line_width(9); c.arc(48, 50, 27, -.9, 4.1); c.stroke(); c.move_to(56, 8); c.line_to(82, 24); c.line_to(56, 38); c.close_path(); c.fill()
def heart(c): c.move_to(48, 82); c.curve_to(6, 52, 12, 18, 34, 18); c.curve_to(43, 18, 48, 27, 48, 31); c.curve_to(48, 27, 53, 18, 62, 18); c.curve_to(84, 18, 90, 52, 48, 82); c.fill()
def bolt(c): [c.line_to(*p) for p in ((56, 8), (24, 54), (45, 54), (38, 88), (72, 40), (51, 40))]; c.close_path(); c.fill()
def mark(c): c.move_to(48, 90); c.curve_to(40, 74, 20, 58, 20, 38); c.arc(48, 38, 28, math.pi, 0); c.curve_to(76, 58, 56, 74, 48, 90); c.arc(48, 38, 11, 0, 2 * math.pi); c.set_fill_rule(1); c.fill()
def shot(c): c.translate(48, 48); c.rotate(.785); c.move_to(-9, 30); c.line_to(-9, -8); c.curve_to(-9, -22, -4, -30, 0, -36); c.curve_to(4, -30, 9, -22, 9, -8); c.line_to(9, 30); c.close_path(); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); c.rectangle(-12, 13, 24, 4); c.fill()
def aim(c): c.set_line_width(6); c.arc(48, 48, 24, 0, 2 * math.pi); c.stroke(); [limb(c, 6, (48 + a * 16, 48 + b * 16), (48 + a * 38, 48 + b * 38)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; c.arc(48, 48, 4, 0, 2 * math.pi); c.fill()
def reload(c): [((c.arc(48, 48, 28, a + .35, a + 2.45), c.set_line_width(9), c.stroke()), (c.save(), c.translate(48 + 28 * math.cos(a + 2.6), 48 + 28 * math.sin(a + 2.6)), c.rotate(a + 2.6 + math.pi / 2), c.move_to(14, 0), c.line_to(-8, -15), c.line_to(-8, 15), c.close_path(), c.fill(), c.restore())) for a in (0, math.pi)]
def nade(c): c.arc(44, 58, 25, 0, 2 * math.pi); c.fill(); c.rectangle(34, 22, 20, 14); c.fill(); limb(c, 6, (52, 22), (72, 30), (76, 50)); c.set_operator(ca.OPERATOR_CLEAR); limb(c, 3.5, (20, 52), (68, 52)); limb(c, 3.5, (20, 66), (68, 66))
def heal(c): c.rectangle(38, 14, 20, 68); c.fill(); c.rectangle(14, 38, 68, 20); c.fill()
def bag(c): c.move_to(20, 84); c.line_to(20, 46); c.curve_to(20, 26, 32, 20, 48, 20); c.curve_to(64, 20, 76, 26, 76, 46); c.line_to(76, 84); c.close_path(); c.fill(); c.set_line_width(6); c.arc(48, 20, 11, math.pi, 0); c.stroke(); c.set_operator(ca.OPERATOR_CLEAR); limb(c, 4, (30, 58), (66, 58)); limb(c, 4, (30, 58), (30, 76), (66, 76), (66, 58))
def take(c): limb(c, 9, (48, 16), (48, 52)); c.move_to(28, 44); c.line_to(48, 68); c.line_to(68, 44); c.close_path(); c.fill(); limb(c, 9, (18, 66), (18, 82), (78, 82), (78, 66))
def knife(c): [(c.arc(30 + 13 * k, 40, 8.5, math.pi, 0), c.line_to(38.5 + 13 * k, 58), c.line_to(21.5 + 13 * k, 58), c.close_path(), c.fill()) for k in range(4)]; c.rectangle(22, 60, 47, 14); c.fill(); limb(c, 11, (30, 62), (54, 62)); c.rectangle(29, 74, 34, 14); c.fill()      # a fist: bare hands
def arrow(c): c.move_to(48, 8); c.line_to(80, 84); c.line_to(48, 68); c.line_to(16, 84); c.close_path(); c.fill()
def chart(c): c.move_to(10, 24); c.line_to(35, 14); c.line_to(61, 24); c.line_to(86, 14); c.line_to(86, 72); c.line_to(61, 82); c.line_to(35, 72); c.line_to(10, 82); c.close_path(); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); limb(c, 4, (35, 18), (35, 70)); limb(c, 4, (61, 26), (61, 78))
def chute(c): c.move_to(8, 46); c.curve_to(12, 8, 84, 8, 88, 46); c.curve_to(76, 38, 68, 38, 61, 46); c.curve_to(54, 38, 42, 38, 35, 46); c.curve_to(28, 38, 20, 38, 8, 46); c.fill(); [limb(c, 3.5, (x, 46), (48, 74)) for x in (10, 35, 61, 86)]; head(c, 48, 76, 7); limb(c, 8, (48, 84), (48, 90))
def people(c): head(c, 48, 26, 12); c.move_to(24, 78); c.curve_to(24, 50, 34, 44, 48, 44); c.curve_to(62, 44, 72, 50, 72, 78); c.close_path(); c.fill()
def clock(c): c.set_line_width(8); c.arc(48, 48, 32, 0, 2 * math.pi); c.stroke(); limb(c, 7, (48, 28), (48, 50), (62, 58))
def skull(c): c.arc(48, 40, 27, 0, 2 * math.pi); c.fill(); c.rectangle(33, 58, 30, 22); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); c.arc(37, 43, 7.5, 0, 2 * math.pi); c.fill(); c.arc(59, 43, 7.5, 0, 2 * math.pi); c.fill(); limb(c, 4, (43, 70), (43, 82)); limb(c, 4, (53, 70), (53, 82)); c.move_to(48, 51); c.line_to(43, 59); c.line_to(53, 59); c.close_path(); c.fill()
def shop(c): limb(c, 7, (8, 18), (20, 18), (32, 60), (74, 60)); c.move_to(24, 28); c.line_to(88, 28); c.line_to(78, 54); c.line_to(31, 54); c.close_path(); c.fill(); head(c, 38, 76, 7.5); head(c, 68, 76, 7.5)
def list(c): c.rectangle(18, 14, 60, 72); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); [(limb(c, 5, (28, y), (33, y + 5), (41, y - 5)), limb(c, 5, (48, y), (68, y))) for y in (32, 50, 68)]; c.set_operator(ca.OPERATOR_OVER)
def gear(c): c.translate(48, 48); [(c.rectangle(-8, -42, 16, 20), c.fill(), c.rotate(math.pi / 4)) for _ in range(8)]; c.arc(0, 0, 29, 0, 2 * math.pi); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); c.arc(0, 0, 12, 0, 2 * math.pi); c.fill(); c.set_operator(ca.OPERATOR_OVER)
def coin(c): [c.line_to(48 + 40 * math.sin(k * math.pi / 3), 48 - 40 * math.cos(k * math.pi / 3)) for k in range(6)]; c.close_path(); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); c.set_line_width(4); [c.line_to(48 + 31 * math.sin(k * math.pi / 3), 48 - 31 * math.cos(k * math.pi / 3)) for k in range(6)]; c.close_path(); c.stroke(); limb(c, 9, (40, 30), (40, 64), (60, 64)); c.set_operator(ca.OPERATOR_OVER)
def vault(c): c.rectangle(12, 34, 72, 48); c.fill(); c.move_to(18, 28); c.line_to(28, 14); c.line_to(68, 14); c.line_to(78, 28); c.close_path(); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); c.rectangle(38, 44, 20, 14); c.fill(); c.set_operator(ca.OPERATOR_OVER)
def trophy(c): c.move_to(28, 12); c.line_to(68, 12); c.curve_to(68, 42, 62, 54, 48, 56); c.curve_to(34, 54, 28, 42, 28, 12); c.fill(); c.rectangle(44, 54, 8, 16); c.fill(); c.rectangle(30, 70, 36, 12); c.fill(); c.set_line_width(6); c.arc(27, 26, 12, math.pi * .5, math.pi * 1.5); c.stroke(); c.arc(69, 26, 12, -math.pi * .5, math.pi * .5); c.stroke()
def tick(c): limb(c, 13, (18, 50), (40, 72), (80, 26))
ICONS = dict(jump=jump, crouch=crouch, prone=prone, stand=stand, run=run, again=again, heart=heart, bolt=bolt, mark=mark, shot=shot, aim=aim, reload=reload, nade=nade, heal=heal, bag=bag, take=take, knife=knife, plane=arrow, map=chart, chute=chute, people=people, clock=clock, skull=skull, shop=shop, list=list, gear=gear, coin=coin, vault=vault, trophy=trophy, tick=tick)
AW, AH = 336, 112
def arms():      # side views of our own arms (armas.bin): white, with the joints of the pieces drawn in
    import struct
    b = open(O + '/models/armas3d.bin', 'rb').read(); o = 8; out = []; K = 4
    for n in range(7):
        nv, ni = struct.unpack_from('<II', b, o); o += 8; v = np.frombuffer(b, '<f4', nv * 8, o).reshape(-1, 8); o += nv * 32; i = np.frombuffer(b, '<u4', ni, o).reshape(-1, 3); o += ni * 4
        p = v[:, :3]; lo, hi = p.min(0), p.max(0); k = min((AW - 10) / (hi[2] - lo[2]), (AH - 10) / (hi[1] - lo[1])) * K; X = (p[:, 2] - (lo[2] + hi[2]) / 2) * k + AW * K / 2; Y = AH * K / 2 - (p[:, 1] - (lo[1] + hi[1]) / 2) * k
        D = np.full((AH * K, AW * K), 9., 'f4'); S = np.zeros((AH * K, AW * K), 'f4'); t = i[np.argsort(-p[i, 0].mean(1))]      # far pieces first
        for f in t:
            q = np.round(np.stack([X[f], Y[f]], 1) * 16).astype('i4'); cv2.fillConvexPoly(D, q, float(p[f, 0].mean()), shift=4); cv2.fillConvexPoly(S, q, float(abs(v[f, 3].mean())), shift=4)
        ink = (D < 5).astype('f4'); e = np.zeros_like(D); d = np.where(D < 5, D, 0)
        for ax in (0, 1): g = np.abs(np.roll(d, 2, ax) - np.roll(d, -2, ax)) > .0035; e = np.maximum(e, g & (cv2.erode(ink, np.ones((9, 9))) > 0))
        a = ink * (.80 + .20 * S) * (1 - .72 * cv2.GaussianBlur(e.astype('f4'), (0, 0), 1.6)); out.append((cv2.resize(a, (AW, AH), interpolation=cv2.INTER_AREA) * 255).clip(0, 255).astype('u1'))
    return out
def title():      # the name of the game, cut from the picture of the way in (tools/arte): letters and red apart
    a = cv2.imread(H + '/arte/carga.png')[14:334, 60:856].astype('f4'); b, g, r = a[..., 0], a[..., 1], a[..., 2]; Y, X = np.mgrid[:a.shape[0], :a.shape[1]].astype('f4')
    lo, hi = a.min(2), a.max(2); near = cv2.GaussianBlur((np.clip((r - np.maximum(g, b) - 60) / 60, 0, 1) + (hi < 40)).astype('f4'), (0, 0), 22); white = np.clip((lo - 70) / 90, 0, 1) * np.clip(1 - (hi - lo - 40) / 40, 0, 1) * np.clip(near * 5 - .7, 0, 1); white *= .62 + .38 * lo / 255
    up = np.array([[18, 262], [175, 34], [330, 82], [500, 28], [742, 72], [742, 150], [640, 190], [470, 205], [300, 218], [18, 278]], 'i4'); m = np.zeros(a.shape[:2], 'u1'); cv2.fillPoly(m, [up], 1); white *= cv2.GaussianBlur(m.astype('f4'), (0, 0), 2)
    red = np.clip((r - np.maximum(g, b) * 1.15 - 55) / 90, 0, 1) * (.55 + .45 * r / 255); w = 500; h = round(w * a.shape[0] / a.shape[1]); f = lambda q: (cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA) * 255).clip(0, 255).astype('u1'); return f(white), f(red), 0
def atlas():
    F = ImageFont.truetype(R + '/platform/android/app/src/main/res/font/rajdhani_bold.ttf', PX); im = Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im); x, y, L = 2, 2, 56; out = []
    for ch in [chr(c) for c in range(33, 127)] + [*'áéíóúüñÁÉÍÓÚÑ¡¿·']:
        w = math.ceil(F.getlength(ch)) + 4
        if x + w > W: x, y = 2, y + L + 2
        d.text((x + 2, y + 40), ch, font=F, fill=255, anchor='ls'); out.append((ord(ch), x, y, w, F.getlength(ch))); x += w + 2
    A = np.array(im); y += L + 6; x = 2; ic = []
    for n, f in ICONS.items():
        if x + 100 > W: x, y = 2, y + 100
        A[y:y + 96, x:x + 96] = icon(f); ic.append((n, x, y)); x += 100
    y += 100; x = 2; ar = []
    for a in arms():
        if x + AW > W: x, y = 2, y + AH + 2
        A[y:y + AH, x:x + AW] = a; ar.append((x, y)); x += AW + 2
    y += AH + 6; tw, th, tx = title(); assert y + th.shape[0] <= HH, y; A[y:y + tw.shape[0], 4:4 + tw.shape[1]] = tw; A[y:y + th.shape[0], 8 + tw.shape[1]:8 + 2 * tw.shape[1]] = th
    cv2.imwrite(O + '/textures/ui.png', A)
    with open(H + '/../src/atlas.inc', 'w') as f:
        f.write('// made by royale/tools/assets.py\nstruct Glyph { uint32_t code; float x, y, w, advance; };\ninline constexpr float kAtlasW=%d, kAtlasH=%d, kGlyphH=%d, kGlyphPx=%d, kGlyphBase=40, kSpace=%.2ff, kIconPx=96;\n' % (W, HH, L, PX, F.getlength(' ')))
        f.write('inline constexpr Glyph kGlyphs[]={' + ','.join('{%d,%d,%d,%d,%.2ff}' % g for g in out) + '};\nenum class Icon { ' + ', '.join(n.capitalize() for n, *_ in ic) + ' };\ninline constexpr float kIcons[][2]={' + ','.join('{%d,%d}' % (a, b) for _, a, b in ic) + '};\ninline constexpr float kArmW=%d, kArmH=%d, kArmAt[][2]={' % (AW, AH) + ','.join('{%d,%d}' % q for q in ar) + '};      // side views, in the order of rules/Items.cs\ninline constexpr float kTitleX=4, kTitleY=%d, kTitleW=%d, kTitleH=%d;      // the name of the game: letters, and beside them its red\n' % (y, tw.shape[1], tw.shape[0]))
if __name__ == '__main__': only = set(sys.argv[1:]); [f() for n, f in (('telas', surfaces), ('isla', island), ('hojas', leaves), ('ui', atlas)) if not only or n in only]; os.system(f'du -sh {O}')
