# The elevated motorway and the elevated railway of the second city (exec by park_ciudad2.py after the buildings). Kit of 100 m units, centred on a street corner, running along +x; platform/play/City2 puts them.
#   <unit>N near, <unit>F from afar. H motorway, HC its bend (arms towards +x and +z), T railway, TC its bend, TS station, TP railway on top of the motorway; L<c> / M<c> guide lights of a district (motorway / railway), LC<c>, MC<c> in the bends
#   TRA, TRM the front and the middle car of the train; AU0..2 distant cars
HY, TY, HW, TW = 11., 19.5, 6.6, 4.4; HLOOP = (1250., 3150., -200., 600.); TLOOP = (2150., 3150., -500., 900.); BEND = 30.
def ruta(bend, n=9):
    """points and sideways vectors of a unit"""
    if not bend: return [(V(-50, 0, 0), V(0, 0, 1)), (V(50, 0, 0), V(0, 0, 1))]
    return [(V(50, 0, 0), V(0, 0, 1))] + [(V(BEND - BEND * math.sin(a), 0, BEND - BEND * math.cos(a)), V(math.sin(a), 0, math.cos(a))) for a in np.linspace(0, math.pi / 2, n)] + [(V(0, 0, 50), V(1, 0, 0))]
def cut(R_, a, b):
    """the stretch of a straight unit between a and b"""
    return [(V(a, 0, 0), V(0, 0, 1)), (V(b, 0, 0), V(0, 0, 1))]
def sweep(me, mat, R_, d0, y0, d1, y1, up, uv=None):
    """a band between the lines (d0, y0) and (d1, y1) along the unit; up: its normal as (d, y)"""
    k = SIZE.get(mat, 2); s_ = 0.; w = math.hypot(d1 - d0, y1 - y0)
    for (p, m), (q, n) in zip(R_, R_[1:]):
        P = [p + m * d0 + V(0, y0, 0), q + n * d0 + V(0, y0, 0), q + n * d1 + V(0, y1, 0), p + m * d1 + V(0, y1, 0)]; L_ = float(np.linalg.norm(q - p)); na, nb = unit(m * up[0] + V(0, up[1], 0)), unit(n * up[0] + V(0, up[1], 0))
        UV = [(s_ / k, 0), ((s_ + L_) / k, 0), ((s_ + L_) / k, w / k), (s_ / k, w / k)] if uv is None else [(.05, uv[0]), (.95, uv[0]), (.95, uv[1]), (.05, uv[1])]; me.quad(mat, P, [na, nb, nb, na], unit(q - p), UV); s_ += L_
def guide(R_, half, y, col, wide):
    me = Mesh(); v = (960 + col * 16) / 1024
    for s_ in (-1, 1): sweep(me, 'neon', R_, s_ * (half + .04), y - wide / 2, s_ * (half + .04), y + wide / 2, (s_, 0), (v + .001, v + .0146))
    return me
def girder(me, R_, half, y, lod, deep=1.5, rail=.95):
    for s_ in (-1, 1):
        sweep(me, 'hormigon', R_, s_ * half, y - .55, s_ * half, y + rail, (s_, .0)); sweep(me, 'hormigon', R_, s_ * half, y - .55, s_ * half * .48, y - deep, (s_ * .4, -1))
        sweep(me, 'hormigon', R_, s_ * half, y + rail, s_ * (half - .28), y + rail, (0, 1)); sweep(me, 'hormigon', R_, s_ * (half - .28), y + rail, s_ * (half - .45), y, (-s_, .2))
    sweep(me, 'hormigon', R_, -half * .48, y - deep, half * .48, y - deep, (0, -1))
