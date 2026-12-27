# R&J I.4 · 27 Dec 2026 · v14. Ian: "you have dancing shoes … a weird noise, repeating … like the rustling of fabric";
# "Peace, peace, Mercutio … the audio is skipping and clipping". Cause: the 21–23 Dec splices (Benvolio, then Romeo)
# cut every old line out of the mix with the street under it and filled the hole with looped scraps of the scene's
# quiet moments; Romeo's new lines sat ~5 dB above Mercutio; a stretch of digital silence before "Strike, drum."
# Fix: every spoken line freshly taken (Romeo rj-i4-oneroom.json as rj-i4-romeo; Benvolio as rj-benvolio-rest;
# Mercutio rj-i4-mercutio.json in his ledger voice), all through one placement, one level, natural gaps; the street laid
# once under the whole scene (ep04-street.py's recipe: night bed, carriages, passers-by), the torches passage's three
# courses (ep04-torches.py's recipe) on the words; the band's three cut-ins kept exactly as they were (from v13), with
# the band heard on through the palazzo walls as we come back out.
# usage: ep04-oneroom.py <v13.mp3> <lib dir> <takes Romeo/Benvolio> <takes Mercutio> <out.mp3> <marks.json>
import sys, json, subprocess, numpy as np, scipy.signal as sg
from faster_whisper import WhisperModel
V13, LIB, TRB, TM, OUT, OUTM = sys.argv[1:7]; SR = 44100
rng = np.random.default_rng(1404)
def dec(p, ch=1, a=0, b=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(b - a)] if b else []) + ['-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()
    return x.reshape(-1, ch) if ch > 1 else x
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def at_db(x, db):
    a = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); return x * (10 ** (db / 20) / rms(x[a > 1e-4]))
def active_db(x):
    w = int(.05 * SR); f = x[:len(x) // w * w].reshape(-1, w); r = np.sqrt((f ** 2).mean(1)); r = r[r > r.max() * .1]
    return 20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-12)
def trim(x, th=-42):
    w = int(.01 * SR); f = x[:len(x) // w * w].reshape(-1, w); d = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-12)
    on = np.where(d > d.max() + th)[0]; a, b = max(0, on[0] - 3) * w, min(len(x), (on[-1] + 6) * w)
    y = x[a:b].copy(); k = int(.01 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); return y
def seg(x, a, b, f=.05):
    y = x[int(a * SR):int(b * SR)].copy(); n = int(f * SR); r = np.linspace(0, 1, n)
    y[:n] *= r[:, None] if y.ndim == 2 else r; y[-n:] *= r[::-1][:, None] if y.ndim == 2 else r[::-1]; return y
def st(x, a=0.0, b=None):
    b = a if b is None else b; p = np.linspace(a, b, len(x))
    return np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1) * 1.414
# ---- the voices: one street for everyone (house fronts across a narrow street, a few paces off)
hpf = sg.butter(2, 120, 'hp', fs=SR, output='sos'); lpf = sg.butter(2, 5800, 'lp', fs=SR, output='sos'); lpr = sg.butter(2, 3000, 'lp', fs=SR, output='sos')
tl = rng.standard_normal(int(.8 * SR)) * np.exp(-np.arange(int(.8 * SR)) / (.2 * SR)); tl /= np.sqrt((tl ** 2).sum())
def place(x):
    d = sg.sosfilt(lpf, sg.sosfilt(hpf, x)); y = d.copy()
    for ms, g in ((19, .20), (37, .15), (61, .10), (89, .06), (131, .04)):
        k = int(ms / 1000 * SR); y[k:] += g * sg.sosfilt(lpr, d[:-k])
    y += .12 * sg.fftconvolve(sg.sosfilt(lpr, d), tl)[:len(d)]
    return np.pad(y, (0, int(.5 * SR))).astype(np.float32)
RB = {3: 1, 5: 3, 7: 5, 9: 7, 11: 9, 16: 11, 18: 13, 20: 15, 22: 17, 24: 19, 26: 21, 28: 23, 31: 25, 4: 27, 15: 29, 30: 31, 32: 33}
MC = {6: 1, 8: 3, 10: 5, 12: 7, 14: 9, 17: 11, 19: 13, 21: 15, 23: 17, 25: 19, 27: 21, 29: 25}   # 27 = two parts (21 + 23)
import os
if os.path.exists(TRB + '/pick.json'): RB.update({int(k): v for k, v in json.load(open(TRB + '/pick.json')).items()})
if os.path.exists(TM + '/pick.json'): MC.update({int(k): v for k, v in json.load(open(TM + '/pick.json')).items()})
take = {n: trim(dec('%s/%02d.wav' % (TRB, k))) for n, k in RB.items()}
for n, k in MC.items():
    take[n] = trim(dec('%s/%02d.wav' % (TM, k)))
    if n == 27:
        k2 = int(os.environ.get('MAB2', '23')); take[n] = np.concatenate([take[n], np.zeros(int(.45 * SR), np.float32), trim(dec('%s/%02d.wav' % (TM, k2)))])
