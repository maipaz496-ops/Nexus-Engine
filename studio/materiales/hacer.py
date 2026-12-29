"""Makes the materials of RAGON:  python3 hacer.py [--lado 2048] [--a folder] [--prueba] [id ...]
For each: <id>_color.jpg (sRGB), <id>_normal.jpg (OpenGL, green up) and <id>_orm.png (R shade of the hollows, G roughness, B metallic), all tileable, and its line in materiales.json. Needs only bpy 5.3, numpy, scipy, OpenCV."""
import argparse, json, os, sys, time
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nodos, recetas, suelos      # suelos adds its own to recetas.R


def blur(a, s): return gaussian_filter(a, s, mode='wrap', truncate=3.0)
def lin(h): return np.array(nodos.lin(h)[:3], np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def finish(col, h, rough, metal, metres, dirt=None, worn=None, ao=1.0, soft=0, relief=1.0):
    """from the height: how light falls (normal), where little of it comes (AO), where dirt stays and what is rubbed"""
    side = h.shape[0]; px = metres / side; k = side / 2048.0; shade = np.ones_like(h)
    if soft: round_ = blur(h, soft * k); h = round_ + .35 * (h - round_)
    for s, w in ((1.5, .30), (5, .42), (16, .55), (48, .60)): shade *= 1 - np.clip((blur(h, s * k) - h) / (s * k * px * 1.6), 0, 1) * w * ao
    if dirt:
        c, amount, s = dirt; low = blur(h, s * k) - h; q = np.clip(low / (np.percentile(low, 97.5) + 1e-9), 0, 1) ** .8 * amount; col = col * (1 - q[..., None]) + lin(c) * q[..., None]; rough = np.clip(rough + .12 * q * (metal < .5) + .25 * q * (metal >= .5), 0, 1); metal = metal * (1 - .5 * q)
    if worn: amount, s = worn; up = h - blur(h, s * k); q = np.clip(up / (np.percentile(up, 98.5) + 1e-9), 0, 1) ** 1.5 * amount; col = col * (1 + q[..., None]); rough = np.clip(rough - .10 * q, 0, 1)
    h = h * relief; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px); n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return np.clip(col, 0, 1), n, shade, rough, metal


def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)
def eight(a): return np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
def seam(a):
    """the step over the edge of the tile against (the largest close to it, the largest anywhere in the tile). Up to 1 nobody can tell; the first is over 1 where a joint lies on the edge, then the second counts"""
    a = a.astype(np.float32); a = a if a.ndim == 3 else a[..., None]; out = [0, 0]
    for ax in (1, 0): q = np.abs(np.roll(a, -1, ax) - a).mean((1 - ax, 2)); e = q[-1]; w = q[:-1]; out[0] = max(out[0], e / (max(w[-6:].max(), w[:6].max()) + .05)); out[1] = max(out[1], e / (w.max() + .05))
    return out
def save(folder, id, col, n, ao, rough, metal):
    """row 0 of the numbers is the foot of the tile; a picture begins at the top"""
    c = eight(srgb(col))[::-1, :, ::-1]; nn = eight(n * .5 + .5)[::-1, :, ::-1]; fine = lambda a, s: (np.round(np.clip(a, 0, 1) * 255 / s) * s).clip(0, 255).astype(np.uint8); orm = np.stack([fine(metal, 3), fine(rough, 3), fine(ao, 5)], -1)[::-1]      # B, G, R for OpenCV; in coarse steps nobody sees, so that the png stays small
    q = [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_OPTIMIZE, 1]; cv2.imwrite(f'{folder}/{id}_color.jpg', c, q); cv2.imwrite(f'{folder}/{id}_normal.jpg', nn, [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_OPTIMIZE, 1, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); cv2.imwrite(f'{folder}/{id}_orm.png', orm, [cv2.IMWRITE_PNG_COMPRESSION, 9]); return np.max([seam(c), seam(nn), seam(orm)], axis=0)


def main():
    a = argparse.ArgumentParser(); a.add_argument('ids', nargs='*'); a.add_argument('--lado', type=int, default=2048); a.add_argument('--a', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fotos')); a = a.parse_args(); os.makedirs(a.a, exist_ok=True); book = os.path.join(a.a, '..', 'materiales.json') if a.lado == 2048 else os.path.join(a.a, 'materiales.json')
    done = {m['id']: m for m in json.load(open(book))['materiales']} if os.path.exists(book) else {}
    for id in a.ids or recetas.R:
        es, en, cat, metres, recipe, after = recetas.R[id]; t0 = time.time(); after = dict(after); laid = dict(things=after.pop('things', None), skin=after.pop('skin', None)); col, h, r, me, mask = nodos.bake(recipe, metres, a.lado, **laid); t1 = time.time(); col, n, ao, r, me = finish(col, h, r, me, metres, **after); s = save(a.a, id, col, n, ao, r, me); size = sum(os.path.getsize(f'{a.a}/{id}_{k}') for k in ('color.jpg', 'normal.jpg', 'orm.png'))
        done[id] = dict(id=id, nombre=es, name=en, categoria=cat, metros=metres, normal=1.0, color=f'fotos/{id}_color.jpg', normales=f'fotos/{id}_normal.jpg', orm=f'fotos/{id}_orm.png'); json.dump(dict(version=1, lado=a.lado, materiales=[done[k] for k in recetas.R if k in done]), open(book, 'w'), ensure_ascii=False, indent=1)
        print(f'{id}: nodes {t1 - t0:.0f} s, rest {time.time() - t1:.0f} s, {size / 1e6:.1f} MB, seam {s[0]:.2f} / {s[1]:.2f}, height {h.min() * 1000:.1f}..{h.max() * 1000:.1f} mm, slope {np.degrees(np.arccos(n[..., 2])).mean():.0f} deg, grey {srgb(col).mean():.2f}', flush=True)


if __name__ == '__main__': main()
