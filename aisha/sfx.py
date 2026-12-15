# Generated sound design: wind, fire crackle, low hits, soft chimes, heartbeat. No music, no whooshes.
import numpy as np, wave, sys
SR = 48000; D = 59.4; N = int(SR * D)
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
wind_lvl = .04 + .05 * (env(0, 4) + env(21.8, 25) + env(52.6, 59.4, .5, 1))
out += w * swell * wind_lvl
def crackle(s, e, lvl):
    n = int((e - s) * SR); x = np.zeros(n)
    idx = rng.integers(0, n, int((e - s) * 40)); x[idx] = rng.uniform(-1, 1, len(idx))
    x = lp(x, .35) * 6 + lp(rng.standard_normal(n), .01) * .6
    a = int(s * SR); out[a:a + n] += x * lvl * np.clip(np.minimum(np.arange(n), n - np.arange(n)) / (SR * .4), 0, 1)
crackle(8.85, 12.75, .035); crackle(52.65, 55.65, .04)
def hit(at, lvl=.5):
    n = int(SR * 1.8); tt = np.arange(n) / SR
    f = 52 * np.exp(-tt * 1.5) + 34
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.6) + lp(rng.standard_normal(n), .05) * np.exp(-tt * 9) * .5
    a = int(at * SR); out[a:a + n] += x[:N - a] * lvl
for at, l in [(12.75, .3), (18.8, .45), (32.7, .5), (37.4, .55)]: hit(at, l)
def chime(at, lvl=.12, f0=660):
    n = int(SR * 2.5); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f0 * k * tt) * np.exp(-tt * (2.2 + k)) / k for k in (1, 2.01, 3.03))
    x *= np.clip(tt / .01, 0, 1)
    a = int(at * SR); out[a:a + n] += x[:N - a] * lvl
chime(4.45, .07, 988)                       # the drop
chime(7.75, .05, 660)                       # the thread joins father and daughter
chime(9.3, .06, 523)                        # medallion
chime(25.0, .08, 523); chime(40.1, .06, 659); chime(45.3, .05, 784); chime(49.2, .06, 523)
for i, at in enumerate([55.75, 57.25, 58.0, 58.6]): chime(at, .035, 440 * (1 + i * .12))
out = np.clip(out, -1, 1)
with wave.open(sys.argv[1], 'w') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767 * .9).astype(np.int16).tobytes())
