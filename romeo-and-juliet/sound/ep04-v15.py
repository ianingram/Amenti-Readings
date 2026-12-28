# R&J I.4 · 28 Dec 2026 · v15, built on v14.
# Ian: "the song … why is it split in two?" → option 1: verse 1 runs straight on from the refrain (cut-in A), so
#   "Why, may one ask?" goes straight to "I dreamt a dream tonight." The join is re-rendered from the song's own parts
#   (ep04-dreamsong.py's build(), the same takes, gains fitted to v14 by least squares) from bar 13 of A through the end
#   of verse 1; verse 1's old place is cut out of the street, and the feast heard through the walls after it is removed.
# Ian: "Mercutio's Mab tale, the first recording we had was much better … a different person here" → the original
#   Queen Mab take (as in v13, unchanged since the first recording) put back from "O, then, I see Queen Mab" to
#   "women of good carriage", in place of v14's fresh take.
# A rings on 0.45 s past bar 15 (B's first note comes in ~0.28 s after its bar line, so a shorter fade left a hole).
# usage: ep04-v15.py <v14.mp3> <v13.mp3> <dir with A.npz B.npz A_fit.npy B_fit.npy> <feast.mp3> <out.mp3> <marks.json>
import sys, json, subprocess, numpy as np, scipy.signal as sg
V14, V13, AB, FEAST, OUT, OUTM = sys.argv[1:7]; SR = 44100; BAR = 4 * 60 / 108.0
def dec(p, a=0, b=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(b - a)] if b else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
S = lambda t: int(round(t * SR))
v14, v13 = dec(V14), dec(V13)
# ---- the song joined: A (bar 13 on) straight into B, re-rendered with v14's balance
A, Bz = np.load(AB + '/A.npz'), np.load(AB + '/B.npz')
fa, fb = np.load(AB + '/A_fit.npy'), np.load(AB + '/B_fit.npy')
def mixp(z, f, a, b):
    return sum(f[1 + k] * z[n][S(a):S(b)] for k, n in enumerate(('band', 'vs', 'room')))
offA = fa[0]; j0 = offA + 13 * BAR                       # where we leave v14 (inside A, bar 13)
a_part = mixp(A, fa, 13 * BAR, 15 * BAR + 1.0)           # A bars 13-15 and a second of what rings on
k = S(2 * BAR); r = S(.45); a_part[k:k + r] *= np.linspace(1, 0, r)[:, None]; a_part[k + r:] = 0
b_part = mixp(Bz, fb, 0, 10 * BAR)
X = np.zeros((S(2 * BAR) + len(b_part), 2), np.float32)
X[:len(a_part)] += a_part[:len(X)]; X[S(2 * BAR):S(2 * BAR) + len(b_part)] += b_part
fo = S(.25); X[-fo:] *= np.linspace(1, 0, fo)[:, None]
cf = S(.3); w = np.linspace(0, 1, cf)[:, None]
head = v14[:S(j0) + cf].copy(); head[-cf:] = head[-cf:] * (1 - w) + X[:cf] * w
song = np.concatenate([head, X[cf:]])
# ---- the street from "A visor for a visor" to the end of "Why, may one ask?"
endA = 133.60; r21 = 214.07; s22 = 233.97
st1 = v14[S(endA):S(r21)].copy(); f5 = S(.05); st1[:f5] *= np.linspace(0, 1, f5)[:, None]
# ---- "I dreamt a dream" on, without the feast tail that followed verse 1
feast = dec(FEAST); tail = lp(lp(feast[S(2):S(8)], 700), 700)
n5 = S(.05); rr = np.linspace(0, 1, n5); tail[:n5] *= rr[:, None]; tail[-n5:] *= rr[::-1][:, None]
tail *= (np.linspace(1, 0, len(tail)) ** 1.5)[:, None]
win = v14[S(233.3):S(239.6)]; best = None
for d in range(-SR // 10, SR // 10, 20):
    i = S(233.47 - 233.3) + d; t_ = np.zeros_like(win); n = min(len(tail), len(win) - i); t_[i:i + n] = tail[:n]
    g = float((t_ * win).sum() / ((t_ * t_).sum() + 1e-9)); e = ((win - g * t_) ** 2).sum()
    if best is None or e < best[0]: best = (e, d, g)
_, d, g = best; print('feast tail', 'shift ms', round(d / SR * 1000, 1), 'gain', round(g, 4))
v14c = v14.copy(); i = S(233.47) + d; v14c[i:i + len(tail)] -= g * tail[:len(v14c) - i]
st2 = v14c[S(s22):S(246.75)].copy()
# ---- the original Queen Mab
m0, m1 = 246.25, 379.10
mab = v13[S(m0):S(m1)].copy()
st3 = v14[S(400.10):].copy()
def join(parts, x=.12):
    out = parts[0]; n = S(x); w = np.sqrt(np.linspace(0, 1, n))[:, None]
    for p in parts[1:]:
        out = np.concatenate([out[:-n], out[-n:] * w[::-1] + p[:n] * w, p[n:]])
    return out
L = [len(song), len(st1), len(st2), len(mab), len(st3)]
n = S(.12)
mix = join([song, st1, st2, mab, st3])
pos = np.cumsum([0] + [l - n for l in L[:-1]]) / SR     # where each part starts in the new file
pk = float(np.abs(mix).max()); print('peak', round(pk, 3), 'length', round(len(mix) / SR, 2))
if pk > .97: mix = np.tanh(mix / .97) * .97
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=mix.astype(np.float32).tobytes(), check=True)
# ---- marks
old = {13: 102.1, 14: 134.28, 15: 145.2, 16: 152.0, 17: 170.17, 18: 187.75, 19: 189.69, 20: 206.61, 21: 211.75,
       22: 234.27, 23: 236.91, 24: 238.33, 25: 240.33, 26: 242.65, 28: 400.35, 29: 404.77, 30: 431.27, 31: 437.98,
       32: 464.76, 33: 466.86}
def newt(nm, t):
    if nm <= 13: return t
    if nm <= 21: return pos[1] + t - endA
    if nm <= 26: return pos[2] + t - s22
    return pos[4] + t - 400.10
marks = [[1, .5], [2, .5], [3, 3.0], [4, 9.19], [5, 33.44], [6, 40.85], [7, 44.96], [8, 56.11], [9, 62.37], [10, 76.56],
         [11, 82.92], [12, 91.31]]
marks += [[nm, round(newt(nm, t), 2)] for nm, t in old.items()]
marks.append([27, round(pos[3] + 246.56 - m0 - .3, 2)])
marks.sort()
json.dump(marks, open(OUTM, 'w')); print(marks[12:])
