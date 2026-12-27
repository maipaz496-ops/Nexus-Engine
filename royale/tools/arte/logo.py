"""The opening: the mark of Aether Interactive draws itself, closes with a blow, and presents.  python3 royale/tools/arte/logo.py [t,t,..]  ->  res/raw/apertura.mp4 (or stills in /tmp/logo.jpg)"""
import cv2, math, numpy as np, os, subprocess, sys, wave
import cairocffi as ca
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); OUT = D + '/../../android/app/src/main/res/raw'; W, H, FPS, END = 1600, 720, 30, 5.0; K = 720 / 1170; CX = 800
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); out = lambda a, b, x: 1 - (1 - min(1, max(0, (x - a) / (b - a)))) ** 3
P = lambda x, y: (CX + (x - 1266) * K, y * K); APEX, BL, BR = P(1266, 225), P(1056, 529), P(1476, 529); IA, IL, IR = P(1266, 377), P(1207, 471), P(1326, 471); T = [P(1187, 471), P(1346, 471), P(1379, 529), P(1152, 529)]
def layer(f):
    s = ca.ImageSurface(ca.FORMAT_A8, W, H); c = ca.Context(s); f(c); s.flush(); return np.ndarray((H, s.get_stride()), 'u1', s.get_data())[:, :W].astype('f4') / 255
def poly(c, q): c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path(); c.fill()
BODY = layer(lambda c: poly(c, [APEX, BR, BL])); INNER = layer(lambda c: poly(c, [IA, IR, IL])); BAR = layer(lambda c: poly(c, T))
FT = '/usr/share/fonts/truetype/sora-latin-%s-normal.ttf'
def word(s, wt, x0, x1, base, cap):      # letters one by one, spread to the width of the original
    big = ImageFont.truetype(FT % wt, 200); k = cap / (-big.getbbox('H', anchor='ls')[1]); f = ImageFont.truetype(FT % wt, 200 * k); w = [f.getlength(c) for c in s]; b0 = f.getbbox(s[0], anchor='ls')[0]; bl = f.getbbox(s[-1], anchor='ls'); gap = ((x1 - x0) - sum(w[:-1]) + b0 - bl[2]) / (len(s) - 1); x = x0 - b0; L = []
    for c, v in zip(s, w): L.append((c, x)); x += v + gap
    return f, base, L
A1 = word('AETHER', 600, P(1041, 0)[0], P(1489, 0)[0], P(0, 747)[1], 78 * K); A2 = word('INTERACTIVE', 600, P(1048, 0)[0], P(1484, 0)[0], P(0, 852)[1], 46.5 * K); A3 = word('Presenta', 300, P(1173, 0)[0], P(1359, 0)[0], P(0, 939)[1], 31 * K)
def letters(q, a, dx=lambda i: 0, dy=lambda i: 0):
    f, base, L = q; m = np.zeros((H, W), 'f4')
    for i, (c, x) in enumerate(L):
        if a(i) <= .003: continue
        im = Image.new('L', (W, 110), 0); ImageDraw.Draw(im).text((x + dx(i), 80 + (base % 1) + dy(i)), c, font=f, fill=255, anchor='ls'); y0 = int(base) - 80; m[y0:y0 + 110] = np.maximum(m[y0:y0 + 110], np.asarray(im, 'f4') / 255 * a(i))
    return m
