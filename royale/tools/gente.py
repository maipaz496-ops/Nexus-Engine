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
for n in WHO: A.ktx('gente_' + n, cv2.imread(P + f'gente_{n}.jpg')[..., ::-1])
