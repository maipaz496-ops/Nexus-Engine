"""Plants of the ground (grass, flowers, fern) and the stencils of walls and containers.  python3 royale/tools/arte/plantas.py"""
import math, os, sys, numpy as np, cv2, cairocffi as ca
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/..'); import assets; r = np.random.default_rng(21); OUT = []
K = 4 if assets.HD else 1
def sheet(n, w, h, draw, z=3):
    w *= K; h *= K; s = ca.ImageSurface(ca.FORMAT_ARGB32, w * z, h * z); c = ca.Context(s); c.scale(z * K, z * K); c.set_line_cap(1); draw(c); a = np.frombuffer(s.get_data(), 'u1').reshape(h * z, w * z, 4).astype('f4'); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); al = a[..., 3:] / 255; t = np.where(al > .02, a[..., :3] / np.maximum(al, .02), 0) * (al > .3); wt = (al[..., 0] > .3).astype('f4')
    for _ in range(8): B, W = cv2.GaussianBlur(t, (0, 0), 3 * K), cv2.GaussianBlur(wt, (0, 0), 3 * K); hole = wt < .5; t[hole] = (B / np.maximum(W, 1e-4)[..., None])[hole] * (W[hole] > 1e-4)[..., None]; wt = np.maximum(wt, (W > 1e-4).astype('f4'))
    t[wt < .5] = t[wt > .5].mean(0); a[..., 3] *= np.clip((h - 1 - np.arange(h)) / h / .02, 0, 1)[:, None] ** .5 if n.startswith('hojas') else 1; assets.ktx(n, np.clip(t, 0, 255)[..., ::-1], True, a[..., 3]); OUT.append(np.where(a[..., 3:] > 90, t, 40))
def blade(c, x, h, b, w, col):      # one leaf of grass: wide foot, bent tip, a lighter rib
    for k, s in ((1, 1.), (.4, 1.22)): c.set_source_rgb(*[min(1, q * s) for q in col]); c.move_to(x - w * k, 256); c.curve_to(x - w * k * .8, 256 - h * .5, x + b * .35, 256 - h * .8, x + b, 256 - h); c.curve_to(x + b * .4 + w * k, 256 - h * .75, x + w * k, 256 - h * .45, x + w * k, 256); c.fill()
def grass(c, n=120, top=235):
    for i in range(n): t = i / n; x = 128 + r.normal(0, 46); h = r.uniform(.42, 1) * top * math.exp(-((x - 128) / 105) ** 2); g = .50 + .55 * t + r.uniform(-.08, .08); d = r.random() < .12; blade(c, x, h, r.normal(0, 26) + (x - 128) * .28, r.uniform(1.8, 3.6), (.44 * g, .42 * g, .20 * g) if d else (.27 * g, .43 * g, .13 * g))
def meadow(c, n=340):      # two tufts of a meadow, 256 wide each, loose at the foot and at the sides: fine blades of every height, dark below and light where the sun reaches, seed heads here and there
    for i in range(n):
        t = i / n; side = i % 2; mid = 128 + 256 * side; o = float(np.clip(r.normal(0, .40), -.95, .95)); x = mid + o * 104; foot = 256 - abs(r.normal(0, 7)) - 16 * abs(o) * r.random(); h = r.uniform(.40, 1.) * (150 if r.random() < .75 else 215) * (1 - .55 * abs(o) ** 1.6); g = .50 + .50 * t + r.uniform(-.09, .09); q = r.random(); col = (.50, .47, .24) if q < .10 else (.40, .49, .19) if q < .34 else (.30, .45, .15); b = (r.normal(0, .20) + o * .42) * h; b = float(np.clip(x + b, mid - 122, mid + 122) - x); w = r.uniform(1.5, 2.8)
        for k, m in ((1, 1.), (.4, 1.18)):
            p = ca.LinearGradient(0, foot, 0, foot - h); p.add_color_stop_rgb(0, *[min(1, v * g * m * .80) for v in col]); p.add_color_stop_rgb(1, *[min(1, v * g * m * 1.18) for v in col]); c.set_source(p); c.move_to(x - w * k * .5, foot); c.curve_to(x - w * k, foot - h * .5, x + b * .3, foot - h * .82, x + b, foot - h); c.curve_to(x + b * .35 + w * k, foot - h * .78, x + w * k, foot - h * .45, x + w * k * .5, foot); c.fill()
        if h > 150 and q > .72: c.set_source_rgb(.62 * g, .54 * g, .30 * g); [(c.arc(x + b * (1 - j * .045), foot - h + j * 3.6, 1.9 + .25 * j * (6 - j) * .5, 0, 6.3), c.fill()) for j in range(6)]
def flowers(c):
    grass(c, 70, 150)
    for i in range(17):
        x = 128 + r.normal(0, 52); h = r.uniform(90, 215); b = r.normal(0, 16); c.set_source_rgb(.20, .33, .11); c.set_line_width(1.8); c.move_to(x, 256); c.curve_to(x, 256 - h * .5, x + b * .3, 256 - h * .8, x + b, 256 - h); c.stroke(); col = [(.95, .93, .88), (.96, .78, .18), (.86, .22, .18), (.62, .38, .80)][i % 4]; R = r.uniform(5, 8.5); a0 = r.uniform(0, 6)
        for k in range(7): a = a0 + k * .8976; c.set_source_rgb(*[q * r.uniform(.82, 1) for q in col]); c.save(); c.translate(x + b + math.cos(a) * R * .62, 256 - h + math.sin(a) * R * .50); c.rotate(a); c.scale(R * .62, R * .34); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
        c.set_source_rgb(.85, .60, .12); c.arc(x + b, 256 - h, R * .30, 0, 6.3); c.fill()