def pilar(me, x, z, y, lod, along=(1, 0), w=1.5, l=2.3, cap=3.1, pic='p07'):
    """a round-edged column on a kerbed foot, with a head that spreads under the deck; `along`: direction of the deck"""
    a = V(along[0], 0, along[1]); b = V(-along[1], 0, along[0]); c = V(x, 0, z)
    def ring8(l_, w_, y_): e = .35; return [c + a * (sx * (l_ / 2 - (e if t else 0))) + b * (sz * (w_ / 2 - (0 if t else e))) + V(0, y_, 0) for sx, sz, t in ((1, -1, 1), (1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, -1, 0), (-1, -1, 1))]
    def skin(P0, P1, mat='hormigon'):
        for k in range(8):
            j = (k + 1) % 8; Q = [P0[k], P0[j], P1[j], P1[k]]; n = np.cross(Q[1] - Q[0], Q[3] - Q[0]); mid = (Q[0] + Q[1] + Q[2] + Q[3]) / 4 - c; n = n if n @ V(mid[0], 0, mid[2]) > 0 else -n; w_ = np.linalg.norm(Q[1] - Q[0]); u0 = k * .29; me.quad(mat, Q, unit(n), unit(Q[1] - Q[0]), [(u0, -Q[0][1] / 4), (u0 + w_ / 4, -Q[1][1] / 4), (u0 + w_ / 4, -Q[2][1] / 4), (u0, -Q[3][1] / 4)])
    top = y - cap; skin(ring8(l, w, 0.), ring8(l, w, top)); skin(ring8(l, w, top), ring8(l, HW * .96 if y < 15 else TW * 1.5, y))
    if not lod:
        skin(ring8(l + 1., w + .8, 0.), ring8(l + .8, w + .6, .55)); skin(ring8(l + .8, w + .6, .55), ring8(l, w, .95)); skin(ring8(l + .06, w + .06, 1.25), ring8(l + .06, w + .06, 1.45), 'yellow')
        x0, y0, w_, h_ = KIT[pic]
        for s_ in (-1, 1): o = c + a * (s_ * (l / 2 + .02)); u = np.cross(V(0, 1, 0), a * s_); Q = [o + u * p_ + V(0, q_, 0) for p_, q_ in ((-.38, 2.2), (.38, 2.2), (.38, 2.72), (-.38, 2.72))]; me.quad('zocalo', Q, a * s_, u, [((x0 + 2) / 1024, (y0 + h_ - 2) / 1024), ((x0 + w_ - 2) / 1024, (y0 + h_ - 2) / 1024), ((x0 + w_ - 2) / 1024, (y0 + 2) / 1024), ((x0 + 2) / 1024, (y0 + 2) / 1024)])
def autopista(bend, lod):
    me = Mesh(); R_ = ruta(bend, 5 if lod else 9); girder(me, R_, HW, HY, lod); Y = HY
    if lod: sweep(me, 'asphalt', R_, -HW + .45, Y, HW - .45, Y, (0, 1)); [pilar(me, *q, HY - 1.45, 1, a) for q, a in (((25, .4), (1, 0)), ((.4, 25), (0, 1)))] if bend else [pilar(me, x, 0, HY - 1.45, 1) for x in (-25, 25)]; return me
    E_ = [-6.15, -5.85, -5.73, -3.2, -3.08, -.55, .55, 3.08, 3.2, 5.73, 5.85, 6.15]
    for a, b in zip(E_, E_[1:]):
        m = (a + b) / 2
        if abs(m) < .1: continue
        if .11 < b - a < .13 and abs(m) < 4 and not bend:                                        # dashes
            x = -50.
            while x < 50: sweep(me, 'paint', cut(R_, x, x + 4), a, Y, b, Y, (0, 1)); sweep(me, 'asphalt', cut(R_, x + 4, x + 10), a, Y, b, Y, (0, 1)); x += 10
        else: sweep(me, 'paint' if b - a < .13 else 'asphalt', R_, a, Y, b, Y, (0, 1))
    for s_ in (-1, 1): sweep(me, 'hormigon', R_, s_ * .55, Y, s_ * .18, Y + .85, (s_, .4))
    sweep(me, 'hormigon', R_, -.18, Y + .85, .18, Y + .85, (0, 1))
    sweep(me, 'metal', R_, -HW + .1, Y + 1.32, -HW + .2, Y + 1.32, (0, 1)); [sweep(me, 'metal', R_, s_ * (HW - .1), Y + 1.22, s_ * (HW - .1), Y + 1.34, (s_, 0)) for s_ in (-1, 1)]; [sweep(me, 'metal', R_, s_ * (HW - .2), Y + 1.22, s_ * (HW - .2), Y + 1.34, (-s_, 0)) for s_ in (-1, 1)]
    if bend: [pilar(me, *q, HY - 1.45, 0, a) for q, a in (((25, .4), (1, 0)), ((.4, 25), (0, 1)))]; return me
    for x in np.arange(-48.75, 50, 2.5): [me.box('metal', V(x - .04, Y + .95, s_ * (HW - .15) - .04), V(x + .04, Y + 1.24, s_ * (HW - .15) + .04), 'xXzZ') for s_ in (-1, 1)]
    for x in (-25, 25):
        pilar(me, x, 0, HY - 1.45, 0); me.box('mastil', V(x - .1, Y + .85, -.1), V(x + .1, Y + 6.6, .1), 'xXzZ'); me.box('mastil', V(x - .07, Y + 6.5, -2.6), V(x + .07, Y + 6.62, 2.6), 'xXzZYy'); [me.box('led', V(x - .16, Y + 6.44, *sorted((s_ * 1.5, s_ * 2.6))[:1]), V(x + .16, Y + 6.5, sorted((s_ * 1.5, s_ * 2.6))[1]), 'xXzZy') for s_ in (-1, 1)]
    for x in (-50, 0): [me.box('oscuro', V(x - .09, Y - 1.2, s_ * HW - .03), V(x + .09, Y + .97, s_ * HW + .03), 'xXzZY') for s_ in (-1, 1)]            # expansion joints
    for x in np.arange(-43.75, 50, 12.5):                                                         # what hangs below: a pipe and lamps
        if min(abs(x - 25), abs(x + 25)) > 4: [me.box('led', V(x - .6, Y - 1.62, s_ * 2.1 - .09), V(x + .6, Y - 1.52, s_ * 2.1 + .09), 'xXzZy') for s_ in (-1, 1)]
    for z_ in (-1.0, -.6): me.box('acero', V(-50, Y - 1.78, z_), V(50, Y - 1.52, z_ + .26), 'zZy')
    return me