Y, X = np.mgrid[:H, :W].astype('f4'); rng = np.random.default_rng(3); DUST = [(rng.uniform(300, 1300), rng.uniform(60, 680), rng.uniform(-14, 14), rng.uniform(-22, -5), rng.uniform(.6, 1.7), rng.uniform(0, 6.28)) for _ in range(90)]
def glow(m, s): q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), (W, H), interpolation=cv2.INTER_LINEAR)
HIT = 1.55
def draw(t):
    im = np.zeros((H, W, 3), 'f4'); C = lambda r, g, b: np.array([b, g, r], 'f4') / 255; ice, blue = C(198, 215, 250), C(103, 131, 254)
    # the outline runs down both sides from the top and meets in the middle of the base
    u = ss(.18, .98, t); 
    if 0 < u and t < 1.7:
        side = math.dist(APEX, BL); base = BR[0] - CX; go = u * (side + base)
        def f(c):
            c.set_line_width(2.6); c.set_line_cap(ca.LINE_CAP_ROUND); c.set_line_join(ca.LINE_JOIN_ROUND)
            for q in (BL, BR):
                k = min(1, go / side); c.move_to(*APEX); c.line_to(APEX[0] + (q[0] - APEX[0]) * k, APEX[1] + (q[1] - APEX[1]) * k)
                if go > side: c.line_to(q[0] + (CX - q[0]) * (go - side) / base, q[1])
            c.stroke()
        m = layer(f) * (1 - ss(1.25, 1.7, t)); im += m[..., None] * C(225, 235, 255) + glow(m, 9)[..., None] * blue * 3.4 + glow(m, 26)[..., None] * blue * 3.0
        for q in (BL, BR):
            k = min(1, go / side); hx, hy = (APEX[0] + (q[0] - APEX[0]) * k, APEX[1] + (q[1] - APEX[1]) * k) if go <= side else (q[0] + (CX - q[0]) * (go - side) / base, q[1]); d = (X - hx) ** 2 + (Y - hy) ** 2; im += (np.exp(-d / 30) * 1.6 + np.exp(-d / 500) * .5)[..., None] * C(235, 242, 255) * (1 - ss(.95, 1.1, t))
    fill = ss(.85, 1.45, t)
    if fill > 0:
        wipe = np.clip((APEX[1] + (BL[1] - APEX[1] + 60) * fill - Y) / 50, 0, 1); body = BODY * wipe; inner = INNER * wipe; rise = (1 - out(1.28, HIT, t)) * 46; k = ss(1.28, 1.42, t); bar = np.zeros_like(BAR); s = int(round(rise)); bar[s:] = BAR[:H - s] if s else BAR; bar *= k
        flash = math.exp(-max(0, t - HIT) * 5) * (t >= HIT); col = body[..., None] * ice; col = col * (1 - inner[..., None]) + inner[..., None] * (C(39, 46, 60) + (C(52, 58, 74) - C(39, 46, 60)) * ((471 * K - Y) / (94 * K))[..., None].clip(0, 1)); col = col * (1 - bar[..., None]) + bar[..., None] * blue
        for a, b, g in ((1.6, 2.5, 1.), (3.15, 4.2, .85)):      # light that crosses it
            if a < t < b: x = 480 + 700 * (t - a) / (b - a); q = np.exp(-(((X - x) + (Y - 260) * .55) / 42) ** 2) * g; col += (body * (1 - inner * .75) * q)[..., None] * np.array([.62, .70, .72], 'f4')
        m = np.clip(body - inner * .8, 0, 1); im += col + (glow(m, 14)[..., None] * ice * (.42 + .9 * flash) + glow(m, 46)[..., None] * blue * (.30 + 1.5 * flash)) * (1 - body[..., None]) + flash * .55 * body[..., None]
        if flash > .02: r = (t - HIT) * 900; d = np.hypot(X - CX, (Y - BL[1]) * 2.6); im += (np.exp(-((d - r) / 26) ** 2) * flash * .34)[..., None] * blue      # the blow runs out along the ground
    a1 = letters(A1, lambda i: out(1.85 + i * .07, 2.4 + i * .07, t), dy=lambda i: 16 * (1 - out(1.85 + i * .07, 2.45 + i * .07, t))) if t > 1.8 else None
    if a1 is not None:
        lit = np.exp(-((X - (560 + 560 * (t - 2.55) / .9)) / 46) ** 2) * (2.4 < t < 3.6); im += a1[..., None] * C(255, 255, 255) + glow(a1, 11)[..., None] * C(190, 200, 235) * (.30 + .5 * lit[..., None])
    if t > 2.3: w = 1 - out(2.35, 3.05, t); n = len(A2[2]); a2 = letters(A2, lambda i: ss(2.35 + .02 * abs(i - 5), 2.95, t), dx=lambda i: (i - (n - 1) / 2) * 9 * w); im += a2[..., None] * C(178, 188, 226) + glow(a2, 9)[..., None] * blue * .28
    if t > 2.9: a3 = letters(A3, lambda i: ss(3.0 + i * .05, 3.5 + i * .05, t)); im += a3[..., None] * C(150, 156, 172)
    dust = np.zeros((H, W), 'f4'); k = ss(1.4, 1.8, t) * .5
    if k > 0:
        for x, y, vx, vy, r, p in DUST: push = 70 * math.exp(-(t - HIT) * 2.2) if t > HIT else 0; dx = x - CX; X0 = x + vx * t + math.copysign(1, dx) * (70 - push) * .4; cv2.circle(dust, (int(X0 * 8), int((y + vy * (t - HIT)) * 8)), int(r * 8), float(k * (.45 + .55 * math.sin(t * 2.2 + p))), -1, cv2.LINE_AA, 3)
        im += dust[..., None].clip(0, 1) * C(150, 170, 255) + glow(dust, 5)[..., None] * blue * .8
    z = 1 + .035 * (t / END) + .05 * ss(4.35, END, t); M = np.array([[z, 0, CX * (1 - z)], [0, z, 330 * (1 - z)]], 'f4'); im = cv2.warpAffine(np.clip(im, 0, 1.6), M, (W, H), flags=cv2.INTER_LINEAR); im *= 1 - ss(4.4, 4.92, t); im = im / (1 + np.maximum(0, im - 1.) * .5); return (np.clip(im + rng.normal(0, .0025, (H, W, 1)), 0, 1) * 255 + .5).astype('u1')