def fern(c):
    for f in range(9):
        a = -math.pi / 2 + (f - 4) * .33 + r.normal(0, .05); L = r.uniform(150, 215) * (1 - .05 * abs(f - 4)); x, y = 128., 252.; g = r.uniform(.62, 1.05); n = 30
        for i in range(n):
            t = i / n; q = a + (f - 4) * .17 * t * 2.2; nx, ny = x + math.cos(q) * L / n, y + math.sin(q) * L / n; c.set_source_rgb(.20 * g, .28 * g, .10 * g); c.set_line_width(2.4 * (1 - t) + .6); c.move_to(x, y); c.line_to(nx, ny); c.stroke(); w = 34 * math.sin(math.pi * min(1, .10 + t * .92)) ** .8 * (1 - t * .35)
            for s in (-1, 1): e = q + s * 1.15; c.set_source_rgb(.21 * g * (1 + .2 * t), .42 * g * (1 + .15 * t), .12 * g); c.move_to(x, y); c.curve_to(x + math.cos(e - s * .25) * w * .5, y + math.sin(e - s * .25) * w * .5, x + math.cos(e) * w * .8, y + math.sin(e) * w * .8, x + math.cos(e) * w, y + math.sin(e) * w); c.curve_to(x + math.cos(e + s * .3) * w * .6, y + math.sin(e + s * .3) * w * .6, x + math.cos(q) * 4, y + math.sin(q) * 4, x, y); c.fill()
            x, y = nx, ny
sheet('hojas_pasto', 512, 256, meadow); sheet('hojas_flores', 256, 256, flowers); sheet('hojas_helecho', 256, 256, fern)
# stencils, white on nothing, eaten by the weather: 1024 x 512. Rows of 128: three carriers and a warning, 512 wide; then sector, load, numbers; then stripes
Q = assets.K2; Z = 2 * Q; im = Image.new('L', (1024 * Z, 512 * Z)); d = ImageDraw.Draw(im); F = D + '/../../android/app/src/main/res/font/rajdhani_bold.ttf'
def word(s, x, y, w, h, size=.92, slant=0):
    f = ImageFont.truetype(F, int(h * Z * size)); b = d.textbbox((0, 0), s, font=f); f = ImageFont.truetype(F, int(h * Z * size * min(1, w * Z * .94 / (b[2] - b[0])))); p = Image.new('L', (w * Z, h * Z)); ImageDraw.Draw(p).text((w * Z / 2, h * Z / 2), s, font=f, fill=255, anchor='mm'); p = p.transform(p.size, Image.AFFINE, (1, slant, -slant * h * Z / 2, 0, 1, 0)) if slant else p; im.paste(p, (x * Z, y * Z))
word('AUSTRAL', 0, 0, 512, 128, 1.05); word('CÓNDOR', 512, 0, 512, 128, 1.05, .22); word('MARLÍN', 0, 128, 512, 128, 1.05); word('PELIGRO', 512, 128, 512, 128, 1.); word('SECTOR 7', 0, 256, 512, 128, .95); word('CARGA MÁX 24 T', 512, 256, 512, 64, .95); word('NO ESTACIONAR', 512, 320, 512, 64, .95)
for i, s in enumerate(('01', '04', '07', '12')): word(s, i * 128, 384, 128, 128, 1.05)
for i in range(-2, 18): x = 512 + i * 32; d.polygon([(max(512, x) * Z, 512 * Z), (min(1024, max(512, x + 16)) * Z, 512 * Z), (min(1024, max(512, x + 16 + 40)) * Z, 448 * Z), (min(1024, max(512, x + 40)) * Z, 448 * Z)], fill=255)
d.polygon([(560 * Z, 440 * Z), (512 * Z, 440 * Z), (512 * Z, 440 * Z)], fill=0); a = np.asarray(im.resize((1024 * Q, 512 * Q), Image.LANCZOS)).astype('f4') / 255
def noise(h, w, s): return cv2.resize(r.normal(size=(h // s + 2, w // s + 2)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC)
n = noise(512 * Q, 1024 * Q, 26 * Q) + .8 * noise(512 * Q, 1024 * Q, 9 * Q) + .6 * noise(512 * Q, 1024 * Q, 3 * Q) + (.35 * noise(1024, 2048, 2) if Q > 1 else 0); a *= np.clip(1.0 - (n - 1.35) * 2.2, 0, 1); assets.ktx('marcas', np.full((512 * Q, 1024 * Q, 3), 232, 'u1') + 0 * a[..., None], True, a * 255)
cv2.imwrite('/tmp/plantas.jpg', np.vstack([np.hstack([cv2.resize(o.astype('f4'), (341, 341)) for o in OUT])[:, :1023], cv2.resize(cv2.cvtColor(a * 255, cv2.COLOR_GRAY2BGR), (1023, 512))]))
