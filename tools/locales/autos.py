#!/usr/bin/env python3
"""The car dealership: a building of its own on one block of the second city (park_ciudad2.py leaves the block free). usage: autos.py <texture dir> <models/park dir>  -> local_autos.glb, local_autos.json
Same axes as the other premises: origin in the middle of the glass front at floor level, +z = street. Room x -19.8..19.8, z -25.8..0, y 0..6.2. platform/play/City2 draws it as one more shop, platform/play/Garage puts the cars in.
  IN0 room  IL0 IK0 the same from afar  CA the building outside  CF its closed front for the distance  VD glass  PU one leaf of the door  NU0 NU1 Nube, near and light  FL0 FL1 the top car
The JSON carries what the game has to know: places of the cars, names, prices, colours."""
import sys, os, json, math, struct
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT, HERE]
import numpy as np, cv2, cairocffi as ca
import park_interiors as PI
from base import grid, np_unit
V = PI.V; pi = math.pi; W, D, H, DW, DH = 19.8, 25.8, 6.2, 2.1, 3.4
PI.PAL.update(cy='4fe0f5', mg='ff4f9e', ice='e8f6ff', warm='ffd9a8', gold='e0ab55', graph='626b7a', night='2f3540', ash='9aa1ac', snow='eef0f3', coal='454d5a', smoke='6c7480', petrol='2f5561', clayd='7a4634')
FLE = os.path.join(ROOT, 'auto_top/juego')
CARS = [dict(id='oceano', name='Nube Océano', price=12000, color=(.012, .150, .215), kind='nube', at=(-12.6, -6.4, -.42)),
        dict(id='carmesi', name='Nube Carmesí', price=14000, color=(.400, .010, .022), kind='nube', at=(12.6, -6.4, .42)),
        dict(id='medianoche', name='Nube Medianoche', price=18000, color=(.010, .011, .022), kind='nube', at=(-12.6, -15.2, -.30)),
        dict(id='flecha', name='El más caro', price=25000000, color=None, kind='flecha', at=(0., -12.6, 0.))]
