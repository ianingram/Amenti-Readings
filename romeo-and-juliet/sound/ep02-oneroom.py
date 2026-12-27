# R&J I.2 · 27 Dec 2026 · v5. Ian: "I pray sir can you read — this entire scene is corrupted with mismatched sound rooms",
# "too much rustling of paper", clipping and stuttering at "Indeed I should have ask'd", repeating sounds under Romeo's
# "When the devout religion". Cause: the 21 Dec splices (ep02-benvolio.py and the v4 Romeo splice) laid looped scraps of the
# scene's own gaps under every new line, left one old Romeo line in, and dropped "rest you merry".
# Fix: everything from cue 18 ("Not mad, but bound") to the end is rebuilt from fresh takes of all three voices
# (tools/sampler/rj-i2-servant-room.json + rj-i2-servant-room-b.json), every voice through one chain (one place, one
# distance), over one steady real street bed (verona.mp3), one paper sound as he takes the list, one as he gives it back,
# the servant's steps going off. Nothing borrowed from the old mix after the join. v4 up to cue 18 is kept as it was.
# usage: ep02-oneroom.py <v4.mp3> <verona.mp3> <takes A dir> <takes B dir> <bsb dir> <out.mp3> <marks.json>
import sys, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
V4, BED, TA, TB, SFX, OUT, OUTM = sys.argv[1:8]
SR = 44100
def dec(p, a=0, b=None, ch=1):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(b - a)] if b else []) + ['-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()
    return x.reshape(-1, ch) if ch > 1 else x
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
def active_db(x):
    w = int(.05 * SR); f = x[:len(x) // w * w].reshape(-1, w); r = np.sqrt((f ** 2).mean(1)); r = r[r > r.max() * 0.1]
    return 20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-12)
def trim(x, th=-42):
    w = int(.01 * SR); f = x[:len(x) // w * w].reshape(-1, w); d = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-12)
    on = np.where(d > d.max() + th)[0]; a, b = max(0, on[0] - 3) * w, min(len(x), (on[-1] + 6) * w)
    y = x[a:b].copy(); k = int(.01 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); return y
hp = butter(2, 120, 'hp', fs=SR, output='sos'); lp = butter(2, 5800, 'lp', fs=SR, output='sos'); lpr = butter(2, 3000, 'lp', fs=SR, output='sos')
rng = np.random.default_rng(27)
tail = rng.standard_normal(int(.7 * SR)) * np.exp(-np.arange(int(.7 * SR)) / (.16 * SR)); tail /= np.sqrt((tail ** 2).sum())
def place(x):
    """one street, a few paces off: the same for every voice"""
    d = sosfilt(lp, sosfilt(hp, x)); y = d.copy()
    for ms, g in ((23, .20), (41, .15), (67, .10), (97, .06)):      # house fronts across a narrow street
        k = int(ms / 1000 * SR); y[k:] += g * sosfilt(lpr, d[:-k])
    y += .10 * fftconvolve(sosfilt(lpr, d), tail)[:len(d)]
    return np.pad(y, (0, int(.4 * SR)))
# the takes, chosen by listening (transcript match) — tag: (dir, file)
A = {20: 1, 22: 3, 24: 6, 26: 7, 28: 8, 30: 10, 32: 12, 34: 14}
B = {18: 2, 19: 4, 21: 6, 23: 8, 29: 9, 31: 12, 33: 13, 35: 15, 37: 17, 38: 19, 39: 22, 40: 24}
take = {n: trim(dec('%s/%02d.wav' % (TA, k))) for n, k in A.items()}
take.update({n: trim(dec('%s/%02d.wav' % (TB, k))) for n, k in B.items()})
# keep v4 up to the start of cue 18
JOIN = 198.46
v4 = dec(V4, ch=2); head = v4[:int(JOIN * SR)]
ref = active_db(v4[int(185 * SR):int(198.3 * SR)].mean(1))            # Benvolio and Romeo just before the join
for n in take: take[n] = take[n] * 10 ** ((ref - active_db(take[n])) / 20)
# the order and the gaps: (cue, gap before it in seconds)
seq = [(18, .35), (19, .22), (20, .55), (21, .6), (22, .45), (23, .4), (24, .25), (25, .3), (26, .5), (27, .35), (28, .5),
       (29, .2), (30, .3), (31, .22), (32, .25), (33, .22), (34, .55), (35, .3), (36, .1), (37, 1.3), (38, .7), (39, .35), (40, .8)]
paper = dec(SFX + '/1250.mp3'); steps = dec(SFX + '/1318.mp3', 5, 11)
def pick_rustle(x, dur):
    w = int(.05 * SR); f = x[:len(x) // w * w].reshape(-1, w); d = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-12)
    i = int(np.argmax(np.convolve(d, np.ones(int(dur / .05)), 'valid'))); y = x[i * w:i * w + int(dur * SR)].copy()
    k = int(.08 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); return y
fx_take = sosfilt(lp, pick_rustle(paper, 1.1)) ; fx_back = sosfilt(lp, pick_rustle(paper[int(12 * SR):], .7))
st = sosfilt(lpr, steps); st *= np.linspace(1, 0, len(st)) ** 1.5
L = int((len(head) / SR + 140) * SR); voice = np.zeros(L); fx = np.zeros(L)
t = 0.0; marks = {}
for n, gap in seq:
    t += gap; marks[n] = round(JOIN + t, 2); p = int(t * SR)
    if n == 25: y = fx_take * 10 ** ((ref - 22 - rms_db(fx_take)) / 20); fx[p:p + len(y)] += y; t += 1.1; continue
    if n == 27: y = fx_back * 10 ** ((ref - 24 - rms_db(fx_back)) / 20); fx[p:p + len(y)] += y; t += .7; continue
    if n == 36: y = st * 10 ** ((ref - 26 - rms_db(st)) / 20); fx[p:p + len(y)] += y; continue   # steps go off under Benvolio
    y = place(take[n]); voice[p:p + len(y)] += y; t += len(take[n]) / SR
END = t + 3.0; N = int(END * SR); voice = voice[:N]; fx = fx[:N]
# the street, steady and quiet, faded in across the join and out at the end
bed = dec(BED); reps = int(np.ceil((N + SR) / len(bed))) + 1; bb = np.tile(bed, reps)[:N]
bb *= 10 ** ((ref - 30 - rms_db(bb)) / 20)
env = np.ones(N); k = int(1.5 * SR); env[:k] = np.linspace(0, 1, k); env[-int(2.5 * SR):] = np.linspace(1, 0, int(2.5 * SR))
# duck the street a little under speech
w = int(.05 * SR); act = np.repeat(np.abs(voice[:N // w * w]).reshape(-1, w).max(1) > 10 ** ((ref - 30) / 20), w)
act = np.pad(act.astype(float), (0, N - len(act))); sm = np.convolve(act, np.ones(int(.4 * SR)) / int(.4 * SR), 'same')
bb *= env * (1 - .35 * sm)
new = voice + fx + bb
mix = np.concatenate([head, np.stack([new, new], 1)], 0)
# the join: v4's own last 0.25 s faded under the start of the new part
x = int(.25 * SR); j = len(head); mix[j - x:j] *= np.linspace(1, 0, x)[:, None]
pk = np.abs(mix).max(); print('peak', round(float(pk), 3), 'end', round(len(mix) / SR, 2))
if pk > .97:  # round off peaks only, never normalise
    mix = np.sign(mix) * np.where(np.abs(mix) > .9, .9 + .07 * np.tanh((np.abs(mix) - .9) / .07), np.abs(mix))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=mix.astype(np.float32).tobytes(), check=True)
json.dump({str(k): v for k, v in marks.items()}, open(OUTM, 'w'))
print(marks)
