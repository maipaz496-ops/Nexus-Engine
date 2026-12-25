#!/usr/bin/env python3
"""The first street of the new city: a narrow one, at night, after the rain. calle.py <out.nxs>"""
import sys, os, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from nxs import *; import telas as T_
pi = math.pi; S = Scene(); R = np.random.default_rng(2099); U = lambda a, b: float(R.uniform(a, b)); P = lambda *q: np.array(q, float); HW = 4.7; CU = 2.75                                     # half the width between fronts, half the road
# ---------------------------------------------------------------- materials
for k, (A, B) in T_.telas().items(): S.material(k, A=A, B=B, size=dict(asfalto=3, vereda=2, hormigon=4, azulejo=1, azulejo2=1, chapa=2, oxido=2, acero=1, persiana=1.28, revoque=3, madera=1.2, tela=.6, carton=.8, bolsa=.7)[k], flags=WET if k in ('asfalto', 'vereda') else 0, bump=1.)
tx = lambda n: (S.mat[S.name[n]])
def like(new, of, rough=1., base=(1, 1, 1), metal=0., size=None, flags=None):
    b = bytearray(S.mat[S.name[of]]); struct.pack_into('<4f', b, 0, *base, 0); struct.pack_into('<2f', b, 32, rough, metal); size and struct.pack_into('<f', b, 44, 1 / size); S.name[new] = len(S.mat); f = S.flags[S.name[of]] if flags is None else flags; struct.pack_into('<I', b, 60, f); S.mat.append(bytes(b)); S.flags.append(f)
b_ = bytearray(S.mat[S.name['acero']]); struct.pack_into('<f', b_, 36, 1.); S.mat[S.name['acero']] = bytes(b_); like('cromo', 'acero', .25, (.9, .9, .92), 1.); like('laton', 'acero', .7, (.95, .62, .26), 1.); b_ = bytearray(S.mat[S.name['oxido']]); struct.pack_into('<f', b_, 36, .5); S.mat[S.name['oxido']] = bytes(b_); like('techo', 'hormigon', 1., (.5, .5, .52), flags=WET)
S.material('negro', (.012, .012, .014), .45); S.material('goma', (.015, .015, .016), .8); S.material('cable', (.012, .012, .013), .55); S.material('plastico', (.5, .5, .5), .38); S.material('vidrio', (.93, .96, .97), .03, flags=GLASS); S.material('botella', (.05, .16, .07), .06); S.material('hoja', (.05, .13, .035), .55); S.material('papel', (.75, .72, .66), .9); S.material('comida', (.62, .30, .10), .6); S.material('blanco', (.72, .72, .70), .5)
L_ = dict(calida=((1, .62, .30), 70), blanca=((1, .93, .84), 24), fria=((.70, .87, 1), 30), rosa=((1, .10, .42), 30), cian=((.08, .72, 1), 26), rojo=((1, .055, .03), 26), verde=((.12, 1, .42), 18), violeta=((.42, .14, 1), 32), ambar=((1, .48, .09), 60), led=((.2, .9, .7), 6), farolito=((1, .20, .06), 9))
for k, (c, p) in L_.items(): S.material('l_' + k, (.02, .02, .02), .5, emit=c, power=p * 2.6)
CJ = 'Noto Sans CJK JP'; W_ = (1, 1, 1)
def cartel(name, w, h, fn, power=9., bg=(.01, .01, .014), rough=.25): a, s, c = T_.cuadro(w, h, bg); fn(c, w, h); s.flush(); S.material(name, (.02, .02, .02), rough, emit=(1, 1, 1), power=power * 1.2, E=T_.rgba(a), size=1.); return name
def borde(c, w, h, col, t=10, r=0): c.set_source_rgb(*col); c.set_line_width(t); c.rectangle(t, t, w - 2 * t, h - 2 * t); c.stroke()
RO, CI, AM, VE, VI, BL = (1, .12, .38), (.15, .85, 1), (1, .62, .14), (.18, 1, .45), (.55, .28, 1), (1, .97, .92)
cartel('c_fideos', 512, 1536, lambda c, w, h: (borde(c, w, h, RO, 14), T_.letras(c, 'らーめん', w / 2, 330, 300, AM, CJ, True, vertical=True, step=.98), T_.letras(c, '24H', w / 2, 1440, 130, BL, 'Rajdhani', True)), 9)
cartel('c_bar', 512, 1024, lambda c, w, h: (borde(c, w, h, VI, 12), T_.letras(c, 'NOCHE', w / 2, 190, 118, RO, 'Rajdhani', True, 6), T_.letras(c, 'ÁCIDA', w / 2, 310, 118, CI, 'Rajdhani', True, 6), c.set_source_rgb(*RO), c.set_line_width(16), c.move_to(130, 470), c.line_to(382, 470), c.line_to(256, 640), c.close_path(), c.stroke(), c.move_to(256, 640), c.line_to(256, 850), c.stroke(), c.move_to(170, 860), c.line_to(342, 860), c.stroke(), c.set_source_rgb(*VE), c.arc(330, 430, 34, 0, 7), c.fill()), 12)
cartel('c_farmacia', 512, 512, lambda c, w, h: (c.set_source_rgb(*VE), c.rectangle(196, 50, 120, 412), c.fill(), c.rectangle(50, 196, 412, 120), c.fill()), 7, (0, .02, .008))
cartel('c_tienda', 2048, 256, lambda c, w, h: (c.set_source_rgb(.03, .30, .42), c.rectangle(0, 0, w, h), c.fill(), c.set_source_rgb(1, .55, .1), c.rectangle(0, 196, w, 24), c.fill(), T_.letras(c, 'ÓRBITA MARKET', 760, 158, 128, W_, 'Michroma', tr=6), T_.letras(c, '24', 1800, 172, 160, (1, .9, .3), 'Rajdhani', True)), 2.4)
cartel('c_taller', 1024, 256, lambda c, w, h: (borde(c, w, h, AM, 10), T_.letras(c, 'TALLER KRONOS', w / 2, 158, 92, AM, 'Rajdhani', True, 10)), 8)
cartel('c_hotel', 384, 1536, lambda c, w, h: (borde(c, w, h, CI, 12), T_.letras(c, 'HOTEL', w / 2, 250, 230, CI, 'Rajdhani', True, vertical=True, step=1.05), T_.letras(c, '空室', w / 2, 1450, 110, RO, CJ, True)), 11)
cartel('c_karaoke', 1024, 384, lambda c, w, h: (T_.letras(c, 'KARAOKE', w / 2, 200, 190, RO, 'Rajdhani', True, 14, outline=9), T_.letras(c, 'カラオケ  3º PISO', w / 2, 330, 84, CI, CJ, True)), 13)
cartel('c_menu', 1024, 256, lambda c, w, h: (c.set_source_rgb(.55, .40, .22), c.rectangle(0, 0, w, h), c.fill(), [(T_.letras(c, a, 24 + i * 204, 90, 46, (.16, .03, .02), CJ, True, al='l'), T_.letras(c, b, 24 + i * 204, 190, 60, (.10, .02, .02), 'Rajdhani', True, al='l')) for i, (a, b) in enumerate((('味噌', '200'), ('醤油', '220'), ('辛口', '300'), ('餃子', '100'), ('酒', '150')))]), 2.6)
cartel('c_flecha', 512, 256, lambda c, w, h: (c.set_source_rgb(*AM), c.set_line_width(26), c.move_to(60, 128), c.line_to(400, 128), c.stroke(), c.move_to(300, 40), c.line_to(430, 128), c.line_to(300, 216), c.stroke()), 14)
def maquina(c, w, h):
    r = np.random.default_rng(5); c.set_source_rgb(.62, .80, .95); c.rectangle(0, 0, w, h); c.fill()
    for j in range(4):
        for i in range(7): c.set_source_rgb(*np.clip(r.random(3) * 1.1, .05, 1)); x, y = 22 + i * 69, 40 + j * 150; c.rectangle(x, y + 18, 46, 100); c.fill(); c.rectangle(x + 12, y, 22, 24); c.fill(); c.set_source_rgb(1, 1, 1); c.rectangle(x + 5, y + 50, 36, 26); c.fill()
        c.set_source_rgb(.1, .1, .12); c.rectangle(0, 40 + j * 150 + 122, w, 14); c.fill()