money = lambda n: f'{n:,}'.replace(',', '.') + ' Ƀ'
# ---------------------------------------------------------------- pictures: neon sign, big screen, four price panels
Q = dict(sign=(0, 0, 1024, 150), wall=(0, 150, 1024, 430), pil=(824, 580, 200, 444), **{f'p{i}': (i * 206, 580, 204, 330) for i in range(4)}, ventas=(0, 912, 400, 112), entrega=(404, 912, 416, 112))
uv = lambda n: (lambda x, y, w, h: ((x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024))(*Q[n])
def picture(path):
    a = np.zeros((1024, 1024, 4), 'u1'); sf = ca.ImageSurface.create_for_data(memoryview(a).cast('B'), ca.FORMAT_ARGB32, 1024, 1024); c = ca.Context(sf); c.set_source_rgb(.012, .014, .020); c.paint()
    def text(s, x, y, size, col, font='Rajdhani', al='c', tr=0.):
        c.select_font_face(font, 0, 1 if font == 'Rajdhani' else 0); c.set_font_size(size); w = [c.text_extents('B' if k == 'Ƀ' else k)[4] + tr for k in s]; X = x - (sum(w) - tr) * dict(c=.5, l=0, r=1)[al]; c.set_source_rgb(*col)
        for k, q in zip(s, w):
            if k == 'Ƀ':                                                             # the coin's letter: a B with two strokes across its spine
                c.move_to(X, y); c.show_text('B'); c.set_line_width(size * .055); [(c.move_to(X - size * .07, y - size * h_), c.line_to(X + size * .20, y - size * h_), c.stroke()) for h_ in (.26, .40)]
            else: c.move_to(X, y); c.show_text(k)
            X += q
    CY, MG, WH, GO, GR = (.36, .92, 1.), (1., .28, .62), (1, 1, 1), (1., .76, .36), (.62, .68, .76)
    text('CONCESIONARIA', 512, 106, 76, WH, 'Michroma', tr=4); c.set_source_rgb(*CY); c.rectangle(40, 134, 470, 6); c.fill(); c.set_source_rgb(*MG); c.rectangle(514, 134, 470, 6); c.fill()
    sf.flush(); im = cv2.imread(f'{FLE}/pantalla.png'); k = 1024 / im.shape[1]; im = cv2.resize(im, (1024, round(im.shape[0] * k)), interpolation=cv2.INTER_AREA); o = (im.shape[0] - 430) // 2; a[150:580, :, :3] = np.clip(im[o:o + 430].astype('f4') * 1.15, 0, 255); a[150:580, :, 3] = 255
    g = np.clip((np.arange(430) - 290) / 140, 0, 1)[:, None, None]; a[150:580, :, :3] = (a[150:580, :, :3] * (1 - .82 * g)).astype('u1'); sf.mark_dirty()
    text('EL MÁS CARO DE LA CIUDAD', 40, 516, 34, WH, al='l', tr=2); text('25.000.000 Ƀ', 40, 562, 46, GO, al='l', tr=1); text('420 km/h', 984, 560, 40, CY, al='r', tr=1)
    for i, q in enumerate(CARS):
        x, y, w, h = Q[f'p{i}']; top = q['kind'] == 'flecha'; col = GO if top else (CY, MG, (.70, .56, 1.))[i]; c.set_source_rgb(.030, .034, .046); c.rectangle(x, y, w, h); c.fill(); c.set_source_rgb(*col); c.rectangle(x, y, w, 7); c.fill(); m = x + w / 2
        a_, b_ = ('NUBE', q['name'].split()[-1].upper()) if not top else ('EL MÁS', 'CARO'); text(a_, m, y + 52, 38, WH, tr=2); text(b_, m, y + 88, 30, col, tr=1); c.set_source_rgb(.16, .18, .22); c.rectangle(x + 16, y + 106, w - 32, 2); c.fill()
        for k, (u, v) in enumerate((('Máxima', '420 km/h' if top else '150 km/h'), ('Motor', 'Eléctrico'), ('Puertas', 'Hacia arriba' if top else 'Dos'))): text(u, x + 16, y + 136 + k * 30, 19, GR, 'Rajdhani Medium', 'l'); text(v, x + w - 16, y + 136 + k * 30, 20, WH, al='r')
        text('PRECIO', m, y + 238, 18, GR, 'Rajdhani Medium', tr=3); text(money(q['price']), m, y + 278, 32 if top else 40, GO); text('Muy pronto' if top else 'Entrega ya mismo', m, y + 312, 19, col, 'Rajdhani Medium')
    x, y, w, h = Q['pil']; c.set_source_rgb(.020, .024, .034); c.rectangle(x, y, w, h); c.fill(); c.set_source_rgb(*CY); c.rectangle(x, y, 6, h); c.fill(); c.set_source_rgb(*MG); c.rectangle(x + w - 6, y, 6, h); c.fill(); [text(k, x + w / 2, y + 90 + i * 78, 74, WH, 'Michroma') for i, k in enumerate('AUTOS')]
    x, y, w, h = Q['ventas']; text('VENTAS', x + w / 2, y + 72, 46, WH, 'Michroma', tr=3); c.set_source_rgb(*CY); c.rectangle(x + 30, y + 96, w - 60, 5); c.fill()
    x, y, w, h = Q['entrega']; c.set_source_rgb(.10, .11, .13); c.rectangle(x, y, w, h); c.fill(); text('ENTREGA', x + w / 2, y + 74, 50, (.95, .97, 1.), 'Michroma', tr=4)
    sf.flush(); cv2.imwrite(path, a[..., :3], [1, 92])
# ---------------------------------------------------------------- room
def led(k, x0, z0, x1, z1, y, c, w=.07, h=.05, glow=1.35):
    L = math.hypot(x1 - x0, z1 - z0) / 2
    with k.at((x0 + x1) / 2, y, (z0 + z1) / 2, math.atan2(-(z1 - z0), x1 - x0)): k.box('black', -L, L, .004, h, -w / 2 - .015, w / 2 + .015, 'zZy'); k.box(c, -L, L, -.006, 0, -w / 2, w / 2, 'yzZ', glow)
def frame(k, w, d, y, c, power=2.6):
    """a hanging rectangle of light over a car"""
    for a in ((-w, -d, w, -d), (w, -d, w, d), (w, d, -w, d), (-w, d, -w, -d)): led(k, *a, y, c, .09, .07, 1.5)
    for x in (-w, w):
        for z in (-d, d): k.box('black', x - .012, x + .012, y + .07, H, z - .012, z + .012, 'xXzZ')
    k.lamp(0, y - .05, 0, w, d, power * 3.2)
def panel(k, i):
    """price panel: a leaning screen on a foot"""
    k.box('black', -.36, .36, 0, .05, -.22, .22, 'xXzZY'); k.box('steel:smoke', -.05, .05, .05, .80, -.08, -.02, 'xXzZ'); k.box('black', -.40, .40, .72, 2.06, -.035, .012, 'xXyYz'); k.quad('black', [V(-.40, .72, .012), V(.40, .72, .012), V(.40, 2.06, .012), V(-.40, 2.06, .012)]); k.poster([(-.375, .745, .022), (.375, .745, .022), (.375, 2.035, .022), (-.375, 2.035, .022)], uv(f'p{i}')); k.solid(-.40, .40, 2., -.2, .2); k.lamp(0, 1.4, .5, .3, .1, .22, 0)
def room(k):
    k.amb = .50; g = lambda m, P, U, V_, nu, nv, n: grid(k, m, P, U, V_, nu, nv, n)
    g('plaster:graph', V(-W, 0, -D), V(2 * W, 0, 0), V(0, H, 0), 22, 5, V(0, 0, 1)); g('plaster:graph', V(-W, 0, -.2), V(0, 0, -D + .2), V(0, H, 0), 15, 5, V(1, 0, 0)); g('plaster:graph', V(W, 0, -D), V(0, 0, D - .2), V(0, H, 0), 15, 5, V(-1, 0, 0)); g('plaster:night', V(-W, H, -D), V(2 * W, 0, 0), V(0, 0, D - .1), 20, 13, V(0, -1, 0))
    f = lambda x0, x1, y0, y1: k.box('black', x0, x1, y0, y1, -.18, -.05, 'xXzZYy')                                                                    # frames of the glass front
    for s in (-1, 1):
        a, b = sorted((s * DW, s * W)); f(a, b, 0, .16); f(a, b, H - .14, H); f(a, b, DH, DH + .08); [f(x - .035, x + .035, .16, H - .14) for x in np.linspace(s * (DW + .035), s * (W - .035), 7)]; k.solid(a, b, H, -.22, .03)
    f(-DW, DW, DH, DH + .22); f(-DW, DW, H - .14, H); k.solid(-W - .4, -W + .02, H, -D, 0); k.solid(W - .02, W + .4, H, -D, 0); k.solid(-W - .4, W + .4, H, -D - .4, -D + .02)
    for s in (-1, 1):                                                                                                                                     # side walls: ribs with tubes of light between them, a band of steel at the foot
        for i, z in enumerate(np.arange(-1.6, -D + .8, -2.45)):
            x0, x1 = sorted((s * W, s * (W - .20))); k.box('plaster:coal', x0, x1, 0, H, z - .22, z + .22, 'xXzZ'); c = ('ice', 'cy', 'ice', 'mg')[i % 4]; x0, x1 = sorted((s * (W - .20), s * (W - .225))); k.box(c, x0, x1, .35, H - .5, z - .022, z + .022, 'xXzZ', 1.3); k.lamp(s * (W - .7), 3., z, .1, .1, .75, 0)
        x0, x1 = sorted((s * W, s * (W - .05))); k.box('steel:smoke', x0, x1, 0, .30, -D, -.3, 'xXY')
    # back wall: the big screen in a dark frame, slats at its sides
    z = -D; k.box('black', -6.0, 6.0, .75, 5.75, z, z + .16, 'xXyYZ'); k.poster([(-5.8, .92, z + .20), (5.8, .92, z + .20), (5.8, 5.60, z + .20), (-5.8, 5.60, z + .20)], uv('wall')); [k.box(c, -6.0, 6.0, y, y + .035, z + .16, z + .175, 'Z', 1.3) for y, c in ((.76, 'gold'), (5.70, 'gold'))]; k.lamp(0, 3.2, z + 1.2, 5., .1, 5., 0)
    for s in (-1, 1): a, b = sorted((s * 6.4, s * 19.4)); [k.box('plaster:coal', x, x + .16, .1, H, z, z + .10, 'xXZ') for x in np.arange(a, b, .42)]; led(k, a, z + .24, b, z + .24, H - .35, 'warm', .06); k.lamp((a + b) / 2, H - .4, z + .45, 5.5, .05, 3.2)
    # floor marks that lead from the door to the middle
    for s, c in ((-1, 'cy'), (1, 'mg')): k.box(c, s * 1.85 - .02, s * 1.85 + .02, 0, .012, -7.4, -.6, 'Y', 1.1)
    # ---- the stage: two steps, three rings of light above, a rope of gold around
    with k.at(0, 0, -12.6):
        k.ring('plaster:night', [(3.35, 0), (3.35, .10)], 40, cap=False); k.ring('gold', [(3.36, .035), (3.36, .06)], 40, cap=False, glow=1.2); n = 40; A = np.linspace(0, 2 * pi, n + 1)
        for a, b in zip(A, A[1:]):
            C = lambda r, y, t: V(r * math.cos(t), y, -r * math.sin(t))
            for r0, r1, m, gl in ((3.35, 2.95, 'plaster:coal', 0), (2.95, 2.88, 'gold', 1.15), (2.88, 1.5, 'plaster:night', 0), (1.5, .0, 'plaster:night', 0)): k.quad(m, [C(r0, .10, a), C(r0, .10, b), C(r1, .10, b), C(r1, .10, a)], [V(0, 1, 0)] * 4, gl)
        for r, y, c in ((2.1, 5.1, 'gold'), (3.0, 4.6, 'ice'), (3.9, 5.35, 'cy')):
            for a, b in zip(A, A[1:]):
                C = lambda q, h, t: V(q * math.cos(t), h, -q * math.sin(t)); k.quad(c, [C(r - .05, y, a), C(r - .05, y, b), C(r + .05, y, b), C(r + .05, y, a)], None, 1.5); k.quad(c, [C(r + .05, y, a), C(r + .05, y, b), C(r + .05, y + .07, b), C(r + .05, y + .07, a)], None, 1.3); k.quad(c, [C(r - .05, y, b), C(r - .05, y, a), C(r - .05, y + .07, a), C(r - .05, y + .07, b)], None, 1.3)
            [k.box('black', r * math.cos(t) - .01, r * math.cos(t) + .01, y + .07, H, -r * math.sin(t) - .01, -r * math.sin(t) + .01, 'xXzZ') for t in (.5, 2.6, 4.7)]
        k.lamp(0, 5., 0, 2.4, 2.4, 22.)
        for i in range(12):
            t = (i + .5) * pi / 6; x, zz = 3.85 * math.cos(t), -3.85 * math.sin(t); k.ring('steel:gold', [(.13, 0), (.12, .025), (.022, .03), (.022, .92), (.04, .95), (.0, .99)], 7) if False else None
            with k.at(x, 0, zz): k.ring('steel:gold', [(.13, 0), (.12, .025), (.02, .035), (.02, .92), (.035, .95), (.005, .985)], 7, cap=False)
            u = t + pi / 6; p, q = V(x, .88, zz), V(3.85 * math.cos(u), .88, -3.85 * math.sin(u)); k.tube('red', [p, (p * .7 + q * .3) - V(0, .15, 0), (p * .3 + q * .7) - V(0, .15, 0), q], .018, 4)
        for a, b in ((3.95, 1.5), (3.2, 2.75), (1.9, 3.7)): k.solid(-a, a, 1., -b, b)
    with k.at(3.4, 0, -7.6, .30): panel(k, 3)
    # ---- the other cars: a low dais, its frame of light, its panel
    for i, q in enumerate(CARS[:3]):
        x, z, a = q['at']; s = -1 if x < 0 else 1
        with k.at(x, 0, z, a):
            k.box('plaster:night', -1.45, 1.45, .0, .05, -2.75, 2.75, 'xXzZY'); c = ('cy', 'mg', 'ice')[i]; k.box(c, -1.47, 1.47, .012, .032, -2.77, 2.77, 'xXzZ', 1.25); frame(k, 1.15, 2.3, 4.5, 'ice')
            for zz in (-1.6, 0., 1.6): k.solid(-1.0, 1.0, 1.1, zz - .75, zz + .75)
            with k.at(-s * 2.25, 0, 1.75, 0): panel(k, i)
    for x, z in ((-8.2, -10.6), (8.2, -10.6), (-8.2, -20.2), (8.2, -20.2)):                                                                                # columns with an edge of light
        k.box('steel:coal', x - .19, x + .19, 0, H, z - .19, z + .19, 'xXzZ'); [k.box('ice', x + a * .195 - .012, x + a * .195 + .012, .1, H - .1, z + .195, z + .21, 'xXZ', 1.2) for a in (-1, 1)]; k.solid(x - .2, x + .2, H, z - .2, z + .2)
    # ---- sales desk (right, at the back), a lounge (left)
    with k.at(13.2, 0, -20.4):
        vase = k.vase; k.vase = lambda *a, **b: None; k.reception(4.4, 'nero', 'steel:smoke'); k.vase = vase; k.lamp(0, 4.6, .4, 1.8, .3, 6.5); led(k, -2.2, .5, 2.2, .5, 4.7, 'ice', .09, .07, 1.5); led(k, -1.6, -.2, 1.6, -.2, 5.1, 'cy', .06, .06, 1.4)
        for x in (-1.15, 1.15):
            with k.at(x, 0, 2.1, pi + (.25 if x < 0 else -.25)): k.lounge('leather:clayd' if x < 0 else 'leather:petrol'); k.solid(-.4, .4, .8, -.4, .4)
    k.box('black', 11.4, 15.0, 3.0, 4.0, -D + .10, -D + .22, 'xXyYZ'); k.poster([(11.5, 3.03, -D + .26), (14.9, 3.03, -D + .26), (14.9, 3.97, -D + .26), (11.5, 3.97, -D + .26)], uv('ventas'))
    with k.at(-13.4, 0, -21.6):
        k.rug(6.2, 4.4, 'linen:smoke', 'linen:night')
        with k.at(0, 0, -1.55): k.sofa('leather:snow', 3.0, 3, 'linen:petrol'); k.solid(-1.5, 1.5, .8, -.5, .5)
        with k.at(-2.35, 0, .35, pi / 2): k.sofa('leather:snow', 2.0, 2, 'linen:clay'); k.solid(-1., 1., .8, -.5, .5)
        k.coffee('nero', 'walnut'); k.solid(-.4, .8, .45, -.4, .5); k.lamp(0, 4.4, 0, 1., 1., 7.); led(k, -1.2, -1.2, 1.2, -1.2, 4.6, 'warm', .08, .07, 1.4); led(k, -1.2, 1.2, 1.2, 1.2, 4.6, 'warm', .08, .07, 1.4)
    for x, z, h, sd in ((-18.7, -24.6, 3.0, 1), (-7.2, -24.6, 2.6, 2), (18.6, -24.4, 3.0, 3), (18.7, -12.4, 2.6, 4), (-18.8, -10.8, 2.6, 5), (18.7, -1.6, 2.4, 6), (-18.7, -1.6, 2.4, 7)):
        with k.at(x, 0, z): k.plant(h, sd, 'plaster:snow', 14); k.solid(-.25, .25, .6, -.25, .25)
    for z in (-3.2, -8.4, -17.6, -22.4): led(k, -18.8, z, -6.5, z, H - .22, 'ice', .06, .08, 1.3); led(k, 6.5, z, 18.8, z, H - .22, 'ice', .06, .08, 1.3)
    for x in (-13, -4.5, 4.5, 13):
        for z in (-3.5, -9., -17., -22.5): k.lamp(x, H - .3, z, 3., .1, 7.)
def shadows():
    """boxes that stand for the cars while the light of the floor is worked out"""
    k = PI.Kit(1); out = []
    for q in CARS:
        x, z, a = q['at']; x_, y_ = (.85, 2.1) if q['kind'] == 'nube' else (1.35, 1.75)
        with k.at(x, 0, z, a):
            P = lambda *p: k.w(V(*p)); y0, y1 = (.22, .95) if q['kind'] == 'nube' else (.26, .9)
            out += [[P(-x_, y0, y_), P(x_, y0, y_), P(x_, y0, -y_), P(-x_, y0, -y_)], [P(-x_, y1, y_), P(x_, y1, y_), P(x_, y1, -y_), P(-x_, y1, -y_)]] + [[P(a_, y0, b_), P(c_, y0, d_), P(c_, y1, d_), P(a_, y1, b_)] for a_, b_, c_, d_ in ((-x_, y_, x_, y_), (x_, y_, x_, -y_), (x_, -y_, -x_, -y_), (-x_, -y_, -x_, y_))]
    return out
# ---------------------------------------------------------------- outside: a dark blade of a roof over glass, light on every edge
def outside(me, k):
    X, B = 21.6, -27.6; box = lambda m, *b, f='xXyYzZ': me.box(m, V(b[0], b[2], b[4]), V(b[1], b[3], b[5]), f)
    P0, P1 = [(-X, B), (X, B), (X, 2.2), (0, 5.6), (-X, 2.2)], [(-X - .5, B - .5), (X + .5, B - .5), (X + .5, 3.0), (0, 6.6), (-X - .5, 3.0)]; y0, y1, y2 = 6.25, 6.55, 7.25
    def ring(m, A, ya, C, yb):
        for i in range(len(A)):
            a, b = A[i], A[(i + 1) % len(A)]; c, d = C[i], C[(i + 1) % len(A)]; p = [V(a[0], ya, a[1]), V(b[0], ya, b[1]), V(d[0], yb, d[1]), V(c[0], yb, c[1])]; n = np.cross(p[1] - p[0], p[3] - p[0]); mid = (p[0] + p[1]) / 2 - V(0, ya, -12); n = n if np.dot(n, V(mid[0], 0, mid[2])) > 0 else -n; n = n / np.linalg.norm(n); u = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]); me.quad(m, p, n, u, [(0, 0), (1, 0), (1, 1), (0, 1)])
    def lid(m, A, y, up):
        q = me.part(m); b = len(q['p']); [(q['p'].append(V(x, y, z)), q['n'].append(V(0, up, 0)), q['t'].append((1., 0, 0, 1.)), q['u'].append((x * .1, z * .1))) for x, z in A]; q['i'] += [v for i in range(1, len(A) - 1) for v in ((b, b + i, b + i + 1) if up < 0 else (b, b + i + 1, b + i))]
    ring('ex_muro', P0, y0, P1, y1); ring('ex_cian', P1, y1, P1, y1 + .10); ring('ex_muro', P1, y1 + .10, P1, y2 - .08); ring('ex_rosa', P1, y2 - .08, P1, y2); lid('ex_claro', P0, y0, -1); lid('ex_muro', P1, y2, 1)
    for s in (-1, 1):
        a, b = sorted((s * 19.85, s * 20.25)); box('ex_muro', a, b, 0, y0, -26.2, .15)
        for z in np.arange(-25.4, -.6, 3.1): a, b = sorted((s * 20.25, s * 20.62)); box('ex_claro', a, b, 0, y0, z, z + 1.5, f='xXzZ'); a, b = sorted((s * 20.25, s * 20.29)); box('ex_cian' if s < 0 else 'ex_rosa', a, b, .3, y0 - .3, z + 2.26, z + 2.34, f='xXzZ')
        q = V(s * 20.05, 0, .1); a, b = s * 20.05, s * 20.9                                                                                                  # slanted blades that carry the canopy
        P = [V(s * 19.9, 0, .15), V(s * 20.6, 0, .15), V(s * 21.4, y0, 2.0), V(s * 20.3, y0, 2.0)]; R = [p + V(0, 0, .55) for p in P]; pr = lambda p, n: me.quad('ex_claro', p, n, V(1, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]); pr(R, V(0, -.28, 1)); pr(P, V(0, .28, -1)); pr([P[0], R[0], R[3], P[3]], V(-s, 0, 0)); pr([P[1], R[1], R[2], P[2]], V(s, 0, 0))
    box('ex_muro', -20.25, 20.25, 0, y0, -26.6, -26.2); [box('ex_claro', x, x + 2.2, .0, y0, -26.95, -26.6, f='xXz') for x in np.arange(-19, 18, 4.)]; box('ex_rosa', -20, 20, 3.0, 3.08, -26.66, -26.6, f='zYy')
    for i, (x, z) in enumerate(((-9, -8), (4, -17), (11, -9))): box('ex_claro', x, x + 3.4, y2, y2 + 1.1, z, z + 2.4)
    k.poster([(-9.6, 7.45, 4.4), (9.6, 7.45, 4.4), (9.6, 10.26, 4.4), (-9.6, 10.26, 4.4)], uv('sign')); box('ex_muro', -9.8, 9.8, 7.35, 10.36, 4.05, 4.36); [box('ex_muro', x - .1, x + .1, y2, 7.4, 3.9, 4.2) for x in (-7, 0, 7)]
    # forecourt: polished paving, lines of light to the door, delivery bay, pylon
    box('ex_piso', -20.5, 20.5, -.03, -.004, .0, 26.5, f='Y'); [box('ex_cian' if s < 0 else 'ex_rosa', *sorted((s * 2.3, s * 2.42)), -.004, .008, 1., 26., f='Y') for s in (-1, 1)]
    for a, b, c, d in ((9.5, 18.5, 10., 10.12), (9.5, 18.5, 14.4, 14.52), (9.5, 9.62, 10., 14.5), (18.38, 18.5, 10., 14.5)): box('ex_luz', a, b, -.004, .006, c, d, f='Y')
    k.poster([(11.6, .008, 16.1), (16.4, .008, 16.1), (16.4, .008, 14.9), (11.6, .008, 14.9)], uv('entrega'))
    box('ex_muro', -17.2, -14.8, 0, 7.6, 21.4, 22.0); k.poster([(-17., 1.9, 22.02), (-15., 1.9, 22.02), (-15., 6.34, 22.02), (-17., 6.34, 22.02)], uv('pil')); k.poster([(-15., 1.9, 21.38), (-17., 1.9, 21.38), (-17., 6.34, 21.38), (-15., 6.34, 21.38)], uv('pil')); [box('ex_cian' if x < -16 else 'ex_rosa', x - .05, x + .05, 0, 7.6, 21.98, 22.03, f='Z') for x in (-17.05, -14.95)]; [box('ex_cian' if x < -16 else 'ex_rosa', x - .05, x + .05, 0, 7.6, 21.37, 21.40, f='z') for x in (-17.05, -14.95)]
    k.solid(-17.3, -14.7, 7.6, 21.3, 22.1)
