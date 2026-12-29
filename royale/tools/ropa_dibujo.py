# second half of ropa.py (it runs inside it): the sheet of drawings, the bakes, the fishnets, and the file
FONT = HERE + '/../android/app/src/main/res/font/rajdhani_bold.ttf'; SS = 2
class Sheet:      # colour, height, roughness and metal drawn with the same strokes
    def __init__(s): s.s = [ca.ImageSurface(ca.FORMAT_RGB24, 2048 * SS, 2048 * SS) for _ in range(3)]; s.c = [ca.Context(q) for q in s.s]; [c.scale(SS, SS) for c in s.c]; [c.set_line_cap(1) or c.set_line_join(1) for c in s.c]
    def ink(s, f, col=None, hgt=None, rough=None, metal=None, a=1.):      # f draws a path and fills or strokes it
        for c, v in zip(s.c, (col, None if hgt is None else (hgt,) * 3, None if rough is None else (0, rough, metal or 0.))):
            if v is not None: c.save(); c.set_source_rgba(*v, a); f(c); c.restore()
    def get(s, i): q = np.frombuffer(s.s[i].get_data(), 'u1').reshape(2048 * SS, 2048 * SS, 4)[..., 2::-1].astype('f4') / 255; return cv2.resize(q, (N_, N_), interpolation=cv2.INTER_AREA)
D = Sheet(); LEA = (.165, .158, .166); box = lambda x, y, w, h_: (lambda c: (c.rectangle(x, y, w, h_), c.fill())); line = lambda p, w: (lambda c: (c.set_line_width(w), c.move_to(*p[0]), [c.line_to(*q) for q in p[1:]], c.stroke())); disc_ = lambda x, y, r: (lambda c: (c.arc(x, y, r, 0, 7), c.fill())); circ = lambda x, y, r, w: (lambda c: (c.set_line_width(w), c.new_sub_path(), c.arc(x, y, r, 0, 7), c.stroke())); shape_ = lambda p: (lambda c: (c.move_to(*p[0]), [c.line_to(*q) for q in p[1:]], c.close_path(), c.fill()))
D.ink(box(0, 0, 2048, 2048), LEA, .5, .50, 0); rg = np.random.default_rng(12); SIL = (.80, .80, .82); C = lambda n: CELL[n]
for n, c, r, m in (('leather', LEA, .50, 0), ('edge', (.24, .22, .225), .45, 0), ('silver', SIL, .27, 1), ('steel', (.62, .62, .65), .33, 1), ('gold', (.80, .60, .28), .33, 1), ('dark', (.120, .110, .115), .70, 0), ('lace', (.115, .108, .115), .78, 0), ('sole', (.13, .125, .13), .66, 0)): D.ink(box(*C(n)), c, .5, r, m)
def stitched(b, inset=5, dash=5, col=(.33, .31, .31)):      # edge pressed, a row of thread beside it
    x, y, w, h_ = b; D.ink(box(x, y, w, h_), LEA, .5, .50, 0); D.ink(lambda c: (c.rectangle(x + 1, y + 1, w - 2, h_ - 2), c.set_line_width(3), c.stroke()), (.34, .315, .32), .44, .34)
    D.ink(lambda c: (c.set_dash([dash, dash * .6]), c.rectangle(x + inset, y + inset, w - 2 * inset, h_ - 2 * inset), c.set_line_width(1.3), c.stroke()), col, .56, .7)
