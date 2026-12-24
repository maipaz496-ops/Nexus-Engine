"""Walk-in storeys of the city centre and the neighbourhood (used by park_centro.py): apartments, offices, houses and lobbies, furnished with the pieces of park_interiors.
A storey is modelled once per kind of building, about its own centre with the floor at y = 0; the game puts it on the floor where the player is (platform/play/Places).
Doors are not part of it: each storey lists its hinges and the game hangs real, swinging leaves there."""
import math
import numpy as np
import park_interiors as PI
from park_interiors import V, Kit
CW = 1.5; LIFT = (1.35, 2.7)                                                       # half width of every corridor; lift shaft: half width, depth (its door is at z = -CW, facing +z)
DW, DH = .92, 2.12                                                                 # door opening
class Storey:
    def __init__(s, W, D, H, seed, amb=.72): s.W, s.D, s.H = W, D, H; s.k = Kit(seed); s.k.amb = amb; s.doors = []; s.T = [(1, 1)]; s.lod = 0
    # ---- mirrored coordinates: a flat is planned once, for x > 0 and z > 0
    def p(s, x, z): a, b = s.T[-1]; return a * x, b * z
    def yaw(s, y): a, b = s.T[-1]; return math.atan2(a * math.sin(y), b * math.cos(y))
    def put(s, x, z, fn, *a, yaw=0., y=0., **q):
        X, Z = s.p(x, z)
        with s.k.at(X, y, Z, s.yaw(yaw)): fn(*a, **q)
    def box(s, m, x0, x1, y0, y1, z0, z1, faces='xXzZY', cut=1.2, **q):
        """box in plan coordinates, long faces cut so that the light baked in the corners follows the wall"""
        X0, Z0 = s.p(x0, z0); X1, Z1 = s.p(x1, z1); X0, X1 = sorted((X0, X1)); Z0, Z1 = sorted((Z0, Z1)); k = s.k; a_, b_ = s.T[-1]
        if a_ < 0: faces = faces.translate({120: 88, 88: 120})
        if b_ < 0: faces = faces.translate({122: 90, 90: 122})
        nx = max(1, round((X1 - X0) / cut)); nz = max(1, round((Z1 - Z0) / cut)); ys = [y0, y1] if y1 - y0 < 1.3 else [y0, y0 + .45, y0 + (y1 - y0) * .55, y1]; gx = np.linspace(X0, X1, nx + 1); gz = np.linspace(Z0, Z1, nz + 1)
        k.lift = .10 if m[:7] == 'plaster' and 'Y' not in faces else 0.                                                                    # long walls: sample in front of whatever hangs on them
        for a, b in zip(ys, ys[1:]):
            for u, v in zip(gx, gx[1:]):
                if 'z' in faces: k.quad(m, [V(v, a, Z0), V(u, a, Z0), V(u, b, Z0), V(v, b, Z0)], **q)
                if 'Z' in faces: k.quad(m, [V(u, a, Z1), V(v, a, Z1), V(v, b, Z1), V(u, b, Z1)], **q)
            for u, v in zip(gz, gz[1:]):
                if 'x' in faces: k.quad(m, [V(X0, a, u), V(X0, a, v), V(X0, b, v), V(X0, b, u)], **q)
                if 'X' in faces: k.quad(m, [V(X1, a, v), V(X1, a, u), V(X1, b, u), V(X1, b, v)], **q)
        k.lift = 0.
        if 'Y' in faces: k.quad(m, [V(X0, y1, Z1), V(X1, y1, Z1), V(X1, y1, Z0), V(X0, y1, Z0)], **q)
        if 'y' in faces: k.quad(m, [V(X0, y0, Z0), V(X1, y0, Z0), V(X1, y0, Z1), V(X0, y0, Z1)], **q)
    def solid(s, x0, x1, h, z0, z1): X0, Z0 = s.p(x0, z0); X1, Z1 = s.p(x1, z1); s.k.solid(min(X0, X1), max(X0, X1), h, min(Z0, Z1), max(Z0, Z1))
    def wall(s, ax, c, a0, a1, doors=(), m='plaster:white', t=.06, h=None, kind=0):
        """wall along x (ax = 'x', at z = c) or along z, with doorways at doors = [(start, swing)]; swing: +1 / -1 = side it opens to; the hinge is at the start (or at the end when start is negative)"""
        h = h or s.H; e = a0
        def seg(u, v, y0, y1, f):
            if v - u < .01: return
            s.box(m, *((u, v) if ax == 'x' else (c - t, c + t)), y0, y1, *((c - t, c + t) if ax == 'x' else (u, v)), f)
        for d in sorted(doors, key=lambda d: abs(d[0])):
            u = abs(d[0]); v = u + DW; seg(e, u, 0, h, 'xXzZ'); s.solid(*((e, u) if ax == 'x' else (c - t, c + t)), h, *((c - t, c + t) if ax == 'x' else (e, u))); seg(u, v, DH, h, 'xXzZy')
            for q0, q1, y0, y1 in ((u - .05, u + .02, 0, DH + .05), (v - .02, v + .05, 0, DH + .05), (u - .05, v + .05, DH - .02, DH + .05)): w = t + .015; s.box('walnut', *((q0, q1) if ax == 'x' else (c - w, c + w)), y0, y1, *((c - w, c + w) if ax == 'x' else (q0, q1)), 'xXzZyY', cut=9)
            hinge, latch = (u + .02, v - .02) if d[0] >= 0 else (v - .02, u + .02); P = s.p(*((hinge, c) if ax == 'x' else (c, hinge))); Q = s.p(*((latch, c) if ax == 'x' else (c, latch))); s.doors.append((round(P[0], 3), round(P[1], 3), round(math.atan2(-(Q[1] - P[1]), Q[0] - P[0]), 4), d[2] if len(d) > 2 else kind)); e = v
        seg(e, a1, 0, h, 'xXzZ'); s.solid(*((e, a1) if ax == 'x' else (c - t, c + t)), h, *((c - t, c + t) if ax == 'x' else (e, a1)))
    def glass(s, ax, c, a0, a1, step=1.6, sill=.0, top=None, m='black', head='plaster:white', blind=None):
        """window wall: sill, head and slim mullions; the pane itself is left out (the facade behind it is one-sided)"""
        top = top or s.H - .28; t = .05
        def b(mm, u, v, y0, y1, w=t, f='xXzZyY'): s.box(mm, *((u, v) if ax == 'x' else (c - w, c + w)), y0, y1, *((c - w, c + w) if ax == 'x' else (u, v)), f)
        if sill > .02: b('plaster:white', a0, a1, 0, sill)
        b(head, a0, a1, top, s.H, .07, 'xXzZy'); n = max(1, round((a1 - a0) / step)); b(m, a0, a1, sill, sill + .05); b(m, a0, a1, top - .05, top)
        for i in range(n + 1): u = a0 + (a1 - a0) * i / n; b(m, max(a0, u - .025), min(a1, u + .025), sill, top, t, 'xXzZ')
        if blind:                                                                  # a gathered curtain at each end
            for u in (a0 + .06, a1 - .56):
                for q in range(5): b(blind, u + q * .1, u + q * .1 + .085, .04, top + .12, .05 + .02 * (q % 2), 'xXzZ')
    def ceil(s, x0, x1, z0, z1, m='plaster:white', cut=2.2):
        X0, Z0 = s.p(x0, z0); X1, Z1 = s.p(x1, z1); X0, X1 = sorted((X0, X1)); Z0, Z1 = sorted((Z0, Z1)); gx = np.linspace(X0, X1, max(1, round((X1 - X0) / cut)) + 1); gz = np.linspace(Z0, Z1, max(1, round((Z1 - Z0) / cut)) + 1); h = s.H; s.k.lift = .12
        for a, b in zip(gx, gx[1:]):
            for c, e in zip(gz, gz[1:]): s.k.quad(m, [V(a, h, c), V(b, h, c), V(b, h, e), V(a, h, e)])
        s.k.lift = 0.
    def spot(s, x, z, r=.09, power=1.1, y=None):
        y = y or s.H; X, Z = s.p(x, z); s.k.box('glow', X - r, X + r, y - .012, y - .008, Z - r, Z + r, 'y', 1.5); s.k.lamp(X, y - .05, Z, r * 2.5, r * 2.5, power)
    # ---- pieces that park_interiors does not have
    def shaft(s, back='plaster:greige', h=None, w=2.0):
        """lift: a stone front with the doorway, side walls; cabin and doors are the game's"""
        h = h or s.H; a, d = LIFT; z = -CW; m = 'nero'; s.box(m, -w, -.78, 0, h, z - .12, z, 'xXzZ'); s.box(m, .78, w, 0, h, z - .12, z, 'xXzZ'); s.box(m, -.78, .78, 2.3, h, z - .12, z, 'zZy'); s.box('glow', -.80, .80, 2.3, 2.325, z, z + .03, 'Zy', glow=1.3)
        for x in (-.80, .78): s.box('glow', x, x + .02, 0, 2.3, z, z + .03, 'xXZ', glow=1.3)
        s.box('black', 1.02, 1.14, 1.0, 1.32, z, z + .015, 'xXyYZ'); s.box('cool', 1.055, 1.105, 1.20, 1.25, z + .015, z + .018, 'Z', glow=1.4); s.box('cool', 1.055, 1.105, 1.07, 1.12, z + .015, z + .018, 'Z', glow=1.4)
        for x0, x1 in ((-w, -.78), (.78, w)): s.solid(x0, x1, h, z - .12, z)
        for x in (-a - .06, a + .06): s.solid(x - .06, x + .06, h, z - d - .1, z)
        s.solid(-a, a, h, z - d - .1, z - d); s.k.solids.append((-.78, .78, 2.3, h, z - .12, z))
    def wardrobe(s, w=2.0, h=2.4, m='oak'):
        k = s.k; k.box(m, -w/2, w/2, .06, h, -.3, .28, 'xXZY'); k.box('black', -w/2 + .03, w/2 - .03, 0, .06, -.28, .24, 'xXZ'); n = max(2, round(w / .5)); [k.box('black', -w/2 + w * i / n - .004, -w/2 + w * i / n + .004, .08, h - .02, .281, .283, 'Z') for i in range(1, n)]; [k.box('brass', -w/2 + w * (i + .5) / n + .16 * (-1) ** i - .008, -w/2 + w * (i + .5) / n + .16 * (-1) ** i + .008, 1.0, 1.3, .28, .30, 'xXZ') for i in range(n)]; k.solid(-w/2, w/2, h, -.3, .3)
    def fridge(s): k = s.k; k.rbox('steel', -.36, .36, .04, 1.95, -.33, .33, .03); k.box('black', -.35, .35, 1.18, 1.19, .331, .333, 'Z'); [k.box('black', -.30, -.28, a, b, .33, .36, 'xXZ') for a, b in ((.75, 1.12), (1.25, 1.7))]; k.solid(-.36, .36, 1.95, -.35, .35)
    def toilet(s): k = s.k; k.rbox('white', -.19, .19, .38, .82, -.12, .06, .03); k.rbox('white', -.18, .18, 0, .42, .02, .52, .12); k.rbox('white', -.19, .19, .42, .45, .0, .54, .13); k.box('steel', -.05, .05, .82, .825, -.08, .0, 'Y'); k.solid(-.2, .2, .8, -.12, .54)
    def vanity(s, w=1.4):
        k = s.k; k.box('walnut', -w/2, w/2, .35, .82, -.25, .25, 'xXZyY'); k.rbox('marble', -w/2 - .02, w/2 + .02, .82, .86, -.26, .27, .015); k.ring('white', [(.10, .86), (.21, .98), (.22, .99)], 12, cap=False); k.ring('white', [(.20, .985), (.06, .90)][::-1], 12, cap=False, inside=True); k.tube('steel:brass', [V(0, .86, -.21), V(0, 1.10, -.21), V(0, 1.12, -.08)], .012, 4)
        k.box('glow', -w/2, w/2, 1.12, 1.14, -.255, -.245, 'Z', 1.2); k.quad('steel:sky', [V(-w/2, 1.14, -.25), V(w/2, 1.14, -.25), V(w/2, 2.05, -.25), V(-w/2, 2.05, -.25)]); k.lamp(0, 2.0, -.1, w * .4, .05, .7); k.solid(-w/2, w/2, 1., -.26, .27)
    def shower(s, w=1.1):
        k = s.k; k.box('nero', -w/2, w/2, 0, .04, -w/2, w/2, 'xXzZY'); k.tube('black', [V(-w/2, 0, w/2), V(-w/2, 2.05, w/2), V(w/2, 2.05, w/2), V(w/2, 0, w/2)], .013, 4); k.tube('black', [V(-w/2, 2.05, w/2), V(-w/2, 2.05, -w/2)], .013, 4); k.tube('steel', [V(0, .9, -w/2 + .05), V(0, 2.1, -w/2 + .05), V(0, 2.15, -w/2 + .3)], .012, 4); k.ring('steel', [(.12, 2.13), (.11, 2.15)], 10); k.solid(-w/2, w/2, 2, -w/2, w/2)
    def tub(s): k = s.k; k.rbox('white', -.42, .42, .02, .58, -.85, .85, .22); k.rbox('steel:sky', -.32, .32, .50, .585, -.72, .72, .2); k.tube('black', [V(-.55, 0, 0), V(-.55, .85, 0), V(-.30, .88, 0)], .014, 4); k.solid(-.42, .42, .6, -.85, .85)
    def washer(s): k = s.k; k.rbox('white', -.30, .30, .02, .86, -.30, .30, .02); k.quad('black', [V(-.17, .27, .302), V(.17, .27, .302), V(.17, .61, .302), V(-.17, .61, .302)]); k.quad('steel:sky', [V(-.13, .31, .305), V(.13, .31, .305), V(.13, .57, .305), V(-.13, .57, .305)]); k.box('cool', .10, .22, .74, .79, .30, .303, 'Z', 1.); k.solid(-.3, .3, .9, -.3, .3)
    def night(s, c='walnut'): k = s.k; k.box(c, -.22, .22, .12, .46, -.18, .18, 'xXzZY'); k.ring('glow', [(.05, .60), (.10, .66), (.08, .78), (.02, .80)], 8, cap=False, glow=1.15); k.ring('brass', [(.05, .46), (.015, .48), (.015, .60)], 6, cap=False); k.lamp(0, .72, 0, .08, .08, .35, 0)
    def mail(s, w=2.4): k = s.k; k.box('oak', -w/2, w/2, .4, 1.8, 0, .28, 'xXZYy'); [k.box('steel', -w/2 + .06 + i * .29, -w/2 + .31 + i * .29, .46 + j * .26, .67 + j * .26, .28, .29, 'xXyYZ') for i in range(int((w - .1) / .29)) for j in range(5)]