cartel('c_maquina', 512, 640, maquina, 2.6)
def ventanas(c, w, h):
    r = np.random.default_rng(8)
    for j in range(64):
        for i in range(32):
            if r.random() < .42: k = [(1, .72, .42), (.75, .88, 1), (1, .92, .8), (1, .35, .55), (.4, .9, 1)][int(r.choice(5, p=[.45, .25, .2, .05, .05]))]; v = r.uniform(.15, 1); c.set_source_rgb(*(q * v for q in k)); c.rectangle(i * 16 + 3, j * 16 + 4, 10, 8); c.fill()
cartel('c_torre', 512, 1024, ventanas, 3.4, (.004, .005, .008))
def anuncio(c, w, h):
    import cairocffi as ca; g = ca.LinearGradient(0, 0, 0, h); [g.add_color_stop_rgb(*q) for q in ((0, .05, .02, .16), (.5, .75, .10, .42), (.75, 1, .45, .20), (1, .06, .03, .12))]; c.set_source(g); c.paint(); c.set_source_rgb(1, .85, .45); c.arc(w / 2, h * .52, 250, 0, 7); c.fill(); c.set_source_rgb(.10, .02, .12)
    for i in range(9): c.rectangle(0, h * .52 + i * 28 - 10, w, 5 + i * 1.6); c.fill()
    [(c.rectangle(x, h * .78 - q, 60, q + 400), c.fill()) for x, q in zip(range(0, w, 64), (90, 210, 140, 300, 180, 250, 120, 330, 200, 150, 270, 100, 220, 170, 290, 130))]; T_.letras(c, 'BLOODLINE', w / 2, 210, 120, W_, 'Michroma', tr=8); T_.letras(c, '2099', w / 2, h - 110, 130, RO, 'Michroma', tr=30)
cartel('c_anuncio', 1024, 1536, anuncio, 3.2)
def afiches():
    a, s, c = T_.cuadro(1024, 1024, (.3, .28, .25)); r = np.random.default_rng(3)
    for i, (t, b, f, q) in enumerate((('SE ALQUILA', (.85, .8, .3), (.1, .1, .1), 'cápsula 2 m²'), ('BUSCAMOS', (.8, .15, .12), (1, 1, 1), 'mensajeros nocturnos'), ('VOTÁ', (.12, .3, .5), (1, .9, .7), 'nadie lo va a contar'), ('RUIDO', (.05, .05, .06), (.3, 1, .5), 'viernes · subsuelo'), ('PERDIDO', (.88, .86, .8), (.1, .1, .1), 'dron gris, responde a Tito'), ('NEÓN', (.5, .1, .55), (1, .8, .3), 'se repara en el día'))):
        x, y = i % 3 * 341, i // 3 * 512; c.set_source_rgb(*b); c.rectangle(x + 6, y + 6, 329, 500); c.fill(); T_.letras(c, t, x + 170, y + 130, 64 if len(t) < 7 else 50, f, 'Rajdhani', True); T_.letras(c, q, x + 170, y + 440, 27, f, 'Rajdhani', False); c.set_source_rgb(*f); c.set_line_width(10); [(c.move_to(x + 60 + k * 26, y + 190 + r.integers(150)), c.line_to(x + 60 + k * 26, y + 370)) for k in range(9)]; c.stroke()
    s.flush(); o = a[..., [2, 1, 0, 3]].copy(); n = T_.fbm(4, 2, 300, 1.2); o[..., :3] = np.clip(o[..., :3] * (.82 + .08 * n)[..., None], 0, 255); o[..., 3] = 215; return o
S.material('afiches', (1, 1, 1), 1., A=afiches(), size=1.)
# ---------------------------------------------------------------- parts (front looks to +z, x to the right)
def picture(m, mat, x0, x1, y0, y1, z, uv=(0, 0, 1, 1)): a, b, c, d = uv; m.quad(mat, [P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)], np.array([(a, d), (c, d), (c, b), (a, b)], float))
def wall(m, mat, x0, x1, y0, y1, holes, z=0., t=.22, tint=None, step=1.6):
    """a wall with openings: pieces between them, and the thickness inside; dirty near the ground and under the sills"""
    X = sorted({x0, x1, *[v for h in holes for v in h[:2]]}); Y = sorted({y0, y1, *[v for h in holes for v in h[2:4]]}); keep = m.tint; m.tint = tint or m.tint; d = lambda y: float(np.clip(.75 * math.exp(-(y - 0) / .8) + .10, 0, 1))
    for a, b in zip(X, X[1:]):
        for c, e in zip(Y, Y[1:]):
            if any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (c + e) / 2 <= h[3] for h in holes): continue
            n = max(1, int((e - c) / step)) if c < 3 else 1; q = np.linspace(c, e, n + 1); [m.quad(mat, [P(a, u, z), P(b, u, z), P(b, v, z), P(a, v, z)], None, [d(u), d(u), d(v), d(v)], MS.get(mat, 1.)) for u, v in zip(q, q[1:])]
    for a, b, c, e in [h[:4] for h in holes]: s = MS.get(mat, 1.); m.quad(mat, [P(a, c, z - t), P(a, c, z), P(a, e, z), P(a, e, z - t)][::-1], None, [.4] * 4, s); m.quad(mat, [P(b, c, z), P(b, c, z - t), P(b, e, z - t), P(b, e, z)][::-1], None, [.4] * 4, s); m.quad(mat, [P(a, e, z - t), P(a, e, z), P(b, e, z), P(b, e, z - t)][::-1], None, [.3] * 4, s); c > .05 and m.quad(mat, [P(a, c, z), P(a, c, z - t), P(b, c, z - t), P(b, c, z)][::-1], None, [.6] * 4, s)
    m.tint = keep
MS = {}                                                                     # uv come in metres; the material knows its size
def slack(a, b, sag, n=10): a, b = np.array(a, float), np.array(b, float); return [a + (b - a) * t - P(0, sag * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, n)]
def room(m, x0, x1, y0, y1, z, depth, lit, r):
    """what is behind a window"""
    c = [(.55, .42, .30), (.32, .38, .42), (.52, .50, .44), (.45, .22, .20), (.25, .34, .30)][int(r.integers(5))]; k = m.tint; m.tint = c; a, b, f, t = x0 - .5, x1 + .5, y0 - .8, y1 + .35; z1 = z - depth; m.quad('revoque', [P(a, f, z1), P(b, f, z1), P(b, t, z1), P(a, t, z1)]); m.quad('revoque', [P(a, f, z), P(a, f, z1), P(a, t, z1), P(a, t, z)]); m.quad('revoque', [P(b, f, z1), P(b, f, z), P(b, t, z), P(b, t, z1)]); m.tint = (.6, .6, .58); m.quad('revoque', [P(a, t, z1), P(b, t, z1), P(b, t, z), P(a, t, z)]); m.tint = (.5, .35, .25); m.quad('madera', [P(a, f, z), P(b, f, z), P(b, f, z1), P(a, f, z1)]); m.tint = (1, 1, 1)
    if lit: x = r.uniform(x0 + .2, x1 - .2); m.box(lit, x - .22, x + .22, t - .05, t - .01, z1 * .5 + z * .5 - .22, z1 * .5 + z * .5 + .22, 'xXzZy')
    for _ in range(3): x = r.uniform(a + .2, b - .6); h = r.uniform(.6, 2.1); m.tint = tuple(r.uniform(.1, .6, 3)); m.box('madera' if r.random() < .5 else 'chapa', x, x + r.uniform(.3, .8), f, f + h, z1, z1 + .4, 'xXYZ')
    m.tint = k