x, y, w, h_ = C('zip'); D.ink(box(x, y, w, h_), (.055, .050, .055), .5, .75, 0); D.ink(box(x, y + 7, w, 10), (.10, .10, .11), .45, .5, .6)
for k in range(0, w, 7): D.ink(box(x + k + 1, y + (6 if k // 7 % 2 else 8), 4.4, 10), SIL, .62, .28, 1)
def eyelet(cx, cy, r=5.2): D.ink(disc_(cx, cy, r + .3), SIL, .60, .27, 1); D.ink(circ(cx, cy, r * .72, 1), (.95, .95, .95), .66, .22, 1); D.ink(disc_(cx, cy, r * .50), (.02, .02, .02), .40, .9, 0)
for n, step, r in (('belt1', 21.5, 4.4), ('belt2', 18.5, 4.8)):
    x, y, w, h_ = C(n); stitched(C(n), 4, 4)
    for k in np.arange(x + 12, x + w - 6, step):
        if n == 'belt1' and min(abs(k - x), abs(k - x - w)) < 30: continue
        eyelet(k, y + h_ * .30, r); eyelet(k, y + h_ * .70, r)
stitched(C('strap'), 4, 5); stitched(C('hang'), 5, 5); [eyelet(C('hang')[0] + 90 + k * 60, C('hang')[1] + 24, 5) for k in range(3)]; stitched(C('cuff'), 6, 7); stitched(C('lapel'), 6, 6); stitched(C('collar'), 6, 6); stitched(C('yoke'), 6, 6); stitched(C('pocket'), 6, 5); x, y, w, h_ = C('pocket'); D.ink(line([(x + 6, y + h_ * .46), (x + w * .5, y + h_ * .74), (x + w - 6, y + h_ * .46)], 2.2), (.34, .315, .32), .40, .5)
for n, pl in PLATES.items():      # the edge of each piece: pressed, lighter where it wears, a row of thread inside
    x, y, w, h_ = C(n); q = np.array([(x + 2 + a * (w - 4), y + 2 + b * (h_ - 4)) for a, b in pl]); D.ink(box(x, y, w, h_), LEA, .5, .50, 0); D.ink(lambda c: (c.move_to(*q[0]), [c.line_to(*v) for v in q[1:]], c.close_path(), c.set_line_width(7), c.stroke()), (.40, .37, .375), .46, .33); m_ = q.mean(0); i_ = m_ + (q - m_) * (1 - 15 / np.maximum(np.linalg.norm(q - m_, axis=1, keepdims=True), 20)); D.ink(lambda c: (c.set_dash([6, 4]), c.move_to(*i_[0]), [c.line_to(*v) for v in i_[1:]], c.close_path(), c.set_line_width(1.8), c.stroke()), (.42, .40, .40), .56, .7)
    if n == 'pocket': D.ink(line([(x + 4, y + h_ * .42), (x + w * .5, y + h_ * .70), (x + w - 4, y + h_ * .42)], 3), (.40, .37, .375), .40, .45)
def pin(k, base, rim, m, art):
    x, y, w, h_ = C(f'pin{k}'); cx, cy = x + 32, y + 32; D.ink(box(x, y, w, h_), rim, .5, .3, m); D.ink(disc_(cx, cy, 26), base, .5, .30 if m else .36, m); D.ink(circ(cx, cy, 27.5, 3), tuple(min(1, v * 1.25) for v in rim), .58, .26, m); art(cx, cy)
petal = lambda cx, cy, n, r0, r1, col, hg=.6, wd=.32, ph=0: [D.ink(shape_([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * .6 * math.cos(a + wd), cy + r1 * .6 * math.sin(a + wd)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + r1 * .6 * math.cos(a - wd), cy + r1 * .6 * math.sin(a - wd))]), col, hg, .4) for a in (ph + q * 2 * math.pi / n for q in range(n))]
pin(0, (.40, .40, .42), (.66, .66, .69), 1, lambda x, y: (D.ink(circ(x, y, 19, 1.5), SIL, .6, .3, 1), petal(x, y, 8, 5, 16, (.78, .78, .80)), D.ink(disc_(x, y, 4), (.15, .15, .16), .4, .5, 1)))
pin(1, (.62, .13, .25), (.70, .22, .33), 0, lambda x, y: (petal(x, y, 5, 3, 19, (.93, .80, .82)), D.ink(disc_(x, y, 4.5), (.45, .06, .14), .62, .4)))
pin(2, (.10, .10, .11), (.55, .55, .58), 0, lambda x, y: (D.ink(disc_(x, y - 5, 11), (.86, .86, .84), .6, .5), D.ink(box(x - 6, y + 3, 12, 8), (.86, .86, .84), .6, .5), D.ink(disc_(x - 4.5, y - 4, 3.2), (.06, .06, .06), .4, .7), D.ink(disc_(x + 4.5, y - 4, 3.2), (.06, .06, .06), .4, .7)))
pin(3, (.42, .28, .10), (.78, .57, .25), 1, lambda x, y: (petal(x, y, 6, 2, 20, (.88, .68, .32), .62), D.ink(circ(x, y, 9, 2), (.92, .74, .38), .64, .3, 1)))
pin(4, (.36, .47, .55), (.62, .65, .68), 0, lambda x, y: [D.ink(line([(x + t, y + q * 9 + 5 * math.sin(t * .22 + q)) for t in range(-19, 20, 2)], 3), (.88, .92, .94), .57, .4) for q in (-1, 0, 1)])
pin(5, (.62, .13, .25), (.70, .22, .33), 0, lambda x, y: (petal(x, y, 4, 2, 20, (.93, .80, .82), ph=.78), petal(x, y, 4, 2, 13, (.55, .10, .20))))
pin(6, (.20, .10, .22), (.76, .60, .30), 1, lambda x, y: ([D.ink(circ(x + 10 * math.cos(q * 1.571), y + 10 * math.sin(q * 1.571), 9, 2), (.86, .70, .38), .62, .3, 1) for q in range(4)], D.ink(disc_(x, y, 5), (.60, .15, .32), .62, .2, 0)))
pin(7, (.30, .32, .31), (.58, .60, .58), 1, lambda x, y: [D.ink(circ(x, y, r, 2), (.72, .74, .72), .6, .3, 1) for r in (8, 15, 21)])
def patch(k, base, art, thread=(.62, .60, .58)):
    x, y, w, h_ = C(f'patch{k}'); D.ink(box(x, y, w, h_), LEA, .5, .42); D.ink(shape_([(x + 7 + rg.uniform(0, 3), y + 7), (x + w - 8, y + 6 + rg.uniform(0, 4)), (x + w - 6, y + h_ - 8), (x + 9, y + h_ - 6)]), base, .56, .85); art(x + w / 2, y + h_ / 2)
    for q in range(8):
        for px, py, dx, dy in ((x + 12 + q * 10, y + 7, 0, 1), (x + 12 + q * 10, y + h_ - 7, 0, 1), (x + 7, y + 12 + q * 10, 1, 0), (x + w - 7, y + 12 + q * 10, 1, 0)): D.ink(line([(px - dx * 5, py - dy * 5), (px + dx * 5, py + dy * 5)], 2.4), thread, .66, .8)
patch(0, (.34, .34, .35), lambda x, y: (D.ink(box(x - 24, y - 18, 20, 34), (.17, .17, .18), .5, .8), D.ink(box(x + 4, y - 18, 20, 12), (.62, .62, .62), .5, .8), D.ink(box(x + 4, y + 2, 20, 14), (.50, .50, .51), .5, .8)))
patch(1, (.075, .070, .075), lambda x, y: [(D.ink(line([(x - 27 * s, y - 27), (x + 27 * s, y + 27)], 7), (.80, .80, .79), .64, .5), [D.ink(disc_(x + a * 28 * s + q * 5, y + a * 28 - q * 5 * s, 5.5), (.80, .80, .79), .64, .5) for a in (-1, 1) for q in (-1, 1)]) for s in (1, -1)])
patch(2, (.16, .155, .16), lambda x, y: [D.ink(line([(x - 26, y + q * 11), (x + 26, y + q * 11 + rg.uniform(-3, 3))], 4), (.58, .57, .56), .6, .8) for q in (-2, -1, 0, 1, 2)])
patch(3, (.36, .06, .10), lambda x, y: [D.ink(shape_([(x - 20 + q * 13, y - 27), (x - 12 + q * 13, y - 24), (x - 18 + q * 13 + 5, y + 27)]), (.86, .80, .78), .6, .7) for q in range(4)])
# ---- the shirt: our own band
bx, by, bw, bh_ = TE; sx = lambda x: bx + 6 + (x + .128) / .256 * (bw - 12); sy = lambda y: by + 6 + (1.40 - y) / .35 * (bh_ - 12); D.ink(box(*TE), (.180, .166, .162), .5, .88); PRT = (.70, .68, .64); from PIL import ImageFont, ImageDraw
L = Image.new('L', (1400, 420)); g_ = ImageDraw.Draw(L); ft = ImageFont.truetype(FONT, 250); txt = 'LOODLINE'; wd_ = [g_.textlength(c, font=ft) for c in txt]; px = (1400 - sum(wd_) + 14 * 7) / 2; rgl = np.random.default_rng(77)
for k, c in enumerate(txt):
    e = abs(k - 3.5) / 3.5; q = Image.new('L', (260, 420)); ImageDraw.Draw(q).text((130, 200 + 0), c, font=ft, fill=255, anchor='mm'); q = q.resize((260, int(420 * (1 + .22 * e)))).crop((0, int(42 * e), 260, int(42 * e) + 420)); L.paste(255, (int(px + wd_[k] / 2 - 130), 0), q); px += wd_[k] - 14
g_ = ImageDraw.Draw(L)
for k in range(150):      # thorns grow out of the letters, roots hang from them
    x = rgl.uniform(120, 1280); a = np.asarray(L)[:, int(x)]; on_ = np.where(a > 128)[0]
    if len(on_) == 0: continue
    up__ = rgl.random() < .5; y = on_[0] + 6 if up__ else on_[-1] - 6; ln = rgl.uniform(18, 62) * (1.5 if rgl.random() < .15 else 1); g_.polygon([(x - 5, y), (x + 5, y), (x + rgl.normal(0, 9), y + (-ln if up__ else ln))], fill=255)
for s in (-1, 1): g_.polygon([(700 + s * 545, 190), (700 + s * 690, 120), (700 + s * 560, 235)], fill=255); g_.polygon([(700 + s * 540, 230), (700 + s * 660, 330), (700 + s * 520, 262)], fill=255)
g_.polygon([(686, 270), (714, 270), (700, 415)], fill=255); L = np.asarray(L.resize((int(1400 * SS * .40), int(420 * SS * .40)), Image.LANCZOS)).astype('f4') / 255
def stamp(a, cx, cy, col):      # a grey picture printed in one colour
    H_, W_ = a.shape; b = np.zeros((H_, W_, 4), 'u1'); v = np.clip(a, 0, 1); b[..., 3] = v * 255
    for i, c in enumerate(col[::-1]): b[..., i] = v * c * 255
    s = ca.ImageSurface.create_for_data(memoryview(np.ascontiguousarray(b)).cast('B'), ca.FORMAT_ARGB32, W_, H_); c = D.c[0]; c.save(); c.translate(cx - W_ / 2 / SS, cy - H_ / 2 / SS); c.scale(1 / SS, 1 / SS); c.set_source_surface(s, 0, 0); c.paint(); c.restore()
stamp(L, sx(.002), sy(1.290), PRT); PH, PW = int(262 * SS), int(400 * SS); yy_, xx_ = np.mgrid[0:PH, 0:PW].astype('f4'); u_, v__ = xx_ / PW, yy_ / PH; moon = ss(.300, .288, np.hypot((u_ - .5) * PW / PH, v__ - .34)); sky = .20 * (1 - v__); ph_ = np.maximum(sky, moon * .9)
for k, (x0, w0, h0) in enumerate(((.02, .10, .42), (.13, .07, .30), (.21, .09, .50), (.70, .10, .46), (.81, .07, .34), (.89, .10, .52))): ph_[(u_ > x0) & (u_ < x0 + w0) & (v__ > 1 - h0)] = .30; ph_[(u_ > x0 + .012) & (u_ < x0 + w0 - .012) & (v__ > 1 - h0 + .02) & (np.sin(u_ * 260) > .3) & (np.sin(v__ * 150 + k) > .4)] = .62
for k, (cx, hh, hood) in enumerate(((.20, .60, 1), (.40, .66, 0), (.60, .63, 2), (.80, .68, 0))):      # four people nobody has seen the face of
    y0 = 1 - hh; d_ = np.hypot((u_ - cx) * PW / PH / .080, (v__ - y0 - .09) / .098); hd = d_ < 1; nk_ = (np.abs(u_ - cx) < .022) & (v__ > y0 + .13) & (v__ < y0 + .24); sh = .100 * ss(y0 + .18, y0 + .30, v__) ** .5 + .012 * np.sin(v__ * 24 + k); bd = (np.abs(u_ - cx) < sh) & (v__ > y0 + .18); hair_ = (np.hypot((u_ - cx) * PW / PH / .105, (v__ - y0 - .085) / .125) < 1) | ((np.abs(u_ - cx) < .055) & (v__ > y0 + .08) & (v__ < y0 + (.34 if hood == 2 else .10))) if hood else hd; dark_ = hair_ | hd | nk_ | bd; ph_[dark_] = .045; rimn = cv2.dilate(dark_.astype('u1'), np.ones((3, 3), 'u1')) - dark_.astype('u1'); ph_[rimn > 0] = .80; ph_[bd & (np.abs(np.abs(u_ - cx) - .03 - (v__ - y0 - .2) * .10) < .004)] = .55; ph_[hd & (u_ > cx + .012) & (d_ > .62) & (hood != 1)] = .45
ph_ *= (.80 + .20 * np.sin(yy_ * 1.05)) * ss(0, .06, u_) * ss(1, .94, u_) * ss(1., .90, v__ + .02 * np.sin(u_ * 60)); stamp(ph_, sx(.002), sy(1.176), PRT)
for k in range(26): x, y = rg.uniform(bx, bx + bw), rg.uniform(by, by + bh_); D.ink(line([(x, y), (x + rg.normal(0, 14), y + rg.normal(0, 14))], .8), (.180, .166, .162), .47, .9, a=.8)      # cracks of a print that has been washed many times
# ---- boots: seams, welt, tread
x, y, w, h_ = BF; D.ink(box(x, y + h_ * .49 * (1 - .034 / .125), w, h_ * .49 * .034 / .125 + 6), (.120, .115, .120), .5, .68); D.ink(box(x + w * .5, y + h_ * .5, w * .5, h_ * .5), (.10, .097, .10), .5, .75); D.ink(line([(x, y + h_ * .49 * (1 - .036 / .125)), (x + w, y + h_ * .49 * (1 - .036 / .125))], 3), (.32, .30, .31), .42, .5)
# ---------------------------------------------------------------- to numbers
A = D.get(0); H_ = D.get(1)[..., 0]; RM = D.get(2); ROUGH, METAL = RM[..., 1], RM[..., 2]; gy, gx = np.mgrid[0:N_, 0:N_].astype('f4') * 2048 / N_; NI = lambda k, s: cv2.GaussianBlur(np.random.default_rng(s).normal(size=(N_, N_)).astype('f4'), (0, 0), k * N_ / 2048) * k * 3.5 * N_ / 2048
inb = lambda b: ((gx >= b[0]) & (gx < b[0] + b[2]) & (gy >= b[1]) & (gy < b[1] + b[3]))
# tartan: two sets of threads over each other, a twill between
def sett(t):
    t = t % 1.; red, dred, blk, wht, rose = [np.array(c, 'f4') for c in ((.63, .085, .125), (.36, .050, .085), (.055, .045, .055), (.80, .74, .72), (.70, .32, .33))]; c = np.broadcast_to(red, t.shape + (3,)).copy()
    for a, b, k in ((.02, .10, dred), (.30, .60, blk), (.60, .68, dred), (.24, .30, dred)): c[(t >= a) & (t < b)] = k
    for m_, wd, k in ((.405, .012, wht), (.455, .012, wht), (.80, .008, blk), (.875, .008, blk), (.18, .006, blk)): c[np.abs(t - m_) < wd] = k
    return c
m = inb(SK); u = (gx - SK[0] - 6) / (SK[2] - 12); v = (gy - SK[1] - 6) / (SK[3] - 12); Pu, Pv = 12, 2.95; tw = ((gx + gy) % 4 < 2)[..., None]; tc = np.where(tw, .62 * sett(u * Pu + .22) + .38 * sett(v * Pv + .1), .38 * sett(u * Pu + .22) + .62 * sett(v * Pv + .1)); ph2 = (u * PL) % 1; ao = 1 - .62 * np.exp(-((ph2 - .985) / .045) ** 2) - .30 * np.exp(-((ph2 - .02) / .03) ** 2); ao = ao * (.80 + .20 * ss(.0, .3, v)) * (1 - .35 * ss(.16, .02, v)); hemline = np.exp(-((v - .957) / .003) ** 2); tc = tc * (1 + .05 * NI(1.2, 4))[..., None] * (1 - .35 * hemline)[..., None]; A[m] = (np.clip(tc, 0, 1) * ao[..., None] ** .8)[m]; ROUGH[m] = .86; METAL[m] = 0; H_[m] = (.5 + .03 * np.sin((gx + gy) * np.pi / 2) - .06 * hemline)[m]
lea = (METAL < .3) & ~m & ~inb(TE); peb = NI(1.6, 7); wear = NI(26, 8); A = A * (1 + (.035 * peb + .045 * wear) * lea)[..., None]; ROUGH = np.clip(ROUGH + (.02 * peb + .018 * wear) * lea, .05, 1); H_ = H_ + .006 * peb * lea; te = inb(TE); A = A * (1 + (.05 * NI(1.0, 9) + .09 * NI(18, 10)) * te)[..., None]; H_ = H_ + te * .012 * np.sin(gx * np.pi / 1.5) * np.sin(gy * np.pi / 1.5)
H_ = H_.astype('f4'); A = A.astype('f4'); dx = cv2.Sobel(H_, cv2.CV_32F, 1, 0) / 8; dy = cv2.Sobel(H_, cv2.CV_32F, 0, 1) / 8; K_ = 6.5; NM = np.dstack([-dx * K_, dy * K_, np.ones_like(H_)])
# ---------------------------------------------------------------- bakes
exec(_s[_s.index('def bake(light'):_s.index('def clay(')].replace('cage_extrusion=.0016, max_ray_distance=.0040', 'cage_extrusion=.0050, max_ray_distance=.0110'))
lights = [s[0] for s in shells]; todo = [(l, h_, B) for (l, h_), B in zip(shells, ((JT, JL, JR), (TE,)))] + [(Mesh(boot_light.P, boot_light.W, boot_light.F, BU), boot_heavy, (BS, BF))]
for l, h2, B in todo:
    r = bake(l, h2, N_).astype('f4') * 2 - 1; m = np.zeros((N_, N_), bool)
    for b in B: m |= inb(b)
    r = np.where((r[..., 2:] < .15), np.array([0, 0, 1.], 'f4'), r); r[..., :2] /= np.maximum(r[..., 2:], .2); NM[..., :2] += r[..., :2] * m[..., None]; bend_ = cv2.GaussianBlur(cv2.Sobel(r[..., 0], cv2.CV_32F, 1, 0, ksize=5) - cv2.Sobel(r[..., 1], cv2.CV_32F, 0, 1, ksize=5), (0, 0), 2.5 * N_ / 2048) / 40; A = A * (1 + np.clip(-bend_ * 2.2, -.45, .55) * m)[..., None]; print('baked', B, float(np.abs(r[..., :2][m]).mean()).__round__(3), flush=True)      # the crests of the folds catch the light, the valleys keep it, as in the drawing
NM = unit(NM) * .5 + .5; ORM_ = np.dstack([np.ones_like(H_), np.clip(ROUGH, .04, 1), np.clip(METAL, 0, 1)]); A = np.clip(A, 0, 1)
# ---------------------------------------------------------------- fishnets and shorts, painted on her legs
import numba as nb
_e = open(HERE + '/ella.py').read(); exec(_e[_e.index('@nb.njit(cache=True)\ndef _raster'):_e.index('class Chart:')].replace('cache=True', 'cache=False'))
lg = Q['calle_piel_piernas']; mt = next(m for m in J['materials'] if m['name'] == 'calle_piel_piernas'); ib = J['textures'][mt['pbrMetallicRoughness']['baseColorTexture']['index']]['source']; LB = picture(ib).copy(); n_ = LB.shape[0]; uv = lg.U.reshape(-1, 2); who, bar = _raster(uv.astype('f8'), np.arange(len(uv)).reshape(-1, 3), n_); ty, tx = np.where(who >= 0); t = who[ty, tx]; p = (lg.P[lg.F[t]] * bar[ty, tx][..., None]).sum(1); s = np.sign(p[:, 0]); y = p[:, 1]; kn = np.where(s[:, None] > 0, joint['LeftLeg'], joint['RightLeg']); an = np.where(s[:, None] > 0, joint['LeftFoot'], joint['RightFoot']); hi_ = np.where(s[:, None] > 0, joint['LeftUpLeg'], joint['RightUpLeg']); f = np.clip((y - an[:, 1]) / (kn[:, 1] - an[:, 1]), 0, 1)[:, None]; g2 = np.clip((y - kn[:, 1]) / (hi_[:, 1] - kn[:, 1]), 0, 1)[:, None]; axis = np.where(y[:, None] < kn[:, 1:2], an + (kn - an) * f, kn + (hi_ - kn) * g2) + [0, 0, -.012]; r = np.maximum(np.hypot(p[:, 0] - axis[:, 0], p[:, 2] - axis[:, 2]), .02); phi = np.arctan2(p[:, 0] - axis[:, 0], p[:, 2] - axis[:, 2])
cells_, tall = 24, .0205; q = phi / (2 * np.pi) * cells_; w = y / tall + .012 * np.sin(y * 60 + phi * 3); gr = np.sqrt((cells_ / (2 * np.pi * r)) ** 2 + 1 / tall ** 2); far = lambda v: np.abs(v - np.round(v)) / gr; cover = np.maximum(ss(.00105, .00055, far(q + w)), ss(.00105, .00055, far(q - w))); holes = np.zeros(len(p)); rimh = np.zeros(len(p))
for side, hx, hy, rx_, ry_ in ((-1, -.088, .592, .024, .017), (1, .118, .645, .021, .014), (1, .090, .492, .021, .019)): d_ = np.sqrt(((p[:, 0] - hx) / rx_) ** 2 + ((y - hy) / ry_) ** 2 + .0) + (p[:, 2] < axis[:, 2]) * 9 + (s != side) * 9; d_ = d_ + .05 * np.sin(np.arctan2(y - hy, p[:, 0] - hx) * 7); holes = np.maximum(holes, ss(1.04, .97, d_)); rimh = np.maximum(rimh, np.exp(-((d_ - 1.0) / .035) ** 2))
cover = np.maximum(cover * (1 - holes), rimh); short = ss(.798, .802, y); cover = np.maximum(cover * .93, 0) * ss(.08, .1, y); col = LB[ty, tx]; col = col * (1 - .10 * (1 - holes))[:, None]; col = col * (1 - cover[:, None]) + np.array([.050, .043, .050]) * cover[:, None]; col = col * (1 - short[:, None]) + np.array([.055, .050, .055]) * short[:, None]; on = np.zeros((n_, n_), 'u1'); on[ty, tx] = 1; LB[ty, tx] = col; k = np.ones((3, 3), 'f4')
for _ in range(10): ww = cv2.filter2D(on.astype('f4'), -1, k); c = cv2.filter2D(LB * on[..., None], -1, k); nw = (ww > 0) & (on == 0); LB[nw] = (c / np.maximum(ww, 1e-6)[..., None])[nw]; on[nw] = 1
# ---------------------------------------------------------------- the skin under the clothes goes
def without(m, g): k = g(m.P[m.F].mean(1)); f = m.F[~k]; u, i = np.unique(f, return_inverse=True); return Mesh(m.P[u], m.W[u], i.reshape(-1, 3), m.U[~k])
def under(c):
    x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]; g = (y < 1.325) & (x < .165) & (y > .95) | (y < 1.392) & (z < -.015) & (x < .165)
    for o in (1, -1): t, r = arm(c, o); tf, rf = arm(c, o, 'ForeArm', 'Hand'); g |= (c[:, 0] * o > .125) & (t > -.35) & (tf < .27) & (np.minimum(r, rf) < .075) & (y > 1.02) & (y < 1.375)
    return g
skin_ = without(Q['calle_piel'], under); legs_ = without(lg, lambda c: (c[:, 1] > .915) | (c[:, 1] < .295)); q = cKDTree(Q['calle_piel'].P[Q['calle_piel'].F].mean(1)).query([.0, 1.36, .07])[1]; BELLY.U = np.broadcast_to(Q['calle_piel'].U[q].mean(0), BELLY.U.shape).copy(); skin_ = merge(skin_, BELLY); print('skin', len(skin_.F), 'legs', len(legs_.F))
def unweld(m, N=None): N = m.normals() if N is None else N; key = np.concatenate([m.F.reshape(-1, 1), np.round(m.U.reshape(-1, 2) * 2 ** 18).astype('i8')], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); at_ = m.F.ravel()[first]; return m.P[at_], N[at_], m.U.reshape(-1, 2)[first], m.W[at_], inv.ravel().reshape(-1, 3)
all_ = [unweld(l) for l in lights + boots] + bits; off = np.cumsum([0] + [len(a[0]) for a in all_]); CL = [np.concatenate([np.asarray(a[k]) for a in all_]) for k in range(4)] + [np.concatenate([a[4] + b for a, b in zip(all_, off)])]; print('clothes', len(CL[4]), 'triangles', len(CL[0]), 'points')
N1 = Q['calle_piel'].normals(); nt = cKDTree(Q['calle_piel'].P); d_, i_ = nt.query(skin_.P); NS = skin_.normals(); NS[d_ < 1e-6] = N1[i_[d_ < 1e-6]]; N2 = lg.normals(); d_, i_ = cKDTree(lg.P).query(legs_.P); NL = N2[i_]
NEW = {'calle_piel': unweld(skin_, NS), 'calle_piel_piernas': unweld(legs_, NL), 'calle_vestido': CL}
# ---------------------------------------------------------------- the file again
out = bytearray(); views, accs = [], []
def add(b, target=None): out.extend(b'\0' * (-len(out) % 4)); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), **({'target': target} if target else {}))); out.extend(b); return len(views) - 1
def put(v, kind, target, **k): v = np.ascontiguousarray(v); accs.append(dict(bufferView=add(v.tobytes(), target), componentType={'f4': 5126, 'u1': 5121, 'u2': 5123, 'u4': 5125}[v.dtype.str[1:]], count=len(v), type=kind, **k)); return len(accs) - 1
remap = {}
def keep(i):
    if i not in remap: a = dict(J['accessors'][i]); v = J['bufferViews'][a['bufferView']]; a['bufferView'] = add(acc(i).tobytes(), v.get('target')); a.pop('byteOffset', None); accs.append(a); remap[i] = len(accs) - 1
    return remap[i]