FLATS = [dict(sofa='boucle:bone', pil='linen:clay', rug='linen:bone', wood='oak', kit='sage', bed='linen:sage', wall='plaster:sand', art=0), dict(sofa='leather:clay', pil='linen:bone', rug='linen:greige', wood='walnut', kit='navy', bed='linen:navy', wall='plaster:clay', art=1),
         dict(sofa='linen:sage', pil='linen:ochre', rug='linen:sand', wood='oak', kit='bone', bed='linen:ochre', wall='plaster:sage', art=2), dict(sofa='linen:navy', pil='linen:rose', rug='linen:rose', wood='walnut', kit='clay', bed='linen:rose', wall='plaster:greige', art=3)]
def flat(s, W, D, x1, zb, door, q, big):
    """one flat in the quadrant x > 0, z > 0: living room with kitchen (0..x1), bedroom (x1.., z > zb) and bathroom"""
    c = FLATS[q % 4]; k = s.k; pi = math.pi; H = s.H; z0 = CW; X, Z = W - .12, D - .12; notch = LIFT[1] + CW + .06; b = notch + .06
    s.box('plaster:white', 0, LIFT[0] + .12, 0, H, z0, b, 'XZ'); s.solid(0, LIFT[0] + .12, H, z0, b) if s.T[-1][1] > 0 else None                                    # beside the lift (or a closet in the flats across)
    s.wall('z', x1, z0, Z, [(z0 + .75, 1), (-(zb + .35), 1)]); s.wall('x', zb, x1, X)
    s.glass('x', Z, .06, x1 - .06, blind='linen:bone'); s.glass('x', Z, x1 + .06, X, sill=.4, blind=c['rug']); s.glass('z', X, zb + .06, Z, sill=.4); s.glass('z', X, z0 + .06, zb - .06, sill=1.1, top=2.1, step=2.)
    s.ceil(.0, x1, z0, Z); s.ceil(x1, X, zb, Z); s.ceil(x1, X, z0, zb)
    s.box(c['wall'], .062, .075, 0, H, b, Z - .1, 'X')                                                                                    # painted party wall
    kz = b + (1.75 if big else 1.35); kw = 3.0 if big else 2.3; s.put(.40, kz, k.kitchen, kw, c['kit'], yaw=pi / 2); s.solid(.1, .75, 1., kz - kw / 2, kz + kw / 2); s.put(.44, kz + kw / 2 + .42, s.fridge, yaw=pi / 2)
    if big: s.put(2.35, kz, k.box, 'walnut' if c['wood'] == 'oak' else 'oak', -1.1, 1.1, .02, .92, -.34, .34, yaw=pi / 2); s.put(2.35, kz, k.rbox, 'marble', -1.18, 1.18, .92, .96, -.42, .46, .02, yaw=pi / 2); s.solid(1.93, 2.8, 1., kz - 1.18, kz + 1.18); [s.put(3.05, kz + o, k.stool, 'leather:clay', yaw=pi / 2) for o in (-.7, 0, .7)]; [s.put(2.35, kz + o, k.pendant, 1.95, H, 'brass', .13, .75) for o in (-.6, .6)]
    tx, tz = (5.7, z0 + 2.6) if big else (3.0, z0 + 2.6)
    if big: s.put(tx, tz, k.longtable, 1.9, .95, .75, c['wood'], 2, 'black', 'boucle:bone'); s.put(tx, tz, k.halo, .55, 2.0, H, 1.7)
    else: s.put(tx, tz, k.cafeset, c['wood'], 'leather:sand'); s.put(tx, tz, k.pendant, 1.95, H, 'clay', .2, .9)
    sz = Z - (1.75 if big else 1.55); sx = x1 - (3.4 if big else 3.1); s.put(x1 - 1.75, sz, k.rug, 2.3, 2.6, c['rug'], 'linen:stone', yaw=pi / 2); s.put(sx, sz, k.sofa, c['sofa'], 2.3 if big else 2.0, 2, c['pil'], yaw=pi / 2); s.solid(sx - .5, sx + .5, .8, sz - 1.15, sz + 1.15); s.put(x1 - 1.9, sz, k.coffee, yaw=pi / 2); s.put(x1 - .30, sz, k.tvwall, 1.5, 2, yaw=-pi / 2); s.solid(x1 - .6, x1, .5, sz - 1.1, sz + 1.1)
    s.put(sx - .2, Z - .45, k.plant, 1.9, q); s.put(sx - .15, sz - (1.55 if big else 1.4), k.floorlamp); s.put(x1 - 1.55, z0 + .07, k.art, .9, 1.1, 1.6, c['art'])
    if big: s.put(x1 - .25, z0 + 3.0, k.shelf, 1.7, 2.1, .32, q, c['wood'], 5, 'plaster:bone', yaw=-pi / 2); s.solid(x1 - .45, x1, 2., z0 + 2.1, z0 + 3.9); s.put(2.0, Z - 1.4, k.lounge, 'leather:ochre' if q % 2 else 'boucle:clay', yaw=2.3)
    for x, z in ((2.4, z0 + 1.2), (x1 - 1.2, z0 + 1.2)) if big else ((2.2, z0 + .9), (x1 - 1.3, z0 + 1.4)): s.spot(x, z)
    s.put(x1 * .55, Z - 1.6, k.strip, 2.2, H, 0, 1.3)
    bx = (x1 + X) / 2 + .35; s.put(bx, zb + 1.22, k.bed, c['bed']); s.solid(bx - .97, bx + .97, .6, zb + .1, zb + 2.3); [s.put(bx + o, zb + .30, s.night) for o in (-1.42, 1.42) if bx + o < X - .2 and bx + o > x1 + .3 and not (o < 0 and not big)]; s.put(bx, zb + .07, k.art, 1.3, .8, 1.75, c['art'] + 1)
    s.put(x1 + .38, Z - (1.45 if big else .95), s.wardrobe, 2.2 if big else 1.4, 2.4, c['wood'], yaw=pi / 2); s.put(bx, zb + (2.4 if big else 2.0), k.strip, 1.6, H, 0, .9); s.put(X - .5, Z - .5, k.plant, 1.4, q + 3)
    s.box('marble', x1 + .062, X - .06, 0, 1.2, z0 + .062, z0 + .07, 'Z'); s.box('marble', x1 + .07, X, 0, H, zb - .075, zb - .062, 'z'); s.put((x1 + X) / 2 - .3, zb - .33, s.vanity, 1.4 if big else 1.1, yaw=pi); s.put(x1 + 2.2, z0 + .22, s.toilet); s.put(X - .75, z0 + .68, s.shower)
    if big: s.put(X - .55, zb - 1.1, s.tub); s.put(x1 + 3.3, z0 + .42, s.washer)
    s.spot((x1 + X) / 2, (z0 + zb) / 2, .11, 1.2)