v13 = dec(V13, 2)
REF = active_db(v13[int(250 * SR):int(370 * SR)].mean(1))   # one speaking level for all three: Mercutio's level in v13
for n in take: take[n] = take[n] * 10 ** ((REF - active_db(take[n])) / 20)
# ---- word times inside the takes (for the effects)
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
def word_at(n, word, nth=0):
    x = sg.resample_poly(take[n], 16000, SR).astype(np.float32); hits = []
    for s in wm.transcribe(x, word_timestamps=True)[0]:
        for w in s.words:
            if word in w.word.lower(): hits.append(w.start)
    return hits[nth] if len(hits) > nth else None
# ---- the cut-ins, exactly as they were in v13
CUT = {13: (101.60, 133.13), 21: (211.20, 230.45), 32: (438.95, None)}
cutins = {n: v13[int(a * SR):(int(b * SR) if b else len(v13))].copy() for n, (a, b) in CUT.items()}
CG = 10 ** ((REF - active_db(v13[int(250 * SR):int(370 * SR)].mean(1))) / 20)   # the cut-ins keep their balance to the voices
for n in cutins: cutins[n] *= CG
print('cut-in gain dB', round(20 * np.log10(CG), 2))
# ---- the order and the gaps
seq = [(3, 3.0), (4, .55), (5, .6), (6, .3), (7, .35), (8, .3), (9, .3), (10, .3), (11, .35), (12, .3), ('A', .5),
       (14, .7), (15, .5), (16, .5), (17, 2.2 + .3), (18, 2.2 + .25), (19, .25), (20, 2.2 + .5), (21, .15), ('B', .45),
       (22, .7), (23, .15), (24, .25), (25, .2), (26, .15), (27, .4), (28, .3), (29, .25), (30, .6), (31, .5), (32, .4), ('C', .5)]
t = 0.0; at = {}; spans = []; ins = []
for n, gap in seq:
    t += gap
    if n in ('A', 'B', 'C'):
        c = cutins[{'A': 13, 'B': 21, 'C': 32}[n]]; at[n] = t; ins.append((t, t + len(c) / SR, c)); t += len(c) / SR; continue
    at[n] = t; spans.append((n, t)); t += len(take[n]) / SR
N = int((t + .5) * SR)
voice = np.zeros(N, np.float32)
for n, t0 in spans:
    y = place(take[n]); i = int(t0 * SR); voice[i:i + len(y)] += y[:N - i]