def sound(path):
    sr = 48000; n = int(sr * END); t = np.arange(n) / sr; L = np.zeros(n); R = np.zeros(n); r = np.random.default_rng(1)
    def add(x, at=0., pan=0., g=1.): i = int(at * sr); m = min(len(x), n - i); L[i:i + m] += x[:m] * g * math.sqrt((1 - pan) / 2) * 1.41; R[i:i + m] += x[:m] * g * math.sqrt((1 + pan) / 2) * 1.41
    def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(F * np.exp(-(np.maximum(0, lo - f) / (lo * .4)) ** 2) * np.exp(-(np.maximum(0, f - hi) / (hi * .4)) ** 2), len(x))
    q = t[:int(1.6 * sr)]; add(band(r.normal(size=len(q)), 500, 5200) * (q / 1.6) ** 3 * np.clip((1.58 - q) * 30, 0, 1) * .16); add(np.sin(2 * math.pi * np.cumsum(70 + 150 * (q / 1.6) ** 2) / sr) * (q / 1.6) ** 2 * np.clip((1.58 - q) * 30, 0, 1) * .16)      # it gathers
    for i, f in enumerate((1318.5, 1568, 1975.5, 2349.3)): v = np.arange(int(.9 * sr)) / sr; add(np.sin(2 * math.pi * f * v) * np.exp(-v * 6) * .05, .2 + i * .19, (-1) ** i * .6)
    v = np.arange(int(3.2 * sr)) / sr; add(np.sin(2 * math.pi * np.cumsum(38 + 62 * np.exp(-v * 14)) / sr) * np.exp(-v * 2.4) * .85, HIT); add(band(r.normal(size=len(v)), 60, 900) * np.exp(-v * 9) * .5, HIT); add(band(r.normal(size=len(v)), 2500, 9000) * np.exp(-v * 5) * .05, HIT)      # the blow
    for k, (f, p) in enumerate(((110, 0), (164.81, -.4), (246.94, .4), (329.63, -.2), (493.88, .3), (587.33, -.5))):      # a wide chord behind the name
        w = sum(np.sin(2 * math.pi * f * d * v + k) for d in (.997, 1, 1.003)) + .3 * np.sin(4 * math.pi * f * v); add(w * np.clip(v / .5, 0, 1) * np.exp(-v * .75) * .045, HIT + .02, p)
    for i, f in enumerate((659.26, 783.99, 987.77, 1174.7, 1318.5, 1975.5)): v = np.arange(int(1.6 * sr)) / sr; add((np.sin(2 * math.pi * f * v) + .35 * np.sin(2 * math.pi * f * 2.76 * v) * np.exp(-v * 9)) * np.exp(-v * 3.4) * .075, 1.88 + i * .075, -.5 + i * .2)
    s = np.stack([L, R], 1); m = len(s); ir = r.normal(size=(int(2.2 * sr), 2)) * np.exp(-np.arange(int(2.2 * sr)) / sr * 3.2)[:, None]; N = 1 << 19; wet = np.stack([np.fft.irfft(np.fft.rfft(s[:, c], N) * np.fft.rfft(ir[:, c], N), N)[:m] for c in (0, 1)], 1); s = s + wet * .018; s *= np.clip((END - t) / .55, 0, 1)[:, None]; s = np.tanh(s * 1.15); s *= .82 / np.abs(s).max()
    with wave.open(path, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(sr); f.writeframes((s * 32767).astype('<i2').tobytes())
if __name__ == '__main__':
    if len(sys.argv) > 1: F = [draw(float(x)) for x in sys.argv[1].split(',')]; cv2.imwrite('/tmp/logo.jpg', np.vstack([np.hstack([cv2.resize(f, (960, 432), interpolation=cv2.INTER_AREA) for f in F[i:i + 2]]) for i in range(0, len(F), 2)])); sys.exit()
    os.makedirs(OUT, exist_ok=True); sound('/tmp/logo.wav'); p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/logo.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-profile:v', 'high', '-level', '4.0', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', OUT + '/apertura.mp4'], stdin=subprocess.PIPE)
    for i in range(int(END * FPS)): p.stdin.write(draw(i / FPS)[..., ::-1].tobytes())
    p.stdin.close(); p.wait()
