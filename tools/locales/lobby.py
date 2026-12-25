"""Lobby of the residential tower Amane: curved desk with the light waterfall behind it, two lifts past the gates, parcel lockers on the left, lounge on the right, a double ring lamp under a slatted ceiling."""
import math, os
import numpy as np
from base import shell
import park_interiors as PI
from farma import svg, R, C, T, G, path, face, panel, sub
FLOOR = 'int_stone'
V = PI.V; pi = math.pi
PI.PAL.update(lwall='8f969e', ldark='3a4047', lcyan='58e4f4', lwarm='ffd39a', lbrass='c39a55', lgun='59626b', lwater='2b8fb0', lcard='c69a68', lmag='ff5fb4', lrug='41525c')
P = lambda x, y, w, h: (x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024)
WATER, DIRECT, UP, DOWN, LSCREEN, NOTE = P(2, 2, 508, 412), P(514, 2, 284, 476), P(802, 2, 220, 92), P(802, 98, 220, 92), P(802, 290, 124, 188), P(930, 290, 92, 188)
EXIT = P(2, 870, 364, 60); NAME, PARCEL, RESID, ART, LABEL, CCTV, ROOF = P(2, 418, 508, 60), P(2, 482, 508, 60), P(514, 482, 508, 60), P(2, 546, 636, 316), P(642, 546, 124, 60), P(642, 610, 188, 124), P(834, 546, 188, 254)
number = lambda i: P(800 + (i % 8) * 28, 192 + i // 8 * 16, 28, 16)
def cells(k, m, x0, x1, y0, y1, z, nu, nv, glow=0):
    for i in range(nu):
        for j in range(nv): a, b, c, d = x0 + (x1 - x0) * i / nu, x0 + (x1 - x0) * (i + 1) / nu, y0 + (y1 - y0) * j / nv, y0 + (y1 - y0) * (j + 1) / nv; k.quad(m, [V(a, c, z), V(b, c, z), V(b, d, z), V(a, d, z)], None, glow)
def flat(k, m, x0, x1, z0, z1, y, glow=0): k.quad(m, [V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0)], None, glow)
def lift(k, shown):
    """lift: stone portal, brass reveal, steel leaves, floor display"""
    k.box('nero', -1.08, -.70, 0, 3.25, 0, .16, 'xXZ'); k.box('nero', .70, 1.08, 0, 3.25, 0, .16, 'xXZ'); k.box('nero', -.70, .70, 2.42, 3.25, 0, .16, 'yZ'); k.box('nero', -1.08, 1.08, 3.24, 3.25, 0, .16, 'Y')
    for x, f in ((-.70, 'X'), (.665, 'x')): k.box('steel:lbrass', x, x + .035, 0, 2.42, .03, .185, 'xXZ')
    k.box('steel:lbrass', -.70, .70, 2.385, 2.42, .03, .185, 'ZyY'); k.box('lwarm', -.62, .62, 2.372, 2.383, .07, .10, 'yZ', 1.4); k.lamp(0, 2.3, .22, .5, .03, .5)
    for a, b in ((-.665, -.006), (.006, .665)): k.box('steel', a, b, .02, 2.385, .02, .045, 'xXZ'); k.box('steel:lgun', (a + b) / 2 - .20, (a + b) / 2 + .20, .30, 2.1, .046, .056, 'xXyYZ')
    k.box('black', -.006, .006, .02, 2.385, .0, .02, 'Z'); k.box('steel:lbrass', -.70, .70, .012, .026, .0, .22, 'ZY'); panel(k, -.34, .34, 2.62, 2.90, .185, shown, 'steel:lbrass', .02, .16)
    k.box('steel:lgun', .82, .96, 1.02, 1.38, .16, .18, 'xXyYZ'); [k.box(c, .87, .91, y, y + .04, .18, .188, 'xXyYZ', 1.35) for c, y in (('lcyan', 1.25), ('lwarm', 1.12))]
def gate(k, side, last):
    """access gate; its flap is folded away"""
    k.rbox('steel:lgun', -.12, .12, 0, .96, -.62, .62, .05); k.box('nero', -.10, .10, .965, .975, -.50, .56, 'xXzZY'); k.box('lcyan', -.05, .05, .982, .986, .26, .46, 'Y', 1.3); k.box('lcyan', -.012, .012, .20, .86, .621, .63, 'xXZ', 1.3); k.box('lcyan', side * .121 - .003, side * .121 + .003, .30, .33, -.5, .5, 'xXy', 1.2); k.box('steel:sky', side * .13 - .012, side * .13 + .012, .42, 1.28, -.16, .26, 'xXzZY'); k.solid(-.14, .14, 1., -.62, .62)