# where people speak (for ducking) and where we are inside (street off)
w = int(.05 * SR); env = np.abs(voice[:N // w * w]).reshape(-1, w).max(1)
act = np.repeat((env > 10 ** ((REF - 20) / 20)).astype(np.float32), w); act = np.pad(act, (0, N - len(act)))
k = int(.4 * SR); act = np.convolve(act, np.ones(k) / k, 'same').astype(np.float32)
duck = 1 - .55 * np.clip(act * 1.6, 0, 1)
inside = np.zeros(N, np.float32)
for a, b, c in ins: inside[int(a * SR):int(b * SR)] = 1
k = int(.5 * SR); street_g = 1 - np.clip(np.convolve(inside, np.ones(k) / k, 'same'), 0, 1)
fx = np.zeros((N, 2), np.float32)
def put(x, t0, g=None):
    i = int(t0 * SR); y = x if x.ndim == 2 else st(x); n = min(len(y), N - i)
    if n > 0 and i >= 0: fx[i:i + n] += y[:n] * (g[i:i + n, None] if g is not None else 1)
L_ = lambda f: dec(LIB + '/' + f, 2)
# the night street (ep04-street.py's recipe)
bed = L_('rome_night.mp3'); bed = lp(bed[(np.arange(N) + 3 * SR) % len(bed)], 5000); bed = at_db(bed, REF - 24)
street = np.zeros((N, 2), np.float32); street += bed
def sput(x, t0, db, a=-.6, b=.6, far=4500):
    y = at_db(st(lp(x.mean(1) if x.ndim == 2 else x, far), a, b), db); i = int(t0 * SR); n = min(len(y), N - i)
    if n > 0: street[i:i + n] += y[:n]
walk, halt, start, cart = L_('horse_walk_up.mp3'), L_('horses_halt.mp3'), L_('horses_start.mp3'), L_('cart.mp3')
snort, neigh = L_('horse_snort.mp3'), L_('horse_neigh.mp3')
tt = 14.0; kk = 0
while tt < N / SR - 20:
    if inside[int(tt * SR):int((tt + 25) * SR)].any(): tt += 10; continue
    side = 1 if kk % 2 else -1
    if kk % 3 == 2: sput(start, tt, REF - 15, 0, side * .9); sput(cart[:int(12 * SR)], tt + .5, REF - 20, 0, side * .9)
    else:
        sput(walk, tt, REF - 15, -side * .9, side * .1); sput(cart, tt + 2, REF - 21, -side * .9, side * .1)
        sput(halt, tt + len(walk) / SR - 2.5, REF - 15, side * .1, side * .1)
        if rng.random() < .7: sput(snort, tt + len(walk) / SR + 6, REF - 19, side * .2, side * .2)
    tt += rng.uniform(48, 68); kk += 1
tav = L_('tavern.mp3'); tt = 6.0
while tt < N / SR - 8:
    Lg = rng.uniform(4, 7); o = int(rng.uniform(0, len(tav) / SR - Lg - 1) * SR)
    g = tav[o:o + int(Lg * SR)].mean(1); g = lp(hp(g, 250), 1300, 4); f = int(1.5 * SR); g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f)
    a = rng.choice([-1, 1]) * .9; sput(g, tt, REF - 25, a, -a, 1300); tt += rng.uniform(14, 26)
fx += street * (duck * street_g)[:, None]
# the torches (ep04-torches.py's recipe, placed on the words)
B = lambda n: dec(LIB + '/b%s.mp3' % n)
fire, foley, mouse, mud, nei, blow, bell, steps = B('1341'), B('3322'), B('0458'), B('0495'), B('0460'), B('1603'), B('3446'), B('0376')
feast = L_('feast.mp3'); wall = lambda x, f=600: lp(lp(x, f), f + 200)
def W(n, word, nth=0, dflt=.5):
    r = word_at(n, word, nth); return at[n] + (r if r is not None else dflt)
catch = seg(fire, .1, 2.6, .02); catch[-int(.8 * SR):] *= np.linspace(1, .3, int(.8 * SR))
put(st(at_db(lp(catch, 6000), REF - 15), .35), W(5, 'torch') + .3)                         # "Give me a torch"
t16 = W(16, 'torch') + .3; put(st(at_db(lp(catch, 6000), REF - 15), -.3), t16)            # "A torch for me"
e16 = at[16] + len(take[16]) / SR
burn = seg(foley, 3, 3 + (at[20] - t16) + 3, .4); burn *= np.r_[np.full(len(burn) - int(1.5 * SR), .6), np.linspace(.6, 0, int(1.5 * SR))][:len(burn)]
put(st(at_db(lp(burn, 5000), REF - 25), .35), t16 + .8)
put(st(at_db(wall(seg(steps, 4, 10, .5), 900), REF - 27), -.4), W(16, 'heels') - 1.0)      # dancers' heels inside
put(at_db(wall(seg(feast, 10, 10 + 2.2 + 6, .8)), REF - 24), e16 - .3)                     # breath 1: the band thumps on inside
put(st(at_db(hp(seg(mouse, 1.0, 1.25, .01), 900), REF - 17), -.5), W(17, 'mouse') + .25)
tm = W(17, 'mire') + .1; put(st(at_db(lp(seg(mud, 1.0, 3.2, .05), 5000), REF - 21), .3), tm)
put(st(at_db(lp(seg(nei, .25, 1.7, .03), 6000), REF - 19), .45), tm + .15)
e17 = at[17] + len(take[17]) / SR; put(st(at_db(lp(seg(fire, .2, 3.2, .02), 6500), REF - 12), 0), e17 + .1)   # breath 2: the torches flare
gut = seg(foley, 20, 26, .3); gut *= (.55 + .45 * np.abs(np.sin(np.linspace(0, 19, len(gut)))))
put(st(at_db(lp(gut, 4500), REF - 24), .3), at[19] - .5)
put(st(at_db(seg(blow, .55, 1.4, .01), REF - 16), -.2), W(19, 'vain') + .45)               # a candle blown out after "in vain"
e19 = at[19] + len(take[19]) / SR
put(st(at_db(hp(lp(seg(bell, .1, 7.2, .02), 3000), 250), REF - 22), -.6), e19 + .2)        # breath 3: a bell far off
b3 = seg(feast, 18, 18 + 2.2 + 4, .8); b3 *= np.r_[np.linspace(.3, 1, int(2.2 * SR)), np.linspace(1, .25, len(b3) - int(2.2 * SR))][:, None]
put(at_db(wall(b3, 800), REF - 21), e19 - .3)
# coming back out of each cut-in: the band carries on through the walls and fades
for a, b, c in ins[:2]:
    tail = seg(feast, 2, 8, .05); tail = wall(tail, 700) * np.linspace(1, 0, len(tail))[:, None] ** 1.5
    put(at_db(tail, REF - 20), b - .1)
# ---- assemble
mix = np.stack([voice, voice], 1) + fx
for a, b, c in ins:
    i = int(a * SR); n = min(len(c), N - i); mix[i:i + n] += c[:n]
pk = float(np.abs(mix).max()); print('peak', round(pk, 3), 'length', round(N / SR, 2))
if pk > .97: mix = np.tanh(mix / .97) * .97
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=mix.astype(np.float32).tobytes(), check=True)
marks = {1: .5, 2: .5}
for n, t0 in spans: marks[n] = round(t0, 2)
marks[13] = round(at['A'] + .05, 2); marks[33] = round(at['C'] + .05, 2)
json.dump([[n, marks[n]] for n in sorted(marks)], open(OUTM, 'w'))
print({k: round(v, 2) for k, v in at.items()})
