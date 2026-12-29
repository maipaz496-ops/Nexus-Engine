#!/usr/bin/env python3
"""The mark of RAGON, drawn from formulas: the eye of a dragon between scales.   icono.py out.png [size]"""
import sys, numpy as np
from PIL import Image
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024; S = 2; n = N * S; y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1.; rng = np.random.default_rng(3)
def sm(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (np.asarray(b, float) - a) * t[..., None]
# scales: rows of rounded shingles, lit from above
k = 5.2; col = np.zeros((n, n, 3)); best = np.full((n, n), -9.); shade = np.zeros((n, n)); edge = np.zeros((n, n))
for r in range(-7, 8):
    off = .5 * (r % 2); u = x * k * .62 + off; i = np.floor(u + .5); du = (u - i) * 2; v = y * k * .8 - r * .62; R = np.hypot(du * .98, v * 1.12); inside = (R < 1.02) & (v > -1.1); put = inside & (r > best); best[put] = r; shade[put] = (1 - .62 * R[put]) * (.75 + .25 * -v[put]); edge[put] = sm(.74, 1., R[put]) * (.5 - .5 * v[put])
glow = np.exp(-(x ** 2 / .55 + y ** 2 / .20)); base = np.array([.030, .040, .058]); col = base * (.35 + 1.7 * shade[..., None]) + np.array([.95, .42, .10]) * (glow * (.10 + .55 * edge))[..., None] + np.array([.20, .26, .36]) * (edge * .28 * (1 - glow))[..., None]
c, s = np.cos(-.20), np.sin(-.20); X = x * c - y * s; Y = x * s + y * c; lid = .43 * (1 - np.abs(X / .84) ** 1.9).clip(0) ** .92 * np.where(Y < 0, 1.0, .86); d = lid - np.abs(Y + .02 * X)
rim = sm(-.085, -.02, d) * (np.abs(X) < .90); col = mix(col, [.012, .012, .016], rim * .95 * sm(.92, .80, np.abs(X))); eye = sm(-.004, .006, d) * (np.abs(X) < .84)
r = np.hypot(X, Y * 1.02); a = np.arctan2(Y, X); ray = sum(np.sin(a * f + p) * w for f, p, w in [(23, .4, .5), (41, 1.9, .35), (67, 4.1, .25), (11, 2.2, .3)]); t = np.clip(r / .52, 0, 1); iris = np.array([1., .80, .26]) * (1 - t)[..., None] ** 1.1 * 1.05 + np.array([.93, .36, .06]) * (np.exp(-((t - .55) / .33) ** 2))[..., None] * .85 + np.array([.34, .05, .02]) * sm(.6, 1.05, t)[..., None]; iris *= (1 + .16 * ray * sm(.05, .35, t))[..., None]; iris *= (.52 + .48 * sm(0, .16, d))[..., None]
slit = .088 * (1 - np.abs(Y / .43) ** 2.1).clip(0) ** .8; pu = sm(-.012, .012, slit - np.abs(X)); iris = mix(iris, [.010, .006, .006], pu); iris += np.array([1., .72, .30]) * (np.exp(-((np.abs(X) - slit - .016) / .018) ** 2) * (np.abs(Y) < .41) * .35)[..., None]
g = np.exp(-(((X + .165) / .062) ** 2 + ((Y + .175) / .045) ** 2) ** 1.6); iris += g[..., None] * .95; g = np.exp(-(((X - .21) / .03) ** 2 + ((Y - .17) / .022) ** 2)); iris += g[..., None] * .28
col = mix(col, iris, eye); col *= (1 - .32 * np.hypot(x, y) ** 2.2)[..., None]; col = np.clip(col, 0, 1) ** (1 / 1.75); im = Image.fromarray((col * 255 + .5).astype("u1")).resize((N, N), Image.LANCZOS); im.save(sys.argv[1])