def lockers(k):
    """parcel lockers around a terminal"""
    k.box('ldark', -1.98, 1.98, 0, 2.36, 0, .52, 'xXY'); k.box('ldark', -1.98, 1.98, 0, 2.36, 0, .50, 'Z'); k.box('steel:lbrass', -2.0, 2.0, 2.36, 2.39, 0, .56, 'xXyYZ'); k.box('black', -1.95, 1.95, 0, .08, .5, .51, 'Z'); n = 0
    for c in range(8):
        x = -1.96 + c * .492; ys = ([.10, .55, .86, 1.17, 1.48, 1.93, 2.34], [.10, .41, .72, 1.17, 1.62, 1.93, 2.34], [.10, .72, 1.03, 1.34, 1.65, 1.96, 2.34])[c % 3]
        if c in (3, 4): ys = [.10, .72] + [1.98, 2.34]
        for j, (a, b) in enumerate(zip(ys, ys[1:])):
            if c in (3, 4) and j == 1: continue
            o = n % 11 == 4; k.box(('steel:lwall', 'steel:lgun')[(c * 2 + j * 3) % 5 == 0] if not o else 'steel:lcard', x + .008, x + .484, a + .008, b - .008, .50, .53, 'xXyYZ'); k.box('lmag' if o else 'lcyan', x + .43, x + .455, b - .055, b - .04, .53, .538, 'Z', 1.35); k.box('black', x + .42, x + .455, (a + b) / 2 - .05, (a + b) / 2 + .03, .53, .537, 'Z'); face(k, x + .03, x + .15, b - .09, b - .025, .54, number(n % 48)); n += 1
    k.box('black', -.47, .47, .74, 1.96, .50, .55, 'xXyYZ'); face(k, -.42, .02, 1.12, 1.80, .57, LSCREEN); k.box('steel:lgun', .10, .42, 1.40, 1.78, .55, .575, 'xXyYZ'); k.box('lcyan', .22, .30, 1.52, 1.60, .575, .585, 'Z', 1.2); k.box('ldark', .10, .42, 1.10, 1.18, .55, .60, 'xXyYZ'); k.box('steel', -.42, .42, .92, .95, .55, .68, 'xXyYZ')
    k.box('nero', -2.0, 2.0, 2.56, 2.96, 0, .10, 'xXyY'); face(k, -1.6, 1.6, 2.56, 2.96, .10, PARCEL); [k.box('nero', a, b, 2.56, 2.96, .0, .10, 'Z') for a, b in ((-2.0, -1.6), (1.6, 2.0))]; k.box('lwarm', -1.9, 1.9, 2.545, 2.56, .04, .08, 'yZ', 1.3); k.lamp(0, 2.5, .75, 1.7, .05, .9, 0); k.solid(-2, 2, 2.4, 0, .56)
def trough(k, L, d, plants, seed, h=.55, m='nero'):
    """long planter along x"""
    k.box(m, -L/2, L/2, .05, h, -d/2, d/2, 'xXzZ'); k.box('black', -L/2 + .03, L/2 - .03, 0, .05, -d/2 + .03, d/2 - .03, 'xXzZ'); k.box('lcyan', -L/2 + .02, L/2 - .02, .03, .05, d/2 - .028, d/2 - .02, 'Z', 1.3); [k.box('steel:lbrass', *q, h, h + .02, *z, 'xXzZY') for q, z in (((-L/2, L/2), (d/2 - .03, d/2)), ((-L/2, L/2), (-d/2, -d/2 + .03)), ((-L/2, -L/2 + .03), (-d/2 + .03, d/2 - .03)), ((L/2 - .03, L/2), (-d/2 + .03, d/2 - .03)))]; flat(k, 'ldark', -L/2 + .03, L/2 - .03, -d/2 + .03, d/2 - .03, h - .03); k.solid(-L/2, L/2, h, -d/2, d/2)
    r = np.random.default_rng(seed)
    for i in range(plants):
        x = -L/2 + (i + .5) * L / plants
        with k.at(x + r.uniform(-.05, .05), h - .36, 0): blades(k, r.uniform(.8, 1.25), seed * 7 + i, 7)
def blades(k, h, seed, n):
    """the leaves of Kit.plant without the pot"""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = i * 2.39996 + r.uniform(-.3, .3); q = (i + .5) / n; l = h * (1.05 - .5 * q); o = h * (.08 + .26 * q); d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0]); w = .05 + .035 * h; b = V(0, .32, 0); Q = [b, b + d * o * .3 + V(0, l * .55, 0), b + d * o + V(0, l * (1 - .2 * q), 0)]; c = 'leaf:' + ('leaf', 'leaf2', 'leaf3', 'forest')[int(r.integers(4))]; up = PI.unit(d * .5 + V(0, .85, 0))
        for j, (u, v) in enumerate(((.25, 1.), (1., .08))): k.both(c, [Q[j] - s * w * u, Q[j] + s * w * u, Q[j + 1] + s * w * v, Q[j + 1] - s * w * v], [up] * 4, sub=(0, 1, 1 - (j + 1) / 2, 1 - j / 2))
