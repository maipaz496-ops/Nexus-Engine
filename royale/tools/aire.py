"""What flies in the battle royale: the transport plane, its propeller and the parachute, with their sounds. Shapes of our own, on the small atlas of the arms.  python3 royale/tools/aire.py
Models: nose along +z, y up. The plane has its origin in the middle of the hold; the parachute between the shoulders of who hangs from it."""
import json, sys
from arms import *
class Skin(Mesh):
    """smooth sheets of points; every surface sits on one dot of the atlas, so it never blurs into its neighbours from afar"""
    def dot(s, mat, k): c = NAMES.index(mat); return np.repeat([[(c % 4 + .5) / 4, (c // 4 + .5) / 4]], k, 0)
    def poly(s, mat, pts, n): super().poly(mat, pts, n); s.u[-1] = s.dot(mat, len(pts))
    def sheet(s, mat, G, out=None, both=False):
        """G: rows x columns x 3; mat: a name or f(row, column); out: a point inside, to know which side is out"""
        G = np.asarray(G, float); R, C2 = G.shape[:2]; du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0)
        if np.allclose(G[:, 0], G[:, -1]): du[:, 0] = du[:, -1] = (G[:, 1] - G[:, -2]) / 2
        n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        if out is not None and ((G - out) * n).sum(2).mean() < 0: n = -n
        for sg in ((1, -1) if both else (1,)):
            for j in range(R - 1):
                for k in range(C2 - 1):
                    q = [(j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k)]; m = mat(j, k) if callable(mat) else mat; s.v.append(np.array([G[a] for a in q])); s.n.append(np.array([n[a] * sg for a in q])); s.u.append(s.dot(m, 4)); s.i.append(np.array([(0, 1, 2), (0, 2, 3)]) + s.k); s.k += 4
def foil(chord, thick, n=9):      # section of a wing: (z, y), front to back over the top and back below
    t = (1 - np.cos(np.linspace(0, pi, n))) / 2; y = 5 * thick * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4); return np.concatenate([np.stack([.3 - t, y * 1.15], 1)[::-1], np.stack([.3 - t, -y * .75], 1)[1:]]) * [chord, chord]
def plane():
    m = Skin(); N = 21
    st = [(16.4, .25, .22, -.75), (16.0, .95, .80, -.62), (15.0, 1.50, 1.32, -.42), (13.4, 1.90, 1.80, -.16), (11.2, 2.10, 2.12, 0), (4, 2.15, 2.2, 0), (-5, 2.15, 2.2, 0), (-9, 1.95, 1.85, .38), (-13, 1.25, 1.15, 1.10), (-16.5, .55, .55, 1.65), (-18.2, .12, .16, 1.85)]
    a = np.linspace(0, 2 * pi, N); se = lambda v: np.sign(v) * np.abs(v) ** .82
    G = np.array([[(w * se(np.sin(t)), y + h * se(np.cos(t)), z) for t in a] for z, w, h, y in st])
    band = lambda j, k: 'cyan' if k in (4, 15) and j < 9 else 'dark' if 7 <= k <= 12 else 'white'; m.sheet(band, G, P(0, .3, 0))
    # cockpit panes, side windows, ramp
    m.sheet('glass', [[(1.02 * r * math.sin(t), y, z + .30 * math.cos(t) - .3) for t in np.linspace(-1.15, 1.15, 9)] for r, y, z in ((1.62, .42, 15.02), (1.55, .98, 14.30), (1.30, 1.32, 13.72))], P(0, 0, 8))
    for sx in (-1, 1): [m.sheet('glass', [[(sx * 2.165, y, z + dz) for dz in (0, .5)] for y in (.55, 1.05)], P(0, .8, z)) for z in np.arange(-4.5, 9.5, 1.75)]
    m.poly('polymer', [P(-1.45, -1.5, -7.2), P(1.45, -1.5, -7.2), P(1.1, -.62, -11.6), P(-1.1, -.62, -11.6)], (0, -1, -.2)); m.poly('orange', [P(-1.55, -1.58, -7.0), P(1.55, -1.58, -7.0), P(1.55, -1.56, -7.25), P(-1.55, -1.56, -7.25)], (0, -1, -.2))
    def wing(mat, spans, sx, up=False):      # spans: (along, chord, thickness, z, rise)
        rows = [[(sx * s + 0, r + y, z + q) if not up else (y, s, z + q) for q, y in foil(c, t)] for s, c, t, z, r in spans]; rows = np.array(rows); m.sheet(mat, rows, rows.mean((0, 1))); tip = rows[-1]; m.poly(mat(9, 0) if callable(mat) else mat, tip, (sx, .0, 0) if not up else (0, 1, 0))
    for sx in (-1, 1):
        wing(lambda j, k: 'orange' if j == 3 else 'steel' if 8 <= k < 14 else 'white', [(0, 4.6, .16, 2.4, 2.15), (6.5, 4.2, .15, 2.3, 2.12), (12.5, 3.2, .13, 1.9, 1.98), (17.2, 2.3, .12, 1.5, 1.85), (18.6, 1.9, .10, 1.35, 1.80)], sx)
        wing('white', [(0, 2.9, .11, -16.6, 7.0), (4.2, 2.2, .10, -16.9, 7.05), (6.4, 1.5, .09, -17.2, 7.1)], sx)
        for x, y in ((5.4, 1.62), (10.8, 1.50)): m.rod('dark', sx * x, y, [(6.35, .30), (6.0, .50), (4.8, .60), (2.4, .62), (-.6, .30)], 14); m.rod('cyan', sx * x, y, [(5.35, .615), (4.95, .625)], 14, False)
        q = [(6.0, .1, .1), (5.0, .55, .62), (2.0, .75, .85), (-3.0, .70, .80), (-5.0, .1, .15)]; m.sheet('white', [[(sx * (1.75 + w * max(-.3, math.cos(t))), -1.35 + h * math.sin(t), z) for t in np.linspace(0, 2 * pi, 13)] for z, w, h in q], P(sx * 1.75, -1.35, 0))
    wing(lambda j, k: 'cyan' if j == 1 else 'white', [(1.6, 5.4, .10, -14.2, 0), (3.6, 4.4, .10, -15.0, 0), (4.7, 3.9, .10, -15.5, 0), (7.1, 3.0, .10, -16.4, 0)], 1, True); return m
def propeller():
    m = Skin(); m.rod('steel', 0, 0, [(-.15, .26), (.10, .25), (.42, .05)], 12)
    for i in range(6):
        t = i * pi / 3; c, s = math.cos(t), math.sin(t); rows = [[(c * r - s * e * w, s * r + c * e * w, e * w * tw) for e in (-.5, .5)] for r, w, tw in ((.2, .22, .9), (.8, .36, .6), (1.7, .34, .35), (2.15, .20, .2))]
        m.sheet(lambda j, k: 'orange' if j == 2 else 'polymer', rows, both=True)
    return m
CHUTE = dict(span=8.6, chord=2.7, up=5.6, drop=1.5, cells=11)
def parachute():
    m = Skin(); q = CHUTE; n = q['cells']; sub = 3; sec = foil(q['chord'], .13, 8); R = 4.9; half = q['span'] / 2 / R
    def rib(u, puff): t = u * half; k = 1 - .22 * abs(u) ** 3; return [((R + y * k * (1 + puff)) * math.sin(t), q['up'] - R + (R + y * k * (1 + puff)) * math.cos(t), z * k) for z, y in sec]
    for c in range(n):
        us = [-1 + 2 * (c + j / sub) / n for j in range(sub + 1)]; col = 'cyan' if c in (0, 1, n - 2, n - 1) else 'orange' if c == n // 2 else 'white' if c % 2 else 'dark'; rows = np.array([rib(u, .45 * math.sin(pi * j / sub)) for j, u in enumerate(us)]); m.sheet(col, rows, rows.mean((0, 1)))
    for u in (-1, 1): r = np.array(rib(u, 0)); m.poly('cyan', r, (u, -.1, 0)); m.poly('cyan', r, (-u, .1, 0))
    def line(mat, a, b, r):
        a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); t = np.cross(d, s); m.sheet(mat, [[p + r * (s * math.cos(k) + t * math.sin(k)) for k in np.linspace(0, 2 * pi, 4)] for p in (a, b)], (a + b) / 2)
    for sx in (-1, 1):
        for zf in (.06, -.10): line('dark', (sx * .17, .02, zf * .5), (sx * .27, .62, zf), .016)
        for u in (.09, .36, .64, .96):
            for z in (.62, -.35, -1.55): t = u * sx * half; line('white', (sx * .27, .62, .06 if z > 0 else -.10), ((R - .12) * math.sin(t), q['up'] - R + (R - .12) * math.cos(t), z * (1 - .22 * u ** 3)), .009)
    return m
def models():
    with open(O + '/models/aire.bin', 'wb') as f:
        L = [('avion', plane), ('helice', propeller), ('paracaidas', parachute)]; f.write(b'ARM1' + struct.pack('<I', len(L)))
        for n, fn in L: v, no, u, i = fn().pack(); f.write(struct.pack('<II', len(v), i.size)); f.write(np.concatenate([v, no, u], 1).astype('<f4').tobytes()); f.write(i.astype('<u4').tobytes()); print(n, len(i), 'triangles', v.min(0).round(1), v.max(0).round(1))
def round_(x, k=.35):      # a loop without a seam: the end melts into the beginning
    k = int(k * SR); y = x[:-k].copy(); w = np.linspace(0, 1, k); y[:k] = y[:k] * np.sqrt(w) + x[-k:] * np.sqrt(1 - w); return y
def wave_(n, x, g):      # like wav, without the fade that would break a loop
    import wave; x = x / np.abs(x).max() * g; w = wave.open(f'{O}/sounds/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
def sounds():
    r = np.random.default_rng(12); N = lambda t: r.standard_normal(int(t * SR)); T = lambda t: np.arange(int(t * SR)) / SR; E = lambda t, tau: np.exp(-T(t) / tau); L = 4.35; t = T(L); x = 0
    for d, g in ((1, 1), (1.0125, .8), (.991, .8), (1.021, .5)): f = 98 * d; x = x + g * sum(np.sin(2 * pi * f * k * t + k * d * 9) / k ** 1.15 for k in range(1, 9))      # four engines, never quite together
    x = x / 3 + band(N(L), 60, 420) * 1.0 + band(N(L), 1200, 5000) * .12; wave_('avion', round_(np.tanh(x * .5)), .7)
    g = 1 + .35 * band(N(L), .5, 3) / band(N(L), .5, 3).std() * .5; wave_('viento', round_(band(N(L), 250, 1500) * g + band(N(L), 60, 260) * .9 + band(N(L), 2500, 6000) * .10), .7); wave_('brisa', round_((band(N(L), 180, 800) * g + band(N(L), 900, 2600) * .05)), .5)
    k = 1.1; t = T(k); w = band(N(k), 90, 2400) * np.exp(-((t - .16) / .11) ** 2) * 1.5 + band(N(k), 50, 500) * np.exp(-np.maximum(t - .22, 0) / .13) * (t > .20) * 2.2 + band(N(k), 700, 4000) * np.exp(-np.maximum(t - .22, 0) / .18) * (t > .22) * (.5 + .5 * np.sin(2 * pi * 17 * t)) * .5; wav('paracaidas', w, .85)
    note = lambda f, L, tau: (np.sin(2 * pi * f * T(L)) + .35 * np.sin(2 * pi * f * 2 * T(L)) + .12 * np.sin(2 * pi * f * 3.01 * T(L))) * E(L, tau) * np.minimum(1, T(L) / .006)
    def tune(L, *n):
        x = np.zeros(int(L * SR))
        for at, f, l, tau, g in n: k = int(at * SR); s = note(f, l, tau)[:len(x) - k]; x[k:k + len(s)] += s * g
        return x
    wav('zona_aviso', tune(1.5, (0, 587, .5, .16, 1), (.22, 440, .5, .16, 1), (.62, 587, .5, .16, .9), (.84, 440, .6, .2, .9)), .5); wav('gana', tune(2.8, (0, 392, .6, .25, .8), (.16, 494, .6, .25, .8), (.32, 587, .6, .25, .9), (.50, 784, 2.2, .8, 1), (.50, 494, 2.2, .8, .6), (.50, 392, 2.2, .8, .6)), .6)
    wav('pierde', tune(2.4, (0, 330, .8, .3, .9), (.28, 294, .8, .3, .9), (.60, 220, 1.7, .6, 1), (.60, 262, 1.7, .6, .5)), .55); wav('puertas', tune(.7, (0, 880, .3, .08, 1), (.14, 1175, .5, .14, 1)), .45); q = .5; wav('zona_quema', band(N(q), 900, 5200) * E(q, .12) * (.6 + .4 * np.sign(np.sin(2 * pi * 46 * T(q)))) + np.sin(2 * pi * 92 * T(q)) * E(q, .1) * .5, .45)
if __name__ == '__main__': models(); sounds(); os.system(f'ls -la {O}/models/aire.bin; du -sh {O}/sounds')