def curtain(m, x0, x1, y0, y1, z, r, col): n = max(8, int((x1 - x0) * 14)); X = np.linspace(x0, x1, n); k = m.tint; m.tint = col; G = [[P(x, y, z + .035 * math.sin(i * 1.9 + r.uniform(-.3, .3))) for i, x in enumerate(X)] for y in (y0, y1)]; m.sheet('tela', G); m.tint = k
def window(m, x, y, w, h, r, z=0., lit=None, depth=2.4):
    f = .05; za = z - .13; k = m.tint; m.tint = [(.08, .085, .09), (.30, .31, .32), (.12, .20, .20)][int(r.integers(3))]; [m.box('chapa', *q, za - .03, za + .03) for q in ((x, x + f, y, y + h), (x + w - f, x + w, y, y + h), (x + f, x + w - f, y, y + f), (x + f, x + w - f, y + h - f, y + h), (x + w / 2 - .025, x + w / 2 + .025, y + f, y + h - f))]; m.tint = k; m.quad('vidrio', [P(x, y, za), P(x + w, y, za), P(x + w, y + h, za), P(x, y + h, za)]); room(m, x, x + w, y, y + h, z - .22, depth, lit, r)
    if r.random() < .6: c = tuple(np.array([(.7, .62, .5), (.55, .16, .14), (.2, .32, .42), (.6, .6, .62)][int(r.integers(4))])); s = r.random(); a, b = (x, x + w * r.uniform(.25, .6)) if s < .5 else (x + w * r.uniform(.4, .75), x + w); curtain(m, a, b, y - .05, y + h, za - .12, r, c)
    m.box('hormigon', x - .08, x + w + .08, y - .09, y, z - .02, z + .10, 'xXyYZ', dirt=(.6, .2))
def ac(m, x, y, z, r, w=.82, h=.58):
    with m.at(x, y, z):
        k = m.tint; g = r.uniform(.45, .8); m.tint = (g, g, g * .95); m.box('chapa', 0, w, 0, h, .06, .40, bevel=.02, dirt=(.5, .15)); m.tint = (1, 1, 1); c = P(w * .62, h / 2, .402); rr = h * .40; m.box('negro', w * .62 - rr, w * .62 + rr, h / 2 - rr, h / 2 + rr, .396, .401, 'Z')
        for q in (.34, .62, .9, 1.02): m.tube('chapa', [c + rr * q * P(math.cos(t), math.sin(t), 0) for t in np.arange(20) * pi / 10], .006, 4, False, closed=True)
        [m.tube('chapa', [c + P(math.cos(t), math.sin(t), 0) * rr * .2, c + P(math.cos(t), math.sin(t), 0) * rr], .004, 3, False) for t in np.arange(8) * pi / 4]; a0 = r.uniform(0, 2); [m.quad('goma', [c + P(math.cos(a0 + t) * rr * .2, math.sin(a0 + t) * rr * .2, -.004), c + P(math.cos(a0 + t) * rr * .85, math.sin(a0 + t) * rr * .85, -.004), c + P(math.cos(a0 + t + .7) * rr * .85, math.sin(a0 + t + .7) * rr * .85, -.003), c + P(math.cos(a0 + t + .5) * rr * .2, math.sin(a0 + t + .5) * rr * .2, -.003)]) for t in np.arange(4) * pi / 2]
        [m.box('oxido', q, q + .035, -.05, 0, 0, .42) for q in (.12, w - .16)]; [m.tube('oxido', [P(q + .017, -.32, .0), P(q + .017, -.03, .38)], .012, 5) for q in (.12, w - .16)]; m.tint = k; m.tube('tela', [P(w - .08, .12, .38), P(w + .06, .10, .30), P(w + .10, -.3, .06), P(w + .10, -r.uniform(1.2, 2.6), .05)], .022, 6)
def railing(m, x0, x1, y, z, h=1.0, sides=0.): [m.tube('chapa', [P(x0, y + q, z), P(x1, y + q, z)], .02 if q == h else .012, 6, dirt=.3) for q in (h, .12)]; [m.tube('chapa', [P(x, y, z), P(x, y + h, z)], .009, 5, False) for x in np.arange(x0, x1 + .01, .12)]; sides and [m.tube('chapa', [P(x, y + q, 0), P(x, y + q, z)], .015, 5) for x in (x0, x1) for q in (h, .5, .12)]
def plant(m, x, y, z, r, s=1.):
    with m.at(x, y, z, scale=s):
        k = m.tint; m.tint = (.5, .25, .16); m.lathe('hormigon', [(.09, 0), (.13, .22), (.145, .22), (.145, .25), (.12, .25), (.11, .21), (.0, .20)], 12); m.tint = k
        for _ in range(26): a = r.uniform(0, 2 * pi); l = r.uniform(.2, .5); d = P(math.cos(a), 0, math.sin(a)); sd = P(-d[2], 0, d[0]) * r.uniform(.02, .035); b = P(0, .2, 0); G = [[b + d * l * t * .8 + P(0, l * (1.5 * t - 1.1 * t * t), 0) + sd * q * math.sin(pi * min(1, t + .12)) for q in (-1, 1)] for t in np.linspace(0, 1, 5)]; m.sheet('hoja', G, both=True)
def balcony(m, x0, x1, y, r, deep=.95):
    m.box('hormigon', x0, x1, y - .16, y, 0, deep, 'xXyYZ', dirt=(.7, .2)); m.tint = [(.10, .11, .12), (.35, .30, .26), (.10, .20, .22)][int(r.integers(3))]; railing(m, x0 + .04, x1 - .04, y, deep - .05, 1., 1); m.tint = (1, 1, 1)
    if r.random() < .5: [plant(m, x0 + .2 + i * .34, y, deep - .25, r, r.uniform(.7, 1.2)) for i in range(int(r.integers(1, 4)))]
    if r.random() < .55:                                                    # washing on a line
        ya = y + 2.05; m.tube('cable', slack((x0 + .1, ya, deep - .3), (x1 - .1, ya, deep - .3), .06), .004, 4, False); x = x0 + .25
        while x < x1 - .6: w, h = r.uniform(.3, .6), r.uniform(.45, .85); curtain(m, x, x + w, ya - h - .04, ya - .03, deep - .3, r, tuple(r.uniform(.15, .8, 3))); x += w + r.uniform(.05, .3)
    if r.random() < .5: m.tint = tuple(r.uniform(.2, .6, 3)); m.box('carton' if r.random() < .5 else 'plastico', x1 - .55, x1 - .15, y, y + .35, .1, .45, bevel=.01); m.tint = (1, 1, 1)
def blade(m, x, y, mat, w, h, col, z=.25):
    """a sign that stands out from the wall, two faces"""
    t = .11; [m.tube('oxido', [P(x, y + q, 0), P(x, y + q, z + .1)], .025, 6) for q in (h * .15, h * .85)]; m.tint = (.09, .09, .10); m.box('chapa', x - t, x + t, y, y + h, z, z + w, bevel=.02); m.tint = (1, 1, 1); e = .05; g = lambda s: [P(x + s * (t + .004), y + e, z + (e if s < 0 else w - e)), P(x + s * (t + .004), y + e, z + (w - e if s < 0 else e)), P(x + s * (t + .004), y + h - e, z + (w - e if s < 0 else e)), P(x + s * (t + .004), y + h - e, z + (e if s < 0 else w - e))]; uv = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float); m.quad(mat, g(1), uv); m.quad(mat, g(-1), uv); col and m.tube(col, [P(x, y - .03, z), P(x, y - .03, z + w + .03), P(x, y + h + .03, z + w + .03), P(x, y + h + .03, z)], .018, 6)
def pipes(m, x, y0, y1, r, n=2):
    for i in range(n): q = x + i * .14; rr = r.choice([.028, .04, .055]); m.tint = tuple(r.uniform(.15, .5) * np.array([1, .97, .92])); m.tube(['chapa', 'oxido'][int(r.random() < .35)], [P(q, y0, .08), P(q, y1, .08)], rr, 8, dirt=.35); [m.tube('oxido', [P(q, y, .08), P(q, y + .05, .08)], rr + .012, 8) for y in np.arange(y0 + .6, y1, 2.2)]
    m.tint = (1, 1, 1)
