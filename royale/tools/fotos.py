"""Colour pictures of everything that can be carried, drawn from the models themselves (assets/models/armas.bin) for the pack screen.  python3 royale/tools/fotos.py -> textures/cosas.png: 6 x 4 of 170 x 128"""
import struct, sys, numpy as np, cv2, math, os
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/../assets'; K = 4; W, HH = 170, 128
T = cv2.imread(O + '/textures/armas.png')[..., ::-1].astype('f4') / 255; T = np.where(T < .04045, T / 12.92, ((T + .055) / 1.055) ** 2.4); R = cv2.imread(O + '/textures/armas_orm.png')[..., ::-1].astype('f4') / 255
def draw(v, i, yaw, pitch, T=T, R=R):
    w, h = W * K, HH * K; cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch); M = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); p = v[:, :3] @ M.T; n = v[:, 3:6] @ M.T; lo, hi = p.min(0), p.max(0); k = min((w - 12 * K) / (hi[0] - lo[0]), (h - 12 * K) / (hi[1] - lo[1]))
    x = (p[:, 0] - (lo[0] + hi[0]) / 2) * k + w / 2; y = h / 2 - (p[:, 1] - (lo[1] + hi[1]) / 2) * k; Z = np.full((h, w), -1e9, 'f4'); N = np.zeros((h, w, 3), 'f4'); U = np.zeros((h, w, 2), 'f4')
    for f in i:
        a, b, c = f; x0, x1, y0, y1 = max(0, int(x[f].min())), min(w - 1, int(x[f].max()) + 1), max(0, int(y[f].min())), min(h - 1, int(y[f].max()) + 1); d = (y[b] - y[c]) * (x[a] - x[c]) + (x[c] - x[b]) * (y[a] - y[c])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); A = ((y[b] - y[c]) * (X - x[c]) + (x[c] - x[b]) * (Y - y[c])) / d; B = ((y[c] - y[a]) * (X - x[c]) + (x[a] - x[c]) * (Y - y[c])) / d; C = 1 - A - B; z = A * p[a, 2] + B * p[b, 2] + C * p[c, 2]; s = Z[y0:y1 + 1, x0:x1 + 1]; ok = (A >= -.001) & (B >= -.001) & (C >= -.001) & (z > s)
        if ok.any(): s[ok] = z[ok]; N[y0:y1 + 1, x0:x1 + 1][ok] = (A[..., None] * n[a] + B[..., None] * n[b] + C[..., None] * n[c])[ok]; U[y0:y1 + 1, x0:x1 + 1][ok] = (A[..., None] * v[a, 6:] + B[..., None] * v[b, 6:] + C[..., None] * v[c, 6:])[ok]
    m = Z > -1e8; N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-6); N[..., 2] = np.abs(N[..., 2]); q = np.clip((U * [T.shape[1], T.shape[0]]).astype(int), 0, [T.shape[1] - 1, T.shape[0] - 1]); base = T[q[..., 1], q[..., 0]]; orm = R[q[..., 1], q[..., 0]]; met = orm[..., 2:]; ro = orm[..., 1:2]
    d = np.where(m, Z, Z[m].min()); ao = np.clip(1 - 5.5 * np.maximum(cv2.GaussianBlur(d, (0, 0), 14) - d, 0) / (hi[2] - lo[2] + .02), .45, 1)[..., None]
    L = lambda a: np.array(a) / np.linalg.norm(a); key, rim = L((-.55, .75, .6)), L((.9, .35, -.15)); dif = np.clip(N @ key, 0, 1)[..., None] * 1.9 + (.55 + .35 * N[..., 1:2]) + np.clip(N @ rim, 0, 1)[..., None] * np.array([.5, .8, 1.1]); hlf = L(key + np.array([0, 0, 1.])); sp_ = np.clip(N @ hlf, 0, 1)[..., None] ** (4 + 60 * (1 - ro) ** 2) * (1.15 - ro)
    env = .35 + .9 * np.clip(N[..., 1:2] * .5 + .5, 0, 1) ** 2; c = (base * (1 - met) * dif + base * met * env * 2.2 + sp_ * (.35 * (1 - met) + 1.6 * met * base)) * ao; c = np.where(base.max(2, keepdims=True) < .06, c * 1.9 + .012, c); c = c * .72; c = c / (1 + .35 * c); c = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
    a = m.astype('f4'); im = np.dstack([c * a[..., None], a]).astype('f4'); im = cv2.resize(im, (W, HH), interpolation=cv2.INTER_AREA); al = im[..., 3:]; return np.dstack([np.clip(im[..., :3] / np.maximum(al, .004), 0, 1), al])
fj = np.load(os.environ.get('FORJA', '/tmp/fj') + '/skin.npz'); T2, R2 = fj['c'].astype('f4'), fj['orm'].astype('f4'); b2 = open(O + '/models/armas3d.bin', 'rb').read(); o2 = 8      # the arms in detail: baked by forja.py
b = open(O + '/models/armas.bin', 'rb').read(); o = 8; S = np.zeros((4 * HH, 1024, 4), 'f4')
for n in range(24):
    nv, ni = struct.unpack_from('<II', b, o); o += 8; v = np.frombuffer(b, '<f4', nv * 8, o).reshape(-1, 8); o += nv * 32; i = np.frombuffer(b, '<u4', ni, o).reshape(-1, 3); o += ni * 4; yaw, pitch = (-1.35, .16) if n < 8 else (-.95, .28) if n < 15 else (.45, .12) if n < 18 else (.6, .2) if n < 21 else (-1.05, .20)
    if n < 7: nv, ni = struct.unpack_from('<II', b2, o2); o2 += 8; v = np.frombuffer(b2, '<f4', nv * 8, o2).reshape(-1, 8); o2 += nv * 32; i = np.frombuffer(b2, '<u4', ni, o2).reshape(-1, 3); o2 += ni * 4
    S[n // 6 * HH:n // 6 * HH + HH, n % 6 * W:n % 6 * W + W] = draw(v, i, yaw, pitch, *((T2, R2) if n < 7 else (T, R)))
S = (S * 255).round().astype('u1'); cv2.imwrite(O + '/textures/cosas.png', S[..., [2, 1, 0, 3]]); bg = np.full(S.shape[:2] + (3,), 60, 'f4'); a = S[..., 3:] / 255.; cv2.imwrite('/tmp/cosas.jpg', (S[..., 2::-1] * a + bg * (1 - a)).astype('u1'))
