"""Bodies of the bots: eight of the people of the city (tools/gente, made here), without their clips.  python3 royale/tools/gente.py  ->  models/gente.bin, textures/gente_*.ktx"""
import math, os, struct, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import assets as A
P = A.R + '/assets/models/park/'; b = open(P + 'gente.bin', 'rb').read(); j, c, m = struct.unpack('<3I', b[4:16]); o = 16; piv = b[o:o + 336]; o += 672; WHO = ['mora', 'vera', 'nadia', 'pixel', 'bruno', 'teo', 'don', 'lio']; out = []
for i in range(c): f = struct.unpack('<I', b[o + 16:o + 20])[0]; o += 28 + f * 28 * 48
V = np.dtype([('p', '<f4', 3), ('n', '<f4', 3), ('u', '<f4', 2), ('j', 'u1', 4), ('w', 'u1', 4)]); pv = np.frombuffer(piv, '<f4').reshape(28, 3)
def fists(raw):
    """The hands of the city hang open; here they close round something: what is past the palm is rolled towards it."""
    v = np.frombuffer(raw, V).copy()
    for h, side in ((17, 1), (21, -1)):
        k = ((v['j'] == h) * v['w'].astype(float)).sum(1) > 130
        if k.sum() < 8: continue
        p = v['p'][k].astype(float); d = p - pv[h]; f = d[np.linalg.norm(d, axis=1) > np.quantile(np.linalg.norm(d, axis=1), .8)].mean(0); f /= np.linalg.norm(f); q = d - np.outer(d @ f, f); far = d @ f > .08; _, _, W = np.linalg.svd((q - q.mean(0))[far] if far.sum() > 6 else q - q.mean(0)); a = W[0] - f * (W[0] @ f); a /= np.linalg.norm(a); m = np.cross(a, f)
        if m[0] * side > 0: a, m = -a, -m                      # out of the palm: towards the body
        t = d @ f; x = d @ m; y = d @ a; r0 = .082; R = .024; s = np.maximum(0, t - r0); g = np.minimum(s / R * .92, 2.75); over = s - g / .92 * R; c, S = np.cos(g), np.sin(g); e = x - R      # rolled round a bar as thick as a grip
        t2 = np.where(s > 0, r0 - e * S + over * c, t); x2 = np.where(s > 0, R + e * c + over * S, x); v['p'][k] = pv[h] + np.outer(t2, f) + np.outer(x2, m) + np.outer(y, a); n = v['n'][k].astype(float); nt, nx, ny = n @ f, n @ m, n @ a; v['n'][k] = np.outer(nt * c - nx * S, f) + np.outer(nt * S + nx * c, m) + np.outer(ny, a)
    return v.tobytes()
for i in range(m):
    n = b[o:o + 16].split(b'\0')[0].decode(); kind, lod, v, t = struct.unpack('<4I', b[o + 16:o + 32]); size = 32 + v * 40 + t * 2
    if n in WHO: out.append(b[o:o + 32] + fists(b[o + 32:o + 32 + v * 40]) + b[o + 32 + v * 40:o + size])
    o += size
