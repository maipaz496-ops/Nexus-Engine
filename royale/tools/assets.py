"""Pictures of the battle royale, all made here: surfaces (from pc/tools/telas.py) and the atlas of the interface (letters + icons).  python3 royale/tools/assets.py"""
import math, os, sys, numpy as np, cv2, cairocffi as ca
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = H + '/../..'; sys.path.insert(0, R + '/pc/tools'); O = H + '/../assets'; os.makedirs(O + '/textures', exist_ok=True)
def surfaces():
    import telas; T = telas.telas()
    for n in ('hormigon', 'chapa', 'madera', 'asfalto', 'revoque', 'vereda', 'acero'):
        A, B = T[n]; rgb = (A[..., :3] / 255.) ** (1 / .74); rgb = np.clip(rgb * dict(hormigon=1.5, asfalto=2.1, vereda=1.35).get(n, 1.), 0, 1); s = np.where(rgb < .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)
        c = cv2.resize((s * 255).astype('u1'), (512, 512), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{O}/textures/{n}.jpg', c[..., ::-1], [1, 90])
        x, y = B[..., 0] / 127.5 - 1, B[..., 1] / 127.5 - 1; z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1)); N = np.dstack([x, y, z]); N = cv2.resize(N.astype('f4'), (512, 512), interpolation=cv2.INTER_AREA); N /= np.linalg.norm(N, axis=2, keepdims=True); cv2.imwrite(f'{O}/textures/{n}_n.png', ((N * .5 + .5) * 255).round().astype('u1')[..., ::-1])
# ---------------------------------------------------------------- atlas: 1024 x 512, ink only
W, HH, PX = 1024, 512, 44
def icon(draw, n=96):
    a = np.zeros((n, n), 'u1'); s = ca.ImageSurface.create_for_data(memoryview(np.zeros((n, n, 4), 'u1')).cast('B'), ca.FORMAT_ARGB32, n, n); c = ca.Context(s); c.scale(n / 96, n / 96); c.set_source_rgba(1, 1, 1, 1); c.set_line_cap(1); c.set_line_join(1); draw(c); s.flush(); return np.frombuffer(s.get_data(), 'u1').reshape(n, n, 4)[..., 3].copy()
def limb(c, w, *p):
    c.set_line_width(w); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.stroke()