def cornice(m, x0, x1, y, mat='hormigon'): m.box(mat, x0, x1, y - .18, y + .08, 0, .22, 'xXyYZ', dirt=(.8, .3))
def building(W, floors, mat, tint, seed, front, bal=.45, hgt=3.3, lit=.55, y1=3.7, lean=0):
    """W wide; front(m, r) furnishes the ground floor and returns its openings"""
    r = np.random.default_rng(seed); m = Mesh(); H = y1 + floors * hgt; m.tint = (1, 1, 1); holes = front(m, r, W, y1); wall(m, mat, 0, W, 0, y1, holes, tint=tint); cornice(m, 0, W, y1); n = max(2, round(W / 2.9)); b = W / n; lamps_ = ['l_calida'] * 5 + ['l_blanca'] * 3 + ['l_fria'] * 2 + ['l_rosa'] * (1 if seed % 2 else 0)
    for f in range(floors):
        y = y1 + f * hgt + .15; H_ = []; deep = r.random() < bal
        for i in range(n):
            w = r.choice([1.3, 1.6, 1.9]); x = i * b + (b - w) / 2; bal_ = deep and r.random() < .85; h = 2.15 if bal_ else 1.45; yy = y + (.05 if bal_ else .85); H_.append((x, x + w, yy, yy + h)); window(m, x, yy, w, h, r, lit=lamps_[int(r.integers(len(lamps_)))] if r.random() < lit else None)
            if bal_: balcony(m, i * b + .12, (i + 1) * b - .12, y, r)
            elif r.random() < .5: ac(m, x + r.uniform(-.1, w - .7), yy - .72, .0, r)
        wall(m, mat, 0, W, y - .15, y + hgt - .15, H_, tint=tint); f % 2 and cornice(m, 0, W, y + hgt - .15)
    [pipes(m, x, .1, H, r, int(r.integers(1, 4))) for x in (.12, W - .45)]
    for _ in range(3): x = r.uniform(.5, W - .5); y = r.uniform(3.6, H - 1); m.tube('cable', [P(x + .01 * math.sin(k), y - k * .8, .03) for k in range(int(r.integers(3, 8)))], .008, 5, False)
    for e in (0, W): a = [P(e, 0, 0), P(e, 0, -7), P(e, H, -7), P(e, H, 0)]; m.tint = tint; m.quad(mat, a[::-1] if e == 0 else a, None, [.5, .5, .1, .1])
    m.quad('techo', [P(0, H, 0), P(W, H, 0), P(W, H, -7), P(0, H, -7)]); m.tint = (1, 1, 1); m.box('hormigon', 0, W, H, H + .7, -.18, 0, 'xXYzZ', dirt=(.5, .3)); [ac(m, x, H, -r.uniform(1, 3), r, 1.2, .9) for x in np.arange(1, W - 1.5, 2.6)]; m.tube('oxido', [P(W * .3, H, -2), P(W * .3, H + 3.2, -2)], .03, 6); return m
def place(m, side, z0, W):
    M = np.eye(4); a = pi / 2 if side < 0 else -pi / 2; M[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]; M[:3, 3] = (side * HW, SID, z0 if side < 0 else z0 - W); S.put(m, [M])
SID = .15
def solid(x0, x1, z0, z1, h=30., y=0.): S.boxes.append((x0, x1, y, h, z0, z1))
# ---------------------------------------------------------------- ground floors
def bulb_row(m, x0, x1, y, z, mat, n):
    m.tube('cable', [P(x0, y + .16, z), P(x1, y + .16, z)], .008, 4, False)
    for x in np.linspace(x0 + .3, x1 - .3, n):
        with m.at(x, y - .30, z): m.lathe(mat, [(.05, 0), (.13, .05), (.17, .15), (.17, .24), (.13, .35), (.05, .40)], 14); [m.lathe('negro', [(.055, a), (.055, a + .03)], 10) for a in (-.02, .39)]; [m.lathe('negro', [(q, a), (q, a + .004)], 14) for q, a in ((.146, .09), (.174, .15), (.176, .20), (.174, .25), (.15, .31))]; m.tube('cable', [P(0, .42, 0), P(0, .48, 0)], .005, 4, False)
def ramen(m, r, W, y1):
    x0, x1, t = .7, W - .9, 2.75; D = 3.2; k = m.tint
    m.quad('azulejo2', [P(x0, 0, -D), P(x1, 0, -D), P(x1, 3, -D), P(x0, 3, -D)]); m.quad('azulejo2', [P(x0, 0, 0), P(x0, 0, -D), P(x0, 3, -D), P(x0, 3, 0)]); m.quad('madera', [P(x1, 0, -D), P(x1, 0, 0), P(x1, 3, 0), P(x1, 3, -D)]); m.quad('revoque', [P(x0, 3, -D), P(x1, 3, -D), P(x1, 3, 0), P(x0, 3, 0)]); m.quad('vereda', [P(x0, .01, 0), P(x1, .01, 0), P(x1, .01, -D), P(x0, .01, -D)])
    m.box('madera', x0, x1, .0, 1.0, -.75, -.60, 'zZ', dirt=(.6, .1)); m.box('madera', x0, x1, 1.0, 1.06, -.86, -.28, bevel=.015); m.box('acero', x0, x1, .85, .90, -2.9, -1.9, bevel=.01); m.box('chapa', x0, x1, 0, .85, -2.85, -1.95, 'Z', dirt=(.5, .2)); m.box('acero', x0 + .3, x1 - .8, 2.05, 2.55, -D + .02, -1.8, 'xXZzy'); picture(m, 'c_menu', x0 + .2, x1 - .2, 2.58, 2.96, -.55)
    for i in range(4): x = x0 + .55 + i * 1.05; z = -2.4;  m.st.append(m.st[-1] @ np.array([[1, 0, 0, x], [0, 1, 0, .90], [0, 0, 1, z], [0, 0, 0, 1.]])); m.lathe('cromo', [(.0, 0), (.24, 0), (.25, .03), (.25, .34), (.265, .35), (.24, .36), (.235, .30), (.0, .29)], 20); [m.tube('acero', [P(s * .25, .28, 0), P(s * .32, .28, .0)], .012, 5) for s in (-1, 1)]; m.st.pop(); S.boxes
    for i in range(5):                                                      # bowls on the counter, stools in the street
        x = x0 + .5 + i * (x1 - x0 - 1) / 4
        with m.at(x, 1.06, -.5): m.tint = [(.55, .08, .06), (.1, .1, .12), (.75, .72, .66)][i % 3]; m.lathe('plastico', [(.045, 0), (.05, .015), (.09, .045), (.105, .09), (.10, .09), (.085, .05), (.0, .045)], 18); m.tint = (1, 1, 1); m.lathe('comida', [(.094, .068), (.05, .076), (.0, .074)], 14); m.tube('madera', [P(-.1, .10, .02), P(.12, .115, .06)], .004, 4); m.tube('madera', [P(-.1, .10, .035), P(.12, .115, .075)], .004, 4)
        with m.at(x + r.uniform(-.1, .1), 0, .22 + r.uniform(-.05, .15), r.uniform(0, 3)): m.tint = (.55, .07, .05); m.lathe('plastico', [(.0, .66), (.15, .66), (.17, .69), (.165, .73), (.0, .74)], 16); m.tint = (1, 1, 1); [m.tube('cromo', [P(.14 * math.cos(a), 0, .14 * math.sin(a)), P(.07 * math.cos(a), .66, .07 * math.sin(a))], .011, 6) for a in np.arange(4) * pi / 2 + .4]; m.tube('cromo', [P(.115 * math.cos(a), .25, .115 * math.sin(a)) for a in np.arange(14) * pi / 7], .008, 5, closed=True)
    for j in range(2):
        m.box('madera', x0 + .1, x1 - .2, 1.35 + j * .36, 1.385 + j * .36, -D, -D + .24, bevel=.005)
        for i in range(26): x = x0 + .2 + i * .155 + r.uniform(-.02, .02); x < x1 - .4 and (m.st.append(m.st[-1] @ np.array([[1, 0, 0, x], [0, 1, 0, 1.385 + j * .36], [0, 0, 1, -D + .12], [0, 0, 0, 1.]])), m.lathe('botella' if r.random() < .6 else 'laton', [(.0, 0), (.035, 0), (.036, .13), (.014, .19), (.014, .25), (.0, .25)] if r.random() < .7 else [(.0, 0), (.045, 0), (.05, .10), (.0, .10)], 9), m.st.pop())
    n = 6; w = (x1 - x0 - .2) / n; [curtain(m, x0 + .1 + i * w + .02, x0 + .1 + (i + 1) * w - .02, 2.0, t - .02, .05, r, (.42, .035, .025)) for i in range(n)]; m.tube('madera', [P(x0 - .1, t, .05), P(x1 + .1, t, .05)], .022, 8); [m.box('l_calida', x - .28, x + .28, 2.93, 2.97, -1.45, -1.38, 'xXyzZ') for x in np.linspace(x0 + .8, x1 - .8, 3)]; m.tint = (.25, .05, .04); m.sheet('tela', [[P(x, 3.55 - v * .55, .02 + v * 1.05 + .02 * math.sin(x * 6)) for x in np.linspace(x0 - .3, x1 + .4, 30)] for v in np.linspace(1, 0, 6)], both=True); m.tint = k; bulb_row(m, x0, x1, 2.62, .85, 'l_farolito', 5); blade(m, W - .45, 3.9, 'c_fideos', .95, 2.85, 'l_rojo'); return [(x0, x1, 0, t + .1)]
