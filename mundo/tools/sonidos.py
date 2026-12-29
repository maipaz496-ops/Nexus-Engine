#!/usr/bin/env python3
"""The sounds of the open world, all made here from nothing: wind, birds, a jump, the portal, and the music of Prados de Alba (an own piece).   sonidos.py out_dir"""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
R = 32000; O = sys.argv[1]; rng = np.random.default_rng(5); os.makedirs(O, exist_ok=True)
def save(n, x, peak=.8):
    x = np.asarray(x); x = x / max(1e-9, np.abs(x).max()) * peak; w = wave.open(os.path.join(O, n + ".wav"), "wb"); w.setnchannels(1 if x.ndim == 1 else 2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
def wrap(x, n): y = x[:n].copy(); t = x[n:]; y[:len(t)] += t; return y                 # the tail sounds over the beginning: no seam in the loop
def band(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=R, output="sos"), x)
# wind over grass: periodic noise made in frequency, two slow swells that close
n = 16 * R; f = np.fft.rfftfreq(n, 1 / R)
def hiss(lo, hi, tilt): A = (f > 20) * np.exp(-(lo / np.maximum(f, 1)) ** 2) * np.exp(-(f / hi) ** 2) / np.maximum(f, 20) ** tilt; return np.fft.irfft(A * np.exp(2j * np.pi * rng.random(len(f))), n)
t = np.arange(n) / n * 2 * np.pi; a, b = hiss(60, 500, .6), hiss(900, 5200, .5); a /= a.std(); b /= b.std()
save("viento", a * (.6 + .3 * np.sin(2 * t + 1) + .1 * np.sin(5 * t)) + .5 * b * (.35 + .25 * np.sin(3 * t) + .2 * np.sin(4 * t + 2)), .5)
def chirp(fr, to, d, bend=1.): u = np.linspace(0, 1, int(d * R)); q = fr + (to - fr) * u ** bend; return np.sin(2 * np.pi * np.cumsum(q) / R) * np.sin(np.pi * u) ** 1.4
def line(*p): L = np.zeros(int(2.6 * R)); 
rooms = np.exp(-np.arange(int(.7 * R)) / (.16 * R)) * rng.standard_normal(int(.7 * R)); rooms = band(rooms, 900, 6000); rooms /= np.sqrt((rooms ** 2).sum())
for i in range(5):
    y = np.zeros(int(2.4 * R)); at = 0.; base = rng.uniform(2600, 4300); k = [6, 3, 9, 4, 5][i]
    for j in range(k):
        c = [lambda: chirp(base * 1.25, base * .85, .09), lambda: chirp(base * .8, base * 1.1, .24, .5) , lambda: chirp(base * (1 + .1 * (j % 2)), base * 1.3, .055), lambda: chirp(base * .62, base * (.55 + .06 * j), .3, 2), lambda: chirp(base, base * 1.5, .07) + .4 * chirp(base * 2, base * 3, .07)][i]() * rng.uniform(.6, 1)
        s = int(at * R); y[s:s + len(c)] += c; at += [.16, .42, .085, .40, .19][i] * rng.uniform(.9, 1.15)
    save("pajaro_%d" % (i + 1), y + .5 * fftconvolve(y, rooms)[:len(y)], .6)
u = np.arange(int(.22 * R)) / R; save("salto", band(rng.standard_normal(len(u)), 300, 2400) * np.exp(-((u - .05) / .05) ** 2), .5)
u = np.arange(int(2.2 * R)) / R; save("portal", sum(np.sin(2 * np.pi * q * u * (1 + .002 * np.sin(9 * u))) * np.exp(-((u - s) / (.5 if u is None else 1.)).clip(0) * 2.6) * (u > s) * (1 - np.exp(-(u - s).clip(0) * 60)) * v for q, s, v in [(587.3, 0, .6), (880, .09, .6), (1174.7, .18, .6), (1480, .27, .5), (1760, .36, .5), (2349.3, .48, .35)]), .6)
# ---- the music: D major with a raised fourth here and there, 24 bars of four at 76, harp, strings, flute
beat = 60 / 76.; bars = 24; N = int(bars * 4 * beat * R); T = int(6 * R); note = lambda m: 440 * 2 ** ((m - 69) / 12)
bus = {k: np.zeros(N + T) for k in ("harp", "str", "flute", "bell")}
def put(k, at, x, v): s = int(at * beat * R); x = x[:N + T - s]; bus[k][s:s + len(x)] += x * v
def pluck(m, d=3.2):
    f0 = note(m); u = np.arange(int(d * R)) / R; y = np.zeros(len(u))
    for h in range(1, 9):
        if f0 * h > 11000: break
        y += np.sin(2 * np.pi * f0 * h * (1 + .0004 * h * h) * u + rng.random()) * np.exp(-u * (1.3 + .9 * h) * (f0 / 300) ** .35) / h ** 1.25 * (1 if h % 5 else .3)
    return y * (1 - np.exp(-u * 700))
