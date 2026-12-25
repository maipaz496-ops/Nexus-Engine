"""Tiling noise the sky makes its clouds from (nubes.png). r: heaps with round tops, g: small wisps that eat the edges, b: high, combed cirrus. usage: gen_nubes.py <out.png>"""
import numpy as np, cv2, sys
N = 512; r = np.random.default_rng(11); y, x = np.mgrid[0:N, 0:N] / N
def perlin(f, seed):
    g = np.random.default_rng(seed); a = g.random((f, f)) * 2 * np.pi; X, Y = x * f, y * f; i, j = X.astype(int), Y.astype(int); u, v = X - i, Y - j; s = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    d = lambda di, dj: np.cos(a[(j + dj) % f, (i + di) % f]) * (u - di) + np.sin(a[(j + dj) % f, (i + di) % f]) * (v - dj); U, V = s(u), s(v); return (d(0, 0) * (1 - U) + d(1, 0) * U) * (1 - V) + (d(0, 1) * (1 - U) + d(1, 1) * U) * V
def worley(f, seed):
    g = np.random.default_rng(seed); p = g.random((f, f, 2)); X, Y = x * f, y * f; i, j = X.astype(int), Y.astype(int); m = np.full((N, N), 9.)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): q = p[(j + b) % f, (i + a) % f]; m = np.minimum(m, (X - i - a - q[..., 0]) ** 2 + (Y - j - b - q[..., 1]) ** 2)
    return 1 - np.sqrt(m).clip(0, 1)
def norm(a): lo, hi = np.percentile(a, .5), np.percentile(a, 99.5); return ((a - lo) / (hi - lo)).clip(0, 1)
def flat(a): o = a.ravel().argsort().argsort() / a.size; return .55 * norm(a) + .45 * o.reshape(a.shape)                    # evenly spread, so that a coverage of 40 % covers about that
P = sum(perlin(f, 20 + f) * (4 / f) ** .9 for f in (4, 8, 16, 32, 64)); W = worley(6, 3) * .55 + worley(13, 4) * .28 + worley(27, 5) * .17; R = flat(norm(P) * .56 + norm(W) * .44)
G = norm(worley(16, 7) * .5 + worley(34, 8) * .3 + worley(70, 9) * .2 + .5 * perlin(48, 10)); C = np.zeros((N, N))
for k, f in enumerate((5, 11, 23, 47)): C += perlin(f, 60 + k) * .62 ** k
mx = (x * N + 26 * perlin(4, 90) * 2) % N; my = (y * N * 1 + 40 * perlin(3, 91)) % N; st = np.random.default_rng(3).random((N, N)).astype(np.float32); st = cv2.blur(np.hstack([st] * 3), (91, 3))[:, N:2 * N]; st = cv2.remap(np.pad(st, ((4, 4), (4, 4)), 'wrap'), (mx + 4).astype(np.float32), (my + 4).astype(np.float32), cv2.INTER_LINEAR); B = norm(norm(C) * .7 + norm(st) * .5)
cv2.imwrite(sys.argv[1], (np.dstack([B, G, R]) * 255).round().astype(np.uint8)); print('ok')