def market(m, r, W, y1):
    x0, x1, t, D = .5, W - .5, 2.8, 6.2; m.tint = (1, 1, 1); m.quad('blanco', [P(x0, .012, 0), P(x1, .012, 0), P(x1, .012, -D), P(x0, .012, -D)]); m.quad('blanco', [P(x0, 0, -D), P(x1, 0, -D), P(x1, 3, -D), P(x0, 3, -D)]); m.quad('blanco', [P(x0, 0, 0), P(x0, 0, -D), P(x0, 3, -D), P(x0, 3, 0)]); m.quad('blanco', [P(x1, 0, -D), P(x1, 0, 0), P(x1, 3, 0), P(x1, 3, -D)]); m.quad('blanco', [P(x0, 3, -D), P(x1, 3, -D), P(x1, 3, 0), P(x0, 3, 0)])
    [m.box('l_blanca', x - .09, x + .09, 2.95, 2.99, -D + .5, -.5, 'xXzZy') for x in np.linspace(x0 + 1, x1 - 1, 3)]
    def shelf(x, z, w, yaw, h=1.6, d=.42):
        with m.at(x, 0, z, yaw):
            m.tint = (.75, .76, .78); m.box('chapa', 0, w, 0, h, -.02, .02, 'xXYzZ'); m.tint = (1, 1, 1)
            for j in range(5):
                y = .12 + j * (h - .1) / 5; m.tint = (.8, .8, .8); m.box('chapa', 0, w, y - .02, y, .02, d); m.tint = (1, .85, .2); m.box('plastico', 0, w, y - .035, y + .005, d, d + .006, 'Z'); q = .03
                while q < w - .1: bw, bh = r.uniform(.06, .16), r.uniform(.10, .24); c = r.random(3) ** 1.6; m.tint = tuple(c); nb = int(r.integers(1, 5)); [m.box('plastico', q + i * bw, q + (i + 1) * bw - .006, y, y + bh, .06, d - .03, 'xXYZ') for i in range(nb) if q + (i + 1) * bw < w]; m.tint = tuple(1 - c * .6); [m.box('papel', q + i * bw + .01, q + (i + 1) * bw - .016, y + bh * .3, y + bh * .65, d - .03, d - .028, 'Z') for i in range(nb) if q + (i + 1) * bw < w]; q += nb * bw + .01
        m.tint = (1, 1, 1)
    shelf(x0 + .1, -D + .05, W - 1.3, 0, 2.2); [shelf(x0 + 1.5 + i * 1.9, -1.6, 3., pi / 2, 1.5) or shelf(x0 + 1.5 + i * 1.9, -4.6, 3., -pi / 2, 1.5) for i in range(2)]; shelf(x0 + .03, -1.2, 4.4, pi / 2, 2.1, .4)
    m.box('blanco', x1 - 1.4, x1 - .5, 0, 1.0, -2.9, -1.0, bevel=.02); m.box('madera', x1 - 1.45, x1 - .45, 1., 1.04, -2.95, -.95, bevel=.01); m.box('negro', x1 - 1.1, x1 - .75, 1.04, 1.36, -1.7, -1.66)
    f = lambda a, b, c, e: m.box('acero', a, b, c, e, -.16, -.10); dx = x1 - 2.6; [f(*q) for q in ((x0, dx, 0, .12), (x0, dx, t - .08, t), (x0, x0 + .05, .12, t), (dx, dx + .05, 0, t), (dx + 1.1, dx + 1.15, 0, t), (dx + 1.1, x1, 0, .12), (dx, x1, t - .08, t), (x1 - .05, x1, 0, t))]; [f(x - .02, x + .02, .12, t - .08) for x in np.linspace(x0, dx, 4)[1:-1]]
    m.quad('vidrio', [P(x0, .1, -.13), P(dx, .1, -.13), P(dx, t, -.13), P(x0, t, -.13)]); m.quad('vidrio', [P(dx + 1.12, .1, -.13), P(x1, .1, -.13), P(x1, t, -.13), P(dx + 1.12, t, -.13)]); m.box('chapa', x0 - .2, x1 + .2, 2.95, 3.62, 0, .30, bevel=.02); picture(m, 'c_tienda', x0 - .15, x1 + .15, 3.0, 3.58, .304); m.box('l_blanca', x0, x1, 2.92, 2.95, .12, .20, 'yzZ'); picture(m, 'afiches', x0 + .3, x0 + 1.3, .9, 1.9, -.10, (0, 0, .66, 1)); return [(x0, x1, 0, t)]
def shutters(m, r, W, y1):
    H_ = []; x = .5; i = 0
    while x + 2.5 < W - .3: w = min(2.9, W - .5 - x); m.tint = [(.35, .42, .45), (.55, .25, .16), (.40, .40, .38)][i % 3]; m.quad('persiana', [P(x, 0, -.14), P(x + w, 0, -.14), P(x + w, 2.6, -.14), P(x, 2.6, -.14)], None, [.8, .8, .2, .2]); m.tint = (.2, .2, .2); m.box('chapa', x - .05, x + w + .05, 2.6, 2.95, -.05, .16, bevel=.02, dirt=(.5, .3)); H_.append((x, x + w, 0, 2.6)); x += w + .45; i += 1
    m.tint = (1, 1, 1); picture(m, 'afiches', .62, 1.9, .9, 2.2, -.128)
    for k in range(2):
        with m.at(W - 2.6 + k * 1.02, 0, .02): m.tint = [(.55, .06, .06), (.08, .22, .5)][k]; m.box('plastico', 0, .95, .05, 1.88, 0, .72, bevel=.03, dirt=(.5, 0)); m.tint = (1, 1, 1); picture(m, 'c_maquina', .06, .72, .72, 1.76, .724); m.box('negro', .10, .70, .22, .45, .722, .73, 'Z'); m.box('negro', .76, .90, .9, 1.4, .722, .73, 'Z'); m.box('l_led', .79, .87, 1.25, 1.33, .73, .734, 'Z')
    m.box('chapa', .3, 1.1, 3.0, 3.5, 0, .2, bevel=.02); picture(m, 'c_flecha', .35, 1.05, 3.05, 3.45, .204); blade(m, W * .55, 5.2, 'c_hotel', 1.0, 4.0, None); return H_