def head(c, x, y, r=8.5): c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def jump(c): head(c, 52, 15); limb(c, 12, (50, 32), (46, 52)); limb(c, 8, (49, 32), (66, 22)); limb(c, 8, (49, 33), (32, 28)); limb(c, 9, (46, 52), (62, 60), (57, 75)); limb(c, 9, (46, 52), (36, 66), (22, 66)); limb(c, 5, (34, 88), (62, 88))
def crouch(c): head(c, 58, 24); limb(c, 13, (52, 40), (38, 58)); limb(c, 8, (52, 42), (64, 56), (74, 50)); limb(c, 10, (38, 60), (60, 62), (56, 84), (66, 84)); limb(c, 9, (38, 60), (36, 74), (22, 84))
def prone(c): head(c, 76, 44); limb(c, 13, (62, 56), (40, 63)); limb(c, 8, (62, 57), (70, 69), (84, 66)); limb(c, 9, (40, 64), (24, 67), (9, 66)); limb(c, 5, (8, 80), (88, 80))
def stand(c): head(c, 48, 16); limb(c, 14, (48, 34), (48, 54)); limb(c, 7, (40, 34), (33, 56)); limb(c, 7, (56, 34), (63, 56)); limb(c, 9, (45, 56), (42, 86)); limb(c, 9, (51, 56), (54, 86))
def run(c): head(c, 60, 15); limb(c, 12, (54, 31), (44, 51)); limb(c, 8, (54, 32), (66, 44), (78, 38)); limb(c, 8, (52, 32), (36, 34), (30, 46)); limb(c, 9, (44, 52), (60, 62), (54, 82)); limb(c, 9, (44, 52), (36, 68), (18, 70))
def again(c): c.set_line_width(9); c.arc(48, 50, 27, -.9, 4.1); c.stroke(); c.move_to(56, 8); c.line_to(82, 24); c.line_to(56, 38); c.close_path(); c.fill()
def heart(c): c.move_to(48, 82); c.curve_to(6, 52, 12, 18, 34, 18); c.curve_to(43, 18, 48, 27, 48, 31); c.curve_to(48, 27, 53, 18, 62, 18); c.curve_to(84, 18, 90, 52, 48, 82); c.fill()
def bolt(c): [c.line_to(*p) for p in ((56, 8), (24, 54), (45, 54), (38, 88), (72, 40), (51, 40))]; c.close_path(); c.fill()
def mark(c): c.move_to(48, 90); c.curve_to(40, 74, 20, 58, 20, 38); c.arc(48, 38, 28, math.pi, 0); c.curve_to(76, 58, 56, 74, 48, 90); c.arc(48, 38, 11, 0, 2 * math.pi); c.set_fill_rule(1); c.fill()
def shot(c): c.translate(48, 48); c.rotate(.785); c.move_to(-9, 30); c.line_to(-9, -8); c.curve_to(-9, -22, -4, -30, 0, -36); c.curve_to(4, -30, 9, -22, 9, -8); c.line_to(9, 30); c.close_path(); c.fill(); c.set_operator(ca.OPERATOR_CLEAR); c.rectangle(-12, 13, 24, 4); c.fill()
def aim(c): c.set_line_width(6); c.arc(48, 48, 24, 0, 2 * math.pi); c.stroke(); [limb(c, 6, (48 + a * 16, 48 + b * 16), (48 + a * 38, 48 + b * 38)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; c.arc(48, 48, 4, 0, 2 * math.pi); c.fill()
def reload(c): [((c.arc(48, 48, 28, a + .35, a + 2.45), c.set_line_width(9), c.stroke()), (c.save(), c.translate(48 + 28 * math.cos(a + 2.6), 48 + 28 * math.sin(a + 2.6)), c.rotate(a + 2.6 + math.pi / 2), c.move_to(14, 0), c.line_to(-8, -15), c.line_to(-8, 15), c.close_path(), c.fill(), c.restore())) for a in (0, math.pi)]
def nade(c): c.arc(44, 58, 25, 0, 2 * math.pi); c.fill(); c.rectangle(34, 22, 20, 14); c.fill(); limb(c, 6, (52, 22), (72, 30), (76, 50)); c.set_operator(ca.OPERATOR_CLEAR); limb(c, 3.5, (20, 52), (68, 52)); limb(c, 3.5, (20, 66), (68, 66))
def heal(c): c.rectangle(38, 14, 20, 68); c.fill(); c.rectangle(14, 38, 68, 20); c.fill()
def bag(c): c.move_to(20, 84); c.line_to(20, 46); c.curve_to(20, 26, 32, 20, 48, 20); c.curve_to(64, 20, 76, 26, 76, 46); c.line_to(76, 84); c.close_path(); c.fill(); c.set_line_width(6); c.arc(48, 20, 11, math.pi, 0); c.stroke(); c.set_operator(ca.OPERATOR_CLEAR); limb(c, 4, (30, 58), (66, 58)); limb(c, 4, (30, 58), (30, 76), (66, 76), (66, 58))
def take(c): limb(c, 9, (48, 16), (48, 52)); c.move_to(28, 44); c.line_to(48, 68); c.line_to(68, 44); c.close_path(); c.fill(); limb(c, 9, (18, 66), (18, 82), (78, 82), (78, 66))
def knife(c): c.translate(48, 48); c.rotate(-.785); c.move_to(-8, -2); c.line_to(38, -6); c.curve_to(34, 8, 20, 12, -8, 12); c.close_path(); c.fill(); limb(c, 5, (-11, -10), (-11, 18)); limb(c, 12, (-18, 4), (-38, 4))
ICONS = dict(jump=jump, crouch=crouch, prone=prone, stand=stand, run=run, again=again, heart=heart, bolt=bolt, mark=mark, shot=shot, aim=aim, reload=reload, nade=nade, heal=heal, bag=bag, take=take, knife=knife)
def atlas():
    F = ImageFont.truetype(R + '/platform/android/app/src/main/res/font/rajdhani_bold.ttf', PX); im = Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im); x, y, L = 2, 2, 56; out = []
    for ch in [chr(c) for c in range(33, 127)] + list('áéíóúüñÁÉÍÓÚÑ¡¿·'):
        w = math.ceil(F.getlength(ch)) + 4
        if x + w > W: x, y = 2, y + L + 2
        d.text((x + 2, y + 40), ch, font=F, fill=255, anchor='ls'); out.append((ord(ch), x, y, w, F.getlength(ch))); x += w + 2
    A = np.array(im); y += L + 6; x = 2; ic = []
    for n, f in ICONS.items():
        if x + 100 > W: x, y = 2, y + 100
        A[y:y + 96, x:x + 96] = icon(f); ic.append((n, x, y)); x += 100
    assert y + 96 <= HH, y; cv2.imwrite(O + '/textures/ui.png', A)
    with open(H + '/../src/atlas.inc', 'w') as f:
        f.write('// made by royale/tools/assets.py\nstruct Glyph { uint32_t code; float x, y, w, advance; };\ninline constexpr float kAtlasW=%d, kAtlasH=%d, kGlyphH=%d, kGlyphPx=%d, kGlyphBase=40, kSpace=%.2ff, kIconPx=96;\n' % (W, HH, L, PX, F.getlength(' ')))
        f.write('inline constexpr Glyph kGlyphs[]={' + ','.join('{%d,%d,%d,%d,%.2ff}' % g for g in out) + '};\nenum class Icon { ' + ', '.join(n.capitalize() for n, *_ in ic) + ' };\ninline constexpr float kIcons[][2]={' + ','.join('{%d,%d}' % (a, b) for _, a, b in ic) + '};\n')
if __name__ == '__main__': 'ui' in sys.argv or surfaces(); atlas(); os.system(f'du -sh {O}')