def tren_via(bend, lod, kind_=None):
    me = Mesh(); R_ = ruta(bend, 5 if lod else 9); Y = TY; half = TW; girder(me, R_, half, Y, lod, 1.4, .30); sweep(me, 'oscuro', R_, -half + .45, Y, half - .45, Y, (0, 1)); W_ = [((25, .4), (1, 0)), ((.4, 25), (0, 1))] if bend else [((-25, 0), (1, 0)), ((25, 0), (1, 0))]
    for q, a in W_:
        if kind_ == 'portal':                                                                     # stands on the motorway: a wide beam under its deck and two legs
            x = q[0]; me.box('hormigon', V(x - 1.1, HY - 2.6, -8.3), V(x + 1.1, HY - 1.3, 8.3)); [me.box('hormigon', V(x - .8, HY - 1.3, s_ * 7.6 - .65), V(x + .8, Y - 1.4, s_ * 7.6 + .65), 'xXzZ') for s_ in (-1, 1)]; me.box('hormigon', V(x - .9, Y - 2.7, -8.25), V(x + .9, Y - 1.39, 8.25))
        else: pilar(me, *q, Y - 1.35, lod, a, 1.5, 2.1, 2.6, 'zona3')
        c, a, b = V(q[0], 0, q[1]), V(a[0], 0, a[1]), V(-a[1], 0, a[0]); w_ = .12 if not lod else .22
        for s_ in (-1, 1): p = c + b * (s_ * (half - .12)); me.box('mastil', p + V(-w_, Y + .7, -w_), p + V(w_, Y + 6.6, w_), 'xXzZ')
        p0, p1 = c - b * (half + .1), c + b * (half + .1); me.box('mastil', np.minimum(p0, p1) + V(-w_, Y + 6.3, -w_), np.maximum(p0, p1) + V(w_, Y + 6.6, w_), 'xXzZYy')
    if not lod:
        for t_ in (-2.05, 2.05):
            for r_ in (-.72, .72): sweep(me, 'metal', R_, t_ + r_ - .05, Y + .16, t_ + r_ + .05, Y + .16, (0, 1)); [sweep(me, 'metal', R_, t_ + r_ + s_ * .05, Y, t_ + r_ + s_ * .05, Y + .16, (s_, 0)) for s_ in (-1, 1)]
            if not bend: [me.box('hormigon', V(x - .14, Y, t_ - 1.2), V(x + .14, Y + .07, t_ + 1.2), 'xXY') for x in np.arange(-49.5, 50, 1.)]
        for t_ in (-2.05, 2.05):                                                                  # wires: contact and carrier, tied together
            for yy in (5.35,): sweep(me, 'fin', R_, t_, Y + yy, t_, Y + yy + .045, (1, 0)); sweep(me, 'fin', R_, t_ + .01, Y + yy, t_ + .01, Y + yy + .045, (-1, 0)); sweep(me, 'fin', R_, t_ - .02, Y + yy, t_ + .02, Y + yy, (0, -1))
            if not bend:
                f = lambda x: Y + 5.55 + .75 * (((x + 125) % 50 - 25) / 25) ** 2
                X_ = np.arange(-50, 50.1, 6.25)
                for a_, b_ in zip(X_, X_[1:]): beam(me, 'fin', (a_, f(a_ + 25 - 1e-3 * 0), t_), (b_, f(b_ + 25), t_), .035, .035); me.box('fin', V(a_ - .012, Y + 5.38, t_ - .012), V(a_ + .012, f(a_ + 25), t_ + .012), 'xXzZ')
    if kind_ == 'est':
        for s_ in (-1, 1):
            a_, b_ = sorted((s_ * 4.42, s_ * 7.9)); me.box('hormigon', V(-32, Y - .5, a_), V(32, Y + 1.0, b_)); e_ = s_ * 7.85
            me.box('acero', V(-32, Y + 1., min(e_, e_ - s_ * .08)), V(32, Y + 2.1, max(e_, e_ - s_ * .08)), 'xXzZY'); me.box('oscuro', V(-33, Y + 5.0, min(s_ * 4.0, s_ * 8.6)), V(33, Y + 5.3, max(s_ * 4.0, s_ * 8.6)))
            for x in np.arange(-28, 29, 14.): me.box('acero', V(x - .12, Y + 1, s_ * 7.1 - .12), V(x + .12, Y + 5., s_ * 7.1 + .12), 'xXzZ')
            v = (960 + 0) / 1024; me.quad('neon', [V(-33, Y + 4.95, s_ * 8.64), V(33, Y + 4.95, s_ * 8.64), V(33, Y + 5.45, s_ * 8.64), V(-33, Y + 5.45, s_ * 8.64)], V(0, 0, s_), V(1, 0, 0), [(.05, v + .001), (.95, v + .001), (.95, v + .0146), (.05, v + .0146)])
            for x in (-20, 0, 20): me.box('led', V(x - 6, Y + 4.92, s_ * 6. - .12), V(x + 6, Y + 4.99, s_ * 6. + .12), 'xXzZy')
            for x in (-31, 31):
                if s_ > 0: me.box('hormigon', V(x - 1, 0, 6.2) if False else V(x - .6, Y - 3, 4.4), V(x + .6, Y - .5, 7.4))
    return me
