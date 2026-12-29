# R&J III.1 · 29 Dec 2026 · v5 = v4 + (Ian): "the dramatic music should start to build as Tybalt re-enters" · "a bit more
#   reverb in their voices before the duel, each has lines — slight reverb and volume" · "the thunder should start to roll as
#   Mercutio's death is announced" · "as Romeo is standing in the rain, lightning like we did in Dracula and rolling thunder —
#   not the big one but a medium one".
#   · thunder rolls in on "brave Mercutio's dead!" (BigSoundBank CC0 3114, far and low);
#   · Romeo alone in the rain (cue 54): two lightning flashes in the picture (art/ep12-r-alone-0-l.mp4) and a medium
#     thunder after each, the light first (the Dracula thunderbolt, PD, stephan, low-passed, with 3115's roll);
#   · from Tybalt's return (cue 56) the strings build (the library's 'terror', CC0) under the speeches, ducked under the
#     words, a timpani roll (VSCO 2 CE) climbing into the fight;
#   · cues 57–59 (Romeo, Tybalt, Romeo): a touch of stone-square reverb on the voices and +2 dB in the speech band.
# usage: ep12-storm.py <v4.mp3> <dir with b3114 b3115 crack.mp3> <terror.mp3> <out.mp3>
import sys, subprocess, numpy as np, scipy.signal as sg
sys.path.insert(0, '/tmp/band'); import band as B
SRC, TD, TER, OUT = sys.argv[1:5]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def bp(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
x = dec(SRC); N = len(x)
def add(y, t, pk):
    y = y * (10 ** (pk / 20) / (np.abs(y).max() + 1e-9)); i = S(t); n = min(len(y), N - i); x[i:i + n] += y[:n]
def wide(m, d=380):
    st = np.zeros((len(m) + d, 2), np.float32); st[:len(m), 0] = m; st[d:d + len(m), 1] = m * .95; return st
def thunder(f, a, b, cut, fo=1.0):
    m = dec('%s/%s' % (TD, f), 1)[S(a):S(b)]; m = lp(sg.sosfilt(sg.butter(2, 40, 'high', fs=SR, output='sos'), m).astype(np.float32), cut)
    m[-S(fo):] *= np.linspace(1, 0, S(fo)); m = m / np.abs(m).max()
    m = (np.tanh(m * 3.0) / np.tanh(3.0)).astype(np.float32)          # v6: driven, so the thunder has body, not just a peak
    return wide(m)
# 1. the roll on "brave Mercutio's dead!" (488.32)
add(thunder('b3114.mp3', 0.0, 11.0, 3800, 2.0), 488.6, -6.0)          # v6: louder (Ian: 'the thunder is still very soft')
# 2. Romeo in the rain: lightning at 497.2 and 501.0 (the clip), each answered by a medium thunder
add(thunder('crack.mp3', 0.45, 6.4, 5500), 497.2 + .85, -3.0); add(thunder('b3115.mp3', 2.0, 13.0, 3200, 2.5), 497.2 + 1.3, -8.0)
add(thunder('crack.mp3', 0.45, 6.4, 5000), 501.0 + .7, -4.0)
# 3. the strings build from Tybalt's return (509.04) into the fight (548.55)
T0, T1 = 509.04, 548.55
ter = dec(TER); need = S(T1 - T0 + 2)
while len(ter) < need: ter = np.concatenate([ter, ter])
ter = ter[:need]
env = np.linspace(0, 1, len(ter)) ** 1.6; lvl = 10 ** ((-44 + 22 * env) / 20)           # -44 dB → -22 dB
sp = bp(x[S(T0):S(T0) + len(ter)].mean(1), 300, 3400); k = S(.05)
e = np.sqrt(np.convolve(sp ** 2, np.ones(k) / k, 'same')); th = np.percentile(e, 60)
duck = 1 - .55 * np.clip(e / (th + 1e-9), 0, 1); duck = np.convolve(duck, np.ones(S(.25)) / S(.25), 'same')
ter = ter / (np.sqrt(np.mean(ter ** 2)) + 1e-9) * lvl[:, None] * duck[:, None]
f = S(2.0); ter[-f:] *= np.linspace(1, .3, f)[:, None]
i = S(T0); x[i:i + len(ter)] += ter[:N - i]
roll = np.zeros(S(5.5), np.float32)
for j in range(40): B.put(roll, B.perc('Timpani/Timpani1_Hit_v3_rr%d_Sum.wav' % (1 + j % 2), 0, .9), j / 40 * 4.0 * (1 - .15 * j / 40), .06 + .5 * (j / 40) ** 2)
add(wide(roll), T1 - 4.1, -14.0)
# 4. a little reverb and level on Romeo's, Tybalt's and Romeo's lines (cues 57–59: 511.64 → 548.55)
a, b = S(511.6), S(548.4); seg = x[a:b].copy(); v = bp(seg, 250, 5000)
rng = np.random.default_rng(57); rt = 1.4; n = S(rt); tt = np.arange(n) / SR
for c in (0, 1):
    ir = lp(rng.standard_normal(n).astype(np.float32) * np.exp(-6.91 * tt / rt).astype(np.float32), 3800); ir /= np.sqrt(np.sum(ir ** 2))
    w = sg.fftconvolve(v[:, c], ir)[:len(seg)] * .22; x[a:b, c] += w
ramp = np.ones(b - a, np.float32); r = S(.6); ramp[:r] = np.linspace(0, 1, r); ramp[-r:] = np.linspace(1, 0, r)
x[a:b] += v * (10 ** (2 / 20) - 1) * ramp[:, None]
ceil = 10 ** (-.8 / 20); g = np.minimum(1, ceil / np.maximum(np.abs(x).max(1), 1e-9))
k_ = S(.005); g = np.minimum(g, -sg.convolve(-np.pad(g, (k_, k_), mode='edge'), np.ones(2 * k_ + 1) / (2 * k_ + 1), mode='valid')[:len(g)])
x *= g[:, None]; print('peak', round(float(np.abs(x).max()), 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