def bar(m, r, W, y1):
    c = W * .42; w = 1.9; m.box('negro', c - .95, c + .95, 0, 2.5, -1.6, -1.5, 'Z'); [m.quad('azulejo', q) for q in ([P(c - .95, 0, 0), P(c - .95, 0, -1.5), P(c - .95, 2.5, -1.5), P(c - .95, 2.5, 0)], [P(c + .95, 0, -1.5), P(c + .95, 0, 0), P(c + .95, 2.5, 0), P(c + .95, 2.5, -1.5)], [P(c - .95, 2.5, -1.5), P(c + .95, 2.5, -1.5), P(c + .95, 2.5, 0), P(c - .95, 2.5, 0)])]; m.tint = (.35, .05, .12); m.box('chapa', c - .5, c + .5, 0, 2.15, -1.5, -1.44, bevel=.02); m.tint = (1, 1, 1); m.tube('laton', [P(c + .36, .9, -1.40), P(c + .36, 1.35, -1.40)], .015, 6); m.lathe if 0 else None
    for q, k in ((.10, 'l_rosa'), (.22, 'l_violeta')): m.tube(k, [P(c - .95 - q, .0, .05), P(c - .95 - q, 2.5 + q, .05), P(c + .95 + q, 2.5 + q, .05), P(c + .95 + q, 0, .05)], .017, 8)
    [m.tube('l_rosa', [P(c + s * .85, .1, -1.35), P(c + s * .85, 2.4, -1.35)], .012, 6) for s in (-1, 1)]; blade(m, W - .8, 3.2, 'c_bar', 1.05, 2.1, 'l_cian'); m.box('chapa', c - 2.1, c + 2.1, 2.95, 3.6, 0, .12) if 0 else None; x = W - 2.4; window(m, x, 1.1, 1.3, 1.2, r, lit='l_rosa', depth=2.); return [(c - .95, c + .95, 0, 2.5), (x, x + 1.3, 1.1, 2.3)]
def garage(m, r, W, y1):
    x0, x1, t, D = .8, W - .8, 3.0, 5.; m.quad('hormigon', [P(x0, 0, -D), P(x1, 0, -D), P(x1, t, -D), P(x0, t, -D)]); m.quad('hormigon', [P(x0, 0, 0), P(x0, 0, -D), P(x0, t, -D), P(x0, t, 0)]); m.quad('hormigon', [P(x1, 0, -D), P(x1, 0, 0), P(x1, t, 0), P(x1, t, -D)]); m.quad('hormigon', [P(x0, t, -D), P(x1, t, -D), P(x1, t, 0), P(x0, t, 0)]); m.quad('asfalto', [P(x0, .01, 0), P(x1, .01, 0), P(x1, .01, -D), P(x0, .01, -D)]); m.tint = (.5, .5, .5); m.quad('persiana', [P(x0, 2.1, -.12), P(x1, 2.1, -.12), P(x1, t, -.12), P(x0, t, -.12)]); m.tint = (1, 1, 1); [m.box('l_fria', x - .6, x + .6, 2.86, 2.9, -2.6, -2.5, 'xXyzZ') for x in (x0 + 1.4, x1 - 1.4)]
    m.tint = (.55, .08, .05); m.box('chapa', x0 + .1, x0 + 1.3, .1, 1.1, -D + .05, -D + .55, bevel=.02); m.tint = (1, 1, 1); [m.box('acero', x0 + .14, x0 + 1.26, .2 + j * .22, .22 + j * .22, -D + .555, -D + .575) for j in range(4)]; m.box('madera', x1 - 2.2, x1 - .2, .85, .92, -D + .05, -D + .75, bevel=.01); [m.box('oxido', x, x + .07, 0, .85, -D + .1, -D + .17) for x in (x1 - 2.15, x1 - .32)]
    for i in range(16): x = x0 + 1.6 + i * .16; h = r.uniform(.12, .32); m.tube('cromo', [P(x, 1.7, -D + .05), P(x, 1.7 - h, -D + .05)], r.uniform(.008, .018), 6); m.box('acero', x - .03, x + .03, 1.7 - h - .03, 1.7 - h + .02, -D + .03, -D + .07)
    for i in range(4): m.st.append(m.st[-1] @ np.array([[1, 0, 0, x1 - .5], [0, 1, 0, i * .23], [0, 0, 1, -1.2], [0, 0, 0, 1.]])); m.lathe('goma', [(.20, .02), (.30, .0), (.34, .05), (.34, .17), (.30, .22), (.20, .20)], 20); m.st.pop()
    m.tint = (.1, .1, .1); m.box('chapa', x0 + .3, x0 + 4.1, 3.12, 3.66, 0, .16, bevel=.02); m.tint = (1, 1, 1); picture(m, 'c_taller', x0 + .4, x0 + 4., 3.16, 3.62, .164); return [(x0, x1, 0, t)]
def clinic(m, r, W, y1):
    x0 = .8; H_ = []; [H_.append((x, x + 1.6, .9, 2.5)) or window(m, x, .9, 1.6, 1.6, r, lit='l_fria', depth=2.5) for x in (1.2, 3.4)]; m.tint = (.3, .42, .42); m.box('chapa', W - 1.9, W - .8, 0, 2.3, -.14, -.08); m.tint = (1, 1, 1); H_.append((W - 1.9, W - .8, 0, 2.3)); m.box('l_verde', W - 1.95, W - .75, 2.42, 2.45, .02, .05, 'yZ'); blade(m, .6, 3.0, 'c_farmacia', 1.0, 1.0, 'l_verde'); return H_
# ---------------------------------------------------------------- both sides, from the south (z = 8) to the north
z = 9.; PLAN_L = [(8.2, 6, 'azulejo', (.8, .9, .9), 11, shutters, .5), (6.6, 8, 'hormigon', (.9, .88, .86), 12, ramen, .5), (7.8, 5, 'revoque', (.62, .66, .70), 13, bar, .7), (7.2, 9, 'azulejo2', (1, 1, 1), 14, clinic, .35), (8.6, 7, 'hormigon', (.75, .80, .84), 15, garage, .6), (8., 6, 'revoque', (.80, .56, .42), 16, shutters, .5), (7., 9, 'azulejo', (1, 1, 1), 17, bar, .5)]
PLAN_R = [(6.8, 7, 'revoque', (.72, .68, .60), 21, clinic, .6), (8.8, 6, 'hormigon', (.92, .92, .92), 22, market, .4), (7.4, 9, 'azulejo2', (.8, .72, .66), 23, bar, .55), (7.8, 5, 'hormigon', (.7, .72, .75), 24, shutters, .6), (6.6, 8, 'azulejo', (.7, .9, 1), 25, ramen, .5), (8., 7, 'revoque', (.55, .60, .62), 26, garage, .6), (8.4, 6, 'hormigon', (.9, .85, .8), 27, clinic, .5)]
for side, plan in ((-1, PLAN_L), (1, PLAN_R)):
    q = z
    for W, fl, mat, tint, seed, front, bal in plan:
        place(building(W, fl, mat, tint, seed, front, bal), side, q, W); a, b = sorted((side * HW, side * (HW + 7)))
        if front is market: solid(*sorted((side * (HW + 6.2), side * (HW + 8))), q - W, q); solid(a, b, q - W, q - W + .5); solid(a, b, q - .5, q); d = q - W + (W - .5 - 2.6); solid(*sorted((side * HW, side * (HW + .25))), q - W + .5, d); solid(*sorted((side * HW, side * (HW + .25))), d + 1.12, q - .5)
        else: solid(a, b, q - W, q)
        q -= W + (.12 if seed % 3 else 1.1)
    END = q
Z0, Z1 = 14., -58.
# ---------------------------------------------------------------- ground
g = Mesh(); yc = lambda x: .05 * (1 - (x / CU) ** 2); X = np.linspace(-CU, CU, 9)
for a, b in zip(np.arange(Z0, Z1, -4.), np.arange(Z0 - 4, Z1 - 4, -4.)): g.sheet('asfalto', [[P(x, yc(x), w) for x in X] for w in (b, a)][::-1] if 0 else [[P(x, yc(x), w) for x in X] for w in (a, b)][::1], uv=np.array([[(x, -w) for x in X] for w in (a, b)]))
for s in (-1, 1):
    x0, x1 = sorted((s * CU, s * (CU + .16))); [g.box('hormigon', x0, x1, -.1, SID, w - 1.98, w, bevel=.018, dirt=(.7, .25)) for w in np.arange(Z0, Z1, -2.)]; x0, x1 = sorted((s * (CU + .16), s * (HW + 7.6))); g.quad('vereda', [P(x0, SID, Z0), P(x1, SID, Z0), P(x1, SID, Z1), P(x0, SID, Z1)], np.array([(x0, -Z0), (x1, -Z0), (x1, -Z1), (x0, -Z1)]))
    for w in np.arange(6, Z1 + 4, -9.): c = s * (CU - .22); g.box('negro', c - .2, c + .2, -.02, .012, w - .3, w + .3, 'Y'); [g.box('oxido', c - .2, c + .2, .0, .028, w - .3 + i * .066, w - .3 + i * .066 + .03, bevel=.004) for i in range(9)]
