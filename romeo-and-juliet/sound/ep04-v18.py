# R&J I.4 · 28 Dec 2026 · v18 = v17 with Mercutio's "True, I talk of dreams" in the original take too (Ian: "needs the old
#   voice"): v13's speech from "True" to "the dew-dropping south", after v14's clean "Peace, peace, Mercutio" (v13's
#   Romeo there carries the looped room scraps that caused the skipping).
# v17 = v16 with the original exchange before Queen Mab. Ian: his voice changes right before
#   "O, then, I see Queen Mab" → option 1: the original recording (v13) from "I dreamt a dream tonight" through Queen Mab
#   to "women of good carriage", Romeo and Mercutio both as they were there, in one piece.
# v16's notes:
# Ian: "first lets play the entire song as one unit" → option 1: the whole dream song in one piece at the end of the
#   scene, after "Strike, drum.": the band setting up and "Ready, lads?", the refrain, verse 1, then verse 2, the guitar
#   solo, the drummer's break and the tag (cut-in C, as it was). The street before plays through with no music.
#   The refrain (A) and verse 1 (B) are re-rendered from the song's own parts (ep04-dreamsong.py's build(), the same
#   takes, gains fitted to v14 by least squares); A rings 0.45 s past its bar 15 into B; B plays its full 12 bars
#   (its two-bar fiddle outro) into C. The feast heard through the walls after the old cut-ins is removed.
# Ian: "Mercutio's Mab tale, the first recording we had was much better" → the original Queen Mab take (v13, from
#   "O, then, I see Queen Mab" to "women of good carriage") in place of v14's fresh take.
# usage: ep04-v16.py <v14.mp3> <v13.mp3> <dir with A.npz B.npz A_fit.npy B_fit.npy> <feast.mp3> <out.mp3> <marks.json>
import sys, json, subprocess, numpy as np, scipy.signal as sg
V14, V13, AB, FEAST, OUT, OUTM = sys.argv[1:7]; SR = 44100; BAR = 4 * 60 / 108.0
def dec(p, a=0, b=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(b - a)] if b else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
S = lambda t: int(round(t * SR))
v14, v13 = dec(V14), dec(V13)
# ---- the feast heard through the walls after the two old cut-ins: fitted and removed
feast = dec(FEAST); tail = lp(lp(feast[S(2):S(8)], 700), 700)
n5 = S(.05); rr = np.linspace(0, 1, n5); tail[:n5] *= rr[:, None]; tail[-n5:] *= rr[::-1][:, None]
tail *= (np.linspace(1, 0, len(tail)) ** 1.5)[:, None]
v14c = v14.copy()
for t0 in (133.48, 233.47):
    win = v14[S(t0 - .17):S(t0 + 6.1)]; best = None
    for d in range(-SR // 10, SR // 10, 20):
        i = S(.17) + d; t_ = np.zeros_like(win); n = min(len(tail), len(win) - i); t_[i:i + n] = tail[:n]
        g = float((t_ * win).sum() / ((t_ * t_).sum() + 1e-9)); e = ((win - g * t_) ** 2).sum()
        if best is None or e < best[0]: best = (e, d, g)
    _, d, g = best; print('feast tail at', t0, 'shift ms', round(d / SR * 1000, 1), 'gain', round(g, 4))
    i = S(t0) + d; v14c[i:i + len(tail)] -= g * tail[:len(v14c) - i]
# ---- the song in one piece
A, Bz = np.load(AB + '/A.npz'), np.load(AB + '/B.npz')
fa, fb = np.load(AB + '/A_fit.npy'), np.load(AB + '/B_fit.npy')
def mixp(z, f, a, b): return sum(f[1 + k] * z[n][S(a):S(b)] for k, n in enumerate(('band', 'vs', 'room')))
a_part = mixp(A, fa, 0, 15 * BAR + 1.0)
fi = S(.35); a_part[:fi] *= np.linspace(0, 1, fi)[:, None]
k = S(15 * BAR); r = S(.45); a_part[k:k + r] *= np.linspace(1, 0, r)[:, None]; a_part[k + r:] = 0
b_part = mixp(Bz, fb, 0, 12 * BAR + .3)
fo = S(.6); b_part[-fo:] *= np.linspace(1, 0, fo)[:, None]
c_part = v14[S(466.81):].copy()                              # cut-in C to the end, as it was
c_at = S(15 * BAR) + S(12 * BAR) - S(.3)
song = np.zeros((c_at + len(c_part), 2), np.float32)
song[:len(a_part)] += a_part; song[S(15 * BAR):S(15 * BAR) + len(b_part)] += b_part; song[c_at:] += c_part
# ---- the scene
def join(parts, x=.12):
    out = parts[0]; n = S(x); w = np.sqrt(np.linspace(0, 1, n))[:, None]
    for p in parts[1:]: out = np.concatenate([out[:-n], out[-n:] * w[::-1] + p[:n] * w, p[n:]])
    return out
cuts = [(0, 101.75), (133.93, 214.07), None, None, (400.10, 466.81)]
parts = []
for c in cuts:
    parts.append(v14c[S(c[0]):S(c[1])].copy() if c else None)
parts[2] = v13[S(232.95):S(379.10)].copy(); del parts[3]
parts[3:4] = [v14[S(400.10):S(404.55)].copy(), v13[S(384.20):S(404.95)].copy(), v14[S(431.05):S(466.81)].copy()]   # the original, "I dreamt a dream" to "good carriage"
parts.append(song)
L = [len(p) for p in parts]; n = S(.12)
pos = np.cumsum([0] + [l - n for l in L[:-1]]) / SR; pos = np.r_[pos[:3], pos[2], pos[3:]]   # 0 head,1 street,2 orig,3 (=2),4 Peace,5 True,6 v14 on,7 song
mix = join(parts)
pk = float(np.abs(mix).max()); print('peak', round(pk, 3), 'length', round(len(mix) / SR, 2), 'song at', round(pos[7], 2))
if pk > .97: mix = np.tanh(mix / .97) * .97
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=mix.astype(np.float32).tobytes(), check=True)
# ---- marks (v14's, moved)
old = {14: 134.28, 15: 145.2, 16: 152.0, 17: 170.17, 18: 187.75, 19: 189.69, 20: 206.61, 21: 211.75,
       28: 400.35, 30: 431.27, 31: 437.98, 32: 464.76}
def newt(nm, t):
    if nm <= 21: return pos[1] + t - 133.93
    if nm == 28: return pos[4] + t - 400.10
    return pos[6] + t - 431.05
marks = [[1, .5], [2, .5], [3, 3.0], [4, 9.19], [5, 33.44], [6, 40.85], [7, 44.96], [8, 56.11], [9, 62.37], [10, 76.56],
         [11, 82.92], [12, 91.31]]
marks += [[nm, round(float(newt(nm, t)), 2)] for nm, t in old.items()]
marks.append([13, round(float(newt(14, 134.28)) - .3, 2)])
for nm, t in ((22, 233.1), (23, 236.1), (24, 237.0), (25, 240.6), (26, 242.2), (27, 246.3)):   # word times in v13
    marks.append([nm, round(float(pos[2] + t - 232.95), 2)])
marks.append([33, round(float(pos[7] + .05), 2)])
marks.append([29, round(float(pos[5] + 384.48 - 384.20 - .1), 2)])
marks.sort()
json.dump(marks, open(OUTM, 'w')); print(marks[11:])