DIS = ['Monte Lincoln', 'Everest', 'Distrito 27', 'Hikaru', 'Kukoi', 'Akijiko', 'Onojo']                                    # the same limits as City2::district
def barrio(x, z): return (3 if z < 200 else 4) if x < 1950 else ((0 if z < -200 else 1 if z < 200 else 5) if x < 2750 else (2 if z < 200 else 6))
def nombre(me, k, c, n, w, h):
    """the board of a district: its middle c, facing n"""
    n = V(*n); u = np.cross(V(0, 1, 0), n); c = V(*c); x, y = k % 2 * .5, k // 2 * .25; Q = [c + u * a - V(0, b, 0) for a, b in ((-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2, -h / 2))]; me.quad('distrito', Q, n, u, [(x + .002, y + .247), (x + .498, y + .247), (x + .498, y + .003), (x + .002, y + .003)])
    p, q = c - u * (w / 2 + .1) - V(0, h / 2 + .1, 0) - n * .36, c + u * (w / 2 + .1) + V(0, h / 2 + .1, 0) - n * .11; me.box('oscuro', p, q, 'xXzZYy')
def cartel(k):
    """road sign over the right half of an avenue, for whoever drives towards +x"""
    me = Mesh(); me.box('mastil', V(-.16, 0, 10.74), V(.16, 8.1, 11.06), 'xXzZY'); me.box('mastil', V(-.12, 7.55, .9), V(.12, 7.85, 10.8), 'xXyYz'); me.box('mastil', V(-.12, 6.35, .9), V(.12, 6.6, 10.8), 'xXyYz'); nombre(me, k, (-.44, 7.1, 4.6), (-1, 0, 0), 7., 1.75); return me