for w, x in ((3., -.6), (-9.5, .9), (-21., -.4), (-33., .7), (-46, -.2)):
    with g.at(x, yc(x) - .012, w): g.lathe('oxido', [(.36, 0), (.36, .02), (.33, .024), (.30, .018), (.0, .018)], 32); [g.box('oxido', math.cos(t) * q - .03, math.cos(t) * q + .03, .016, .026, math.sin(t) * q - .03, math.sin(t) * q + .03, bevel=.006) for q in (.1, .2, .28) for t in np.arange(int(q * 40)) * 2 * pi / int(q * 40)]
g.tint = (.75, .62, .25); [g.quad('chapa', [P(x - .05, yc(x) + .004, w), P(x + .05, yc(x) + .004, w), P(x + .05, yc(x) + .004, w - 1.6), P(x - .05, yc(x) + .004, w - 1.6)]) for w in np.arange(8, Z1, -4.) for x in (0.,) if 0]; g.tint = (1, 1, 1); S.put(g)
S.steam = [(-.6, .05, 3., .28, 3.4, .9, 1.3, 0), (.9, .05, -9.5, .30, 4.2, 1.1, 2.1, 0), (-.4, .05, -21., .30, 4., .8, 4.4, 0), (-HW + .2, 1.2, -4., .5, 2.2, .35, 3.3, 0), (.7, .05, -33, .3, 4., 1., 5.5, 0)]
# ---------------------------------------------------------------- things in the street
def scatter(me, L): S.put(me, L)
bag = Mesh(); rr = np.random.default_rng(6); a_ = np.linspace(0, 2 * pi, 25); G = []
for i, t in enumerate(np.linspace(0, 1, 14)): q = .34 * math.sin(pi * min(1, t * .86 + .10)) ** .7 * (1 if t < .86 else .55); G.append([P(q * (1 + .13 * math.sin(5 * a + i) + .07 * math.sin(11 * a + 2 * i)) * math.cos(a), .58 * t, -q * (1 + .13 * math.sin(5 * a + i) + .07 * math.sin(11 * a + 2 * i)) * math.sin(a)) for a in a_])
bag.sheet('bolsa', G); scatter(bag, [(s * (HW - .4 - U(0, .3)), SID, w + U(-.4, .4), U(0, 6), U(.75, 1.25)) for s, w, n in ((-1, 1.2, 4), (1, -14.2, 5), (-1, -21.8, 4), (1, -30, 5), (-1, 7.5, 3)) for _ in range(n)])
box_ = Mesh(); box_.box('carton', -.25, .25, 0, .36, -.18, .18, bevel=.006, dirt=(.5, 0)); box_.quad('carton', [P(-.25, .36, .18), P(.25, .36, .18), P(.27, .44, .32), P(-.27, .44, .32)]); box_.quad('papel', [P(-.03, .02, .181), P(.03, .02, .181), P(.03, .35, .181), P(-.03, .35, .181)]); scatter(box_, [(s * (HW - .35), SID + y, w + U(-.3, .3), U(-.4, .4) + pi / 2, U(.8, 1.3)) for s, w in ((-1, .3), (1, -15.4), (1, 3.4), (-1, -23)) for y in (0, .40, 0)])
crate = Mesh()
for s in (-1, 1): [crate.box('plastico', -.22, .22, y, y + .05, s * .15 - .01, s * .15 + .01) for y in (0, .09, .18, .25)]; [crate.box('plastico', s * .22 - .01, s * .22 + .01, y, y + .05, -.15, .15) for y in (0, .09, .18, .25)]; [crate.box('plastico', s * .21 - .015, s * .21 + .015, 0, .30, q * .14 - .015, q * .14 + .015) for q in (-1, 1)]
crate.box('plastico', -.21, .21, 0, .012, -.14, .14); crates = Mesh(); crates.m = crate.m; k_ = [q[5].__setitem__(i, np.c_[np.broadcast_to([.75, .10, .04], (len(c), 3)), c[:, 3]]) for q in crate.m.values() for i, c in enumerate(q[5])]; scatter(crate, [(s * (HW - .3), SID + i * .31, w, U(-.15, .15) + pi / 2) for s, w, n in ((-1, -1.0, 4), (-1, -7.1, 3), (1, 4.3, 3)) for i in range(n)])
cone = Mesh(); cone.tint = (.95, .22, .03); cone.box('plastico', -.17, .17, 0, .03, -.17, .17, bevel=.01, dirt=(.6, .2)); cone.lathe('plastico', [(.13, .03), (.035, .62), (.0, .63)], 18, dirt=.2); cone.tint = (.9, .9, .9); cone.lathe('plastico', [(.103, .22), (.079, .34)], 18); scatter(cone, [(-1.5, .05, -9., .3), (2.2, .03, -10.4, 1), (-2.1, .03, -10.6, 2), (2.3, .03, 2.2, 0)])
pl = Mesh(); plant(pl, 0, 0, 0, np.random.default_rng(3), 1.5); scatter(pl, [(s * (HW - .3), SID, w, U(0, 6), U(.8, 1.3)) for s, w in ((1, 7.6), (1, 6.8), (-1, -13.6), (-1, -14.4), (1, -9.8), (-1, -20.6))])
def moto():
    m = Mesh(); m.tint = (1, 1, 1)
    for z_ in (-.68, .68):
        with m.at(0, .31, z_, 0, 0, pi / 2): m.lathe('goma', [(.20, -.06), (.28, -.07), (.31, -.035), (.31, .035), (.28, .07), (.20, .06)], 28); m.lathe('cromo', [(.205, -.05), (.215, -.05), (.215, .05), (.205, .05)], 28); m.lathe('cromo', [(.0, -.07), (.05, -.07), (.05, .07), (.0, .07)], 12)
        [m.tube('cromo', [P(0, .31, z_), P(0, .31 + .21 * math.cos(t), z_ + .21 * math.sin(t))], .008, 5) for t in np.arange(10) * pi / 5]
    m.tint = (.55, .03, .05); m.sheet('plastico', [[P(.17 * math.sin(a) * w, y + .13 * math.cos(a) * h, z_) for a in np.linspace(-pi, pi, 17)] for z_, y, w, h in ((-.62, .78, .25, .3), (-.4, .82, .8, .8), (-.1, .80, 1.1, 1.2), (.15, .72, .8, .9), (.4, .74, .7, .5), (.75, .84, .45, .35))][::-1]); m.sheet('plastico', [[P(.15 * math.sin(a) * w, y + .16 * math.cos(a) * h, z_) for a in np.linspace(-pi, pi, 17)] for z_, y, w, h in ((-.86, .82, .5, .3), (-.72, .84, 1.1, .9), (-.5, .76, 1.2, 1.2), (-.35, .62, .9, 1.0))][::-1]); m.tint = (1, 1, 1); m.sheet('goma', [[P(.13 * math.sin(a), .88 + .05 * math.cos(a) + q, z_) for a in np.linspace(-pi, pi, 13)] for z_, q in ((.02, -.03), (.12, 0), (.45, .02), (.8, .08))][::-1])
    m.box('acero', -.14, .14, .28, .60, -.22, .26, bevel=.04); [m.tube('cromo', [P(s * .09, .31, -.68), P(s * .09, .98, -.42)], .022, 8) for s in (-1, 1)]; m.tube('goma', [P(-.36, .98, -.30), P(-.12, 1.02, -.42), P(.12, 1.02, -.42), P(.36, .98, -.30)], .014, 6); m.tube('cromo', [P(.12, .32, .1), P(.17, .27, .4), P(.19, .42, .95)], .045, 10); [m.tube('negro', [P(s * .08, .31, .68), P(s * .10, .45, .1)], .02, 6) for s in (-1, 1)]; m.box('l_blanca', -.09, .09, .84, .88, -.905, -.90, 'z'); m.box('l_rojo', -.08, .08, .88, .905, .83, .835, 'Z'); m.tube('negro', [P(-.08, .28, .1), P(-.22, .02, .2)], .012, 5); return m
