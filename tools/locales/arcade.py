"""NEBULA ARCADE: uprights along the left wall, dance machine in the window, claw machines, two racing pods and a photo booth on the right, prize counter at the back."""
FLOOR = 'int_stone'
import math, os, subprocess, tempfile, zlib
from base import shell
import park_interiors as PI, numpy as np
V = PI.V; pi = math.pi
PI.PAL.update(cy='35dcff', mg='ff3fa6', vi='8b5bff', lime='a6f24a', am='ffb13c', coral='ff6a55', dusk='5d528f', deep='4a4076', ducto='a9a6c8', loza='68648a', loza2='5f5b80', loza3='706b92', night='37315c', slate='3a3d52', body='2f2b4e', pale='d9d6ee', mint='8fe6cf', pinkp='f4a3c8', sun='ffd873', lila='b9a2f2', blu='4d74d8')
# ------------------------------------------------------------------ atlas: name -> x, y, w, h in the 1024 picture
A = {}
for i in range(7): A[f'g{i}'] = (i % 4 * 192, i // 4 * 148, 192, 148); A[f'm{i}'] = (i % 4 * 192, 296 + i // 4 * 48, 192, 48)
A.update(poster0=(768, 0, 128, 196), poster1=(896, 0, 128, 196), change=(864, 196, 160, 196), sign=(0, 392, 640, 176), race=(640, 392, 256, 144), claw=(640, 536, 256, 72), dance=(0, 568, 256, 160), photo=(256, 568, 256, 160), dhead=(512, 608, 256, 60), phead=(512, 668, 256, 60), carpet=(768, 768, 256, 256), mural=(0, 728, 768, 168), price=(0, 896, 256, 64), gacha=(256, 896, 128, 128), rules=(384, 896, 128, 128), rhead=(512, 896, 256, 56), up=(768, 608, 64, 64), rt=(832, 608, 64, 64), dot=(896, 608, 64, 64), star=(960, 608, 64, 64))
for i in range(4): A[f'b{i}'] = (768 + i * 64, 672, 64, 80)
def uv(n): x, y, w, h = A[n]; e = 1.; return ((x + e) / 1024, (y + e) / 1024, (x + w - e) / 1024, (y + h - e) / 1024)
def pz(k, n, x0, x1, y0, y1, z): z += .008; k.poster([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], uv(n))
def py(k, n, x0, x1, z0, z1, y): k.poster([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], uv(n))
# ------------------------------------------------------------------ pieces (front = +z)
def led(k, a, b, y, c, w=.05, d=.05, body=True):
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz) / 2
    with k.at((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2, math.atan2(-dz, dx)):
        if body: k.box('black', -L, L, .004, d, -w / 2 - .012, w / 2 + .012, 'zZy')
        k.box(c, -L, L, -.006, 0, -w / 2, w / 2, 'yzZ', 1.35)
PROF = [(.34, .10), (.36, .84), (.45, .90), (.45, .95), (.15, 1.03), (.00, 1.60), (.24, 1.70), (.21, 1.97)]                              # z, y of the front of a cabinet
def cabinet(k, i, c, t, w=.72):
    h = w / 2; b = -.42; f = PROF; Q = lambda m, a, e, x=h - .025, g=0: k.quad(m, [V(-x, a[1], a[0]), V(x, a[1], a[0]), V(x, e[1], e[0]), V(-x, e[1], e[0])], None, g)
    k.box('black', -h + .03, h - .03, 0, .10, b, .30, 'xXZ'); Q(c, f[0], f[1]); Q('black', f[1], f[2]); Q(t, f[2], f[3], g=1.1); Q('slate', f[3], f[4]); Q('black', f[4], f[5]); Q('black', f[5], f[6]); k.quad(c, [V(-h, 1.97, .21), V(h, 1.97, .21), V(h, 1.99, b), V(-h, 1.99, b)])
    for s in (-1, 1):                                                                                                                      # side boards with a lit edge
        o = s * h; n = s * (h - .025)
        for a, e in ((f[0], f[1]), (f[1], f[3]), (f[3], f[4]), (f[4], f[5]), (f[5], f[7])):
            za, zb = a[0] + .035, e[0] + .035; P = [V(o, a[1], za), V(o, a[1], b), V(o, e[1], b), V(o, e[1], zb)]; k.quad(c, P if s > 0 else [P[1], P[0], P[3], P[2]])
            q = [V(n, a[1], za), V(o, a[1], za), V(o, e[1], zb), V(n, e[1], zb)]; k.quad(t, q if s > 0 else [q[1], q[0], q[3], q[2]], None, .95)
            if a is not f[0]: r = [V(n, a[1], a[0] - .05), V(n, a[1], za), V(n, e[1], zb), V(n, e[1], e[0] - .05)]; k.quad(c, r if s < 0 else [r[1], r[0], r[3], r[2]])
    n = PI.unit(V(0, .15, .57)); L = lambda u, x, o=.012: V(x, 1.03 + .57 * u, .15 - .15 * u) + n * o
    k.poster([L(.10, -.285), L(.10, .285), L(.92, .285), L(.92, -.285)], uv(f'g{i}')); k.poster([(-.32, 1.715, .245), (.32, 1.715, .245), (.32, 1.95, .222), (-.32, 1.95, .222)], uv(f'm{i}'))
    T = lambda z: .95 + (.45 - z) * .267 + .004
    k.tube('steel', [V(-.17, T(.30), .30), V(-.17, T(.30) + .07, .31)], .008, 3); k.box(t, -.19, -.15, T(.30) + .065, T(.30) + .10, .29, .33, 'xXzZY')
    for j in range(6): x, z = .02 + j % 3 * .075, .36 - j // 3 * .085; k.quad((t, 'am', 'pale')[j % 3], [V(x, T(z), z), V(x + .045, T(z), z), V(x + .045, T(z - .045), z - .045), V(x, T(z - .045), z - .045)], None, .9)
    k.box('steel:slate', -.15, .15, .28, .66, .352, .372, 'xXZY'); [k.box('am', x - .02, x + .02, .52, .57, .373, .378, 'Z', 1.1) for x in (-.06, .06)]; k.box('black', -.09, .09, .33, .43, .373, .377, 'Z')
    k.solid(-h, h, 1.95, b, .46)
def plush(k, c, r=.12, ears=0, belly='pale'):
    k.ring(c, [(r * .75, 0), (r, r * .55), (r * .72, r * 1.05), (r * .86, r * 1.55), (r * .35, r * 2.15)], 5, -.314, 2 * pi - .314)
    for s in (-1, 1):
        x = s * r * .55; e = [(.30, 1.0), (.22, 1.9), (.55, .7)][ears % 3]; y = r * 1.95; P = [V(x - r * e[0], y, 0), V(x + r * e[0], y, 0), V(x + s * r * .1 + r * .08, y + r * e[1], 0), V(x + s * r * .1 - r * .08, y + r * e[1], 0)]; k.both(c, P)
        k.quad('black', [V(s * r * .3 - .012, r * 1.42, r * .80), V(s * r * .3 + .012, r * 1.42, r * .80), V(s * r * .3 + .012, r * 1.68, r * .74), V(s * r * .3 - .012, r * 1.68, r * .74)])
    k.quad(belly, [V(-r * .4, r * .15, r * .90), V(r * .4, r * .15, r * .90), V(r * .34, r * .85, r * .84), V(-r * .34, r * .85, r * .84)])
SOFT = ['pinkp', 'mint', 'sun', 'lila', 'sky', 'coral', 'pale', 'blu']
def claw(k, i, t, w=1.0):
    h = w / 2; r = np.random.default_rng(i + 40); k.box('pale', -h, h, .08, .82, -.46, .46, 'xXZ'); k.box('black', -h + .04, h - .04, 0, .08, -.4, .40, 'xXZ'); k.box(t, -h, h, .74, .78, .461, .468, 'Z', 1.2)
    k.box('body', -h, -h + .05, .82, 1.80, -.46, .46, 'z'); k.quad('dusk', [V(-h, .82, -.44), V(h, .82, -.44), V(h, 1.80, -.44), V(-h, 1.80, -.44)]); k.quad('slate', [V(-h, .822, .46), V(h, .822, .46), V(h, .822, -.46), V(-h, .822, -.46)])
    for sx in (-1, 1):
        for z0, z1 in ((.41, .46), (-.46, -.41)): x0, x1 = sorted((sx * h, sx * (h - .045))); k.box('steel', x0, x1, .82, 1.80, z0, z1, 'xXzZ')
        x = sx * (h - .055); k.box(t, x - .006, x + .006, .84, 1.78, .40, .412, 'xXZ', 1.3)
    k.box('body', -h, h, 1.80, 2.16, -.46, .46, 'xXYy'); k.box('body', -h, h, 1.80, 2.16, .455, .46, 'Z'); pz(k, 'claw', -h + .03, h - .03, 1.83, 2.13, .472); k.box('glow', -h + .1, h - .1, 1.788, 1.796, .30, .36, 'y', 1.3); k.lamp(0, 1.77, .2, .4, .1, 1.1)
    for j in range(10):
        c = SOFT[int(r.integers(8))]; x = -.34 + j % 4 * .225 + r.uniform(-.02, .02); z = -.26 + j // 4 * .24
        with k.at(x, .82 if j < 8 else .84, z, r.uniform(-.5, .5)): plush(k, c, r.uniform(.095, .125), int(r.integers(3)))
    k.box('steel', -h + .05, h - .05, 1.70, 1.73, -.06, -.02, 'yZ'); x = -.12 + .13 * i; k.tube('steel', [V(x, 1.72, -.04), V(x, 1.46, -.04)], .012, 3); k.box(t, x - .05, x + .05, 1.40, 1.47, -.09, .01, 'xXzZy')
    for a in (.5, 2.6, 4.7): k.tube('steel', [V(x, 1.41, -.04), V(x + .10 * math.cos(a), 1.33, -.04 + .10 * math.sin(a)), V(x + .05 * math.cos(a), 1.22, -.04 + .05 * math.sin(a))], .011, 3)
    k.box('slate', -.34, .06, .84, .88, .46, .60, 'xXyYZ'); k.tube('black', [V(-.24, .88, .53), V(-.24, .95, .53)], .01, 3); k.box('mg', -.26, -.22, .94, .98, .51, .55, 'xXzZY'); k.box('lime', -.10, -.04, .88, .892, .50, .56, 'xXZY', 1.2)
    k.box('black', .10, .42, .24, .58, .461, .466, 'Z'); k.box(t, .10, .42, .585, .60, .461, .468, 'Z', 1.2); k.box('steel', -.30, -.12, .36, .60, .461, .475, 'xXYZ'); k.box('am', -.23, -.19, .50, .54, .476, .48, 'Z', 1.2); k.solid(-h, h, 2.15, -.46, .58)
def racer(k, i, c, t):
    """seat, wheel and a cockpit screen; the driver looks at -z"""
    k.box('black', -.50, .50, 0, .10, -.95, 1.0, 'xXZY'); [k.box(t, a, b, .04, .065, -.95, 1.0, f, 1.2) for a, b, f in ((.50, .508, 'X'), (-.508, -.50, 'x'))]; k.box(t, -.5, .5, .04, .065, 1.0, 1.008, 'Z', 1.2)
    k.box(c, -.50, .50, .10, .86, -.95, -.42, 'xXZY'); k.box('body', -.56, .56, .86, 1.72, -.95, -.72, 'xXYy'); k.quad('black', [V(-.56, .86, -.72), V(.56, .86, -.72), V(.56, 1.72, -.72), V(-.56, 1.72, -.72)]); pz(k, 'race', -.52, .52, .94, 1.60, -.705)
    [k.box(t, x - .012, x + .012, .88, 1.70, -.715, -.70, 'xXZ', 1.2) for x in (-.55, .55)]; k.box('body', -.56, .56, 1.76, 2.06, -.92, -.60, 'xXzYy'); k.box('body', -.56, .56, 1.76, 2.06, -.61, -.60, 'Z'); pz(k, 'rhead', -.53, .53, 1.79, 2.03, -.588); [k.box('black', x - .02, x + .02, 1.70, 1.78, -.85, -.80, 'xXZ') for x in (-.4, .4)]
    k.box('black', -.24, .24, .78, .90, -.44, -.30, 'xXYyZ'); C = [V(.17 * math.cos(a), .98 + .16 * math.sin(a), -.20 - .05 * math.sin(a)) for a in np.linspace(0, 2 * pi, 11)]; k.tube('ink', C, .018, 4); k.tube('steel', [V(0, .86, -.34), V(0, .97, -.21)], .03, 4); k.quad('steel', [V(-.16, .955, -.195), V(.16, .955, -.195), V(.16, .995, -.205), V(-.16, .995, -.205)])
    k.quad(t, [V(-.03, .95, -.185), V(.03, .95, -.185), V(.03, 1.01, -.19), V(-.03, 1.01, -.19)], None, 1.); [k.box('steel', x - .04, x + .04, .13, .24, -.42, -.38, 'xXYZ') for x in (-.12, .06)]
    k.box('steel', -.18, .18, .10, .26, .16, .60, 'xXzZ'); k.rbox('leather:' + c, -.27, .27, .26, .42, .06, .66, .06); [k.rbox('leather:black', x, x + .10, .34, .52, .10, .64, .04) for x in (-.31, .21)]
    B = [(.60, .40, .27), (.68, .75, .29), (.76, 1.08, .24), (.79, 1.30, .14)]
    for (z, y, x), (z1, y1, x1) in zip(B, B[1:]):
        k.quad('leather:' + c, [V(-x, y, z), V(x, y, z), V(x1, y1, z1), V(-x1, y1, z1)]); k.quad('black', [V(x, y, z + .12), V(-x, y, z + .12), V(-x1, y1, z1 + .10), V(x1, y1, z1 + .10)]); k.quad('leather:black', [V(x, y, z), V(x, y, z + .12), V(x1, y1, z1 + .10), V(x1, y1, z1)]); k.quad('leather:black', [V(-x, y, z + .12), V(-x, y, z), V(-x1, y1, z1), V(-x1, y1, z1 + .10)]); k.quad('pale', [V(-.05, y + .01, z - .012), V(.05, y + .01, z - .012), V(.05, y1, z1 - .012), V(-.05, y1, z1 - .012)])
    k.quad('black', [V(-.14, 1.30, .79), V(.14, 1.30, .79), V(.14, 1.30, .89), V(-.14, 1.30, .89)]); k.solid(-.56, .56, 2., -.95, -.30); k.solid(-.32, .32, 1.2, .05, .95)
def dance(k):
    """two pads with lit tiles, rails and a big screen"""
    k.box('body', -1.06, 1.06, 0, .16, -.55, 1.18, 'xXZ'); k.quad('steel:slate', [V(-1.06, .16, 1.18), V(1.06, .16, 1.18), V(1.06, .16, -.55), V(-1.06, .16, -.55)]); [k.box(c, a, b, .06, .09, z0, z1, f, 1.3) for c, a, b, z0, z1, f in (('mg', -1.06, 0, 1.18, 1.188, 'Z'), ('cy', 0, 1.06, 1.18, 1.188, 'Z'), ('mg', -1.068, -1.06, -.55, 1.18, 'x'), ('cy', 1.06, 1.068, -.55, 1.18, 'X'))]
    for s in (-1, 1):
        for i in range(9):
            x, z = s * .52 + (i % 3 - 1) * .315, .36 + (i // 3 - 1) * .315; a, b, c, d = x - .145, x + .145, z - .145, z + .145; y = .172; P = [(a, y, d), (b, y, d), (b, y, c), (a, y, c)]; n = {1: 0, 3: 1, 5: 3, 7: 2}.get(i)
            if n is None: k.poster(P, uv('star' if i == 4 else 'dot'))
            else: q = P[n:] + P[:n]; k.poster(q, uv('up' if n in (0, 2) else 'rt'))
        x = s * .52; k.tube('steel', [V(x - .42, .16, 1.05), V(x - .42, 1.0, 1.05), V(x - .36, 1.08, 1.05), V(x + .36, 1.08, 1.05), V(x + .42, 1.0, 1.05), V(x + .42, .16, 1.05)], .028, 5); k.tube('mg' if s < 0 else 'cy', [V(x - .30, 1.08, 1.05), V(x + .30, 1.08, 1.05)], .034, 5, .9)
    k.box('body', -.98, .98, 0, 1.0, -1.12, -.62, 'xXZY'); k.box('body', -.80, .80, 1.0, 2.22, -1.12, -.80, 'xXY'); k.box('black', -.80, .80, 1.0, 2.22, -.81, -.80, 'Z'); pz(k, 'dance', -.72, .72, 1.12, 2.02, -.785); k.box('body', -.98, .98, 2.24, 2.62, -1.10, -.64, 'xXYy'); k.box('body', -.98, .98, 2.24, 2.62, -.65, -.64, 'Z'); pz(k, 'dhead', -.95, .95, 2.27, 2.59, -.628)
    for s in (-1, 1):
        k.box('black', *sorted((s * .82, s * 1.0)), 1.0, 2.2, -1.0, -.78, 'xXZ'); k.box('mg' if s < 0 else 'cy', *sorted((s * .89, s * .93)), 1.05, 2.15, -.78, -.772, 'Z', 1.3)
        with k.at(s * .55, .52, -.62, 0):
            for r0, r1, c, g in ((.27, .23, 'mg' if s < 0 else 'cy', 1.3), (.23, .05, 'black', 0), (.05, .001, 'pale', .5)):
                T = np.linspace(0, 2 * pi, 11); D = lambda r, t, z: V(r * math.cos(t), r * math.sin(t), z); [k.quad(c, [D(r1, a, .012 if r1 > .1 else -.02), D(r0, a, .012), D(r0, b, .012), D(r1, b, .012 if r1 > .1 else -.02)], None, g) for a, b in zip(T, T[1:])]
    k.box('slate', -.28, .28, .90, 1.02, -.62, -.50, 'xXyYZ'); [k.box(c, x, x + .06, 1.02, 1.03, -.59, -.53, 'xXZY', 1.2) for c, x in (('lime', -.18), ('am', -.03), ('coral', .12))]; k.solid(-1.06, 1.06, 2.6, -1.12, -.55); k.solid(-1.0, 1.0, 1.1, 1.0, 1.1)
def gachas(k, n=4, rows=3):
    for i in range(n):
        for j in range(rows):
            x, y = (i - (n - 1) / 2) * .44, .12 + j * .58; c = ('coral', 'pale', 'blu', 'am', 'mint', 'pinkp')[(i * 2 + j) % 6]; k.box(c, x - .20, x + .20, y, y + .27, -.20, .22, 'xXZ'); k.box('black', x - .19, x + .19, y + .27, y + .55, -.20, -.19, 'Z'); k.box(c, x - .20, x + .20, y + .53, y + .565, -.20, .22, 'xXyYZ'); [k.box(c, a, a + .015, y + .27, y + .53, .19, .21, 'xXZ') for a in (x - .20, x + .185)]
            pz(k, f'b{(i + j) % 4}', x - .10, x + .10, y + .31, y + .52, -.10); r = np.random.default_rng(i * 7 + j)
            for u in range(3):
                with k.at(x - .11 + u * .11, y + .27, .07 + .05 * (u % 2)): k.ring(('pinkp', 'mint', 'sun', 'sky', 'coral')[int(r.integers(5))], [(.03, 0), (.05, .045), (.012, .095)], 5, cap=False)
            with k.at(x, y + .14, .225): k.box('steel', -.055, .055, -.055, .055, 0, .015, 'xXyYZ'); k.box('black', -.045, .045, -.012, .012, .016, .03, 'xXyYZ')
            k.box('black', x + .08, x + .17, y + .03, y + .10, .221, .226, 'Z')
    k.box('black', -n * .22, n * .22, 0, .12, -.18, .16, 'xXZ'); k.solid(-n * .22, n * .22, .12 + rows * .58, -.2, .24)
def booth(k):
    """photo-sticker booth, 2.3 wide, 1.9 deep"""
    k.box('pinkp', -1.15, 1.15, .06, 2.45, -.95, -.90, 'z'); k.box('pale', -1.15, -1.08, 0, 2.45, -.95, .95, 'xXZ'); k.box('pale', 1.08, 1.15, 0, 2.45, -.95, .95, 'xXZ'); k.box('pale', .05, .11, 0, 2.05, -.95, .95, 'xXZ'); k.box('pale', -1.15, 1.15, 2.05, 2.5, -.95, .95, 'xXYy'); k.box('pale', -1.15, 1.15, 2.05, 2.5, .94, .95, 'Z'); pz(k, 'phead', -1.05, 1.05, 2.08, 2.46, .965)
    k.quad('pinkp', [V(-1.08, 0, -.88), V(.05, 0, -.88), V(.05, 2.05, -.88), V(-1.08, 2.05, -.88)]); pz(k, 'photo', .15, 1.05, .98, 1.72, .90); k.box('lila', .11, 1.08, 0, 2.05, .85, .885, 'Z'); k.box('black', .13, 1.07, .955, 1.745, .885, .895, 'Z'); k.box('slate', .2, 1.0, .74, .84, .88, 1.08, 'xXyYZ'); [k.box(c, x, x + .10, .84, .85, .95, 1.03, 'xXZY', 1.1) for c, x in (('mg', .34), ('cy', .55), ('lime', .76))]; k.box('black', .38, .82, .34, .56, .885, .89, 'Z'); k.box('cy', .38, .82, .57, .58, .885, .892, 'Z', 1.2)
    N = 9; X = np.linspace(-.72, .05, N); Z = [.86 + (.05 if i % 2 else -.02) for i in range(N)]                                          # curtain, half drawn
    for i in range(N - 1): k.both('linen:' + ('mg', 'pinkp')[i % 2], [V(X[i], .32, Z[i]), V(X[i + 1], .32, Z[i + 1]), V(X[i + 1], 2.0, Z[i + 1]), V(X[i], 2.0, Z[i])])
    k.tube('steel', [V(-1.08, 2.0, .87), V(.05, 2.0, .87)], .012, 3); [k.box('glow', a, b, .5, 1.9, -.872, -.864, 'Z', 1.2) for a, b in ((-1.0, -.96), (-.08, -.04))]; k.lamp(-.5, 1.9, .2, .3, .3, .6); [k.box('mg', a, b, .1, 2.45, .951, .958, 'Z', 1.2) for a, b in ((-1.13, -1.10), (1.10, 1.13))]
    k.box('mg', 1.151, 1.158, 1.96, 2.0, -.9, .9, 'XyY', 1.2); k.box('cy', 1.151, 1.158, .55, .59, -.9, .9, 'XyY', 1.2); k.poster([(1.165, .72, .78), (1.165, .72, -.78), (1.165, 1.80, -.78), (1.165, 1.80, .78)], uv('photo'))
    with k.at(-.55, 0, -.1): k.stool('leather:pinkp', .46)
    k.solid(-1.15, 1.15, 2.5, -.95, .95)
def counter(k, w=4.8):
    h = w / 2; r = np.random.default_rng(12); k.box('body', -h, h, .06, .30, -.30, .30, 'xXZ'); k.box('body', -h, h, .92, .98, -.34, .36, 'xXyZ'); k.quad('steel:slate', [V(-h, .985, .36), V(h, .985, .36), V(h, .985, -.34), V(-h, .985, -.34)]); k.quad('dusk', [V(-h, .30, -.20), V(h, .30, -.20), V(h, .92, -.20), V(-h, .92, -.20)]); k.quad('body', [V(h, .06, -.30), V(-h, .06, -.30), V(-h, .98, -.30), V(h, .98, -.30)]); k.quad('slate', [V(-h, .302, .30), V(h, .302, .30), V(h, .302, -.2), V(-h, .302, -.2)])
    k.box('mg', -h, h, .945, .965, .361, .368, 'Z', 1.35); k.box('cy', -h, h, .03, .055, .28, .30, 'Z', 1.3); k.box('glow', -h + .05, h - .05, .905, .915, .22, .26, 'y', 1.3); k.lamp(0, .90, .22, h * .9, .03, .6)
    for x in np.linspace(-h, h, 5): k.box('steel', x - .02, x + .02, .30, .92, .26, .30, 'xXzZ')
    for c in range(4):
        x0 = -h + c * w / 4
        for j in range(4):
            x = x0 + .20 + j * .265
            if c % 2: k.box(SOFT[(j + c) % 8], x - .10, x + .10, .305, .60, -.08, .12, 'xXY'); pz(k, f'b{(j + c) % 4}', x - .10, x + .10, .305, .60, .121)
            else:
                with k.at(x, .305, .05): plush(k, SOFT[(j * 3 + c) % 8], .10, j)
    with k.at(-1.0, .985, -.02, .15): k.box('black', -.16, .16, 0, .02, -.10, .12, 'xXZY'); k.box('black', -.02, .02, .02, .14, -.02, .02, 'xXZz'); k.box('body', -.21, .21, .12, .40, -.03, 0, 'xXyYzZ'); k.quad('cy', [V(.19, .14, -.034), V(-.19, .14, -.034), V(-.19, .38, -.034), V(.19, .38, -.034)], None, .7); pz(k, 'price', -.19, .19, .16, .30, .006)
    with k.at(1.25, .985, .02): k.ring('steel:sky', [(.13, 0), (.15, .10), (.15, .26), (.10, .30)], 9); [k.box(SOFT[j % 8], -.12 + j % 4 * .06, -.07 + j % 4 * .06, .30 + .001 * j, .335, -.06 + j // 4 * .07, -.01 + j // 4 * .07, 'xXZY') for j in range(8)]
    with k.at(.15, .985, .10): k.box('am', -.12, .12, 0, .10, -.08, .08, 'xXzZY'); k.box('black', -.10, .10, .101, .105, -.06, .06, 'Y'); k.cyl('coral', .035, .10, .115, 6)
    with k.at(1.85, .985, .05): k.cyl('pale', .035, 0, .10, 6); k.tube('mg', [V(.01, .09, 0), V(.03, .17, .01)], .005, 3)
    k.solid(-h, h, 1.05, -.34, .36)
def prizes(k, w=4.8):
    """wall of prizes behind the counter; back at z = 0"""
    h = w / 2; k.box('dusk', -h, h, .1, 2.62, 0, .03, 'xXYZ'); g = w / 4
    for i in range(5): x = -h + i * g; k.box('body', x - .025, x + .025, 0, 2.62, .03, .36, 'xXZ')
    for j, y in enumerate((.42, .96, 1.50, 2.04)):
        k.box('body', -h, h, y - .035, y, .03, .36, 'yYZ'); k.box(('mg', 'vi', 'cy', 'vi')[j], -h, h, y - .028, y - .010, .361, .368, 'Z', 1.25); k.lamp(0, y + .50, .30, h * .95, .02, .62)
        for i in range(4):
            x0 = -h + i * g; m = (i + j * 2 + (j == 2)) % 4
            if m == 0:
                for q in range(3):
                    with k.at(x0 + .24 + q * .36, y, .19, .15 * (q - 1)): plush(k, SOFT[(q * 2 + i + j) % 8], .125 + .012 * (q % 2), q + j)
            elif m == 1:
                for q in range(4): x = x0 + .10 + q * .26; k.box(SOFT[(q + j) % 8], x, x + .22, y, y + .34, .08, .28, 'xXY'); pz(k, f'b{(q + i) % 4}', x, x + .22, y, y + .34, .282)
            elif m == 2:
                with k.at(x0 + g / 2, y, .18): plush(k, SOFT[(i + j * 3) % 8], .185, i + j)
                for s in (-1, 1):
                    with k.at(x0 + g / 2 + s * .40, y, .2): plush(k, SOFT[(i + j + 3 + s) % 8], .10, j)
            else:
                for q in range(3): x = x0 + .12 + q * .34; [k.box(SOFT[(q + u + i) % 8], x + .02 * u, x + .27 - .02 * u, y + .11 * u, y + .11 * u + .105, .09, .29, 'xXYZ') for u in range(3)]
            k.box('sun', x0 + g / 2 - .07, x0 + g / 2 + .07, y - .05, y + .005, .371, .374, 'Z', .8)
    k.solid(-h, h, 2.6, 0, .4)
def change(k):
    k.box('steel:slate', -.42, .42, .05, 1.85, -.30, .28, 'xXYZ'); k.box('black', -.39, .39, 0, .05, -.28, .24, 'xXZ'); pz(k, 'change', -.37, .37, .85, 1.77, .292); k.box('black', -.26, .26, .30, .52, .281, .286, 'Z'); k.box('steel', -.28, .28, .26, .30, .28, .36, 'xXyYZ'); [k.box('lime', a, b, .1, 1.82, .281, .29, 'Z', 1.25) for a, b in ((-.41, -.395), (.395, .41))]; k.solid(-.42, .42, 1.85, -.3, .36)
def wash(k, S, base=.55):
    """neon spill: every face leans towards the colour of the tubes near it (its brightness stays with the baked lamps)"""
    S = [(V(*p), PI.hexc(PI.PAL[c]), w) for p, c, w in S]
    for i, (P, N, tint, u, g) in enumerate(k.f):
        if g: continue
        c = sum(P) / 4; n = N[0]; a = V(1, 1, 1) * base
        for p, col, w in S: d = p - c; l2 = float(d @ d); a = a + col * (w / (l2 + .8) * max(.18, float(d @ n) / math.sqrt(l2 + 1e-6)))
        k.f[i] = (P, N, tint * (a / a.max()), u, g)
def build(k):
    k.amb = .60; shell(k, V, 'plaster:dusk', back='plaster:deep', ceil='night', side='plaster:dusk')
    # ---- ceiling: beams, ducts, cable tray, honeycomb of light
    for z in (-1.9, -4.3, -6.7, -9.1): k.box('body', -5.85, 5.85, 3.98, 4.24, z - .09, z + .09, 'yzZ'); k.box('vi', -5.8, 5.8, 3.972, 3.978, z - .02, z + .02, 'y', 1.15)
    for x, r in ((-4.55, .22), (4.6, .17)):
        k.tube('steel:ducto', [V(x, 3.72, -.5), V(x, 3.72, -10.84)], r, 8)
        for z in (-1.4, -3.8, -6.2, -8.6): k.tube('steel', [V(x, 3.72, z), V(x, 3.72, z - .07)], r + .02, 8); [k.tube('black', [V(x + s * r, 3.74, z - .3), V(x + s * r, 4.24, z - .3)], .008, 3) for s in (-1, 1)]
    k.box('black', 3.70, 4.02, 3.84, 3.90, -10.8, -.5, 'yxX'); [k.tube(c, [V(3.76 + i * .08, 3.92 + .02 * (i % 2), -.5), V(3.76 + i * .08, 3.92, -10.8)], .02, 3) for i, c in enumerate(('mg', 'slate', 'blu'))]
    R = 1.42; y = 3.62
    for j, (cx, cz, c) in enumerate(((0, -3.15, 'cy'), (0, -5.95, 'mg'), (-2.42, -4.55, 'vi'), (2.42, -4.55, 'vi'))):
        H = [(cx + R * math.cos(a), cz + R * math.sin(a)) for a in np.arange(6) * pi / 3]
        for a, b in zip(H, H[1:] + H[:1]): led(k, a, b, y + (.0 if j < 2 else .12), c)
        for a in H[::2]: k.tube('black', [V(a[0], y + .05, a[1]), V(a[0], 4.24, a[1])], .006, 3)
        k.lamp(cx, y - .05, cz, 1.2, 1.2, 4.2)
    for x, z in ((-3, -3), (3, -3), (-3, -8), (3, -8), (0, -5.5)): k.lamp(x, 3.0, z, 1., 1., 5., 0)                                    # what the tubes throw on ceiling and walls
    for x in (-3.3, 3.3): k.lamp(x, 3.6, -8.3, .9, .3, 2.6); k.lamp(x * 1.1, 3.6, -1.7, .9, .3, 2.2)
    for x in (-2.0, 0, 2.0):                                                                                                               # spots over the counter
        k.tube('black', [V(x, 4.24, -8.0), V(x, 3.55, -8.0)], .012, 3)
        with k.at(x, 3.35, -8.0): k.ring('black', [(.09, 0), (.09, .20)], 8); k.ring('glow', [(.075, .004), (.004, .01)], 8, cap=False, inside=True, glow=1.5)
        k.lamp(x, 3.3, -8.2, .1, .1, 1.5)
    # ---- walls: mural band on both sides, neon lines
    for s in (-1, 1):
        x = s * 5.80
        z0, z1 = (-4.0, -9.4) if s < 0 else (-.62, -6.02); a, b = (z0, z1) if s < 0 else (z1, z0); k.poster([(x, 2.27, a), (x, 2.27, b), (x, 3.42, b), (x, 3.42, a)], uv('mural'))
        k.box('steel:slate', *sorted((s * 5.83, s * 5.74)), 2.2, 3.54, *((-3.98, -3.92) if s < 0 else (-6.10, -6.04)), 'xXzZ')
        with k.at(s * 5.83, 0, -5.55, -s * pi / 2):
            for yy, c in ((2.20, 'mg'), (3.50, 'cy')): k.box(c, -5.2, 5.2, yy, yy + .035, 0, .05, 'ZyY', 1.3)
            k.box('body', -5.2, 5.2, 0.12, .16, 0, .03, 'ZY')
            for i in range(14):                                                                                                            # equaliser of tubes beside the mural
                u = i * .182; h = .12 + .92 * abs(math.sin(i * .9) * math.cos(i * .37 + 1)); X = -5.0 + u if s > 0 else -4.85 + u; k.box(('mg', 'vi', 'cy')[min(2, int(h * 3))], X, X + .10, 2.32, 2.32 + h, 0, .04, 'ZxX', 1.1)
    for s in (-1, 1): k.lamp(s * 5.4, 2.2, -6.5, .05, 3.2, 1.1)
    # ---- left: dance machine in the window, then the uprights
    with k.at(-4.66, 0, -2.25, pi / 2): dance(k)
    B = [('body', 'cy'), ('blu', 'am'), ('coral', 'cy'), ('body', 'mg'), ('vi', 'lime'), ('mint', 'mg'), ('body', 'am'), ('pinkp', 'cy')]
    for i in range(7):
        with k.at(-5.38, 0, -3.95 - i * .82, pi / 2): cabinet(k, i, *B[i])
    for x, z in ((-4.45, -4.85), (-4.50, -6.45), (-4.38, -8.05)):
        with k.at(x, 0, z): k.stool('leather:' + ('mg' if z < -6 else 'cy'), .52)
    # ---- right: claws, racers, photo booth
    for i in range(3):
        with k.at(5.36, 0, -1.15 - i * 1.08, -pi / 2): claw(k, i, ('cy', 'mg', 'lime')[i])
    for i in range(2):
        with k.at(4.86, 0, -4.95 - i * 1.30, -pi / 2): racer(k, i, ('coral', 'blu')[i], ('am', 'cy')[i])
    with k.at(4.86, 0, -8.75, -pi / 2): booth(k)
    # ---- back: prizes, sign, change machine, capsule toys
    with k.at(0, 0, -8.75): counter(k)
    with k.at(0, 0, -10.82): prizes(k); k.box('body', -2.6, 2.6, 2.72, 4.02, 0, .10, 'xXyYZ'); pz(k, 'sign', -2.45, 2.45, 2.76, 3.98, .115); [k.box('vi', a, b, 2.72, 4.02, .101, .125, 'xXZ', 1.3) for a, b in ((-2.6, -2.565), (2.565, 2.6))]
    with k.at(-3.75, 0, -10.58): gachas(k, 4, 3); pz(k, 'gacha', -.80, -.05, 2.02, 2.77, -.20); pz(k, 'rules', .05, .80, 2.02, 2.77, -.20)
    with k.at(-5.1, 0, -10.5): change(k); pz(k, 'poster0', -.45, .45, 2.05, 3.42, -.30)
    pz(k, 'poster1', 3.05, 3.95, 1.95, 3.32, -10.81)
    with k.at(3.35, 0, -10.45): k.ring('body', [(.19, 0), (.22, .62), (.20, .66)], 8); k.ring('mg', [(.222, .50), (.222, .53)], 8, cap=False, glow=1.1); k.solid(-.22, .22, .7, -.22, .22)
    # ---- dark tiles that catch the colours, carpet
    k.lift = .10; nx, nz = 13, 12; g = np.random.default_rng(3)
    for i in range(nx):
        for j in range(nz): a, b, c, d = -5.84 + i * 11.68 / nx, -5.84 + (i + 1) * 11.68 / nx, -10.84 + j * 10.56 / nz, -10.84 + (j + 1) * 10.56 / nz; k.quad('plaster:' + ('loza', 'loza2', 'loza3')[int(g.integers(3))], [V(a, .024, d), V(b, .024, d), V(b, .024, c), V(a, .024, c)])
    k.lift = 0.; [k.box('dusk', -5.84 + i * 11.68 / nx - .012, -5.84 + i * 11.68 / nx + .012, 0, .035, -10.8, -.3, 'Y') for i in range(1, nx)]; [k.box('dusk', -5.8, 5.8, 0, .035, -10.84 + j * .88 - .012, -10.84 + j * .88 + .012, 'Y') for j in range(1, nz)]
    for i in range(2):
        for j in range(3): py(k, 'carpet', -2.1 + i * 2.1, i * 2.1, -7.55 + j * 1.6, -5.95 + j * 1.6, .047)
    for a, b, c in (((-2.14, -7.6), (-2.14, -2.70), 'mg'), ((2.14, -7.6), (2.14, -2.70), 'cy'), ((-2.14, -7.6), (2.14, -7.6), 'vi')):
        x0, x1 = sorted((a[0], b[0])); z0, z1 = sorted((a[1], b[1])); k.box(c, x0 - .02, x1 + .02, 0, .058, z0 - .02, z1 + .02, 'Y', 1.1)
    wash(k, [((0, 3.4, -3.1), 'cy', 5), ((0, 3.4, -6), 'mg', 5), ((-2.4, 3.5, -4.5), 'vi', 4), ((2.4, 3.5, -4.5), 'vi', 4), ((-5.6, 2.3, -5), 'mg', 1.6), ((-5.6, 2.3, -8), 'vi', 1.6), ((-5.6, 3.5, -6.5), 'cy', 1.4), ((5.6, 2.3, -5.6), 'cy', 1.6), ((5.6, 2.3, -9), 'mg', 1.4), ((0, 3.4, -10.4), 'mg', 1.6), ((-4, .1, -2.2), 'mg', .8), ((0, 1, -8.2), 'mg', .5)], .75)
# ------------------------------------------------------------------ picture
JP = "font-family='Noto Sans CJK JP' font-weight='900'"; LA = "font-family='Montserrat' font-weight='900'"
def art():
    r = np.random.default_rng(5); O = {}; T = lambda s, x, y, z, c, f=LA, a='middle', e='': f"<text x='{x}' y='{y}' font-size='{z}' fill='{c}' {f} text-anchor='{a}' {e}>{s}</text>"; B = lambda x, y, w, h, c, e='': f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{c}' {e}/>"
    N = lambda s, x, y, z, c, f=LA, a='middle': T(s, x, y, z, c, f, a, "filter='url(#g)'") + T(s, x, y, z, '#fff', f, a, f"stroke='{c}' stroke-width='{z * .035:.1f}'")
    G = lambda a, b, w, h, i: f"<linearGradient id='{i}' x2='0' y2='1'><stop stop-color='{a}'/><stop offset='1' stop-color='{b}'/></linearGradient>" + B(0, 0, w, h, f'url(#{i})')
    stars = lambda w, h, n: ''.join(B(int(r.integers(w)), int(r.integers(h)), q := int(r.integers(1, 3)), q, '#cfe4ff') for _ in range(n))
    hud = lambda a, b: T(a, 6, 13, 10, '#ffe066', a='start') + T(b, 186, 13, 10, '#7df0ff', a='end')
    jelly = lambda x, y, q, c, d='#fff': f"<g transform='translate({x} {y}) scale({q})'><path d='M-16 0L-10-13 0-18 10-13 16 0 8 4 0 0-8 4z' fill='{c}'/><path d='M-10-13L0 0 10-13M0-18V0' stroke='{d}' stroke-width='1.2' fill='none' opacity='.7'/><path d='M-10 5l-4 9 5 8-3 9M0 3l3 10-5 9 3 11M10 5l4 9-5 8 3 9' stroke='{c}' stroke-width='2.4' fill='none'/></g>"          # glass medusa
    comet = lambda x, y, q, c: f"<g transform='translate({x} {y}) scale({q})'><path d='M0-6L44-26 10 0 40-8 6 7z' fill='{c}' opacity='.55'/><path d='M-9 0l5-8 9 1 4 7-5 8-9-1z' fill='{c}'/><path d='M-4-3l4-2 3 4-4 3z' fill='#fff'/></g>"
    drone = lambda x, y, q, c: f"<g transform='translate({x} {y}) scale({q})'><path d='M0-9L10 0 0 9-10 0z' fill='{c}'/><path d='M10 0h10M-10 0h-10' stroke='{c}' stroke-width='3'/><ellipse cx='23' rx='4' ry='11' fill='none' stroke='#fff' stroke-width='2'/><ellipse cx='-23' rx='4' ry='11' fill='none' stroke='#fff' stroke-width='2'/><circle r='3' fill='#fff'/></g>"
    O['g0'] = G('#0a0a3a', '#3a0c5a', 192, 148, 'a0') + stars(192, 148, 50) + "<path d='M0 148V128l30-14 26 12 40-18 34 16 30-10 32 14v20z' fill='#1a1050'/><path d='M44 84Q100 96 150 60' stroke='#7df0ff' stroke-width='2' stroke-dasharray='7 5' fill='none'/><path d='M12 86l32-9 10 7-10 7-22 4z' fill='#7df0ff'/><path d='M22 82l-10-12 20 9z' fill='#ff5a4d'/><path d='M12 84l-12 3 12 3z' fill='#ffe066'/>" + comet(140, 40, 1.1, '#ffb13c') + comet(164, 92, .8, '#ff4fa3') + comet(100, 48, .55, '#a6f24a') + jelly(112, 98, .8, '#c79bff') + hud('01 480 km', 'COLA 3')
    m = B(0, 0, 192, 148, '#071a1c')                                                                                                          # lanterns inside a tower seen from above
    for i, q in enumerate((60, 48, 36, 24)): m += f"<circle cx='96' cy='82' r='{q}' fill='none' stroke='{('#25e0b0', '#35dcff')[i % 2]}' stroke-width='3' stroke-dasharray='{q * 2.2:.0f} {q * .45:.0f}' transform='rotate({i * 67 + 20} 96 82)'/>" + f"<path d='M96 {82 - q}v12' stroke='#25e0b0' stroke-width='3' transform='rotate({i * 100 + 50} 96 82)'/>"
    O['g1'] = m + "<circle cx='96' cy='82' r='11' fill='#ffe38a'/><path d='M96 82L150 40 162 62z' fill='#ffe38a' opacity='.25'/><path d='M146 104l6-10 6 10-6 10z' fill='#ff4fa3'/><path d='M62 62l5-8 5 8-5 8z' fill='#ffb13c'/>" + hud('TORRE 7', 'FAROL 82%')
    f = lambda x, s, c: f"<g transform='translate({x} 128) scale({s} 1)' stroke='{c}' stroke-width='9' stroke-linecap='round' stroke-linejoin='round' fill='none'><path d='M-14 0l8-26 12 -2 14 26M0 -30l2-26M2 -52l18 8 16-10M2 -52l-14 12 8 10'/><circle cx='4' cy='-68' r='6' fill='{c}'/></g>"
    O['g2'] = G('#3a1160', '#ff7a4a', 192, 148, 'a2') + "<circle cx='96' cy='70' r='34' fill='#ffd06a'/>" + ''.join(B(i * 24, 70 + (i * 37) % 26, 20, 60, '#2a0f45') for i in range(8)) + B(0, 126, 192, 22, '#170a2c') + f(58, 1, '#15e0ff') + f(136, -1, '#fff04a') + B(8, 8, 78, 9, '#400') + B(8, 8, 60, 9, '#4dff88') + B(106, 8, 78, 9, '#400') + B(140, 8, 44, 9, '#ffb13c') + T('64', 96, 19, 14, '#fff')
    m = G('#160b33', '#2a0f55', 192, 148, 'a3'); C5 = ('#ff4fa3', '#35dcff', '#ffb13c', '#7dff7a', '#9a7bff')                                    # flower of hexagons
    for a in range(-3, 4):
        for b in range(-3, 4):
            if abs(a + b) < 4: x, y = 104 + 17 * a + 8.5 * b, 76 + 14.7 * b; q = C5[(a * 2 + b * b + 9) % 5]; m += f"<path d='M{x} {y-8.6}l7.4 4.3v8.6L{x} {y+8.6}l-7.4-4.3v-8.6z' fill='{q}' opacity='{.35 if (a * b) % 3 == 1 else 1}'/><path d='M{x} {y-4}l3.5 6h-7z' fill='#fff' opacity='.5'/>"
    O['g3'] = m + T('BROTE', 24, 74, 11, '#ffe066') + T('開花', 24, 94, 14, '#ff8ac8', JP) + T('12', 176, 24, 16, '#7df0ff')
    O['g4'] = G('#241a6a', '#ff9a8a', 192, 148, 'a4') + "<circle cx='150' cy='36' r='20' fill='#fff0c8'/>" + ''.join(f"<path d='M{x} {y}h{w}l-{w*.25:.0f} 16-{w*.2:.0f} 12-{w*.3:.0f}-10z' fill='#3a2a7a'/><path d='M{x} {y}q{w/2} -12 {w} 0z' fill='#8fe6cf'/>" for x, y, w in ((6, 112, 60), (124, 120, 60), (120, 76, 50), (16, 52, 44))) + ''.join(f"<path d='M{x} {y}l4-10 4 10-4 5z' fill='#ffe066'/>" for x, y in ((34, 40), (140, 62), (150, 104), (28, 96))) + "<path d='M84 74q-8-26 12-28 20 2 12 28z' fill='#ff6a55'/><path d='M96 46v28M88 50q-4 12 0 24M104 50q4 12 0 24' stroke='#fff' stroke-width='1.5' fill='none'/><path d='M89 75l3 12h8l3-12' stroke='#fff' fill='none'/><path d='M89 87h14v9H89z' fill='#5a2a1a'/>" + hud('ALTURA 280 m', 'VIENTO 4')
    m = B(0, 0, 192, 148, '#12062a')                                                                                                          # music on orbits
    for i, c in enumerate(('#ff3fa6', '#35dcff', '#a6f24a', '#ffb13c')): q = 20 + i * 14; m += f"<circle cx='96' cy='76' r='{q}' fill='none' stroke='{c}' stroke-width='2' opacity='.45'/><circle cx='96' cy='76' r='{q}' fill='none' stroke='{c}' stroke-width='7' stroke-dasharray='{q*.9:.0f} {q*5.4:.0f}' transform='rotate({i*83+30} 96 76)'/>"
    O['g5'] = m + "<path d='M96 76L150 34' stroke='#fff' stroke-width='3'/><circle cx='96' cy='76' r='9' fill='#fff'/>" + hud('ÓRBITA 5', 'x 26')
    cat = lambda x, y, s, c, d: f"<g transform='translate({x} {y}) scale({s})'><path d='M-40 40V-10L-34-44-12-24H12L34-44 40-10V40z' fill='{c}'/><path d='M-28-4h20v14h-20zM8-4h20v14h-20z' fill='#0a0620'/><path d='M-22-1h8v8h-8zM14-1h8v8h-8z' fill='{d}'/><path d='M-6 18h12l-6 7z' fill='#0a0620'/><path d='M-40 14h-16M-40 22h-14M40 14h16M40 22h14' stroke='{d}' stroke-width='3'/></g>"
    O['g6'] = G('#240a4a', '#0b1a4a', 192, 148, 'a6') + ''.join(B(i * 16, 90 + (i * 29) % 30, 13, 60, '#101a40') + ''.join(B(i * 16 + 3, 96 + (i * 29) % 30 + q * 9, 3, 4, '#ffcf6a') for q in range(5)) for i in range(12)) + cat(96, 74, 1.05, '#ff9a3c', '#35dcff') + hud('ENERGIA 78', 'JEFE')
    for i, (a, j, c, d) in enumerate((('COLA 9', '彗星航路', '#35dcff', '#0a1a5a'), ('FAROLERO', '灯台守', '#25e0b0', '#06322e'), ('PUÑO SOLAR', '太陽拳', '#ffb13c', '#6a1420'), ('HEXAFLOR', '六角花', '#ff5fb4', '#3a0c55'), ('GLOBO SUR', '風船旅', '#7dff7a', '#143a7a'), ('ORBITAL', '音の輪', '#ff3fa6', '#1c0a55'), ('GATO TITAN', '巨大猫', '#ff9a3c', '#2a0a55'))): O[f'm{i}'] = G(d, '#0a0716', 192, 48, f'q{i}') + f"<path d='M0 48L40 0h16L16 48zM176 48l40-48h12L188 48z' fill='{c}' opacity='.5'/>" + N(a, 96, 27, 21 if len(a) < 10 else 19, c) + T(j, 96, 43, 11, '#fff', JP)
    skyline = lambda w, h, n, c: ''.join(B(i * w / n, h - q, w / n - 3, q, c) for i, q in enumerate(r.integers(int(h * .18), int(h * .5), n)))
    road = lambda w, h: G('#2a0a5a', '#ff5a8a', w, h * .56, 'rd') + f"<circle cx='{w/2}' cy='{h*.42}' r='{h*.24}' fill='#ffd06a'/>" + ''.join(B(w * .3, h * (.38 + .05 * i), w * .4, 2 + i, '#c8407f') for i in range(4)) + skyline(w, h * .56, 14, '#1b0b3c') + B(0, h * .56, w, h * .5, '#150a30') + ''.join(f"<path d='M{w/2} {h*.56}L{x} {h}' stroke='#ff3fa6' stroke-width='1.5'/>" for x in range(-300, 600, 60)) + f"<path d='M{w*.46} {h*.56}h{w*.08}L{w*.95} {h}H{w*.05}z' fill='#1d1830'/><path d='M{w*.498} {h*.6}h{w*.006}l{w*.01} {h*.1}h-{w*.02}z M{w*.48} {h*.76}h{w*.04}l{w*.01} {h*.2}h-{w*.06}z' fill='#fff'/>"
    car = lambda x, y, s, c: f"<g transform='translate({x} {y}) scale({s})'><path d='M-30 0l4-14 10-12h32l10 12 4 14v8h-60z' fill='{c}'/><path d='M-18-14l6-9h24l6 9z' fill='#0c1430'/><path d='M-26-6h12v5h-12zM14-6h12v5h-12z' fill='#ff3040'/><path d='M-28 8h12v6h-12zM16 8h12v6h-12z' fill='#050510'/></g>"
    O['race'] = road(256, 144) + car(90, 122, 1.15, '#35dcff') + car(158, 98, .55, '#ffb13c') + T('2º', 20, 30, 26, '#fff', a='start') + T('187 km/h', 246, 28, 15, '#7df0ff', a='end') + T('VUELTA 2/3', 20, 46, 11, '#ffe066', a='start')
    O['rhead'] = G('#0a1a5a', '#0a0716', 256, 56, 'rh') + N('CURVA SUR', 128, 32, 30, '#ffb13c') + T('夜道レース', 128, 49, 13, '#fff', JP)
    O['claw'] = G('#ff5fb4', '#7a3cff', 256, 72, 'cl') + ''.join(f"<circle cx='{x}' cy='{y}' r='{q}' fill='#fff' opacity='.25'/>" for x, y, q in ((20, 20, 16), (236, 50, 20), (46, 60, 9), (210, 14, 8))) + T('¡ATRÁPAME!', 128, 38, 31, '#fff', e="stroke='#4a1080' stroke-width='1.5'") + T('クレーンゲーム  1 ficha', 128, 60, 15, '#fff4b0', JP)
    O['dance'] = G('#1a0650', '#ff2f92', 256, 160, 'dn') + ''.join(f"<circle cx='128' cy='150' r='{q}' fill='none' stroke='#35dcff' stroke-width='2' opacity='{.7-q/260}'/>" for q in range(20, 170, 18)) + "<g transform='translate(128 92)' stroke='#0a0420' stroke-width='11' stroke-linecap='round' stroke-linejoin='round' fill='none'><path d='M-20 54L-6 20 0-10M22 52L16 26-2 18M0-10L-30-24-38-48M0-10L26 0 44-20'/><circle cx='4' cy='-34' r='10' fill='#0a0420'/></g>" + ''.join(f"<path transform='translate({x} 28)' d='{d}' fill='{c}'/>" for x, d, c in ((26, 'M0-13C14 2 8 12 0 12S-14 2 0-13z', '#ffe066'), (60, 'M0-12l11 6v12L0 12-11 6V-6z', '#35dcff'), (196, 'M0-13l13 13L0 13-13 0z', '#ff8ad0'), (230, 'M5-12A12 12 0 1 0 5 12 17 17 0 0 1 5-12z', '#a6f24a'))) + T('COMBO 88', 128, 30, 17, '#fff')
    O['dhead'] = G('#12062a', '#3a0c66', 256, 60, 'dh') + N('PULSO', 84, 42, 38, '#ff3fa6') + N('踊れ!', 194, 42, 32, '#35dcff', JP)
    face = lambda x, y, c, h: f"<g transform='translate({x} {y})'><path d='M-24 36c0-20 48-20 48 0z' fill='{c}'/><circle r='17' cy='4' fill='#ffd9c2'/><path d='M-19 6c-3-30 41-30 38 0-6-12-28-14-38 0z' fill='{h}'/><path d='M-9 6a4 4 0 0 1 6 0M3 6a4 4 0 0 1 6 0M-4 13a5 5 0 0 0 8 0' stroke='#402030' stroke-width='2' fill='none'/></g>"
    O['photo'] = G('#ffc4e2', '#b9a2ff', 256, 160, 'ph') + ''.join(B(x, y, 72, 58, '#fff', "rx='5'") + B(x + 4, y + 4, 64, 50, c) + f"<svg x='{x+4}' y='{y+4}' width='64' height='50'>{face(20, 22, a, b)}{face(46, 24, d, e)}</svg>" for x, y, c, a, b, d, e in ((12, 14, '#8fe6cf', '#ff5fb4', '#3a2450', '#4d74d8', '#c05a2a'), (92, 14, '#ffd873', '#35b0d0', '#201a30', '#ff6a55', '#7a4aa8'), (172, 14, '#ff9ccb', '#6a5bd0', '#a8432a', '#2aa070', '#2a2030'), (12, 84, '#a9c8ff', '#ffb13c', '#5a3a90', '#ff5fb4', '#20283a'))) + T('¡Sonríe!', 172, 114, 30, '#ff2f8f', e="stroke='#fff' stroke-width='1.2'") + T('プリント写真', 172, 138, 17, '#5a2a9a', JP)
    O['phead'] = G('#ff8ac8', '#ff4fa3', 256, 60, 'pq') + T('FOTO KIRA', 128, 34, 31, '#fff') + T('キラキラ写真館 ★ 6 fichas', 128, 52, 13, '#fff4b0', JP)
    O['sign'] = B(0, 0, 640, 176, '#0b0818') + ''.join(f"<path d='M{x} 176V{y}' stroke='#1c1638' stroke-width='2'/>" for x, y in ((i * 20, 0) for i in range(33))) + "<g filter='url(#g)' stroke='#8b5bff' fill='none' stroke-width='6'><ellipse cx='76' cy='88' rx='62' ry='18' transform='rotate(-22 76 88)'/><circle cx='76' cy='88' r='36'/></g><circle cx='76' cy='88' r='36' fill='#2b1466' stroke='#c9b4ff' stroke-width='4'/><path d='M20 108a62 18 -22 0 0 114 -40' stroke='#ff9ad2' stroke-width='6' fill='none'/>" + N('NEBULA', 384, 88, 92, '#ff3fa6') + N('ゲームセンター', 322, 142, 38, '#35dcff', JP) + N('ARCADE', 548, 141, 34, '#ffb13c')
    m = G('#1a0d44', '#4a1470', 768, 168, 'mu') + "<circle cx='384' cy='112' r='84' fill='#ff5a9a'/>" + ''.join(B(290, 92 + i * 15, 190, 4 + i, '#3a1160') for i in range(5)) + skyline(768, 168, 34, '#241050') + skyline(768, 168, 26, '#0e0828')
    for _ in range(90): x, y = int(r.integers(768)), int(r.integers(120, 166)); m += B(x, y, 3, 4, ('#ffcf6a', '#35dcff', '#ff5fb4')[int(r.integers(3))])
    m += ''.join(f"<path d='M{x} {y}h{w}' stroke='{c}' stroke-width='3' opacity='.9'/>" for x, y, w, c in ((30, 40, 90, '#35dcff'), (80, 52, 130, '#ff3fa6'), (560, 34, 120, '#ff3fa6'), (610, 48, 110, '#35dcff'), (250, 26, 60, '#ffb13c'))) + jelly(178, 92, 1.7, '#35dcff') + drone(622, 98, 1.4, '#a6f24a') + comet(690, 92, 1.2, '#ff5fb4') + comet(60, 96, 1., '#ffb13c') + jelly(498, 104, .9, '#ff8ac8') + N('INSERTA', 235, 62, 26, '#35dcff') + N('FICHA', 540, 62, 26, '#ff3fa6'); O['mural'] = m
    c = B(0, 0, 256, 256, '#100c26')
    for i in range(46):
        x, y, a, q = *r.integers(0, 256, 2), int(r.integers(360)), r.uniform(6, 15); col = ('#1f9ab8', '#b52a7a', '#5b3cc0', '#a87428', '#5a9a30')[i % 5]
        for ox in (-256, 0, 256):
            for oy in (-256, 0, 256):
                if -20 < x + ox < 276 and -20 < y + oy < 276: c += f"<g transform='translate({x+ox} {y+oy}) rotate({a})' fill='none' stroke='{col}' stroke-width='3'>" + (f"<circle r='{q*.7:.1f}'/>", f"<path d='M{-q:.1f} 0q{q/2:.1f} {-q:.1f} {q:.1f} 0t{q:.1f} 0'/>", f"<path d='M0 {-q:.1f}L{q*.8:.1f} {q*.6:.1f}H{-q*.8:.1f}z'/>", f"<path d='M{-q:.1f} 0H{q:.1f}M0 {-q:.1f}V{q:.1f}'/>")[i % 4] + '</g>'
    O['carpet'] = c
    O['price'] = B(0, 0, 256, 64, '#160d33') + T('CANJE DE PREMIOS', 128, 27, 20, '#ffe066') + T('景品交換', 128, 53, 20, '#7df0ff', JP)
    O['gacha'] = G('#ffd873', '#ff8a4a', 128, 128, 'ga') + T('ガチャ', 64, 48, 32, '#c01850', JP) + ''.join(f"<circle cx='{x}' cy='78' r='13' fill='#fff'/><path d='M{x-13} 78a13 13 0 0 0 26 0z' fill='{q}'/>" for x, q in ((28, '#ff4fa3'), (64, '#35a8dc'), (100, '#7a4bdc'))) + T('2 fichas', 64, 115, 20, '#4a1030')
    O['rules'] = B(0, 0, 128, 128, '#101a3a') + T('AVISO', 64, 26, 20, '#ffb13c') + ''.join(f"<circle cx='18' cy='{y-4}' r='5' fill='{q}'/>" + T(s, 28, y, 8.6, '#e8ecff', a='start') for y, q, s in ((48, '#35dcff', 'Cuida las máquinas'), (66, '#ff4fa3', 'Sin bebidas aquí'), (84, '#a6f24a', 'Comparte el turno'))) + T('遊び方を守ろう', 64, 114, 14, '#7df0ff', JP)
    O['change'] = B(0, 0, 160, 196, '#0d1430') + T('CAMBIO', 80, 32, 30, '#a6f24a') + T('両替機', 80, 60, 24, '#fff', JP) + ''.join(B(12, 72 + i * 25, 136, 20, '#1c2858', "rx='3'") + T(a, 20, 87 + i * 25, 12, '#fff', a='start') + T(b, 140, 87 + i * 25, 12, '#ffe066', a='end') for i, (a, b) in enumerate((('¥ 100', '1 ficha'), ('¥ 500', '6 fichas'), ('¥ 1000', '13 fichas')))) + B(30, 156, 100, 8, '#000') + T('▼', 80, 184, 16, '#a6f24a')
    O['poster0'] = G('#ff7a3c', '#5a1080', 128, 196, 'p0') + cat(64, 92, 1.0, '#1a0c3a', '#ffe066') + N('TITAN', 64, 168, 28, '#ffb13c') + T('巨大猫 襲来', 64, 187, 14, '#fff', JP) + T('NUEVO', 64, 24, 16, '#fff')
    O['poster1'] = G('#0a2a6a', '#0a0620', 128, 196, 'p1') + stars(128, 196, 50) + "<circle cx='64' cy='86' r='34' fill='#35dcff'/><path d='M20 104q44 22 90-32' stroke='#ffb13c' stroke-width='6' fill='none'/>" + T('TORNEO', 64, 28, 22, '#fff') + T('VIERNES 21 H', 64, 150, 14, '#ffe066') + T('金曜大会', 64, 178, 24, '#ff5fb4', JP)
    ar = lambda c, d, t: B(0, 0, 64, 64, '#0a0820') + B(3, 3, 58, 58, d, f"rx='6' stroke='{c}' stroke-width='3'") + t
    O['up'] = ar('#ff3fa6', '#6a1450', "<path d='M32 12l18 20-18 20-18-20z' fill='#ffd0ea'/><path d='M32 24l7 8-7 8-7-8z' fill='#6a1450'/>"); O['rt'] = ar('#35dcff', '#0c4a70', "<path d='M32 12l17 10v20L32 52 15 42V22z' fill='#d0f6ff'/><circle cx='32' cy='32' r='8' fill='#0c4a70'/>"); O['dot'] = ar('#5b3cc0', '#1d1450', "<circle cx='32' cy='32' r='9' fill='none' stroke='#8b5bff' stroke-width='3'/>"); O['star'] = ar('#ffb13c', '#5a3408', "<path d='M32 12l6 14 15 1-12 9 4 15-13-8-13 8 4-15-12-9 15-1z' fill='#ffe066'/>")
    for i, (a, c, d, s) in enumerate((('KIRO', '#35b8dc', '#0c2a5a', '人形'), ('LUMI', '#ff7ab8', '#fff0c0', '限定'), ('TUKA', '#ffb13c', '#4a1470', '黒猫'), ('NIKO', '#7ddc8a', '#1a3a5a', '景品'))): O[f'b{i}'] = B(0, 0, 64, 80, d) + B(5, 18, 54, 44, c, "rx='4'") + f"<svg x='5' y='18' width='54' height='44'>{(cat(27, 24, .42, '#1d1a30', '#fff') if i % 2 == 0 else face(27, 18, '#7a4bdc', '#3a2450'))}</svg>" + T(a, 32, 14, 13, '#fff' if i != 1 else '#d02a78') + T(s, 32, 76, 12, '#fff' if i != 1 else '#d02a78', JP)
    return O
def picture(path):
    s = "<svg xmlns='http://www.w3.org/2000/svg' width='1024' height='1024'><defs><filter id='g' x='-20%' y='-40%' width='140%' height='180%'><feGaussianBlur stdDeviation='7'/></filter></defs><rect width='1024' height='1024' fill='#0b0818'/>" + ''.join(f"<svg x='{A[n][0]}' y='{A[n][1]}' width='{A[n][2]}' height='{A[n][3]}' overflow='hidden'>{b}</svg>" for n, b in art().items()) + '</svg>'
    import cv2; d = tempfile.mkdtemp(); open(d + '/a.svg', 'w').write(s); subprocess.check_call(['rsvg-convert', d + '/a.svg', '-o', d + '/a.png']); cv2.imwrite(path, cv2.imread(d + '/a.png'), [cv2.IMWRITE_JPEG_QUALITY, 90])