def housing(W, D, H, x1, zb, dx, seed, big, floor='int_wood'):
    """typical floor: four flats around a corridor with the lift in the middle and a window at each end"""
    s = Storey(W, D, H, seed); k = s.k
    for sz in (1, -1):                                                                                                                    # corridor walls, a front door per flat
        s.T.append((1, sz)); L = [(-W + .1, -2.0), (2.0, W - .1)] if sz < 0 else [(-W + .1, W - .1)]
        for a, b in L:
            D_ = [(x, 1, 1) for x in (-dx - DW, dx) if a < x < b]; e = a
            for x, _, _ in D_:
                s.wall('x', CW, e, x + DW + .3, [(x if x > 0 else x, 1, 1)] if x > 0 else [], 'plaster:bone') if x > 0 else neg(s, CW, e, x, x + DW + .3); e = x + DW + .3
            s.wall('x', CW, e, b, [], 'plaster:bone')
        s.T.pop()
    s.shaft()
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))): s.T.append((a, b)); flat(s, W, D, x1, zb, dx, i, big); s.T.pop()
    s.wall('z', 0, CW + LIFT[1] + .1, D - .1); s.T.append((1, -1)); s.wall('z', 0, CW + LIFT[1] + .1, D - .1); s.T.pop()
    for a in (-1, 1): s.T.append((a, 1)); s.glass('z', W - .12, -CW, CW, 1.5); s.put(W - .7, .75, k.plant, 1.8, 9); s.T.pop()
    s.ceil(-W + .1, W - .1, -CW, CW, 'plaster:white')
    for x in np.linspace(-W + 1.6, W - 1.6, round(W / 1.4)): s.put(float(x), 0, k.strip, 1.3, H, 0, .85)
    s.box('walnut', -1.6, 1.6, .1, 2.4, CW - .075, CW - .062, 'z'); s.put(0, CW - .08, k.art, 1.5, 1.1, 1.55, seed, yaw=math.pi)
    for x in (-dx - DW / 2, dx + DW / 2):
        for z, y in ((CW - .075, math.pi), (-CW + .075, 0)): s.put(x + (.85 if x > 0 else -.85), z, k.box, 'black', -.07, .07, 1.45, 1.63, 0, .012, 'xXyYZ', yaw=y)
    return s
