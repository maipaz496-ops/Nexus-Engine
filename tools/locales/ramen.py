"""LUNA ROJA (Akatsuki Ramen): a ramen bar that never closes. L-shaped timber counter round an open kitchen, booths on the right, window bar on the left, red moon neon on the back wall."""
import math, os, subprocess, tempfile
import numpy as np
FLOOR = 'int_wood'
from base import shell, grid
import park_interiors as PI
V = PI.V; pi = math.pi
PI.PAL.update(rm_wall='4f6c78', rm_ceil='767a84', rm_pan='3c4a52', rm_wood='d09a70', rm_dark='b88a6a', rm_beam='a88468', rm_tile='68a8a6', rm_hot='ff7a2e', rm_red='ff3048', rm_cyan='3fe0ff', rm_amber='ffb057', rm_lac='b3271e', rm_bowl='e9e2d6', rm_blue='4a7fb8', rm_soy='9a5a38', rm_crate='d9a21e', rm_crate2='2e6fae', rm_glass='78b886', rm_flame='4aa0ff', rm_seat='b5443a')
# ---------------------------------------------------------------- places in the 1024 px picture: x, y, w, h in pixels
AT = dict(neon=(0, 0, 512, 320), m0=(512, 0, 256, 160), m1=(768, 0, 256, 160), m2=(512, 160, 256, 160), m3=(768, 160, 256, 160), lamp=(0, 320, 256, 128), noren=(256, 320, 512, 128), tanzaku=(768, 320, 256, 128), p0=(0, 448, 176, 256), p1=(176, 448, 176, 256), p2=(352, 448, 176, 256),
          kiosk=(528, 448, 168, 256), fridge=(696, 448, 168, 256), vert=(864, 448, 96, 384), slim=(960, 448, 64, 384), r0=(0, 704, 128, 128), r1=(128, 704, 128, 128), r2=(256, 704, 128, 128), barrel=(384, 704, 128, 128), door=(512, 704, 352, 64), price=(512, 768, 352, 64), frieze=(0, 832, 640, 192), hello=(640, 832, 384, 192))
def uv(n, a=0., b=0., c=1., d=1.): x, y, w, h = AT[n]; e = 1.5; x, y, w, h = x + e, y + e, w - 2 * e, h - 2 * e; return ((x + w * a) / 1024, (y + h * b) / 1024, (x + w * c) / 1024, (y + h * d) / 1024)
def card(k, n, x0, x1, y0, y1, z, sub=(0, 0, 1, 1)): k.poster([V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)], uv(n, *sub))
def ln(k, *b, c='rm_amber', g=1.2, f='Z'): k.box(c, *b, f, g)
# ---------------------------------------------------------------- things
def lantern(k, x, y, z, r=.19, h=.5, top=4.2, yaw=0., power=.5):
    """paper lantern: ribs, light and character are painted"""
    with k.at(x, y, z, yaw):
        p = [(.62, 0), (.93, .2), (1., .5), (.93, .8), (.62, 1.)]; n = 8; C = lambda q, t: V(r * q[0] * math.sin(t), h * q[1], r * q[0] * math.cos(t))
        for i in range(n):
            a, b = (i - n / 2) * 2 * pi / n, (i + 1 - n / 2) * 2 * pi / n
            for q, w in zip(p, p[1:]): k.poster([C(q, a), C(q, b), C(w, b), C(w, a)], uv('lamp', i / n, 1 - w[1], (i + 1) / n, 1 - q[1]))
        k.ring('black', [(r * .64, -.03), (r * .64, .012)], 6, cap=False); k.ring('black', [(r * .64, h - .012), (r * .60, h + .035)], 6); k.quad('rm_hot', [V(-.08, -.022, -.08), V(.08, -.022, -.08), V(.08, -.022, .08), V(-.08, -.022, .08)], None, 1.2); k.tube('black', [V(0, h, 0), V(0, top - y, 0)], .006)
        k.box('rm_lac', -.010, .010, -.16, -.03, -.010, .010, 'xXzZ')
        if power: k.lamp(0, h * .5, 0, r, r, power, 0)
def bowl(k, x, y, z, kind=0, c='rm_lac', r=.115, sticks=1, yaw=0.):
    with k.at(x, y, z, yaw):
        k.ring(c, [(r * .5, 0), (r * .88, .045), (r, .088)], 8, a0=pi / 8, a1=2 * pi + pi / 8, cap=False)
        q = r * .97; a, b, h = q * .924, q * .383, .080; n = f'r{kind % 3}'; k.poster([V(-a, h, b), V(a, h, b), V(a, h, -b), V(-a, h, -b)], uv(n, .04, .30, .96, .70)); k.poster([V(-a, h, -b), V(a, h, -b), V(b, h, -a), V(-b, h, -a)], uv(n, .12, .04, .88, .30)); k.poster([V(-b, h, a), V(b, h, a), V(a, h, b), V(-a, h, b)], uv(n, .12, .70, .88, .96))
        if sticks: [k.tube('oak:rm_wood', [V(r * .9, .094, -.10 + d), V(-r * 1.25, .098, .05 + d * 1.6)], .005) for d in (0, .022)]
PILE = dict(rm_bowl=0, rm_lac=1, rm_blue=2, ink=2, sage=0)
def stack(k, x, y, z, n=4, c='rm_bowl', r=.10, half=True):
    """pile of bowls, painted on a tapered drum; half: only what is seen from the front"""
    h = n * .042; j = PILE[c]; n0, n1 = (-2, 2) if half else (-4, 4); C = lambda q, yy, t: V(q * math.sin(t), yy, q * math.cos(t))
    with k.at(x, y, z):
        for i in range(n0, n1): a, b = i * pi / 4, (i + 1) * pi / 4; k.poster([C(r * .84, 0, a), C(r * .84, 0, b), C(r, h, b), C(r, h, a)], uv('slim', (i + 4) / 8, (j + 1 - n / 6) / 3, (i + 5) / 8, (j + 1) / 3))
        q = [C(r, h - .004, i * pi / 4 - pi / 2) for i in range(8)]; [k.quad('rm_bowl', [q[a] for a in t]) for t in (((0, 1, 2, 3), (0, 3, 4, 5), (0, 5, 6, 7)) if not half else ((0, 1, 2, 3), (0, 3, 4, 4)))]
def bottle(k, x, y, z, c, h=.27, r=.034, cap='bone', full=False):
    with k.at(x, y, z): f = dict(a0=pi * .98, a1=pi * 2.02, cap=False); f.update(a0=0, a1=2 * pi) if full else None; k.ring(c, [(r, 0), (r, h * .62), (r * .38, h * .80)], 5 if full else 3, **f); k.ring(cap, [(r * .40, h * .80), (r * .40, h)], 4 if full else 2, **f); k.quad('bone', [V(-r * .6, h * .18, r * .97), V(r * .6, h * .18, r * .97), V(r * .6, h * .48, r * .97), V(-r * .6, h * .48, r * .97)])
def bottles(k, x0, x1, y, z, n, h=.27, full=False):
    for i in range(n): bottle(k, x0 + (i + .5) * (x1 - x0) / n + k.r.uniform(-.015, .015), y, z + k.r.uniform(-.02, .02), ('rm_glass', 'rm_soy', 'rm_lac', 'rm_glass', 'rm_blue', 'rm_crate')[int(k.r.integers(6))], h * k.r.uniform(.85, 1.1), full=full)
def stool(k, x, z, y=0.):
    with k.at(x, y, z):
        k.ring('leather:rm_seat', [(.15, .635), (.184, .695), (.15, .745)], 8); k.tube('steel', [V(0, .02, 0), V(0, .64, 0)], .026, 4); k.ring('steel:stone', [(.19, 0), (.17, .024)], 8); [k.ring('steel', [(.145, .25), (.145, .272)], 7, cap=False, inside=i) for i in (False, True)]; k.box('steel', -.14, .14, .255, .267, -.012, .012, 'zZY')
def caddy(k, x, y, z, yaw=0.):
    """what stands on every table: chopsticks, soy, chilli, napkins"""
    with k.at(x, y, z, yaw):
        k.box('oak:rm_dark', -.17, .17, 0, .015, -.055, .055, 'xXZzY'); k.ring('rm_lac', [(.032, .015), (.036, .12)], 6, cap=False); [k.tube('oak', [V(a * .4, .06, b * .4), V(a, .215, b)], .005) for a, b in ((.03, .01), (-.02, -.015))]
        with k.at(-.10, .015, 0): k.ring('rm_soy', [(.026, 0), (.026, .075), (.012, .095)], 5, cap=False); k.ring('rm_red', [(.017, .095), (.004, .125)], 3, cap=False)
        k.box('steel', .06, .15, .015, .10, -.04, .04, 'xXZz'); k.box('white', .07, .14, .10, .125, -.03, .03, 'zZY')