def ficha(v):
    """a cyberbit chip, 70 cm: six sides, the sign on both faces"""
    me = Mesh(); R_, t_ = .36, .045; A = [math.pi / 6 + k * math.pi / 3 for k in range(6)]; P = [(R_ * math.cos(a), R_ * math.sin(a)) for a in A]; x0, y0, s_ = .5 + v * .125, .75, .125
    for sg in (-1, 1):
        for a, b in ((0, 1), (2, 3), (4, 5)):
            q = [(0, 0), P[a], P[b], P[(b + 1) % 6]]; me.quad('distrito', [V(x, y, sg * t_) for x, y in q], V(0, 0, sg), V(sg, 0, 0), [(x0 + s_ * (.5 + sg * x / .76), y0 + .25 * (.5 - y / .76)) for x, y in q])
    for k in range(6): (a, b), (c, d) = P[k], P[(k + 1) % 6]; me.quad('distrito', [V(a, b, -t_), V(c, d, -t_), V(c, d, t_), V(a, b, t_)], unit(V(a + c, b + d, 0)), V(0, 0, 1), [(x0 + s_ * .5, y0 + .012)] * 4)
    return me
def andenes(k):
    """the name on both sides of a station"""
    me = Mesh(); [nombre(me, k, (x, TY + 6.1, s_ * 8.7), (0, 0, s_), 9.6, 2.4) for s_ in (-1, 1) for x in (-14., 14.)]; return me
def portico():
    """a sign bridge over the motorway"""
    me = Mesh(); Y = HY
    for s_ in (-1, 1): me.box('mastil', V(-.18, Y + .9, s_ * 6.4 - .18), V(.18, Y + 6.3, s_ * 6.4 + .18), 'xXzZ')
    me.box('mastil', V(-.22, Y + 5.9, -6.6), V(.22, Y + 6.4, 6.6))
    return me
def vagon(front):
    """18 m of train, its nose towards +x"""
    me = Mesh(); L_, w, y0, y1 = 9., 1.42, .45, 3.75; sec = [(-w, y0), (-w - .06, 1.5), (-w, 2.9), (-w * .72, y1), (w * .72, y1), (w, 2.9), (w + .06, 1.5), (w, y0)]
    nose = 1.9 if front else 0.; xs = lambda y: L_ - nose * max(0, (y - 1.2) / 2.55) if front else L_
    for (za, ya), (zb, yb) in zip(sec, sec[1:]):
        n = unit(V(0, -(zb - za), yb - ya) * 1.); n = n if n @ V(0, (ya + yb) / 2 - 2.1, (za + zb) / 2) > 0 else -n; win = abs(yb - ya) > 1.3 and min(ya, yb) > 1.4
        P = [V(-L_ + .15, ya, za), V(xs(ya) - .15, ya, za), V(xs(yb) - .15, yb, zb), V(-L_ + .15, yb, zb)]; me.quad('tren', P, n, V(1, 0, 0), [(0, ya / 4), (1, ya / 4), (1, yb / 4), (0, yb / 4)]) if False else me.quad('white', P, n, V(1, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)])
        if win:                                                                                   # a row of lit windows, just outside the skin
            s_ = 1 if za > 0 else -1; g = lambda x, t: V(x, ya + (yb - ya) * t, za + (zb - za) * t) + V(0, 0, s_ * .025); t0, t1 = (.18, .82); q = KIT['calido']; U_ = [((q[0] + 20) / 1024, (q[1] + 20) / 1024)] * 4; me.quad('oscuro', [g(-L_ + .3, .06), g(L_ - (2.2 if front else .3), .06), g(L_ - (2.2 if front else .3), .94), g(-L_ + .3, .94)], V(0, 0, s_), V(1, 0, 0), [(0, 0)] * 4)
            for x in np.arange(-L_ + .9, L_ - (3.2 if front else 1.6), 1.9): me.quad('luz_tren', [g(x, t0) + V(0, 0, s_ * .015), g(x + 1.4, t0) + V(0, 0, s_ * .015), g(x + 1.4, t1) + V(0, 0, s_ * .015), g(x, t1) + V(0, 0, s_ * .015)], V(0, 0, s_), V(1, 0, 0), [(0, 0)] * 4)
    for e, s_ in ((L_ - .15, 1), (-L_ + .15, -1)):
        P2 = Polygon([(z, y) for z, y in sec]); f = front and s_ > 0
        for (za, ya), (zb, yb) in zip(sec, sec[1:] + sec[:1]): c = V((xs(2.1) if f else L_) * s_ - .15 * s_, 2.1, 0); A_, B_ = V((xs(ya) if f else L_) * s_ - .15 * s_, ya, za), V((xs(yb) if f else L_) * s_ - .15 * s_, yb, zb); me.quad('oscuro', [A_, B_, c, c], unit(V(s_, .4 if f else 0, 0)), V(0, 0, 1), [(0, 0)] * 4)
    if front: [me.box('faro', V(L_ - .35, 1.0, z_ - .22), V(L_ - .08, 1.2, z_ + .22), 'XzZY') for z_ in (-.95, .95)]
    me.box('oscuro', V(-L_ + .6, .2, -1.2), V(L_ - .8, .5, 1.2), 'xXzZy')
    for s_ in (-1, 1): z_ = s_ * (w + .075); v = 960 / 1024; me.quad('neon', [V(-L_ + .15, 1.18, z_), V(L_ - .4, 1.18, z_), V(L_ - .4, 1.42, z_), V(-L_ + .15, 1.42, z_)], V(0, 0, s_), V(1, 0, 0), [(.05, v + .001), (.95, v + .001), (.95, v + .0146), (.05, v + .0146)])
    if not front: [beam(me, 'fin', (1, y1, s_ * .5), (0, 4.55, s_ * .5), .05, .05) for s_ in (-1, 1)]; [beam(me, 'fin', (0, 4.55, s_ * .5), (1, 5.3, s_ * .5), .05, .05) for s_ in (-1, 1)]; me.box('fin', V(.9, 5.28, -.9), V(1.1, 5.34, .9))
    return me
