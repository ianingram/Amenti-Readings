# R&J III.1 · 31 Dec 2026 · v13 over v11 (v12's murmur masked the dialogue — Ian: "after the crowd shows up it is difficult to hear the dialog")
#   first built as v12 over v11 (Ian: "when the Prince enters his voice sounds weak, there is no reverb… the
#   murmur of the crowd is low… 'Where are the vile beginners of this fray?' — there is no reverb or volume in the Prince's
#   voice"). From "Enter Citizens" to the end:
#   · the Prince (cues 70, 73, 76, 78): his voice band lifted ~4 dB where he speaks (gated by his own speech energy, as in
#     ep05-quarrel-lift.py) and given the square — stone fronts throwing it back (early reflections 23–150 ms) and an open
#     tail of ~1.6 s — so he carries over the crowd like a ruler in a piazza;
#   · the crowd: a murmur of townsfolk, real recordings cut into shuffled grains and low-passed so no words survive
#     (BigSoundBank CC0 3515 crowd, 2968/2969/2970 outdoor talk), well back across the square (~-27 dBFS at full swell): up as the citizens
#     arrive, swelling as the Prince enters, hushed (-9 dB) while he speaks, stirring under Benvolio's account and Lady
#     Capulet's pleading, rising at the Exeunt.
#   Nothing before 624 s changes.  usage: ep12-prince.py v11.mp3 bsb_dir out.wav
import sys, json, subprocess, numpy as np, scipy.signal as sg
V, BSB, OUT = sys.argv[1:4]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
zf = lambda sos, y: sg.sosfiltfilt(sos, y, axis=0).astype(np.float32)
x = dec(V); N = len(x); out = x.copy()
EP = json.load(open('/home/claude/Amenti-Readings/romeo-and-juliet/ep12.json')); M = dict((n, t) for n, t in EP['cues'][0]['marks'])
ts = sorted(set(M.values())); nxt = lambda n: min([t for t in ts if t > M[n]] + [N / SR])
PRINCE = [(M[n], nxt(n)) for n in (70, 73, 76, 78)]
# ── the Prince: lift and the square ───────────────────────────────────────────────────────────────────────────────
sp = zf(sg.butter(2, [300, 3000], 'band', fs=SR, output='sos'), x.mean(1))
w = S(.04); edb = 20 * np.log10(np.sqrt(np.convolve(sp ** 2, np.ones(w) / w, 'same')) + 1e-9)
g = np.zeros(N, np.float32)
for a, b in PRINCE:
    i, j = S(a), S(b); fl = np.percentile(edb[i:j], 20); act = np.clip((edb[i:j] - fl - 4) / 8, 0, 1)
    ramp = np.minimum(1, np.minimum(np.arange(j - i), np.arange(j - i)[::-1]) / S(.2)); g[i:j] = np.maximum(g[i:j], act * ramp)
sm = S(.06); g = np.convolve(g, np.ones(sm) / sm, 'same').astype(np.float32)
lo = zf(sg.butter(4, 200, 'low', fs=SR, output='sos'), x); hi = x - lo
voice = hi * g[:, None]                                                         # the Prince's words, as they are in the mix
out = out + voice * (10 ** (4 / 20) - 1)                                        # +4 dB on his words only
vm = zf(sg.butter(2, [180, 6000], 'band', fs=SR, output='sos'), voice.mean(1))
wet = np.zeros((N + S(2.5), 2), np.float32)
for d, a, c in ((.023, .34, 0), (.037, .3, 1), (.061, .24, 0), (.089, .2, 1), (.118, .16, 0), (.151, .12, 1)):
    k = S(d); wet[k:k + N, c] += vm * a; wet[k + S(.004):k + S(.004) + N, 1 - c] += vm * a * .6
rng = np.random.default_rng(12); n = S(1.6)
for c in (0, 1):
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 6.5)); ir[:S(.03)] = 0; ir /= np.sqrt((ir ** 2).sum())
    t = sg.oaconvolve(vm, ir)[:N + S(2.5)]; wet[:len(t), c] += t * .55
wet = zf(sg.butter(2, 4500, 'low', fs=SR, output='sos'), wet)
out += wet[:N] * 10 ** (-7 / 20) * 1.6                                         # the square answers him
# ── the crowd's murmur ────────────────────────────────────────────────────────────────────────────────────────────
src = np.concatenate([dec(f'{BSB}/b{k}.mp3', 1) for k in ('3515', '2968', '2969', '2970')])
src = zf(sg.butter(2, [160, 1000], 'band', fs=SR, output='sos'), src)                 # v13: kept below the voices' range
A, B = 624.0, N / SR; L = S(B - A); mur = np.zeros(L, np.float32); r = np.random.default_rng(31); pos = 0
while pos < L:
    gl = S(r.uniform(.6, 1.8)); st = r.integers(0, len(src) - gl); gr = src[st:st + gl].copy(); f = S(.08)
    gr[:f] *= np.linspace(0, 1, f); gr[-f:] *= np.linspace(1, 0, f); n_ = min(gl, L - pos); mur[pos:pos + n_] += gr[:n_]
    pos += gl - f
mur = np.stack([mur, np.roll(mur, S(.013))], 1)
for d, a in ((.031, .3), (.067, .22), (.12, .15)): k = S(d); mur[k:] += mur[:-k] * a       # across the square
mur /= float(np.sqrt(np.mean(mur ** 2))) + 1e-9
tt = np.arange(L) / SR + A
shape = [(624.0, 0), (627.0, .55), (646.0, .6), (650.0, 1.0), (660.5, 1.0)]       # citizens; the Prince enters
for a, b in PRINCE: shape += [(a - .3, .75), (a + .6, .35), (b - .4, .35), (b + .8, .7)]  # hushed while he speaks
shape += [(876.3, .6), (878.0, .95), (B, .95)]
shape.sort(); lvl = np.interp(tt, *zip(*shape)).astype(np.float32)
talk = np.clip((edb[S(A):S(A) + L] - (-46)) / 10, 0, 1); duck = 10 ** (-10 * talk / 20)                                                   # v13: gives way 10 dB under any words
vref = float(np.sqrt(np.mean(x[S(661):S(700)] ** 2)))
out[S(A):S(A) + L] += mur * (lvl * duck)[:, None] * 10 ** (-34 / 20)                     # ~-34 dBFS at full swell (v13; -27 masked the dialogue)
win = out[S(620):]; pk = np.abs(win).max()
if pk > .985:
    over = np.abs(win) > .985; win[over] = np.sign(win[over]) * (.985 + (np.abs(win[over]) - .985) * .2)
print('Prince spans', [(round(a, 1), round(b, 1)) for a, b in PRINCE], '| peak', round(float(pk), 3), '| max change before 620 s', float(np.abs(out[:S(620)] - x[:S(620)]).max()))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