def cup(k, x, y, z, c='rm_blue'):
    with k.at(x, y, z): k.ring(c, [(.030, 0), (.038, .085)], 6, cap=False); k.quad('ochre', [V(-.027, .07, .027), V(.027, .07, .027), V(.027, .07, -.027), V(-.027, .07, -.027)])
def counter(k, x0, x1, back=.62):
    """timber counter, front to +z at z = 0; behind it a raised ledge for the full bowls"""
    k.box('black', x0, x1, 0, .12, -back, -.10, 'xXzZ'); k.box('slats:rm_wood', x0, x1, .12, .96, -back, -.05, 'xXZz'); ln(k, x0, x1, .125, .145, -.05, -.036, c='rm_hot', g=1.3, f='ZYy'); k.box('walnut:rm_dark', x0, x1, .86, .96, -.05, -.03, 'xXZy'); ln(k, x0, x1, .835, .855, -.05, -.04, g=1.1, f='Zy')
    k.box('oak:rm_wood', x0 - .01, x1 + .01, .97, 1.035, -.42, .13, 'xXzZYy'); k.box('walnut:rm_dark', x0, x1, .96, 1.20, -back - .02, -.42, 'xXzZY'); ln(k, x0 + .02, x1 - .02, 1.165, 1.18, -.42, -.408, f='Zy'); k.lamp((x0 + x1) / 2, .84, .02, (x1 - x0) * .47, .02, .55); k.lamp((x0 + x1) / 2, .14, .05, (x1 - x0) * .47, .02, .25, 0)
    k.tube('steel', [V(x0 + .05, .27, .07), V(x1 - .05, .27, .07)], .018, 5); n = max(2, round((x1 - x0) / 1.8)); [k.box('steel', x - .012, x + .012, .255, .28, -.05, .06, 'xXYy') for x in np.linspace(x0 + .3, x1 - .3, n)]; k.solid(x0, x1, 1.2, -back - .02, .13)
def crate(k, y, c, yaw=0.):
    with k.at(0, y, 0, yaw):
        w, d, h = .21, .155, .27
        for a, b, e, f, s in ((-w, w, d - .015, d, 'zZ'), (-w, w, -d, -d + .015, 'zZ'), (-w, -w + .015, -d + .015, d - .015, 'xX'), (w - .015, w, -d + .015, d - .015, 'xX')): k.box(c, a, b, 0, .07, e, f, s + 'Y'); k.box(c, a, b, .115, .165, e, f, s + 'Yy'); k.box(c, a, b, .225, h, e, f, s + 'Yy')
        for sx in (-1, 1):
            for sz in (-1, 1): k.box(c, sx * w - .02, sx * w + .02, 0, h, sz * d - .02, sz * d + .02, 'xXzZY')
        k.quad(c, [V(-w, .02, d), V(w, .02, d), V(w, .02, -d), V(-w, .02, -d)])
def crate_bottles(k, y):
    for i in range(4):
        for j in range(2):
            with k.at(-.142 + i * .095, y + .03, -.07 + j * .13): k.ring('rm_soy' if (i + j) % 4 else 'rm_glass', [(.034, .17), (.012, .27)], 4, cap=False); k.quad('rm_crate', [V(-.014, .272, .014), V(.014, .272, .014), V(.014, .272, -.014), V(-.014, .272, -.014)])
def pot(k, x, y, z, r=.19, h=.36, lid=False):
    with k.at(x, y, z):
        k.ring('steel', [(r, 0), (r, h)], 10, cap=False); k.ring('steel:stone', [(r * .97, h - .07), (r, h)], 10, cap=False, inside=True) if not lid else None
        if lid: k.ring('steel', [(r + .01, h + .008), (r * .5, h + .045)], 10); k.ring('black', [(.022, h + .05), (.022, h + .09)], 6)
        else: k.ring('leather:ochre', [(r * .97, h - .068), (r * .97, h - .066)], 10)
        [k.box('black', *sorted((s * r, s * (r + .045))), h * .78, h * .82, -.05, .05, 'xXZY') for s in (-1, 1)]
def pan(k, x, y, z, r=.12, c='black'):
    """hangs flat on the wall from a rail, handle up"""
    k.box('steel:stone', x - .011, x + .011, y - .20, y, z, z + .012, 'xXZ'); A = [i * pi / 5 for i in range(11)]; q = y - .20 - r
    P = [V(x + r * math.cos(t), q + r * math.sin(t), z + .035) for t in A[:-1]]; O = [V(x + r * .85 * math.cos(t), q + r * .85 * math.sin(t), z + .005) for t in A[:-1]]
    [k.quad(c, [P[i], P[(i + 1) % 10], O[(i + 1) % 10], O[i]][::-1]) for i in range(10)]; [k.quad(c, [P[0], P[2 * i + 1], P[2 * i + 2], P[(2 * i + 3) % 10]]) for i in range(4)]
def ladle(k, x, y, z):
    k.tube('steel', [V(x, y, z), V(x, y - .30, z)], .007)
    with k.at(x, y - .35, z + .02): k.ring('steel', [(.018, 0), (.042, .025), (.045, .05)], 6, cap=False); k.ring('steel:stone', [(.045, .05), (.01, .02)], 6, cap=False)
def shelfboard(k, x0, x1, y, d=.26, led=True):
    k.box('oak:rm_wood', x0, x1, y - .03, y, .02, d, 'xXyYZ')
    if led: ln(k, x0 + .03, x1 - .03, y - .042, y - .032, .05, .08, f='yZ', g=1.3); k.lamp((x0 + x1) / 2, y - .06, .10, (x1 - x0) * .46, .02, .28)
def booth(k, z, seed):
    """origin at the wall, table along local z; bench backs towards +-x"""
    with k.at(5.85, 0, z, -pi / 2):
        for s in (-1, 1):
            a, b = sorted((s * .40, s * .82)); k.box('walnut:rm_dark', a, b, .06, .38, .03, 1.42, 'xXZ'); k.box('black', a + .02, b - .02, 0, .06, .03, 1.38, 'xXZ'); k.rbox('leather:rm_seat', a, b, .38, .48, .03, 1.44, .035)
            a, b = sorted((s * .76, s * .845)); k.rbox('leather:rm_seat', a, b, .47, 1.02, .03, 1.42, .03); k.solid(*sorted((s * .42, s * .9)), 1.1, .02, 1.44)
        k.rbox('oak:rm_wood', -.32, .32, .70, .745, .04, 1.34, .02); k.box('black', -.035, .035, .02, .70, .95, 1.02, 'xXzZ'); k.box('black', -.24, .24, 0, .02, .80, 1.16, 'xXzZY'); k.solid(-.32, .32, .75, .03, 1.34)
        caddy(k, .02, .745, .18); bowl(k, -.13, .745, .72, seed, ('rm_lac', 'rm_blue', 'ink')[seed % 3], yaw=pi / 2); cup(k, .20, .745, 1.02 - .3 * (seed % 2), 'sage')
        if seed != 1: bowl(k, .12, .745, .50, seed + 1, 'ink', yaw=-pi / 2 + .2); cup(k, -.20, .745, .42)
        else: k.box('white', .06, .20, .745, .752, .62, .84, 'Y'); k.box('black', -.02, .055, .745, .755, .98, 1.12, 'xXzZY'); k.box('rm_cyan', -.012, .047, .756, .757, .99, 1.11, 'Y', .9)
def divider(k, z):
    with k.at(5.85, 0, z, -pi / 2):
        k.box('walnut:rm_beam', -.045, .045, 0, 1.12, .02, 1.50, 'xXZY'); k.box('walnut:rm_beam', -.05, .05, 0, 2.55, 1.50, 1.58, 'xXzZY'); k.box('walnut:rm_beam', -.035, .035, 1.98, 2.05, .02, 1.50, 'xXyY')
        for i in range(6): q = .22 + i * .22; k.box('oak:rm_wood', -.014, .014, 1.12, 1.98, q - .03, q + .03, 'xXZ')
        ln(k, -.012, .012, .2, 2.4, 1.58, 1.586, c='rm_hot', g=1.2); k.solid(-.06, .06, 2.5, .02, 1.58)
def frame(k, n, x, y, w, h, c='black', z=.03):
    k.box(c, x - w / 2, x + w / 2, y - h / 2, y + h / 2, .0, z + .02, 'xXyY'); card(k, n, x - w / 2, x + w / 2, y - h / 2, y + h / 2, z + .02)
def board(k, n, x, y, z, w=.98, h=.61, top=4.2):
    k.box('black', x - w / 2, x + w / 2, y, y + h, z - .06, z, 'xXyYz'); card(k, n, x - w / 2, x + w / 2, y, y + h, z); [k.tube('black', [V(x + s * w * .4, y + h, z - .03), V(x + s * w * .4, top, z - .03)], .007) for s in (-1, 1)]
