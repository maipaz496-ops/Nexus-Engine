#!/usr/bin/env python3
"""Facades, neon signs and screens of the second city (original names and artwork, no brands). usage: gen_cyber_textures.py <texture dir>
fach_<k>.jpg + _e.jpg   four facades, 8 windows x 16 floors each (what the sun sees / what glows at night)
zocalo.jpg + _e.jpg     street level: shutters, doors, glowing shop fronts, one 24 m stretch
neon.jpg                1024 x 1024 atlas: 3 portrait screens, 2 vertical signs, 2 wide screens, 8 signs, 4 tubes with their halo"""
import sys, subprocess, math, random
import numpy as np, cv2
O = sys.argv[1]; r = np.random.default_rng(77); R = random.Random(8); W, H, C = 512, 1024, 64
def grain(img, s): return np.clip(img + r.normal(0, s, img.shape[:2])[..., None], 0, 255)
def blur(a, k): return cv2.GaussianBlur(a, (0, 0), k)
def save(n, a, q=88): cv2.imwrite(f'{O}/{n}.jpg', np.clip(a, 0, 255).astype(np.uint8)[..., ::-1], [1, q])
LIT = np.array([(255, 214, 150), (255, 236, 205), (190, 232, 255), (120, 220, 255), (255, 130, 210), (170, 140, 255)], float); PL = [.27, .13, .15, .20, .15, .10]
def cells(share, clumps=True):
    """which windows are lit: whole stretches of a floor belong to one office or flat"""
    out = np.zeros((16, 8), int) - 1
    for j in range(16):
        i = 0
        while i < 8:
            n = r.integers(1, 5) if clumps else 1; v = r.choice(6, p=PL) if r.random() < share else -1; out[j, i:i + n] = v; i += n
    return out
