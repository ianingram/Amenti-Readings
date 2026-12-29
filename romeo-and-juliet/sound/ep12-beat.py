# R&J III.1 · 29 Dec 2026 · on top of ep12-steel.py (Ian: "a sharp slice should be heard as Tybalt lands his quick slice" ·
#   "a beat or two between I am hurt and A plague o' both your houses — the sound of a sword dropping to the ground during
#   the beat"): Tybalt's thrust under Romeo's arm right after "good Mercutio!" — a fast whip and the real thrust
#   (rj-game-whip-fast, rj-game-thrust, courter CC0), bright and close enough to cut; then 1.8 s opened after "I am hurt."
#   (filled with the scene's own room from the hush just before it, crossfaded), and in it Mercutio's sword falling on the
#   stones (BigSoundBank CC0 1774, a steel bar falling), a few paces off.
# usage: ep12-beat.py <steel.mp3> <dir with rj-game-*.mp3 and b1774.mp3> <out.mp3>   → prints the shift for the marks
import sys, subprocess, numpy as np, scipy.signal as sg
SRC, SD, OUT = sys.argv[1:4]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def flt(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x).astype(np.float32)
def place(y, refl=1.0):
    out = np.zeros((len(y) + S(.6), 2), np.float32); out[:len(y)] += y[:, None] * .9
    for d, g, p in [(.017, .3, -.5), (.029, .25, .6), (.047, .18, -.3), (.071, .12, .4), (.11, .07, 0)]:
        i = S(d); z = flt(y, 200, 3500) * g * refl; out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    return out
x = dec(SRC)
w = x[S(356):S(360.6)].mean(1); spk = float(np.sqrt(np.mean(w[np.abs(w) > .01] ** 2)))
# the slice
wh = dec(SD + '/rj-game-whip-fast-1-v1.mp3', 1); i = int(np.argmax(np.abs(wh))); wh = wh[max(0, i - S(.12)):i + S(.2)]
th = dec(SD + '/rj-game-thrust-v1.mp3', 1)[:S(.5)]
sl = np.zeros(S(.8), np.float32); sl[:len(wh)] += wh / np.abs(wh).max() * .7; j = S(.11); sl[j:j + len(th)] += th / np.abs(th).max()
sl = flt(sl, 300, 12000); sl[-S(.05):] *= np.linspace(1, 0, S(.05))
z = place(sl, .6) * spk * 9.0; k = S(360.62 - .11); x[k:k + len(z)] += z
# the beat after "I am hurt." (ends 367.16; "A plague" starts 367.88): cut at the quietest point between, open 1.8 s
a, b = S(367.2), S(367.85); w_ = S(.05); e = np.convolve(np.abs(x[a - w_:b + w_]).mean(1), np.ones(S(.03)) / S(.03), 'same')[w_:-w_]; cut = a + int(np.argmin(e))   # v6: no edge bias
GAP = 1.8; fill = x[S(363.0):S(363.0 + GAP + .24)].copy(); f = S(.12)
fill[:f] *= np.linspace(0, 1, f)[:, None]; fill[-f:] *= np.linspace(1, 0, f)[:, None]
pre = x[:cut + f].copy(); pre[-f:] *= np.linspace(1, 0, f)[:, None]
post = x[cut - f:].copy(); post[:f] *= np.linspace(0, 1, f)[:, None]
G = len(fill) - 2 * f                                     # samples added
y = np.zeros((len(x) + G, 2), np.float32)
y[:len(pre)] += pre
y[cut - f:cut - f + len(fill)] += fill; y[cut - f + G:cut - f + G + len(post)] += post
# the sword on the stones, early in the beat
dr = dec(SD + '/b1774.mp3', 1)[S(.06):S(1.3)]; dr = flt(dr, 120, 7500); dr[-S(.2):] *= np.linspace(1, 0, S(.2))
z = place(dr / np.abs(dr).max(), 1.0) * spk * 6.0; k = cut + S(.25); y[k:k + len(z)] += z
ceil = 10 ** (-.8 / 20); g = np.minimum(1, ceil / np.maximum(np.abs(y).max(1), 1e-9)); y *= g[:, None]
print('cut at', round(cut / SR, 3), 'added', round(G / SR, 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', OUT],
               input=y.astype(np.float32).tobytes(), check=True)