def lejano(col):
    """a car far above the street: two boxes, lamps in front and behind; one material"""
    me = Mesh(); sw = lambda n: [((KIT[n][0] + 32) / 1024, (KIT[n][1] + 32) / 1024)] * 4
    def bx(n, x0, x1, y0, y1, z): [me.quad('zocalo', Q, N, U, sw(n)) for Q, N, U in (([V(x0, y0, s_ * z), V(x1, y0, s_ * z), V(x1, y1, s_ * z), V(x0, y1, s_ * z)], V(0, 0, s_), V(1, 0, 0)) for s_ in (-1, 1))]; [me.quad('zocalo', [V(x, y0, -z), V(x, y0, z), V(x, y1, z), V(x, y1, -z)], V(n_, 0, 0), V(0, 0, 1), sw(n)) for x, n_ in ((x0, -1), (x1, 1))]; me.quad('zocalo', [V(x0, y1, -z), V(x1, y1, -z), V(x1, y1, z), V(x0, y1, z)], V(0, 1, 0), V(1, 0, 0), sw(n))
    bx(col, -2.2, 2.2, .28, .88, .9); bx('negro', -1.4, 1., .88, 1.38, .78)
    for z_ in (-.6, .6): [me.quad('zocalo', [V(x, y0, z_ - .26), V(x, y0, z_ + .26), V(x, y1, z_ + .26), V(x, y1, z_ - .26)], V(n_, 0, 0), V(0, 0, 1), sw(n)) for x, n_, n, y0, y1 in ((2.23, 1, 'farol', .48, .72), (-2.23, -1, 'rojo', .54, .76))]
    return me
for k in range(3): c2[f'CB{k}_NOLOD'] = ficha(k)
for k in range(len(DIS)): c2[f'CA{k}N_NOLOD'] = c2[f'CA{k}F_NOLOD'] = cartel(k); c2[f'ES{k}N_NOLOD'] = c2[f'ES{k}F_NOLOD'] = andenes(k)
KM.update(distrito=dict(tex='distritos.jpg', emisTex='distritos.jpg', emis=(1, 1, 1), power=1, rough=.9), luz_tren=dict(base=(.9, .8, .6), emis=(1, .84, .56), power=1.6, rough=.5), faro=dict(base=(1, 1, 1), emis=(1, .97, .88), power=6, rough=.5))
for lod, q in ((0, 'N'), (1, 'F')):
    c2[f'H{q}_NOLOD'] = autopista(False, lod); c2[f'HC{q}_NOLOD'] = autopista(True, lod); c2[f'T{q}_NOLOD'] = tren_via(False, lod); c2[f'TC{q}_NOLOD'] = tren_via(True, lod); c2[f'TS{q}_NOLOD'] = tren_via(False, lod, 'est'); c2[f'TP{q}_NOLOD'] = tren_via(False, lod, 'portal')
