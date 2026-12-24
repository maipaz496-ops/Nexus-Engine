#!/usr/bin/env python3
"""Footsteps of Nexus Park (assets/audio/park/pie_*.wav), one family per kind of ground. All synthesised: no recordings.
A step is built the way it happens: the heel lands (a short blow that makes the ground ring), the sole rolls and rubs, small things on the ground crack
under it one by one (sand, grit, blades of grass, stones), and the toe pushes off. Running is one harder blow with a shorter roll."""
import math, os, wave
import numpy as np
R = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio", "park"); rng = np.random.default_rng(2026)
def noise(n, lo, hi, tilt=0.):
    f = np.fft.rfftfreq(n, 1 / R); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4) * (np.maximum(f, 30) / 1000) ** tilt; x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * g, n); return x / (x.std() + 1e-9)
def put(x, y, t, g=1.):
    i = int(t * R); m = min(len(y), len(x) - i)
    if m > 0 and i >= 0: x[i:i + m] += g * y[:m]
def blow(modes, soft):
    """a contact of `soft` seconds that excites the resonances (Hz, decay s, level) of ground and sole"""
    n = int(.22 * R); t = np.arange(n) / R; soft = soft * .45; y = sum(a * np.sin(2 * np.pi * f * rng.uniform(.93, 1.07) * t + rng.uniform(0, .6)) * np.exp(-t / (d * rng.uniform(.85, 1.2))) for f, d, a in modes)
    k = max(3, int(soft * R)); p = np.sin(np.pi * np.arange(k) / k); return np.convolve(y, p / p.sum())[:n]
def grains(n, a, b, count, lo, hi, dur, power=1.6, rise=.25):
    """`count` tiny cracks between a and b seconds: more of them early in the press, a few loud ones among many faint ones"""
    x = np.zeros(n)
    for _ in range(int(count * rng.uniform(.85, 1.15))):
        t = a + (b - a) * rng.beta(1.6, 2.4); f = np.exp(rng.uniform(np.log(lo), np.log(hi))); m = max(24, int(dur * rng.uniform(.5, 1.8) * R)); u = np.arange(m) / m
        e = np.minimum(1, u / rise) * np.exp(-4.5 * u); y = (np.sin(2 * np.pi * f * np.arange(m) / R + rng.uniform(0, 6.28)) * .6 + rng.standard_normal(m) * .5) * e; put(x, y, t, rng.pareto(power) * .25 + .06)
    return np.tanh(x * 1.2)
def swell(n, a, peak, b, sharp=1.):
    t = np.arange(n) / R; up = np.clip((t - a) / max(1e-4, peak - a), 0, 1); dn = np.clip((b - t) / max(1e-4, b - peak), 0, 1); return np.where(t < peak, up, dn) ** sharp
def room(x, taps, tail, lo, hi, level):
    y = x.copy()
    for d, g in taps: k = int(d * R * rng.uniform(.95, 1.05)); y[k:] += g * x[:-k]
    m = int(tail * 3 * R); ir = noise(m, lo, hi) * np.exp(-np.arange(m) / (tail * R)); N = len(x) + m; w = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]; return y + level * w / (np.abs(w).max() + 1e-9) * np.abs(x).max()
def save(name, x, peak=None):
    x = x - x.mean(); k = int(.012 * R); x[-k:] *= np.linspace(1, 0, k); x[:40] *= np.linspace(0, 1, 40); x = x / np.abs(x).max() * peak if peak else np.tanh(x * .9) / .9 * .92
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
def split(x, f0, f1=10500.):
    f = np.fft.rfftfreq(len(x), 1 / R); X = np.fft.rfft(x) / (1 + (f / f1) ** 6); g = 1 / (1 + (f / f0) ** 4); return np.fft.irfft(X * g, len(x)), np.fft.irfft(X * (1 - g), len(x))
def voice(x, body, loud):
    """for a phone: its speaker gives next to nothing below 400 Hz, so the weight of a step may hold only `body` times the energy of its audible part; same loudness for every variant"""
    lo, hi = split(x, 380.); lo = lo * min(1., math.sqrt(body * (hi ** 2).sum() / ((lo ** 2).sum() + 1e-12))); y = lo + hi; k = int(.03 * R); r = np.sqrt(np.convolve(hi ** 2, np.ones(k) / k, 'same').max()); return y / r * loud