def coolbox(k, w, h, d=.62, n='fridge', body='ink'):
    k.box(body, -w / 2, w / 2, .06, h, 0, d, 'xXYZ'); k.box('black', -w / 2 + .03, w / 2 - .03, 0, .06, 0, d - .04, 'xXZ'); card(k, n, -w / 2 + .05, w / 2 - .05, .30, h - .22, d + .025); ln(k, -w / 2 + .05, w / 2 - .05, h - .16, h - .07, d, d + .014, c='rm_cyan', g=1.1, f='ZyxX'); k.box('steel', w / 2 - .11, w / 2 - .085, .8, 1.4, d + .026, d + .06, 'xXZyY'); k.box('black', -w / 2 + .08, w / 2 - .08, .11, .25, d, d + .01, 'Z'); k.solid(-w / 2, w / 2, h, 0, d); k.lamp(0, 1.2, d + .25, w * .4, .05, .3, 0)
# ---------------------------------------------------------------- the room
def kitchen_back(k):
    with k.at(0, 0, -10.83):
        k.quad('steel', [V(-5.8, .9, .015), V(-1.5, .9, .015), V(-1.5, 2.3, .015), V(-5.8, 2.3, .015)])
        k.box('steel', -5.2, 2.85, .10, .88, 0, .68, 'Z'); k.box('black', -5.2, 2.85, 0, .10, 0, .62, 'Z'); k.box('steel', -5.8, 2.85, .88, .92, 0, .72, 'ZYy'); [k.box('black', x, x + .012, .14, .84, .68, .684, 'Z') for x in np.arange(-4.6, 2.8, .72)]; [k.box('black', x + .1, x + .42, .77, .79, .684, .71, 'ZYy') for x in np.arange(-4.6, 2.6, .72)]; k.solid(-5.8, 2.85, .95, 0, .72)
        # range, pots, noodle boiler
        k.box('black', -4.35, -1.65, .92, .97, .04, .69, 'xXZY'); ln(k, -4.30, -1.70, .80, .815, .686, .70, c='rm_hot', g=1.1)
        for i, x in enumerate((-3.98, -3.44, -2.90)):
            with k.at(x, 0, .36): k.ring('rm_flame', [(.15, .972), (.165, 1.005)], 10, cap=False, glow=1.2)
            pot(k, x, 1.01, .36, .21, (.42, .34, .40)[i], i == 1); [k.tube('black', [V(x + s * .2, .975, .16), V(x + s * .2, .995, .16), V(x + s * .2, .995, .56), V(x + s * .2, .975, .56)], .01) for s in (-1, 1)]
        k.rbox('steel', -2.55, -1.75, .97, 1.16, .06, .66, .03)
        for i in range(3):
            x = -2.38 + i * .23
            with k.at(x, 1.13, .34): k.ring('steel:stone', [(.085, .035), (.085, .08)], 8, cap=False); k.ring('ochre', [(.08, .055), (.01, .06)], 8, cap=False)
            k.tube('steel', [V(x, 1.205, .43), V(x, 1.27, .60), V(x, 1.27, .78)], .009); k.tube('black', [V(x, 1.27, .74), V(x, 1.27, .88)], .015, 4)
        # hood and duct
        x0, x1 = -4.5, -1.6; y, z = 2.12, .95; k.box('steel', x0, x1, y, y + .16, 0, z, 'xXZ'); T = lambda x, q, w: V(x, q, w); a, b, h, e = -3.45, -2.65, 2.78, .52
        k.quad('steel', [T(x0, y + .16, z), T(x1, y + .16, z), T(b, h, e), T(a, h, e)]); k.quad('steel', [T(x1, y + .16, z), T(x1, y + .16, 0), T(b, h, 0), T(b, h, e)]); k.quad('steel', [T(x0, y + .16, 0), T(x0, y + .16, z), T(a, h, e), T(a, h, 0)]); k.box('steel:grey', a, b, h, 3.45, 0, e, 'xXZ')
        k.quad('steel:stone', [T(x0, y + .05, 0), T(x1, y + .05, 0), T(x1, y + .05, z), T(x0, y + .05, z)]); ln(k, x0 + .2, x1 - .2, y + .02, y + .045, .42, .52, c='glow', g=1.4, f='yZz'); k.lamp(-3.05, y, .5, 1.2, .1, 1.3); ln(k, x0, x1, y + .055, y + .075, z, z + .012, c='rm_hot', g=1.2, f='Zy')
        A = [V(-3.05, 3.40, .27), V(-3.05, 3.62, .30), V(-2.85, 3.77, .32), V(5.86, 3.77, .32)]; k.tube('steel', A, .19, 9); [k.tube('steel:stone', [V(x, 3.77, .32), V(x + .05, 3.77, .32)], .207, 9) for x in (-1.2, 1.1, 3.4)]
        # rail with pans and ladles
        k.tube('steel', [V(-4.4, 2.02, .06), V(-1.7, 2.02, .06)], .01, 4); [pan(k, x, 2.02, .06, r) for x, r in ((-4.25, .11), (-3.98, .13), (-2.0, .12))]; [ladle(k, x, 2.02, .07) for x in (-2.4,)]
        # moon
        k.box('slats:rm_dark', -1.45, 1.45, .92, 3.52, 0, .05, 'xXZY'); k.box('black', -1.30, 1.30, 1.84, 3.44, .05, .12, 'xXyY'); card(k, 'neon', -1.30, 1.30, 1.84, 3.44, .12); k.lamp(0, 2.6, .5, 1.0, .1, .7, 0); [ln(k, x, x + .02, .95, 3.48, .05, .062, c='rm_red', g=1.3, f='ZxX') for x in (-1.41, 1.39)]
        shelfboard(k, -1.3, 1.3, 1.50); bottles(k, -1.25, -.35, 1.50, .14, 6, .30); bottles(k, .42, 1.25, 1.50, .14, 5, .30); [stack(k, x, 1.50, .14, 4, c, .09) for x, c in ((-.2, 'rm_lac'), (.02, 'rm_bowl'), (.24, 'rm_lac'))]
        with k.at(-.9, .92, .34): k.rbox('steel', -.28, .28, 0, .34, -.18, .2, .05); k.box('black', -.2, .2, .1, .2, .2, .206, 'Z'); k.ring('steel', [(.12, .34), (.13, .40), (.05, .44)], 8)
        [stack(k, x, .92, .36, 6, c, .115) for x, c in ((-.3, 'rm_blue'), (.0, 'rm_bowl'), (.3, 'rm_lac'))]; k.box('oak', .60, 1.25, .92, .955, .15, .6, 'xXZY'); [k.box('leaf3', .68 + i * .13, .76 + i * .13, .955, .985, .22, .5, 'xXZY') for i in range(4)]
        # bowls on the right
        k.box('slats:rm_wood', 1.50, 2.82, .92, 3.45, 0, .04, 'xXZY')
        for i, y in enumerate((1.36, 1.76, 2.16)): shelfboard(k, 1.55, 2.78, y); [stack(k, 1.70 + j * .24, y, .14, int(k.r.integers(3, 6)), ('rm_bowl', 'rm_blue', 'rm_lac', 'ink', 'sage')[(i * 2 + j) % 5], .095) for j in range(5)]
        with k.at(2.2, .92, .36): k.rbox('ink', -.24, .24, 0, .32, -.2, .22, .06); k.box('rm_hot', -.03, .03, .10, .13, .221, .225, 'Z', 1.4); k.box('steel', -.18, .18, .16, .20, .22, .235, 'ZYy')
        [board(k, n, x, 2.62, 1.05) for n, x in (('m0', -4.12), ('m1', -3.06), ('m2', -2.0))]; board(k, 'm3', 2.16, 2.62, .5)