def png(a): f = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f, 'PNG'); return f.getvalue()
J['meshes'][0]['primitives'] = [q for q in J['meshes'][0]['primitives'] if J['materials'][q['material']]['name'] != 'calle_ropa']; imgs = {ib: png(LB)}; io_ = J['textures'][next(m for m in J['materials'] if m['name'] == 'calle_piel')['pbrMetallicRoughness']['metallicRoughnessTexture']['index']]['source']; imgs[io_] = png(picture(io_) * [1, 1, .30]);      # the shade in it was that of the dress
srci = lambda t: J['textures'][t['index']]['source']
for q in J['meshes'][0]['primitives']:
    name = J['materials'][q['material']]['name']
    if name not in NEW: q['attributes'] = {k: keep(v) for k, v in q['attributes'].items()}; q['indices'] = keep(q['indices']); continue
    P, N, U, W, F = NEW[name]; k = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, k, 1); ww = ww / np.maximum(ww.sum(1, keepdims=True), 1e-9); P = np.asarray(P).astype('f4')
    q['attributes'] = dict(POSITION=put(P, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=put(unit(np.asarray(N, 'f8')).astype('f4'), 'VEC3', 34962), TEXCOORD_0=put(np.asarray(U).astype('f4'), 'VEC2', 34962), JOINTS_0=put(k.astype('u1'), 'VEC4', 34962), WEIGHTS_0=put(ww.astype('f4'), 'VEC4', 34962)); q['indices'] = put(np.asarray(F).astype('u2' if len(P) < 65535 else 'u4').ravel(), 'SCALAR', 34963)
for m in J['materials']:
    if m['name'] == 'calle_vestido': m['name'] = 'punk_ropa'; m['doubleSided'] = True; m['pbrMetallicRoughness'].update(metallicFactor=1, roughnessFactor=1); imgs[srci(m['pbrMetallicRoughness']['baseColorTexture'])] = png(A); imgs[srci(m['pbrMetallicRoughness']['metallicRoughnessTexture'])] = png(cv2.resize(ORM_, (N_ // 2, N_ // 2), interpolation=cv2.INTER_AREA)); imgs[srci(m['normalTexture'])] = png(NM); m['normalTexture'].pop('scale', None)
for s in J['skins']: s['inverseBindMatrices'] = keep(s['inverseBindMatrices'])
for i, im in enumerate(J['images']):
    v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); b = imgs.get(i) or BIN[o:o + v['byteLength']]; im['mimeType'] = 'image/png' if i in imgs else im['mimeType']; im['bufferView'] = add(b)
J['accessors'], J['bufferViews'], J['buffers'] = accs, views, [dict(byteLength=len(out))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.extend(b'\0' * (-len(out) % 4)); open(DST, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out); print('written', DST, os.path.getsize(DST) // 1024, 'KB'); cv2.imwrite('/tmp/ropa_base.png', A[..., ::-1] * 255)
