"""24 h pharmacy and convenience store: drink fridges on the left, dermocosmetics on the right, two gondolas, till by the door, dispensing counter with the lit cross at the back."""
import math, os, subprocess, tempfile
import numpy as np
from base import shell
import park_interiors as PI
FLOOR = 'int_stone'
V = PI.V; pi = math.pi
# ---------------------------------------------------------------- products: (name, line below, box colour, band colour, ink, pattern)
GOODS = [('Dormil', '眠り 20', '2b3f86', 'f2f4f8', 'ffffff', 0), ('Tosenix', 'jarabe', 'd8433c', 'ffe9c8', 'ffffff', 1), ('VITA-C', '1000 mg', 'f08a24', 'fff3d6', 'ffffff', 2), ('Mentha', 'ミント', '1f9d78', 'd9fff0', 'ffffff', 3),
         ('Calma', 'té 茶', 'cfe8dc', '2f8f6c', '1c5b46', 1), ('Niebla', 'nasal', '39a9d6', 'ffffff', 'ffffff', 0), ('Zinkor', '亜鉛', 'e9edf0', '3c6fd0', '23408a', 2), ('Rosalma', 'crema', 'ef6f9e', 'ffe3ee', 'ffffff', 3),
         ('Kazan', '風邪薬', 'f4d03a', 'c0392b', '7c1d14', 0), ('Oftal', '目薬', 'e8f5fb', '16a5c0', '0d6172', 3), ('Ibelan', '400', 'f6f6f4', 'e0483c', 'a3231b', 1), ('Hierro', '鉄分', '8b2f4b', 'f5c6d2', 'ffffff', 2),
         ('Lunaria', 'noche', '4b2f7a', 'e2c9ff', 'ffffff', 3), ('Aloe+', '保湿', '9ed36a', 'ffffff', '27551a', 0), ('Dentia', '歯みがき', 'dff3f5', '11a39a', '0b5f5a', 2), ('Omega', '3-6-9', 'f7b32b', '275a7a', '143a52', 1),
         ('Nubia', 'algodón', 'f5e6ee', 'd64b92', '8d215a', 0), ('Magna', 'Mg 375', '16808f', 'c9f6f2', 'ffffff', 1), ('Solei', 'FPS 50', 'ffcf5c', 'ef6a2f', '8a3208', 3), ('Curita', '絆創膏', 'f3c9a4', 'c2503a', '7c2616', 0),
         ('Pulmar', 'menta', '0f6a5a', '9ff0c8', 'ffffff', 2), ('Biotik', '乳酸菌', 'f0f0fa', '7a5bd0', '43308a', 3), ('Termox', '温', 'b52f2f', 'ffd3a0', 'ffffff', 3), ('Azulén', 'gel', '2f6fd0', 'bfe4ff', 'ffffff', 1)]