for c in range(4): c2[f'L{c}_NOLOD'] = guide(ruta(False), HW, HY - .12, c, .9); c2[f'LC{c}_NOLOD'] = guide(ruta(True), HW, HY - .12, c, .9); c2[f'M{c}_NOLOD'] = guide(ruta(False), TW, TY - .2, c, .8); c2[f'MC{c}_NOLOD'] = guide(ruta(True), TW, TY - .2, c, .8)
c2['TRA_NOLOD'] = vagon(True); c2['TRM_NOLOD'] = vagon(False); [c2.__setitem__(f'AU{k}_NOLOD', lejano(m)) for k, m in enumerate(('gris', 'vino', 'azul'))]
def distrito(x, z): return MA if x < 1900 else CY if x < 2750 else AM                             # markets by the sea, the towers, the workshops
def vueltas(loop, straight, bend, rail):
    x0, x1, z0, z1 = loop; U_ = [[bend, x0, z0, 0], [bend, x1, z0, 3], [bend, x1, z1, 2], [bend, x0, z1, 1]]
    for x in np.arange(x0 + 100, x1 - 1, 100.): U_ += [[straight(x, z), float(x), z, 0] for z in (z0, z1)]
    for z in np.arange(z0 + 100, z1 - 1, 100.): U_ += [[straight(x, z), x, float(z), 1] for x in (x0, x1)]
    return [[k, x, z, t, distrito(x, z)] for k, x, z, t in U_]
EST = {(2150., 100.), (2150., -300.), (2650., 900.), (3150., 800.), (2650., -500.)}
ELEV = vueltas(HLOOP, lambda x, z: 'H', 'HC', 0) + vueltas(TLOOP, lambda x, z: 'TS' if (x, float(z)) in EST else 'TP' if x == 3150 and -200 < z < 600 else 'T', 'TC', 1)
RUMBO = {0: (1, 0), 1: (0, -1), 2: (-1, 0), 3: (0, 1)}                                         # where a unit turned by q quarters looks along its +x
def senales():
    out = [['CA3', 1222., 200., 0, 0]]                                                        # at the end of the bridge
    def put(x, z, q): dx, dz = RUMBO[q]; rx, rz = -dz, dx; a = barrio(x + rx * 5, z + rz * 5); b = barrio(x - dx * 90 + rx * 5, z - dz * 90 + rz * 5); a != b and out.append([f'CA{a}', x, z, q, 0])
    for z in (-500., -200., 200., 600., 900.):
        for x in (1950., 2750.): put(x + 44, z, 0); put(x - 44, z, 2)
    for x in (1250., 1650., 2150., 2650., 3150.):
        for z in (-200., 200.): put(x, z + 44, 3); put(x, z - 44, 1)
    return out
SEN = senales(); ELEV += SEN + [[f'ES{barrio(x, z)}', x, z, 1 if x in TLOOP[:2] and z not in TLOOP[2:] else 0, 0] for x, z in sorted(EST)]
PIL = []
for k, x, z, t, _ in ELEV:                                                                        # what stands on the ground: the feet of the columns (not those of the railway on top of the motorway)
    if k[:2] in ('TP', 'ES'): continue
    if k[:2] == 'CA': a, b = 0, 10.9; [(a, b) for _ in ()]; q_ = RUMBO[t]; PIL.append((x - q_[1] * 10.9, z + q_[0] * 10.9, .2, .2)); continue
    for a, b in ([(-25, 0), (25, 0)] if k in ('H', 'T', 'TS') else [(25, .4), (.4, 25)]):
        l_, w_ = (1.6, 1.15) if abs(a) > abs(b) else (1.15, 1.6)
        for _ in range(t): a, b = b, -a; l_, w_ = w_, l_
        if not any(abs(x + a - q[0]) < 6 and abs(z + b - q[1]) < 6 for q in PIL): PIL.append((x + a, z + b, l_, w_))
print('elevated', len(ELEV), {k: c2[k + '_NOLOD'].tris() for k in ('HN', 'HF', 'HCN', 'TN', 'TF', 'TSN', 'TPN', 'TRA', 'TRM', 'AU0')})