def rings(k):
    """double ring lamp"""
    for r, y, x, p in ((1.55, 3.18, 0, 3.0), (.95, 2.98, .25, 1.4)):
        with k.at(x, 0, 0):
            n = 26 if r > 1 else 20; A = np.linspace(0, 2 * pi, n + 1); k.ring('steel:lbrass', [(r, y), (r, y + .09)], n, cap=False); k.ring('steel:lbrass', [(r - .09, y + .09), (r - .09, y + .02)][::-1], n, cap=False, inside=True); q = lambda t, a: V(t * math.cos(a), y, -t * math.sin(a))
            for a, b in zip(A, A[1:]): k.quad('lwarm', [q(r, b), q(r, a), q(r - .09, a), q(r - .09, b)], None, 1.4); k.quad('lcyan', [V(1, 0, 1) * q(r - .04, a) + V(0, y + .095, 0), V(1, 0, 1) * q(r - .04, b) + V(0, y + .095, 0), V(1, 0, 1) * q(r - .075, b) + V(0, y + .095, 0), V(1, 0, 1) * q(r - .075, a) + V(0, y + .095, 0)], None, 1.2)
            [k.tube('steel:lbrass', [V((r - .045) * math.cos(t), y + .09, (r - .045) * math.sin(t)), V((r - .045) * math.cos(t), 4.0, (r - .045) * math.sin(t))], .006) for t in (.5, 2.6, 4.7)]; k.lamp(0, y - .06, 0, r * .75, r * .75, p)