def kitchen_left(k):
    with k.at(-5.83, 0, -6.75, pi / 2):                                                                                                                    # local x: from the street end (-3.2) to the back (3.4)
        k.quad('marble:rm_tile', [V(-3.2, .9, .012), V(3.4, .9, .012), V(3.4, 2.75, .012), V(-3.2, 2.75, .012)]); [k.box('rm_wall', -3.2, 3.4, y, y + .012, .012, .02, 'Z') for y in (1.2, 1.5, 1.8, 2.1, 2.4)]; [k.box('rm_wall', x, x + .012, .92, 2.75, .012, .019, 'Z') for x in np.arange(-3.0, 3.4, .4)]
        k.box('steel', -3.2, 3.3, .10, .88, 0, .58, 'xZ'); k.box('black', -3.2, 3.3, 0, .1, 0, .54, 'xZ'); k.box('steel', -3.2, 3.4, .88, .92, 0, .61, 'xZYy'); k.solid(-3.2, 3.4, .95, 0, .61)
        for x in (-2.0, -1.2, -.4): k.box('black', x, x + .74, .14, .84, .58, .59, 'Z'); k.box('rm_cyan', x + .05, x + .69, .75, .79, .59, .594, 'Z', 1.0); [k.box(c, x + .06 + i * .16, x + .19 + i * .16, .2, .2 + .1 * (2 + i % 3), .59, .594, 'Z', .5) for i, c in enumerate(('leaf3', 'terracotta', 'bone', 'ochre'))]
        for j, y in enumerate((1.45, 1.95)):
            shelfboard(k, -3.1, 3.1, y, .30); x = -2.95
            while x < 2.9:
                q = (int((x + 3) * 1.3) + j) % 3
                if q == 0: [stack(k, x + i * .22, y, .16, int(k.r.integers(3, 6)), ('rm_bowl', 'rm_lac', 'rm_blue')[(i + j) % 3], .09) for i in range(3)]; x += .72
                elif q == 1: bottles(k, x - .02, x + .52, y, .16, 4, .30); x += .64
                else:
                    for i in range(2):
                        with k.at(x + .05 + i * .26, y, .16): k.ring(('ochre', 'terracotta', 'sage')[(i + j) % 3], [(.085, 0), (.09, .19)], 5, a0=pi - .1, a1=2 * pi + .1, cap=False); k.box('oak', -.08, .08, .19, .215, -.08, .08, 'xXZY')
                    x += .58
        with k.at(-2.5, .92, .3): k.rbox('ink', -.22, .22, 0, .34, -.2, .2, .07); k.box('rm_cyan', -.05, .05, .1, .15, .201, .204, 'Z', 1.2)
        k.box('oak', -1.9, -1.2, .92, .955, .08, .52, 'xXZY'); [k.box('leaf3', -1.82 + i * .1, -1.75 + i * .1, .955, .98, .15, .45, 'xXZY') for i in range(3)]; k.box('steel', -1.45, -1.41, .955, .965, .15, .45, 'xXZY'); [k.box(c, x, x + .2, .92, 1.0, .1, .5, 'xXZY') for x, c in ((-1.05, 'steel'), (-.82, 'steel'), (-.59, 'steel'))]; [k.box(c, x + .02, x + .18, 1.0, 1.006, .13, .47, 'Y') for x, c in ((-1.05, 'terracotta'), (-.82, 'leaf3'), (-.59, 'ochre'))]
        k.box('black', .1, .8, .921, .926, .1, .5, 'Y'); k.tube('steel', [V(.45, .92, .08), V(.45, 1.24, .08), V(.45, 1.28, .2), V(.45, 1.2, .28)], .014, 5); [stack(k, 1.2 + i * .27, .92, .3, 6, c, .11) for i, c in enumerate(('rm_lac', 'rm_bowl', 'rm_blue'))]
        k.box('black', -3.2, 3.4, 2.75, 2.80, .012, .06, 'ZYy'); [card(k, 'tanzaku', -2.9 + i * 2.0, -1.3 + i * 2.0, 2.86, 3.66, .03) for i in range(3)]
