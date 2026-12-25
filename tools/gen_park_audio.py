#!/usr/bin/env python3
"""Generates the Nexus Park sounds that the project did not have (assets/audio/park). Everything is synthesised here: no third-party recordings."""
import os, wave
import numpy as np
R = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio", "park")
rng = np.random.default_rng(7)

def band(n, lo, hi, slope=0.0):
    """Noise limited to lo..hi Hz with soft edges; slope tilts the spectrum (dB-like exponent)."""
    f = np.fft.rfftfreq(n, 1 / R); s = np.fft.rfft(rng.standard_normal(n))
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4) * np.maximum(f, 20) ** slope
    x = np.fft.irfft(s * g, n); return x / np.abs(x).max()

def save(name, x, peak):
    x = x / np.abs(x).max() * peak
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())

def env(n, attack, decay): t = np.arange(n) / R; return np.minimum(1, t / attack) * np.exp(-t / decay)
def loop(x, fade):   # crossfade the tail into the head so the loop has no seam
    k = int(fade * R); a = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = x[:k] * np.sqrt(a) + x[-k:] * np.sqrt(1 - a); return y

os.makedirs(OUT, exist_ok=True)
for i in range(3):   # sand: a soft press and a grainy push-off
    n = int(.26 * R); x = band(n, 250, 2600, -.4) * env(n, .018, .055); k = int(.09 * R); x[k:] += .6 * band(n - k, 900, 5200, -.3) * env(n - k, .02, .045); save(f"step_sand_{i+1}", x, .5)
for i in range(3):   # wading
    n = int(.42 * R); t = np.arange(n) / R; x = band(n, 300, 3200, -.5) * env(n, .012, .10)
    for _ in range(7):
        a = rng.uniform(.03, .28); f0 = rng.uniform(420, 1100); d = np.maximum(0, t - a); x += .22 * np.sin(2 * np.pi * (f0 * d + 1400 * d * d)) * np.exp(-d / .025) * (t > a)
    save(f"step_water_{i+1}", x, .55)
n = int(1.3 * R); t = np.arange(n) / R; x = band(n, 120, 4200, -.45) * env(n, .008, .22) + .8 * band(n, 60, 420, -.2) * env(n, .01, .13)
for _ in range(26):
    a = rng.uniform(.12, 1.0); f0 = rng.uniform(350, 1300); d = np.maximum(0, t - a); x += .16 * (1.1 - a) * np.sin(2 * np.pi * (f0 * d + 1700 * d * d)) * np.exp(-d / .03) * (t > a)
save("splash", x, .8)
for i in range(2):   # swimming stroke: a slow swell of water
    n = int(.95 * R); t = np.arange(n) / R; save(f"swim_{i+1}", band(n, 160, 1900, -.6) * np.sin(np.pi * t / t[-1]) ** 2 * (1 + .4 * band(n, 2, 14)), .5)
def chirp(f0, f1, dur, wob=0): t = np.arange(int(dur * R)) / R; u = t / dur; f = f0 + (f1 - f0) * u + wob * np.sin(2 * np.pi * 28 * t); return np.sin(2 * np.pi * np.cumsum(f) / R) * np.sin(np.pi * u) ** 1.4
songs = [[(3300, 4300, .09, 0, .05), (4300, 3500, .11, 0, .07), (3300, 4500, .08, 0, .05), (4400, 3300, .16, 0, 0)],
         [(2700, 2500, .16, 160, .09), (2700, 2500, .16, 160, .09), (3100, 2300, .28, 120, 0)],
         [(4800, 5600, .045, 0, .045)] * 7]
for i, s in enumerate(songs):
    x = np.zeros(int(1.5 * R)); p = 200
    for f0, f1, d, w, gap in s: c = chirp(f0, f1, d, w); x[p:p + len(c)] += c; p += len(c) + int(gap * R)
    for delay, g in ((.047, .16), (.083, .10)): k = int(delay * R); x[k:] += g * x[:-k]   # a little open-air echo
    save(f"bird_{i+1}", x[:p + int(.35 * R)], .6)
n = int(8.0 * R); t = np.arange(n) / R; x = np.zeros(n)   # crickets: several insects, each with its own pitch and rhythm
for f0, per, g in ((4150, .92, 1.0), (4480, 1.13, .55), (3900, 1.37, .4), (4700, .81, .25)):
    ph = (t + rng.uniform(0, per)) % per; on = ph < .30; pulse = np.clip(np.sin(2 * np.pi * ph / .05), 0, 1) ** 1.5; x += g * on * pulse * np.sin(2 * np.pi * f0 * t)
x = x + .05 * band(n, 2500, 6000); save("crickets", loop(x, .5), .45)

def bell(notes, dur, bright=.35):   # cyberbits: short glassy notes
    n = int(dur * R); t = np.arange(n) / R; x = np.zeros(n)
    for a, f0, g in notes: d = np.maximum(0, t - a); on = t > a; x += g * on * np.exp(-d / .09) * (np.sin(2 * np.pi * f0 * d) + bright * np.sin(2 * np.pi * 2.76 * f0 * d) * np.exp(-d / .03))
    return x * np.minimum(1, (dur - t) / .03)
save("bits", bell([(0, 1320, .8), (.07, 1980, 1.), (.14, 2640, .7)], .55), .5)
save("compra", bell([(0, 990, .9), (.09, 1485, 1.)], .5) + .25 * np.pad(band(int(.05 * R), 1200, 6000), (0, int(.5 * R) - int(.05 * R))), .5)
save("sin_bits", bell([(0, 330, 1.), (.13, 262, 1.)], .45, .1), .45)

# rain: a bed of tiny drops of every size, and the same heard under a roof. Loops without a seam: made on a circle
def rain(sec, seed, lo, hi, drops, dull):
    r = np.random.default_rng(seed); n = int(sec * R); f = np.fft.rfftfreq(n, 1 / R); s = np.exp(2j * np.pi * r.random(len(f))); s *= (f > 30) * np.minimum(1, (f / lo) ** 1.1) / np.sqrt(1 + (f / hi) ** 3); x = np.fft.irfft(s, n); x /= np.abs(x).max()
    slow = np.fft.irfft(np.where((f > 0) & (f < 1.2), np.exp(2j * np.pi * r.random(len(f))), 0), n); x *= 1 + .16 * slow / np.abs(slow).max(); y = np.zeros(n)
    for _ in range(drops):
        k = int(r.integers(n)); m = int(R * r.uniform(.004, .016)); t = np.arange(m) / R; g = r.random() ** 3; f0 = r.uniform(900, 5200) * (1 - .6 * dull); y[(k + np.arange(m)) % n] += g * np.sin(2 * np.pi * f0 * t * (1 + 6 * t)) * np.exp(-t * r.uniform(260, 700)) * np.minimum(1, t * 6000)
    return .62 * x + .55 * y / np.abs(y).max()
save("lluvia", rain(9., 5, 900., 5200., 5200, 0.), .55); save("lluvia_techo", rain(9., 6, 160., 620., 2600, 1.), .5)
