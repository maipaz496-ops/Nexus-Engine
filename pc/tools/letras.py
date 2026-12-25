# Letters of the game's own text (Rajdhani, as in the phone version) -> src/letras.inc:  python3 tools/letras.py
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); F = ImageFont.truetype(H + '/../../platform/android/app/src/main/res/font/rajdhani_bold.ttf', 27); L = 32
chars = [chr(c) for c in range(32, 127)] + list('áéíóúüñÁÉÍÓÚÑ¡¿·Ƀ'); info, data = [], bytearray()
for ch in chars:
    base = 'B' if ch == 'Ƀ' else ch; w = max(1, round(F.getlength(base))) + (3 if ch == 'Ƀ' else 0); im = Image.new('L', (w + 2, L), 0); d = ImageDraw.Draw(im); d.text((4 if ch == 'Ƀ' else 1, 24), base, font=F, fill=255, anchor='ls')
    if ch == 'Ƀ': d.rectangle((0, 14, 9, 16), fill=255)
    info.append((ord(ch), len(data), w + 2, w)); data += im.tobytes()
with open(H + '/../src/letras.inc', 'w') as f:
    f.write('struct Letra { uint32_t code, at; uint16_t w, advance; };\nstatic constexpr Letra kLetras[]={' + ','.join('{%d,%d,%d,%d}' % i for i in info) + '};\nstatic constexpr uint8_t kTinta[]={' + ','.join(map(str, data)) + '};\n')
print(len(chars), 'letras', len(data), 'bytes')