def build(k):
    shell(k, V, wall='plaster:lwall', back='plaster:lwall', ceil='plaster:lgun')
    # ---- ceiling: lit soffit all round, walnut slats in the middle
    for x0, x1, z0, z1, f in ((-5.85, -4.75, -10.85, -.35, 'X'), (4.75, 5.85, -10.85, -.35, 'x'), (-4.75, 4.75, -10.85, -9.4, 'Z'), (-4.75, 4.75, -1.15, -.35, 'z')):
        nx, nz = max(1, round((x1 - x0) / 1.4)), max(1, round((z1 - z0) / 1.4)); y = 3.72
        for i in range(nx):
            for j in range(nz): a, b, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; k.quad('plaster:lwall', [V(a, y, c), V(b, y, c), V(b, y, d), V(a, y, d)])
        k.box('steel:lbrass', x0, x1, y, 3.80, z0, z1, f); k.box('ldark', x0, x1, 3.80, 4.25, z0, z1, f)
        e = dict(X=(x1 + .01, x1 + .03, z0 + 1.5, z1 - .85), x=(x0 - .03, x0 - .01, z0 + 1.5, z1 - .85), Z=(x0, x1, z1 + .01, z1 + .03), z=(x0, x1, z0 - .03, z0 - .01))[f]; k.box('lwarm', e[0], e[1], 3.83, 3.85, e[2], e[3], 'xXzZyY', 1.2)
    for x in np.arange(-4.35, 4.4, .58): k.box('walnut', x - .05, x + .05, 3.98, 4.18, -9.38, -1.17, 'xXy')
    for z in (-2.4, -4.3, -6.2, -8.1): k.box('steel:lbrass', -4.74, 4.74, 3.94, 3.975, z - .02, z + .02, 'yzZ')
    for x, z, p in ((-5.3, -2.6, 1.), (-5.3, -5.6, 1.), (5.3, -2.6, 1.), (5.3, -5.0, 1.), (5.3, -8.2, .9), (-5.3, -8.2, .9), (-3.2, -10.1, 1.1), (3.2, -10.1, 1.1), (0, -10.1, .6), (-2.9, -.75, .8), (2.9, -.75, .8)):
        with k.at(x, 0, z): k.ring('steel:lbrass', [(.10, 3.70), (.10, 3.722)], 8, cap=False); k.ring('lwarm', [(.085, 3.705), (.01, 3.705)][::-1], 8, cap=False, glow=1.5, inside=True); k.lamp(0, 3.66, 0, .08, .08, p)
    with k.at(0, 0, -4.22): rings(k)
    for x in (-3.0, 3.0):
        with k.at(x, 0, -3.2): k.strip(1.6, 3.96, 0, 1.0)
        with k.at(x, 0, -7.2): k.strip(1.6, 3.96, 0, 1.0)
    # ---- walls: stone panels between lines of light
    for s in (-1, 1):
        with k.at(s * 5.83, 0, 0, -s * pi / 2):
            for z in (-1.3, -6.75, -9.15): u = z if s < 0 else -z; u = -z if s < 0 else z; k.box('steel:lbrass', u - .05, u + .05, .1, 3.72, 0, .025, 'xXZ'); k.box('lcyan', u - .012, u + .012, .1, 3.72, .026, .036, 'xXZ', 1.3)
            for z in (-.75, -2.0, -6.2, -7.35, -8.55): u = z * s; k.box('ldark', u - .008, u + .008, .1, 3.72, 0, .012, 'xXZ')
            for y in (1.30, 2.51): k.box('ldark', *sorted((s * -.4, s * -9.15)), y - .008, y + .008, 0, .010, 'yYZ')
            a, b = sorted(((9.15, 10.8) if s < 0 else (-10.8, -9.15))); cells(k, 'nero', a, b, .1, 3.72, .02, 1, 3)
    # ---- floor: inlays under the ring and along the way, mat
    with k.at(0, 0, -4.22): k.ring('nero', [(2.12, .03), (1.845, .031)], 32, cap=False); k.ring('steel:lbrass', [(1.84, .031), (1.815, .032)], 32, cap=False); k.ring('lcyan', [(2.155, .03), (2.125, .031)], 32, cap=False, glow=.8)      # between the corners of the floor grid, which would turn black under it
    flat(k, 'linen:lrug', -1.0, 1.0, -1.7, -.42, .03, .6); [flat(k, 'steel:lbrass', -1.0, 1.0, z, z + .03, .042) for z in (-1.66, -.48)]
    for x0, x1, z0, z1 in ((-5.80, 5.80, -6.98, -6.66), (-4.25, 4.25, -9.36, -9.04), (-5.80, 5.80, -2.02, -1.80)):                                      # dark bands, also between the corners of the floor grid
        for a in range(4): flat(k, 'nero', x0 + (x1 - x0) * a / 4, x0 + (x1 - x0) * (a + 1) / 4, z0, z1, .024)
        flat(k, 'steel:lbrass', x0, x1, z1 + .005, z1 + .03, .024)
    flat(k, 'lcyan', -5.80, 5.80, -6.83, -6.81, .036, .9)
    # ---- back: light waterfall, basin, lifts
    with k.at(0, 0, -10.83):
        cells(k, 'nero', -2.1, 2.1, .1, 3.72, .03, 3, 3); panel(k, -1.70, 1.70, .62, 3.38, .14, WATER, 'steel:lbrass', .04, .03); k.box('nero', -1.8, 1.8, 0, .46, .05, .62, 'xXZ'); k.box('steel:lbrass', -1.8, 1.8, .46, .48, .58, .62, 'xXzZY'); flat(k, 'lwater', -1.78, 1.78, .06, .58, .43, .75); [flat(k, 'lcyan', -1.7, 1.7, z, z + .02, .445, 1.) for z in (.16, .30, .44)]
        for i in range(7): x = -1.5 + i * .5; k.box('lcyan', x - .011, x + .011, .44, 3.36, .17, .18, 'xXZ', .85)
        k.lamp(0, 1.6, .9, 1.4, .2, 1.0, 0); k.solid(-1.8, 1.8, 3.4, 0, .62)
        for s, q in ((-1, UP), (1, DOWN)):
            with k.at(s * 3.2, 0, 0): lift(k, q)
        for s in (-1, 1):
            with k.at(s * 5.0, 0, .55): k.ring('plaster:ldark', [(.24, 0), (.30, .30), (.27, .62)], 10, cap=False); k.ring('black', [(.27, .58), (.01, .59)], 8, cap=False); k.solid(-.3, .3, .6, -.3, .3)
            with k.at(s * 5.0, .25, .55): blades(k, 1.9, 40 + s, 12)
    # ---- desk
    with k.at(0, 0, -7.75):
        w = 3.8; k.reception(w, 'nero', 'walnut'); rr = w * .78; t0 = math.asin(w / 2 / rr)
        for t in np.linspace(-t0 + .05, t0 - .05, 15):
            if abs(rr * math.sin(t)) < .92: continue
            c = V(rr * math.sin(t), 0, rr * math.cos(t) - rr + .45); n = V(math.sin(t), 0, math.cos(t)); e = V(math.cos(t), 0, -math.sin(t)) * .012; o = c + n * .015; k.quad('lcyan', [o - e + V(0, .16, 0), o + e + V(0, .16, 0), o + e + V(0, .96, 0), o - e + V(0, .96, 0)], None, 1.2)
        panel(k, -.80, .80, .46, .65, .50, NAME, 'steel:lbrass', .015, .36); k.lamp(0, .5, .95, 1.5, .1, .35, 0)
        for x in (-w * .22, w * .22):
            with k.at(x, 0, .0, pi): face(k, -.25, .25, 1.17, 1.45, .02, CCTV)
        k.box('black', -.34, -.14, 1.092, 1.11, .20, .34, 'xXzZY'); k.box('lcyan', -.30, -.18, 1.111, 1.114, .23, .31, 'Y', 1.1); k.box('lcard', 1.05, 1.35, 1.092, 1.26, .0, .20, 'xXzZY'); face(k, 1.12, 1.28, 1.13, 1.21, .212, LABEL); k.ring('white', [(.032, 1.092), (.038, 1.18)], 7) ; 
        for x, y, z in ((-.10, .42, .10), (.12, .50, .13), (.02, .58, .06), (.20, .34, .12)):                                         # plum branch in the vase
            k.tube('walnut', [V(0, 1.42, .15), V(x * .6, 1.09 + y * .85, .15), V(x, 1.09 + y + .12, z)], .006)
            for q in range(4): u = V(x * (.55 + .15 * q), 1.09 + y * (.82 + .1 * q), .16 + .015 * q); e = .022; k.both('lmag', [u + V(-e, 0, 0), u + V(0, -e, .01), u + V(e, 0, 0), u + V(0, e, .01)])
        with k.at(.45, 1.092, .2): k.ring('steel:lbrass', [(.05, 0), (.045, .03), (.012, .05)], 8)
        for x in (-w * .22, w * .22): k.box('lbrass', x - .04, x + .04, 1.29, 1.33, .031, .042, 'xXyYZ')
        with k.at(0, 0, -.95): k.taskchair('leather:ldark')
    # ---- gates and low planters: residents only
    for s in (-1, 1):
        with k.at(s * 2.22, 0, -7.65): gate(k, s, 0)
        with k.at(s * 3.76, 0, -7.65): gate(k, -s, 1)
        with k.at(s * 4.86, 0, -7.65): trough(k, 1.92, .42, 4, 11 + s)
        with k.at(s * 3.0, 0, -7.65): k.box('steel:lbrass', -.92, .92, 3.06, 3.42, -.03, .03, 'xXyY'); face(k, -.92, .92, 3.06, 3.42, .03, sub(RESID, 0, .72, .04, 1)); k.poster([(.92, 3.06, -.03), (-.92, 3.06, -.03), (-.92, 3.42, -.03), (.92, 3.42, -.03)], EXIT); [k.tube('steel:lbrass', [V(x, 3.42, 0), V(x, 3.98, 0)], .008) for x in (-.7, .7)]; k.box('lcyan', -.92, .92, 3.035, 3.05, -.012, .012, 'yzZ', 1.2)
    # ---- left: lockers, notices, trolley
    with k.at(-5.83, 0, -4.05, pi / 2): lockers(k)
    with k.at(-5.83, 0, -1.68, pi / 2): panel(k, -.22, .22, 1.15, 2.07, .05, NOTE, 'steel:lbrass', .02)
    with k.at(-5.83, 0, -7.95, pi / 2): panel(k, -.45, .45, 1.0, 2.22, .05, ROOF, 'steel:lbrass')
    with k.at(-4.95, 0, -6.55, .15):
        k.box('steel:lgun', -.32, .32, .14, .17, -.45, .45, 'xXzZyY'); k.tube('steel:lbrass', [V(-.29, .17, -.43), V(-.29, 1.0, -.47), V(.29, 1.0, -.47), V(.29, .17, -.43)], .016, 4); [k.box('black', x - .02, x + .02, .0, .13, z - .06, z + .06, 'xXzZ') for x in (-.26, .26) for z in (-.36, .36)]
        for x0, x1, y0, y1, z0, z1 in ((-.27, .24, .17, .50, -.36, .08), (-.24, .10, .17, .42, .11, .40), (-.20, .18, .50, .74, -.32, .0)): k.box('lcard', x0, x1, y0, y1, z0, z1, 'xXzZY'); k.box('bone', (x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0, y1 + .003, z0 - .002, z1 + .002, 'zZY'); face(k, x0 + .03, x0 + .15, y1 - .13, y1 - .05, z1 + .012, LABEL)
        k.solid(-.32, .32, .9, -.5, .45)
    # ---- front left: planter and bench by the window, umbrella stand
    with k.at(-3.75, 0, -.72): trough(k, 3.2, .46, 6, 3)
    with k.at(-3.75, 0, -1.42): k.rbox('walnut', -1.2, 1.2, .38, .45, -.21, .21, .03); [k.box('steel:lbrass', x - .02, x + .02, 0, .38, -.17, .17, 'xXzZ') for x in (-.95, .95)]; k.rbox('leather:lcard', -1.15, -.2, .45, .51, -.19, .19, .03); k.solid(-1.2, 1.2, .5, -.21, .21)
    with k.at(-1.72, 0, -.85):
        k.ring('steel:lbrass', [(.14, 0), (.15, .52)], 8, cap=False); k.ring('black', [(.14, .49), (.01, .49)], 6, cap=False)
        for i, c in enumerate(('lcyan', 'lmag', 'lwarm')): a = i * 2.1; k.tube(c if i == 1 else ('navy', 'x', 'forest')[i], [V(.04 * math.cos(a), .4, .04 * math.sin(a)), V(.09 * math.cos(a), .82, .09 * math.sin(a))], .028, 5); k.tube('walnut', [V(.09 * math.cos(a), .82, .09 * math.sin(a)), V(.11 * math.cos(a), .95, .11 * math.sin(a)), V(.16 * math.cos(a), .93, .16 * math.sin(a))], .012)
        k.solid(-.15, .15, .6, -.15, .15)
    # ---- right: lounge
    with k.at(5.83, 0, -3.75, -pi / 2): k.slatwall(4.6, 3.70, False); panel(k, -1.45, 1.45, 1.42, 2.86, .11, ART, 'steel:lbrass', .03, .05); k.box('lwarm', -1.3, 1.3, 2.93, 2.95, .06, .12, 'xXyYZ', 1.3); k.lamp(0, 2.9, .35, 1.2, .05, .7, 0)
    with k.at(4.25, 0, -3.75, -pi / 2): k.rug(3.7, 2.7, 'linen:lrug', 'steel:lbrass')
    with k.at(5.16, 0, -3.75, -pi / 2): k.sofa('leather:lcard', 2.7, 3, 'linen:teal')
    for z, y in ((-2.75, 1.85), (-4.65, 1.25)):
        with k.at(3.05, 0, z, y): k.lounge('boucle:bone')
    with k.at(4.0, .0, -3.75): k.coffee('nero', 'steel:lbrass')
    with k.at(5.35, 0, -1.55): k.tree(3.0, 2)
    with k.at(5.3, 0, -5.75): k.plant(2.1, 3, 'plaster:ldark', 11); k.solid(-.22, .22, .5, -.22, .22)
    with k.at(5.25, 0, -2.18, -.9): k.floorlamp('steel:lbrass')
    with k.at(5.83, 0, -7.95, -pi / 2): panel(k, -.52, .52, .80, 2.54, .06, DIRECT, 'steel:lbrass', .03)
    with k.at(3.6, 0, -.72): trough(k, 2.6, .46, 5, 6)
    # ---- a little cleaner on its round
    with k.at(-2.35, 0, -5.6, .5): k.ring('lgun', [(.17, .02), (.18, .05), (.17, .10)], 12); k.ring('lcyan', [(.183, .055), (.183, .07)], 12, cap=False, glow=1.3); k.box('black', -.05, .05, .10, .13, .02, .10, 'xXzZY')
# ---------------------------------------------------------------- the picture
def picture(out):
    import cv2
    r = np.random.default_rng(8); g = lambda n, a, b, o0=1, o1=1, x=0, y=1: f'<linearGradient id="{n}" x1="0" y1="0" x2="{x}" y2="{y}"><stop offset="0" stop-color="#{a}" stop-opacity="{o0}"/><stop offset="1" stop-color="#{b}" stop-opacity="{o1}"/></linearGradient>'
    F = lambda x, y, w, h, n, q=0: f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{q}" fill="url(#{n})"/>'
    s = '<defs>' + g('sk', '071a30', '1f7f9c') + g('th', '9ff6ff', '2fb8d8', 0, .85) + g('mi', '0a2a40', '53c3d6', 1, .9) + g('su', '1b1038', 'f2795c') + g('sun', 'ffe08a', 'ff4f8a') + g('bl', '2a1c58', '120c2a') + g('dk', '0c1822', '10303c') + g('gd', '123a3a', '0b2030') + '</defs>' + R(0, 0, 1024, 1024, '0a1218')
    s += '<svg x="0" y="0" width="512" height="416" viewBox="0 0 512 416">' + F(0, 0, 512, 416, 'sk') + C(256, 150, 92, 'eafcff', .10) + C(256, 150, 76, 'eafcff', .22) + C(256, 150, 64, 'f2fdff', .95)                                  # waterfall of light: moon, ridges, threads
    for j, (y, c, o) in enumerate(((230, '2d7f98', .8), (270, '1c5f7a', .9), (312, '103f58', .95))):
        p = [(0, y + 30)]; x = 0
        while x < 512: x += r.uniform(30, 62); p.append((x, y + r.uniform(-46, 26) * (1 - .15 * j)))
        s += path('M0 416 ' + ' '.join(f'L{a:.0f} {b:.0f}' for a, b in p) + ' L560 416Z', c, o)
    for i in range(120): x = r.uniform(0, 512); h = r.uniform(60, 300); y = r.uniform(-30, 380); w = r.choice([.8, 1.2, 2.]); s += f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h:.1f}" fill="url(#th)" fill-opacity="{r.uniform(.25, .8):.2f}"/>'
    s += ''.join(f'<ellipse cx="{r.uniform(0, 512):.0f}" cy="{r.uniform(384, 412):.0f}" rx="{r.uniform(12, 46):.0f}" ry="2" fill="none" stroke="#b8f8ff" stroke-width="1.2" stroke-opacity=".7"/>' for _ in range(26)) + T(256, 170, 58, '天音', '14506a', w=700) + T(256, 48, 34, 'TORRE  AMANE', 'f2fdff', w=600, L=300) + '</svg>'
    X = 512; s += F(X, 0, 288, 480, 'dk') + R(X + 16, 16, 4, 48, '58e4f4') + T(X + 30, 38, 24, 'Directorio', a='start', L=130) + T(X + 30, 60, 15, '館内案内', '8fdbe6', 'start', 500) + T(X + 272, 40, 22, '22:40', 'ffd39a', 'end', 600) + T(X + 272, 60, 13, '18° lluvia', '8fdbe6', 'end', 500)
    for i, (a, b, c) in enumerate((('48', 'Jardín y mirador', '屋上庭園'), ('45', 'Baño termal', '大浴場'), ('40', 'Residencias altas', '住居'), ('21', 'Residencias', '住居'), ('12', 'Gimnasio', 'ジム'), ('8', 'Biblioteca', '図書室'), ('5', 'Guardería', '保育室'), ('2', 'Lavandería', 'ランドリー'), ('PB', 'Recepción', '受付'), ('S1', 'Bicicletas', '駐輪場'))):
        y = 78 + i * 37; q = a == 'PB'; s += R(X + 12, y, 264, 32, '58e4f4' if q else '1b4552', 5, .95 if q else .7) + T(X + 38, y + 23, 20, a, '0b2430' if q else '7deaf6') + T(X + 66, y + 22, 16, b, '0b2430' if q else 'f0fafa', 'start', 600) + T(X + 268, y + 21, 12, c, '134354' if q else '9cc7cf', 'end', 500)
    s += R(X + 12, 454, 264, 2, 'c39a55') + T(X + 144, 472, 12, 'Está usted aquí · 現在地', 'ffd39a', w=500)
    for i, (n, c, d) in enumerate((('27', '58e4f4', 'M838 28 L862 68 L814 68Z'), ('08', 'ffb45c', 'M838 164 L862 124 L814 124Z'))): s += R(800, 96 * i, 224, 96, '0b151c') + path(d, c) + T(950, 96 * i + 74, 74, n, c, w=600)
    s += ''.join(R(800 + 28 * (i % 8), 192 + 16 * (i // 8), 28, 16, 'e9eef0') + T(814 + 28 * (i % 8), 205 + 16 * (i // 8), 13, f'{i + 1:02d}', '26323a') for i in range(48))
    s += F(800, 288, 128, 192, 'dk') + T(864, 314, 16, 'Retirar paquete', w=600, L=112) + T(864, 332, 12, '荷物の受け取り', '8fdbe6', w=500) + R(824, 342, 80, 80, 'f4fbfc', 4) + ''.join(R(830 + 7.6 * a, 348 + 7.6 * b, 7.7, 7.7, '0c1822') for a in range(9) for b in range(9) if r.random() < .5 or (a in (0, 2) and b in (0, 2))) + R(812, 432, 104, 20, '58e4f4', 5) + T(864, 447, 13, 'Escanear', '0b2430') + R(812, 456, 104, 17, '2b5562', 5) + T(864, 469, 11, 'Dejar envío', w=600)
    s += R(928, 288, 96, 192, '27343c') + T(976, 305, 13, 'Avisos', 'ffd39a') + ''.join(R(x, y, w, h, c, 1) + C(x + w / 2, y + 3, 2, 'd0406a') + T(x + w / 2, y + 15, 9, t, '26323a', L=w - 8) + ''.join(R(x + 4, y + 20 + 5 * q, w - 8 - 6 * (q % 2), 2, '8a949a') for q in range(int((h - 24) / 5))) for x, y, w, h, c, t in ((933, 314, 40, 52, 'f4efe2', 'Agua'), (978, 318, 41, 44, 'bfe9f0', '猫探し'), (934, 372, 42, 46, 'ffe08a', 'Yoga'), (981, 368, 38, 56, 'f4efe2', 'Vecinos'), (933, 424, 40, 50, 'f7c6da', '夏祭り'), (978, 430, 41, 44, 'cdeac0', 'Reciclar')))
    neon = lambda x, y, z, t, c, a='middle', w=600, L=0: T(x, y, z, t, c, a, w, L=L, x2=f'stroke="#{c}" stroke-width="6" stroke-opacity=".25" stroke-linejoin="round"') + T(x, y, z, t, 'f6fdff', a, w, L=L)
    s += R(0, 416, 512, 64, '11181d') + neon(170, 463, 42, 'AMANE', '58e4f4', L=230) + neon(400, 463, 40, '受付', 'ffb45c')
    s += R(0, 480, 512, 64, '14191e') + neon(24, 525, 36, 'Paquetería', '58e4f4', 'start', L=236) + neon(488, 524, 32, '宅配ロッカー', 'ffb45c', 'end')
    s += R(512, 480, 512, 64, '11181d') + neon(532, 524, 33, 'Residentes', '58e4f4', 'start', L=196) + neon(866, 522, 26, '居住者専用', 'ffb45c', 'end')
    s += '<svg x="0" y="544" width="640" height="320" viewBox="0 0 640 320">' + F(0, 0, 640, 320, 'su') + f'<circle cx="410" cy="190" r="92" fill="url(#sun)"/>' + ''.join(R(300, 196 + 14 * i, 220, 3 + i, '7a3560', 0, .8) for i in range(6))                    # lounge picture: the bay at dusk
    for j, (c, lo, hi) in enumerate((('6a3a78', 60, 150), ('3c2560', 40, 180), ('1a1236', 20, 120))):
        x = -5.
        while x < 640: w = r.uniform(20, 52); h = r.uniform(lo, hi); s += R(x, 282 - h, w, h + 40, c) + ''.join(R(x + 4 + 7 * (q % max(1, int(w / 7) - 1)), 290 - h + 9 * (q // max(1, int(w / 7) - 1)), 3, 4, r.choice(['ffd39a', '58e4f4', 'ff7ab8']), 0, .9) for q in range(int(h / 4)) if r.random() < (.12 + .13 * j)); x += w + r.uniform(0, 8)
    s += path('M0 292 Q160 280 320 292 T640 290 L640 320 L0 320Z', '2b7f98') + ''.join(R(r.uniform(0, 620), r.uniform(294, 316), r.uniform(12, 50), 1.6, r.choice(['ffb0a0', '9ff6ff']), 0, .8) for _ in range(40)) + '</svg>'
    s += R(0, 864, 380, 72, '11181d') + neon(24, 912, 36, 'Salida', '58e4f4', 'start', L=130) + neon(340, 912, 34, '出口', 'ffb45c', 'end')
    s += R(640, 544, 128, 64, 'f3f0e6') + ''.join(R(648 + i * 4.2, 550, r.choice([1, 2, 3]), 28, '1a1a1a') for i in range(20)) + T(648, 599, 15, 'A-2107', '1a1a1a', 'start') + T(748, 575, 20, '割', 'd0406a')
    s += R(640, 608, 192, 128, '0c1822') + ''.join(R(644 + 94 * (i % 2), 612 + 62 * (i // 2), 90, 58, ('24505c', '2a3f58', '1f4a48', '3a3a50')[i], 2) + path(f'M{644 + 94 * (i % 2)} {670 + 62 * (i // 2)} L{674 + 94 * (i % 2)} {636 + 62 * (i // 2)} L{704 + 94 * (i % 2)} {636 + 62 * (i // 2)} L{734 + 94 * (i % 2)} {670 + 62 * (i // 2)}Z', '7fb8c0', .45) + T(650 + 94 * (i % 2), 624 + 62 * (i // 2), 9, f'CAM {i + 1}', 'd8ffff', 'start', 600) for i in range(4))
    s += F(832, 544, 192, 256, 'gd') + C(964, 606, 26, 'ffd39a') + ''.join(path(f'M{x} 730 Q{x - 14} {h} {x + 4} {h - 36} Q{x + 18} {h} {x + 7} 730Z', c) for x, h, c in ((850, 660, '3f8f5a'), (876, 636, '6fbf6a'), (904, 672, '2f7a58'), (932, 650, '86c06a'), (962, 676, '3f8f5a'), (990, 656, '5aa860'))) + R(832, 728, 192, 72, 'f2ead8') + T(928, 754, 19, 'Jardín abierto', '1c4a44', L=160) + T(928, 773, 14, 'piso 48 · 屋上庭園', '1c4a44', w=500) + T(928, 791, 12, 'todos los días 6–23 h', '8a5a2a', w=500)
    im = svg('lobby', 1024, 1024, s, out).astype(np.float32); im *= .90; cv2.imwrite(out, np.clip(im, 0, 255).astype(np.uint8), [1, 90])