assert len(out) == 24; open(A.O + '/models/gente.bin', 'wb').write(b'GEN3' + struct.pack('<2I', j, len(out)) + piv + b''.join(out))
def skins(n):
    """The picture, and two worked out from it: relief (folds, seams, threads, strands) and what each part is made of (r skin, g roughness, b hair; r and b: eye)."""
    a = cv2.imread(f'{A.HD}/fuente/gente_{n}.png' if A.HD else P + f'gente_{n}.jpg')[..., ::-1]; Z = A.K2; z_ = lambda v: v * Z; f = a.astype('f4') / 255; L = cv2.cvtColor(f, cv2.COLOR_RGB2LAB); lum = L[..., 0] / 100; H, W = lum.shape; B = lambda s, x=lum: cv2.GaussianBlur(x, (0, 0), s * Z)
    tone = np.median(L[560 * Z:640 * Z, 20 * Z:120 * Z].reshape(-1, 3), 0); d = np.sqrt(((L[..., 1:] - tone[1:]) ** 2).sum(2) + (.35 * (L[..., 0] - tone[0])) ** 2); like = 1 - np.clip((d - 13) / 12, 0, 1)
    skin, hair, rough, high, deep = np.zeros((H, W), 'f4'), np.zeros((H, W), 'f4'), np.full((H, W), .84, 'f4'), np.full((H, W), 1.5, 'f4'), np.full((H, W), 1.3, 'f4')
    def put(x0, y0, x1, y1, s=0, h=0, r=.84, hi=1.5, lo=1.3): q = np.s_[y0 * Z:y1 * Z, x0 * Z:x1 * Z]; skin[q], hair[q], rough[q], high[q], deep[q] = s, h, r, hi, lo
    put(0, 0, 512, 302, 1, 0, .50, .5, .25); top = np.zeros((H, W), bool); top[:135 * Z, :512 * Z] = 1; top[:235 * Z, :95 * Z] = 1; top[:235 * Z, 415 * Z:512 * Z] = 1; k = np.where(top, 1 - like, 0); k = cv2.GaussianBlur(k, (0, 0), 1.2 * Z); skin -= k * skin; hair += k; rough = rough * (1 - k) + .42 * k; high = high * (1 - k) + 1.1 * k
    y, x = np.mgrid[:H, :W].astype('f4') / Z; lips = np.exp(-((x - 256) / 40) ** 2 - ((y - 203) / 12) ** 2); shiny = np.exp(-((x - 256) / 26) ** 2 - ((y - 150) / 60) ** 2) + .7 * np.exp(-((x - 256) / 90) ** 2 - ((y - 78) / 22) ** 2); rough -= (.20 * lips + .10 * np.clip(shiny, 0, 1)) * (y < 302) * (x < 512) * skin
    put(0, 302, 215, 512, 1, 0, .52, .4, .2); put(3, 305, 129, 433, 1, 1, .12, 0, 0); put(133, 413, 213, 431, 0, 0, .7, 0, 0); put(215, 303, 512, 512, 0, 1, .40, 1.2, .2); put(512, 0, 1024, 512); put(0, 512, 256, 768, 1, 0, .54, .5, .3); put(256, 512, 512, 768, 0, 0, .88, 1.8, 1.8); put(512, 512, 768, 1024, 0, 1, .40, 1.3, .2); put(768, 512, 1024, 1024, 0, 0, .86, .6, .4); put(0, 768, 256, 1024, 0, 0, .90, 2.0, 1.6); put(256, 768, 512, 906, 0, 0, .52, 1.2, .9); put(256, 906, 512, 1024, 0, 0, .45, 1.0, .6); put(770, 80, 1024, 200, 0, 0, .50, 1.2, .9)      # shoes shine
    for x0, y0, x1, y1 in ((806, 264, 892, 340), (733, 338, 842, 442)): q = np.s_[y0 * Z:y1 * Z, x0 * Z:x1 * Z]; s = (like[q] > .5).astype('f4'); skin[q] = s; rough[q] = np.where(s > .5, .54, rough[q]); high[q] = np.where(s > .5, .5, high[q]); deep[q] = np.where(s > .5, .3, deep[q])
    fine = (B(.8) - B(3.5)) * high; fold = (B(4) - B(26)) * deep; e = np.clip(fine, -.10, .10) * 9 + (np.clip((lum - B(.45)) * high, -.05, .05) * 7 if Z > 1 else 0) + np.clip(fold, -.25, .25) * 20; gx = cv2.Sobel(e, cv2.CV_32F, 1, 0) / 8 * 1.6 * Z ** .6; gy = cv2.Sobel(e, cv2.CV_32F, 0, 1) / 8 * 1.6 * Z ** .6; l = np.sqrt(gx * gx + gy * gy + 1)
    rough = np.clip(rough - (lum - B(9)) * .5 * (hair < .5), .08, 1); A.ktx('gente_' + n, a); A.ktx(f'gente_{n}_n', (np.dstack([-gx / l, gy / l, 1 / l]) * .5 + .5) * 255, False); m = np.dstack([skin, rough, hair]); m = cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_AREA); mask(f'gente_{n}_m', m)
    return m
def mask(name, m):
    """Plain numbers, not a normal map: the smaller copies are averages."""
    if A.HD: cv2.imwrite(f'{A.HD}/{name}.m.png', (np.clip(m, 0, 1)[..., ::-1] * 255 + .5).astype('u1')); return
    import etcpak; Q = []; m = np.clip(m, 0, 1).astype('f4'); h, w = m.shape[:2]
    while True:
        p = np.dstack([m, np.ones(m.shape[:2], 'f4')]); b, c = p.shape[:2]; p = np.pad(p, ((0, -b % 4), (0, -c % 4), (0, 0)), mode='edge'); u = np.ascontiguousarray((p * 255 + .5).astype('u1')); Q.append(etcpak.compress_etc2_rgb(u.tobytes(), u.shape[1], u.shape[0]))
        if max(b, c) == 1: break
        k = (max(1, c // 2), max(1, b // 2)); m = cv2.resize(m, k, interpolation=cv2.INTER_AREA).reshape(k[1], k[0], 3)
    with open(f'{A.O}/textures/{name}.ktx', 'wb') as f:
        f.write(b'\xabKTX 11\xbb\r\n\x1a\n' + struct.pack('<13I', 0x04030201, 0, 1, 0, 0x9274, 0x1907, w, h, 0, 0, 1, len(Q), 0))
        for b in Q: f.write(struct.pack('<I', len(b)) + b + b'\0' * (-len(b) % 4))
for n in WHO:
    m = skins(n)
    if len(sys.argv) > 1: cv2.imwrite(f'{sys.argv[1]}/{n}_m.png', m[..., ::-1] * 255)
