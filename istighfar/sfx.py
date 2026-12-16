# Sound design for "The Knot": a warm low drone, soft swells, chimes, a release hit, clock ticks, bead clicks. No music, no whooshes.
import numpy as np, wave, sys
SR = 48000; D = 56.1; N = int(SR * D); t = np.arange(N) / SR
rng = np.random.default_rng(5); out = np.zeros(N)
def lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def put(at, x): a = int(at * SR); n = min(len(x), N - a); out[a:a + n] += x[:n]
env = np.clip(t / 2, 0, 1) * np.clip((D - t) / 1.5, 0, 1)
drone = (np.sin(2 * np.pi * 55 * t) * .5 + np.sin(2 * np.pi * 82.4 * t) * .3 + np.sin(2 * np.pi * 110.3 * t) * .12) * (.6 + .4 * np.sin(t * .4))
out += drone * env * .05
air = lp(rng.standard_normal(N), .015); air /= np.abs(air).max(); out += air * env * .035
def hit(at, lvl):
    n = int(SR * 2); tt = np.arange(n) / SR; f = 60 * np.exp(-tt * 1.4) + 36
    put(at, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.4) + lp(rng.standard_normal(n), .05) * np.exp(-tt * 8) * .4) * lvl)
def chime(at, lvl, f0, dec=2.0):
    n = int(SR * 3.5); tt = np.arange(n) / SR
    put(at, sum(np.sin(2 * np.pi * f0 * k * tt) * np.exp(-tt * (dec + k)) / k for k in (1, 2.0, 3.01, 4.2)) * np.clip(tt / .005, 0, 1) * lvl)
def shimmer(at, lvl, dur=1.6):
    n = int(SR * dur); tt = np.arange(n) / SR
    put(at, sum(np.sin(2 * np.pi * f * tt + rng.random() * 6) for f in (1318, 1568, 1976, 2637)) * np.sin(np.pi * tt / dur) ** 2 * lvl * .25)
def tick(at, lvl):
    n = int(SR * .05); tt = np.arange(n) / SR; put(at, (np.sin(2 * np.pi * 3200 * tt) + lp(rng.standard_normal(n), .5)) * np.exp(-tt * 160) * lvl)
def click(at, lvl):
    n = int(SR * .4); tt = np.arange(n) / SR
    put(at, (np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt * 60) + np.sin(2 * np.pi * 1150 * tt) * np.exp(-tt * 25) * .5 + lp(rng.standard_normal(n), .6) * np.exp(-tt * 200)) * lvl)
chime(.15, .05, 880); chime(1.96, .04, 1175); shimmer(2.2, .06); chime(4.6, .05, 659)
hit(8.42, .45); shimmer(8.45, .09, 2.0); chime(8.45, .06, 1319)
for i in range(7): chime(11.9 + i * .38 + .5, .025, [659, 740, 784, 880, 988, 1109, 1175][i])
chime(15.2, .04, 523); shimmer(20.35, .08, 2.2); hit(20.4, .25); chime(22.3, .04, 784)
for i in range(8): chime(23.1 + i * .23, .015, 1760 + rng.random() * 800, 4)
for k in np.arange(25.2, 30.9, .5): tick(k, .05)
chime(28.85, .06, 659); hit(31.1, .2); shimmer(31.05, .07)
chime(37.5, .04, 784)
for i in range(24): tick(38.75 + i * .045, .04)
chime(40.75, .05, 988); chime(42.6, .035, 523); shimmer(50.0, .06, 2)
for c in (52.0, 53.65, 54.6, 55.45): click(c, .12); chime(c, .02, 1568, 3)
out = np.clip(out, -1, 1)
with wave.open(sys.argv[1], 'w') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767 * .9).astype(np.int16).tobytes())
