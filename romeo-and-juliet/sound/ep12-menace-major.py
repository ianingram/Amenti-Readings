# R&J III.1 · 2 Jan 2027 · v15 over v14 — the score between Tybalt's entrance and the first duel (Ian: "when Tybalt enters
#   the mood should stay menacing until Romeo enters; then the key is major until the fight between Mercutio and Tybalt").
#   Only music already in the production, mixed in; nothing new written:
#   · menace: the Dracula "dread" score (score-dread, the production's own dread key, as III.2 / IV.1 / V.1) from under the
#     guitar's last ring after "Follow me close" (149.8 s) to "Enter Romeo" (218.5 s);
#   · major: the lovers' theme (score-lovers, F major, I.3 / II.2 / III.3) from Romeo's entrance, under his "the love I bear
#     thee" / "love thee better" answers, thinning out over Mercutio's "O calm, dishonourable, vile submission" and gone by
#     his draw (~287 s), where the duel's own sound takes over as before;
#   · the score is kept back, as underscore in the square: a little of the street's air on it, softened above ~6 kHz,
#     the dread ~13 dB and the theme ~16 dB under the voices' average, 4 dB lower still while anyone speaks (word times from a transcription of v14).
#   Nothing outside 148–292 s changes.  usage: ep12-menace-major.py v14.wav score-dread.mp3 score-lovers.mp3 words.json out.wav
import sys, json, subprocess, numpy as np, scipy.signal as sg
V, DREAD, LOVERS, WORDS, OUT = sys.argv[1:6]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def loop(x, n, xf=2.0):                                                          # seamless repeats with a crossfade
    k = S(xf); out = x.copy()
    while len(out) < n:
        r = np.linspace(0, 1, k)[:, None]; out[-k:] = out[-k:] * (1 - r) + x[:k] * r; out = np.concatenate([out, x[k:]])
    return out[:n]
def air(x, wet=.22, seed=31):
    n = S(1.2); rng = np.random.default_rng(seed); y = x.copy()
    for c in (0, 1):
        ir = (rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
        y[:, c] = x[:, c] * (1 - wet) + sg.oaconvolve(x[:, c], ir)[:len(x)] * wet
    return y
x = dec(V); A, B = 148.0, 292.0; L = S(B - A); tt = np.arange(L) / SR + A
vref = float(np.sqrt(np.mean(x[S(38):S(125)] ** 2)))
W = json.load(open(WORDS)); talk = np.zeros(L, np.float32)
for s0, s1 in W:
    i0, i1 = S(max(A, s0 - .08) - A), S(min(B, s1 + .12) - A); talk[max(0, i0):max(0, i1)] = 1
k = S(.25); talk = np.convolve(talk, np.ones(k) / k, 'same').astype(np.float32)
def prep(p, n):
    m = dec(p); m = m / (float(np.sqrt(np.mean(m ** 2))) + 1e-9); return air(lp(loop(m, n), 6000))
TR = 218.5                                                                       # "Enter Romeo" is read
dread = prep(DREAD, S(TR + 4 - A)); dread = np.pad(dread, ((0, L - len(dread)), (0, 0)))
ld = np.interp(tt, [148.0, 149.8, 154.0, TR - .5, TR + 3.0], [0, 0, 1, 1, 0]).astype(np.float32)
lov = prep(LOVERS, S(B - TR + 2)); lov = np.pad(lov, ((S(TR - 1.0 - A), 0), (0, 0)))[:L]
ll = np.interp(tt, [TR - 1.0, TR + 3.0, 282.1, 284.2, 287.5], [0, 1, 1, .45, 0]).astype(np.float32)
g = vref * (10 ** (-4 * talk / 20))
add = (dread * (ld * 10 ** (-13 / 20))[:, None] + lov * (ll * 10 ** (-16 / 20))[:, None]) * g[:, None]
out = x.copy(); win = out[S(A):S(A) + L]; win += add
pk = np.abs(win).max()
if pk > .985:
    over = np.abs(win) > .985; win[over] = np.sign(win[over]) * (.985 + (np.abs(win[over]) - .985) * .2)
for t0_, t1_ in ((160, 170), (219, 222), (245, 252), (283, 287)):
    r = float(np.sqrt(np.mean(add[S(t0_ - A):S(t1_ - A)] ** 2))); print('score %.0f-%.0f s  %.1f dB vs voices' % (t0_, t1_, 20 * np.log10(r / vref)))
print('peak', round(float(pk), 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_f32le', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
