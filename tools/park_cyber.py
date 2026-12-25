# The buildings of the second city (exec by park_ciudad2.py, before its kit is written): skyscrapers of 240 to 460 m, towers and middle-sized blocks, outside only.
# One model fills one city block, so a block is one instance: EN<k> whole (pipes, signs, roofs, shop fronts), EF<k> from afar (same outline, same light). Turned by quarters, equal ones are drawn together.
CM2 = {f'fach_{k}': dict(tex=f'fach_{k}.jpg', emisTex=f'fach_{k}_e.jpg', emis=(1, 1, 1), power=0, rough=q, **x) for k, q, x in (('vidrio', .14, dict(ior=1.9)), ('panel', .85, {}), ('banda', .24, dict(ior=1.7)), ('celda', .85, {}))}
CM2.update(hormigon=dict(tex='hormigon.jpg', normal='hormigon_n.jpg', base=(.80, .80, .84), rough=.78), zocalo=dict(tex='zocalo.jpg', emisTex='zocalo_e.jpg', emis=(1, 1, 1), power=0, rough=.82), neon=dict(tex='neon.jpg', emisTex='neon.jpg', base=(.16, .16, .16), emis=(1, 1, 1), power=1, rough=.85), acero=dict(base=(.17, .175, .20), rough=.82, metal=.1), oscuro=dict(base=(.075, .078, .092), rough=.85))
CY, MA, AM, VI = range(4); SIZE['hormigon'] = 4.
KIT = {**{n: (k * 256, 0, 256, 320) for k, n in enumerate(('ramen', 'arcade', 'ropa', 'farma'))}, **{n: (k * 256, 320, 256, 320) for k, n in enumerate(('nox', '404', 'lobby', 'puerta'))}, 'ac': (0, 768, 128, 96), 'maq0': (128, 768, 128, 256), 'maq1': (256, 768, 128, 256), **{n: (384 + k % 4 * 64, 768 + k // 4 * 64, 64, 64) for k, n in enumerate(('piso', 'calido', 'frio', 'violeta', 'verde', 'negro', 'rojo', 'blanco'))}, **{n: (640 + k * 64, 896, 64, 64) for k, n in enumerate(('farol', 'gris', 'vino', 'azul'))}, 'lisa': (384, 896, 256, 128), 'chapa': (0, 706, 1024, 56), 'p07': (640, 768, 192, 128), 'zona3': (832, 768, 192, 128)}
LOCALES = ['ramen', 'arcade', 'ropa', 'farma', 'lobby']; TURNO = [0]                       # premises to walk into (tools/locales)
TONE = dict(ramen='calido', arcade='violeta', ropa='frio', farma='verde')
def rectp(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def ngon(n, rad, a0=0., cx_=0., cz_=0.): return [(cx_ + rad * math.cos(a0 + 2 * math.pi * k / n), cz_ + rad * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]
def spin(P, a, k=1.): c, s = math.cos(a), math.sin(a); return [((x * c - z * s) * k, (x * s + z * c) * k) for x, z in P]
SCREEN = {**{f'p{i}': (i * 256, 0, 256, 512) for i in range(3)}, 'v0': (768, 0, 128, 512), 'v1': (896, 0, 128, 512), 'w0': (0, 512, 512, 256), 'w1': (512, 512, 512, 256), **{f's{i}': (i % 4 * 256, 768 + i // 4 * 96, 256, 96) for i in range(8)}}
class Cyber:
    hole = False                                                                       # far model with its walk-in shops open
    def __init__(s, seed, lod): s.local = None; s.loc = []; s.muros = []; s.me, s.lod, s.r, s.solid, s.occ, s.luz, s.ox, s.oz, s.top = Mesh(), lod, np.random.default_rng(seed), [], [], [], 0., 0., 0.; s.q = np.random.default_rng(seed + 5000)      # q: small things that the far model leaves out, so that both models stay the same building

    def P(s, x, y, z): return V(x + s.ox, y, z + s.oz)
    def walls(s, mat, A_, y0, B_=None, y1=0., cap=True, cell=3.2, fl=3.6, sm=False):
        """the skin of one stage: bottom outline A, top outline B; whole windows on every face"""
        B_ = B_ or A_; n = len(A_); c = np.mean(A_, 0); uo = int(s.r.integers(8)); s.top = max(s.top, y1)
        for k in range(n):
            a, b, d, e = A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]; Q = [s.P(a[0], y0, a[1]), s.P(b[0], y0, b[1]), s.P(d[0], y1, d[1]), s.P(e[0], y1, e[1])]; L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            if L_ < .05: continue
            N_ = np.cross(Q[1] - Q[0], Q[3] - Q[0]); N_ = unit(N_); mid = V((a[0] + b[0]) / 2 - c[0], 0, (a[1] + b[1]) / 2 - c[1]); N_ = N_ if N_ @ mid > 0 else -N_
            m = max(1, round(L_ / cell)); u0 = (uo + k * 3) / 8; u1 = u0 + m / 8; v0 = -round(y0 / fl) / 16; v1 = v0 - (y1 - y0) / fl / 16
            tg = unit(Q[1] - Q[0])
            if N_ @ np.cross(tg, V(0, 1, 0)) < 0: u0, u1 = u1, u0; tg = -tg                     # letters and numbers read the right way round
            s.me.quad(mat, Q, N_, tg, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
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
    # ---- one face of an outline, seen from the street: u runs to the right, d comes out of the wall
    def faces(s, P_):
        n = len(P_); c = np.mean(P_, 0); out = []
        for k in range(n):
            a, b = np.array(P_[k], float), np.array(P_[(k + 1) % n], float); L_ = np.linalg.norm(b - a)
            if L_ < .05: continue
            d = (b - a) / L_; m = V(d[1], 0, -d[0]); m = m if m[0] * ((a + b) / 2 - c)[0] + m[2] * ((a + b) / 2 - c)[1] > 0 else -m; u = np.cross(V(0, 1, 0), m); o = a if u[0] * d[0] + u[2] * d[1] > 0 else b; out.append((V(o[0], 0, o[1]), u, m, float(L_)))
        return out
    def fq(s, f, mat, u0, u1, y0, y1, d, pic=None, rep=None):
        """a flat piece parallel to the wall; pic: a picture of the street atlas"""
        o, u, m, _ = f; Q = [s.P(*(o + u * a + m * d + V(0, y, 0))) for a, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))]
        if pic: x, y, w, h = KIT[pic]; e = 1.5; r_ = 1. if rep is None else rep; UV = [((x + e) / 1024, (y + h - e) / 1024), ((x + (w - e) * r_) / 1024, (y + h - e) / 1024), ((x + (w - e) * r_) / 1024, (y + e) / 1024), ((x + e) / 1024, (y + e) / 1024)]
        else: k = SIZE.get(mat, 2); UV = [(a / k, -y / k) for a, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))]
        s.me.quad(mat, Q, m, u, UV)
    def fs(s, f, mat, A_, B_, N_, pic=None):
        """a piece that joins two lines A_ and B_, each ((u, y, d), (u, y, d)); N_ in (u, y, d)"""
        o, u, m, _ = f; g = lambda p: s.P(*(o + u * p[0] + m * p[2] + V(0, p[1], 0))); Q = [g(A_[0]), g(A_[1]), g(B_[1]), g(B_[0])]; N = u * N_[0] + V(0, N_[1], 0) + m * N_[2]; l1, l2 = np.linalg.norm(Q[1] - Q[0]), np.linalg.norm(Q[3] - Q[0])
        if pic: x, y, w, h = KIT[pic]; UV = [((x + w * .3) / 1024, (y + h * .3) / 1024), ((x + w * .7) / 1024, (y + h * .3) / 1024), ((x + w * .7) / 1024, (y + h * .7) / 1024), ((x + w * .3) / 1024, (y + h * .7) / 1024)]
        else: k = SIZE.get(mat, 2); UV = [(0, 0), (l1 / k, 0), (l1 / k, l2 / k), (0, l2 / k)]
        s.me.quad(mat, Q, N, unit(Q[1] - Q[0]), UV)
    def fb(s, f, mat, u0, u1, y0, y1, d0, d1, which='fudlr', pic=None):
        """a box on the wall: front, under, over (d for the top), left, right"""
        if 'f' in which: s.fq(f, mat, u0, u1, y0, y1, d1, pic)
        if 'u' in which: s.fs(f, mat, ((u0, y0, d0), (u1, y0, d0)), ((u0, y0, d1), (u1, y0, d1)), (0, -1, 0), pic and 'negro')
        if 'd' in which: s.fs(f, mat, ((u0, y1, d0), (u1, y1, d0)), ((u0, y1, d1), (u1, y1, d1)), (0, 1, 0), pic and 'negro')
        if 'l' in which: s.fs(f, mat, ((u0, y0, d0), (u0, y1, d0)), ((u0, y0, d1), (u0, y1, d1)), (-1, 0, 0), pic and 'negro')
        if 'r' in which: s.fs(f, mat, ((u1, y0, d0), (u1, y1, d0)), ((u1, y0, d1), (u1, y1, d1)), (1, 0, 0), pic and 'negro')
    def ftube(s, f, u0, u1, y, d, w, col, up=False):
        o, u, m, _ = f; n = V(0, 1, 0) * (-1 if up else 0) + m * (0 if up else 1); a, b = o + u * u0 + m * d + V(0, y, 0), o + u * u1 + m * d + V(0, y, 0); s.tube(tuple(a), tuple(b), tuple(n), w, col)
    def modulo(s, f, a, b, kind_, q, H_=4.35):
        """one shop, shutter or door between two columns"""
        dp = -1.15 if kind_ in TONE else -.24; shop = kind_ in TONE; y0 = .42 if shop else 0.; s.fq(f, 'zocalo', a, b, y0, H_, dp, kind_)
        sw = TONE.get(kind_, 'piso'); mt = 'zocalo'
        s.fs(f, mt, ((a, y0, dp), (a, H_, dp)), ((a, y0, 0), (a, H_, 0)), (1, 0, 0), sw); s.fs(f, mt, ((b, y0, dp), (b, H_, dp)), ((b, y0, 0), (b, H_, 0)), (-1, 0, 0), sw); s.fs(f, mt, ((a, H_, dp), (b, H_, dp)), ((a, H_, 0), (b, H_, 0)), (0, -1, 0), 'blanco' if shop else 'negro')
        if shop: s.fs(f, mt, ((a, y0, dp), (b, y0, dp)), ((a, y0, 0), (b, y0, 0)), (0, 1, 0), 'piso'); s.fq(f, 'hormigon', a, b, 0, y0, 0); s.fb(f, 'acero', a, b, y0, y0 + .07, 0, .06, 'fud'); m_ = a + (b - a) * (.5 if kind_ != 'ropa' else .34); s.fb(f, 'acero', m_ - .035, m_ + .035, y0, H_, -.05, .02, 'flr'); s.fb(f, 'acero', a, b, 3.32, 3.39, -.05, .02, 'fud')
    def base(s, P_, h=6., col=CY, lights=1):
        """street level: columns of dark concrete, shops one can look into, shutters and doors set back, a canopy with neon on its edges, signs in boxes"""
        X_, Z_ = [p[0] for p in P_], [p[1] for p in P_]; ot = MA if col != MA else CY; q = np.random.default_rng(int(abs(s.ox) * 7 + abs(s.oz) * 13 + s.r.integers(1 << 20))); D_, H_ = .0, 4.35
        for f in s.faces(P_):
            L_ = f[3]; n = max(1, round(L_ / 4.3)); w = L_ / n; bag = []
            for k in range(n):
                if not bag: bag = [str(v) for v in q.permutation(['ramen', 'lisa', 'arcade', 'ropa', 'puerta', 'farma', 'lisa', 'lobby', str(q.choice(['nox', '404', 'lisa', 'ropa', 'ramen']))])]
                kind_ = bag.pop(); a, b = k * w + .38, (k + 1) * w - .38; shop = kind_ in TONE; front = s.local and f[2][2] > .9 and n == 7 and k in (2, 3, 4)
                if front:                                                                        # a shop one can walk into: nothing here but the hole (its closed version is TAPA<k>, tools/locales)
                    if s.lod and not s.hole: s.fq(f, 'zocalo', a, b, 0, H_, 0, s.local)
                    continue
                if s.lod: s.fq(f, 'zocalo', a, b, 0, H_, 0, kind_); continue
                s.modulo(f, a, b, kind_, q, H_)
                if q.random() < .22 and not shop: g_ = a + .5; s.fb(f, 'zocalo', g_, g_ + 1.05, 0, 2.1, 0, .75, 'fdlr', f'maq{int(q.integers(2))}')
            if s.lod: s.fq(f, 'oscuro', 0, L_, H_, h, 0); [s.fq(f, 'oscuro', max(0, k * w - .38), min(L_, k * w + .38), 0, H_, 0) for k in range(n + 1) if not (s.hole and s.local and f[2][2] > .9 and n == 7 and k in (3, 4))]; s.fb(f, 'oscuro', -.5, L_ + .5, 4.6, 5.1, 0, .55, 'fud'); s.ftube(f, -.5, L_ + .5, 4.62, .56, 1.0, col); continue
            for k in range(n + 1):
                if s.local and f[2][2] > .9 and n == 7 and k in (3, 4): continue
                u0, u1 = max(0., k * w - .38), min(L_, k * w + .38); u0, u1 = (u0 - (.18 if k == 0 else 0), u1 + (.18 if k == n else 0)); s.fb(f, 'hormigon', u0, u1, 0, H_ + .1, -.02, .18, 'flr'); s.fb(f, 'hormigon', u0 - .06, u1 + .06, 0, .35, .1, .26, 'fdlr')
            s.fq(f, 'hormigon', 0, L_, H_, h, 0); s.fb(f, 'oscuro', -.55, L_ + .55, 4.62, 5.08, 0, .58, 'fud'); s.ftube(f, -.55, L_ + .55, 4.64, .60, .62, col); s.ftube(f, -.55, L_ + .55, 5.06, .60, .42, ot); s.ftube(f, 0, L_, 4.60, .34, .5, col, True)
            for k in range(n):
                if q.random() < .42 and w > 3.5: c_ = (k + .5) * w; s.sign(f, f's{int(q.integers(8))}', c_, 5.78, 3.5, 1.32, .62)
            for k in range(1, n, 3):
                if q.random() < .75: s.hang(f, f'v{int(q.integers(2))}', k * w, 9.4, 1.25, 5.0)
        s.solid.append((min(X_) + s.ox, max(X_) + s.ox, min(Z_) + s.oz, max(Z_) + s.oz)); zf = max(Z_); x0, x1, z0, z1 = min(X_), max(X_), min(Z_), max(Z_)
        s.muros += [(x0, -5.95, z0, z1), (5.95, x1, z0, z1), (-5.95, 5.95, z0, z1 - 10.95)] if s.local else [(x0, x1, z0, z1)]
        if s.local: s.loc.append((0., z1, 0, LOCALES.index(s.local)))
        for k in range(lights): s.luz.append((float(np.mean(X_) + s.ox + (k - (lights - 1) / 2) * 22), float(zf + s.oz + 10.), col if k % 2 == 0 else (col + 1) % 4))
    def uvs(s, name): x, y, a, b = SCREEN[name]; e = .5; return [((x + e) / 1024, (y + b - e) / 1024), ((x + a - e) / 1024, (y + b - e) / 1024), ((x + a - e) / 1024, (y + e) / 1024), ((x + e) / 1024, (y + e) / 1024)]
    def sign(s, f, name, c, y, w, h, d=.30):
        """a lit sign in a box that stands out of the wall"""
        o, u, m, _ = f; s.fb(f, 'oscuro', c - w / 2 - .09, c + w / 2 + .09, y - h / 2 - .09, y + h / 2 + .09, max(0, d - .3), d, 'fudlr'); Q = [s.P(*(o + u * a + m * (d + .02) + V(0, b, 0))) for a, b in ((c - w / 2, y - h / 2), (c + w / 2, y - h / 2), (c + w / 2, y + h / 2), (c - w / 2, y + h / 2))]; s.me.quad('neon', Q, m, u, s.uvs(name))
    def hang(s, f, name, c, y, w, h):
        """a tall sign that sticks out of the wall, read from both ends of the street"""
        o, u, m, _ = f; g = lambda a, b, d: s.P(*(o + u * a + m * d + V(0, b, 0))); d0 = .45; t_ = .13
        for sg in (-1, 1): e = (d0, d0 + w) if sg < 0 else (d0 + w, d0); Q = [g(c + sg * t_, y - h / 2, e[0]), g(c + sg * t_, y - h / 2, e[1]), g(c + sg * t_, y + h / 2, e[1]), g(c + sg * t_, y + h / 2, e[0])]; k_ = 1 if np.dot(np.cross(V(0, 1, 0), u * sg), Q[1] - Q[0]) > 0 else -1; Q = Q if k_ > 0 else [Q[1], Q[0], Q[3], Q[2]]; s.me.quad('neon', Q, u * sg, unit(Q[1] - Q[0]), s.uvs(name))
        s.fb(f, 'oscuro', c - t_ + .01, c + t_ - .01, y - h / 2 - .05, y + h / 2 + .05, d0 - .05, d0 + w + .05, 'fudlr'); [s.fb(f, 'acero', c - .05, c + .05, y + b, y + b + .1, 0, d0, 'udlr') for b in (-h * .36, h * .36)]
    def relief(s, P_, y0, n, cell=3.2, fl=3.6, mat='hormigon', alt=1, clutter=.0):
        """the first storeys above the shops: ledges and piers in front of the windows, so that they lie deep in the wall; air conditioners on some"""
        if s.lod: return
        q = np.random.default_rng(int(y0 * 10 + abs(P_[0][0]) * 7 + s.r.integers(1 << 20)))
        for f in s.faces(P_):
            m = max(1, round(f[3] / cell)); w = f[3] / m; y1 = y0 + n * fl
            for k in range(0, m + 1, alt): u0, u1 = max(0., k * w - .26), min(f[3], k * w + .26); s.fb(f, mat, u0, u1, y0, y1, 0, .26, 'flr')
            for k in range(n + 1): s.fb(f, mat, -.34, f[3] + .34, y0 + k * fl - .16, y0 + k * fl + .16, 0, .38, 'fud')
            for k in range(m):
                for j in range(n):
                    if q.random() < clutter: a = k * w + .5; y = y0 + j * fl + .22; s.fb(f, 'zocalo', a, a + 1.15, y, y + .84, .1, .62, 'fudlr', 'ac')
    def fins(s, P_, y0, y1, cell=3.2, every=2, d=.55, w=.34, mat='oscuro'):
        """ribs that run up a tower without a break"""
        for f in s.faces(P_):
            m = max(1, round(f[3] / cell)); g = f[3] / m
            for k in range(0, m + 1, every * (2 if s.lod else 1)): u0, u1 = max(0., k * g - w / 2), min(f[3], k * g + w / 2); s.fb(f, mat, u0, u1, y0, y1, 0, d * (1.4 if s.lod else 1), 'flr')
    def tecnico(s, P_, y, h=3.6, d=.20):
        """a storey of machines: louvres, dark, a few weak lamps"""
        for f in s.faces(P_):
            o, u, m, L_ = f; n = max(1, round(L_ / 14.4 * 4)) / 4; Q = [s.P(*(o + u * a + m * (d + (.5 if s.lod else 0)) + V(0, b, 0))) for a, b in ((-d, y), (L_ + d, y), (L_ + d, y + h), (-d, y + h))]; s.me.quad('zocalo', Q, m, u, [(0, 703 / 1024), (n, 703 / 1024), (n, 641 / 1024), (0, 641 / 1024)])
            if not s.lod: [s.fb(f, 'oscuro', -d - .3, L_ + d + .3, y + b, y + b + .3, 0, d + .35, 'fud') for b in (-.3, h)]
    def torre(s, mat, P_, y0, y1, T_=None, every=2, step=39.6, ribs=True, cap=True):
        """a stage of a tower: windows, ribs, a storey of machines every eleven"""
        s.walls('fach_' + mat, P_, y0, T_, y1, cap=cap); straight = T_ is None or np.allclose(P_, T_)
        if not straight: return
        a = max(y0, 16.8); ys = [v for v in np.arange(y0 + step, y1 - 8, step)]
        if ribs: s.fins(P_, a, y1, every=every)
        for y in ys: s.tecnico(P_, y, d=.60 if ribs else .2)
    def fuego(s, f, c, y0, n, fl=3.6):
        """a fire escape: landings, rails and flights"""
        if s.lod: return
        for k in range(n):
            y = y0 + k * fl; s.fb(f, 'acero', c - 2., c + 2., y, y + .10, 0, 1.25, 'fudlr'); [s.fb(f, 'acero', c - 2., c + 2., y + b, y + b + .06, 1.20, 1.25, 'fud') for b in (.55, 1.05)]; [s.fb(f, 'acero', c + a - .03, c + a + .03, y, y + 1.05, 1.19, 1.25, 'flr') for a in (-1.97, 0, 1.97)]
            if k < n - 1: o, u, m, _ = f; g = lambda a, b, d: tuple(s.P(*(o + u * (c + a) + m * d + V(0, b, 0)))); z = 1 if k % 2 else -1; beam(s.me, 'acero', g(-1.5 * z, y, .85), g(1.5 * z, y + fl, .85), .55, .08)
    def cover(s, x0, x1, y1, z0, z1): s.occ.append((x0 + s.ox + .6, x1 + s.ox - .6, 5.2, y1 - 1., z0 + s.oz + .6, z1 + s.oz - .6))
    def mast(s, x, y, z, h, w=.5): beam(s.me, 'acero', tuple(s.P(x, y, z)), tuple(s.P(x, y + h, z)), w, w); s.tip(x, y + h, z)
    def tip(s, x, y, z): v = 864 / 1024; p = s.P(x, y, z); [s.me.quad('zocalo', [p + a * -.5 + V(0, -.5, 0), p + a * .5 + V(0, -.5, 0), p + a * .5 + V(0, .5, 0), p + a * -.5 + V(0, .5, 0)], n, a, [(.53, v)] * 4) for a, n in ((V(1, 0, 0), V(0, 0, 1)), (V(-1, 0, 0), V(0, 0, -1)), (V(0, 0, -1), V(1, 0, 0)), (V(0, 0, 1), V(-1, 0, 0)))]; s.top = max(s.top, y)
    def roof(s, x0, x1, z0, z1, y, many=5):
        if s.lod: s.box('oscuro', x0 + (x1 - x0) * .3, x0 + (x1 - x0) * .65, y, y + 3.4, z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .7); return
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
        P_ = rectp(x0, x1, z0, z1); b.torre(m, P_, y, y + h, every=3); b.relief(P_, y, 3, mat='hormigon') if k == 0 else None; b.cover(x0, x1, y + h, z0, z1) if k < 2 else None; b.ring(P_, y + .8, (MA, CY, MA, VI, CY)[k], 3.); b.lid(P_, y + .01, 'oscuro') if False else fill(b.me, 'oscuro', Polygon(P_), y); y += h
        if k: b.screen(('p0', 'p1', 'p2', 'p1')[k - 1], ((x0 + x1) / 2 + 6, y - h * .5, z1), (0, 0, 1), 20, 40); b.pipes(x0, z0, z1, y - h, y, -1, 5)
    b.corner(rectp(-14, 24, -24, 14), y - 57.6, y, VI, 2.4); b.roof(-14, 24, -24, 14, y, 8); b.mast(4, y, -4, 48, 1.1); b.mast(12, y, -10, 26, .6)
def helice(b):
    b.base(rectp(-31, 31, -31, 31), col=CY, lights=3); b.walls('fach_banda', rectp(-31, 31, -31, 31), 6, None, 27.6); b.relief(rectp(-31, 31, -31, 31), 6, 5, alt=2, mat='acero'); b.cover(-31, 31, 27.6, -31, 31); b.roof(-31, 31, -31, 31, 27.6, 9)
    n = 12 if b.lod else 24; h = 306.; S_ = [(-19, -12), (-12, -19), (12, -19), (19, -12), (19, 12), (12, 19), (-12, 19), (-19, 12)]; f = lambda t: spin(S_, 2.4 * t, 1 - .34 * t ** 1.5)
    for k in range(n): b.walls('fach_vidrio', f(k / n), 27.6 + h * k / n, f((k + 1) / n), 27.6 + h * (k + 1) / n, cap=k == n - 1)
    for c in range(4):
        for k in range(n):
            a, d = f(k / n)[c * 2], f((k + 1) / n)[c * 2]; m = V(a[0], 0, a[1]); b.tube((a[0], 27.6 + h * k / n, a[1]), (d[0], 27.6 + h * (k + 1) / n, d[1]), tuple(m), 2.6, CY if c % 2 else MA)
    b.cover(-13, 13, 200, -13, 13); b.mast(0, 27.6 + h, 0, 58, 1.3); b.ring(ngon(8, 13.4), 27.6 + h + 1, CY, 2.4); b.screen('w1', (0, 17, 31), (0, 0, 1), 34, 17); b.screen('w0', (31, 17, 4), (1, 0, 0), 34, 17)
def gemelas(b):
    b.base(rectp(-33, 33, -28, 28), col=VI, lights=3); b.walls('fach_panel', rectp(-33, 33, -28, 28), 6, None, 20.4); b.relief(rectp(-33, 33, -28, 28), 6, 3); b.cover(-33, 33, 20.4, -28, 28)
    for x0, x1, h, m, c in ((-32, -10, 374.4, 'vidrio', CY), (11, 31, 309.6, 'banda', MA)):
        P_ = rectp(x0, x1, -25, 23); T_ = rectp(x0 + (3 if x0 < 0 else 0), x1 - (0 if x0 < 0 else 3), -20, 14); b.torre(m, P_, 20.4, h - 64); b.walls('fach_' + m, P_, h - 64, T_, h); b.cover(x0, x1, h - 64, -25, 23); b.corner(P_, 20.4, h - 64, c, 2.4, (2, 3) if x0 < 0 else (1, 2)); b.ring(P_, h - 64, c, 3.); b.roof(x0 + 4, x1 - 4, -18, 12, h, 3); b.mast((x0 + x1) / 2, h, -4, 40, .9)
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
        P_ = rectp(x0, x1, -24, 24); b.relief(P_, 6, 3, mat='acero' if x0 < 0 else 'hormigon'); b.torre('vidrio' if x0 < 0 else 'panel', P_, 6, min(h0, h1), every=3); lo, hi = min(h0, h1), max(h0, h1); xa, xb = (x0, x1) if h0 > h1 else (x1, x0); m = 'fach_vidrio' if x0 < 0 else 'fach_panel'      # the tops are cut on the slant
        for z, n in ((24, 1), (-24, -1)): Q = [b.P(xa, lo, z), b.P(xb, lo, z), b.P(xa, hi, z)]; b.me.quad(m, [Q[0], Q[1], Q[2], Q[2]], V(0, 0, n), V(1, 0, 0), [(0, 0), (1, 0), (0, -(hi - lo) / 57.6), (0, -(hi - lo) / 57.6)])
        n = unit(V((hi - lo) * (1 if xb > xa else -1), abs(xb - xa), 0)); b.me.quad('oscuro', [b.P(xa, hi, -24), b.P(xb, lo, -24), b.P(xb, lo, 24), b.P(xa, hi, 24)], n, V(0, 0, 1), [(0, 0), (1, 0), (1, 1), (0, 1)]); s_ = -1 if xa < xb else 1; b.me.quad(m, [b.P(xa, lo, -24), b.P(xa, lo, 24), b.P(xa, hi, 24), b.P(xa, hi, -24)], V(s_, 0, 0), V(0, 0, 1), [(0, 0), (15 / 8, 0), (15 / 8, -(hi - lo) / 57.6), (0, -(hi - lo) / 57.6)])
        [b.tube((xa, hi, z), (xb, lo, z), (0, 0, n_), 2.4, VI) for z, n_ in ((24, 1), (-24, -1))]; b.cover(x0, x1, lo, -24, 24); b.top = max(b.top, hi)
    b.box('oscuro', -3, 3, 0, 280, -20, 20, 'zZ')
    for z, n in ((20, 1), (-20, -1)): [b.tube((x, 7, z), (x, 280, z), (0, 0, n), 3., VI if x else MA) for x in (-1.6, 0, 1.6)]
    b.screen('p2', (-17, 100, 24), (0, 0, 1), 20, 40); b.screen('w1', (17, 60, 24), (0, 0, 1), 24, 12); b.screen('p0', (31, 130, 0), (1, 0, 0), 22, 44); b.pipes(31, -22, 22, 6, 280, 1, 6); b.pipes(-31, -22, 22, 6, 240, -1, 3); b.mast(-30, 340, 0, 44, .9)
def reactor(b):
    n = 12 if b.lod else 20; b.base(rectp(-32, 32, -32, 32), col=MA, lights=3); b.walls('fach_panel', rectp(-32, 32, -32, 32), 6, None, 20.4); b.relief(rectp(-32, 32, -32, 32), 6, 3); b.cover(-32, 32, 20, -32, 32); b.walls('fach_banda', ngon(n, 24), 20.4, None, 243.6); b.cover(-16.5, 16.5, 243, -16.5, 16.5)
    for y in np.arange(48, 240, 32.): b.ring(ngon(n, 24.1), y, MA if int(y) % 64 else CY, 3.4)
    for sx in (-1, 1):
        for sz in (-1, 1): x, z = sx * 23, sz * 23; P_ = rectp(x - 6, x + 6, z - 6, z + 6); b.torre('panel', P_, 20.4, 272.4); b.corner(P_, 20.4, 272, AM, 1.8, (2,) if sx > 0 and sz > 0 else (0,)); b.mast(x, 272.4, z, 22, .6)
    b.walls('fach_vidrio', ngon(n, 24), 243.6, ngon(n, 13), 290.4); b.ring(ngon(n, 13), 290, CY, 3.); b.pad(0, 298, 0, 15); b.box('oscuro', -4, 4, 290, 297, -4, 4, 'xXzZ'); b.screen('w0', (0, 13.4, 32), (0, 0, 1), 26, 13); b.screen('p1', (0, 130, 24), (0, 0, 1), 16, 32, 1.4); b.screen('p0', (0, 130, -24), (0, 0, -1), 16, 32, 1.4)
def cuna(b):
    b.base(rectp(-33, 33, -20, 26), col=AM, lights=3); Y = ((-33, 33, 6.), (-29, 24, 110.4), (-25, 15, 214.8), (-21, -5, 326.4))
    for (a, c, y0), (d, e, y1) in zip(Y, Y[1:]): b.walls('fach_banda', rectp(a, c, -20, 26), y0, rectp(d, e, -20, 26), y1); [b.tube((c, y0, z), (e, y1, z), (0, 0, n), 3., AM) for z, n in ((26, 1), (-20, -1))]; b.tube((a, y0, 26), (d, y1, 26), (0, 0, 1), 3., CY)
    b.cover(-28, 23, 110, -20, 26); b.cover(-24, 14, 214, -20, 26); b.screen('p0', (-6, 90, 26), (0, 0, 1), 26, 52); b.screen('w1', (-10, 30, 26), (0, 0, 1), 30, 15); b.screen('p2', (-31, 60, 3), (-1, 0, 0), 20, 40, 1.8)
    b.box('acero', -20, -6, 326.4, 334, -10, 16); b.mast(-13, 334, 3, 60, 1.2); b.walls('fach_celda', rectp(12, 33, -20, -4), 6, None, 78); b.roof(12, 33, -20, -4, 78, 3)
# ---------------------------------------------------------------- towers and middle-sized buildings, some 30 x 30 m; four of them make a block
def tower(b, h, mat, form, col):
    W_ = 14.5; P_ = rectp(-W_, W_, -13, 13); q = int(b.r.integers(8)); h = round(h / 3.6) * 3.6
    lowrise = h < 60; ac = .22 if mat in ('celda', 'panel') and lowrise else .0; stone = 'hormigon' if mat in ('celda', 'panel') else 'acero'; up = min(3, int((h - 10) // 3.6))
    if form == 'recta':
        b.base(P_, col=col); b.relief(P_, 6, up, mat=stone, clutter=ac); f0 = b.faces(P_)
        if lowrise: b.walls('fach_' + mat, P_, 6, None, h); b.relief(P_, 6 + up * 3.6, max(0, int((h - 6) / 3.6) - up), alt=3, mat='oscuro', clutter=ac * .6); b.corner(P_, 6, h, col, 1.3, (2, 3)); b.roof(-W_, W_, -13, 13, h); b.cover(-W_, W_, h, -13, 13); b.fuego(f0[3], 13, 9.6, max(2, int((h - 10) / 3.6)))
        else:
            y = 6.; H_ = [round(h * k / 3.6) * 3.6 for k in (.50, .80, 1.)]; w = W_; z = 13.
            for k, t_ in enumerate(H_):
                Q = rectp(-w, w, -z, z); b.torre(mat, Q, y, t_); b.corner(Q, max(y, 16.8), t_, col, 1.3, (2, 3)); b.ring(Q, t_ - .4, col, 1.4) if k < 2 else None; b.cover(-w, w, t_, -z, z) if k == 0 else None; y = t_; w -= 2.4; z -= 2.2
                if k < 2 and not b.lod: [b.box('oscuro', sx * (w + 1.3) - .5, sx * (w + 1.3) + .5, y, y + 1.6, c, c + 1.4) for sx in (-1, 1) for c in (-6, 3)]
            b.roof(-w - 2.4 + .1, w + 2.4 - .1, -z - 2.2 + .1, z + 2.2 - .1, h, 4); b.box('hormigon', -3.5, 3.5, h, h + 6, -3, 3); b.mast(0, h + 6, 0, 16, .4)
    elif form == 'chaflan':
        P_ = [(-W_, -13), (W_ - 7, -13), (W_, -6), (W_, 13), (-W_ + 7, 13), (-W_, 6)]; b.base(P_, col=col); b.relief(P_, 6, 3, mat=stone); T_ = [(x * .8, z * .8) for x, z in P_]; b.torre(mat, P_, 6, h * .72); b.walls('fach_' + mat, P_, h * .72, T_, h); b.ring(P_, h * .72, col, 2.4); b.ring(T_, h, col, 2.4); b.roof(-9, 9, -8, 8, h, 3); b.cover(-9, 9, h * .72, -9, 9); b.mast(0, h, 0, 24, .6)
    elif form == 'pilas':
        b.base(P_, col=col); y = 6.; n = 4
        for k in range(n): dx, dz = b.r.uniform(-2.2, 2.2), b.r.uniform(-2, 2); u = 12.5 - k * .7; Q = rectp(dx - u, dx + u, dz - u * .86, dz + u * .86); hh = round((h - 6) / n / 3.6) * 3.6; b.walls('fach_' + mat, Q, y, None, y + hh); fill(b.me, 'oscuro', Polygon([(x + b.ox, z + b.oz) for x, z in Q]), y); b.ring(Q, y + .7, (col + k) % 4, 1.8); y += hh
        b.roof(dx - u, dx + u, dz - u * .86, dz + u * .86, y); b.cover(-9, 9, y - hh, -8, 8); h = y
    elif form == 'ele': b.base(P_, col=col); b.relief(rectp(-W_, -1, -13, 13), 6, 3, mat=stone); b.relief(rectp(-1, W_, -13, 9), 6, 3, clutter=.25); b.torre(mat, rectp(-W_, -1, -13, 13), 6, h); b.walls('fach_celda', rectp(-1, W_, -13, 9), 6, None, round(h * .55 / 3.6) * 3.6); b.lid(rectp(-1, W_, 9, 13), 6); b.roof(-W_, -1, -13, 13, h, 3); b.roof(-1, W_, -13, 9, round(h * .55 / 3.6) * 3.6, 3); b.corner(rectp(-W_, -1, -13, 13), 6, h, col, 1.7, (2,)); b.cover(-W_, -1, h, -13, 13)
    elif form == 'aguja': b.base(P_, col=col); T_ = rectp(-6, 6, -6, 6); b.walls('fach_' + mat, P_, 6, rectp(-12, 12, -11, 11), h * .6); b.walls('fach_' + mat, rectp(-12, 12, -11, 11), h * .6, T_, h); [b.ring(rectp(-12, 12, -11, 11), h * .6 - k * 5, col, 2.) for k in range(2)]; b.mast(0, h, 0, 34, .8); b.cover(-12, 12, h * .6, -11, 11)
    elif form == 'baja':                                                                               # market: low, loud and full of signs
        b.base(P_, col=col); b.walls('fach_celda', P_, 6, None, h); b.relief(P_, 6, max(1, int((h - 6) / 3.6)), clutter=.35); b.roof(-W_, W_, -13, 13, h, 7); b.cover(-W_, W_, h, -13, 13)
        for x in (-10, 10): b.box('acero', x - .3, x + .3, h, h + 9, 12, 12.5)
        b.screen(('w0', 'w1')[q % 2], (0, h + 6, 12.6), (0, 0, 1), 24, 12); [b.screen(f's{(q + k) % 8}', (-9.5 + k * 9.5, 9 + (k % 2) * 4.2, 13), (0, 0, 1), 8.6, 3.3) for k in range(3)]
    if form != 'baja':
        s_ = -1 if q % 2 else 1
        if h > 60: b.screen(f'p{q % 3}', (-4 if form == 'ele' else 0, min(h * .42, 60), 13 if form not in ('pilas', 'aguja') else 13.4), (0, 0, 1), 11, 22, .6 if form != 'pilas' else 1.2)
        if form in ('recta', 'ele', 'chaflan') and not b.lod: b.blade(f'v{q % 2}', s_ * W_ if form != 'ele' else -W_, 20, 7 if s_ < 0 else -9, s_ if form != 'ele' else -1, 3.4, 13.6)
        b.pipes(W_ if form == 'recta' else -W_, -12, 12, 6, h * .5 if form == 'ele' else h, 1 if form == 'recta' else -1, 4) if form in ('recta', 'ele') else None
def block4(spec, skip=None):
    def f(b):
        for k, sp in enumerate(spec):
            if sp is None: b.luz.append((14., 14., CY)); continue
            b.ox, b.oz = (-19.3, 19.3, -19.3, 19.3)[k], (-20, -20, 20, 20)[k]; keep = b.me, b.solid, b.occ, b.luz, b.loc, b.muros; b.me = Mesh(); b.solid, b.occ, b.luz, b.loc, b.muros = [], [], [], [], []; ox, oz = b.ox, b.oz; b.ox = b.oz = 0.; b.local = None if sp[2] == 'chaflan' else LOCALES[(b.first + k * 2) % 5]; tower(b, *sp); b.local = None; lo_, mu = b.loc, b.muros; m, so, oc, lu = b.me, b.solid, b.occ, b.luz; b.me, b.solid, b.occ, b.luz, b.loc, b.muros = keep; t_ = k < 2; g = -1. if t_ else 1.                    # the two at the back look at the street behind
            b.loc += [(g * q[0] + ox, g * q[1] + oz, 2 if t_ else 0, q[3]) for q in lo_]; b.muros += [(min(g * q[0], g * q[1]) + ox, max(g * q[0], g * q[1]) + ox, min(g * q[2], g * q[3]) + oz, max(g * q[2], g * q[3]) + oz) for q in mu]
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
    L0, L1 = Cyber(300 + k, 0), Cyber(300 + k, 1); L0.first = L1.first = k; f(L0); f(L1); c2[f'EN{k}_NOLOD'] = L0.me; m = L1.me.m.pop('acero', None); L1.me.m.setdefault('oscuro', dict(p=[], n=[], t=[], u=[], i=[])); q_ = L1.me.m['oscuro']; b_ = len(q_['p'])
    if m: [q_[a].extend(m[a]) for a in 'pntu']; q_['i'] += [b_ + v for v in m['i']]
    if L0.loc:                                                                                       # the same with its shops open, for the 200 m around the player
        L2_ = Cyber(300 + k, 1); L2_.first = k; Cyber.hole = True; f(L2_); Cyber.hole = False; m = L2_.me.m.pop('acero', None); L2_.me.m.setdefault('oscuro', dict(p=[], n=[], t=[], u=[], i=[])); q_ = L2_.me.m['oscuro']; b_ = len(q_['p'])
        if m: [q_[a].extend(m[a]) for a in 'pntu']; q_['i'] += [b_ + v for v in m['i']]
        c2[f'EH{k}_NOLOD'] = L2_.me
    c2[f'EF{k}_NOLOD'] = L1.me; EK.append(dict(solids=L0.solid, occ=L0.occ, luz=L0.luz, muros=L0.muros, loc=L0.loc, top=round(float(L0.top), 1)))
    print(f'  {f.__name__ if k < NM else ("torres", "medianos", "abierto")[(k >= NM + NT) + (k >= NM + NT + ND)]}: {L0.top:.0f} m, {L0.me.tris()} tris, far {L1.me.tris()}, {len(L0.me.m)} / {len(L1.me.m)} materials')
for k, n in enumerate(LOCALES):                                                                   # the closed front of each kind of premises, for whoever is not next to it
    t = Cyber(900 + k, 0); f = t.faces(rectp(-6.215, 6.215, -20., 0.)); f = next(v for v in f if v[2][2] > .9); [t.modulo(f, j * 4.143 + .38, (j + 1) * 4.143 - .38, n, t.r) for j in range(3)]
    for j in (1, 2): t.fb(f, 'hormigon', j * 4.143 - .38, j * 4.143 + .38, 0, 4.45, -.02, .18, 'flr'); t.fb(f, 'hormigon', j * 4.143 - .44, j * 4.143 + .44, 0, .35, .1, .26, 'fdlr')
    c2[f'TAPA{k}_NOLOD'] = t.me
print('premises', sum(len(e['loc']) for e in EK), [len(e['loc']) for e in EK])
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
