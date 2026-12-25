#!/usr/bin/env python3
"""Facades, neon signs and screens of the second city (original names and artwork, no brands). usage: gen_cyber_textures.py <texture dir>
fach_<k>.jpg + _e.jpg   four facades, 8 windows x 16 floors each: colour, and a mask for the shader (glass, what is in the rooms, bands of light)
zocalo.jpg + _e.jpg     street level atlas: four shops, shutters, lobby, door, louvres, air conditioners, vending machines
hormigon.jpg + _n.jpg   dark cast concrete with joints and its relief
neon.jpg                1024 x 1024 atlas: 3 portrait screens, 2 vertical signs, 2 wide screens, 8 signs, 4 tubes with their halo"""
import sys, subprocess, math, random
import numpy as np, cv2
O = sys.argv[1]; r = np.random.default_rng(77); R = random.Random(8); W, H, C = 512, 1024, 64
def grain(img, s): return np.clip(img + r.normal(0, s, img.shape[:2])[..., None], 0, 255)
def blur(a, k): return cv2.GaussianBlur(a, (0, 0), k)
def save(n, a, q=88): cv2.imwrite(f'{O}/{n}.jpg', np.clip(a, 0, 255).astype(np.uint8)[..., ::-1], [1, q])
LIT = np.array([(255, 214, 150), (255, 236, 205), (190, 232, 255), (120, 220, 255), (255, 130, 210), (170, 140, 255)], float); PL = [.27, .13, .15, .20, .15, .10]
def facade(name, base, win, frame, extra=None):
    """_e.jpg is a mask, not a picture (nx_city.glsl): red = glass, green = what stands in the room against the light, blue = bands of light"""
    a = np.zeros((H, W, 3)) + base; e = np.zeros((H, W, 3)); big = blur(r.normal(0, 1, (H, W)), 40); a *= (1 + .9 * big / np.abs(big).max() * .25)[..., None]; e[..., 1] = 225
    for j in range(16):
        for i in range(8):
            x, y = i * C, j * C
            for (x0, x1, y0, y1) in win(i, j): a[y + y0:y + y1, x + x0:x + x1] = np.array(frame) * np.linspace(1.25, .75, y1 - y0)[:, None, None]; e[y + y0:y + y1, x + x0:x + x1, 0] = 255
            g = np.full((C, C), 235.); g *= np.linspace(1., .72, C)[:, None]
            for _ in range(r.integers(1, 5)): u = r.integers(0, C - 10); h = r.integers(8, 34); g[-h:, u:u + r.integers(5, 16)] *= r.uniform(.25, .6)
            if r.random() < .35: u = r.integers(8, C - 14); cv2.circle(g, (int(u), 30), 5, 50, -1); g[34:64, u - 6:u + 7] *= .3                     # somebody
            e[y:y + C, x:x + C, 1] = g
    if extra: extra(a, e)
    save(f'fach_{name}', grain(a, 3)); save(f'fach_{name}_e', e, 92)
def lines(a, step, off, w, c, axis):
    for v in range(off, a.shape[axis], step):
        if axis == 0: a[v:v + w] = c
        else: a[:, v:v + w] = c
def frames(e, step, off, w, axis):
    for v in range(off, e.shape[axis], step):
        if axis == 0: e[v:v + w, :, 0] = 0
        else: e[:, v:v + w, 0] = 0