def neg(s, c, e, x, b):
    """a doorway on the negative side: hinge at the end that is closer to the middle"""
    s.wall('x', c, e, b, [(x, 1, 1)], 'plaster:bone') if x >= 0 else _neg(s, c, e, x, b)
def _neg(s, c, e, x, b): a, z = s.T[-1]; s.T.append((-a, z)); s.wall('x', c, -b, -e, [(-(x + DW), 1, 1)], 'plaster:bone'); s.T.pop()
def offices(W, D, H, seed):
    s = Storey(W, D, H, seed); k = s.k; pi = math.pi; s.shaft(w=2.0); zs = CW + LIFT[1] + .1
    s.wall('x', -CW, 2.0, 7.0, [(4.6, 1)]); s.T.append((-1, 1)); s.wall('x', -CW, 2.0, 7.0, [(4.6, 1)]); s.T.pop()
    for a in (-1, 1):                                                                                                                     # toilets right, copy room left
        s.T.append((a, 1)); s.wall('z', 7.0, -zs, -CW); s.wall('x', -zs, 0, 7.0); s.wall('z', 1.9, -zs, -CW); s.ceil(1.4, 7, -zs, -CW); s.spot(4.5, -3, .12, 1.3)
        if a > 0: s.put(2.6, -zs + .3, s.toilet); s.put(3.7, -zs + .3, s.toilet); s.box('oak', 3.1, 3.16, .15, 1.9, -zs, -zs + 1.3); s.put(6.6, -2.8, s.vanity, 1.6, yaw=-pi / 2)
        else: s.put(2.5, -zs + .4, s.wardrobe, 1.1, 2.2, 'white', yaw=0); s.put(4.6, -zs + .4, k.rbox, 'steel', -.5, .5, .05, 1.05, -.3, .3, .03); s.put(6.6, -2.9, k.shelf, 1.8, 2.1, .32, 5, 'oak', 5, 'plaster:bone', yaw=-pi / 2)
        s.T.pop()
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):                                                                     # a room behind glass in each corner
        s.T.append((a, b)); x1 = 10.5; z1 = 3.2; X, Z = W - .12, D - .12
        s.wall('z', x1, z1, z1 + 1.6, [(z1 + .35, 1)]); s.glass('z', x1, z1 + 1.6, Z, 1.4); s.solid(x1 - .05, x1 + .05, H, z1 + 1.6, Z); s.wall('x', z1, x1, X, [], ('plaster:forest', 'plaster:clay', 'plaster:navy', 'plaster:ochre')[i]); cx, cz = (x1 + X) / 2, (z1 + Z) / 2 + .3
        if i % 3 == 0: s.put(cx, cz, k.rug, 4.4, 3.4, 'linen:greige', 'linen:stone'); s.put(cx, cz, k.longtable, 3.0, 1.15, .75, 'walnut', 3, 'black', 'linen:sage'); s.put(cx, cz, k.halo, .85, 2.1, H, 2.2); s.put(cx, z1 + .09, k.screen, 2.0, 1.12, 1.05, i // 3)
        else: s.put(cx + .4, cz + .4, k.desk, 'walnut', 1, yaw=pi); s.solid(cx - .5, cx + 1.3, .8, cz, cz + .9); s.put(cx - 1.4, z1 + 1.6, k.lounge, 'leather:clay', yaw=.7); s.put(cx + 1.2, z1 + .22, k.shelf, 2.4, 2.3, .32, i, 'walnut', 5, 'plaster:bone'); s.put(X - .7, Z - .7, k.plant, 2.1, i); s.put(cx, cz, k.strip, 2.6, H, 0, 1.6)
        s.T.pop()
    for z in (-1, 1): s.T.append((1, z)); s.glass('x', D - .12, -W + .1, W - .1, 1.7); s.T.pop(); s.T.append((z, 1)); s.glass('z', W - .12, -D + .1, D - .1, 1.7); s.T.pop()
    s.ceil(-W + .1, W - .1, -CW, D - .1, 'plaster:white', 2.6); s.ceil(-W + .1, W - .1, -D + .1, -zs, 'plaster:white', 2.6); s.ceil(7, W - .1, -zs, -CW); s.T.append((-1, 1)); s.ceil(7, W - .1, -zs, -CW); s.T.pop()
    for z in (4.6, 9.0, -6.2, -9.6):
        for x in (-7.6, -4.2, 4.2, 7.6) if z > 0 else (-7.4, 7.4):
            for o, y in ((-.48, 0), (.48, pi)): [s.put(x + e, z + o, k.desk, 'oak', (e > 0) + 0, yaw=y) for e in (-.82, .82)]
            s.solid(x - 1.65, x + 1.65, .8, z - .9, z + .9)
        for x in (-6, 0, 6): s.put(x, z, k.strip, 3.0, H, 0, 1.6)
    s.put(0, 6.2, k.rug, 4.2, 3.4, 'linen:sage'); s.put(-1.3, 6.2, k.sofa, 'linen:sage', 2.2, 2, 'linen:ochre', yaw=pi / 2); s.put(1.5, 5.5, k.lounge, 'leather:clay', yaw=-1.4); s.put(1.5, 6.9, k.lounge, 'leather:clay', yaw=-1.8); s.put(.1, 6.2, k.coffee); s.solid(-1.8, -.8, .8, 5.1, 7.3); s.put(0, 10.4, k.tree, 2.6, 4)
    s.put(0, -7.4, k.counter, 3.6); s.put(0, -zs - .12, k.bar_back, 3.6, 2, yaw=pi); [s.put(x, -8.5, k.stool, yaw=pi) for x in (-1.2, 0, 1.2)]
    for x in (-10, 10): s.put(x, 0, k.plant, 2.0, 3); s.put(x * 1.45, 0, k.bench, 'leather:ink', yaw=pi / 2)
    for x in (-8.5, -5, 5, 8.5): s.put(x, 0, k.strip, 1.8, H, 0, .9)
    return s
def house(W, D, H, seed):
    """one storey: living room and kitchen on the left, two bedrooms and the bathroom on the right"""
    s = Storey(W, D, H, seed); k = s.k; pi = math.pi; x1 = 1.7; X, Z = W - .12, D - .12; t = .06
    for a0, a1, d in ((-Z, -1.3, -2.45), (-1.3, 1.1, -.45), (1.1, Z, 1.5)): zwall(s, x1, a0, a1, d)
    s.wall('x', -1.3, x1, X); s.wall('x', 1.1, x1, X)
    # outer walls: windows where the facade has them (see house() in park_centro.py)
    s.glass('x', Z, -5.9, -1.6, 1.45, 0., 2.5); s.box('plaster:white', -W + .1, -5.9, 0, H, Z - .05, Z + .05, 'zZxX'); s.box('plaster:white', -1.6, -.04, 0, H, Z - .05, Z + .05, 'zxX'); s.box('plaster:white', .90, x1, 0, H, Z - .05, Z + .05, 'zxX'); s.box('plaster:white', -.04, .90, DH + .02, H, Z - .05, Z + .05, 'zy'); s.box('plaster:white', x1, 2.6, 0, H, Z - .05, Z + .05, 'zxX'); s.glass('x', Z, 2.6, 5.4, 1.4, .7, 2.3); s.box('plaster:white', 5.4, X, 0, H, Z - .05, Z + .05, 'zxX')
    s.glass('x', -Z, -5.9, -.2, 1.45, 0., 2.5); s.box('plaster:white', -W + .1, -5.9, 0, H, -Z - .05, -Z + .05, 'ZxX'); s.box('plaster:white', -.2, 2.6, 0, H, -Z - .05, -Z + .05, 'ZxX'); s.glass('x', -Z, 2.6, 5.4, 1.4, .7, 2.3); s.box('plaster:white', 5.4, X, 0, H, -Z - .05, -Z + .05, 'ZxX')
    s.box('plaster:sand', -X - .05, -X + .05, 0, H, -Z, Z, 'X'); s.box('plaster:white', X - .05, X + .05, 0, H, -Z, Z, 'x')
    s.ceil(-X, x1, -Z, Z); [s.ceil(x1, X, a, b) for a, b in ((-Z, -1.3), (-1.3, 1.1), (1.1, Z))]
    s.put(-3.5, 2.7, k.rug, 3.2, 2.6, 'linen:bone', 'linen:greige'); s.put(-3.6, 3.9, k.sofa, 'boucle:bone', 2.5, 2, 'linen:clay', yaw=pi); s.solid(-4.9, -2.3, .8, 3.4, 4.4); s.put(-3.5, 2.5, k.coffee); s.put(-6.05, 1.7, k.tvwall, 1.5, 2, yaw=pi / 2); s.solid(-6.4, -5.8, .5, .6, 2.8); s.put(-5.5, 4.2, k.plant, 2.0, 2); s.put(-1.7, 3.3, k.lounge, 'leather:clay', yaw=-2.3); s.put(-2.0, 4.4, k.floorlamp)
    s.put(-6.02, -2.6, k.kitchen, 3.0, 'sage', yaw=pi / 2); s.solid(-6.4, -5.7, 1., -4.1, -1.1); s.put(-6.0, -.66, s.fridge, yaw=pi / 2); s.put(-2.4, -2.5, k.longtable, 2.1, 1.0, .75, 'oak', 3, 'black', 'boucle:bone'); s.put(-2.4, -2.5, k.halo, .6, 2.0, H, 2.0); s.put(1.35, -3.6, k.shelf, 1.8, 2.2, .32, 4, 'oak', 5, 'plaster:bone', yaw=-pi / 2); s.solid(1.1, 1.6, 2, -4.6, -2.7)
    s.put(1.6, 3.4, k.art, .9, 1.1, 1.6, 1, yaw=-pi / 2); s.put(-3.5, 2.0, k.strip, 2.6, H, 0, 1.6); s.spot(.4, 3.6); s.spot(.4, .2); s.spot(-5.0, -2.6)
    for z, c, b in ((1.1, 'linen:sage', 1), (-Z, 'linen:rose', 3)):
        s.put(4.3, z + 1.22, k.bed, c) if z > 0 else s.put(4.3, -1.3 - 1.22, k.bed, c, yaw=pi); s.solid(3.3, 5.3, .6, *((1.2, 3.4) if z > 0 else (-3.6, -1.4))); s.put(4.3, 1.17 if z > 0 else -1.37, k.art, 1.2, .8, 1.75, b, yaw=0 if z > 0 else pi); s.put(4.2, 3.2 if z > 0 else -3.2, k.strip, 1.6, H, 0, 1.); s.put(X - .36, 4.0 if z > 0 else -4.1, s.wardrobe, 1.3, 2.4, 'oak', yaw=-pi / 2)
        for o in (-1.4, 1.4): s.put(4.3 + o, 1.4 if z > 0 else -1.6, s.night, yaw=0 if z > 0 else pi) if o > 0 else None
    s.put(3.6, -1.02, s.toilet); s.put(3.2, .8, s.vanity, 1.2, yaw=pi); s.put(5.7, -.1, s.shower); s.spot(4.0, -.1, .11, 1.2); return s
def zwall(s, c, a0, a1, d):
    """wall along z with one doorway that starts at d (any sign)"""
    if d >= 0: s.wall('z', c, a0, a1, [(d, 1)]) if a0 >= 0 else None; return
    e = 8.; k = s.k                                                                                                                      # shifted so that the doorway start is positive for wall()
    def sh(z): return z
    n = len(s.doors); s.k.st.append((s.k.st[-1][0] + V(0, 0, -e), s.k.st[-1][1])); s.wall('z', c, a0 + e, a1 + e, [(d + e, 1)]); s.k.st.pop(); s.doors[n:] = [(x, round(z - e, 3), y, t) for x, z, y, t in s.doors[n:]]
# ---------------------------------------------------------------- ground floors: called by Bld.inside(theme=...)
def lobby(kind, W, D, name):
    def f(k, x0, x1, z0, z1, h, side, theme, sides):
        s = Storey(W, D, h, 3); s.k = k; k.amb = .6; pi = math.pi; s.shaft(h=h, w=3.4); zs = CW + LIFT[1] + .1; core = dict(torre='walnut', alba='plaster:terracotta', barrio='plaster:sage', banco='plaster:navy')[kind]
        for a in (-1, 1): s.box(core, a * 3.4 - .05, a * 3.4 + .05, 0, h, -zs, -CW, 'xX'); s.solid(a * 3.4 - .05, a * 3.4 + .05, h, -zs, -CW)
        s.box(core, -3.4, 3.4, 0, h, -zs - .05, -zs + .05, 'zZ'); s.solid(-3.4, 3.4, h, -zs - .05, -zs + .05)
        s.ceil(x0, x1, z0, z1, 'plaster:white', 2.8); C = lambda x, z, n, seed, yaw=0.: at(k, x, z, yaw, lambda: PI.cluster(k, n, seed, h))
        for x in np.arange(x0 + 3, x1 - 2, 4.5):
            for z in np.arange(z0 + 2.4, z1 - 1.5, 3.6):
                if not (abs(x) < 5 and -zs - 1 < z < -CW + 1): s.put(float(x), float(z), k.strip, 3.0, h, 0, 1.75 * h / 4.6)
        if kind in ('torre', 'alba'):
            s.put(-6.6, 1.6, k.reception, 4.0, 'nero' if kind == 'torre' else 'marble', yaw=.5); s.put(-7.6, -.6, k.slatwall, 4.6, h - .4, yaw=.5); s.put(5.0, -CW + .02, s.mail, 2.6); s.put(5.2, 2.6, k.tree, 3.2, 3); s.put(-3.0, 6.8, k.tree, 3.0, 5); s.put(0, 4.6, k.halo, 1.2, h - 1.2, h, 4.); C(10.6, 4.4, 'lounge', 1 if kind == 'torre' else 2, -.5); C(-11.2, 6.6, 'lounge', 3, .6)
            C(10.4, -6.8, 'cintas' if kind == 'torre' else 'libros', 4, pi); C(5.2, -8.0, 'pesas' if kind == 'torre' else 'cafe', 2, pi); C(-10.2, -6.8, 'reunion', 6); C(-4.0, -8.4, 'cafe', 5) if kind == 'torre' else None
        elif kind == 'barrio':
            s.put(-5.4, -CW + .02, s.mail, 2.6); s.put(5.3, -.7, k.art, 1.8, 1.4, 1.7, 2); s.put(6.6, 3.0, k.tree, 2.7, 3); C(8.8, 3.6, 'lounge', 0, -.4); C(-8.6, 3.4, 'cafe', 2); [s.put(5.6 + i * .66, -zs - 2.9, s.washer, yaw=0) for i in range(6)]; s.put(7.3, -zs - .9, k.bench); C(-8.2, -5.0, 'libros', 7, pi); s.put(0, 4.2, k.halo, .9, h - 1., h, 3.)
        else:                                                                                                                             # bank: tellers behind the core, machines, advisers and the vault door
            for x in (-12.6, -9.8, -7.0): s.put(x, -5.4, k.counter, 2.5); s.put(x, -6.8, k.taskchair); s.put(x, -5.35, k.screen, .5, .3, 1.2, 0, yaw=pi)
            s.put(-9.8, -8.6, k.slatwall, 9.0, h - .6); s.put(-9.8, -8.5, k.screen, 3.2, 1.6, 2.2, 0, .08)
            for x in (-13.8, -11.0, -8.2, -5.4): k.solid(x - .05, x + .05, 1, -3.2, -3.1); s.put(x, -3.1, k.ring, 'steel', [(.16, 0), (.15, .03), (.025, .05), (.025, .95), (.04, 1.)], 8)
            for a, b in ((-13.8, -11.0), (-8.2, -5.4)): k.tube('navy', [V(a, .92, -3.1), V((a + b) / 2, .74, -3.1), V(b, .92, -3.1)], .022, 4)
            for i in range(4): x = 5.4 + i * 1.25; s.put(x, -CW + .3, k.rbox, 'navy', -.45, .45, 0, 2.1, -.28, .28, .05); s.put(x, -CW + .585, k.box, 'cool', -.30, .30, 1.15, 1.6, 0, .006, 'Z', glow=1.0); s.put(x, -CW + .58, k.box, 'steel', -.32, .32, .82, 1.0, 0, .12, 'xXyYZ'); s.solid(x - .45, x + .45, 2.1, -CW, -CW + .6)
            vx, vz = 9.4, -8.6; s.box('plaster:grey', 5.0, 13.8, 0, h, vz - .1, vz + .1, 'zZxX'); s.solid(5, 13.8, h, vz - .1, vz + .1)                                    # vault
            with k.at(vx, 2.0, vz + .1): vault(k)
            C(12.0, 4.6, 'oficina', 1, 0); C(7.0, 6.4, 'oficina', 4, 0); C(-11.4, 4.8, 'lounge', 2, .4); s.put(-4.8, 3.2, k.tree, 3.4, 3); s.put(4.6, 2.6, k.tree, 3.4, 6); s.put(0, 5.2, k.halo, 1.5, h - 1.3, h, 5.); s.put(0, 5.2, k.reception, 3.0, 'marble')
    return f
def at(k, x, z, yaw, f):
    with k.at(x, 0, z, yaw): f()
def vault(k):
    A = np.linspace(0, 2 * math.pi, 25); C = lambda r, t, z: V(r * math.cos(t), r * math.sin(t), z)
    for m, prof in (('steel', [(1.95, 0), (1.95, .12), (1.55, .16)]), ('ink', [(1.55, .10), (1.5, .3), (1.25, .34)]), ('steel', [(1.25, .30), (1.2, .38), (.0, .38)]), ('steel:brass', [(.62, .39), (.62, .45), (.50, .45)])):
        for (r0, a), (r1, b) in zip(prof, prof[1:]):
            for t, u in zip(A, A[1:]): k.quad(m, [C(r0, t, a), C(r0, u, a), C(r1, u, b), C(r1, t, b)])
    for i in range(12): t = i * math.pi / 6; c = C(1.4, t, .35); k.box('brass', c[0] - .06, c[0] + .06, c[1] - .06, c[1] + .06, .34, .42, 'xXyYZ')
    for i in range(3): t = i * math.pi / 3; k.tube('brass', [C(.62, t, .55), C(.62, t + math.pi, .55)], .035, 5)
def shop(kind):
    """one room of 18 x 14 m: restaurants, cafe, grocery, chemist"""
    def f(k, x0, x1, z0, z1, h, side, theme, sides):
        s = Storey((x1 - x0) / 2, (z1 - z0) / 2, h, 5); s.k = k; k.amb = .6; pi = math.pi; W, D = s.W, s.D
        wall, ceil = dict(brasa=('plaster:terracotta', 'plaster:grey'), kaiyo=('plaster:navy', 'plaster:ink'), lento=('plaster:bone', 'plaster:white'), verde=('plaster:forest', 'plaster:white'), farmacia=('plaster:white', 'plaster:white'))[kind]
        s.ceil(x0, x1, z0, z1, ceil, 2.6); s.box(wall, x0, x1, 0, h, z0 + .02, z0 + .12, 'Z'); [s.box(wall if kind != 'lento' else 'plaster:clay', a * (W - .08) - .04, a * (W - .08) + .04, 0, h, z0, z1, 'xX') for a in (-1, 1)]
        for x in (-6, -1.5, 3, 7): [s.put(x, z, k.strip, 2.4, h, .0, 1.4) for z in (-4.6, 4.4)]
        if kind in ('brasa', 'kaiyo', 'lento'):
            wood, seat, pen = dict(brasa=('walnut', 'leather:clay', 'brass'), kaiyo=('oak', 'linen:navy', 'bone'), lento=('oak', 'leather:sand', 'clay'))[kind]; n = 3 if kind != 'lento' else 2
            s.put(-2.4, -4.3, k.counter, 6.4); s.put(-2.4, -6.35, k.bar_back, 6.4, 4 + n); [s.put(-5.0 + i * 1.05, -3.3, k.stool, seat) for i in range(6)]; [s.put(-5 + i * 1.7, -4.2, k.pendant, 2.3, h, pen, .16, .9) for i in range(4)]
            if kind == 'brasa': s.put(4.6, -6.3, k.box, 'terracotta', -2.2, 2.2, 0, 1.0, -.4, .6); s.put(4.6, -6.3, k.box, 'black', -1.9, 1.9, 1.0, 1.06, -.3, .5); [s.put(4.6 - 1.6 + i * .4, -6.2, k.box, 'glow', -.12, .12, 1.06, 1.12, -.2, .2, 'xXzZY', glow=1.2) for i in range(9)]; s.put(4.6, -6.3, k.box, 'nero', -2.2, 2.2, 2.2, h, -.4, .7, 'xXyZ'); s.solid(2.4, 6.8, 2, -6.8, -5.6)
            else: s.put(5.6, -6.5, k.shelf, 4.0, 2.6, .34, 3, 'oak', 5, wall); s.solid(3.6, 7.6, 2, -6.8, -6.2)
            for i, (x, z) in enumerate(((-6.4, .2), (-6.4, 3.6), (5.9, -2.6), (5.9, .9), (5.9, 4.3))): s.put(x, z, k.longtable, 1.7, .85, .75, wood, 2, 'black', seat, yaw=pi / 2); s.solid(x - .8, x + .8, .8, z - .9, z + .9); s.put(x, z, k.pendant, 2.1, h, pen, .2, .9)
            for x, z in ((-3.4, 2.4), (2.6, 2.6), (2.7, -.8), (-3.2, -.6)): s.put(x, z, k.cafeset, wood, seat, 2 + (x > 0)); s.put(x, z, k.pendant, 2.1, h, pen, .15, .6)
            s.put(-7.9, 5.6, k.plant, 2.3, 3); s.put(7.9, 5.9, k.tree, 2.9, 4); s.put(-W + .14, 2.0, k.art, 2.2, 1.5, 1.9, n, yaw=pi / 2); s.put(W - .14, 1.0, k.art, 2.2, 1.5, 1.9, n + 1, yaw=-pi / 2)
        else:
            cc = ('ochre', 'clay', 'leaf2', 'red', 'sky', 'bone') if kind == 'verde' else ('white', 'sky', 'sage', 'rose', 'white', 'teal'); r = np.random.default_rng(6)
            def gondola(w=4.2):
                k.box('white', -w/2, w/2, 0, .15, -.5, .5, 'xXzZ'); k.box('steel', -w/2, w/2, .15, 1.75, -.03, .03, 'xXzZY')
                for y in (.15, .62, 1.09, 1.5):
                    k.box('oak' if kind == 'verde' else 'white', -w/2, w/2, y, y + .03, -.45, .45, 'xXzZYy')
                    for d in (-1, 1):
                        x = -w/2 + .08
                        while x < w/2 - .3: u = r.uniform(.16, .34); q = r.uniform(.16, .36); k.box(cc[int(r.integers(6))], x, x + u, y + .03, y + .03 + min(q, .4), *((.10, .40) if d > 0 else (-.40, -.10)), 'xXYZ' if d > 0 else 'xXYz'); x += u + .03
                k.solid(-w/2, w/2, 1.7, -.5, .5)
            for x, z in ((-4.6, -2.8), (4.6, -2.8), (-4.6, .2), (4.6, .2), (-4.6, 3.2)): s.put(x, z, gondola)
            s.put(4.8, 3.9, k.counter, 3.6, yaw=pi); s.put(0, -6.35, gondola, 5.6); s.solid(-3, 3, 2, -6.8, -6.2)
            for x in (-6.0, 6.0): s.put(x, -6.3, k.rbox, 'steel', -1.8, 1.8, 0, 2.2, -.4, .4, .03); s.put(x, -5.88, k.box, 'cool', -1.7, 1.7, .3, 2.05, 0, .01, 'Z', glow=.8); s.solid(x - 1.8, x + 1.8, 2.2, -6.8, -5.9)
            if kind == 'verde':
                for i in range(6): s.put(-7.6, -4.4 + i * 1.5, k.box, 'oak', -.6, .6, 0, .75, -.45, .45, yaw=pi / 2); [s.put(-7.6 + a, -4.4 + i * 1.5 + b, k.ring, cc[(i + j) % 5], [(.05, .75), (.11, .84), (.04, .95)], 6) for j, (a, b) in enumerate(((-.2, -.35), (.1, -.2), (-.1, 0), (.2, .1), (-.2, .3), (.1, .38)))]; s.solid(-8.1, -7.1, .8, -5.1 + i * 1.5, -3.8 + i * 1.5)
            s.put(7.8, 6.0, k.plant, 2.0, 3)
    return f