def pad(m, d):
    u = np.arange(int((d + 1.6) * R)) / R; e = np.clip(u / 1.1, 0, 1) ** 1.2 * np.clip((d + 1.6 - u) / 1.6, 0, 1) ** 1.3; y = np.zeros(len(u)); f0 = note(m)
    for det in (-.0035, 0, .0031):
        p = rng.random(12) * 6.28; vib = .0016 * np.sin(2 * np.pi * (4.6 + det * 90) * u + p[0]) / (4.6)
        for h in range(1, 10): y += np.sin(2 * np.pi * f0 * h * (1 + det) * (u + vib) + p[h]) / h ** 1.55
    return y * e
def flute(m, d, frm=None):
    u = np.arange(int((d + .25) * R)) / R; f0 = note(m); g = f0 if frm is None else f0 + (note(frm) - f0) * np.exp(-u / .025); vib = np.sin(2 * np.pi * 5.1 * u) * np.clip((u - .28) / .5, 0, 1); ph = 2 * np.pi * np.cumsum(g * (1 + .0045 * vib)) / R
    e = np.clip(u / .07, 0, 1) * np.clip((d + .25 - u) / .22, 0, 1) * (.86 + .14 * np.clip(u / .4, 0, 1)) * (1 + .08 * vib); return (np.sin(ph) + .28 * np.sin(2 * ph + .4) + .10 * np.sin(3 * ph) + .035 * np.sin(4 * ph) + .05 * band(rng.standard_normal(len(u)), f0 * .9, min(f0 * 2.4, 9000))) * e
C = {"D": (38, 57, 62, 66, 69, 74), "A": (45, 57, 61, 64, 69, 73), "Bm": (47, 54, 62, 66, 71, 74), "G": (43, 55, 59, 62, 67, 71), "Em": (40, 55, 59, 64, 67, 71), "E": (40, 56, 59, 64, 68, 71), "F#m": (42, 57, 61, 66, 69, 73), "Gm7": (43, 57, 59, 62, 66, 71)}
song = "D F#m G A | D Bm Em A | G A F#m Bm | Em G A A | D E G D | Bm F#m Gm7 A".replace("|", "").split()
for b, c in enumerate(song):
    r, *v = C[c]; full = b >= 8; put("harp", b * 4, pluck(r, 4.5), .85)
    fig = [0, 2, 3, 4, 3, 2, 1, 2] if b % 4 < 3 else [0, 1, 2, 3, 4, 3, 4, 2]
    for i, q in enumerate(fig): put("harp", b * 4 + i * .5 + rng.uniform(0, .012), pluck(v[q] + (12 if full and i == 3 else 0)), .34 + .12 * (i % 4 == 0) + .05 * rng.random())
    if b >= 2 or True:
        for m in v[0:4]: put("str", b * 4, pad(m, 4 * beat), .16 if b < 4 else .24)
        if full: put("str", b * 4, pad(r + 12, 4 * beat), .24)
    if b % 4 == 3 or b >= 20: put("bell", b * 4 + 2, pluck(v[4] + 12, 4), .16)
tune = [(4, "74 1.5,76 .5,78 1,81 1|79 1,78 .5,76 .5,74 2|76 1.5,78 .5,79 1,83 1|81 3,0 1"), (8, "83 1.5,81 .5,79 1,78 .5,79 .5|81 1.5,78 .5,76 2|78 1,81 1,85 1,81 1|83 3,81 .5,79 .5"), (12, "79 1.5,78 .5,76 1,74 1|74 1,76 1,78 1,79 1|81 2,76 2|81 2.5,0 1.5"), (16, "86 1.5,85 .5,83 .5,81 .5,78 1|80 1.5,81 .5,83 2|83 1,81 .5,79 .5,78 1,74 1|78 3,0 1"), (20, "78 1.5,79 .5,78 1,74 1|73 1.5,74 .5,76 1,69 1|71 1,74 1,78 1.5,76 .5|76 3,0 1")]
for start, s in tune:
    at = start * 4.; last = None
    for w in s.replace("|", ",").split(","):
        m, d = w.split(); m = int(m); d = float(d)
        if m: put("flute", at, flute(m, d * beat * .97, last), .30); last = m
        else: last = None
        at += d
k = np.arange(int(2.6 * R)) / R; halls = [sosfilt(butter(1, 5200, fs=R, output="sos"), rng.standard_normal(len(k))) * np.exp(-k * 2.7) for _ in (0, 1)]; out = []
for s, h in enumerate(halls):
    h = h / np.sqrt((h ** 2).sum()); p = {"harp": (.85, .62), "str": (.62, .85), "flute": (.74, .70), "bell": (.5, .9)}; dry = sum(bus[c] * p[c][s] for c in bus); wet = fftconvolve(bus["harp"] * .7 + bus["str"] * .5 + bus["flute"] * 1. + bus["bell"] * 1.2, h)[:N + T]; x = dry + .34 * wet; out.append(wrap(sosfilt(butter(1, 45, "high", fs=R, output="sos"), x), N))
save("musica_alba", np.tanh(np.stack(out, 1) / np.abs(np.stack(out, 1)).max() * 1.5) , .72)
