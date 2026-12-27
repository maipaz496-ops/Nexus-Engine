"""Music of the lobby, 24 s that close on themselves: four chords, a slow pulse and plucked notes. All of it sums of waves made here.  ->  assets/sounds/lobby.wav"""
import numpy as np, os, wave
sr = 48000; beat = .75; n = int(sr * beat * 32); s = np.zeros(n); r = np.random.default_rng(5); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(x, at, g=1.): i = (np.arange(len(x)) + int(at * sr)) % n; np.add.at(s, i, x * g)
def low(x, fc): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(F / (1 + (f / fc) ** 4), len(x))
for k, (b, ch) in enumerate(((45, (57, 60, 64, 71)), (41, (57, 60, 65, 67)), (48, (55, 60, 64, 71)), (43, (55, 59, 62, 69)))):
    t0 = k * beat * 8; v = np.arange(int(sr * (beat * 8 + 2.5))) / sr; env = np.clip(v / 1.3, 0, 1) * np.clip((v[-1] - v) / 2.5, 0, 1)
    pad = sum(sum(((v * hz(m) * d + p) % 1) * 2 - 1 for d, p in ((.996, .1), (1.004, .6))) for m in ch); add(low(pad, 900) * env * (.8 + .2 * np.sin(v * 1.7)), t0, .034); add((np.sin(2 * np.pi * hz(b) * v) + .3 * np.sin(4 * np.pi * hz(b) * v)) * env, t0, .13)
    for i, j in enumerate((0, 2, 3, 1, 2, 3, 0, 2, 1, 3, 2, 0, 3, 2, 1, 2)):
        if i in (5, 11): continue
        u = np.arange(int(sr * 1.8)) / sr; f = hz(ch[j] + 12); a = np.sin(2 * np.pi * f * u + 1.6 * np.exp(-u * 9) * np.sin(4 * np.pi * f * u)) * np.exp(-u * 3.6) * np.clip(u * 300, 0, 1); [add(a, t0 + i * beat / 2 + d, .075 * g) for d, g in ((0, 1), (.5625, .42), (1.125, .18))]
    for i in range(8):
        u = np.arange(int(sr * .5)) / sr
        if i % 2 == 0: add(np.sin(2 * np.pi * np.cumsum(44 + 70 * np.exp(-u * 32)) / sr) * np.exp(-u * 9), t0 + i * beat, .34)
        else: add(low(r.normal(size=len(u)), 5200) * np.exp(-u * 17), t0 + i * beat, .055)
        q = r.normal(size=int(sr * .06)); add((q - low(q, 6500)) * np.exp(-np.arange(len(q)) / sr * 70), t0 + (i + .5) * beat, .022)
s = np.tanh(s * 1.2); s *= .72 / np.abs(s).max(); f = wave.open(os.path.dirname(os.path.abspath(__file__)) + '/../../assets/sounds/lobby.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((s * 32767).astype('<i2').tobytes()); f.close(); print(n / sr, np.sqrt((s ** 2).mean()))