def glass(a, e): lines(a, C, 0, 9, (24, 28, 36), 0); lines(a, C, 9, 2, (92, 104, 122), 0); lines(a, C, 0, 3, (60, 68, 82), 1); frames(e, C, 0, 11, 0); frames(e, C, 0, 3, 1); frames(e, C, 31, 1, 1); e[128:142, :, 2] = 255; e[640:654, :, 2] = 255; e[128:142, :, 0] = 0; e[640:654, :, 0] = 0
facade('vidrio', (34, 46, 62), lambda i, j: [(2, 64, 9, 64)], (30, 44, 60), glass)
def panel(a, e):
    lines(a, 128, 0, 3, (22, 23, 28), 0); lines(a, 128, 0, 3, (22, 23, 28), 1); lines(a, 128, 3, 1, (96, 98, 108), 0)
    for _ in range(34):
        x, y = r.integers(0, W - 30), r.integers(0, H - 30); w, h = r.integers(8, 26), r.integers(6, 22)
        if e[y:y + h, x:x + w, 0].max() == 0: a[y:y + h, x:x + w] = r.uniform(30, 80); a[y + h - 2:y + h, x:x + w] = 18
    for x in (120, 376): a[:, x:x + 9] = (40, 42, 50); a[:, x + 9:x + 12] = (14, 15, 18); a[:, x + 2:x + 4] = (88, 92, 104); e[:, x:x + 12, 0] = 0
    streak = blur(r.normal(0, 1, (H // 16, W)), 1.2); streak = cv2.resize(streak, (W, H)); a *= (1 - .16 * np.clip(streak, 0, 2))[..., None]; frames(e, C, 31, 2, 1)
facade('panel', (62, 63, 72), lambda i, j: [(10, 54, 14, 54)] if (i * 5 + j * 3) % 7 else [(8, 29, 16, 52), (35, 56, 16, 52)], (24, 30, 40), panel)
def band(a, e): lines(a, C, 0, 18, (72, 76, 88), 0); lines(a, C, 16, 3, (18, 20, 26), 0); lines(a, C, 0, 2, (118, 124, 140), 0); lines(a, C, 62, 2, (30, 33, 40), 1); frames(e, C, 0, 19, 0); frames(e, C, 62, 2, 1); [e.__setitem__((slice(y, y + 4), slice(None), 2), 210) for y in range(18, H, 256)]
facade('banda', (30, 36, 46), lambda i, j: [(0, 64, 19, 64)], (34, 46, 60), band)
def cellx(a, e):
    for j in range(16):
        for i in range(8):
            x, y = i * C, j * C; a = np.ascontiguousarray(a); cv2.rectangle(a, (x + 1, y + 1), (x + 62, y + 62), (r.uniform(84, 104),) * 3, 2); a[y + 58:y + 64, x:x + 64] = (26, 27, 32); e[y + 24:y + 26, x:x + 64, 0] = 0; e[y:y + 64, x + 30:x + 32, 0] = 0
facade('celda', (70, 71, 78), lambda i, j: [(8, 56, 10, 50)], (26, 32, 42), cellx)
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

# ---- street level: one 1024 x 1024 atlas. Rows: four lit shops | two shutters, a tower lobby, a service door | louvres and panels (repeat sideways) | small things
Z = []; tz = lambda x, y, s, z, c, f=F, ls=0: t(x, y, s, z, c, 700, f, ls)
def zat(x, y, w, h, bg, e, sink=None): (Z if sink is None else sink).append(f"<svg x='{x}' y='{y}' width='{w}' height='{h}' viewBox='0 0 {w} {h}'><rect width='{w}' height='{h}' fill='{bg}'/>{e}</svg>")
def shelf(y, c, n, r_, hh=26): return f"<rect x='0' y='{y}' width='256' height='5' fill='#0d0b12'/>" + ''.join(f"<rect x='{4 + k * 252 / n:.0f}' y='{y - h_}' width='{252 / n - 3:.0f}' height='{h_}' rx='2' fill='{r_.choice(c)}'/>" for k in range(n) for h_ in (r_.randint(hh // 2, hh),))
q_ = random.Random(21)
ramen = "<rect width='256' height='320' fill='#5a2a12'/><rect y='0' width='256' height='70' fill='#f2b35a'/><rect y='16' width='256' height='34' fill='#fff0c8'/>" + shelf(130, ['#d8452e', '#f3d9a0', '#7a3a1c', '#e8a33c'], 12, q_) + ''.join(f"<g transform='translate({40 + k * 88},84)'><path d='M0 -14V0' stroke='#200' stroke-width='3'/><ellipse cx='0' cy='16' rx='17' ry='20' fill='#ff4a2a'/><ellipse cx='0' cy='16' rx='8' ry='18' fill='#ffb27a'/></g>" for k in range(3)) + "<rect y='190' width='256' height='16' fill='#c98a4a'/><rect y='206' width='256' height='114' fill='#3a1a0c'/>" + ''.join(f"<rect x='{24 + k * 60}' y='232' width='34' height='9' rx='4' fill='#a33'/><rect x='{38 + k * 60}' y='241' width='6' height='79' fill='#777'/>" for k in range(4)) + "<path d='M150 190c0-34 8-46 22-46s22 12 22 46z' fill='#e9e4da'/><circle cx='172' cy='134' r='13' fill='#d9a27c'/><rect x='158' y='116' width='28' height='11' rx='5' fill='#fff'/>"
arcade = "<rect width='256' height='320' fill='#1a0a3a'/><rect width='256' height='40' fill='#8a3bff'/><rect y='12' width='256' height='12' fill='#ffd6ff'/>" + ''.join(f"<g transform='translate({8 + k * 62},96)'><path d='M0 0H52V200H0Z' fill='{c}'/><rect x='6' y='6' width='40' height='16' fill='#fff' opacity='.9'/><rect x='6' y='34' width='40' height='44' fill='{d}'/><path d='M0 92H52L58 112H-4Z' fill='#0c0818'/><circle cx='14' cy='101' r='4' fill='#ff3b5c'/><circle cx='30' cy='101' r='4' fill='#38f0ff'/><circle cx='42' cy='101' r='4' fill='#ffe45e'/></g>" for k, (c, d) in enumerate((('#ff2fa8', '#28f0ff'), ('#2a6bff', '#ffe45e'), ('#00c2a8', '#ff5c8a'), ('#ff7a2e', '#7dff9a')))) + "<rect y='296' width='256' height='24' fill='#2a1160'/>"
ropa = "<rect width='256' height='320' fill='#cfe9f2'/><rect width='256' height='26' fill='#fff'/><rect y='270' width='256' height='50' fill='#7f9aa6'/><rect x='10' y='76' width='110' height='4' fill='#334'/>" + ''.join(f"<path d='M{18 + k * 17} 82 l12 0 l4 {70 + k % 3 * 14} h-20z' fill='{c}'/>" for k, c in enumerate(('#ff2f7d', '#22252e', '#25b8d8', '#f4f4f4', '#7a4bff', '#22252e'))) + ''.join(f"<g transform='translate({x},0)'><circle cx='0' cy='106' r='13' fill='#2b2e38'/><path d='M-22 128 Q0 116 22 128 L18 196 H-18Z' fill='{c}'/><path d='M-17 196H17L14 276H2L0 214L-2 276H-14Z' fill='#1d1f28'/><rect x='-22' y='276' width='44' height='7' fill='#fff'/></g>" for x, c in ((160, '#ff2fa8'), (218, '#12b5d6')))
farma = "<rect width='256' height='320' fill='#c9f5df'/><rect width='256' height='28' fill='#fff'/>" + ''.join(shelf(y, ['#ffffff', '#27c07a', '#8fe3ff', '#ffd6e4', '#2f8f6a'], 15, q_, 34) for y in (92, 146, 200)) + "<rect y='222' width='256' height='98' fill='#2b7d5d'/><rect y='222' width='256' height='9' fill='#fff'/><path d='M116 250h24v18h18v24h-18v18h-24v-18h-18v-24h18z' fill='#fff'/>"
for k, e in enumerate((ramen, arcade, ropa, farma)): zat(k * 256, 0, 256, 320, '#000', e)
def shutter(txt, c, c2): return "<rect width='256' height='320' fill='#30333d'/>" + ''.join(f"<rect y='{y}' width='256' height='6' fill='#4d515e'/><rect y='{y + 6}' width='256' height='3' fill='#191b22'/>" for y in range(0, 300, 12)) + "<rect y='300' width='256' height='20' fill='#555a68'/>" + f"<g transform='rotate(-6 128 170)'>{t(128, 205, txt, 112 if len(txt) < 4 else 80, c, 900, F, -4)}<text x='128' y='205' font-size='112' text-anchor='middle' font-weight='900' {F} letter-spacing='-4' fill='none' stroke='{c2}' stroke-width='5'>{txt}</text></g>" + ''.join(f"<path d='M{x} {y}v{h}' stroke='{c}' stroke-width='5' stroke-linecap='round'/>" for x, y, h in ((52, 214, 40), (120, 214, 58), (196, 208, 30)))
zat(0, 320, 256, 320, '#30333d', shutter('NOX', '#ff2f9a', '#ffd1ec')); zat(256, 320, 256, 320, '#30333d', shutter('404', '#27d8f0', '#e2fbff'))
lobby_ = "<rect width='256' height='320' fill='#11202c'/><rect x='14' y='14' width='228' height='306' fill='#8fd8ea'/><rect x='14' y='14' width='228' height='54' fill='#e9fbff'/><path d='M14 320 L70 236 H186 L242 320Z' fill='#d8f3fa'/><rect x='78' y='150' width='100' height='70' fill='#235066'/><rect x='72' y='206' width='112' height='34' fill='#0f2b3a'/><path d='M96 180 l32 -22 l32 22 l-32 22z' fill='#38f0ff'/>" + ''.join(f"<rect x='{x}' y='14' width='6' height='306' fill='#0a1118'/>" for x in (12, 70, 125, 180, 238)) + "<rect x='12' y='92' width='232' height='6' fill='#0a1118'/><rect x='112' y='190' width='5' height='50' fill='#eef'/><rect x='139' y='190' width='5' height='50' fill='#eef'/>"
puerta_ = "<rect width='256' height='320' fill='#282a33'/>" + ''.join(f"<rect x='0' y='{y}' width='256' height='2' fill='#1a1b22'/>" for y in range(0, 320, 40)) + "<rect x='74' y='70' width='108' height='250' fill='#14151b'/><rect x='82' y='78' width='92' height='242' fill='#57414b'/><rect x='92' y='92' width='72' height='70' fill='#463139'/><rect x='92' y='214' width='72' height='80' fill='#463139'/><rect x='158' y='186' width='8' height='22' rx='3' fill='#c9c9d2'/><rect x='104' y='42' width='48' height='13' rx='4' fill='#ffe7b8'/><rect x='198' y='150' width='26' height='38' fill='#15161c'/><rect x='202' y='155' width='18' height='12' fill='#38f0ff'/><path d='M20 320V120q0-14 14-14h10' stroke='#474a57' stroke-width='9' fill='none'/>"
zat(512, 320, 256, 320, '#000', lobby_); zat(768, 320, 256, 320, '#000', puerta_)
zat(0, 640, 1024, 64, '#15171d', ''.join(f"<rect x='{k * 128 + 6}' y='{y}' width='116' height='4' fill='#3c404c'/>" for k in range(8) for y in range(6, 60, 9)) + ''.join(f"<rect x='{k * 128 + 122}' y='0' width='10' height='64' fill='#292c36'/>" for k in range(8)))
zat(0, 704, 1024, 64, '#3b3e49', ''.join(f"<rect x='{k * 64}' y='0' width='2' height='64' fill='#20222a'/><rect x='{k * 64 + 2}' y='0' width='1' height='64' fill='#565a68'/>" for k in range(16)) + "<rect y='60' width='1024' height='4' fill='#1c1e25'/>")
ac = "<rect width='128' height='96' fill='#b9bcc4'/><rect x='3' y='3' width='122' height='90' fill='#a4a8b2'/><circle cx='48' cy='48' r='38' fill='#2a2c34'/>" + ''.join(f"<circle cx='48' cy='48' r='{r_}' fill='none' stroke='#8d919c' stroke-width='1.6'/>" for r_ in range(6, 38, 5)) + "<path d='M48 48L48 12A36 36 0 0 1 80 32Z M48 48L79 66A36 36 0 0 1 48 84Z M48 48L17 66A36 36 0 0 1 17 30Z' fill='#4a4d58'/>" + ''.join(f"<rect x='94' y='{y}' width='26' height='3' fill='#6e727e'/>" for y in range(14, 84, 7))
zat(0, 768, 128, 96, '#000', ac)
for k, (c, d) in enumerate((('#d4175e', '#ffd6e6'), ('#0f7fb8', '#d6f6ff'))): zat(128 + k * 128, 768, 128, 256, c, f"<rect x='10' y='12' width='84' height='150' fill='{d}'/>" + ''.join(f"<rect x='{15 + i * 13}' y='{18 + j * 28}' width='9' height='19' rx='3' fill='{['#ff3b5c', '#22b8e0', '#ffb52e', '#37c26a', '#7a4bff'][(i * 2 + j + k) % 5]}'/>" for i in range(6) for j in range(5)) + "<rect x='101' y='40' width='19' height='34' fill='#0b0c12'/><rect x='104' y='44' width='13' height='9' fill='#7dff9a'/><rect x='18' y='196' width='68' height='30' fill='#0b0c12'/>" + t(52, 188, '自販機', 20, '#fff', 800, J))
SW = {'piso': '#16151b', 'calido': '#8a5a34', 'frio': '#3f7f96', 'violeta': '#4d2a8a', 'verde': '#4f9a7c', 'negro': '#08090c', 'rojo': '#ff2010', 'blanco': '#ffffff'}
for k, (n_, c) in enumerate(SW.items()): zat(384 + k % 4 * 64, 768 + k // 4 * 64, 64, 64, c, '')
zat(384, 896, 256, 128, '#343843', ''.join(f"<rect y='{y}' width='256' height='3' fill='#545966'/><rect y='{y + 3}' width='256' height='1.5' fill='#191b22'/>" for y in range(0, 122, 5)) + "<rect y='121' width='256' height='7' fill='#5a5f6d'/><rect x='118' y='112' width='20' height='6' fill='#c9c9d2'/>")
zat(640, 768, 384, 128, '#23262f', ''.join(f"<rect x='{x}' y='0' width='192' height='128' fill='{c}'/><path d='M{x} 0L{x + 192} 128' stroke='#0006'/>" for x, c in ((0, '#23262f'), (192, '#23262f'))) + t(96, 88, 'P-07', 64, '#e8d23a', 900) + t(288, 88, 'ZONA 3', 44, '#e8e8ee', 900))
for k, c in enumerate(('#fff6e0', '#8f939e', '#6d1526', '#1d3f78')): zat(640 + k * 64, 896, 64, 64, c, '')
# what glows: the shops whole, letters, lamps, screens
E_ = []; dim = lambda x, y, w, h, o: E_.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='#000' opacity='{o}'/>")
def render(items, extra, f): open('/tmp/z.svg', 'w').write(f"<svg xmlns='http://www.w3.org/2000/svg' width='1024' height='1024'>{D}<rect width='1024' height='1024' fill='#000'/>{''.join(items)}{''.join(extra)}</svg>"); subprocess.run(['rsvg-convert', '-w', '1024', '-o', f, '/tmp/z.svg'], check=True); return cv2.imread(f)[..., ::-1].astype(float)
A = render(Z, [], '/tmp/z.png'); M = np.zeros((1024, 1024))
M[0:320] = 1.; M[0:320] *= np.linspace(1.15, .62, 320)[:, None]; M[334:640, 526:754] = np.linspace(1., .6, 306)[:, None]; M[362:375, 872:920] = 1.3; M[475:487, 970:988] = 1.
for k in (0, 256): lum = A[320:640, k:k + 256]; sat = lum.max(2) - lum.min(2); M[320:640, k:k + 256] = np.clip((sat - 90) / 100, 0, 1) * .30
M[780:930, 138:222] = 1.; M[780:930, 266:350] = 1.; M[832:896, 512:576] = 1.; M[896:960, 640:704] = 1.
for n_, k in (('calido', 1), ('frio', 2), ('violeta', 3), ('verde', 4)): M[768 + k // 4 * 64:832 + k // 4 * 64, 384 + k % 4 * 64:448 + k % 4 * 64] = .55
M[832:896, 448:512] = 0; M[832:896, 384:448] = .55; M[640:704] = 0
for k in range(3, 16, 5): M[646:652, k * 64 + 8:k * 64 + 50] = .5
em_ = A * M[..., None] * .80; a = A.copy(); a[0:320] *= .42; g_ = blur(r.normal(0, 1, (1024, 1024)), 14); a *= (1 + .10 * g_ / np.abs(g_).max())[..., None]
for y0, y1 in ((320, 640),): a[y0:y1] *= np.linspace(1.05, .68, y1 - y0)[:, None, None]          # dirt towards the pavement
save('zocalo', grain(a, 3), 90); save('zocalo_e', em_ + .25 * blur(em_, 4), 90)
# ---- dark cast concrete: panels, joints, stains and its relief, 512 px for 4 m
S = 512; n1 = blur(r.normal(0, 1, (S, S)), 24); n1 /= np.abs(n1).max(); n2 = blur(r.normal(0, 1, (S, S)), 3); n2 /= np.abs(n2).max(); h_ = n1 * .8 + n2 * .5; a = np.zeros((S, S, 3)) + (96, 97, 106); a *= (1 + .16 * n1 + .10 * n2)[..., None]
st = cv2.resize(blur(r.normal(0, 1, (8, S)), 1.6), (S, S)); st /= np.abs(st).max(); a *= (1 - .20 * np.clip(st, 0, 1))[..., None]; jo = np.zeros((S, S))
for v in (0, 256): jo[v:v + 5] = 1; jo[:, v:v + 5] = 1
for y in (64, 192, 320, 448):
    for x in (64, 192, 320, 448): cv2.circle(jo, (x, y), 5, .8, -1)
a *= (1 - .55 * jo)[..., None]; h_ -= blur(jo, 1.2) * 3.; gx, gy = cv2.Sobel(h_, 6, 1, 0) * .30, cv2.Sobel(h_, 6, 0, 1) * .30; L_ = np.sqrt(gx ** 2 + gy ** 2 + 1); save('hormigon', grain(a, 2.5), 88); save('hormigon_n', np.stack([-gx / L_, gy / L_, 1 / L_], 2) * 127.5 + 127.5, 90)

# ---- names of the districts: road signs and stations, 1024 x 512, two columns of 512 x 128
N_ = [('MONTE LINCOLN', 'モンテ・リンカーン', '#7fb6ff'), ('EVEREST', 'エベレスト', '#38f0ff'), ('DISTRITO 27', '第27区', '#ffb02e'), ('HIKARU', 'ヒカル', '#ff4fb0'), ('KUKOI', 'クコイ', '#ff5a4a'), ('AKIJIKO', 'アキジコ', '#b887ff'), ('ONOJO', 'オノジョ', '#46e6a0')]; Y_ = []
for k, (n, j, c) in enumerate(N_): zat(k % 2 * 512, k // 2 * 128, 512, 128, '#0a1420', f"<rect x='5' y='5' width='502' height='118' rx='10' fill='none' stroke='{c}' stroke-width='4'/><rect x='24' y='28' width='9' height='72' fill='{c}'/>" + t(50, 74, n, 58 if len(n) < 9 else 48, '#ffffff', 800, F, 1, 'start') + t(52, 104, j, 24, c, 700, J, 2, 'start'), Y_)
for k, c in enumerate(('#2fe3ff', '#ff4fb0', '#ffb02e')):       # cyberbits: 100, 200, 500
    zat(512 + k * 128, 384, 128, 128, c, f"<circle cx='64' cy='64' r='51' fill='#07121c'/><circle cx='64' cy='64' r='51' fill='none' stroke='#fff' stroke-width='3' opacity='.8'/><circle cx='64' cy='64' r='43' fill='none' stroke='{c}' stroke-width='2' stroke-dasharray='9 6'/><text x='64' y='87' font-size='66' font-weight='800' font-family='Inter Display' text-anchor='middle' fill='{c}'>\u0243</text>", Y_)
B = render(Y_, [], '/tmp/dis.png'); save('distritos', B[:512], 93)