def build(k):
    k.amb = .66
    shell(k, V, 'plaster:rm_wall', ceil='plaster:rm_ceil')
    kitchen_back(k); kitchen_left(k)
    # ---- counter: long leg on the left, short leg across the back
    with k.at(-3.62, 0, -6.05, pi / 2):
        counter(k, -2.65, 2.65)
        for i, x in enumerate((-2.0, -.95, .1, 1.15)):
            bowl(k, x, 1.035, -.10, i, ('rm_lac', 'ink', 'rm_blue')[i % 3], yaw=.2 * (-1) ** i) if i != 2 else None; cup(k, x + .24, 1.035, -.16, ('sage', 'rm_blue')[i % 2]); caddy(k, x + .55, 1.035, -.32) if i != 1 else None
            if i % 2: bowl(k, x + .1, 1.20, -.53, i + 1, 'rm_lac', sticks=0)
        [stack(k, x, 1.2, -.53, 3, 'rm_bowl', .08, False) for x in (-2.35, -.35, 1.9)]
    with k.at(-.70, 0, -8.72):
        counter(k, -3.54, 3.2)
        for i, x in enumerate((-1.9, -.75, .75, 1.9)): bowl(k, x, 1.035, -.10, i + 1, ('rm_blue', 'rm_lac', 'ink')[i % 3], yaw=.25 * (-1) ** i) if i != 1 else None; caddy(k, x + .5, 1.035, -.32) if i != 0 else None; cup(k, x - .24, 1.035, -.14, ('rm_blue', 'sage')[i % 2]); 
        [bowl(k, x, 1.20, -.53, i, 'rm_lac', sticks=0) for i, x in enumerate((-1.05, 1.35))]; k.box('black', 2.55, 2.95, 1.035, 1.08, -.36, -.06, 'xXzZY')
        with k.at(2.75, 1.08, -.2, 0): k.box('ink', -.17, .17, .02, .24, -.03, 0, 'xXYZz'); card(k, 'm3', -.15, .15, .035, .225, .012)
    # flap and partition towards the toilets
    k.box('slats:rm_wood', 2.50, 2.92, .10, 1.0, -9.32, -9.26, 'zZY'); k.solid(2.50, 2.92, 1., -9.34, -9.24); k.box('walnut:rm_beam', 2.92, 3.0, 0, 2.75, -10.83, -8.60, 'xXZY'); k.box('slats:rm_wood', 3.0, 3.03, .1, 2.65, -10.8, -8.68, 'X'); ln(k, 2.95, 2.97, .1, 2.7, -8.60, -8.588, c='rm_hot'); k.solid(2.90, 3.02, 2.7, -10.83, -8.60)
    with k.at(2.90, 0, -9.75, -pi / 2): k.box('black', -.75, .75, 1.6, 2.4, 0, .02, 'xXyY'); card(k, 'tanzaku', -.75, .75, 1.6, 2.4, .02)
    # ---- posts, beam and curtains over the long leg
    [k.box('walnut:rm_beam', -4.02, -3.86, 1.2 if z < -4 else 0, 4.2, z - .08, z + .08, 'xXzZ') for z in (-8.66, -3.40)]; k.box('walnut:rm_beam', -4.02, -3.86, 2.72, 2.90, -8.58, -3.48, 'xXyY'); ln(k, -3.86, -3.848, 2.80, 2.82, -8.55, -3.5, c='rm_hot', g=1.3, f='X'); k.lamp(-3.7, 2.7, -6, .05, 2.4, 1.1)
    for i in range(4):
        z = -4.15 - i * 1.26; q = i
        with k.at(-3.80, 0, z, pi / 2): card(k, 'noren', -.52, .52, 2.10, 2.74, .02, (q / 4, 0, (q + 1) / 4, 1)); k.quad('linen:rm_blue', [V(.52, 2.10, 0), V(-.52, 2.10, 0), V(-.52, 2.74, 0), V(.52, 2.74, 0)])
    # cold line under the ceiling, seams, conduit
    ln(k, -5.83, -5.80, 3.78, 3.81, -10.0, -.4, c='rm_cyan', g=1.25, f='XyY'); ln(k, 5.80, 5.83, 3.78, 3.81, -10.4, -.4, c='rm_cyan', g=1.25, f='xyY'); [k.lamp(s * 5.6, 3.8, -5, .02, 4.4, .55, 0) for s in (-1, 1)]
    k.box('plaster:rm_pan', 5.80, 5.83, .10, 1.10, -10.1, -7.0, 'xYZ'); ln(k, 5.80, 5.815, 1.12, 1.14, -10.1, -7.0, c='rm_hot', f='xY'); k.box('plaster:rm_pan', -5.83, -5.80, .10, 1.10, -3.3, -.4, 'XY'); ln(k, -5.815, -5.80, 1.12, 1.14, -3.3, -.4, c='rm_hot', f='XY')
    k.box('steel:stone', 5.66, 5.83, 2.30, 2.75, -9.75, -9.35, 'xzZyY'); k.box('steel:stone', 5.76, 5.80, 2.75, 3.78, -9.60, -9.56, 'xzZ'); k.box('rm_hot', 5.652, 5.659, 2.62, 2.66, -9.50, -9.44, 'x', 1.4)
    with k.at(5.83, 0, -9.30, -pi / 2): frame(k, 'p2', 0, 1.72, .62, .9)
    with k.at(-4.72, 0, -3.36): k.box('black', -.55, .55, .22, .92, 0, .035, 'xXyY'); card(k, 'm1', -.55, .55, .22, .92, .035)
    # end of the kitchen towards the window
    k.box('slats:rm_dark', -5.83, -3.62, 0, 1.12, -3.46, -3.36, 'zZX'); k.box('oak:rm_wood', -5.83, -3.60, 1.12, 1.16, -3.52, -3.28, 'zZXYy'); ln(k, -5.8, -3.65, 1.09, 1.105, -3.36, -3.348, f='Zy'); k.solid(-5.83, -3.6, 1.15, -3.5, -3.3)
    [stack(k, x, 1.16, -3.4, 5, c, .1, False) for x, c in ((-5.5, 'rm_blue'), (-5.22, 'rm_lac'))]; bottles(k, -4.95, -4.3, 1.16, -3.4, 3, .30, True)
    for b in ((-3.52, -2.45, -8.62, -3.36), (-2.45, 2.90, -8.62, -7.62)): k.box('nero:sand', b[0], b[1], 0, .030, b[2], b[3], 'XZxY')
    k.box('steel:brass', -2.45, -2.42, 0, .034, -7.62, -3.36, 'XYZ'); k.box('steel:brass', -2.45, 2.90, 0, .034, -7.62, -7.59, 'ZYX'); k.box('linen:stone', -1.0, 1.0, 0, .028, -2.1, -.55, 'xXzZY'); k.box('linen:rm_lac', -.92, .92, .028, .036, -2.02, -.63, 'Y')
    # ---- stools
    for i, z in enumerate((-4.05, -5.05, -6.10, -7.15)): stool(k, -3.10 + (.0, .10, -.04, .06)[i], z, .018)
    for i, x in enumerate((-2.45, -1.15, .75, 1.95)): stool(k, x, -8.18 + (.05, 0, .12, 0, .06)[i], .018)
    # ---- booths
    for i, z in enumerate((-2.35, -4.17, -5.99)): booth(k, z, i)
    for z in (-1.44, -3.26, -5.08, -6.90): divider(k, z)
    with k.at(5.83, 0, -4.17, -pi / 2):                                                                                                                     # local x: + is the street side
        k.box('walnut:rm_dark', -2.7, 2.7, .1, 1.42, 0, .015, 'Z'); ln(k, -2.7, 2.7, 1.43, 1.45, 0, .03, c='rm_amber', f='ZYy', g=1.25); [k.lamp(x, 1.5, .10, .7, .02, .22, 0) for x in (-1.8, 0, 1.8)]
        frame(k, 'p0', -1.82, 2.0, .62, .90); frame(k, 'p1', 0, 2.0, .62, .90); frame(k, 'p2', 1.82, 2.0, .62, .90)
        k.box('walnut:rm_beam', -2.78, 2.78, 2.58, 2.68, 0, .06, 'xXyYZ'); k.box('black', -2.65, -.15, 2.84, 3.60, 0, .06, 'xXyY'); card(k, 'frieze', -2.65, -.15, 2.84, 3.60, .06); k.box('black', .45, 2.35, 2.77, 3.72, 0, .06, 'xXyY'); card(k, 'hello', .45, 2.35, 2.77, 3.72, .06)
    for i, z in enumerate((-2.35, -4.17, -5.99)): lantern(k, 4.95, 1.86, z, .17, .42, 3.86, -pi / 2, .75)
    # ---- back right: toilets behind a curtain, drinks, crates
    with k.at(3.75, 0, -10.83):
        k.box('walnut:rm_beam', -.62, -.5, 0, 2.3, 0, .10, 'xXZ'); k.box('walnut:rm_beam', .5, .62, 0, 2.3, 0, .10, 'xXZ'); k.box('walnut:rm_beam', -.70, .70, 2.3, 2.42, 0, .14, 'xXyYZ'); k.quad('rm_dark', [V(-.5, 0, .012), V(.5, 0, .012), V(.5, 2.3, .012), V(-.5, 2.3, .012)]); ln(k, -.5, .5, .10, .115, .013, .03, c='rm_hot', f='ZY')
        [card(k, 'noren', x, x + .235, 1.15 + (.02 if i % 2 else 0), 2.29, .06 + .012 * (i % 2), (.02 + i * .25, .0, .09 + i * .25, 1)) for i, x in enumerate((-.49, -.245, 0, .245))]; k.box('black', -.58, .58, 2.52, 2.73, 0, .06, 'xXyY'); card(k, 'door', -.58, .58, 2.52, 2.73, .06); k.lamp(0, 2.25, .4, .4, .05, .5)
    with k.at(5.14, 0, -10.83): coolbox(k, 1.18, 2.35, .66)
    with k.at(5.60, 0, -7.95, -pi / 2):
        [crate(k, y, c, a) for y, c, a in ((0, 'rm_crate', 0), (.28, 'rm_crate2', .06))]; crate_bottles(k, .28); k.solid(-.25, .25, .6, -.22, .2)
    with k.at(5.58, 0, -7.42, -pi / 2): crate(k, 0, 'rm_crate2', -.08); crate_bottles(k, 0); k.solid(-.25, .25, .35, -.2, .2)
    with k.at(5.83, 0, -8.3, -pi / 2): k.box('black', -.24, .24, 1.25, 3.17, 0, .07, 'xXyY'); card(k, 'vert', -.24, .24, 1.25, 3.17, .07); k.lamp(0, 2.2, .3, .1, .1, .3, 0)
    # ---- front left: window bar with the dishes of the house, vending machine
    with k.at(-3.75, 0, -.86):
        k.box('oak:rm_wood', -1.95, 1.75, 1.0, 1.05, -.12, .40, 'xXzZYy'); k.box('slats:rm_dark', -1.95, 1.75, .10, 1.0, .30, .36, 'xXzZ'); ln(k, -1.9, 1.7, .965, .98, .285, .30, f='z'); k.solid(-1.95, 1.75, 1.05, -.12, .42); k.lamp(-.1, .95, .2, 1.6, .02, .3)
        for i in range(5):
            x = -1.55 + i * .72; k.box('walnut:rm_dark', x - .19, x + .19, 1.05, 1.13, .02, .34, 'xXzZY'); bowl(k, x, 1.13, .17, i, ('rm_lac', 'rm_blue', 'ink')[i % 3], .13, 0, pi); k.poster([V(x - .17, 1.055, .352), V(x + .17, 1.055, .352), V(x + .17, 1.125, .352), V(x - .17, 1.125, .352)], uv('price', i / 5, .2, (i + 1) / 5, .8))
        [stool(k, x, -.52 + d) for x, d in ((-.85, 0), (.55, .06))]
    with k.at(-5.83, 0, -2.45, pi / 2): coolbox(k, 1.05, 2.05, .68, body='rm_lac'); frame(k, 'p1', 1.25 - 2.3, 2.1, .62, .9)
    # ---- front right: kiosk, barrels
    with k.at(2.05, 0, -1.55, -pi / 2 + .25):
        k.rbox('ink', -.26, .26, 0, .05, -.22, .22, .02); k.box('ink', -.21, .21, .05, 1.92, -.10, .08, 'xXzZY'); card(k, 'kiosk', -.185, .185, 1.02, 1.80, .092); [ln(k, *sorted((s * .203, s * .215)), .1, 1.88, .05, .09, c='rm_red', g=1.3, f='Z' + ('X' if s > 0 else 'x')) for s in (-1, 1)]; k.box('steel', -.12, .12, .72, .90, .08, .15, 'xXZYy'); k.box('rm_cyan', -.06, .06, .80, .83, .15, .154, 'Z', 1.3); k.box('white', -.04, .04, .60, .70, .085, .10, 'Z'); k.poster([V(.19, .95, -.115), V(-.19, .95, -.115), V(-.19, 1.80, -.115), V(.19, 1.80, -.115)], uv('vert', 0, 0, 1, .55)); k.solid(-.24, .24, 1.9, -.2, .2); k.lamp(0, 1.4, .3, .15, .05, .25, 0)
    with k.at(4.35, 0, -.86, pi):
        for x, y in ((-.95, 0), (-.32, 0), (.31, 0), (-.63, .56)):
            with k.at(x, y, 0): k.ring('oak', [(.25, .02), (.285, .27), (.25, .54)], 8, cap=True); k.ring('rm_lac', [(.28, .455), (.272, .485)], 8, cap=False); [card(k, 'barrel', -.17, .17, .13, .42, z) for z in (.30,)]; k.poster([V(.17, .13, -.30), V(-.17, .13, -.30), V(-.17, .42, -.30), V(.17, .42, -.30)], uv('barrel'))
        k.solid(-1.25, .62, 1.1, -.3, .3)
    # ---- ceiling: beams, a slatted raft with a line of light, cables, lanterns in two rows
    for z in (-1.25, -3.15, -5.05, -6.95, -8.85): k.box('walnut:rm_beam', -5.83, 5.83, 3.93, 4.22, z - .10, z + .10, 'zZy')
    for x in (-3.3, 3.3): k.box('walnut:rm_beam', x - .08, x + .08, 3.86, 4.06, -10.4, -.4, 'xXyz')
    k.box('slats:rm_wood', -1.75, 1.75, 3.60, 3.68, -7.4, -1.5, 'xXzZy')
    for b in ((-1.80, -1.76), (1.76, 1.80)): ln(k, *b, 3.60, 3.64, -7.4, -1.5, c='rm_hot', g=1.4, f='xXyY')
    for b in ((-7.45, -7.41), (-1.49, -1.45)): ln(k, -1.8, 1.8, 3.60, 3.64, *b, c='rm_hot', g=1.4, f='zZyY')
    for x in (-.85, .85): k.box('black', x - .03, x + .03, 3.56, 3.598, -7.0, -1.9, 'xXzZy')
    for x in (-.85, .85):
        for z in (-2.4, -4.4, -6.4):
            with k.at(x, 0, z): k.cyl('black', .055, 3.38, 3.56, 7, cap=False); k.quad('glow', [V(-.04, 3.385, -.04), V(.04, 3.385, -.04), V(.04, 3.385, .04), V(-.04, 3.385, .04)], None, 1.6); k.lamp(0, 3.36, 0, .05, .05, .75)
    for s in (-1, 1):
        for i, z in enumerate((-2.9, -5.2, -7.5)): lantern(k, s * 2.45, 2.80 + .14 * (i % 2), z, .24, .62, 4.2, 0, 1.2)
    [k.tube('black', [V(-5.6 + d, 4.02, -10.6), V(-5.6 + d, 3.98, -5), V(-5.6 + d, 4.02, -.5)], .02) for d in (0, .06)]; k.tube('steel:stone', [V(5.55, 3.95, -10.8), V(5.55, 3.95, -.4)], .045, 6); k.lamp(-4.6, 3.9, -1.9, .8, .6, 1.0); k.lamp(4.6, 3.9, -8.9, .8, .8, 1.1); k.lamp(4.5, 3.9, -1.2, .8, .4, .8); k.lamp(0, 3.95, -9.2, 3, .3, 1.1); k.lamp(3.9, 2.0, -9.6, .3, .3, .5, 0); k.lamp(-4.75, 2.6, -6.5, .1, 2.6, .8); k.lamp(0, 3.3, -8.0, 3.5, .1, .9, 0); k.lamp(0, 3.3, -3.0, 3.5, .1, .7, 0)
