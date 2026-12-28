# R&J I.1 · 28 Dec 2026 · v30 = v29 + the steel for the wall fight (Ian: "2 and 4 will work together fine … put them
#   back to back, make sure there is plenty of sword clashing sound effects"). The clip (Veo takes 2 and 4 back to back,
#   12 s) shows from "As I hate hell" (player start ≈ 319.6 s) to the citizens' clubs (329.6 s). Every blade meeting in
#   the pictures gets a strike: the real recorded clashes, parries and beats (Freesound, courter, CC0 — the fencing game's
#   rj-game-*), each cut to its impact so nothing rings (no "tinkerbell"), at a different pitch each time; binds on the
#   real bind recording; the fast whips for the big swings. A few paces off (HP 150, LP 6 kHz, stone reflections).
# v31 (28 Dec, Ian: "cut it so there is no stand in the middle"): take 2 cut at 3.1 s, straight into take 4
#   (clip art/ep01-c-benvolio-parry-1-c.mp4); take 4's strikes move up 2.9 s (TAKE4 below).
# usage: ep01-wallclash.py <v29.mp3> <dir of rj-game-*.mp3> <out.mp3>
import sys, subprocess, numpy as np, scipy.signal as sg
V29, SD, OUT = sys.argv[1:4]; SR = 44100; S = lambda t: int(round(t * SR))
rng = np.random.default_rng(1228)
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def flt(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x).astype(np.float32)
x = dec(V29)
def hit(name, keep=.22, tau=.05):
    y = dec('%s/rj-game-%s-v1.mp3' % (SD, name), 1); i = int(np.argmax(np.abs(y)))
    y = y[max(0, i - S(.004)):i + S(keep)].copy(); y *= np.exp(-np.arange(len(y)) / (tau * SR)); y[-S(.03):] *= np.linspace(1, 0, S(.03))
    return y / (np.abs(y).max() + 1e-9)
K = {'clash': [hit('clash-%d' % i) for i in range(3)], 'parry': [hit('parry-%d' % i, .16, .035) for i in range(3)],
     'beat': [hit('beat-%d' % i, .14, .03) for i in range(3)], 'bind': [hit('bind', .45, .2)],
     'swish': [hit('whip-fast-%d' % i, .3, .12) for i in range(2)]}
GAIN = {'clash': 1.0, 'parry': .8, 'beat': .6, 'bind': .55, 'swish': .35}
def place(y):
    y = flt(y, 150, 6000); out = np.zeros((len(y) + S(.5), 2), np.float32)
    out[:len(y), 0] += y * .9; out[:len(y), 1] += y * .9
    for d, g, p in [(.017, .32, -.5), (.029, .27, .6), (.047, .2, -.3), (.071, .14, .4), (.11, .08, 0)]:
        i = S(d); z = flt(y, 200, 3500) * g; out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    return out
# clip times of every meeting of the blades (take 2: 0-6 s, take 4: 6-12 s)
EV = [(.62, 'beat'), (.95, 'swish'), (1.12, 'clash'), (1.38, 'parry'), (2.0, 'bind'), (2.3, 'swish'), (2.45, 'clash'),
      (2.62, 'beat'), (2.8, 'parry'), (3.0, 'beat'),
      (6.62, 'swish'), (7.08, 'clash'), (7.33, 'parry'), (7.5, 'beat'), (7.9, 'parry'), (8.1, 'clash'), (8.25, 'swish'),
      (8.35, 'clash'), (8.55, 'bind'), (8.85, 'parry'), (9.05, 'beat')]
TAKE4 = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0          # where take 4 starts in the clip (v31: 3.1)
EV = [(t if t < 6 else t - 6 + TAKE4, k) for t, k in EV]
T0 = 319.6
# level: a strike sits well over the speech around it (short-term), quieter under Tybalt's last words
w = x[S(316):S(321.5)].mean(1); spk = float(np.sqrt(np.mean(w[np.abs(w) > .01] ** 2)))
for t, k in EV:
    y = K[k][rng.integers(len(K[k]))]; r = rng.choice([.88, .94, 1.0, 1.06, 1.12])
    y = sg.resample_poly(y, 100, int(round(100 * r))).astype(np.float32)
    g = spk * 10.0 * GAIN[k] * (.6 if T0 + t < 321.6 else 1.0) * rng.uniform(.85, 1.1)
    z = place(y) * g; i = S(T0 + t + rng.uniform(-.015, .015)); x[i:i + len(z)] += z
pk = float(np.abs(x).max()); print('peak', round(pk, 3))
if pk > .97: x = np.tanh(x / .97) * .97
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
