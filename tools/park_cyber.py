# The buildings of the second city (exec by park_ciudad2.py, before its kit is written): skyscrapers of 240 to 460 m, towers and middle-sized blocks, outside only.
# One model fills one city block, so a block is one instance: EN<k> whole (pipes, signs, roofs, shop fronts), EF<k> from afar (same outline, same light). Turned by quarters, equal ones are drawn together.
CM2 = {f'fach_{k}': dict(tex=f'fach_{k}.jpg', emisTex=f'fach_{k}_e.jpg', emis=(1, 1, 1), power=0, rough=q, **x) for k, q, x in (('vidrio', .14, dict(ior=1.9)), ('panel', .85, {}), ('banda', .24, dict(ior=1.7)), ('celda', .85, {}))}
CM2.update(zocalo=dict(tex='zocalo.jpg', emisTex='zocalo_e.jpg', emis=(1, 1, 1), power=0, rough=.82), neon=dict(tex='neon.jpg', emisTex='neon.jpg', base=(.16, .16, .16), emis=(1, 1, 1), power=1, rough=.85), acero=dict(base=(.17, .175, .20), rough=.82, metal=.1), oscuro=dict(base=(.075, .078, .092), rough=.85))
CY, MA, AM, VI = range(4)
def rectp(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def ngon(n, rad, a0=0., cx_=0., cz_=0.): return [(cx_ + rad * math.cos(a0 + 2 * math.pi * k / n), cz_ + rad * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]
def spin(P, a, k=1.): c, s = math.cos(a), math.sin(a); return [((x * c - z * s) * k, (x * s + z * c) * k) for x, z in P]
SCREEN = {**{f'p{i}': (i * 256, 0, 256, 512) for i in range(3)}, 'v0': (768, 0, 128, 512), 'v1': (896, 0, 128, 512), 'w0': (0, 512, 512, 256), 'w1': (512, 512, 512, 256), **{f's{i}': (i % 4 * 256, 768 + i // 4 * 96, 256, 96) for i in range(8)}}
class Cyber:
    def __init__(s, seed, lod): s.me, s.lod, s.r, s.solid, s.occ, s.luz, s.ox, s.oz, s.top = Mesh(), lod, np.random.default_rng(seed), [], [], [], 0., 0., 0.; s.q = np.random.default_rng(seed + 5000)      # q: small things that the far model leaves out, so that both models stay the same building

    def P(s, x, y, z): return V(x + s.ox, y, z + s.oz)
    def walls(s, mat, A_, y0, B_=None, y1=0., cap=True, cell=3.2, fl=3.6, sm=False):
        """the skin of one stage: bottom outline A, top outline B; whole windows on every face"""
        B_ = B_ or A_; n = len(A_); c = np.mean(A_, 0); uo = int(s.r.integers(8)); s.top = max(s.top, y1)
        for k in range(n):
            a, b, d, e = A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]; Q = [s.P(a[0], y0, a[1]), s.P(b[0], y0, b[1]), s.P(d[0], y1, d[1]), s.P(e[0], y1, e[1])]; L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            if L_ < .05: continue
            N_ = np.cross(Q[1] - Q[0], Q[3] - Q[0]); N_ = unit(N_); mid = V((a[0] + b[0]) / 2 - c[0], 0, (a[1] + b[1]) / 2 - c[1]); N_ = N_ if N_ @ mid > 0 else -N_
            if mat == 'zocalo': u0, u1, v0, v1 = 0., max(.25, round(L_ / 6) / 4), .985, .02; o = s.r.integers(4) / 4; u0 += o; u1 += o
            else: m = max(1, round(L_ / cell)); u0 = (uo + k * 3) / 8; u1 = u0 + m / 8; v0 = -round(y0 / fl) / 16; v1 = v0 - (y1 - y0) / fl / 16
            if N_ @ np.cross(unit(Q[1] - Q[0]), V(0, 1, 0)) < 0: u0, u1 = u1, u0                     # letters and numbers read the right way round
            s.me.quad(mat, Q, N_, unit(Q[1] - Q[0]), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        if cap: s.lid(B_, y1)
    def lid(s, P_, y, mat='oscuro'): fill(s.me, mat, Polygon([(x + s.ox, z + s.oz) for x, z in P_]), y)
    def box(s, mat, x0, x1, y0, y1, z0, z1, f='xXzZY'): s.me.box(mat, s.P(x0, y0, z0), s.P(x1, y1, z1), f)
    def tube(s, p, q, nrm_, w, col, half=False):
        """a neon tube with its halo on the wall, from p to q"""
        p, q, nrm_ = s.P(*p), s.P(*q), unit(V(*nrm_)); d = q - p; side = unit(np.cross(nrm_, d)) * w / 2; o = nrm_ * (.9 if s.lod else .25); v = (960 + col * 16) / 1024; s.me.quad('neon', [p - side + o, q - side + o, q + side + o, p + side + o], nrm_, unit(d), [(.05, v + .0010), (.95, v + .0010), (.95, v + .0146), (.05, v + .0146)])
    def ring(s, P_, y, col, w=2.2):
        n = len(P_); c = np.mean(P_, 0)
        for k in range(n):
            a, b = P_[k], P_[(k + 1) % n]; d = V(b[0] - a[0], 0, b[1] - a[1]); m = V(d[2], 0, -d[0]); m = m if m @ V((a[0] + b[0]) / 2 - c[0], 0, (a[1] + b[1]) / 2 - c[1]) > 0 else -m; s.tube((a[0], y, a[1]), (b[0], y, b[1]), m, w, col)
    def corner(s, P_, y0, y1, col, w=1.8, which=None):
        """tubes that climb along the corners of an outline"""
        n = len(P_); c = np.mean(P_, 0)
        for k in which if which is not None else range(n):
            for j in (k - 1, (k + 1) % n):
                a, b = np.array(P_[k]), np.array(P_[j]); d = (b - a) / np.linalg.norm(b - a); m = V(d[1], 0, -d[0]); m = m if m @ V(*(lambda q: (q[0], 0, q[1]))((a + b) / 2 - c)) > 0 else -m; p = a + d * w * .5; s.tube((p[0], y0, p[1]), (p[0], y1, p[1]), m, w, col)
    def screen(s, name, c, nrm_, w, h, deep=.5):
        """a sign or a screen of w x h with its middle at c, on a frame that stands `deep` out of the wall"""
        x, y, a, b = SCREEN[name]; n = unit(V(*nrm_)); u = np.cross(V(0, 1, 0), n); deep = deep + (.9 if s.lod else .35); o = s.P(*c) + n * deep; p = o - u * w / 2 - V(0, h / 2, 0); e = .5
        s.me.quad('neon', [p, p + u * w, p + u * w + V(0, h, 0), p + V(0, h, 0)], n, u, [((x + e) / 1024, (y + b - e) / 1024), ((x + a - e) / 1024, (y + b - e) / 1024), ((x + a - e) / 1024, (y + e) / 1024), ((x + e) / 1024, (y + e) / 1024)])
        q0 = p - n * deep - u * .3 - V(0, .3, 0); q1 = p - n * (.9 if s.lod else .35) + u * (w + .3) + V(0, h + .3, 0); s.me.box('oscuro', q0, q1, 'xXzZYy')
    def blade(s, name, x, y, z, side, w, h):
        """a sign that sticks out of the wall x = const (side -1 / 1), readable from both ends of the street"""
        X_ = x + side * (w / 2 + .5)
        for sg in (-1, 1): s.screen(name, (X_, y, z), (0, 0, sg), w, h, .16)
        s.box('acero', *sorted((x, x + side * .6)), y - h * .35, y - h * .35 + .2, z - .1, z + .1); s.box('acero', *sorted((x, x + side * .6)), y + h * .35, y + h * .35 + .2, z - .1, z + .1)
    def base(s, P_, h=6., col=CY, lights=1):
        """street level: shop fronts under a glowing eave; what one can bump into"""
        s.walls('zocalo', P_, 0., None, h, cap=False); X_, Z_ = [p[0] for p in P_], [p[1] for p in P_]; big = [((x - np.mean(X_)) * 1.02 + np.mean(X_), (z - np.mean(Z_)) * 1.02 + np.mean(Z_)) for x, z in P_]
        if not s.lod: s.walls('oscuro', big, h - .5, None, h + .3, cap=False); s.ring(big, h - .1, col, 1.0)
        s.solid.append((min(X_) + s.ox, max(X_) + s.ox, min(Z_) + s.oz, max(Z_) + s.oz)); zf = max(Z_)
        for k in range(lights): s.luz.append((float(np.mean(X_) + s.ox + (k - (lights - 1) / 2) * 22), float(zf + s.oz + 10.), col if k % 2 == 0 else (col + 1) % 4))
    def cover(s, x0, x1, y1, z0, z1): s.occ.append((x0 + s.ox + .6, x1 + s.ox - .6, 0., y1 - 1., z0 + s.oz + .6, z1 + s.oz - .6))
    def mast(s, x, y, z, h, w=.5): beam(s.me, 'acero', tuple(s.P(x, y, z)), tuple(s.P(x, y + h, z)), w, w); s.tip(x, y + h, z)
    def tip(s, x, y, z): v = (960 + 24) / 1024; p = s.P(x, y, z); [s.me.quad('neon', [p + a * -.5 + V(0, -.5, 0), p + a * .5 + V(0, -.5, 0), p + a * .5 + V(0, .5, 0), p + a * -.5 + V(0, .5, 0)], n, a, [(.5, v)] * 4) for a, n in ((V(1, 0, 0), V(0, 0, 1)), (V(-1, 0, 0), V(0, 0, -1)), (V(0, 0, -1), V(1, 0, 0)), (V(0, 0, 1), V(-1, 0, 0)))]; s.top = max(s.top, y)
    def roof(s, x0, x1, z0, z1, y, many=5):
        if s.lod: s.box('acero', x0 + (x1 - x0) * .3, x0 + (x1 - x0) * .65, y, y + 3.4, z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .7); return
        for a, b, c, d in ((x0, x1, z0, z0 + .4), (x0, x1, z1 - .4, z1), (x0, x0 + .4, z0, z1), (x1 - .4, x1, z0, z1)): s.box('acero', a, b, y, y + 1.1, c, d, 'xXzZY')
        s.box('acero', x0 + (x1 - x0) * .3, x0 + (x1 - x0) * .65, y, y + 3.4, z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .7)
        for _ in range(many): a, b = s.q.uniform(x0 + 1, x1 - 4), s.q.uniform(z0 + 1, z1 - 4); h = s.q.uniform(1, 2.6); s.box(['acero', 'oscuro'][int(s.q.integers(2))], a, a + s.q.uniform(1.4, 3), y, y + h, b, b + s.q.uniform(1.4, 3))
        s.mast(s.q.uniform(x0 + 1, x1 - 1), y, s.q.uniform(z0 + 1, z1 - 1), s.q.uniform(6, 14), .22)
    def pipes(s, x, z0, z1, y0, y1, side, n=4):
        if s.lod: return
        for k in range(n): z = s.q.uniform(z0 + 1, z1 - 1); w = s.q.uniform(.25, .6); s.box('acero', *sorted((x, x + side * w * 1.4)), y0, y1 - s.q.uniform(0, 8), z - w / 2, z + w / 2, 'xXzZY'); [s.box('oscuro', *sorted((x, x + side * w * 1.9)), y, y + .5, z - w * .8, z + w * .8) for y in np.arange(y0 + 8, y1 - 10, 14.)]
    def pad(s, x, y, z, rad):
        P_ = ngon(12, rad, 0, x, z); s.walls('acero', ngon(12, rad * .8, 0, x, z), y - 1.6, P_, y, cap=False); s.lid(P_, y); s.ring(P_, y - .3, AM, 1.)
# ---------------------------------------------------------------- skyscrapers, one per block, up to 68 m wide
def colmena(b):
    col = CY; b.base(rectp(-32, 32, -30, 30), col=MA, lights=3); y = 6.
    for k, (x0, x1, z0, z1, h, m) in enumerate(((-32, 32, -30, 30, 30, 'panel'), (-27, 23, -24, 28, 72, 'vidrio'), (-19, 31, -28, 20, 75.6, 'celda'), (-26, 20, -20, 25, 72, 'vidrio'), (-14, 24, -24, 14, 57.6, 'banda'))):
        P_ = rectp(x0, x1, z0, z1); b.walls('fach_' + m, P_, y, None, y + h); b.cover(x0, x1, y + h, z0, z1) if k < 2 else None; b.ring(P_, y + .8, (MA, CY, MA, VI, CY)[k], 3.); b.lid(P_, y + .01, 'oscuro') if False else fill(b.me, 'oscuro', Polygon(P_), y); y += h
        if k: b.screen(('p0', 'p1', 'p2', 'p1')[k - 1], ((x0 + x1) / 2 + 6, y - h * .5, z1), (0, 0, 1), 20, 40); b.pipes(x0, z0, z1, y - h, y, -1, 5)
    b.corner(rectp(-14, 24, -24, 14), y - 57.6, y, VI, 2.4); b.roof(-14, 24, -24, 14, y, 8); b.mast(4, y, -4, 48, 1.1); b.mast(12, y, -10, 26, .6)
def helice(b):
    b.base(rectp(-31, 31, -31, 31), col=CY, lights=3); b.walls('fach_banda', rectp(-31, 31, -31, 31), 6, None, 27.6); b.cover(-31, 31, 27.6, -31, 31); b.roof(-31, 31, -31, 31, 27.6, 9)
    n = 12 if b.lod else 24; h = 306.; S_ = [(-19, -12), (-12, -19), (12, -19), (19, -12), (19, 12), (12, 19), (-12, 19), (-19, 12)]; f = lambda t: spin(S_, 2.4 * t, 1 - .34 * t ** 1.5)
    for k in range(n): b.walls('fach_vidrio', f(k / n), 27.6 + h * k / n, f((k + 1) / n), 27.6 + h * (k + 1) / n, cap=k == n - 1)
    for c in range(4):
        for k in range(n):
            a, d = f(k / n)[c * 2], f((k + 1) / n)[c * 2]; m = V(a[0], 0, a[1]); b.tube((a[0], 27.6 + h * k / n, a[1]), (d[0], 27.6 + h * (k + 1) / n, d[1]), tuple(m), 2.6, CY if c % 2 else MA)
    b.cover(-13, 13, 200, -13, 13); b.mast(0, 27.6 + h, 0, 58, 1.3); b.ring(ngon(8, 13.4), 27.6 + h + 1, CY, 2.4); b.screen('w1', (0, 17, 31), (0, 0, 1), 34, 17); b.screen('w0', (31, 17, 4), (1, 0, 0), 34, 17)
def gemelas(b):
    b.base(rectp(-33, 33, -28, 28), col=VI, lights=3); b.walls('fach_panel', rectp(-33, 33, -28, 28), 6, None, 20.4); b.cover(-33, 33, 20.4, -28, 28)
    for x0, x1, h, m, c in ((-32, -10, 374.4, 'vidrio', CY), (11, 31, 309.6, 'banda', MA)):
        P_ = rectp(x0, x1, -25, 23); T_ = rectp(x0 + (3 if x0 < 0 else 0), x1 - (0 if x0 < 0 else 3), -20, 14); b.walls('fach_' + m, P_, 20.4, None, h - 64); b.walls('fach_' + m, P_, h - 64, T_, h); b.cover(x0, x1, h - 64, -25, 23); b.corner(P_, 20.4, h - 64, c, 2.4, (2, 3) if x0 < 0 else (1, 2)); b.ring(P_, h - 64, c, 3.); b.roof(x0 + 4, x1 - 4, -18, 12, h, 3); b.mast((x0 + x1) / 2, h, -4, 40, .9)
    for y in (96, 188, 270): b.walls('fach_vidrio', rectp(-10, 11, -10, 6), y, None, y + 10.8); fill(b.me, 'oscuro', Polygon(rectp(-10, 11, -10, 6)), y); b.tube((-10, y - .2, 6), (11, y - .2, 6), (0, 0, 1), 2., AM); b.tube((-10, y - .2, -10), (11, y - .2, -10), (0, 0, -1), 2., AM)
    b.screen('p1', (-21, 120, 23), (0, 0, 1), 19, 38); b.screen('p0', (21, 78, 23), (0, 0, 1), 17, 34); b.screen('p2', (31, 150, -2), (1, 0, 0), 24, 48); b.screen('w0', (0, 13.4, 28), (0, 0, 1), 24, 12); b.pipes(-32, -24, 22, 20.4, 300, -1, 6)
def arcologia(b):
    b.base(rectp(-34, 34, -34, 34), col=AM, lights=3); y = 6.; w = 34.; H_ = (32.4, 36, 32.4, 36, 28.8, 32.4, 28.8, 25.2)
    for k, h in enumerate(H_):
        P_ = rectp(-w, w, -w, w); T_ = rectp(-w + 1.6, w - 1.6, -w + 1.6, w - 1.6); b.walls('fach_' + ('celda', 'panel')[k % 2], P_, y, T_, y + h); y += h; b.ring(T_, y - .6, (AM, MA)[k % 2], 2.6)
        if k < 3: b.cover(-w + 1.6, w - 1.6, y, -w + 1.6, w - 1.6)
        if not b.lod: [b.box('acero', a, a + 1.2, y, y + 2.6, c, c + 1.2) for a in np.arange(-w + 3, w - 4, 7.) for c in (-w + 2.2, w - 3.4)]
        if k < 7: [b.box('acero', *sorted((sx * (w - 6), sx * (w - .4))), y - h, y + 5, *sorted((sz * (w - 6), sz * (w - .4)))) for sx in (-1, 1) for sz in (-1, 1)]
        w -= 3.5
    for a in range(4): n = [(0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0)][a]; b.screen(('w1', 'p2', 'w0', 'p0')[a], (n[0] * 34, 22, n[2] * 34), n, *((38, 19) if a % 2 == 0 else (14, 28)))
    b.pad(0, y + 6, 0, 13); b.box('oscuro', -5, 5, y, y + 5, -5, 5, 'xXzZ'); b.mast(9.5, y, 9.5, 46, .9)
def aguja(b):
    b.base(ngon(8, 33, math.pi / 8), col=CY, lights=3); O_ = lambda k: ngon(8, k, math.pi / 8); Y = ((33, 6, 'panel'), (30, 34.8, 'panel'), (25, 49.2, 'vidrio'), (21, 200.4, 'vidrio'), (17, 301.2, 'vidrio'), (8, 402, None))
    for (a, y0, m), (c, y1, _) in zip(Y, Y[1:]): b.walls('fach_' + m, O_(a), y0, O_(c), y1); b.ring(O_(c), y1, CY, 3.)
    b.cover(-19, 19, 200, -19, 19); b.cover(-22, 22, 34, -22, 22)
    for k in range(0, 8, 2):
        for (a, y0, _), (c, y1, _) in zip(Y[2:], Y[3:]): p, q = O_(a)[k], O_(c)[k]; b.tube((p[0], y0, p[1]), (q[0], y1, q[1]), (p[0], 0, p[1]), 3., CY)
    for y, rad, c in ((322, 27, MA), (346, 22, CY)):                                                # halos held by four arms
        for u, v in ((rad, rad - 3), ): P0, P1 = ngon(24, u), ngon(24, v); b.walls('acero', P0, y, None, y + 2.4, cap=False); b.walls('oscuro', P1, y, None, y + 2.4, cap=False); fill(b.me, 'oscuro', Polygon(P0, [P1]), y + 2.4); fill(b.me, 'oscuro', Polygon(P0, [P1]), y); b.ring(P0, y + 1.2, c, 2.2)
        for a in range(4): c_, s_ = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); beam(b.me, 'acero', tuple(b.P(12 * c_, y - 8, 12 * s_)), tuple(b.P((rad - 2) * c_, y + 1, (rad - 2) * s_)), 1., 1.)
    b.mast(0, 402, 0, 58, 1.6); b.screen('v0', (0, 92, 23.3), (0, 0, 1), 12, 48, 1.6); b.screen('v1', (0, 92, -23.3), (0, 0, -1), 12, 48, 1.6)
def rendija(b):
    b.base(rectp(-31, 31, -24, 24), col=VI, lights=3)
    for x0, x1, h0, h1 in ((-31, -3, 345.6, 302), (3, 31, 288, 338.4)):
        P_ = rectp(x0, x1, -24, 24); b.walls('fach_vidrio' if x0 < 0 else 'fach_panel', P_, 6, None, min(h0, h1)); lo, hi = min(h0, h1), max(h0, h1); xa, xb = (x0, x1) if h0 > h1 else (x1, x0); m = 'fach_vidrio' if x0 < 0 else 'fach_panel'      # the tops are cut on the slant
        for z, n in ((24, 1), (-24, -1)): Q = [b.P(xa, lo, z), b.P(xb, lo, z), b.P(xa, hi, z)]; b.me.quad(m, [Q[0], Q[1], Q[2], Q[2]], V(0, 0, n), V(1, 0, 0), [(0, 0), (1, 0), (0, -(hi - lo) / 57.6), (0, -(hi - lo) / 57.6)])
        n = unit(V((hi - lo) * (1 if xb > xa else -1), abs(xb - xa), 0)); b.me.quad('oscuro', [b.P(xa, hi, -24), b.P(xb, lo, -24), b.P(xb, lo, 24), b.P(xa, hi, 24)], n, V(0, 0, 1), [(0, 0), (1, 0), (1, 1), (0, 1)]); s_ = -1 if xa < xb else 1; b.me.quad(m, [b.P(xa, lo, -24), b.P(xa, lo, 24), b.P(xa, hi, 24), b.P(xa, hi, -24)], V(s_, 0, 0), V(0, 0, 1), [(0, 0), (15 / 8, 0), (15 / 8, -(hi - lo) / 57.6), (0, -(hi - lo) / 57.6)])
        [b.tube((xa, hi, z), (xb, lo, z), (0, 0, n_), 2.4, VI) for z, n_ in ((24, 1), (-24, -1))]; b.cover(x0, x1, lo, -24, 24); b.top = max(b.top, hi)
    b.box('oscuro', -3, 3, 0, 280, -20, 20, 'zZ')
    for z, n in ((20, 1), (-20, -1)): [b.tube((x, 7, z), (x, 280, z), (0, 0, n), 3., VI if x else MA) for x in (-1.6, 0, 1.6)]
    b.screen('p2', (-17, 100, 24), (0, 0, 1), 20, 40); b.screen('w1', (17, 60, 24), (0, 0, 1), 24, 12); b.screen('p0', (31, 130, 0), (1, 0, 0), 22, 44); b.pipes(31, -22, 22, 6, 280, 1, 6); b.pipes(-31, -22, 22, 6, 240, -1, 3); b.mast(-30, 340, 0, 44, .9)
def reactor(b):
    n = 12 if b.lod else 20; b.base(rectp(-32, 32, -32, 32), col=MA, lights=3); b.walls('fach_panel', rectp(-32, 32, -32, 32), 6, None, 20.4); b.cover(-32, 32, 20, -32, 32); b.walls('fach_banda', ngon(n, 24), 20.4, None, 243.6); b.cover(-16.5, 16.5, 243, -16.5, 16.5)
    for y in np.arange(48, 240, 32.): b.ring(ngon(n, 24.1), y, MA if int(y) % 64 else CY, 3.4)
    for sx in (-1, 1):
        for sz in (-1, 1): x, z = sx * 23, sz * 23; P_ = rectp(x - 6, x + 6, z - 6, z + 6); b.walls('fach_panel', P_, 20.4, None, 272.4); b.corner(P_, 20.4, 272, AM, 1.8, (2,) if sx > 0 and sz > 0 else (0,)); b.mast(x, 272.4, z, 22, .6)
    b.walls('fach_vidrio', ngon(n, 24), 243.6, ngon(n, 13), 290.4); b.ring(ngon(n, 13), 290, CY, 3.); b.pad(0, 298, 0, 15); b.box('oscuro', -4, 4, 290, 297, -4, 4, 'xXzZ'); b.screen('w0', (0, 13.4, 32), (0, 0, 1), 26, 13); b.screen('p1', (0, 130, 24), (0, 0, 1), 16, 32, 1.4); b.screen('p0', (0, 130, -24), (0, 0, -1), 16, 32, 1.4)
def cuna(b):
    b.base(rectp(-33, 33, -20, 26), col=AM, lights=3); Y = ((-33, 33, 6.), (-29, 24, 110.4), (-25, 15, 214.8), (-21, -5, 326.4))
    for (a, c, y0), (d, e, y1) in zip(Y, Y[1:]): b.walls('fach_banda', rectp(a, c, -20, 26), y0, rectp(d, e, -20, 26), y1); [b.tube((c, y0, z), (e, y1, z), (0, 0, n), 3., AM) for z, n in ((26, 1), (-20, -1))]; b.tube((a, y0, 26), (d, y1, 26), (0, 0, 1), 3., CY)
    b.cover(-28, 23, 110, -20, 26); b.cover(-24, 14, 214, -20, 26); b.screen('p0', (-6, 90, 26), (0, 0, 1), 26, 52); b.screen('w1', (-10, 30, 26), (0, 0, 1), 30, 15); b.screen('p2', (-31, 60, 3), (-1, 0, 0), 20, 40, 1.8)
    b.box('acero', -20, -6, 326.4, 334, -10, 16); b.mast(-13, 334, 3, 60, 1.2); b.walls('fach_celda', rectp(12, 33, -20, -4), 6, None, 78); b.roof(12, 33, -20, -4, 78, 3)
# ---------------------------------------------------------------- towers and middle-sized buildings, some 30 x 30 m; four of them make a block
def tower(b, h, mat, form, col):
    W_ = 14.5; P_ = rectp(-W_, W_, -13, 13); q = int(b.r.integers(8)); h = round(h / 3.6) * 3.6
    if form == 'recta': b.base(P_, col=col); b.walls('fach_' + mat, P_, 6, None, h); b.corner(P_, 6, h, col, 1.7, (2, 3)); b.roof(-W_, W_, -13, 13, h); b.cover(-W_, W_, h, -13, 13)
    elif form == 'chaflan':
        P_ = [(-W_, -13), (W_ - 7, -13), (W_, -6), (W_, 13), (-W_ + 7, 13), (-W_, 6)]; b.base(P_, col=col); T_ = [(x * .8, z * .8) for x, z in P_]; b.walls('fach_' + mat, P_, 6, None, h * .72); b.walls('fach_' + mat, P_, h * .72, T_, h); b.ring(P_, h * .72, col, 2.4); b.ring(T_, h, col, 2.4); b.roof(-9, 9, -8, 8, h, 3); b.cover(-9, 9, h * .72, -9, 9); b.mast(0, h, 0, 24, .6)
    elif form == 'pilas':
        b.base(P_, col=col); y = 6.; n = 4
        for k in range(n): dx, dz = b.r.uniform(-2.2, 2.2), b.r.uniform(-2, 2); u = 12.5 - k * .7; Q = rectp(dx - u, dx + u, dz - u * .86, dz + u * .86); hh = round((h - 6) / n / 3.6) * 3.6; b.walls('fach_' + mat, Q, y, None, y + hh); fill(b.me, 'oscuro', Polygon([(x + b.ox, z + b.oz) for x, z in Q]), y); b.ring(Q, y + .7, (col + k) % 4, 1.8); y += hh
        b.roof(dx - u, dx + u, dz - u * .86, dz + u * .86, y); b.cover(-9, 9, y - hh, -8, 8); h = y
    elif form == 'ele': b.base(P_, col=col); b.walls('fach_' + mat, rectp(-W_, -1, -13, 13), 6, None, h); b.walls('fach_celda', rectp(-1, W_, -13, 9), 6, None, round(h * .55 / 3.6) * 3.6); b.lid(rectp(-1, W_, 9, 13), 6); b.roof(-W_, -1, -13, 13, h, 3); b.roof(-1, W_, -13, 9, round(h * .55 / 3.6) * 3.6, 3); b.corner(rectp(-W_, -1, -13, 13), 6, h, col, 1.7, (2,)); b.cover(-W_, -1, h, -13, 13)
    elif form == 'aguja': b.base(P_, col=col); T_ = rectp(-6, 6, -6, 6); b.walls('fach_' + mat, P_, 6, rectp(-12, 12, -11, 11), h * .6); b.walls('fach_' + mat, rectp(-12, 12, -11, 11), h * .6, T_, h); [b.ring(rectp(-12, 12, -11, 11), h * .6 - k * 5, col, 2.) for k in range(2)]; b.mast(0, h, 0, 34, .8); b.cover(-12, 12, h * .6, -11, 11)
    elif form == 'baja':                                                                               # market: low, loud and full of signs
        b.base(P_, col=col); b.walls('fach_celda', P_, 6, None, h); b.roof(-W_, W_, -13, 13, h, 7); b.cover(-W_, W_, h, -13, 13)
        for x in (-10, 10): b.box('acero', x - .3, x + .3, h, h + 9, 12, 12.5)
        b.screen(('w0', 'w1')[q % 2], (0, h + 6, 12.6), (0, 0, 1), 24, 12); [b.screen(f's{(q + k) % 8}', (-9.5 + k * 9.5, 9 + (k % 2) * 4.2, 13), (0, 0, 1), 8.6, 3.3) for k in range(3)]
    if form != 'baja':
        s_ = -1 if q % 2 else 1; b.screen(f's{q}', (0, 8.6, 13), (0, 0, 1), 9.6, 3.6)
        if h > 60: b.screen(f'p{q % 3}', (-4 if form == 'ele' else 0, min(h * .42, 60), 13 if form not in ('pilas', 'aguja') else 13.4), (0, 0, 1), 11, 22, .6 if form != 'pilas' else 1.2)
        if form in ('recta', 'ele', 'chaflan') and not b.lod: b.blade(f'v{q % 2}', s_ * W_ if form != 'ele' else -W_, 20, 7 if s_ < 0 else -9, s_ if form != 'ele' else -1, 3.4, 13.6)
        b.pipes(W_ if form == 'recta' else -W_, -12, 12, 6, h * .5 if form == 'ele' else h, 1 if form == 'recta' else -1, 4) if form in ('recta', 'ele') else None
def block4(spec, skip=None):
    def f(b):
        for k, sp in enumerate(spec):
            if sp is None: b.luz.append((14., 14., CY)); continue
            b.ox, b.oz = (-19.3, 19.3, -19.3, 19.3)[k], (-20, -20, 20, 20)[k]; keep = b.me, b.solid, b.occ, b.luz; b.me = Mesh(); b.solid, b.occ, b.luz = [], [], []; ox, oz = b.ox, b.oz; b.ox = b.oz = 0.; tower(b, *sp); m, so, oc, lu = b.me, b.solid, b.occ, b.luz; b.me, b.solid, b.occ, b.luz = keep; t_ = k < 2; g = -1. if t_ else 1.                    # the two at the back look at the street behind
            merge_raw(b.me, m, math.pi if t_ else 0., ox, oz); b.solid += [(min(g * q[0], g * q[1]) + ox, max(g * q[0], g * q[1]) + ox, min(g * q[2], g * q[3]) + oz, max(g * q[2], g * q[3]) + oz) for q in so]; b.occ += [(min(g * q[0], g * q[1]) + ox, max(g * q[0], g * q[1]) + ox, q[2], q[3], min(g * q[4], g * q[5]) + oz, max(g * q[4], g * q[5]) + oz) for q in oc]; b.luz += [(g * q[0] + ox, g * q[1] + oz, q[2]) for q in lu]
        b.ox = b.oz = 0.
        for (i, j), y in (((0, 1), 26.), ((2, 3), 33.)):                                              # covered walkways across the alley
            if spec[i] and spec[j] and min(spec[i][0], spec[j][0]) > y + 10: z = -20 if i == 0 else 20; b.box('acero', -6, 6, y, y + .5, z - 2, z + 2, 'zZYy'); b.box('fach_vidrio' if False else 'oscuro', -6, 6, y + 3.4, y + 3.9, z - 2, z + 2, 'zZYy'); [b.tube((-6, y + 3.6, z + g_ * 2), (6, y + 3.6, z + g_ * 2), (0, 0, g_), 1., CY) for g_ in (-1, 1)]; [b.box('acero', -6, 6, y + 1.2, y + 1.35, z + g_ * 1.9 - .05, z + g_ * 1.9 + .05, 'zZYy') for g_ in (-1, 1)]
    return f
def merge_raw(into, me, yaw, ox, oz):
    c, s_ = math.cos(yaw), math.sin(yaw); M_ = np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]])
    for k, q in me.m.items(): d = into.part(k); b = len(d['p']); d['p'] += list(np.asarray(q['p'], float) @ M_.T + (ox, 0, oz)); d['n'] += list(np.asarray(q['n'], float) @ M_.T); T4 = np.asarray(q['t'], float); d['t'] += [tuple(v) for v in np.concatenate([T4[:, :3] @ M_.T, T4[:, 3:]], 1)]; d['u'] += q['u']; d['i'] += [b + v for v in q['i']]
MEGA = [colmena, helice, gemelas, arcologia, aguja, rendija, reactor, cuna]
TALL = [block4([(170, 'vidrio', 'recta', CY), (118, 'panel', 'pilas', MA), (134, 'banda', 'ele', AM), (196, 'vidrio', 'aguja', VI)]), block4([(142, 'panel', 'ele', MA), (188, 'banda', 'chaflan', CY), (160, 'celda', 'pilas', VI), (104, 'vidrio', 'recta', AM)]),
        block4([(206, 'banda', 'aguja', CY), (96, 'celda', 'recta', MA), (178, 'vidrio', 'chaflan', MA), (126, 'panel', 'recta', CY)]), block4([(112, 'celda', 'pilas', AM), (152, 'vidrio', 'ele', CY), (90, 'panel', 'chaflan', VI), (184, 'banda', 'recta', MA)])]
MID = [block4([(47, 'celda', 'recta', MA), (62, 'panel', 'ele', CY), (17, 'celda', 'baja', AM), (72, 'vidrio', 'recta', CY)]), block4([(58, 'panel', 'pilas', AM), (17, 'celda', 'baja', MA), (68, 'banda', 'recta', VI), (43, 'celda', 'ele', CY)]),
       block4([(20, 'celda', 'baja', CY), (54, 'banda', 'chaflan', MA), (36, 'celda', 'recta', AM), (61, 'panel', 'recta', MA)]), block4([(83, 'vidrio', 'chaflan', CY), (40, 'celda', 'pilas', VI), (50, 'panel', 'ele', MA), (17, 'celda', 'baja', VI)]),
       block4([(32, 'panel', 'recta', CY), (43, 'celda', 'recta', AM), (90, 'banda', 'pilas', CY), (54, 'celda', 'ele', VI)]), block4([(65, 'celda', 'pilas', MA), (36, 'panel', 'recta', AM), (20, 'celda', 'baja', MA), (47, 'vidrio', 'recta', CY)])]
OPEN = [block4([(150, 'vidrio', 'recta', CY), (176, 'banda', 'chaflan', MA), (128, 'panel', 'ele', VI), None])]                 # the corner towards +x +z stays free: the roundabout
KINDS = MEGA + TALL + MID + OPEN; NM, NT, ND = len(MEGA), len(TALL), len(MID); BUILT = []; EK = []
for k, f in enumerate(KINDS):
    L0, L1 = Cyber(300 + k, 0), Cyber(300 + k, 1); f(L0); f(L1); c2[f'EN{k}_NOLOD'] = L0.me; m = L1.me.m.pop('acero', None); L1.me.m.setdefault('oscuro', dict(p=[], n=[], t=[], u=[], i=[])); q_ = L1.me.m['oscuro']; b_ = len(q_['p'])
    if m: [q_[a].extend(m[a]) for a in 'pntu']; q_['i'] += [b_ + v for v in m['i']]
    c2[f'EF{k}_NOLOD'] = L1.me; EK.append(dict(solids=L0.solid, occ=L0.occ, luz=L0.luz, top=round(float(L0.top), 1)))
    print(f'  {f.__name__ if k < NM else ("torres", "medianos", "abierto")[(k >= NM + NT) + (k >= NM + NT + ND)]}: {L0.top:.0f} m, {L0.me.tris()} tris, far {L1.me.tris()}, {len(L0.me.m)} / {len(L1.me.m)} materials')
def lots():
    """which building stands on which block: the highest around the boulevard between the roundabout and the park, lower towards the sea"""
    r_ = np.random.default_rng(12); last = {}; out = []; bag = []
    for j in range(NJ - 1):
        for i in range(NI - 1):
            if kind(i, j) != 'L': continue
            a, b = xr(i); c, d = zr(j); x, z = (a + b) / 2, (c + d) / 2; e = math.hypot((x - 1930) / 1.35, z - 215); near_ = {last.get((i - 1, j)), last.get((i, j - 1)), last.get((i - 1, j - 1)), last.get((i + 1, j - 1))}; yaw = int(r_.integers(4))
            if i in (RI - 1, RI) and j in (RJ - 1, RJ): k = NM + NT + ND; yaw = {(1, 1): 0, (1, -1): 1, (-1, -1): 2, (-1, 1): 3}[(1 if i < RI else -1, 1 if j < RJ else -1)]
            else:
                q = r_.random(); g = 0 if q < (.62 if e < 330 else .30 if e < 520 else .07 if e < 760 else 0) else 1 if q < (.98 if e < 520 else .55 if e < 760 else .10) else 2
                P_ = [v for v in (range(NM), range(NM, NM + NT), range(NM + NT, NM + NT + ND))[g] if v not in near_]; k = int(r_.choice(P_))
                if g == 0: P_ = [v for v in P_ if v not in bag[-5:]] or P_; k = int(r_.choice(P_)); bag.append(k)
            last[(i, j)] = k; out.append([k, round(x, 2), round(z, 2), yaw])
    return out