# ---------------------------------------------------------------- the picture
JP, LA = "font-family='Noto Sans CJK JP'", "font-family='Poppins,Montserrat'"
def topbowl(x, y, r, v=0):
    """ramen from above"""
    b = (('#e2b274', '#c98d48'), ('#c4682c', '#93401a'), ('#7a4520', '#4c2610'))[v]; o = f"<g transform='translate({x},{y}) scale({r / 64})'><circle r='64' fill='{b[1]}'/><circle r='60' fill='{b[0]}'/>"; rg = np.random.default_rng(v + 4)
    for i in range(16): a = i * 5 - 40; o += f"<path d='M{-52 + abs(a) * .5:.0f},{a} q20,{rg.uniform(-14, 14):.0f} 45,0 t52,{rg.uniform(-6, 6):.0f}' stroke='{('#f6dd9c', '#e9c67c')[i % 2]}' stroke-width='3.4' fill='none'/>"
    o += f"<g><rect x='14' y='-58' width='34' height='42' rx='2' fill='#16241c' transform='rotate(16)'/><rect x='17' y='-55' width='28' height='36' fill='#22382b' transform='rotate(16)'/></g>"
    for a, c in ((0, 0), (17, -9)): o += f"<ellipse cx='{-24 + a}' cy='{-22 + c}' rx='21' ry='15' fill='#8d4a2c'/><ellipse cx='{-24 + a}' cy='{-23 + c}' rx='16' ry='10' fill='#d18a63'/><path d='M{-36 + a},{-22 + c} q10,-7 22,0' stroke='#f3cfae' stroke-width='3' fill='none'/>"
    o += "<ellipse cx='-24' cy='20' rx='17' ry='14' fill='#fff6e6'/><circle cx='-23' cy='20' r='8.5' fill='#f59a1c'/><circle cx='-25' cy='18' r='3' fill='#ffc760'/>"
    o += "<circle cx='22' cy='22' r='14' fill='#fffaf4'/><path d='M22,22 a4,4 0 0 1 7,2 a8,8 0 0 1 -14,3 a10,10 0 0 1 12,-15' stroke='#f0588a' stroke-width='3.4' fill='none'/>"
    for i in range(16): a, q = rg.uniform(0, 6.28), rg.uniform(0, 17); o += f"<circle cx='{2 + q * math.cos(a):.0f}' cy='{42 + .5 * q * math.sin(a):.0f}' r='3' fill='none' stroke='{('#6fc04a', '#b2e27c')[i % 2]}' stroke-width='2'/>"
    return o + "</g>"
def sidebowl(x, y, s, c='#e0402c'):
    return f"<g transform='translate({x},{y}) scale({s})'><path d='M-40,-4 q10,-12 20,-4 t20,-2 t20,0 t20,6 z' fill='#f7d98e'/><path d='M8,-10 l6,-26 20,5 -4,24 z' fill='#1f3a2c'/><ellipse cx='-14' cy='-9' rx='10' ry='7' fill='#fff4e0'/><ellipse cx='-14' cy='-9' rx='5' ry='4' fill='#f59a1c'/><path d='M-48,-4 h96 q-4,34 -30,40 v6 h-36 v-6 q-26,-6 -30,-40 z' fill='{c}'/><path d='M-44,6 h88' stroke='#fff2dc' stroke-width='3'/><path d='M-30,-14 L-62,-44 M-24,-16 L-52,-50' stroke='#e8b878' stroke-width='3.5'/></g>"
def neon(body, col, w=5, core='#fff4ee'):
    """a tube: wide halo, colour, hot core; body uses S for the stroke or fill colour"""
    return f"<g filter='url(#b2)' opacity='.75'>{body.replace('SW', str(w * 2.4)).replace('SC', col)}</g><g filter='url(#b1)'>{body.replace('SW', str(w * 1.5)).replace('SC', col)}</g>{body.replace('SW', str(w)).replace('SC', col)}{body.replace('SW', str(w * .32)).replace('SC', core)}"