for i, g in enumerate(GOODS): PI.PAL[f'fg{i}'] = g[2]
PI.PAL.update(fmat='56707a', fgreen='2fe08a', fcyan='54e6f2', fmag='ff4fb0', fwhite='eef4f3', fpanel='dfeae8', fmint='a9d8c8', fdark='1d2c30', fteal='1c5f60', ftag='f7f7ee')
P = lambda x, y, w, h: (x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024)
good = lambda i: P(2 + (i % 8) * 64, 338 + i // 8 * 84, 60, 80)
SNACK, WASH, CREAM = P(0, 2, 512, 108), P(0, 114, 512, 108), P(0, 226, 512, 108); DRINK = [P(512, 2 + 112 * i, 512, 108) for i in range(4)]; DRAWER = P(514, 450, 252, 220); MAGS = P(770, 450, 252, 220); BUDS = P(0, 590, 512, 80)
CARE = P(2, 594, 252, 60); SIGN_A, SIGN_B = P(2, 674, 508, 92), P(514, 674, 508, 92); AISLE = [P(2 + 256 * i, 770, 252, 60) for i in range(4)]; POST = [P(2 + 128 * i, 834, 124, 188) for i in range(3)]; KIOSK = P(386, 834, 124, 188)
HEAD = [P(514, 834 + 40 * i, 508, 36) for i in range(3)]; TAGS = P(512, 954, 512, 12); POS, PRES, TURN, CANDY = P(514, 970, 92, 52), P(610, 970, 92, 52), P(706, 970, 188, 52), P(898, 970, 124, 52)
def sub(uv, a, b, c=0., d=1.): x0, y0, x1, y1 = uv; return (x0 + (x1 - x0) * a, y0 + (y1 - y0) * c, x0 + (x1 - x0) * b, y0 + (y1 - y0) * d)
def face(k, x0, x1, y0, y1, z, uv): k.poster([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], uv)
def pack(k, i, x, y, z, w, h, d, f='xXY'): k.box(f'fg{i}', x, x + w, y, y + h, z - d, z - .004, f); face(k, x, x + w, y, y + h, z, good(i))
def flask(k, i, x, y, z, w, h, d): pack(k, i, x, y, z, w, h * .78, d); k.box('fwhite' if i % 2 else 'fdark', x + w * .3, x + w * .7, y + h * .78, y + h, z - d * .75, z - d * .25, 'xXZY')
def row(k, x0, x1, y, z, h, seed, depth=.13):
    """one shelf of real little boxes, each product two to four times side by side"""
    r = np.random.default_rng(seed); x = x0 + .03
    while x < x1 - .15:
        i = int(r.integers(len(GOODS))); w = r.uniform(.125, .185); q = h * r.uniform(.66, .86); f = r.random() < .3
        for _ in range(int(r.integers(2, 5))):
            if x + w > x1 - .02: break
            (flask if f else pack)(k, i, x, y, z - r.uniform(0, .03), w * (.72 if f else 1), q, depth); x += w * (.72 if f else 1) + r.uniform(.006, .014)
        x += r.uniform(.01, .05)
def board(k, w, y, z0, z1, u=0.):
    k.box('fwhite', -w/2, w/2, y - .03, y, z0, z1, 'ZYy'); L = min(1., w / 2.2); face(k, -w/2, w/2, y - .034, y + .012, z1 + .008, sub(TAGS, u * (1 - L), u * (1 - L) + L))
def bays(k, w, ys, top, d, kinds, seed, led=True):
    """shelving that faces +z with its back at z=0; kinds: a number = little boxes, a picture = printed strip"""
    k.quad('fpanel', [V(-w/2, .1, .01), V(w/2, .1, .01), V(w/2, top, .01), V(-w/2, top, .01)]); k.box('fdark', -w/2, w/2, 0, .10, .02, d - .04, 'Z')
    for j, y in enumerate(ys):
        dd = d if j == 0 else d - .06; h = (ys[j + 1] if j + 1 < len(ys) else top) - y - .05; board(k, w, y, .01, dd, (j * .37 + seed * .21) % 1); q = kinds[j % len(kinds)]
        if q is None: row(k, -w/2, w/2, y, dd - .03, h, seed * 10 + j)
        else:
            n = max(1, round(w / 1.35))
            n *= 2; o = (seed + j) % 2
            for a in range(n): x0 = -w/2 + .02 + a * (w - .04) / n; e = (a // 2 + a + o) % 2 / 2; face(k, x0, x0 + (w - .04) / n, y, y + min(h, .31), dd - .05 - .03 * (a % 2), sub(q, e, e + .5))
        if led and j: k.box('cool', -w/2 + .03, w/2 - .03, y - .036, y - .031, dd - .07, dd - .05, 'y', 1.3)
def gondola(k, L, seed, sg):
    """two sided, long along z, with a loaded end towards the door"""
    ys = (.14, .50, .84, 1.16)
    for s in (-1, 1):
        with k.at(0, 0, 0, s * pi / 2): bays(k, L, ys, 1.50, .42, [WASH, None, None, None] if s * sg > 0 else [None, None, SNACK, None] if sg > 0 else [None, SNACK, None, None], seed + s, False)
    k.box('fteal', -.03, .03, .1, 1.56, -L/2, L/2, 'Y'); k.box('fgreen', -.012, .012, 1.56, 1.575, -L/2, L/2, 'xXY', 1.1)
    for s in (0, 1):
        with k.at(0, 0, (1 - 2 * s) * L/2, s * pi): k.box('fwhite', -.44, .44, 0, 1.56, -.02, .02, 'xXZY'); k.box('fmag' if s == 0 else 'fcyan', -.44, .44, 1.50, 1.52, .021, .03, 'Z', 1.2)
    with k.at(0, 0, -L/2 - .02, pi): panel(k, -.30, .30, .42, 1.32, .035, POST[2 if sg > 0 else 0], 'fteal'); k.box('fdark', -.44, .44, .0, .10, .0, .02, 'Z')
    with k.at(0, 0, L/2 + .02):                                                                                                 # offer at the head
        k.box('fteal', -.40, .40, 0, .16, 0, .34, 'xXZ', top='fwhite')
        for j, (y, i) in enumerate(((.16, 2), (.62, 18), (1.04, 7))):
            if j: k.box('fwhite', -.40, .40, y - .03, y, .02, .30, 'xXZYy')
            for a in range(4): pack(k, i, -.37 + a * .19, y, .29 - .012 * (a % 2), .17, .25 if j else .30, .15)
            if not j: [pack(k, i, -.28 + a * .19, y + .30, .27, .17, .10, .13) for a in range(3)]
    k.solid(-.44, .44, 1.5, -L/2 - .02, L/2 + .36)
def fridge(k, n, w=1.04):
    """glass fronted drink cabinets: lit shelves behind black frames"""
    W = n * w; D = .72; H = 2.45; k.box('fdark', -W/2, W/2, 0, .22, 0, D, 'xXZ'); k.box('fwhite', -W/2 - .04, W/2 + .04, H - .30, H, 0, D + .03, 'xXYy'); face(k, -W/2 - .04, W/2 + .04, H - .30, H, D + .03, HEAD[0]); k.box('fcyan', -W/2 - .04, W/2 + .04, H - .325, H - .30, D - .02, D + .02, 'yZ', 1.3)
    k.quad('cool', [V(-W/2, .22, .06), V(W/2, .22, .06), V(W/2, H - .3, .06), V(-W/2, H - .3, .06)], None, .42)
    for i in range(n + 1): x = -W/2 + i * w; k.box('fwhite' if i in (0, n) else 'steel', x - .02, x + .02, .22, H - .30, 0 if i in (0, n) else .40, D, 'xXZ')
    for i in range(n):
        a, b = -W/2 + i * w + .02, -W/2 + (i + 1) * w - .02; [k.box('cool', x, x + .018, .30, H - .36, D - .10, D - .08, 'Z' + f, 1.45) for x, f in ((a + .004, 'X'), (b - .022, 'x'))]
        for j in range(5):
            y = .30 + j * .365; k.box('steel', a, b, y - .025, y, .08, D - .16, 'ZY'); q = DRINK[(i * 2 + j) % 4]; u = .5 * ((i + j) % 2); h = .30; face(k, a + .03, b - .03, y, y + h, D - .20, sub(q, u, u + .5)); face(k, a + .03, b - .03, y + .01, y + h, D - .38, sub(q, .5 - u, 1 - u)); face(k, a, b, y - .030, y + .008, D - .152, sub(TAGS, .1 * i, .1 * i + .47))
        [k.box('black', *q, 'xXZyY') for q in ((a, a + .035, .24, H - .33, D, D + .03), (b - .035, b, .24, H - .33, D, D + .03))]; [k.box('black', a + .035, b - .035, y, y + .04, D, D + .03, 'ZYy') for y in (.24, H - .37)]; h = b - .10 if i % 2 == 0 else a + .10; k.box('steel', h - .012, h + .012, .85, 1.55, D + .045, D + .07, 'xXZYy'); [k.box('steel', h - .01, h + .01, y, y + .02, D + .03, D + .045, 'xXyY') for y in (.88, 1.50)]
    k.lamp(0, 1.9, D + .25, W * .45, .05, .9, 0); k.solid(-W/2 - .04, W/2 + .04, H, 0, D + .06)
def till(k):
    """checkout, the customer stands at +z"""
    k.box('fwhite', -1.05, 1.05, .08, .92, -.36, .34, 'xXZz'); k.box('fdark', -1.0, 1.0, 0, .08, -.30, .28, 'xXzZ'); k.rbox('marble', -1.10, 1.10, .92, .97, -.40, .40, .02); k.box('fgreen', -1.05, 1.05, .86, .875, .341, .35, 'Z', 1.2); panel(k, -.45, .95, .44, .54, .375, HEAD[2], 'fgreen', .02, .34)
    for i, (x, n) in enumerate(((-.99, 3),)):                                                                         # sweets in front of the till
        for j in range(n): k.box('fmint', x, x + .36, .16 + j * .24, .175 + j * .24, .34, .46, 'xXZYy'); face(k, x, x + .36, .175 + j * .24, .175 + j * .24 + .15, .43, CANDY)
    with k.at(.30, .97, -.10, pi): k.box('black', -.05, .05, 0, .12, -.03, .03, 'xXzZ'); k.quad('fdark', [V(.235, .11, -.03), V(-.235, .11, -.03), V(-.235, .41, -.03), V(.235, .41, -.03)]); panel(k, -.22, .22, .12, .40, 0, POS, b=.015, back=-.03); k.box('fdark', -.22, .22, 0, .015, .08, .26, 'xXZY')
    with k.at(.02, .97, .22, -.25): k.box('black', -.045, .045, 0, .16, -.03, .03); k.box('fcyan', -.035, .035, .08, .14, .031, .034, 'Z', 1.1)
    k.box('fwhite', -.62, -.30, .97, 1.13, -.24, .06); k.box('ftag', -.54, -.38, 1.13, 1.19, -.10, -.09, 'zZ'); [pack(k, i, -.98 + .13 * j, .97, .24, .11, .15, .09, 'xXYz') for j, i in enumerate((3, 14))]; k.solid(-1.1, 1.1, 1.0, -.40, .46)
def counter(k, W=6.4):
    """dispensing counter: lit front, screens, sneeze glass posts, side wings"""
    for a in range(4): x0 = -W/2 + a * W/4; k.box('oak', x0 + .01, x0 + W/4 - .01, .10, 1.0, -.30, .30, 'Z'); k.box('fgreen', x0 + W/4 - .01 if a < 3 else x0, (x0 + W/4 + .01) if a < 3 else x0 + .02, .12, .98, .29, .296 if a < 3 else .306, 'Z', 1.1)
    k.box('fwhite', -W/2, W/2, .10, 1.0, -.30, .29, 'xXz'); k.box('fdark', -W/2 + .05, W/2 - .05, 0, .10, -.25, .22, 'Zz'); k.box('fcyan', -W/2 + .05, W/2 - .05, .085, .10, .24, .27, 'yZ', 1.3); k.rbox('marble', -W/2 - .05, W/2 + .05, 1.0, 1.06, -.36, .38, .02); k.lamp(0, .09, .36, W * .45, .03, .35)
    for s in (-1, 1): a, b = sorted((s * W/2, s * (W/2 - .5))); k.box('fwhite', a, b, 0, 1.0, -2.45, -.36, 'xXz', top='marble'); k.solid(a, b, 1.0, -2.45, -.36)
    for x in (-2.0, 2.0):
        with k.at(x, 1.06, -.12, pi): k.box('black', -.04, .04, 0, .12, -.02, .02, 'xXzZ'); k.quad('fdark', [V(.25, .11, -.03), V(-.25, .11, -.03), V(-.25, .41, -.03), V(.25, .41, -.03)]); panel(k, -.24, .24, .12, .40, 0, POS, b=.015, back=-.03); k.box('fdark', -.22, .22, 0, .015, .08, .26, 'xXZY')
    k.box('fwhite', -.30, .30, 1.06, 1.10, -.10, .22); k.box('fgreen', -.05, .05, 1.10, 1.106, .0, .12, 'Y', 1.); [pack(k, i, x, 1.06, .20, .13, .20, .10, 'xXYz') for i, x in ((9, .75), (9, .89), (21, 1.04), (3, -1.22), (3, -1.08), (6, -.92))]
    for x in (2.75, -2.75):
        with k.at(x, 1.06, .08): k.ring('fmint', [(.06, 0), (.07, .16), (.07, .17)], 8); k.ring('fdark', [(.02, .17), (.02, .22)], 5)
    k.solid(-W/2 - .05, W/2 + .05, 1.1, -.36, .38)
def backwall(k, W=7.2):
    """backlit drawers, lit cross, name of the shop"""
    k.box('fteal', -W/2, W/2, .0, 4.0, .0, .06, 'xXY'); [k.box('oak', s * (W/2 + .16) - .16, s * (W/2 + .16) + .16, 0, 4.0, 0, .34, 'xXZ') for s in (-1, 1)]; PI_grid(k, 'fteal', -W/2, W/2, 0, 4.0, .06, 8, 5); k.box('fwhite', -W/2, W/2, .0, .86, .06, .50, 'xXZ', top='marble')
    for a in range(6):
        x0 = -W/2 + .06 + a * (W - .12) / 6; x1 = x0 + (W - .12) / 6 - .05; k.box('fwhite', x0 - .02, x1 + .02, .98, 2.52, .06, .30, 'xXYy'); face(k, x0, x1, 1.0, 2.50, .305, DRAWER); [k.box('fdark', x, x + .008, .1, .84, .501, .505, 'Z') for x in (x0, (x0 + x1) / 2)]
    k.box('fgreen', -W/2, W/2, 2.56, 2.58, .07, .30, 'ZyY', 1.2); k.box('cool', -W/2 + .1, W/2 - .1, .955, .965, .10, .13, 'yZ', 1.2)
    for i, x in enumerate((-3.1, -2.2, 2.0, 2.9)): [pack(k, j, x + .16 * q, .87, .42, .14, .10 + .05 * ((i + q) % 2), .14) for q, j in enumerate((i * 3, i * 3 + 1, i * 3 + 2))]
    c, y = .20, 3.22
    for a, b, h, z, m, g in ((.62, .23, 0, .17, 'fwhite', 0), (.56, .17, 0, .185, 'fgreen', 1.35), (.36, .055, 0, .20, 'fwhite', 1.45)):                                                 # the cross
        P12 = [(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)]
        for x0, x1, y0, y1 in ((-b, b, -a, a), (-a, -b, -b, b), (b, a, -b, b)): k.quad(m, [V(x0, y + y0, z), V(x1, y + y0, z), V(x1, y + y1, z), V(x0, y + y1, z)], None, g)
        if not g: [k.quad(m, [V(p[0], y + p[1], .06), V(q[0], y + q[1], .06), V(q[0], y + q[1], z), V(p[0], y + p[1], z)]) for p, q in zip(P12, P12[1:] + P12[:1])]
    for x0, x1, uv in ((-3.35, -.85, SIGN_A), (.85, 3.35, SIGN_B)): panel(k, x0, x1, 2.99, 3.45, .13, uv, 'fteal', .03, .06)
    k.lamp(0, 3.2, .6, .5, .3, .9, 0); k.solid(-W/2, W/2, 3., 0, .5)
def PI_grid(k, m, x0, x1, y0, y1, z, nu, nv):
    for i in range(nu):
        for j in range(nv): a, b = x0 + (x1 - x0) * i / nu, x0 + (x1 - x0) * (i + 1) / nu; c, d = y0 + (y1 - y0) * j / nv, y0 + (y1 - y0) * (j + 1) / nv; k.quad(m, [V(a, c, z), V(b, c, z), V(b, d, z), V(a, d, z)])
def panel(k, x0, x1, y0, y1, z, uv, c='fdark', b=.03, back=0.):
    """picture in a raised rim; nothing lies behind it, so nothing can flicker"""
    k.box(c, x0 - b, x1 + b, y0 - b, y1 + b, back, z, 'xXyY'); [k.quad(c, [V(a, d, z), V(e, d, z), V(e, f, z), V(a, f, z)]) for a, e, d, f in ((x0 - b, x0, y0 - b, y1 + b), (x1, x1 + b, y0 - b, y1 + b), (x0, x1, y0 - b, y0), (x0, x1, y1, y1 + b))]; face(k, x0, x1, y0, y1, z, uv)
def frame(k, w, h, y, uv, c='fdark'): panel(k, -w/2, w/2, y, y + h, .04, uv, c)
def chair(k): k.rbox('fmint', -.25, .25, .40, .47, -.22, .24, .04); k.rbox('fmint', -.25, .25, .50, .88, -.27, -.21, .03); k.tube('steel', [V(0, .02, 0), V(0, .40, 0)], .03, 4); k.box('steel', -.2, .2, 0, .03, -.2, .2); k.box('steel', -.03, .03, .42, .6, -.255, -.235, 'xXz')
def aisle(k, uv, y=2.75):
    """sign on two rods, readable from both sides"""
    k.box('fdark', -.70, .70, y - .02, y + .35, -.025, .025, 'xXyY'); face(k, -.70, .70, y - .02, y + .35, .025, uv); [k.tube('steel', [V(x, y + .35, 0), V(x, 4.25, 0)], .008) for x in (-.55, .55)]
    with k.at(0, 0, 0, pi): face(k, -.70, .70, y - .02, y + .35, .025, uv)
    k.box('fgreen', -.70, .70, y - .035, y - .022, -.012, .012, 'yzZ', 1.1)
def mascot(k):
    """Capsulin, the capsule that greets at the door"""
    a = lambda r, y0, n, up: [(r * math.cos(t), y0 + r * math.sin(t) * .95) for t in (np.linspace(0, pi / 2, n) if up else np.linspace(-pi / 2, 0, n))]
    k.ring('fdark', [(.30, 0), (.30, .06), (.02, .062)], 12, cap=False); k.ring('fgreen', [(.302, .02), (.302, .035)], 12, cap=False, glow=1.1); k.ring('fg3', [(max(r, .1), y) for r, y in a(.25, .36, 4, False)] + [(.25, .66)], 12, cap=False); k.ring('fwhite', [(.258, .66), (.258, .92)] + a(.258, .92, 5, True)[1:], 12, cap=False)
    for s in (-1, 1): k.box('black', s * .085 - .02, s * .085 + .02, .90, .97, .255, .268, 'xXyYZ'); k.box('fmag', s * .14 - .022, s * .14 + .022, .84, .86, .235, .256, 'xXyYZ', .8); k.tube('fg3', [V(s * .24, .62, 0), V(s * .36, .56 if s > 0 else .74, .06), V(s * .40, .46 if s > 0 else .92, .10)], .032, 5)
    k.box('black', -.04, .04, .845, .857, .262, .270, 'Z'); k.solid(-.3, .3, 1.1, -.3, .3)
def baskets(k):
    for j in range(5): y = .05 + j * .09; k.box(('fgreen', 'fg17')[j % 2], -.24, .24, y, y + .07, -.17, .17, 'xXzZ'); k.box('fdark', -.22, .22, y + .068, y + .07, -.15, .15, 'Y') if j == 4 else None
    k.box('steel', -.26, .26, 0, .05, -.19, .19, 'xXzZY'); k.tube('steel', [V(-.24, .48, 0), V(-.20, .66, 0), V(.20, .66, 0), V(.24, .48, 0)], .012, 4); k.solid(-.26, .26, .6, -.19, .19)
def build(k):
    shell(k, V, wall='plaster:fpanel', back='plaster:fmint', ceil='plaster:fwhite')
    # ---- walls: teal band, light lines
    for s in (-1, 1):
        with k.at(s * 5.85, 0, -5.5, -s * pi / 2):
            PI_grid(k, 'fteal', -5.25, 5.35, 3.42, 4.25, .03, 8, 1); k.box('fteal', -5.2, 5.2, 3.30, 3.36, .0, .04, 'yYZ'); k.box('fcyan' if s < 0 else 'fmag', -5.2, 5.2, 3.40, 3.42, .0, .035, 'yYZ', 1.25); [k.box('fmint', x - .012, x + .012, 0.1, 3.3, 0, .015, 'xXZ') for x in np.arange(-4.9, 5., 1.4)]
    with k.at(-5.83, 2.92, -5.55, pi / 2):                                                                                       # heartbeat in neon, molecule in neon
        pts = [(-2.6, 0), (-1.5, 0), (-1.38, .10), (-1.26, 0), (-1.1, 0), (-1.0, -.10), (-.86, .30), (-.70, -.22), (-.60, 0), (-.3, 0), (-.1, .08), (.1, 0), (.9, 0), (1.0, -.10), (1.14, .30), (1.30, -.22), (1.40, 0), (2.6, 0)]; k.tube('fgreen', [V(x, y, .05) for x, y in pts], .024, 3, 1.4)
    with k.at(5.83, 3.0, -5.75, -pi / 2):
        for x, y, q in ((-1.9, 0, 6), (-1.9 + .312, 0, 6), (-.2, .02, 6), (1.5, 0, 6), (1.5 + .312, 0, 6)): k.tube('fmag', [V(x + .18 * math.sin(a), y + .18 * math.cos(a), .05) for a in np.arange(7) * pi / 3], .020, 3, 1.35)
        for a, b in ((-1.43, -.36), (-.04, 1.34)): k.tube('fwhite', [V(a, .09, .05), V((a + b) / 2, -.03, .05), V(b, .09, .05)], .016, 3, 1.1)
    # ---- ceiling: two hanging rafts with light, ducts, cable tray, cameras
    for x in (-2.65, 2.65):
        k.box('fwhite', x - .75, x + .75, 3.78, 3.88, -7.2, -1.2, 'xXzZyY'); [k.box('fcyan', x + s * .75 - .012, x + s * .75 + .012, 3.80, 3.82, -7.2, -1.2, 'xXy', 1.1) for s in (-1, 1)]; [k.tube('steel', [V(x + a, 3.88, z), V(x + a, 4.25, z)], .008) for a in (-.6, .6) for z in (-6.8, -1.6)]
        for z in (-2.2, -4.2, -6.2):
            with k.at(x, 0, z): k.strip(1.2, 3.78, 0, 1.35)
    for z in (-1.4, -3.4, -5.4, -7.4):
        with k.at(0, 0, z): k.strip(2.2, 4.0, .25, 1.15)
    k.tube('steel', [V(-4.55, 3.92, -10.8), V(-4.55, 3.92, -.5)], .19, 8); [k.tube('fdark', [V(-4.77, 4.25, z), V(-4.77, 3.88, z), V(-4.55, 3.70, z), V(-4.33, 3.88, z), V(-4.33, 4.25, z)], .012) for z in (-9, -6.5, -4, -1.5)]
    k.box('fdark', 4.35, 4.65, 3.90, 3.95, -10.8, -.5, 'xXyZz'); [k.tube(c, [V(4.42 + .05 * i, 3.965, -10.8), V(4.42 + .05 * i, 3.965, -.5)], .015) for i, c in enumerate(('fmag', 'fcyan', 'black', 'fgreen'))]
    k.quad('linen:fmat', [V(-1.0, .03, -.42), V(1.0, .03, -.42), V(1.0, .03, -1.5), V(-1.0, .03, -1.5)], None, .55); k.quad('fgreen', [V(-.9, .042, -1.40), V(.9, .042, -1.40), V(.9, .042, -1.43), V(-.9, .042, -1.43)], None, 1.)
    for s in (-1, 1): k.quad('fgreen', [V(s * 1.55 - .025, .03, -2.7), V(s * 1.55 + .025, .03, -2.7), V(s * 1.55 + .025, .03, -7.6), V(s * 1.55 - .025, .03, -7.6)], None, .75)
    # ---- left: fridges, digital kiosk
    with k.at(-5.83, 0, -5.55, pi / 2): fridge(k, 5)
    with k.at(-5.83, 0, -2.05, pi / 2):
        k.rbox('fwhite', -.42, .42, 0, 1.95, 0, .55, .05); panel(k, -.32, .32, .90, 1.84, .58, KIOSK, b=.04, back=.55); k.box('fdark', -.30, .30, .55, .70, .55, .60, 'xXyYZ'); k.box('fgreen', -.12, .12, .63, .64, .60, .606, 'Z', 1.2); k.box('fcyan', -.42, .42, 1.95, 1.98, .2, .5, 'xXZY', 1.); k.solid(-.45, .45, 2, 0, .6)
    with k.at(-5.83, 0, -1.0, pi / 2): frame(k, .70, 1.05, 1.25, POST[0])
    # ---- right: dermocosmetics
    with k.at(5.83, 0, -5.75, -pi / 2):
        for i, x in enumerate((-1.62, 0, 1.62)):
            with k.at(x, 0, 0): bays(k, 1.56, (.14, .56, .94, 1.30, 1.66, 2.0), 2.34, .44, [None, WASH, None, CREAM, None, CREAM] if i % 2 == 0 else [WASH, None, CREAM, None, CREAM, None], 31 + i * 3)
        [k.box('fwhite', x - .03, x + .03, 0, 2.66, 0, .46, 'xXZ') for x in (-2.43, -.81, .81, 2.43)]; k.box('fwhite', -2.46, 2.46, 2.38, 2.70, 0, .50, 'xXYy'); face(k, -2.46, 2.46, 2.38, 2.70, .50, HEAD[1]); k.box('fmag', -2.46, 2.46, 2.355, 2.38, .44, .49, 'yZ', 1.25); k.lamp(0, 2.3, .62, 2.2, .05, .8, 0); k.solid(-2.46, 2.46, 2.6, 0, .5)
    # ---- gondolas
    for s in (-1, 1):
        with k.at(s * 2.65, 0, -4.55): gondola(k, 2.1, 5 + s * 2, s)
    for i, (x, z) in enumerate(((-2.65, -3.1), (2.65, -3.1), (-4.0, -7.5), (4.0, -7.5))):
        with k.at(x, 0, z): aisle(k, (AISLE + [CARE])[(0, 1, 2, 4)[i]])
    # ---- till by the door
    with k.at(4.30, 0, -1.50, -pi / 2): till(k)
    with k.at(5.83, 0, -1.7, -pi / 2):
        bays(k, 1.7, (.9, 1.24, 1.58, 1.92), 2.26, .26, [None, CREAM, None, SNACK], 61); k.box('fwhite', -.88, .88, 0, .86, 0, .32, 'xXZY'); [k.box('fwhite', x - .025, x + .025, .86, 2.32, 0, .28, 'xXZ') for x in (-.86, .86)]; k.box('fwhite', -.88, .88, 2.29, 2.33, 0, .30, 'xXyYZ'); k.box('fgreen', -.86, .86, 2.27, 2.29, .24, .28, 'yZ', 1.2); k.solid(-.9, .9, 2.3, 0, .34)
    # ---- magazines along the window, posters to the street
    with k.at(-3.5, 0, -.62, pi):
        k.box('fdark', -1.3, 1.3, 0, 1.32, -.02, .02, 'xXY'); k.quad('fteal', [V(-1.3, 0, .021), V(1.3, 0, .021), V(1.3, 1.32, .021), V(-1.3, 1.32, .021)])
        for j in range(3): y = .20 + j * .36; z = .36 - .12 * j; k.box('fwhite', -1.28, 1.28, y - .04, y, .02, z, 'xXZYy'); [k.poster([(x, y, z - .05), (x + 1.25, y, z - .05), (x + 1.25, y + .31, z - .15), (x, y + .31, z - .15)], sub(MAGS, 0, 1, .5 * ((j + a) % 2), .5 * ((j + a) % 2) + .5)) for a, x in enumerate((-1.26, .01))]
        k.solid(-1.3, 1.3, 1.3, -.05, .36)
        with k.at(0, 0, -.022, pi): [face(k, x - .28, x + .28, .30, 1.15, .006, POST[i]) for i, x in enumerate((-.8, 0, .8))]
    with k.at(-1.75, 0, -2.0, .35): mascot(k)
    with k.at(-1.62, 0, -1.05): baskets(k)
    # ---- the pharmacy at the back
    with k.at(0, 0, -10.83): backwall(k)
    with k.at(0, 0, -8.35): counter(k)
    k.box('fwhite', -3.4, 3.4, 3.62, 3.76, -8.75, -7.95, 'xXzZyY'); k.box('fgreen', -3.4, 3.4, 3.66, 3.69, -7.949, -7.94, 'Z', 1.25); k.tube('steel', [V(-3.2, 3.7, -8.3), V(-3.2, 4.25, -8.3)], .01); k.tube('steel', [V(3.2, 3.7, -8.3), V(3.2, 4.25, -8.3)], .01)
    for x in (-1.9, 1.9):
        with k.at(x, 0, -8.35): k.strip(2.6, 3.62, 0, 1.3)
    k.lamp(0, 3.5, -9.7, 2.6, .1, 1.3)
    # ---- left corner: staff door, blood pressure; right corner: waiting seats, ticket screen, water, plant
    with k.at(-4.72, 0, -10.83):
        k.box('fdark', -.55, .55, 0, 2.3, 0, .05, 'xXYZ'); k.box('steel', -.48, .48, .02, 2.23, .05, .07, 'xXYZ'); k.box('fcyan', -.10, .10, 1.35, 1.85, .071, .075, 'Z', .5); k.box('black', .34, .38, .95, 1.15, .07, .12, 'xXyYZ'); panel(k, -.40, .40, 2.42, 2.62, .05, AISLE[3], b=.02)
    with k.at(-5.83, 0, -9.35, pi / 2):
        k.box('fwhite', -.35, .35, .0, .74, 0, .50, 'xXZY'); panel(k, -.26, .26, .82, 1.16, .11, PRES, back=.05); k.box('fdark', -.06, .06, .74, .80, .05, .10, 'xXZ')
        with k.at(.05, .86, .27, pi / 2): k.ring('fg17', [(.11, -.10), (.11, .10)], 10, cap=False); k.box('fdark', -.09, .09, -.12, -.10, -.09, .09)
        frame(k, .62, .94, 1.55, POST[1]); k.solid(-.35, .35, 1.2, 0, .5)
    with k.at(4.72, 0, -10.83):
        panel(k, -.82, .82, 2.13, 2.57, .07, TURN)
        for x in (-.62, 0, .62):
            with k.at(x, 0, .38): chair(k)
        k.box('fgreen', -.95, .95, 1.10, 1.115, 0, .02, 'yYZ', 1.1); k.solid(-.9, .9, .9, 0, .65)
    with k.at(5.45, 0, -9.35, -pi / 2): k.rbox('fwhite', -.17, .17, 0, .98, -.33, .0, .03); k.box('fdark', -.10, .10, .62, .80, .0, .008, 'Z'); k.box('fcyan', -.05, -.02, .74, .77, .008, .02, 'Z', 1.1); k.box('fmag', .02, .05, .74, .77, .008, .02, 'Z', 1.1); k.solid(-.17, .17, 1.3, -.33, 0)
    with k.at(5.62, .98, -9.35): k.ring('sky', [(.10, 0), (.13, .05), (.13, .32), (.05, .37)], 10)
    with k.at(5.5, 0, -8.72): k.plant(1.7, 4, 'plaster:fwhite', 9); k.solid(-.2, .2, .5, -.2, .2)
    k.lamp(4.7, 3.9, -9.6, .7, .1, 1.1); k.lamp(-4.9, 3.6, -9.6, .5, .1, 1.1)
    with k.at(4.7, 0, -9.6): k.strip(1.4, 4.24, 0, .1)
    with k.at(-5.2, 0, -9.6): k.strip(.9, 4.24, 0, .1)
# ---------------------------------------------------------------- the picture
def svg(name, w, h, body, path):
    d = tempfile.mkdtemp(); open(f'{d}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}">{body}</svg>'); subprocess.check_call(['rsvg-convert', f'{d}/{name}.svg', '-o', f'{d}/{name}.png']); import cv2; im = cv2.imread(f'{d}/{name}.png'); return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
R = lambda x, y, w, h, c, r=0, o=1: f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="#{c}" fill-opacity="{o}"/>'
C = lambda x, y, r, c, o=1: f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#{c}" fill-opacity="{o}"/>'
def T(x, y, s, t, c='ffffff', a='middle', w=700, f="Poppins, 'Noto Sans CJK JP'", x2='', L=0): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}" font-family="{f}" font-weight="{w}" text-anchor="{a}" fill="#{c}"' + (f' textLength="{L}" lengthAdjust="spacingAndGlyphs"' if L else '') + f' {x2}>{t}</text>'
path = lambda d, c, o=1, s='': f'<path d="{d}" fill="#{c}" fill-opacity="{o}" {s}/>'
G = lambda x, y, b: f'<g transform="translate({x:.1f},{y:.1f})">{b}</g>'
def front(g):
    """front of a box, 64 x 84"""
    n, l, c, b, ink, q = g; s = R(0, 0, 64, 84, c); L = min(54, len(n) * 8.6)
    if q == 0: s += R(0, 46, 64, 38, b) + C(47, 60, 10, c) + R(41, 57, 12, 6, b, 3)
    elif q == 1: s += path('M0 84 L0 58 L64 38 L64 84Z', b) + path('M0 56 L64 36 L64 33 L0 53Z', b, .6) + R(38, 60, 18, 8, c, 4)
    elif q == 2: s += C(32, 60, 19, b) + C(32, 60, 12, c) + R(29, 52, 6, 16, b) + R(24, 57, 16, 6, b)
    else: s += path('M0 50 Q16 40 32 50 T64 50 L64 84 L0 84Z', b) + path('M32 78 Q18 66 32 54 Q46 66 32 78Z', c)
    return s + T(32, 20, 13, n, ink, L=L) + T(32, 34, 9, l, ink, w=500) + R(0, 0, 3, 84, 'ffffff', 0, .22) + R(60, 0, 4, 84, '000000', 0, .16)
def picture(out):
    import cv2
    r = np.random.default_rng(4); s = R(0, 0, 1024, 1024, '0d1719') + R(0, 0, 512, 336, '27474c'); cols = ['ef6f9e', '39a9d6', '9ed36a', 'f4d03a', 'd8433c', '4b2f7a', 'f08a24', 'dff3f5', '1f9d78', 'f5e6ee', '2f6fd0', '16808f']
    shade = lambda y, h=112, w=512, x=0: f'<rect x="{x}" y="{y}" width="{w}" height="26" fill="url(#sh)"/>'
    s = '<defs><linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient><linearGradient id="cy" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset=".3" stop-color="#fff" stop-opacity=".30"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".40"/></linearGradient><linearGradient id="dr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8f4e4"/><stop offset="1" stop-color="#5cc7b4"/></linearGradient></defs>' + s
    cy = lambda x, y, w, h, rx=3: f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="url(#cy)"/>'
    x = 4; i = 0                                                                                                                # bags of snacks
    names = ['Crunki', 'ポテチ', 'Maizo', 'えび', 'Picoso', 'Nori', '塩', 'Batata']
    while x < 505:
        w = 46; c = cols[(i // 2) * 5 % 12]; c2 = cols[((i // 2) * 5 + 3) % 12]; b = path(f'M2 4 L{w-2} 4 L{w-4} 9 Q{w+2} 50 {w-3} 100 L{w-1} 106 L1 106 L3 100 Q-2 50 4 9Z', c) + C(w/2, 66, 15, c2) + path(f'M{w/2-9} 70 Q{w/2} 52 {w/2+9} 62 Q{w/2+4} 78 {w/2-9} 70Z', 'ffe2a0') + T(w/2, 36, 11, names[(i // 2) % 8], 'ffffff', L=36, w=800) + path(f'M5 10 Q12 50 6 98 L10 98 Q16 50 9 10Z', 'ffffff', .3) + path(f'M{w-5} 10 Q{w} 50 {w-6} 98 L{w-10} 98 Q{w-5} 50 {w-9} 10Z', '000000', .2); s += G(x, 1, b); x += w + 4.6; i += 1
    s += shade(0); x = 5; i = 0                                                                                                 # shampoo and soap
    while x < 500:
        c = cols[(i // 3) * 7 % 12]; c2 = cols[((i // 3) * 7 + 5) % 12]; w = 27; b = (R(8, 14, 11, 12, 'e8ecec', 2) + R(2, 8, 16, 6, 'e8ecec', 2) if (i // 3) % 2 else R(6, 12, 15, 14, c2, 2)) + path(f'M6 26 L21 26 Q27 30 27 38 L27 104 Q27 108 23 108 L4 108 Q0 108 0 104 L0 38 Q0 30 6 26Z', c) + R(3, 50, 21, 42, 'ffffff', 2, .92) + R(3, 50, 21, 11, c2, 2) + T(13.5, 73, 7, ('Lumi', 'Kami', 'Alga', 'Seda', 'Brisa', '泡')[(i // 3) % 6], '24343a', L=17) + R(7, 79, 13, 2, '8aa0a4') + R(7, 84, 9, 2, '8aa0a4') + cy(0, 26, 27, 82, 5); s += G(x, 113, b); x += w + 3.8; i += 1
    s += shade(112); x = 6; i = 0                                                                                                # creams, serums, lipsticks
    while x < 490:
        q = (i // 2) % 4; c = ['f3c4d6', 'c9e9f0', 'f1dcc0', 'd9c8f2', 'b9e3cf'][(i // 2) % 5]; d = ['b0386f', '1c7f98', '9a6a2c', '6a43b0', '1f7a58'][(i // 2) % 5]
        if q == 0: w = 40; b = R(2, 62, 36, 12, 'f2f2f0', 3) + R(0, 74, 40, 33, c, 6) + T(20, 94, 8, 'Rosé', d, L=26) + cy(0, 62, 40, 45, 5)
        elif q == 1: w = 22; b = R(7, 26, 8, 18, '30383c', 3) + R(5, 42, 12, 8, 'd9b56a') + R(0, 50, 22, 57, c, 4) + R(3, 62, 16, 30, 'ffffff', 1, .8) + T(11, 79, 8, '美', d) + cy(0, 50, 22, 57, 4)
        elif q == 2: w = 26; b = path('M3 36 L23 36 L26 96 L0 96Z', c) + R(3, 96, 20, 11, d, 2) + T(13, 62, 7, 'Suave', d, L=19) + R(6, 70, 14, 2, d) + cy(0, 36, 26, 71, 3)
        else: w = 44; b = R(0, 30, 44, 77, c, 2) + R(5, 36, 34, 40, d, 2, .85) + C(22, 56, 11, c) + T(22, 92, 9, 'Hada', d, L=26) + T(22, 101, 6, '肌', d)
        s += G(x, 225, b); x += w + 5; i += 1
    s += shade(224)
    for i, g in enumerate(GOODS): s += G((i % 8) * 64, 336 + i // 8 * 84, front(g))
    s += R(0, 592, 256, 64, 'a82a6a') + R(8, 600, 48, 48, 'f4fffa', 8) + T(32, 638, 38, '4', 'a82a6a') + T(68, 626, 29, 'Cuidado', a='start', L=140) + T(69, 647, 16, 'スキンケア', 'ffdcec', 'start', 500)
    for q in range(4):                                                                                                          # drinks
        y = 112 * q; s += R(512, y, 512, 112, '2f6b78'); n = (14, 18, 14, 12)[q]; w0 = 512 / n
        for i in range(n):
            g = i // 2; c = [['7fd46a', 'e8f4c8', '3d9f5a', 'd9a441', 'b5552c', '2f7f63', 'f0e6c0'], ['e23f4e', '2660d8', 'f6c232', '13b6b0', 'e2e6ea', '8a3fd0', 'f0722c', '1a1d24', 'ff5fa8'], ['bfe8f8', 'f7a23a', 'f06a8c', '8fdc5a', 'cfeaf6', 'e8574a', 'f8d24a'], ['f4f4f0', '7a4a2c', 'f3d3dc', 'cfe0a8', 'f4f4f0', '2b2f38']][q][g]; w = w0 - 5; x = 512 + i * w0 + 2.5
            t = ['お茶', 'ZUMI', 'みず', 'ラテ'][q] if g % 2 == 0 else ['Mate', '炭酸', 'Fruta', 'Cacao'][q]; ink = '20302c' if sum(int(c[a:a + 2], 16) for a in (0, 2, 4)) > 420 else 'ffffff'
            if q == 1: b = R(1, 30, w - 2, 76, c, 5) + R(3, 27, w - 6, 5, 'cfd6da', 2) + path(f'M1 62 L{w-1} 48 L{w-1} 66 L1 80Z', 'ffffff', .55) + T(w/2, 50, 7, t, ink, L=w - 7) + cy(1, 27, w - 2, 79, 5)
            elif q == 3: b = path(f'M2 34 L{w/2} 18 L{w-2} 34Z', 'dfe5e4') + R(2, 34, w - 4, 72, c, 1) + R(2, 62, w - 4, 20, '3b8fc4' if g in (0, 4) else 'ffffff', 0, .85) + T(w/2, 54, 11, t, ink, L=w - 14) + R(w - 9, 34, 7, 72, '000000', 0, .16)
            else: b = R(w/2 - 6, 4, 12, 9, ['ffffff', '', '2f8fd0'][q], 2) + path(f'M{w/2-5} 13 L{w/2+5} 13 L{w/2+6} 20 Q{w-2} 30 {w-2} 40 L{w-2} 102 Q{w-2} 106 {w-6} 106 L6 106 Q2 106 2 102 L2 40 Q2 30 {w/2-6} 20Z', c, .95) + R(2, 48, w - 4, 34, 'ffffff', 0, .85) + T(w/2, 69, 10, t, '1d5b48' if q == 0 else 'c23b5e', L=w - 11) + cy(2, 14, w - 4, 92, 5)
            s += G(x, y + 1, b)
    s += R(512, 448, 256, 224, '12403c')                                                                                         # backlit drawers
    for a in range(6):
        for b in range(9): X, Y = 514 + a * 42.2, 450 + b * 24.6; q = r.random(); s += R(X + 1, Y + 1, 40, 22.4, ['3f9c8c', '4fae9d', '37897b', '86dccb', '2f7d70'][int(q * 5)], 2) + R(X + 13, Y + 14, 14, 3, '23665c', 1) + R(X + 7, Y + 5, 26, 6, 'f6fffb', 1) + T(X + 20, Y + 10, 5, ['A', 'B', 'C', 'D', 'E', 'F'][a] + f'-{b + 1:02d}', '23665c')
    s += R(768, 448, 256, 224, '122024'); mg = [('NEÓN', 'e6326e', 'ffd84a'), ('都市', '1c2b52', '54e6f2'), ('VIAJE', '1f9d78', 'fff0c8'), ('猫と', 'f6c232', '5a2c12'), ('CASA', 'e9e2d4', '9a3c28'), ('RITMO', '4b2f7a', 'ff7ac0'), ('料理', 'd8433c', 'fff0d8'), ('MOTOR', '20252b', 'f08a24'), ('花', 'f3c4d6', 'a02c62'), ('CIELO', '39a9d6', 'ffffff')]
    for j in range(2):                                                                                                          # magazines
        for a in range(5):
            t, c, d = mg[j * 5 + a]; X, Y = 771 + a * 50.6, 450 + j * 111; b = R(0, 0, 47, 106, c) + T(23.5, 20, 15, t, d, L=40, w=800) + R(4, 25, 26, 2, d, 0, .7); q = (j * 5 + a) % 5
            b += [C(24, 66, 18, d, .9) + R(0, 72, 47, 34, c, 0, .55), ''.join(R(4 + u * 8, 90 - v, 7, v + 16, d, 0, .35 + .1 * u) for u, v in enumerate((20, 44, 30, 52, 26))), path('M0 106 L18 56 L30 80 L38 66 L47 90 L47 106Z', d, .85), path('M12 90 L12 58 L17 48 L22 56 L28 56 L33 48 L36 58 L36 90Z', d) + C(20, 66, 2, c) + C(29, 66, 2, c), R(10, 58, 28, 30, d, 2, .85) + path('M6 60 L24 42 L42 60Z', d)][q]; s += G(X, Y, b + R(4, 94, 18, 2, 'ffffff', 0, .8) + R(4, 99, 12, 2, 'ffffff', 0, .8) + R(0, 0, 47, 106, '000000', 0, .06))
    neon = lambda x, y, z, t, c, w=800, L=0: T(x, y, z, t, c, w=w, L=L, x2=f'stroke="#{c}" stroke-width="7" stroke-opacity=".22" stroke-linejoin="round"') + T(x, y, z, t, 'f4fffa', w=w, L=L)
    s += R(0, 672, 512, 96, '0c2224') + neon(256, 743, 68, 'FARMACIA', '2fe08a', L=440) + R(512, 672, 512, 96, '0c2224') + neon(672, 745, 74, '薬局', '2fe08a') + neon(892, 741, 60, '24 H', 'ff4fb0')
    for i, (a, b, n, c) in enumerate((('Higiene', '日用品', '1', '1f9d78'), ('Vitaminas', 'サプリ', '2', '1f9d78'), ('Bebidas', '飲み物', '3', '1793a8'), ('Solo personal', '関係者以外立入禁止', '', '23404a'))):
        X = 256 * i; s += R(X, 768, 256, 64, c) + (R(X + 8, 776, 48, 48, 'f4fffa', 8) + T(X + 32, 814, 38, n, c) + T(X + 68, 802, 29, a, a='start', L=min(178, len(a) * 19)) + T(X + 69, 823, 16, b, 'c8f5e4', 'start', 500) if n else T(X + 128, 800, 26, a) + T(X + 128, 821, 15, b, 'a8dbe0', w=500))
    s += R(0, 832, 128, 192, 'f7d9e6') + C(64, 926, 44, 'ef6f9e') + path('M46 900 Q64 880 82 900 L82 950 Q64 970 46 950Z', 'ffffff') + R(46, 925, 36, 25, '1f9d78') + C(57, 914, 3, '222222') + C(71, 914, 3, '222222') + path('M58 919 Q64 925 70 919', 'ffffff', 0, 'stroke="#222" stroke-width="2"') + T(64, 862, 22, 'Capsulín', '8d215a', L=108) + T(64, 992, 17, 'te cuida', '8d215a') + T(64, 1013, 14, 'いつでも元気', '8d215a', w=500)
    s += R(128, 832, 128, 192, '0f5f66') + C(192, 906, 34, 'ffcf5c') + ''.join(R(189, 860, 6, 12, 'ffcf5c', 3).replace('/>', f' transform="rotate({a} 192 906)"/>') for a in range(0, 360, 30)) + T(192, 914, 22, '50+', '8a3208') + T(192, 976, 20, 'Protegé', L=100) + T(192, 996, 20, 'tu piel', L=84) + T(192, 1015, 13, '日焼け止め', 'c9f6f2', w=500)
    s += R(256, 832, 128, 192, 'f4d03a') + T(320, 890, 52, '2x1', 'c0392b', w=800) + T(320, 916, 16, 'en vitaminas', '7c1d14', L=108) + R(268, 930, 104, 42, 'c0392b', 6) + T(320, 961, 28, '半額', 'fff3d6') + T(320, 996, 15, 'toda la noche', '7c1d14', L=106) + T(320, 1014, 13, '深夜セール', '7c1d14', w=500)
    s += R(384, 832, 128, 192, '0c2f3c') + T(448, 856, 17, 'Punto Digital', '8ff3ff', L=112) + ''.join(R(392 + 58 * (i % 2), 866 + 44 * (i // 2), 54, 40, c, 5) + T(419 + 58 * (i % 2), 891 + 44 * (i // 2), 11, t, L=46) for i, (t, c) in enumerate((('Recargas', '1793a8'), ('Boletos', 'c2337a'), ('Copias', '1f9d78'), ('Envíos', '6a43b0'), ('Fotos', 'c97a1c'), ('Turnos', '2660d8')))) + T(448, 1014, 14, 'タッチしてください', 'c8f5ff', w=500, L=112)
    for i, (t, j, c) in enumerate((('Bebidas frías', '冷たい飲み物', '0f7f94'), ('Dermocosmética', 'スキンケア', 'a82a6a'), ('CAJA', 'レジ', '168a62'))): s += R(512, 832 + 40 * i, 512, 40, c) + T(526, 861 + 40 * i, 27, t, a='start', L=min(240, len(t) * 17)) + T(1010, 860 + 40 * i, 22, j, 'e2fff6', 'end', 500)
    s += R(512, 952, 512, 16, 'e4ebe8') + ''.join(R(516 + 32 * i, 953.5, 25, 13, 'fffef4' if i % 4 else 'f4d03a', 1) + T(528 + 32 * i, 963.5, 9, f'{int(r.integers(12, 98)) * 10}', 'c0392b' if i % 4 == 0 else '26343a', L=19) for i in range(16))
    s += R(512, 968, 96, 56, '10333f') + R(516, 972, 56, 48, 'e8f6f4', 2) + ''.join(R(520, 976 + 7 * i, 30, 3, '4b7f86') + R(558, 976 + 7 * i, 10, 3, '1f9d78') for i in range(6)) + ''.join(R(577 + 14 * (i % 2), 972 + 16 * (i // 2), 12, 14, ('1f9d78', 'f08a24', '39a9d6', 'ef6f9e', '6a43b0', 'e8f6f4')[i], 2) for i in range(6))
    s += R(608, 968, 96, 56, '0a2420') + T(634, 992, 20, '118', '7dffc0') + T(634, 1014, 17, '76', '54e6f2') + path('M660 998 L670 998 L674 984 L680 1012 L685 998 L698 998', '000000', 0, 'stroke="#ff4fb0" stroke-width="2.5"')
    s += R(704, 968, 192, 56, '081c20') + T(716, 987, 14, 'Turno', '8ff3ff', 'start') + T(716, 1008, 13, '番号', '8ff3ff', 'start', 500) + T(810, 1012, 40, 'A047', '7dffc0', w=800, L=92) + T(878, 990, 11, 'Caja', 'ffc0de') + T(878, 1013, 20, '2', 'ffc0de')
    s += R(896, 968, 128, 56, '142528') + ''.join(R(899 + 15.6 * i, 974 + 3 * (i % 2), 13.6, 50, cols[i * 5 % 12], 3) + C(905.8 + 15.6 * i, 996, 4.6, 'fff3d6') + R(901 + 15.6 * i, 1008, 9.6, 3, 'ffffff', 1, .8) for i in range(8)) + shade(968, 56, 128, 896)
    im = svg('farma', 1024, 1024, s, out).astype(np.float32); im *= .86; cv2.imwrite(out, np.clip(im, 0, 255).astype(np.uint8), [1, 90])
