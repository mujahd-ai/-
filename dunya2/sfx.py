# Generated sound design: wind, fire crackle, low hits, soft chimes, heartbeat. No music, no whooshes.
import numpy as np, wave, sys
SR = 48000; D = 85.7; N = int(SR * D)
rng = np.random.default_rng(7)
out = np.zeros(N)
def lp(x, a):  # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def env(s, e, fi=.5, fo=.5):
    t = np.arange(N) / SR; return np.clip((t - s) / fi, 0, 1) * np.clip((e - t) / fo, 0, 1)
# wind bed: filtered noise with slow swells, louder in open desert shots
w = lp(rng.standard_normal(N), 0.02); w /= np.abs(w).max()
t = np.arange(N) / SR
swell = .55 + .45 * np.sin(t * .35) * np.sin(t * .13 + 1)
wind_lvl = .05 + .07 * (env(0, 2.8) + env(19, 26.3) + env(40.7, 51) + env(57.9, 68) + env(80.6, 85.7, .5, 1))
out += w * swell * wind_lvl
# fire crackle: sparse clicks through a soft filter
def crackle(s, e, lvl):
    n = int((e - s) * SR); x = np.zeros(n)
    idx = rng.integers(0, n, int((e - s) * 40)); x[idx] = rng.uniform(-1, 1, len(idx))
    x = lp(x, .35) * 6 + lp(rng.standard_normal(n), .01) * .6
    a = int(s * SR); out[a:a + n] += x * lvl * np.clip(np.minimum(np.arange(n), n - np.arange(n)) / (SR * .4), 0, 1)
crackle(2.7, 11.0, .05); crackle(36.9, 40.7, .14); crackle(60.7, 64.4, .08); crackle(67.6, 76.9, .03)
# low hit (sub thump) on heavy moments
def hit(at, lvl=.5):
    n = int(SR * 1.8); tt = np.arange(n) / SR
    f = 52 * np.exp(-tt * 1.5) + 34
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.6) + lp(rng.standard_normal(n), .05) * np.exp(-tt * 9) * .5
    a = int(at * SR); out[a:a + n] += x[:N - a] * lvl
for at, l in [(11.0, .35), (22.4, .4), (31.4, .55), (36.9, .5), (49.0, .6), (53.4, .45), (77.0, .35), (80.5, .55)]: hit(at, l)
# soft chime
def chime(at, lvl=.12, f0=660):
    n = int(SR * 2.5); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f0 * k * tt) * np.exp(-tt * (2.2 + k)) / k for k in (1, 2.01, 3.03))
    x *= np.clip(tt / .01, 0, 1)
    a = int(at * SR); out[a:a + n] += x[:N - a] * lvl
for i in range(6): chime(7.45 + i * .22, .05, 880 * (1 + i * .06))
chime(29.75, .1, 523); chime(51.9, .09, 659); chime(84.0, .06, 440)
# heartbeat under "البدار"
for k in range(4):
    for d, l in ((0, .5), (.22, .32)):
        at = 55.25 + k * .8 + d; n = int(SR * .35); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 14); a = int(at * SR); out[a:a + n] += x * l
out = np.clip(out, -1, 1)
with wave.open(sys.argv[1], 'w') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767 * .9).astype(np.int16).tobytes())