def step(kind, run):
    """walking: heel at 10 ms, toe about 110 ms later; running: both almost together and harder"""
    n = int((.30 if run else .36) * R); h = .010; toe = h + (rng.uniform(.035, .05) if run else rng.uniform(.095, .125)); end = toe + (.09 if run else .13); x = np.zeros(n); G = 1.35 if run else 1.
    def two(modes, soft, second=.45): put(x, blow(modes, soft * (.75 if run else 1)), h, G); put(x, blow([(f * 1.18, d * .8, a) for f, d, a in modes], soft * 1.2), toe, second)
    if kind == 'asfalto':      # rubber on rough tar: dry tap, fine grit rubbed by the sole
        two([(118, .020, 1.), (235, .013, .8), (520, .008, .75), (1150, .005, .55), (2300, .003, .30)], .0042); x += .26 * noise(n, 900, 5200, -.5) * swell(n, h, h + .012, toe + .02, 1.6) + .20 * noise(n, 1400, 7000, -.3) * swell(n, toe - .01, toe + .02, end, 1.8); x += .55 * grains(n, h, end, 34, 2200, 8500, .0022)
    elif kind == 'vereda':     # stone slabs: brighter and shorter, hardly any grit, a hint of the walls around
        two([(150, .016, .9), (330, .012, .8), (780, .008, .85), (1650, .0055, .6), (3300, .003, .32)], .0030, .5); x += .15 * noise(n, 1200, 6000, -.4) * swell(n, h, h + .01, toe, 2) + .13 * noise(n, 1500, 7500, -.3) * swell(n, toe - .008, toe + .014, end, 2); x += .28 * grains(n, h, end, 13, 2600, 9000, .0018); x = room(x, [(.013, .14), (.021, .09)], .030, 500, 5000, .10)
    elif kind == 'cesped':     # soft ground, then blades that bend, brush the shoe and spring back
        two([(82, .028, .75), (160, .018, .45)], .012, .35); m = 1 + .55 * noise(n, 18, 70); x += .34 * noise(n, 1300, 6500, -.35) * swell(n, h, h + .045, toe + .05, 1.3) * m; x += .30 * noise(n, 2200, 8500, -.2) * swell(n, toe, toe + .05, end + .05, 1.4) * (1 + .5 * noise(n, 25, 90)); x += .50 * grains(n, h, end + .04, 60, 1800, 7000, .0045, 2.0, .45)
    elif kind == 'tierra':     # packed earth: dull and round with crumbs
        two([(88, .026, 1.), (190, .017, .7), (420, .009, .35)], .0085, .4); x += .24 * noise(n, 400, 2600, -.5) * swell(n, h, h + .03, end, 1.6); x += .5 * grains(n, h, end, 42, 700, 3600, .0045, 1.8)
    elif kind == 'grava':      # loose stones that slide and knock against each other
        two([(110, .018, .55), (260, .012, .4)], .007, .4); x += .16 * noise(n, 900, 5000, -.3) * swell(n, h, h + .03, end + .03, 1.2); x += 1.15 * grains(n, h, toe + .03, 85, 1100, 5200, .0060, 1.35, .08) + .9 * grains(n, toe, end + .05, 60, 1300, 6200, .0050, 1.4, .08)
    elif kind == 'madera':     # boards over a hollow: warm knock, now and then a creak
        two([(105, .050, 1.), (178, .042, .85), (312, .030, .6), (640, .014, .4), (1400, .006, .22)], .0048, .5); x += .10 * noise(n, 700, 4200, -.5) * swell(n, h, h + .012, end, 2.2); x = room(x, [(.007, .22), (.012, .16), (.019, .10)], .055, 200, 3200, .20)
        if rng.uniform() < .35: t = np.arange(int(.13 * R)) / R; f = rng.uniform(330, 520); put(x, np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * t / .13)) / R)) * noise(len(t), 400, 2400) * np.sin(np.pi * t / .13) ** 2, toe - .02, .035)
    elif kind == 'piso':       # polished stone indoors: clear tap, small squeak of rubber, the room answers
        two([(160, .018, .8), (410, .013, .85), (930, .009, .9), (1900, .006, .6), (3700, .0035, .3)], .0026, .5); x += .09 * noise(n, 1500, 7000, -.3) * swell(n, toe - .01, toe + .012, end, 2)
        if rng.uniform() < .30: t = np.arange(int(.05 * R)) / R; put(x, np.sin(2 * np.pi * np.cumsum(rng.uniform(1700, 2300) + 6000 * t) / R) * np.sin(np.pi * t / .05) ** 2, toe, .06)
        x = room(x, [(.009, .26), (.016, .20), (.027, .15), (.041, .09)], .085, 350, 5000, .28)
    elif kind == 'metal':      # plate: several long, unrelated tones
        two([(142, .060, .8), (371, .055, .7), (623, .050, .6), (1187, .040, .45), (1931, .030, .35), (3120, .020, .2)], .0032, .4); x += .10 * noise(n, 1500, 7000, -.2) * swell(n, h, h + .01, end, 2)
    elif kind == 'arena':      # dry sand: no blow at all, a press of thousands of grains and a slide
        two([(75, .030, .35)], .016, .2); x += .42 * noise(n, 500, 3800, -.55) * swell(n, h, h + .05, toe + .06, 1.3) + .30 * noise(n, 1200, 6500, -.35) * swell(n, toe - .02, toe + .05, end + .05, 1.3) * (1 + .3 * noise(n, 30, 120)); x += .35 * grains(n, h, end + .04, 120, 1500, 6500, .0018, 2.4)
    return x
# weight against audible part, loudness
KIND = dict(asfalto=(.9, .20), vereda=(.8, .21), cesped=(.35, .15), tierra=(1.3, .18), grava=(.35, .20), madera=(1.6, .22), piso=(.8, .21), metal=(1.2, .19), arena=(.25, .15))
if __name__ == '__main__':
    for kind, (body, loud) in KIND.items():
        for i in range(6): save(f'pie_{kind}_{i + 1}', voice(step(kind, False), body, loud))
        for i in range(5): save(f'pie_{kind}_c{i + 1}', voice(step(kind, True), body, loud * 1.35))
    for i in range(4):         # cloth: trousers brushing at every stride, very soft
        n = int(.20 * R); save(f'ropa_{i + 1}', noise(n, 700, 4200, -.5) * swell(n, 0, .07, .19, 1.6) * (1 + .5 * noise(n, 15, 60)), .30)
    for i in range(2):         # landing: weight on both feet, under the sound of the ground itself
        x = np.zeros(int(.34 * R)); put(x, blow([(64, .060, 1.), (112, .040, .8), (230, .018, .5), (480, .009, .35)], .009), .005); put(x, blow([(90, .040, .7), (300, .012, .5)], .008), .032, .6); save(f'caida_{i + 1}', voice(x + .10 * noise(len(x), 300, 2500, -.5) * swell(len(x), 0, .02, .16, 2), 2.5, .22))
