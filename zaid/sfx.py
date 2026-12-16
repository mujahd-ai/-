# Generated sound design per part: wind bed, low hits, chimes, fire crackle, knocks, water drops, gallop, heartbeat.
# No music, no whooshes. usage: python3 sfx.py <part> <out.wav>   (event times are global source times)
import numpy as np, wave, sys
PARTS = {
 1: dict(off=0, end=64.2,
   hits=[(8.1, .5), (17.45, .35), (62.4, .25)],
   chimes=[(1.3, .06, 988), (3.15, .07, 659), (20.2, .05, 523), (24.5, .05, 587), (27.0, .06, 784), (32.4, .04, 659), (46.4, .05, 523), (55.4, .04, 784), (63.0, .06, 988)],
   crackle=[(47.4, 55.0, .04)], gallop=[(8.05, 11.2, .35)], knocks=[], drops=[], heart=[]),
 2: dict(off=64.2, end=184.9,
   hits=[(72.6, .3), (123.4, .4), (141.9, .35), (157.8, .45), (163.5, .3)],
   chimes=[(68.6, .05, 659), (80.0, .05, 784), (89.0, .05, 523), (103.8, .06, 784), (107.0, .06, 988), (129.0, .06, 659), (148.4, .05, 523), (152.6, .06, 784), (180.8, .05, 523), (183.8, .06, 784)],
   crackle=[(89.8, 94.0, .035), (115.0, 120.3, .03)], gallop=[], knocks=[104.9, 105.35, 105.8], drops=[], heart=[(181.0, 184.9)]),
 3: dict(off=184.9, end=305.6,
   hits=[(185.7, .35), (188.2, .45), (202.6, .35), (228.8, .4), (232.8, .5), (263.3, .5)],
   chimes=[(198.2, .05, 659), (212.9, .06, 988), (226.0, .05, 659), (229.0, .06, 784), (233.0, .06, 1175), (247.3, .05, 523), (257.3, .03, 523), (258.0, .03, 587), (258.8, .03, 659), (259.7, .03, 698), (260.6, .03, 784), (286.8, .05, 659), (287.8, .05, 784), (301.4, .07, 988)],
   crackle=[], gallop=[(263.2, 264.7, .25)], knocks=[], drops=[277.6, 279.2, 280.6, 281.8, 282.7, 283.5, 284.5], heart=[(189.0, 191.8)]),
}
def merge(keys, off, end):
    M = dict(off=off, end=end)
    for f in ('hits', 'chimes', 'crackle', 'gallop', 'knocks', 'drops', 'heart'):
        M[f] = [e for k in keys for e in PARTS[k][f] if off - .05 <= (e if isinstance(e, (int, float)) else e[0]) < end]
    return M
PARTS['A'] = merge((1, 2), 0, 144.45); PARTS['B'] = merge((2, 3), 144.45, 305.6)
a = sys.argv[1]; C = PARTS[int(a) if a.isdigit() else a]; OFF = C['off']
SR = 48000; D = C['end'] - OFF; N = int(SR * D)
rng = np.random.default_rng(11)
out = np.zeros(N); t = np.arange(N) / SR
def lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def put(at, x):
    a = int((at - OFF) * SR)
    if a < 0 or a >= N: return
    n = min(len(x), N - a); out[a:a + n] += x[:n]
w = lp(rng.standard_normal(N), 0.02); w /= np.abs(w).max()
out += w * (.55 + .45 * np.sin(t * .35) * np.sin(t * .13 + 1)) * .07
def hit(at, lvl):
    n = int(SR * 1.8); tt = np.arange(n) / SR; f = 52 * np.exp(-tt * 1.5) + 34
    put(at, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.6) + lp(rng.standard_normal(n), .05) * np.exp(-tt * 9) * .5) * lvl)
def chime(at, lvl, f0):
    n = int(SR * 2.5); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f0 * k * tt) * np.exp(-tt * (2.2 + k)) / k for k in (1, 2.01, 3.03)) * np.clip(tt / .01, 0, 1)
    put(at, x * lvl)
def crackle(s, e, lvl):
    n = int((e - s) * SR); x = np.zeros(n); idx = rng.integers(0, n, int((e - s) * 40)); x[idx] = rng.uniform(-1, 1, len(idx))
    x = lp(x, .35) * 6 + lp(rng.standard_normal(n), .01) * .6
    put(s, x * lvl * np.clip(np.minimum(np.arange(n), n - np.arange(n)) / (SR * .4), 0, 1))
def thump(at, lvl, f=60, dec=18):
    n = int(SR * .35); tt = np.arange(n) / SR
    put(at, (np.sin(2 * np.pi * f * tt) * np.exp(-tt * dec) + lp(rng.standard_normal(n), .08) * np.exp(-tt * 40) * .6) * lvl)
for h in C['hits']: hit(*h)
for c in C['chimes']: chime(*c)
for c in C['crackle']: crackle(*c)
for s, e, lvl in C['gallop']:
    k = s
    while k < e: [thump(k + d, lvl * (.6 + .4 * rng.random()), 70, 25) for d in (0, .09, .2, .28)]; k += .42
for k in C['knocks']:
    n = int(SR * .25); tt = np.arange(n) / SR
    put(k, (lp(rng.standard_normal(n), .25) * np.exp(-tt * 45) * 2 + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 30)) * .35)
for d in C['drops']:
    n = int(SR * .6); tt = np.arange(n) / SR; f = 900 + 900 * np.exp(-tt * 30)
    put(d, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * .08)
for s, e in C['heart']:
    k = s
    while k < e: thump(k, .45, 48, 14); thump(k + .28, .3, 44, 14); k += .9
out = np.clip(out, -1, 1)
with wave.open(sys.argv[2], 'w') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767 * .9).astype(np.int16).tobytes())
