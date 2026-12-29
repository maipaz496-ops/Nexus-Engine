"""The world as a map to look at: python3 mundo/tools/mapa.py data_dir out.jpg"""
import json, math, sys, numpy as np, cv2, cairocffi as ca
from scipy import ndimage as nd
D, OUT = sys.argv[1:3]; Z = np.load(D + '/mundo.npz'); J = json.load(open(D + '/mundo.json')); z = Z['altura']; H, W = z.shape; S = 2.6; w, h = int(W * S), int(H * S); up = lambda a, m=cv2.INTER_CUBIC: cv2.resize(a.astype('f4'), (w, h), interpolation=m); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
COL = np.array([(150, 186, 96), (232, 168, 186), (196, 208, 206), (186, 158, 116), (236, 206, 136), (58, 132, 78), (70, 134, 94), (138, 168, 122), (108, 80, 78), (120, 142, 112), (212, 186, 98)], 'f4'); one = np.stack([nd.gaussian_filter((Z['tierra'] == i).astype('f4'), 9) for i in range(len(COL))]); one /= one.sum(0); base = np.stack([up((one * COL[:, None, None, c]).sum(0)) for c in range(3)], -1)
hz = up(z); land = hz > 0; rng = np.random.default_rng(3); grain = cv2.GaussianBlur(rng.standard_normal((h, w)).astype('f4'), (0, 0), 1.6) * 3; tuft = cv2.GaussianBlur(rng.standard_normal((h, w)).astype('f4'), (0, 0), 7) * 9
px = 50 / S; gy, gx = np.gradient(nd.gaussian_filter(hz, 1.0) * 2.4, px); n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=-1, keepdims=True); sun = np.array([-.55, -.62, .56]); shade = np.clip((n @ sun) / .56, 0, 1.9); steep = np.hypot(gx, gy)
c = base * (1 + .035 * grain + .02 * tuft)[..., None]; rock = np.array([142, 132, 124], 'f4'); k = ss(.9, 2.0, steep) * ss(200, 700, hz) * .75; c = c * (1 - k[..., None]) + rock * k[..., None]; s = up(Z['nieve']) * ss(2.4, 1.2, steep * .8) * .95; c = c * (1 - s[..., None]) + np.array([244, 248, 252], 'f4') * s[..., None]
lava = ss(700, 1300, hz) * (up((Z['tierra'] == 8).astype('f4')) > .5); glow = ss(.55, .9, cv2.GaussianBlur(np.random.default_rng(8).standard_normal((h, w)).astype('f4'), (0, 0), 9) * 22 * .5 + .35) * ss(500, 1100, hz) * (up((Z['tierra'] == 8).astype('f4')) > .5); c = c * (1 - .35 * lava[..., None]); c = c * (.42 + .58 * shade)[..., None] * np.array([1.02, 1., .97]) + (1 - np.clip(shade, 0, 1))[..., None] * np.array([6, 10, 26])
c = c * (1 - .8 * glow[..., None]) + np.array([255, 104, 36], 'f4') * .8 * glow[..., None]
beach = ss(26, 2, hz) * ss(1.2, .3, steep) * land; c = c * (1 - .7 * beach[..., None]) + np.array([240, 224, 180], 'f4') * .7 * beach[..., None]
depth = np.clip(-hz, 0, 420); t = ss(0, 260, depth); sea = np.array([112, 196, 206], 'f4') * (1 - t[..., None]) + np.array([26, 74, 118], 'f4') * t[..., None]; ds = nd.distance_transform_edt(~land) * px / 1000; wave = (np.abs((ds * 2.2) % 1 - .5) < .07) * ss(1.7, .1, ds) * .35; sea = sea * (1 - wave[..., None]) + 255 * wave[..., None]; sea *= (1 + .012 * tuft)[..., None]
img = np.where(land[..., None], c, sea); lk = up(Z['lago'].astype('f4')) > .5; img[lk] = (72, 158, 186); lr = lk & ~nd.binary_erosion(lk, iterations=2); img[lr] = (44, 104, 130)
r = Z['rio']; R = np.zeros((h, w), 'f4')
for lo, th in ((3200, 1.6), (9000, 2.4), (24000, 3.6), (70000, 5.2)): m = up((r > lo).astype('f4'), cv2.INTER_LINEAR); R = np.maximum(R, np.clip((cv2.GaussianBlur(m, (0, 0), 1.2) - .16) * 6, 0, 1) if th < 2 else np.clip(cv2.GaussianBlur((m > .4).astype('f4'), (0, 0), th * .55) * 2.6, 0, 1))
R *= land; img = img * (1 - .95 * R[..., None]) + np.array([66, 152, 188], 'f4') * .95 * R[..., None]; edge = land ^ nd.binary_erosion(land, iterations=2); img[edge] = img[edge] * .35 + np.array([40, 52, 60]) * .65
# clouds of the edge of the world
yy, xx = np.mgrid[0:h, 0:w].astype('f4'); e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) * px / 1000; fog = np.clip(ss(1.5, .0, e + .5 * cv2.GaussianBlur(rng.standard_normal((h // 8, w // 8)).astype('f4'), (0, 0), 6).repeat(8, 0).repeat(8, 1)[:h, :w] * 9 if h % 8 == 0 and w % 8 == 0 else e), 0, 1) * .85; img = img * (1 - fog[..., None]) + np.array([232, 236, 244], 'f4') * fog[..., None]
M, TOP, BOT = 70, 250, 330; PW, PH = w + 2 * M, h + TOP + BOT; page = np.full((PH, PW, 3), (24, 28, 44), 'f4'); page[TOP:TOP + h, M:M + w] = np.clip(img, 0, 255); buf = np.zeros((PH, PW, 4), 'u1'); buf[..., :3] = page[..., ::-1].clip(0, 255); buf[..., 3] = 255
sf = ca.ImageSurface.create_for_data(bytearray(buf.tobytes()), ca.FORMAT_ARGB32, PW, PH); c = ca.Context(sf); at = lambda p: (M + p[0] * 1000 / 50 * S, TOP + p[1] * 1000 / 50 * S); SER, SAN = 'DejaVu Serif', 'DejaVu Sans'
def text(s, x, y, size, col=(1, 1, 1), bold=True, serif=False, halo=0, center=True, a=1.):
    c.select_font_face(SER if serif else SAN, ca.FONT_SLANT_NORMAL, ca.FONT_WEIGHT_BOLD if bold else ca.FONT_WEIGHT_NORMAL); c.set_font_size(size); q = c.text_extents(s); x = x - q[2] / 2 - q[0] if center else x; c.move_to(x, y); c.text_path(s)
    if halo: c.set_source_rgba(.06, .08, .14, .82); c.set_line_width(halo); c.set_line_join(1); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.fill(); return q[2]
def line(P, wd, col, dash=None):
    c.set_line_width(wd); c.set_line_cap(1); c.set_line_join(1); c.set_dash(dash or []); c.set_source_rgba(*col); Q = np.array(P, float); Q = nd.gaussian_filter1d(Q, 2.2, axis=0, mode='nearest'); [(c.line_to if i else c.move_to)(M + (q[1] + .5) * S, TOP + (q[0] + .5) * S) for i, q in enumerate(Q)]; c.stroke(); c.set_dash([])
for P in J['sendas']: line(P, 2.2, (.30, .20, .12, .55), [6, 6])
for P in J['caminos']: line(P, 6.5, (.22, .14, .10, .70)); line(P, 3.4, (.96, .86, .64, .95))
def gem(x, y, r, col, rim=(.05, .10, .20)):
    c.move_to(x, y - r * 1.35); c.line_to(x + r, y); c.line_to(x, y + r * 1.35); c.line_to(x - r, y); c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*rim); c.set_line_width(max(1.6, r * .22)); c.stroke()
for v in J['pueblos']: x, y = at(v['km']); c.rectangle(x - 5, y - 3, 10, 8); c.move_to(x - 8, y - 2); c.line_to(x, y - 10); c.line_to(x + 8, y - 2); c.close_path(); c.set_source_rgb(.98, .92, .80); c.fill_preserve(); c.set_source_rgb(.25, .14, .10); c.set_line_width(1.6); c.stroke()
for p in J['portales']:
    if p['tipo'] == 'campo': gem(*at(p['km']), 7, (.40, .92, 1.))
def cave(x, y, r): c.arc(x, y, r, math.pi, 0); c.line_to(x + r, y + r * .8); c.line_to(x - r, y + r * .8); c.close_path(); c.set_source_rgb(.20, .10, .30); c.fill_preserve(); c.set_source_rgb(.86, .66, 1.); c.set_line_width(3.2); c.stroke()
NAMES = dict(zip([t['nombre'] for t in J['tierras']], [(20, 36.2), (33.2, 25.2), (8.6, 10.8), (10.6, 23.6), (11, 49.2), (34.6, 47.6), (21.8, 21.2), (24.2, 14.2), (36, 6.0), (26.8, 46), (20.6, 54.0)]))
for u in J['subterraneos']: cave(*at(u['km']), 12)
for k in J['ciudades']:
    x, y = at(k['km']); c.arc(x, y, 15, 0, 7); c.set_source_rgb(.10, .12, .22); c.fill_preserve(); c.set_source_rgb(1, .84, .42); c.set_line_width(4); c.stroke(); gem(x, y, 7, (1, .92, .66), (.10, .12, .22))
for t in J['tierras']: x, y = at(NAMES[t['nombre']]); text(t['nombre'].upper(), x, y, 40 if len(t['nombre']) < 14 else 32, (1, .97, .88), serif=True, halo=9)
for k in J['ciudades']: x, y = at(k['km']); text(k['nombre'], x, y + 40, 25, (1, .88, .52), halo=6)
for u in J['subterraneos']: x, y = at(u['km']); text(u['nombre'], x, y + 31, 19, (.92, .80, 1.), halo=5)
c.rectangle(M, TOP, w, h); c.set_source_rgb(.92, .78, .48); c.set_line_width(6); c.stroke(); c.rectangle(M - 13, TOP - 13, w + 26, h + 26); c.set_line_width(2); c.stroke()
text('EL MUNDO DE VIKA', PW / 2, 118, 84, (1, .93, .78), serif=True); text(f"43 km x 63 km  ·  {J['tierra_firme_km2']} km² de tierra  ·  11 regiones  ·  11 ciudades  ·  {len(J['pueblos'])} pueblos  ·  {len(J['portales'])} portales", PW / 2, 186, 33, (.80, .86, .98), bold=False)
y0 = TOP + h + 74; x = M + 40
def item(draw, s):
    global x
    draw(x, y0 - 9); x += 30; x += text(s, x, y0, 28, (.92, .94, 1), bold=False, center=False) + 62
item(lambda x, y: (c.arc(x, y, 13, 0, 7), c.set_source_rgb(.10, .12, .22), c.fill_preserve(), c.set_source_rgb(1, .84, .42), c.set_line_width(4), c.stroke()), 'Ciudad'); item(lambda x, y: (c.rectangle(x - 5, y - 3, 10, 8), c.move_to(x - 8, y - 2), c.line_to(x, y - 10), c.line_to(x + 8, y - 2), c.close_path(), c.set_source_rgb(.98, .92, .80), c.fill()), 'Pueblo'); item(lambda x, y: gem(x, y, 9, (.40, .92, 1.)), 'Portal'); item(lambda x, y: cave(x, y, 12), 'Entrada subterránea'); item(lambda x, y: (c.move_to(x - 16, y), c.line_to(x + 16, y), c.set_source_rgb(.96, .86, .64), c.set_line_width(5), c.stroke()), 'Camino')
km = 1000 / 50 * S; X0, Y0 = M + 40, y0 + 88; [(c.rectangle(X0 + i * 5 * km, Y0, 5 * km, 14), c.set_source_rgb(*((1, .9, .66) if i % 2 == 0 else (.40, .44, .58))), c.fill()) for i in range(4)]; [text(f'{i * 5} km', X0 + i * 5 * km, Y0 + 50, 26, (.92, .94, 1), bold=False) for i in range(5)]
text('Alrededor: el Velo, una muralla de niebla.', X0 + 20 * km + 90, Y0 + 8, 29, (.80, .86, .98), bold=False, center=False); text('Afuera hay más tierras: solo se llega por portales.', X0 + 20 * km + 90, Y0 + 48, 29, (.80, .86, .98), bold=False, center=False)
a = np.frombuffer(bytes(sf.get_data()), 'u1').reshape(PH, PW, 4)[..., :3]; cv2.imwrite(OUT, a, [1, 93]); print(PW, PH)