def closed(me):
    n = 7
    for s in (-1, 1):
        for a, b in zip(np.linspace(s * 0, s * W, n), np.linspace(s * 0, s * W, n)[1:]): x0, x1 = sorted((a, b)); me.box('ex_fondo', V(x0 + .05, .1, -.3), V(x1 - .05, 6.2, -.2), 'Z'); me.box('ex_luz', V(x0 + .6, 5.0, -.2), V(x1 - .6, 5.12, -.19), 'Z')
# ---------------------------------------------------------------- cars
def load(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; A, S = j['accessors'], j['bufferViews']; CT = {5120: 'i1', 5122: '<i2', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def get(i):
        a = A[i]; v = S[a['bufferView']]; t = np.dtype(CT[a['componentType']]); c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', c * t.itemsize); r = np.frombuffer(B[o:o + st * (a['count'] - 1) + c * t.itemsize], 'u1'); x = r[np.arange(a['count'])[:, None] * st + np.arange(c * t.itemsize)].copy().view(t).reshape(-1, c); x = x.astype('f4') / {'i': np.iinfo(t).max, 'u': np.iinfo(t).max}[t.kind] if a.get('normalized') else x; return x
    return {nd['name']: [(j['materials'][p['material']], get(p['attributes']['POSITION']).astype('f8'), get(p['attributes']['NORMAL']).astype('f8'), get(p['indices']).ravel().astype(int)) for p in j['meshes'][nd['mesh']]['primitives']] for nd in j['nodes'] if 'mesh' in nd}
PALE = []                                                                         # small colours of the parts: cells of a picture of 64 x 64
def cell(c):
    c = tuple(round(float(v), 3) for v in c[:3])
    if c not in PALE: PALE.append(c)
    i = PALE.index(c); assert i < 64; return ((i % 8 + .5) / 8, (i // 8 + .5) / 8)
def add(me, m, p, n, t, u=None, uvc=None):
    n = np.nan_to_num(np.asarray(n, float)); n[np.linalg.norm(n, axis=1) < 1e-6] = (0, 1, 0)
    q = me.part(m); b = len(q['p']); q['p'] += list(p); q['n'] += list(n); q['t'] += [(1., 0., 0., 1.)] * len(p); q['u'] += list(map(tuple, uvc)) if uvc is not None else [u or (0., 0.)] * len(p); q['i'] += list(map(int, np.asarray(t).ravel() + b))
def rough_of(g): return g['pbrMetallicRoughness'].get('roughnessFactor', 1)
def thin(p, n, t, keep):
    """fewer triangles, flat normals"""
    import fast_simplification as fs
    w, inv = np.unique(np.round(p, 4), axis=0, return_inverse=True); f = inv.ravel()[np.asarray(t).reshape(-1, 3)]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; a, b = fs.simplify(w.astype('f4'), f.astype('i4'), target_reduction=1 - keep, agg=6)
    if not len(b): return p[:0], n[:0], np.zeros(0, int)
    g = np.cross(a[b[:, 1]] - a[b[:, 0]], a[b[:, 2]] - a[b[:, 0]]); L = np.linalg.norm(g, axis=1, keepdims=True); b = b[L[:, 0] > 1e-9]; g = (g / np.maximum(L, 1e-9))[L[:, 0] > 1e-9]; return a[b].reshape(-1, 3), np.repeat(g, 3, 0), np.arange(3 * len(b))
def nube(me, lod):
    P = lambda f: load(f'{ROOT}/../assets/models/park/nube_{f}.glb'); body = P('cuerpo')['Nube_cuerpo' + ('_LOD1' if lod else '')]
    def put(prims, at, ry=0.):
        for g, p, n, t in prims:
            m = g['name']
            if m.startswith(('auto_d_', 'auto_arc_')) or m in ('auto_sombra', 'auto_pantalla'): continue
            c = g['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1])
            if not lod and abs(at[0]) > 1 and m in ('auto_goma', 'auto_disco'): p, n, t = thin(p, n, t, .35)
            if lod and len(t) > 300 and (abs(at[0]) > 1 or m in ('auto_cuero', 'auto_tablero_tela', 'auto_mate', 'auto_linea', 'auto_negro')): p, n, t = thin(p, n, t, .16 if abs(at[0]) > 1 else .4)
            q = p + np.array(at)
            if m == 'auto_pintura': add(me, 'ex_pintura', q, n, t)
            elif m in ('auto_vidrio', 'auto_parabrisas'): add(me, 'ex_vidrio', q, n, t)
            elif m in ('auto_led', 'auto_retro'): add(me, 'ex_faro', q, n, t)
            elif m in ('auto_led_rojo', 'auto_freno'): add(me, 'ex_rojo', q, n, t)
            elif m in ('auto_led_teal', 'auto_ambiente'): add(me, 'ex_teal', q, n, t)
            else: add(me, 'ex_brillo' if rough_of(g) < .45 else 'ex_mate', q, n, t, cell(c))
    put(body, (0, 0, 0)); put(next(iter(P('puerta').values())), (.86, 0, -.90)); lod or put(next(iter(P('volante').values())), (.055, .700, -.37))
    for x in (1.44, -1.42):
        for s, c in ((-1, 'i'), (1, 'd')): put(next(iter(P('rueda_' + c).values())), (x, .355, s * .835)); lod or put(next(iter(P('freno_' + c).values())), (x, .355, s * .835))
FK = dict(oro=('ex_brillo', (.72, .40, .13)), llanta=('ex_brillo', (.03, .03, .034)), carbono=('ex_brillo', (.030, .030, .034)), negro=('ex_mate', (.008, .008, .009)), pintura2=('ex_brillo', (.115, .022, .180)), goma=('ex_mate', (.014, .014, .015)), disco=('ex_brillo', (.25, .24, .24)), cian=('ex_teal', None), rojo=('ex_rojo', None))
def flecha(me, lod):
    c = np.load(f'{FLE}/cuerpo_lod.npz'); R = lambda p, s=1: np.stack([p[:, 0], p[:, 2], -p[:, 1] * s], 1)                                                      # x forward, y left, z up -> x forward, y up, z right
    for s in (1, -1):
        for part in 'fr': k = f'{lod}{part}'; t = c[k + 't']; add(me, f'ex_flecha{k}', R(c[k + 'p'], s), R(c[k + 'n'], s), t if s > 0 else t[:, ::-1], uvc=c[k + 'u'])
    q = np.load(f'{FLE}/partes.npz')
    for n in sorted({k.split('|')[0] for k in q}):
        if n.startswith('brasa') or n not in FK: continue
        p, m = q[n + '|p'], q[n + '|n']; t = np.arange(len(p)).reshape(-1, 3)
        if lod and len(t) > 200:                                                  # from afar: every triangle welded and thinned
            import fast_simplification as fs; w, inv = np.unique(np.round(p, 4), axis=0, return_inverse=True); a, b = fs.simplify(w.astype('f4'), inv.reshape(-1, 3).astype('i4'), target_reduction=.72, agg=6); p = a[b].reshape(-1, 3); g = np.cross(a[b[:, 1]] - a[b[:, 0]], a[b[:, 2]] - a[b[:, 0]]); m = np.repeat(g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9), 3, 0); t = np.arange(len(p)).reshape(-1, 3)
        w, i0, inv = np.unique(np.round(np.concatenate([p * 5000, m * 40], 1)).astype('i8'), axis=0, return_index=True, return_inverse=True); mt, col = FK[n]; add(me, mt, R(p[i0]), R(m[i0]), inv.reshape(-1, 3), cell(col) if col else None)
def make(tex, out):
    global OUT; OUT = out; src = open(f'{ROOT}/gen_park_models.py').read().split('# ================================================================ STREETS')[0]; g = {'__file__': f'{ROOT}/gen_park_models.py', '__name__': 'base'}; keep = sys.argv; sys.argv = ['x', tex, out]; exec(compile(src, 'gen', 'exec'), g); sys.argv = keep; Mesh, glb = g['Mesh'], g['glb']
    k = PI.Kit(7); k.pics = []; k.poster = lambda P, u=(0, 0, 1, 1): k.pics.append(([k.w(V(*p)) for p in P], u)); room(k); extra = shadows(); keep_scene = k._scene; k._scene = lambda e=(): keep_scene(list(e) + extra)
    def pics(me, L):
        for P, (x0, y0, x1, y1) in L: me.quad('afiche', P, np_unit(P), (P[1] - P[0]) / max(1e-6, float(np.linalg.norm(P[1] - P[0]))), [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])
    me = Mesh(); k.bake(me, 'interior', [[V(-W, 0, 0), V(W, 0, 0), V(W, 0, -D), V(-W, 0, -D)]]); PI.floor(k, me, 'int_negro', -W - .1, W + .1, -D, 0., H, .0, core=False); pics(me, k.pics); k.pics.clear(); picture(f'{tex}/local_autos.jpg'); ca_ = Mesh(); outside(ca_, k); pics(ca_, k.pics); cf = Mesh(); closed(cf)
    vd = Mesh(); [vd.quad('vidriera', [V(a, c, -.10), V(b, c, -.10), V(b, d, -.10), V(a, d, -.10)], V(0, 0, 1), V(1, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]) for a, b, c, d in ((-W, -DW, .16, H - .1), (DW, W, .16, H - .1), (-DW, DW, DH + .2, H - .1))]
    leaf = PI.Kit(1); w = 2.05; [leaf.box('steel', a, b, c, d, -.025, .025) for a, b, c, d in ((0, .06, 0, DH), (w - .06, w, 0, DH), (.06, w - .06, 0, .12), (.06, w - .06, DH - .09, DH))]; leaf.box('steel', .13, .17, .7, 2.1, .025, .07); leaf.lamp(.5, 4, 2, 1, 1, 3.); leaf.lamp(.5, 4, -2, 1, 1, 3.); pu = Mesh(); leaf.bake(pu, 'interior'); pu.quad('vidriera', [V(.06, .1, 0), V(w - .06, .1, 0), V(w - .06, DH - .08, 0), V(.06, DH - .08, 0)], V(0, 0, 1), V(1, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)])
    S = {'IN0': me, 'VD': vd, 'PU': pu, 'CA': ca_, 'CF': cf}
    for l in (0, 1): S[f'NU{l}'] = Mesh(); nube(S[f'NU{l}'], l); S[f'FL{l}'] = Mesh(); flecha(S[f'FL{l}'], l)
    im = np.zeros((64, 64, 3), 'f4'); [im.__setitem__((slice(i // 8 * 8, i // 8 * 8 + 8), slice(i % 8 * 8, i % 8 * 8 + 8)), c) for i, c in enumerate(PALE)]; im = np.where(im <= .0031308, im * 12.92, 1.055 * np.maximum(im, 1e-9) ** (1 / 2.4) - .055); cv2.imwrite(f'{tex}/ex_paleta.png', (im[..., ::-1] * 255).round().astype('u1')); un = lambda *c: dict(base=c, unlit=1, rough=.9)
    M = dict(interior=dict(unlit=1, rough=.9), int_negro=dict(base=(.215, .225, .27), unlit=1, rough=.08), afiche=dict(tex='local_autos.jpg', unlit=1, rough=.9), ex_muro=dict(base=(.24, .25, .29), rough=.35), ex_claro=dict(base=(.50, .52, .56), rough=.55), ex_piso=dict(base=(.25, .26, .29), rough=.36), ex_cian=un(.45, .95, 1.), ex_rosa=un(1., .42, .72), ex_luz=un(.93, .97, 1.), ex_fondo=un(.13, .16, .21),
             ex_pintura=dict(base=(.7, .7, .7), rough=.075), ex_brillo=dict(tex='ex_paleta.png', rough=.14), ex_mate=dict(tex='ex_paleta.png', rough=.86), ex_faro=dict(base=(.7, .72, .74), emis=(.95, .98, 1.), power=1.6, rough=.7), ex_rojo=dict(base=(.72, .05, .06), emis=(1., .08, .10), power=1.0, rough=.7), ex_teal=dict(base=(.17, .73, .63), emis=(.25, 1., .86), power=1.2, rough=.7),
             **{f'ex_flecha{l}{p}': dict(tex=f'{FLE}/flecha{l}_{p}.jpg', emisTex=f'{FLE}/flecha{l}_{p}_luz.jpg', emis=(1, 1, 1), power=2.2, rough=.11) for l in (0, 1) for p in 'fr'}, vidriera=dict(base=(.30, .40, .44), alpha=.10, rough=.12), ex_vidrio=dict(base=(.10, .12, .13), alpha=.55, rough=.05))
    used = {m for x in S.values() for m in x.m}; glb(f'{out}/local_autos.glb', {a: b for a, b in M.items() if a in used}, {n + '_NOLOD': x for n, x in S.items()}, [(n, n + '_NOLOD', (0, 0, 0), 0, 1) for n in S])
    json.dump(dict(solids=[[round(float(v), 3) for v in q] for q in k.solids], floor=6, half=W, depth=D, height=H, door=DW, leaf=2.05, look=dict(x=W), cars=[dict(q, at=list(q['at']), color=list(q['color']) if q['color'] else None) for q in CARS], bay=[14., 12.2]), open(f'{out}/local_autos.json', 'w'), ensure_ascii=False)
    print({n: x.tris() for n, x in S.items()}, len(k.solids), 'solids', len(k.lamps), 'lamps', len(PALE), 'colours', os.path.getsize(f'{out}/local_autos.glb') // 1024, 'KB')
if __name__ == '__main__': make(*sys.argv[1:3])