def facade(name, base, share, win, frame, extra=None):
    a = np.zeros((H, W, 3)) + base; e = np.zeros((H, W, 3)); L = cells(share)
    big = blur(r.normal(0, 1, (H, W)), 40); a *= (1 + .9 * big / np.abs(big).max() * .25)[..., None]
    for j in range(16):
        for i in range(8):
            x, y = i * C, j * C
            for (x0, x1, y0, y1) in win(i, j):
                g = np.linspace(1.25, .75, y1 - y0)[:, None, None]; a[y + y0:y + y1, x + x0:x + x1] = np.array(frame) * g * r.uniform(.8, 1.2)
                if L[j, i] >= 0:
                    c = LIT[L[j, i]] * r.uniform(.18, .85) ** 1.3; room = np.ones((y1 - y0, x1 - x0, 1)) * np.linspace(1.15, .55, y1 - y0)[:, None, None]
                    for _ in range(r.integers(0, 4)): u = r.integers(0, max(1, x1 - x0 - 8)); h = r.integers(4, max(5, (y1 - y0) // 2)); room[-h:, u:u + r.integers(4, 12)] *= .35      # furniture against the light
                    if r.random() < .25: room[:int((y1 - y0) * r.uniform(.2, .7))] *= .45                                                                                               # a blind half down
                    e[y + y0:y + y1, x + x0:x + x1] = c * room
    if extra: extra(a, e)
    e = e + .30 * blur(e, 5); save(f'fach_{name}', grain(a, 3)); save(f'fach_{name}_e', cv2.resize(e, (W // 2, H // 2), interpolation=cv2.INTER_AREA) * 1.05)
def lines(a, step, off, w, c, axis):
    for v in range(off, a.shape[axis], step):
        if axis == 0: a[v:v + w] = c
        else: a[:, v:v + w] = c
def glass(a, e): lines(a, C, 0, 9, (24, 28, 36), 0); lines(a, C, 9, 2, (92, 104, 122), 0); lines(a, C, 0, 3, (70, 80, 96), 1); lines(a, 256, 128, 16, (16, 19, 25), 0); e[128:144] = (10, 60, 76); e[640:656] = (10, 60, 76)
facade('vidrio', (34, 46, 62), .30, lambda i, j: [(3, 64, 11, 64)], (46, 66, 88), glass)
def panel(a, e):
    lines(a, 128, 0, 3, (22, 23, 28), 0); lines(a, 128, 0, 3, (22, 23, 28), 1); lines(a, 128, 3, 1, (96, 98, 108), 0)
    for _ in range(34): x, y = r.integers(0, W - 30), r.integers(0, H - 30); w, h = r.integers(8, 26), r.integers(6, 22); a[y:y + h, x:x + w] = r.uniform(30, 80); a[y + h - 2:y + h, x:x + w] = 18
    for x in (120, 376): a[:, x:x + 9] = (40, 42, 50); a[:, x + 9:x + 12] = (14, 15, 18); a[:, x + 2:x + 4] = (88, 92, 104)
    for y in range(40, H, 256): a[y:y + 10, 300:420] = (150, 118, 26); a[y:y + 10, 300:420:24] = 20
    streak = blur(r.normal(0, 1, (H // 16, W)), 1.2); streak = cv2.resize(streak, (W, H)); a *= (1 - .16 * np.clip(streak, 0, 2))[..., None]
facade('panel', (62, 63, 72), .34, lambda i, j: [(14, 50, 20, 50)] if (i * 5 + j * 3) % 7 else [(8, 28, 22, 48), (36, 56, 22, 48)], (24, 30, 40), panel)
def band(a, e): lines(a, C, 0, 22, (72, 76, 88), 0); lines(a, C, 20, 3, (18, 20, 26), 0); lines(a, C, 0, 2, (118, 124, 140), 0); lines(a, 128, 62, 3, (30, 33, 40), 1); [e.__setitem__(slice(y, y + 3), (20, 150, 190)) for y in range(21, H, 256)]
facade('banda', (30, 36, 46), .32, lambda i, j: [(0, 64, 23, 64)], (34, 46, 60), band)
def cellx(a, e):
    for j in range(16):
        for i in range(8):
            x, y = i * C, j * C; a = np.ascontiguousarray(a); cv2.rectangle(a, (x + 1, y + 1), (x + 62, y + 62), (r.uniform(84, 104),) * 3, 2); a[y + 58:y + 64, x:x + 64] = (26, 27, 32)
            if r.random() < .5: a[y + 44:y + 58, x + 40:x + 60] = (128, 130, 136); cv2.circle(a, (x + 50, y + 51), 5, (40, 42, 46), -1)                  # air conditioner
            if r.random() < .16: c = [(255, 60, 160), (40, 220, 255), (255, 170, 40)][r.integers(3)]; e[y + 8:y + 40, x + 3:x + 7] = c; a[y + 8:y + 40, x + 3:x + 7] = np.array(c) * .5
facade('celda', (70, 71, 78), .42, lambda i, j: [(10, 38 if (i + j) % 3 else 54, 12, 40)], (26, 32, 42), cellx)
# ---- street level, 1024 x 256 for 24 x 6 m
a = np.zeros((256, 1024, 3)) + (30, 31, 37); e = np.zeros_like(a); x = 0
kinds = ['luz', 'cortina', 'puerta', 'luz', 'maquina', 'luz', 'cortina', 'luz']
for k, w in zip(kinds, (150, 120, 90, 150, 70, 170, 120, 154)):
    a[60:250, x + 8:x + w - 8] = (18, 20, 25); c = np.array([(255, 90, 190), (70, 220, 255), (255, 190, 90), (150, 120, 255)][R.randrange(4)], float)
    if k == 'luz':
        e[66:246, x + 10:x + w - 10] = np.linspace(1., .35, 180)[:, None, None] * (c * .55 + 90)
        for q in range(x + 16, x + w - 24, 20): h = R.randrange(20, 90); e[246 - h:246, q:q + R.randrange(8, 17)] *= .25
        e[66:246, x + w // 2 - 2:x + w // 2 + 2] = 0; e[24:46, x + 14:x + w - 14] = c; e[30:40, x + 24:x + w - 24:9] = 10
    elif k == 'cortina': [a.__setitem__((slice(y, y + 3), slice(x + 10, x + w - 10)), (74, 76, 84)) for y in range(66, 246, 9)]; b8 = a.astype(np.uint8); cv2.putText(b8, '404' if x < 300 else 'NOX', (x + 24, 180), cv2.FONT_HERSHEY_DUPLEX, 1.5, (170, 40, 110), 5); a[:] = b8
    elif k == 'puerta': a[80:250, x + 20:x + w - 20] = (56, 60, 70); e[72:77, x + 16:x + w - 16] = c; e[72:250, x + 14:x + 18] = c * .8; e[72:250, x + w - 18:x + w - 14] = c * .8
    else:
        a[90:246, x + 10:x + w - 10] = (60, 20, 60); e[96:180, x + 16:x + w - 16] = c * .8
        for q in range(4): e[104 + q * 18:114 + q * 18, x + 20:x + w - 20:8] = 255
    x += w
a[0:14] = (52, 55, 64); a[250:] = (14, 14, 17); e[14:17] = (30, 190, 230); e = e + .5 * blur(e, 7); save('zocalo', grain(a, 3)); save('zocalo_e', e)
# ---- neon atlas (SVG)
J = "font-family='Noto Sans CJK JP'"; F = "font-family='Poppins,Montserrat,DejaVu Sans'"; g = []
def t(x, y, s, z, c='#fff', w=800, f=F, ls=0, a='middle'): return f"<text x='{x}' y='{y}' font-size='{z}' fill='{c}' text-anchor='{a}' font-weight='{w}' letter-spacing='{ls}' {f}>{s}</text>"
def tube(x, y, s, z, c, f=F, ls=0, w=700): return f"<g filter='url(#g)'>{t(x, y, s, z, c, w, f, ls)}</g>" + t(x, y, s, z, '#ffffff', w, f, ls).replace("<text", "<text opacity='.80'")
def at(x, y, w, h, bg, e): g.append(f"<svg x='{x}' y='{y}' width='{w}' height='{h}' viewBox='0 0 {w} {h}'><rect width='{w}' height='{h}' fill='{bg}'/>{e}</svg>")
D = "<defs><filter id='g' x='-40%' y='-60%' width='180%' height='220%'><feGaussianBlur stdDeviation='7'/><feComponentTransfer><feFuncA type='linear' slope='1.7'/></feComponentTransfer></filter><linearGradient id='s' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffe45e'/><stop offset='.5' stop-color='#ff5c8a'/><stop offset='1' stop-color='#b01cff'/></linearGradient><linearGradient id='n' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#12052e'/><stop offset='1' stop-color='#5a0f6e'/></linearGradient><linearGradient id='m' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#00e5ff'/><stop offset='1' stop-color='#ff2fa8'/></linearGradient></defs>"
sun = "<rect width='256' height='512' fill='url(#n)'/><circle cx='128' cy='210' r='84' fill='url(#s)'/>" + ''.join(f"<rect x='30' y='{206 + k * 17}' width='196' height='{3 + k * 1.8}' fill='#3a0b58'/>" for k in range(6)) + ''.join(f"<path d='M{128 + (k - 6) * 14} 320 L{128 + (k - 6) * 74} 512' stroke='#25e6ff' stroke-width='2.5'/>" for k in range(13)) + ''.join(f"<path d='M0 {320 + k * k * 5}H256' stroke='#25e6ff' stroke-width='{1.5 + k * .4}'/>" for k in range(7)) + tube(128, 84, 'HORIZONTE', 34, '#ff4fc3', ls=1)
at(0, 0, 256, 512, '#12052e', sun)
koi = "<rect width='256' height='512' fill='#021526'/>" + ''.join(f"<ellipse cx='{R.randrange(256)}' cy='{R.randrange(40, 440)}' rx='{q}' ry='{q * .4:.0f}' fill='none' stroke='#0fa8c8' stroke-width='2' opacity='.6'/>" for q in range(14, 90, 7)) + ''.join(f"<g transform='translate({x},{y}) rotate({a}) scale({k})'><path d='M0 -70 C30 -50 30 20 6 62 L30 104 L0 90 L-30 104 L-6 62 C-30 20 -30 -50 0 -70Z' fill='{c}'/><path d='M-22 -20 L-56 6 L-20 4Z M22 -20 L56 6 L20 4Z' fill='{c}' opacity='.75'/><circle cx='-8' cy='-44' r='4' fill='#fff'/><circle cx='8' cy='-44' r='4' fill='#fff'/><path d='M-10 -20 C4 -30 14 -6 2 10Z M-4 26 C10 20 8 44 -4 46Z' fill='#fff' opacity='.85'/></g>" for x, y, a, k, c in ((104, 180, 28, 1.25, '#ff5a2e'), (166, 330, -152, 1.05, '#ff2f7d'))) + tube(128, 474, '未来の水', 40, '#38f0ff', J)
at(256, 0, 256, 512, '#021526', koi)
eq = "<rect width='256' height='512' fill='#070312'/>" + ''.join(f"<rect x='{16 + k * 16}' y='{256 - h}' width='10' height='{2 * h}' rx='5' fill='url(#m)'/>" for k in range(14) for h in (int(20 + 120 * abs(math.sin(k * .9) * math.cos(k * .37 + 1))),)) + tube(128, 70, 'PULSO', 54, '#ff2fa8', ls=3) + tube(128, 468, '電脳', 74, '#00e5ff', J)
at(512, 0, 256, 512, '#070312', eq)
for k, (s, c, f) in enumerate((('夜市場', '#ff2f6d', J), ('ホテル', '#2ff3ff', J))): at(768 + k * 128, 0, 128, 512, '#0a0710', f"<rect x='8' y='8' width='112' height='496' rx='14' fill='none' stroke='{c}' stroke-width='6' filter='url(#g)'/><rect x='8' y='8' width='112' height='496' rx='14' fill='none' stroke='#fff' stroke-width='2.5'/>" + ''.join(tube(64, 142 + i * 146, q, 104, c, f) for i, q in enumerate(s)))
bowl = "<rect width='512' height='256' fill='#1a0408'/><circle cx='130' cy='120' r='104' fill='#ff2d3f'/><path d='M50 122 H210 C206 186 170 210 130 210 C90 210 54 186 50 122Z' fill='#fff3e0'/><path d='M50 122 H210 L206 144 H54Z' fill='#161014'/>" + ''.join(f"<path d='M{76 + k * 22} 104 C{66 + k * 22} 84 {90 + k * 22} 74 {78 + k * 22} 50' stroke='#fff' stroke-width='6' fill='none' opacity='.85'/>" for k in range(5)) + tube(366, 122, 'ラーメン', 62, '#ff9d2e', J) + tube(366, 200, 'ABIERTO 24 H', 34, '#ffe45e')
at(0, 512, 512, 256, '#1a0408', bowl)
eye = "<rect width='512' height='256' fill='#02101c'/>" + ''.join(f"<ellipse cx='256' cy='112' rx='{60 + k * 34}' ry='{26 + k * 15}' fill='none' stroke='url(#m)' stroke-width='{5 - k * .7:.1f}'/>" for k in range(6)) + "<circle cx='256' cy='112' r='34' fill='#00e5ff'/><circle cx='256' cy='112' r='15' fill='#02101c'/>" + tube(256, 236, 'CIUDAD DESPIERTA', 38, '#ff4fc3', ls=3)
at(512, 512, 512, 256, '#02101c', eye)
for k, (s, c, f, z) in enumerate((('BAR 酒場', '#ff2fa8', J, 52), ('ÓRBITA', '#2ff3ff', F, 58), ('薬局 24', '#4dff9a', J, 56), ('SINTE', '#ffd23e', F, 66), ('CÁPSULAS', '#b46bff', F, 40), ('遊園地', '#ff7a2e', J, 66), ('NOCTURNA', '#ff3b5c', F, 37), ('データ', '#34b6ff', J, 66))):
    at(k % 4 * 256, 768 + k // 4 * 96, 256, 96, '#08060d', f"<rect x='7' y='7' width='242' height='82' rx='10' fill='none' stroke='{c}' stroke-width='5' filter='url(#g)'/><rect x='7' y='7' width='242' height='82' rx='10' fill='none' stroke='#fff' stroke-width='2'/>" + tube(128, 48 + z * .36, s, z, c, f))
open('/tmp/neon.svg', 'w').write(f"<svg xmlns='http://www.w3.org/2000/svg' width='1024' height='1024'>{D}<rect width='1024' height='1024' fill='#000'/>{''.join(g)}</svg>"); subprocess.run(['rsvg-convert', '-w', '1024', '-o', '/tmp/neon.png', '/tmp/neon.svg'], check=True)
A = cv2.imread('/tmp/neon.png')[..., ::-1].astype(float)
for k, c in enumerate(((30, 230, 255), (255, 40, 170), (255, 176, 40), (150, 90, 255))):      # tubes: a white-hot core and the light it throws on the wall
    v = np.abs((np.arange(16) + .5) / 16 - .5) * 2; core = np.clip(1.6 - v * 5, 0, 1); halo = np.exp(-v * 3.2) * np.clip((1 - v) * 3, 0, 1); A[960 + k * 16:976 + k * 16] = (np.array(c)[None] * halo[:, None] + 255 * core[:, None] * .5).clip(0, 255)[:, None]
save('neon', A, 92)
