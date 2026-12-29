"""The signs of Neon City, all invented: one picture of 1024 x 1024 (cells in src/street.cpp).  python3 royale/tools/arte/carteles.py"""
import math, os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/..'); F = D + '/../../android/app/src/main/res/font/rajdhani_bold.ttf'; Q = 2 if os.environ.get('NX_2K') else 1; Z = 2 * Q; im = Image.new('RGB', (1024 * Z, 1024 * Z)); r = np.random.default_rng(4)
def text(d, s, x, y, h, col, w=None, anchor='mm'):
    f = ImageFont.truetype(F, h)
    if w: b = d.textbbox((0, 0), s, font=f); f = ImageFont.truetype(F, int(h * min(1, w / (b[2] - b[0]))))
    d.text((x, y), s, font=f, fill=col, anchor=anchor)
def glow(p, fn, k=9): a = Image.new('RGB', p.size); fn(ImageDraw.Draw(a)); b = a.filter(ImageFilter.GaussianBlur(k * Z)); A = np.asarray(p, 'f4') + np.asarray(b, 'f4') * 1.1; q = Image.fromarray(np.clip(A, 0, 255).astype('u1')); fn(ImageDraw.Draw(q)); return q
def worn(p, n=.10): a = np.asarray(p, 'f4'); h, w = a.shape[:2]; m = cv2.resize(r.normal(size=(h // 110 + 2, w // 110 + 2)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); y = np.linspace(0, 1, h)[:, None]; return Image.fromarray(np.clip(a * (1 + n * m - .12 * y)[..., None], 0, 255).astype('u1'))
def cell(x, y, w, h, bg, fn, neon=False, frame=None):
    p = Image.new('RGB', (w * Z, h * Z), bg); d = ImageDraw.Draw(p)
    if frame: d.rectangle((3 * Z, 3 * Z, (w - 4) * Z, (h - 4) * Z), outline=frame, width=3 * Z)
    p = glow(p, lambda d: fn(d, w * Z, h * Z)) if neon else (fn(d, w * Z, h * Z), p)[1]; im.paste(worn(p, .05 if neon else .07), (x * Z, y * Z))
def shop(name, sub, col, col2):
    def f(d, w, h): text(d, name, w / 2, h * (.42 if sub else .5), int(h * .74), col, w * .88); sub and text(d, sub, w / 2, h * .82, int(h * .26), col2, w * .8)
    return f
def moon(d, w, h): d.ellipse((w * .05, h * .16, w * .05 + h * .66, h * .82), fill=(235, 70, 52)); text(d, 'CAFÉ LUNA', w * .60, h * .42, int(h * .68), (255, 236, 210), w * .68); text(d, 'cafetería · medialunas', w * .60, h * .80, int(h * .26), (240, 190, 150), w * .6)
def cross(d, w, h): c, q = (60, 235, 120), h * .11; x = w * .11; d.rectangle((x - q, h * .5 - 3 * q, x + q, h * .5 + 3 * q), fill=c); d.rectangle((x - 3 * q, h * .5 - q, x + 3 * q, h * .5 + q), fill=c); text(d, 'FARMACIA SUR', w * .60, h * .5, int(h * .66), (225, 255, 235), w * .70)
L = [((58, 24, 20), moon, 0, None), ((14, 60, 38), cross, 0, (60, 235, 120)), ((214, 160, 36), shop('MERCADO 24', 'frutas · bebidas · pan', (42, 26, 12), (96, 40, 20)), 0, (120, 60, 20)), ((14, 8, 30), shop('ARCADE PÍXEL', '', (255, 70, 200), 0), 1, (60, 220, 255)),
     ((24, 40, 74), shop('HOTEL AURORA', 'habitaciones por día', (255, 226, 160), (170, 196, 236)), 0, (255, 226, 160)), ((150, 26, 24), shop('PIZZERÍA NONNO', 'al molde y a la piedra', (255, 244, 224), (255, 210, 120)), 0, None), ((22, 24, 28), shop('TALLER NORTE', 'gomería · frenos · luces', (255, 150, 30), (210, 210, 210)), 0, (255, 150, 30)), ((8, 22, 26), shop('RADIO 2027', '', (80, 240, 255), 0), 1, (255, 70, 90)),
     ((236, 232, 222), shop('LIBRERÍA SOL', 'usados y nuevos', (30, 70, 110), (190, 60, 40)), 0, (30, 70, 110)), ((20, 14, 16), shop('BARBERÍA ROJA', '', (255, 80, 70), 0), 1, (240, 240, 240))]
for i, (bg, fn, n, fr) in enumerate(L): cell(i % 2 * 512, i // 2 * 128, 512, 128, bg, fn, bool(n), fr)
def tall(s, c, edge):
    def f(d, w, h): d.rounded_rectangle((8 * Z, 8 * Z, w - 9 * Z, h - 9 * Z), 14 * Z, outline=edge, width=4 * Z); n = len(s); [text(d, k, w / 2, h * (.10 + .80 * (i + .5) / n), int(h * .80 / n * 1.12), c) for i, k in enumerate(s)]
    return f
for i, (s, c, e) in enumerate([('HOTEL', (255, 214, 120), (255, 90, 70)), ('NEÓN', (90, 245, 255), (255, 70, 210)), ('BAR 27', (255, 80, 200), (90, 230, 255)), ('CINE', (255, 236, 200), (255, 60, 60))]): cell(i * 128, 640, 128, 384, (12, 10, 18), tall(s, c, e), True)
def poster(d, w, h):      # the board of the game itself: a red moon over the black skyline
    for y in range(int(h)): t = y / h; d.line((0, y, w, y), fill=(int(40 + 150 * t), int(10 + 34 * t), int(34 + 20 * t)))
    d.ellipse((w * .56, h * .10, w * .56 + h * .82, h * .92), fill=(226, 44, 34)); x = 0
    while x < w: b = r.uniform(.05, .13) * w * .5; t = h * r.uniform(.52, .82); d.rectangle((x, t, x + b, h), fill=(16, 8, 16)); x += b
    text(d, 'LOODLINE', w * .33, h * .30, int(h * .36), (250, 246, 240), w * .56); text(d, '2027', w * .33, h * .56, int(h * .26), (255, 70, 56)); text(d, 'EL ÚLTIMO EN PIE', w * .5, h * .90, int(h * .11), (240, 210, 190))
cell(512, 640, 512, 256, 0, poster)
def spray(d, w, h):
    for c, k in (((30, 26, 30), 12), ((245, 90, 150), 0)): text(d, 'ZONA ROJA', w * .5 + k, h * .52 + k, int(h * .84), c, w * .92)
    [d.ellipse((x, y, x + s, y + s), fill=(80, 220, 235)) for x, y, s in zip(r.uniform(0, w, 26), r.uniform(0, h, 26), r.uniform(3, 14, 26))]
cell(512, 896, 512, 128, (122, 118, 112), spray)
import assets; a = np.asarray(im.resize((1024 * Q, 1024 * Q), Image.LANCZOS)); assets.ktx('carteles', a); cv2.imwrite('/tmp/carteles.jpg', a[..., ::-1])