def T(x, y, s, t, c, f=JP, w=700, a='middle', e=''): return f"<text x='{x}' y='{y}' font-size='{s}' {f} font-weight='{w}' text-anchor='{a}' fill='{c}' {e}>{t}</text>"
def NT(x, y, s, t, w, f=JP, fw=700, e=''): return f"<text x='{x}' y='{y}' font-size='{s}' {f} font-weight='{fw}' text-anchor='middle' fill='none' stroke='SC' stroke-width='SW' stroke-linejoin='round' {e}>{t}</text>"
def vertical(x, y, s, t, c, step=1.04, w=700): return ''.join(T(x, y + i * s * step, s, '｜' if ch == 'ー' else ch, c, w=w) for i, ch in enumerate(t))
def picture(path):
    o = {}
    # neon: red moon, bowl, name
    s = "<rect width='512' height='320' fill='#150b14'/>" + ''.join(f"<rect x='{x}' width='13' height='320' fill='#21121c'/><rect x='{x}' width='2' height='320' fill='#2e1a26'/>" for x in range(0, 512, 16)) + "<circle cx='256' cy='140' r='190' fill='url(#halo)'/>"
    s += neon("<circle cx='256' cy='128' r='104' fill='none' stroke='SC' stroke-width='SW'/>", '#ff2b3f', 7) + "<circle cx='256' cy='128' r='97' fill='#ff2b3f' opacity='.16'/>"
    s += neon("<path d='M196,132 h120 q-6,46 -40,54 v8 h-40 v-8 q-34,-8 -40,-54 z' fill='none' stroke='SC' stroke-width='SW' stroke-linejoin='round'/>", '#ffb13d', 5) + neon("<path d='M206,130 q10,-20 25,0 q12,-20 25,0 q12,-20 25,0 q12,-20 25,0' fill='none' stroke='SC' stroke-width='SW'/><path d='M282,118 L344,62 M294,120 L354,74' stroke='SC' stroke-width='SW' stroke-linecap='round'/>", '#ffe08a', 4)
    s += neon("<path d='M228,96 q-10,-14 0,-26 t0,-24 M252,92 q-10,-14 0,-26 t0,-24' fill='none' stroke='SC' stroke-width='SW' stroke-linecap='round'/>", '#49e6ff', 4)
    s += neon(NT(256, 286, 52, 'LUNA ROJA', 'SW', LA, 700, "letter-spacing='5'"), '#ff3d7a', 3.2) + neon(''.join(NT(x, 118 + 44 * i, 38, c, 'SW') for x, t in ((68, '赤月麺'), (444, '終夜営')) for i, c in enumerate(t)), '#49e6ff', 2.4); o['neon'] = s
    # menu boards
    for n, (v, es, jp, sub, pr, c) in enumerate(((0, 'TONKOTSU', '豚骨ラーメン', 'Caldo de cerdo, 18 horas', '980', '#ffb347'), (1, 'MISO PICANTE', '辛味噌ラーメン', 'Miso rojo y chile', '1050', '#ff6a3c'), (2, 'SHOYU', '醤油ラーメン', 'Soja, pollo y alga nori', '920', '#ffd27a'))):
        o[f'm{n}'] = f"<rect width='256' height='160' fill='#1d120e'/><rect width='256' height='160' fill='url(#warm)'/><rect y='0' width='256' height='6' fill='{c}'/>" + f"<circle cx='66' cy='86' r='60' fill='#0c0706' opacity='.6'/><circle cx='66' cy='82' r='59' fill='#b3271e'/><circle cx='66' cy='82' r='55' fill='#f2e6d2'/>" + topbowl(66, 82, 51, v) + T(136, 40, 17 if len(jp) > 6 else 19, jp, '#fff1da', a='start') + T(136, 66, 14.5 if len(es) > 9 else 19.5, es, c, LA, 700, 'start') + T(136, 86, 9.2, sub, '#e4cfb4', LA, 500, 'start') + T(136, 134, 36, pr, '#fff6e4', LA, 700, 'start') + T(244, 134, 15, '円', '#e4cfb4', a='end') + f"<rect x='136' y='144' width='108' height='3' fill='{c}'/>"
    o['m3'] = "<rect width='256' height='160' fill='#0d1a20'/><rect width='256' height='6' fill='#3fe0ff'/>" + T(14, 32, 18, '一品・飲物', '#dffaff', a='start') + T(242, 31, 13, 'EXTRAS', '#3fe0ff', LA, 700, 'end') + ''.join(T(14, 53 + i * 18.6, 13.5, a, '#f4ead8', LA, 600, 'start') + T(158, 53 + i * 18.6, 12, b, '#9fd6e2', a='middle') + T(242, 53 + i * 18.6, 14, p, '#ffc46a', LA, 700, 'end') for i, (a, b, p) in enumerate((('Gyoza (6)', '餃子', '480'), ('Huevo', '味玉', '150'), ('Karaage', '唐揚げ', '560'), ('Arroz', 'ご飯', '180'), ('Té frío', '冷茶', '200'), ('Cerveza', '生ビール', '520'))))
    # lantern, unrolled: 8 sides, ribs, one character on the front and one behind
    s = "<rect width='256' height='128' fill='url(#paper)'/>"
    for x, c in ((128, '麺'), (0, '月'), (256, '月')): s += T(x, 86, 60, c, '#2a0806', w=900)
    s += ''.join(f"<rect y='{y}' width='256' height='1.6' fill='#5c0d08' opacity='.55'/><rect y='{y + 2}' width='256' height='1.6' fill='#ffd9a0' opacity='.22'/>" for y in range(4, 128, 9)); o['lamp'] = s
    # curtain in four pieces
    s = ''.join(f"<rect x='{i * 128}' width='128' height='128' fill='url(#cloth)'/>" + ''.join(f"<rect x='{i * 128 + x}' width='{w}' height='128' fill='{c}' opacity='.18'/>" for x, w, c in ((6, 10, '#000'), (30, 16, '#6c7cff'), (62, 12, '#000'), (96, 18, '#6c7cff'), (120, 8, '#000'))) + f"<g transform='translate({i * 128 + 64} 68) scale(.65 1)'><circle r='48' fill='#c9281f'/>" + T(0, 26, 70, c, '#fff0da', w=900) + '</g>' + f"<rect x='{i * 128}' width='128' height='9' fill='#0b1024'/>" for i, c in enumerate('らー麺屋')); o['noren'] = s
    # strips of paper with the dishes
    s = "<rect width='256' height='128' fill='#18262c'/>"
    for i, (t, r) in enumerate((('豚骨', 0), ('味噌', 1), ('醤油', 0), ('塩', 0), ('餃子', 1), ('炒飯', 0), ('煮卵', 0), ('麦酒', 1))): x = 4 + i * 31.5; s += f"<g transform='rotate({(-1.2, .8, -.4, 1.1)[i % 4]} {x + 14} 10)'><rect x='{x}' y='7' width='27' height='114' fill='{'#d8c9a4' if not r else '#b5301f'}'/>" + vertical(x + 13.5, 36, 21, t, '#241612' if not r else '#ffeccb') + T(x + 13.5, 108, 10, ('980', '1050', '920', '900', '480', '620', '150', '520')[i], '#8c2015' if not r else '#ffeccb', LA) + "</g>"
    o['tanzaku'] = s
    # posters
    s = "<rect width='176' height='256' fill='#e8d3a6'/><circle cx='88' cy='104' r='66' fill='#d4301f'/>" + ''.join(f"<path d='M-10,{196 + i * 13} q24,-22 48,0 t48,0 t48,0 t48,0 t48,0' stroke='{('#1d3b66', '#3f7fa8')[i % 2]}' stroke-width='7' fill='none'/>" for i in range(5)) + sidebowl(88, 126, 1.15, '#1d3b66') + vertical(24, 34, 20, '赤月麺', '#1f1a1c') + T(88, 246, 15, 'CALDO DE LUNA', '#fff3da', LA, 700, e="stroke='#1d2b46' stroke-width='3' paint-order='stroke'"); o['p0'] = s
    s = "<rect width='176' height='256' fill='#141a3a'/><rect y='120' width='176' height='136' fill='#2b1746'/>" + ''.join(f"<rect x='{x}' y='{y}' width='{w}' height='{230 - y}' fill='{c}'/>" + ''.join(f"<rect x='{x + 4 + 7 * a}' y='{y + 6 + 10 * b}' width='3' height='4' fill='{('#ffcf6b', '#46e2ff', '#ff5a9d')[(a + b + x) % 3]}'/>" for a in range(int((w - 6) // 7)) for b in range(int((222 - y) // 10)) if (a * 3 + b * 5 + x) % 4) for x, y, w, c in ((0, 132, 34, '#1b1f4a'), (30, 100, 28, '#241c55'), (58, 146, 30, '#161a3e'), (90, 112, 32, '#251a50'), (122, 138, 26, '#171c44'), (146, 92, 32, '#1f1b4c'))) + "<rect y='214' width='176' height='42' fill='#0c0f24'/>" + T(88, 66, 60, '24', '#ff4a6a', LA, 800) + T(88, 88, 15, 'HORAS ABIERTO', '#fff0d8', LA, 700) + T(88, 244, 22, '年中無休', '#46e2ff', w=900); o['p1'] = s
    s = "<rect width='176' height='256' fill='#d9402a'/>" + ''.join(f"<path d='M88,110 L{88 + 260 * math.cos(a):.0f},{110 + 260 * math.sin(a):.0f} L{88 + 260 * math.cos(a + .2):.0f},{110 + 260 * math.sin(a + .2):.0f} z' fill='#f0713a'/>" for a in np.arange(0, 6.28, .3927)) + "<circle cx='88' cy='112' r='74' fill='#1a1a22'/><circle cx='88' cy='112' r='69' fill='#f2e6d2'/>" + topbowl(88, 112, 64, 1) + T(88, 30, 21, '激辛チャレンジ', '#fff3d2', w=900) + T(88, 214, 21, 'RETO PICANTE', '#fff3d2', LA, 800) + T(88, 240, 12.5, 'Nivel 10: la casa invita', '#2a0d0a', LA, 700); o['p2'] = s
    # kiosk
    s = "<rect width='168' height='256' fill='#120d14'/><rect width='168' height='40' fill='#d32b32'/>" + T(84, 19, 14, 'PIDE AQUÍ', '#fff', LA, 800) + T(84, 34, 11, 'ご注文はこちら', '#ffe3d0')
    for i, (a, p) in enumerate((('Tonkotsu', '980'), ('Miso', '1050'), ('Shoyu', '920'), ('Shio', '900'))): x, y = 8 + i % 2 * 78, 48 + i // 2 * 82; s += f"<rect x='{x}' y='{y}' width='74' height='76' rx='7' fill='#33262c'/>" + topbowl(x + 37, y + 29, 24, i % 3) + T(x + 6, y + 68, 9, a, '#fff', LA, 600, 'start') + T(x + 69, y + 68, 10, p, '#ffc46a', LA, 700, 'end')
    o['kiosk'] = s + "<rect x='8' y='216' width='152' height='30' rx='15' fill='#22b8d6'/>" + T(84, 236, 13, 'PAGAR ・ 会計', '#04222a', w=800)
    # drinks
    s = "<rect width='168' height='256' fill='#bfeaf2'/><rect width='168' height='256' fill='url(#cold)'/>"; rg = np.random.default_rng(8)
    for j in range(5):
        y = 48 + j * 51; s += f"<rect y='{y - 1}' width='168' height='9' fill='#35525c'/><rect y='{y + 1}' width='168' height='6' fill='#f3f6f2'/>"
        for i in range(8 if j % 2 else 9):
            q = 8 if j % 2 else 9; w = 168 / q; x = i * w; c = ('#e2442f', '#2c8f6a', '#f2b02c', '#f2efe6', '#2f63b8', '#7a3fa0', '#26303c')[(i // 2 * 3 + j * 2) % 7]; c2 = ('#fff', '#ffd35a')[(i // 2) % 2]
            if j % 2: s += f"<rect x='{x + 2.5}' y='{y - 32}' width='{w - 5}' height='31' rx='3' fill='{c}'/><rect x='{x + 2.5}' y='{y - 22}' width='{w - 5}' height='9' fill='{c2}'/><rect x='{x + 4}' y='{y - 31}' width='2.5' height='29' fill='#fff' opacity='.5'/>"
            else: s += f"<rect x='{x + 6.5}' y='{y - 41}' width='{w - 13}' height='12' fill='{c2}'/><path d='M{x + 6.5},{y - 32} h{w - 13} l3.5,8 v23 h-{w - 6} v-23 z' fill='{c}'/><rect x='{x + 3}' y='{y - 18}' width='{w - 6}' height='10' fill='{c2}'/>"
            s += f"<rect x='{x + w / 2 - 5}' y='{y + 2}' width='10' height='4' fill='#d7342c'/>" if i % 2 else ''
    o['fridge'] = s
    o['vert'] = "<rect width='96' height='384' fill='#0a1018'/><rect x='10' y='10' width='76' height='364' rx='14' fill='#123' opacity='.7'/>" + neon("<rect x='10' y='10' width='76' height='364' rx='14' fill='none' stroke='SC' stroke-width='SW'/>", '#ff3d7a', 3.4) + neon(NT(48, 90, 60, 'ラ', 'SW') + "<path d='M48,122 v52' stroke='SC' stroke-width='SW' stroke-linecap='round'/>" + NT(48, 244, 60, 'メ', 'SW') + NT(48, 326, 60, 'ン', 'SW'), '#49e6ff', 3.6)
    o['slim'] = "<rect width='64' height='384' fill='#171016'/>" + ''.join(f"<rect y='{j * 128 + i * 21.33:.1f}' width='64' height='21.4' fill='{b}'/><rect y='{j * 128 + i * 21.33:.1f}' width='64' height='4' fill='{a}'/><rect y='{j * 128 + i * 21.33 + 9:.1f}' width='64' height='2.4' fill='{e}'/><rect y='{j * 128 + i * 21.33 + 16:.1f}' width='64' height='5.4' fill='#0b0708' opacity='.62'/>" for j, (a, b, e) in enumerate((('#f2e8d6', '#b9ad99', '#2c4d86'), ('#e8604a', '#9c2318', '#e0a850'), ('#6d9ad8', '#264a7c', '#e8e2d4'))) for i in range(6)) + "<rect width='64' height='384' fill='url(#drum)'/>"
    for v in range(3): o[f'r{v}'] = f"<rect width='128' height='128' fill='{('#c98d48', '#93401a', '#4c2610')[v]}'/>" + topbowl(64, 64, 66, v)
    o['barrel'] = "<rect width='128' height='128' fill='#eadfc6'/><rect x='5' y='5' width='118' height='118' fill='none' stroke='#b3271e' stroke-width='4'/><circle cx='64' cy='52' r='34' fill='#c9281f'/>" + T(64, 72, 50, '月', '#fff2dc', w=900) + T(64, 112, 17, '赤月 LUNA', '#1f1a1c', w=900)
    o['door'] = "<rect width='352' height='64' fill='#0f1c20'/>" + T(20, 42, 25, 'BAÑOS', '#ffe9c8', LA, 700, 'start') + T(134, 42, 23, 'お手洗い', '#7fe9f7', a='start') + "<g fill='#ffe9c8'><circle cx='268' cy='17' r='6'/><path d='M260,26 h16 l3,18 h-6 v12 h-10 v-12 h-6 z'/><circle cx='312' cy='17' r='6'/><rect x='303' y='26' width='18' height='30' rx='4'/></g>"
    o['price'] = "<rect width='352' height='64' fill='#f4e7c6'/>" + ''.join(f"<rect x='{i * 70.4 + 2}' y='14' width='66' height='36' fill='#fff7e0' stroke='#b3271e' stroke-width='2'/>" + T(i * 70.4 + 35, 41, 22, p, '#b3271e', LA, 800) for i, p in enumerate(('980', '1050', '920', '980', '1050')))
    # long picture: noodles as waves under the moon
    s = "<rect width='640' height='192' fill='#101b36'/><rect width='640' height='192' fill='url(#dusk)'/><circle cx='470' cy='84' r='58' fill='#ff5a3a'/>" + ''.join(f"<rect x='{x}' y='{150 - h}' width='{w}' height='{h}' fill='#1a1c40'/>" + ''.join(f"<rect x='{x + 5 + 9 * a}' y='{157 - h + 11 * b}' width='4' height='5' fill='{('#ffcf6b', '#46e2ff', '#ff5a9d')[(a + 2 * b + x) % 3]}'/>" for a in range(int((w - 8) // 9)) for b in range(int((h - 8) // 11)) if (a * 5 + b * 3 + x) % 3) for x, w, h in ((0, 46, 70), (50, 34, 104), (90, 52, 60), (150, 38, 118), (196, 50, 82), (256, 34, 60), (300, 48, 96), (540, 40, 88), (586, 54, 64)))
    s += ''.join(f"<path d='M-20,{140 + i * 9} q40,{-34 + i * 3} 80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0 t80,0' stroke='{('#ffd98a', '#f0a94a', '#fff0c4')[i % 3]}' stroke-width='6' fill='none'/>" for i in range(7)) + sidebowl(400, 122, 1.2, '#d4301f'); o['frieze'] = s
    s = "<rect width='384' height='192' fill='#0f0d18'/>" + ''.join(f"<rect x='{x}' width='13' height='192' fill='#171426'/>" for x in range(0, 384, 16)) + "<ellipse cx='192' cy='96' rx='200' ry='90' fill='url(#halo2)'/>" + neon(NT(192, 82, 50, 'いただきます', 'SW', JP, 500), '#ff4a9a', 2.8) + neon(NT(192, 146, 40, '¡buen provecho!', 'SW', LA, 600), '#49e6ff', 2.4); o['hello'] = s
    defs = "<defs><filter id='b1' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='3'/></filter><filter id='b2' x='-40%' y='-40%' width='180%' height='180%'><feGaussianBlur stdDeviation='11'/></filter>"
    def lg(i, stops, r=False): return f"<{'radial' if r else 'linear'}Gradient id='{i}' {'' if r else 'x1=\"0\" y1=\"0\" x2=\"0\" y2=\"1\"'}>" + ''.join(f"<stop offset='{a}' stop-color='{c}' stop-opacity='{b}'/>" for a, c, b in stops) + f"</{'radial' if r else 'linear'}Gradient>"
    defs += lg('halo', ((0, '#ff2b3f', .55), (1, '#ff2b3f', 0)), True) + lg('drum', ((0, '#000', .6), (.3, '#000', .30), (.45, '#fff', .12), (.62, '#000', .05), (1, '#000', .6))).replace('x2="0" y2="1"', 'x2="1" y2="0"') + lg('halo2', ((0, '#ff4a9a', .30), (1, '#ff4a9a', 0)), True) + lg('warm', ((0, '#5a2a16', .7), (1, '#1d120e', 0))) + lg('paper', ((0, '#a81a0c', 1), (.22, '#ee4a1c', 1), (.5, '#ff8a3a', 1), (.78, '#ee4a1c', 1), (1, '#a81a0c', 1))) + lg('cloth', ((0, '#1c2658', 1), (.6, '#26347a', 1), (1, '#34449a', 1))) + lg('cold', ((0, '#ffffff', .5), (.5, '#6cc8dc', .3), (1, '#2f7f98', .7))) + lg('dusk', ((0, '#1c1748', 1), (.7, '#8a2f62', .9), (1, '#e0603a', .9))) + "</defs>"
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='1024' height='1024' viewBox='0 0 1024 1024'>{defs}" + ''.join(f"<svg x='{AT[n][0]}' y='{AT[n][1]}' width='{AT[n][2]}' height='{AT[n][3]}' viewBox='0 0 {AT[n][2]} {AT[n][3]}' overflow='hidden'>{b}</svg>" for n, b in o.items()) + "</svg>"
    import cv2; d = tempfile.mkdtemp(); open(d + '/a.svg', 'w').write(svg); subprocess.check_call(['rsvg-convert', '--unlimited', '-w', '1024', '-h', '1024', d + '/a.svg', '-o', d + '/a.png']); cv2.imwrite(path, cv2.imread(d + '/a.png'), [1, 90])
