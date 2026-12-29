"""Her drawn hair, modelled lock by lock after the picture she was given, and the drawn (toon) materials of her head and skin.
python3 royale/tools/pelo.py in.glb out.glb [size 2048]
 - a lock is a band with a crescent section run along a curve: over the shell of the head from the crown, then free. Fringe, side locks, crossing strand and outer strands stand where the drawing has them (millimetres from the middle of the face)
 - every point of a lock follows the hair chains of the skeleton by where it hangs, a whole section together, so that locks bend and never shear
 - one picture for all: eight painted locks side by side; no cut-out edges, so it costs less than half of the old hair"""
import io, json, math, os, struct, sys, numpy as np, cv2
from PIL import Image
SRC, OUT = sys.argv[1:3]; N_ = int(sys.argv[3]) if len(sys.argv) > 3 else 2048; HD = N_ > 1024; rng = np.random.default_rng(7)
CT = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
raw = open(SRC, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); BIN = raw[28 + n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = NC[a['type']]; t = np.dtype('<' + CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or t.itemsize * c
    return np.lib.stride_tricks.as_strided(np.frombuffer(BIN, 'u1')[o:], shape=(a['count'], t.itemsize * c), strides=(s, 1)).copy().view(t).reshape(a['count'], c)
def picture(i): v = J['bufferViews'][J['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(BIN[o:o + v['byteLength']])).convert('RGB')).astype('f4') / 255
bones = [J['nodes'][k]['name'].replace('mixamorig:', '') for k in J['skins'][0]['joints']]; bone = bones.index
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
from scipy.interpolate import PchipInterpolator, splprep, splev
def curve(*p): p = np.array(sorted(p)); f = PchipInterpolator(p[:, 0], p[:, 1]); return lambda y: f(np.clip(y, p[0, 0], p[-1, 0]))
# ---------------------------------------------------------------- the shell the hair lies on (metres)
HX = curve((1.7245, .002), (1.7230, .017), (1.7165, .0425), (1.7020, .0645), (1.678, .0868), (1.648, .0966), (1.61, .1000), (1.56, .1015), (1.50, .1040), (1.46, .1075)); HF = curve((1.7245, .005), (1.7235, .017), (1.7190, .0390), (1.7080, .0665), (1.686, .0875), (1.662, .1070), (1.640, .1178), (1.623, .1215), (1.605, .1205), (1.588, .1160)); HB = curve((1.7245, .003), (1.7232, .015), (1.7175, .0350), (1.700, .0552), (1.676, .0728), (1.6460, .0835), (1.613, .0880), (1.5825, .0905), (1.552, .0930), (1.50, .0990))      # widths from the front and back views, depths from the side view
def shell(phi, y, lift=0.):      # phi: degrees round from the front, + to her left
    a = np.radians(phi); s, c = np.sin(a), np.cos(a); h = np.where(c > 0, HF(y), HB(y)); p = np.where(c > 0, 2 / 2.2, 2 / 2.05); P = np.stack([HX(y) * np.sign(s) * np.abs(s) ** p, y + 0 * s, h * np.sign(c) * np.abs(c) ** p], -1); return P + out_of(P) * np.asarray(lift)[..., None] * 1e-3
def out_of(P):      # away from the head; behind the back, away from the back
    k = ss(1.56, 1.42, P[..., 1])[..., None] * (P[..., 2:3] < 0); a = unit(np.stack([P[..., 0], np.maximum(P[..., 1] - 1.615, 0) * 1.05, P[..., 2]], -1)); b = unit(np.stack([P[..., 0] * .55, 0 * P[..., 0], np.full(P.shape[:-1], -.12)], -1)); return unit(a * (1 - k) + b * k)
XW = curve((1.56, .1005), (1.50, .111), (1.46, .121), (1.417, .137), (1.366, .154), (1.315, .170), (1.265, .183), (1.20, .194), (1.10, .202), (1.0, .202)); ZE = curve((1.56, -.030), (1.525, -.050), (1.488, -.080), (1.448, -.122), (1.41, -.146), (1.32, -.155), (1.2, -.156), (1.1, -.152), (1.0, -.146)); ZB = curve((1.56, -.0945), (1.525, -.0980), (1.488, -.1070), (1.466, -.1155), (1.446, -.1290), (1.41, -.1440), (1.32, -.1570), (1.2, -.1690), (1.1, -.1760), (1.0, -.1780))
def curtain(phi, y, lift=0.):      # the long hair behind: from the shell to a hanging that clears the jacket
    s = np.sign(phi); u = np.clip((180 - np.abs(phi)) / 78, 0, 1.15); x = s * XW(y) * np.sin(np.clip(u, 0, 1.15) * np.pi / 2); z = ZB(y) + (ZE(y) - ZB(y)) * u ** 2.2; B = np.stack([x, y + 0 * x, z], -1); B = B + out_of(B) * np.asarray(lift)[..., None] * 1e-3; k = ss(1.585, 1.49, y)[..., None]; return shell(phi, np.maximum(y, 1.50), lift) * (1 - k) * [1, 0, 1] + B * k * [1, 0, 1] + np.stack([0 * x, y + 0 * x, 0 * x], -1)
PX = lambda px, py: ((px - 611) * .277e-3, 1.580 + (577 - py) * .277e-3)      # a dot of the drawing -> metres on her
def front(px, py, lift=0.):      # a dot of the drawing on the front of the shell
    x, y = PX(px, py); s = np.clip(abs(x) / HX(y), 0, .999) ** 1.1; return shell(np.degrees(np.arcsin(s)) * (1 if x > 0 else -1), y, lift)
# ---------------------------------------------------------------- locks
locks = []; far = []; INK = .00100
def lock(pts, W, col, thick=3.2, t0=.55, e=1.7, end=0., seg=18, root=.45, near=True, dist=True, face=None, ink=1., grow=.22, tip=0., long=False):
    flip = -1 if col in (2, 3, 4) and not long else 1; col = col if long or col > 4 else col % 2
    p = np.array(pts); q, _ = splprep(p.T, s=len(p) * .0016 ** 2, k=min(3, len(p) - 1), w=np.r_[3, np.ones(len(p) - 2), 3])
    for K, S, dest in ((seg, 5, locks), (max(5, seg // 3 + 1), 3, far)):
        if (dest is locks and not near) or (dest is far and not dist): continue
        h = np.stack(splev(np.linspace(0, 1, 200), q, der=1), 1); h = np.degrees(np.arccos(np.clip((unit(h[1:]) * unit(h[:-1])).sum(1), -1, 1))); h = np.convolve(np.pad(h, 7, 'edge'), np.ones(15) / 15, 'valid'); g = np.r_[0, np.cumsum(1 + 1.8 * np.sqrt(h / max(h.mean(), 1e-6)))]; t = np.interp(np.linspace(0, 1, K), np.linspace(0, 1, 200), g / g[-1]); c = np.stack(splev(t, q), 1); T = unit(np.stack(splev(t, q, der=1), 1)); c = c + np.stack([2.2 * tip * np.clip((t - .72) / .28, 0, 1) ** 2, 0 * t, 0 * t], 1); nn = out_of(c); nn = nn if face is None else np.broadcast_to(unit(np.array(face, float)), nn.shape); nn = unit(nn - T * (nn * T).sum(1, keepdims=True)); side = np.cross(T, nn)
        w = W * 1e-3 * (root + (1 - root) * ss(0, grow, t)) * (1 - (1 - end) * np.clip((t - t0) / (1 - t0), 0, 1) ** e); w = np.maximum(w, .0004); th = thick * 1e-3 * np.minimum(1, w / (W * 1e-3) * 1.4) * (.2 + .8 * ss(0, .42, t)); s = np.linspace(-1, 1, S); R = .095 + .15 * ss(1.55, 1.35, c[:, 1])
        off = side[:, None] * (s[None, :, None] * w[:, None, None] * .5) + nn[:, None] * ((1 - s[None] ** 2) * th[:, None] - (s[None] * w[:, None] * .5) ** 2 / (2 * R[:, None]))[..., None]; P = c[:, None] + off; bow = unit(nn[:, None] + side[:, None] * s[None, :, None] * .75); N = unit(bow * .5 + (out_of(P) if face is None else nn[:, None]) * .5); uv = np.stack(np.broadcast_arrays((col + .5 + .47 * flip * s[None]) / 8, .004 + .992 * t[:, None]), -1)
        dest.append((P.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), grid(K, S), np.repeat(c, S, 0)))
        if dest is locks:      # the line of ink round it: a slightly wider band right beneath, seen past its edges
            rim = side[:, None] * (np.array([-1., 0, 1])[None, :, None] * (w * .5 + INK * np.minimum(1, .35 + w / .006) * np.maximum(ink, ss(1.60, 1.50, c[:, 1]) - .25 * (ink < 1)) - .0012 * (1 - np.maximum(ink, ss(1.60, 1.50, c[:, 1]))))[:, None, None]) - nn[:, None] * (np.array([1., 0, 1])[None] * ((w * .5) ** 2 / (2 * R))[:, None] + np.array([.0005, .0009, .0005])[None])[..., None]; rim[-1] += T[-1] * .0009; dest.append(((c[:, None] + rim).reshape(-1, 3), np.repeat(nn, 3, 0), np.broadcast_to([.9995, .5], (K * 3, 2)), grid(K, 3), np.repeat(c, 3, 0)))
        if dest is locks: B = P[:, [0, S // 2, S - 1]] - nn[:, None] * np.array([0, .9, 0])[None, :, None] * th[:, None, None]; m = -unit(nn[:, None]) * np.ones((1, 3, 1)); uv = np.stack(np.broadcast_arrays((7.45 + .3 * s[None, [0, S // 2, S - 1]]) / 8, .1 + .8 * t[:, None]), -1); dest.append((B.reshape(-1, 3), m.reshape(-1, 3), uv.reshape(-1, 2), grid(K, 3)[:, ::-1], np.repeat(c, 3, 0)))
def grid(r, c): i = np.arange(r * c).reshape(r, c); a, b, d, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); return np.concatenate([np.stack([a, b, d], 1), np.stack([b, e, d], 1)])
def over(phi, tw=18, l0=1., l1=0., ys=(1.7244, 1.7200, 1.709, 1.692, 1.668)):      # from the whorl over the crown: each lock starts a little turned
    s = np.sign(phi) if phi else 1; n = len(ys) - 1; return [shell(phi + s * tw * (1 - i / n) ** 1.5 * (.4 if abs(phi) < 40 else 1), y, l0 + (l1 - l0) * i / n) for i, y in enumerate(ys)]
FW = curve((1.4925, .0078), (1.500, .0172), (1.510, .0320), (1.523, .0480), (1.545, .0660), (1.570, .0772), (1.600, .0828), (1.630, .0850)); FF = curve((1.4965, .084), (1.510, .089), (1.526, .094), (1.545, .098), (1.60, .1005), (1.625, .103))
def cheek(o, x, y, lift=5.): t = np.clip(x / FW(y), 0, 1); m = .012 + .030 * ss(1.55, 1.49, y); pf = 1.97 + .26 * ss(1.602, 1.640, y); return np.array([o * x, y, m + (FF(y) - m) * (1 - t ** pf) ** (1 / pf) + lift * 1e-3])      # over the skin of the cheek
def az(px, py): x, y = PX(px, py); return np.degrees(np.arcsin(np.clip(abs(x) / HX(y), 0, .999) ** 1.1)) * (1 if x > 0 else -1)
# fringe: tip and middle of every piece as drawn; mirrored ones differ a little
for (rx, mx, my, tx, ty), W, col, l, kw in (
    ((600, 610, 400, 613, 531), 33, 0, 2.2, dict(t0=.62, e=1.1, end=.62)), ((585, 575, 400, 584, 528), 17, 1, 1.0, dict(t0=.7)), ((640, 652, 400, 646, 529), 17, 2, 1.2, dict(t0=.7)),
    ((560, 538, 400, 560, 519), 20, 2, 3.0, dict(t0=.55)), ((670, 690, 400, 688, 514), 21, 1, 3.0, dict(t0=.55)),
    ((520, 478, 390, 482, 508), 24, 3, 1.4, dict(t0=.45)), ((702, 742, 390, 747, 503), 23, 4, 1.6, dict(t0=.45)), ((500, 452, 390, 447, 492), 16, 1, 3.0, dict(t0=.42)), ((722, 774, 390, 779, 496), 16, 0, 3.0, dict(t0=.42)),
    ((478, 412, 390, 411, 522), 20, 4, 1.6, dict(t0=.45)), ((744, 812, 390, 811, 518), 20, 3, 1.4, dict(t0=.45))):
    a, b = az(rx + (rx - 611) * .8, 300), az(mx, 400); lock(over(b, 10, 1, l) + [shell(b, 1.640, l + .5), front(mx, my, l), front((mx + tx) / 2, (my + ty) / 2, l - .4), front(tx, ty, l - 1.6)], W + 4, col, seg=18, thick=5.5, **kw)
lock([shell(14, 1.7228, .5), shell(20, 1.711, 8), front(655, 210, 10.5), front(662, 290, 10.5), front(645, 380, 10), front(606, 455, 9), front(563, 497, 7.5)], 7.5, 5, thick=2.2, seg=18, t0=.35, e=1.5)      # the strand that crosses
for o in (1, -1):
    X = lambda x, y, z: np.array([o * x, y, z])
    # temples; the piece that runs down past the corner of the eye to the cheek; the broad lock before the ear, from the crown to the collarbone
    lock(over(o * 35, 10, .6, .6) + [shell(o * 37, 1.643, .4), cheek(o, .0590, 1.618, 14), cheek(o, .0580, 1.596, 11)], 22, 1, seg=17, t0=.5, e=1.3)
    lock(over(o * 46, 12, .6, .8) + [shell(o * 49, 1.645, .8), cheek(o, .0690, 1.622, 10), cheek(o, .0700, 1.604, 8)], 32, 2, seg=18, t0=.6, e=1.3)
    lock(over(o * 60, 13, .6, 1.4) + [shell(o * 63, 1.645, 1.6), cheek(o, .0795, 1.614, 9), cheek(o, .0785, 1.592, 7), cheek(o, .0755, 1.570, 6)], 32, 1, seg=20, t0=.6, e=1.4)
    lock(over(o * 55, 14, 1, 2.6) + [shell(o * 59, 1.645, 3.2), cheek(o, .0785, 1.612, 12), cheek(o, .0760, 1.586, 9), cheek(o, .0685, 1.560, 7), cheek(o, .0560, 1.538, 6)], 21, 0 if o > 0 else 3, seg=22, t0=.55, e=1.5)
    lock(over(o * 76, 16, 1, 1.6) + [shell(o * 77, 1.64, 1.8), X(.0905, 1.605, .0250), X(.0840, 1.572, .0215), X(.0815, 1.535, .0215), X(.0775, 1.500, .0270), X(.0690, 1.470, .0420), X(.0590, 1.452, .0580), X(.0480, 1.438, .0720)], 40, 4 if o > 0 else 1, seg=24, t0=.55, e=1.5, thick=4.6)
    lock(over(o * 86, 16, 1, 2.4) + [shell(o * 87, 1.64, 2.4), X(.0930, 1.605, .0130), X(.0885, 1.575, .0115), X(.0855, 1.535, .0110), X(.0810, 1.498, .0140), X(.0740, 1.466, .0230)], 16, 0 if o > 0 else 3, seg=20, t0=.5, e=1.4)
    # the ear stands free, framed: a lock tucked behind it from above, and the long hair that comes out from under the lobe
    lock(over(o * 93, 9, .4, -.4) + [shell(o * 95, 1.642, -.8), X(.0930, 1.618, -.0200), X(.0870, 1.601, -.0330), X(.0815, 1.585, -.0450)], 48, 1, seg=18, t0=.75, e=1.4)
    lock(over(o * 110, 9, .6, 1.8) + [shell(o * 113, 1.645, 2.4), X(.0985, 1.615, -.0500), X(.0985, 1.588, -.0585), X(.0990, 1.558, -.0660), X(.1005, 1.525, -.0745), X(.1055, 1.488, -.0870), X(.1130, 1.452, -.1080), X(.1250, 1.410, -.1395), X(.1360, 1.360, -.1510)], 46, 2, seg=30, t0=.72, e=1.4, thick=4., ink=0.)
    lock([X(.0620, 1.580, -.0480), X(.0530, 1.552, -.0290), X(.0470, 1.520, -.0245), X(.0480, 1.490, -.0350), X(.0620, 1.455, -.0720), X(.0750, 1.420, -.1160), X(.0820, 1.385, -.1400)], 38, 1, seg=22, t0=.8, e=1.4, face=(o, 0, .1), root=.9, dist=False)      # hair that lies right on the neck
    lock([X(.0940, 1.590, -.0560), X(.0890, 1.565, -.0500), X(.0820, 1.540, -.0370), X(.0770, 1.512, -.0350), X(.0820, 1.480, -.0500), X(.0960, 1.450, -.0840), X(.1100, 1.415, -.1260), X(.1200, 1.380, -.1430)], 30, 4, seg=24, t0=.7, e=1.5, thick=4., dist=False)
    for x0, x1, z0, W, c in ((.0960, .1070, -.046, 22, 3), (.0860, .0940, -.044, 22, 4), (.0760, .0810, -.050, 22, 0)): lock([X(x0 - .020, 1.575, z0 - .010), X(x0 - .008, 1.555, z0 - .004), X(x0, 1.535, z0 - .003), X((x0 + x1) / 2, 1.495, z0 - .014), X(x1, 1.452, z0 - .040), X(x1 + .004, 1.400, z0 - .078)], W, c, seg=18, t0=.75, e=1.3, face=(o * .55, 0, .8), dist=False)      # seen from the front on both sides of the neck, going behind the shoulders
    # the long hair, as seen from behind: seven broad locks to each side of the middle one, wider as they fall, pointed ends that turn outwards at the sides and inwards in the middle
    for p, p2, W, l, end, tp, c in ((119, 121, 48, .6, 1.085, .036, 4), (133, 136, 50, 1.8, 1.110, .032, 2), (144, 148, 50, .6, 1.080, .024, 3), (154, 159, 48, 1.8, 1.100, .008, 4), (165, 169, 46, .6, 1.070, -.034, 2)):
        ys = np.linspace(1.50, end, 7); lock(over(o * p, 12, .6, l) + [shell(o * p, 1.640, l), shell(o * (p + .3 * (p2 - p)), 1.605, l), curtain(o * p2, 1.560, l)] + [curtain(o * p2, y, l) for y in ys], W, c, seg=34, t0=.70, e=1.35, thick=4., ink=0., grow=.55, root=.62, tip=o * tp, long=True)
    # strands: two leave at the height of the ear and pass over the shoulder, one crosses low in the middle
    lock([curtain(o * 112, 1.60, 1), curtain(o * 111, 1.565, 4), X(.1130, 1.530, -.040), X(.1260, 1.500, -.050), X(.1420, 1.478, -.060)], 7, 5, seg=12, t0=.3, e=1.3, thick=2.2, root=.2, dist=False)
    lock([curtain(o * 112, 1.500, 1), curtain(o * 106, 1.455, 5), X(.1560, 1.385, -.158), X(.1890, 1.310, -.168), X(.2060, 1.245, -.170), X(.2030, 1.190, -.168), X(.1900, 1.150, -.164)], 13, 5, seg=18, t0=.45, e=1.4, thick=2.6, root=.25)
    lock([curtain(o * 162, 1.53, 1), curtain(o * 163, 1.49, 5), X(.0370, 1.390, -.160), X(.0250, 1.300, -.169), X(.0000 - (.004 if o > 0 else 0), 1.245, -.176 - (.004 if o > 0 else 0)), X(-.0420, 1.180, -.181)], 14, 5, seg=18, t0=.4, e=1.4, thick=2.6, root=.25)
lock(over(180, 0, .6, 1.8) + [shell(180, 1.64, 2.), shell(180, 1.60, 2.)] + [curtain(180, y, 2.) for y in np.linspace(1.55, 1.050, 8)], 66, 6, seg=34, t0=.62, e=1.3, thick=4., ink=0., grow=.4, root=.7, long=True)
# under it all: a cap, and a sheet behind the neck, in the colour of deep hair
def plain(P, v0=.3, col=7.45):
    r, c = P.shape[:2]; Q = P.reshape(-1, 3); N = out_of(Q); uv = np.stack(np.broadcast_arrays(np.linspace(col - .3, col + .3, c)[None] / 8, np.linspace(v0, .9, r)[:, None]), -1).reshape(-1, 2); F = grid(r, c); f = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = F if (f * N[F[:, 0]]).sum() > 0 else F[:, ::-1]
    for dest in (locks, far): dest.append((Q, N, uv, F, Q))
ph = np.linspace(-180, 180, 41); line = np.interp(np.abs(ph), [0, 40, 62, 74, 84, 95, 104, 118, 180], [1.660, 1.655, 1.632, 1.618, 1.626, 1.624, 1.580, 1.51, 1.50]); tt = np.linspace(0, 1, 12)[:, None]; YY = 1.7220 + (line[None] - 1.7220) * tt ** 1.4; plain(shell(np.broadcast_to(ph, YY.shape), YY, -4.5 - 6.5 * np.exp(-((np.abs(ph)[None] - 82) / 22) ** 2) * ss(1.70, 1.655, YY)), .35, .42)
ph = np.concatenate([np.linspace(-108, -180, 13), np.linspace(180, 108, 13)]); YY = 1.60 - np.linspace(0, 1, 12)[:, None] * (.32 + .03 * np.sin(np.arange(26) * 2.3)); plain(curtain(np.broadcast_to(ph, YY.shape), YY, -5.))
# ---------------------------------------------------------------- what each place follows
ib = acc(J['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).astype('f8'); at = {b: -m[3, :3] @ np.linalg.inv(m[:3, :3]) for b, m in zip(bones, ib)}
def weights(c):
    W = np.zeros((len(c), len(bones)), 'f4'); head = bone('Head'); x, y, z = c.T
    def chain(name, k, m):      # share m of those points goes to a chain, split between the bones it passes
        js = [f'{name}_{i}' for i in range(1, k + 1) if f'{name}_{i}' in at]; yy = np.array([at[j][1] for j in js]); g = [ss(yy[0] + .03, yy[0] - .015, y)] + [ss(yy[i] + .022, yy[i] - .022, y) for i in range(1, len(js))]
        for i, j in enumerate(js): W[:, bone(j)] += m * g[i] * (1 - (g[i + 1] if i + 1 < len(js) else 0))
    back = ss(.012, -.012, z); fr = (1 - back) * ss(.088, .080, np.abs(x)) * ss(.105, .095, 0 * x + .09) * (z > .078) * (y > 1.53) * (np.abs(x) < .0795); fr = np.where((y > 1.50) & (z > .0755) & (np.abs(x) < .078), 1 - back, 0) * ss(1.515, 1.535, y); side = 1 - back - fr
    k = np.clip(x / .048, -1, 1); chain('spring_hair_fringe_C', 2, fr * (1 - np.abs(k))); chain('spring_hair_fringe_L', 2, fr * np.maximum(k, 0)); chain('spring_hair_fringe_R', 2, fr * np.maximum(-k, 0))
    [chain('spring_hair_front_' + s, 4, side * (x > 0 if s == 'L' else x < 0)) for s in 'LR']
    names = [f'spring_hairlong_{q}' for q in 'ABCDEF']; X = np.stack([np.interp(-y, [-at[f'{q}_{i}'][1] for i in range(1, 6)], [at[f'{q}_{i}'][0] for i in range(1, 6)]) for q in names]); u = np.clip(x, X[-1] + 1e-5, X[0] - 1e-5)
    for i in range(5): t = np.clip((X[i] - u) / (X[i] - X[i + 1]), 0, 1); m = (u <= X[i]) & (u > X[i + 1]); chain(names[i], 5, back * m * (1 - t)); chain(names[i + 1], 5, back * m * t)
    W[:, head] += np.maximum(1 - W.sum(1), 0); return W
def pack(L): b = np.cumsum([0] + [len(a[0]) for a in L])[:-1]; return [np.concatenate([a[i] for a in L]) for i in range(3)] + [np.concatenate([a[3] + q for a, q in zip(L, b)]), weights(np.concatenate([a[4] for a in L]))]
NEAR, FAR = pack(locks), pack(far); print('hair', len(NEAR[3]), 'triangles, from afar', len(FAR[3]))
f = np.cross(NEAR[0][NEAR[3][:, 1]] - NEAR[0][NEAR[3][:, 0]], NEAR[0][NEAR[3][:, 2]] - NEAR[0][NEAR[3][:, 0]]); print('facing', ((f * NEAR[1][NEAR[3][:, 0]]).sum(1) > 0).mean().round(3))
# ---------------------------------------------------------------- the picture: eight locks side by side, root at the top
def paint(S):
    A = np.zeros((S, S, 3), 'f4'); M = np.zeros((S, S, 3), 'f4'); w = S // 8; y, x = np.mgrid[0:S, 0:w].astype('f4'); s = (x + .5) / w * 2 - 1; v = (y + .5) / S; s = s / .94;  r = np.random.default_rng(3); mix = lambda a, c, k: a * (1 - k[..., None]) + np.array(c, 'f4') * k[..., None]
    base, light, shade, deep, ink = (.915, .632, .698), (.955, .748, .785), (.815, .500, .590), (.690, .400, .505), (.340, .125, .205)
    for k in range(8):
        a = np.ones((S, w, 3), 'f4') * base; jag = np.zeros((S, w), 'f4')
        spindle = lambda c0, c1, v0, v1, W, soft=.12: (lambda t: ss(1 + soft, 1 - soft, np.abs(s - (c0 + (c1 - c0) * t + .02 * np.sin(t * 5 + c0 * 7))) / np.maximum(W * np.maximum(np.sin(np.pi * np.clip(t, 0, 1)), 0) ** .8, 1e-3)) * (t > 0) * (t < 1))((v - v0) / (v1 - v0))
        if k == 7: A[:, 7 * w:] = np.array([.800, .600, .690], 'f4') * (1 - .16 * v[..., None]); M[:, 7 * w:] = (0, .25, .12); A[:, -max(4, w // 16):] = (.30, .10, .17); M[:, -max(4, w // 16):] = (0, 1, 0); continue
        thin = k == 5; back = k in (2, 3, 4, 6); side_ = 1 if k % 2 else -1; zig = lambda v0, h: (lambda d: ss(1.15, .85, np.abs(v - v0 - d[0]) / np.maximum(h * d[1], 1e-4)))((lambda z: (.012 * np.interp(s[0], np.linspace(-1, 1, 23), z[:23])[None], np.interp(s[0], np.linspace(-1, 1, 23), np.abs(z[23:]) + .15)[None]))(r.uniform(-1, 1, 46)))
        a = mix(a, light, spindle(-.40 * side_, -.25 * side_, -.25, .95, .26, .7) * .55)
        if not thin and not back: a = mix(a, shade, ss(.70, .80, s * side_ + .05 * np.sin(v * 7 + k)) * ss(.05, .3, v) * .75); a = mix(a, shade, spindle(.15 * side_, .0, .52, 1.12, .13) * .8); a = mix(a, deep, spindle(.2 * side_, 0, .74, 1.12, .05) * .6)
        if back and k != 6: a = mix(a, shade, ss(.66, .76, s * side_ + .05 * np.sin(v * 6 + k)) * ss(.30, .5, v) * .75); a = mix(a, shade, spindle(.25 * side_, .05, .60, 1.12, .16) * .8); a = mix(a, shade, spindle(-.55 * side_, -.2 * side_, .72, 1.12, .10) * .8); a = mix(a, ink, spindle(-.10 * side_, 0., .30 + .03 * k, .62, .010) * .45)
        if k == 6: V = .95 * (1 - (v - .20) / .36); a = mix(a, shade, ss(.0, .16, V - np.abs(s)) * ss(0, .12, np.abs(s) - .95 * (1 - (v - .06) / .30)) * ss(.20, .30, v) * (.35 + .45 * ss(.30, .52, v))); a = mix(a, shade, spindle(.1, 0., .70, 1.12, .20) * .7)
        if back: a = mix(a, (.985, .855, .855), zig(.555, .018) * (.62 if k != 6 else 0)); a = mix(a, (.760, .500, .640), ss(.78, 1., v) * .55)      # the second band of light, and mauve towards the ends
        a = mix(a, shade, ss(.09, .0, v) * .6); a = mix(a, ink, ss(.965, .982, np.abs(s)) * .85); A[:, k * w:(k + 1) * w] = a
        for q in range(9): c = -1 + (q + r.uniform(.2, .8)) * 2 / 9; jag = np.maximum(jag, r.uniform(.35, 1) * ss(.24, .05, np.abs(s - c)))
        M[:, k * w:(k + 1) * w] = np.stack([.25 + .75 * jag, np.full_like(jag, .25), .55 * ss(.06, .0, v)], -1)
    return A, M
A, M = paint(N_)
# ---------------------------------------------------------------- the file again: the old hair goes, what is drawn gets its own names
out = bytearray(); views, accs, images, textures = [], [], [], []
def add(b, target=None): out.extend(b'\0' * (-len(out) % 4)); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), **({'target': target} if target else {}))); out.extend(b); return len(views) - 1
def put(v, kind, target, **k): v = np.ascontiguousarray(v); accs.append(dict(bufferView=add(v.tobytes(), target), componentType={'f4': 5126, 'u1': 5121, 'u2': 5123, 'u4': 5125}[v.dtype.str[1:]], count=len(v), type=kind, **k)); return len(accs) - 1
remap = {}
def keep(i):
    if i not in remap: a = dict(J['accessors'][i]); v = J['bufferViews'][a['bufferView']]; a['bufferView'] = add(acc(i).tobytes(), v.get('target')); a.pop('byteOffset', None); accs.append(a); remap[i] = len(accs) - 1
    return remap[i]
def image(name, a): f = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f, 'PNG'); images.append(dict(name=name, mimeType='image/png', bufferView=add(f.getvalue()))); textures.append(dict(source=len(images) - 1, **({'sampler': 0} if J.get('samplers') else {}))); return dict(index=len(textures) - 1)
kept = {}
def same(t):
    i = J['textures'][t['index']]['source']
    if i not in kept: im = dict(J['images'][i]); v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); im['bufferView'] = add(BIN[o:o + v['byteLength']]); images.append(im); textures.append(dict(J['textures'][t['index']], source=len(images) - 1)); kept[i] = len(textures) - 1
    return dict(t, index=kept[i])
flat = image('dibujo_normal', np.ones((8, 8, 3)) * (.5, .5, 1.)); skin = image('dibujo_piel', np.ones((8, 8, 3)) * (0, .35, 0)); eye = image('dibujo_ojo', np.ones((8, 8, 3)) * (0, 1, 0)); mats, prims, index = [], [], {}
def material(old, name, base, normal, orm): mats.append(dict(name=name, doubleSided=old.get('doubleSided', False) and name != 'toon_cabeza', normalTexture=normal, pbrMetallicRoughness=dict(baseColorTexture=base, metallicRoughnessTexture=orm, metallicFactor=0, roughnessFactor=1))); return len(mats) - 1
def pale(t):      # her body in the tone of her face: the skin of the drawing is lighter and smoother than a photographed one; what is worn on it (the mesh of the tights, ink) stays
    i = J['textures'][t['index']]['source']; a = picture(i); m = np.median(a.reshape(-1, 3)[(a.reshape(-1, 3).min(1) > .45)], 0); d = np.abs(a - m).max(-1); k = ss(.16, .06, cv2.GaussianBlur(d, (0, 0), 1.5))[..., None]; a = a * (1 - .8 * k) + m * .8 * k; return image(J['images'][i].get('name', 'piel'), a * (SKIN / m))
def choker(q):      # it sits high, right under the chin, on the slender neck of the drawing
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; P, F = acc(q['attributes']['POSITION']), acc(q['indices']).reshape(-1, 3).astype('i8'); _, inv = np.unique(np.round(P / 1e-5).astype('i8'), axis=0, return_inverse=True); e = inv.ravel()[F]; m = e.max() + 1; lab = connected_components(coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), shape=(m, m)), False)[1][inv.ravel()]; P = P.copy(); k = 0
    for c in np.unique(lab):
        i = lab == c; a, b = P[i].min(0), P[i].max(0)
        if a[1] > 1.40 and b[1] < 1.458 and np.abs(P[i][:, 0]).max() < .054 and a[2] > -.045 and b[2] < .056: v = P[i] - [0, 1.44, .003]; v[:, 1] = v[:, 1] * .92 - v[:, 2] * .30; P[i] = v + [0, 1.4610, .0012]; k += 1
    print('choker', k, 'pieces'); accs.append(dict(J['accessors'][q['attributes']['POSITION']], bufferView=add(P.astype('f4').tobytes(), 34962), min=P.min(0).tolist(), max=P.max(0).tolist())); accs[-1].pop('byteOffset', None); remap[q['attributes']['POSITION']] = len(accs) - 1
def nape(q):      # the top of the body stays inside the slender neck
    P = acc(q['attributes']['POSITION']).copy(); m = (np.abs(P[:, 0]) < .08) & (P[:, 1] > 1.425); c = np.stack([0 * P[:, 1], .014 + .33 * (P[:, 1] - 1.50)], 1); d = P[:, [0, 2]] - c; r = np.linalg.norm(d, axis=1); lim = .0315 + 1.3 * np.maximum(1.455 - P[:, 1], 0); k = np.where(m, np.minimum(1, lim / np.maximum(r, 1e-4)), 1); P[:, [0, 2]] = c * (m[:, None]) + d * k[:, None] + 0 * c + (1 - m[:, None]) * c
    accs.append(dict(J['accessors'][q['attributes']['POSITION']], bufferView=add(P.astype('f4').tobytes(), 34962), min=P.min(0).tolist(), max=P.max(0).tolist())); accs[-1].pop('byteOffset', None); remap[q['attributes']['POSITION']] = len(accs) - 1
SKIN = np.array([.985, .872, .832])      # the same as in cara.py
for q in J['meshes'][0]['primitives']:
    old = J['materials'][q['material']]; name = old['name']; b = old['pbrMetallicRoughness']
    if name.startswith('pelo') or name.startswith('toon_pelo'): continue
    if name not in index:
        if name == 'calle_cabeza': index[name] = material(old, 'toon_cabeza', same(b['baseColorTexture']), flat, same(b['metallicRoughnessTexture']))
        elif name == 'calle_ojos': index[name] = material(old, 'toon_ojos', same(b['baseColorTexture']), flat, eye)
        elif name.startswith('calle_piel'): index[name] = material(old, name.replace('calle', 'toon'), pale(b['baseColorTexture']), flat, skin)
        else: m = json.loads(json.dumps(old)); m['normalTexture'] = same(m['normalTexture']); p = m['pbrMetallicRoughness']; p['baseColorTexture'] = same(p['baseColorTexture']); p['metallicRoughnessTexture'] = same(p['metallicRoughnessTexture']); mats.append(m); index[name] = len(mats) - 1
    if name == 'punk_ropa': choker(q)
    if name == 'calle_piel': nape(q)
    prims.append(dict(attributes={k: keep(v) for k, v in q['attributes'].items()}, indices=keep(q['indices']), material=index[name]))
ht, hm = image('pelo_base', A), image('pelo_mascara', cv2.resize(M, (N_ // 2, N_ // 2), interpolation=cv2.INTER_AREA))
for name, (P, N, U, F, W) in (('toon_pelo_alfa', NEAR), ('toon_pelo_lejos', FAR)):
    k = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, k, 1); ww = ww / ww.sum(1, keepdims=True); P = P.astype('f4'); prims.append(dict(attributes=dict(POSITION=put(P, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=put(N.astype('f4'), 'VEC3', 34962), TEXCOORD_0=put(U.astype('f4'), 'VEC2', 34962), JOINTS_0=put(k.astype('u1'), 'VEC4', 34962), WEIGHTS_0=put(ww.astype('f4'), 'VEC4', 34962)), indices=put(F.astype('u2' if len(P) < 65535 else 'u4').ravel(), 'SCALAR', 34963), material=material({}, name, ht, flat, hm)))
for s in J['skins']: s['inverseBindMatrices'] = keep(s['inverseBindMatrices'])
J['meshes'][0]['primitives'] = prims; J['materials'], J['images'], J['textures'], J['accessors'], J['bufferViews'], J['buffers'] = mats, images, textures, accs, views, [dict(byteLength=len(out))]
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.extend(b'\0' * (-len(out) % 4)); open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out); print('written', OUT, os.path.getsize(OUT) // 1024, 'KB')

# ---------------------------------------------------------------- the neck of the drawing is short: head and hair come down to the shoulders, skeleton and skin together
b = bytearray(open(OUT, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); BIN = b[28 + n:]; jt = J['skins'][0]['joints']; name = lambda k: J['nodes'][k].get('name', '').replace('mixamorig:', ''); up = {c: i for i, q in enumerate(J['nodes']) for c in q.get('children', [])}; NECK, HEAD = .010, .026
def fall(k):
    while k is not None:
        if name(k) == 'Head': return HEAD
        if name(k) == 'Neck': return NECK
        k = up.get(k)
    return 0.
D_ = np.array([fall(k) for k in jt]); ibm = acc(J['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).astype('f8')      # rows are columns: world of a joint = inverse
def write(i, a): q = J['accessors'][i]; o = J['bufferViews'][q['bufferView']].get('byteOffset', 0) + q.get('byteOffset', 0); d = a.tobytes(); BIN[o:o + len(d)] = d
G = {name(k): np.linalg.inv(m) for k, m in zip(jt, ibm)}
for who, dy in (('Neck', NECK), ('Head', HEAD - NECK)):
    k = next(i for i in jt if name(i) == who); R = G[name(up[k])][:3, :3]; J['nodes'][k]['translation'] = (np.array(J['nodes'][k]['translation']) + np.array([0, -dy, 0]) @ np.linalg.inv(R)).tolist()
for i, d in enumerate(D_): m = np.linalg.inv(ibm[i]); m[3, 1] -= d; ibm[i] = np.linalg.inv(m)
for i, k in enumerate(jt):      # the lids of the drawn eye hinge deeper: cara.py, CZ
    if name(k).startswith('face_lid'): m = np.linalg.inv(ibm[i]); d = .0600 - m[3, 2]; m[3, 2] += d; ibm[i] = np.linalg.inv(m); J['nodes'][k]['translation'] = (np.array(J['nodes'][k]['translation']) + np.array([0, 0, d]) @ np.linalg.inv(G[name(up[k])][:3, :3])).tolist()
write(J['skins'][0]['inverseBindMatrices'], ibm.astype('<f4')); done = set()
for q in J['meshes'][0]['primitives']:
    a = q['attributes']
    if a['POSITION'] in done: continue
    done.add(a['POSITION']); P = acc(a['POSITION']).astype('f8'); P[:, 1] -= (D_[acc(a['JOINTS_0']).astype(int)] * acc(a['WEIGHTS_0'])).sum(1); P = P.astype('<f4'); write(a['POSITION'], P); J['accessors'][a['POSITION']].update(min=P.min(0).tolist(), max=P.max(0).tolist())
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(BIN)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(BIN), b'BIN\0') + BIN)