scatter(moto(), [(HW - 2.35, .02, 1.2, -.5), (HW - 2.4, .02, .1, -.55), (-HW + 2.4, .02, -17.6, 2.6)]); [solid(x - .4, x + .4, w - .8, w + .8, 1.2) for x, w in ((HW - 2.35, 1.2), (HW - 2.4, .1), (-HW + 2.4, -17.6))]
# ---- the violet car, in front of the workshop
def car():
    m = Mesh(); D = os.path.join(H, '../../tools/auto_top/juego'); q = np.load(D + '/cuerpo_lod.npz'); Z = lambda p, s=1: np.stack([p[:, 1] * s, p[:, 2], -p[:, 0]], 1)      # x forward, y left, z up -> right, up, back
    for part in 'fr':
        a = cv2.imread(f'{D}/flecha0_{part}.jpg')[..., ::-1]; e = cv2.imread(f'{D}/flecha0_{part}_luz.jpg')[..., ::-1]; al = np.full(a.shape[:2] + (1,), 255, 'u1'); S.material('auto_' + part, (1, 1, 1), .13, .35, emit=(1, 1, 1), power=16., A=np.dstack([a, al]), E=np.dstack([np.where(e > 40, e, 0).astype('u1'), al]))
        for s in (-1, 1): t = q[f'0{part}t']; m.add('auto_' + part, Z(q[f'0{part}p'], s), Z(q[f'0{part}n'], s), P(1, .01, .02), q[f'0{part}u'], t if s < 0 else t[:, ::-1])
    b = np.load(D + '/partes.npz'); K = dict(oro='laton', llanta='negro', carbono='negro', negro='negro', pintura2='negro', goma='goma', linea='goma', disco='acero', cian='l_cian', rojo='l_rojo')
    for k in sorted({k.split('|')[0] for k in b}):
        if k in K: p, n = b[k + '|p'], b[k + '|n']; m.add(K[k], Z(p, -1), Z(n, -1), P(1, .01, .02), np.zeros((len(p), 2)), np.arange(len(p)).reshape(-1, 3))
    return m
scatter(car(), [(-1.35, .045, -28.5, .08 + pi)]); solid(-2.4, -.3, -30.9, -26.1, 1.1)
# ---- lamps on the walls, over the street
lamp = Mesh(); lamp.tube('chapa', [P(0, 0, 0), P(0, .25, .5), P(0, .28, 1.05)], .028, 8); lamp.tint = (.12, .13, .14); lamp.box('chapa', -.16, .16, .20, .30, .85, 1.55, bevel=.03); lamp.tint = (1, 1, 1); lamp.box('chapa', -.09, .09, -.2, .25, -.02, .03, bevel=.01); lamp.box('l_blanca', -.12, .12, .19, .199, .9, 1.5, 'y')
lw = Mesh(); lw.m = {}; lw.tube('chapa', [P(0, 0, 0), P(0, .25, .5), P(0, .28, 1.05)], .028, 8); lw.box('chapa', -.16, .16, .20, .30, .85, 1.55, bevel=.03); lw.box('l_ambar', -.12, .12, .19, .199, .9, 1.5, 'y')
scatter(lamp, [(-HW, 5.6, 5.5, pi / 2), (HW, 5.8, -11., -pi / 2), (-HW, 5.6, -26.5, pi / 2), (HW, 5.8, -44, -pi / 2)]); scatter(lw, [(HW, 5.7, -3., -pi / 2), (-HW, 5.7, -18., pi / 2), (HW, 5.7, -31.5, -pi / 2), (-HW, 5.7, -41, pi / 2)])
# ---------------------------------------------------------------- overhead: cables, a bridge, lanterns; the end of the street and the towers behind
o = Mesh(); r = np.random.default_rng(44)
for w in np.arange(8, -52, -3.1):
    y = r.uniform(5, 11)
    for k in range(int(r.integers(2, 6))): o.tube('cable', slack((-HW, y + r.uniform(-.4, .4), w + r.uniform(-.3, .3)), (HW, y + r.uniform(-1.2, 1.2), w + r.uniform(-2, 2)), r.uniform(.2, 1.1), 14), r.choice([.008, .012, .02]), 5, False)
for s in (-1, 1): [o.tube('cable', [q for w in np.arange(9, -52, -6.5) for q in slack((s * (HW - .12), y, w), (s * (HW - .12), y, w - 6.5), .12, 6)[:-1]], .014, 5, False) for y in (4.15, 4.3, 7.4)]
for w, col in ((-2.5, 'l_farolito'), (-13., 'l_farolito')):
    L = slack((-HW, 5.6, w), (HW, 5.4, w - 1.5), .8, 9); o.tube('cable', L, .01, 5, False)
    for q in L[1:-1]:
        with o.at(q[0], q[1] - .52, q[2]): o.lathe(col, [(.06, 0), (.16, .06), (.21, .18), (.21, .28), (.16, .41), (.06, .47)], 16); [o.lathe('negro', [(.065, a), (.065, a + .03)], 10) for a in (-.02, .46)]; o.tube('cable', [P(0, .48, 0), P(0, .53, 0)], .006, 4, False)
o.box('hormigon', -HW, HW, 8.2, 8.55, -37.5, -34.8, bevel=.04); [o.box('chapa', -HW, HW, 8.55, 9.5, w, w + .06) for w in (-37.4, -34.9)]; [o.box('l_cian', -HW + .1, HW - .1, 8.17, 8.2, w, w + .05, 'yzZ') for w in (-37.3, -35.05)]; picture(o, 'c_karaoke', -2.6, 2.6, 8.45, 10.4, -34.75); o.box('chapa', -2.7, 2.7, 8.4, 10.45, -34.95, -34.78)
for s, w, col in ((1, -19.4, 'l_rosa'), (-1, -6.2, 'l_cian'), (1, 8.4, 'l_violeta'), (-1, -36, 'l_ambar')): x = s * (HW - .1); o.tube(col, [P(x, 3.9, w), P(x, 9.4, w)], .022, 8); o.box('negro', *sorted((x, x + s * .1)), 3.8, 9.5, w - .05, w + .05)
o.box('hormigon', -26, 26, 0, 38, -72, -62, 'Z', dirt=(.5, 0)); picture(o, 'c_anuncio', -5.2, 5.2, 7., 22.6, -61.9); o.box('negro', -5.5, 5.5, 6.7, 22.9, -62, -61.92, 'xXyY'); picture(o, 'c_tienda', -7, 7, 3.4, 5.1, -61.9); o.quad('asfalto', [P(-26, -.01, -57), P(26, -.01, -57), P(26, -.01, -62), P(-26, -.01, -62)][::1]); [o.quad('c_torre', [P(x - w, 0, -d), P(x + w, 0, -d), P(x + w, h, -d), P(x - w, h, -d)], np.array([(0, h / 120), (w / 28, h / 120), (w / 28, 0), (0, 0)])) for x, w, h, d in ((-60, 26, 190, 150), (24, 20, 250, 170), (70, 30, 170, 140), (-16, 17, 300, 230), (52, 16, 330, 260))]
[o.quad('c_torre', [P(x, 0, a), P(x, 0, b), P(x, h, b), P(x, h, a)], np.array([(0, h / 120), (.9, h / 120), (.9, 0), (0, 0)])) for x, h, a, b in ((-44, 160, 40, -20), (-52, 210, -30, -90))]; [o.quad('c_torre', [P(x, 0, b), P(x, 0, a), P(x, h, a), P(x, h, b)], np.array([(0, h / 120), (.9, h / 120), (.9, 0), (0, 0)])) for x, h, a, b in ((46, 190, 40, -20), (50, 150, -30, -90))]
o.quad('c_torre', [P(26, 0, 60), P(-26, 0, 60), P(-26, 140, 60), P(26, 140, 60)], np.array([(0, 1.1), (1, 1.1), (1, 0), (0, 0)])); S.put(o); solid(-30, 30, -80, -57.2); solid(-30, 30, 13.2, 20)
for a in (-1, 1): solid(*sorted((a * CU, a * (HW + 7.5))), Z1, Z0, SID, -1.)
S.start = (.9, 1.68, 7.5, -4, 1.); S.save(sys.argv[1]); print({k: len(v) for k, v in dict(materials=S.mat, meshes=S.mesh).items()})
