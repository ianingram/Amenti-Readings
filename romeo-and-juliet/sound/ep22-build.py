# R&J V.1 · 25 Dec 2026 · Mantua, a street: Romeo hears Juliet is dead and buys poison. The whole scene baked into one track.
# Voices: the archive's own takes (transcription-checked); Romeo's ten lines in the new voice (Puck, boyish — voice-sampler
# sheet rj-romeo-v1.json, run 51895756052), his long apothecary speech (cue 14) among them in place of the old recorded seam.
#   morning         a Mantua street: market talk far off, birds, a church bell; the lovers' theme, light, under his happy dream
#   Balthasar       hooves coming hard down the street and pulling up; the theme breaks off at "Her body sleeps in Capel's monument"
#   "Then I defy you, stars!"   a hard string chord; the horses hired, hooves going off
#   the apothecary  dusk in a poor street: a dog far off, a low tremolo under his description of the shop; the creaking door;
#                   gold counted out; a cold low note under "Put this in any liquid thing"
#   the end         "Come, cordial and not poison, go with me to Juliet's grave": the theme in the low strings; hooves into the night
# VSCO 2 CE strings (CC0); score-lovers (this production's); BigSoundBank (CC0). usage: ep22-build.py <voice dir> <out.mp3> <marks.json> <romeo.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
ROMEO = {int(k): v for k, v in json.load(open(sys.argv[4])).items()} if len(sys.argv) > 4 else {}   # the new Romeo's takes, by cue
SR = 44100; rng = np.random.default_rng(2211)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S22 = '/tmp/e22src/'; E12 = '/tmp/e12src/'
def dec(p, ch=1):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def nrm(x): return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)
def fio(x, a, b):
    x = np.asarray(x, np.float32).copy(); n = len(x); ia = min(n, int(a * SR)); ib = min(n, int(b * SR))
    if ia: x[:ia] *= np.linspace(0, 1, ia)
    if ib: x[n - ib:] *= np.linspace(1, 0, ib)
    return x
def act(x):
    q = int(.05 * SR); n_ = len(x) // q
    d_ = 20 * np.log10(np.sqrt((x[:n_ * q] ** 2).reshape(n_, q).mean(1)) + 1e-9); return float(np.percentile(d_[d_ > d_.max() - 20], 60))
def far(x, cut=3500, wet=.4, tail=.8):
    x = lp(hp(np.asarray(x, np.float32), 150), cut); n_ = int(tail * SR)
    ir = (rng.standard_normal(n_) * np.exp(-np.arange(n_) / (n_ / 5))).astype(np.float32); ir /= np.sqrt(np.sum(ir ** 2))
    return (x * (1 - wet * .5) + sg.oaconvolve(x, ir)[:len(x)] * wet).astype(np.float32)

# ── 1. the lines on the clock ─────────────────────────────────────────────────────────────────────────────
M = json.load(open(os.path.join(VD, 'manifest.json'))); cues = M['cues']
os.makedirs('/tmp/e22rec', exist_ok=True)
def rec(url):
    f = '/tmp/e22rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 7.0, .05
EXTRA = {1: .8, 2: 1.0, 3: 1.0, 4: 1.5, 5: 2.5, 6: .4, 7: .8, 8: .6, 9: .3, 10: .3, 11: .3, 12: .6, 13: 3.0, 14: .8, 15: .8,
         16: .4, 17: .4, 18: .4, 19: .4, 20: .3, 21: .4, 22: .8, 23: .6, 24: 10.0}
T, E_, Y, KIND = {}, {}, {}, {}
t = LEAD
for c in cues:
    n = c['n']; T[n] = t
    if n in ROMEO:                                                 # 25 Dec, Ian: Romeo in the new voice (Puck, boyish; as I.1, III.5)
        t += LAT; y = dec(ROMEO[n]); Y[n] = [(t, y)]; t += len(y) / SR + .3
        KIND[n] = 'char'; E_[n] = t; t += GAP + EXTRA.get(n, 0); continue
    if c['kind'] == 'recorded':
        y = rec(c['audio']); Y[n] = [(t + REC_LAT, y)]; t += REC_LAT + len(y) / SR
    else:
        t += LAT; parts = []
        if False:                                             # 25 Dec, Ian: Romeo in the new voice (Puck, boyish; as I.1)
            y = dec(ROMEO[n]); Y[n] = [(t, y)]; t += len(y) / SR + .3
            KIND[n] = 'char'; E_[n] = t; t += GAP + EXTRA.get(n, 0); continue
        for ch in c['chunks']:
            y = dec(os.path.join(VD, 'voice', ch['file'])); parts.append((t, y)); t += len(y) / SR / ch.get('rate', 1) + ch.get('rest', .3)
        Y[n] = parts
    KIND[n] = 'narr' if c['role'] == 'Stage directions' else 'char'
    E_[n] = t; t += GAP + EXTRA.get(n, 0)
END = t; N = int(END * SR) + SR; print('scene', round(END, 1), 's')
at = lambda s: int(max(0, s) * SR)
def put(buf, x, s, g=1.0):
    i = at(s); n_ = min(len(x), len(buf) - i)
    if n_ > 0: buf[i:i + n_] += x[:n_] * g
CR = 100; NC = N // 441 + 2
def ctl(pts):
    v = np.interp(np.arange(NC) / CR, [a for a, _ in pts], [b for _, b in pts]).astype(np.float32); return np.repeat(v, 441)[:N]

# ── 2. the voices: an open street ───────────────────────────────────────────────────────────────────
REF = -21.0
LOUD = {8: 1.0, 15: 0, 16: 1.0}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(NC, np.float32)
n_ir = int(.45 * SR); IR = (rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / (n_ir / 7))).astype(np.float32); IR /= np.sqrt(np.sum(IR ** 2))
for n, parts in Y.items():
    whole = np.concatenate([p[1] for p in parts]); g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 100), 7800); L_, R_ = y.copy(), y.copy()
            for d, gg in ((.012, .11), (.031, .06), (.052, .03)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 30:] += gg * y[:-k - 30]
            tail = sg.oaconvolve(y, IR)[:len(y)].astype(np.float32) * .035; L_ += tail; R_ += tail
        else: L_, R_ = y, y
        put(VL, L_, s); put(VR, R_, s); speech[int(s * CR):int((s + len(y) / SR) * CR) + 1] = 1
spc = np.clip(np.convolve(speech, np.ones(30) / 30, 'same') * 1.4, 0, 1).astype(np.float32)
duck = lambda db: np.repeat(np.power(np.float32(10), -db * spc / 20).astype(np.float32), 441)[:N]
def word_at(n, words):
    c = next(c for c in cues if c['n'] == n); txt = ' '.join(ch['text'] for ch in c['chunks']).replace('\n', ' ')
    i = txt.find(words); assert i >= 0, (n, words); f = i / max(1, len(txt)); return T[n] + LAT + f * (E_[n] - T[n] - LAT)

# ── 3. the strings ────────────────────────────────────────────────────────────────────────────────────────
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def bank(pat, rx, off=12):
    out = {}
    for f in glob.glob(pat):
        m = re.search(rx, f.split('/')[-1])
        if m: out.setdefault(12 * (int(m.group(2)) + 1) + NOTE[m.group(1)] + off, f)
    return out
VLN = bank(VS + 'Violin Section/susVib/*_v1.wav', r'susVib_([A-G]#?)(\d)_v1')
VC = bank(VS + 'Cello Section/susvib/*_v1_1.wav', r'susvib_([A-G]#?)(\d)_v1')
VLT = bank(VS + 'Violin Section/Trem/*_v1.wav', r'Trem_([A-G]#?)(\d)_v1')
VCT = bank(VS + 'Cello Section/trem/*_v1_1.wav', r'trem_([A-G]#?)(\d)_v1')
VCS = bank(VS + 'Cello Section/susvib/*_v3_1.wav', r'susvib_([A-G]#?)(\d)_v3')
_c = {}
def tone(bk, midi, dur, a=.8, r=1.6):
    k = min(bk, key=lambda q: abs(q - midi)); key = (bk[k], midi)
    if key not in _c:
        y, s0 = sf.read(bk[k], dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
        if s0 != SR: y = librosa.resample(y, orig_sr=s0, target_sr=SR)
        if midi != k: y = librosa.resample(y, orig_sr=SR * 2 ** ((midi - k) / 12), target_sr=SR)
        _c[key] = nrm(y[int(.03 * SR):])
    y = _c[key]; n = int(dur * SR)
    if len(y) < n:                                             # hold longer than the sample: loop its middle, crossfaded
        mid = y[int(.6 * SR):max(int(.6 * SR) + SR, len(y) - int(.5 * SR))]; out = y[:int(.6 * SR)].copy(); xf = int(.3 * SR)
        while len(out) < n:
            out[-xf:] = out[-xf:] * np.linspace(1, 0, xf) + mid[:xf] * np.linspace(0, 1, xf); out = np.r_[out, mid[xf:]]
        y = out
    return fio(y[:n], a, r)
strg = np.zeros(N, np.float32)
def chord(bk, notes, t0, t1, g=.3, a=1.2, r=2.0):
    for m in notes: put(strg, tone(bk, m, t1 - t0 + r, a, r), t0, g / len(notes) ** .5)

# ── 4. Mantua ─────────────────────────────────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
def word_at(n, words):
    c = next(c for c in cues if c['n'] == n)
    import re as _re
    txt = _re.sub(r'\s*\n+\s*', ' ', next(q['text'] for q in json.load(open('/home/claude/Amenti-Readings/romeo-and-juliet/ep22.json'))['cues'] if q['n'] == n))
    i = txt.find(words); assert i >= 0, (n, words); f = i / max(1, len(txt)); return T[n] + LAT + f * (E_[n] - T[n] - LAT)
DUSK = T[14]
st = lvl(tilex(far(lp(np.r_[dec(S22 + 'verona.mp3'), dec(S22 + 'b2728.mp3')[:int(60 * SR)]], 1500), 1500, .4, 1.0), N))   # the street, far off
amb += st * np.power(np.float32(10), ctl([(0, -48), (DUSK - 4, -48), (DUSK + 6, -60), (END, -64)]) / 20)
bell = far(dec(S22 + 'church_one.mp3'), 2200, .6, 2.4)
for j in range(2): put(amb, bell, 1.0 + j * 3.0, 10 ** ((-39 - j) / 20))
for j in range(3): put(amb, bell, DUSK - 2.0 + j * 3.2, 10 ** ((-41 - j) / 20))            # vespers at dusk
gal = far(dec(S22 + 'b0610.mp3'), 3500, .3, .8); gal2 = far(dec(S22 + 'b0611.mp3'), 3500, .3, .8)
put(amb, fio(gal, 4.0, 1.0) * np.linspace(.3, 1, len(gal)).astype(np.float32), T[5] - len(gal) / SR + 3.0, 10 ** (-36 / 20))   # Balthasar rides in
put(amb, far(dec(S22 + 'b0284.mp3'), 3500, .3, .7), T[5] + 2.6, 10 ** (-40 / 20))
put(amb, fio(gal2, .5, 5.0) * np.linspace(1, .2, len(gal2)).astype(np.float32), T[13] + .6, 10 ** (-38 / 20))   # and goes to hire horses
steps = far(dec(S22 + 'steps_stone--dracula.mp3'), 3000, .4, .8)
put(amb, fio(steps[:int(3.0 * SR)], .2, .8), T[3] - .2, 10 ** (-42 / 20))
dog = far(dec(S22 + 'b2353.mp3')[:int(5 * SR)], 2500, .55, 1.5)
for s_, db in ((DUSK + 18, -47), (word_at(14, 'And in his needy shop'), -48), (T[19] + 4, -49)): put(amb, fio(dog, .1, 1.5), s_, 10 ** (db / 20))
put(amb, far(dec(S22 + 'creak_7.mp3'), 4000, .3, .6), T[15] - .3, 10 ** (-36 / 20)); put(amb, far(dec(S22 + 'door_open.mp3'), 4000, .3, .6), T[15] + .2, 10 ** (-37 / 20))
coins = far(dec(S22 + 'b0193.mp3'), 5000, .25, .5)
put(amb, fio(coins[:int(2.5 * SR)], .02, .6), word_at(17, 'Hold, there is forty ducats'), 10 ** (-36 / 20))
put(amb, fio(coins[int(5 * SR):int(7.5 * SR)], .02, .6), T[23] + .3, 10 ** (-35 / 20))
put(amb, far(dec(S22 + 'door_close--dracula.mp3'), 3500, .4, .9), T[24] + .3, 10 ** (-38 / 20))
put(amb, fio(gal2, 3.0, 6.0) * np.linspace(.6, .1, len(gal2)).astype(np.float32), T[24] + 3.0, 10 ** (-42 / 20))   # into the night
amb = (np.tanh(amb / .05) * .05).astype(np.float32)

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
mus = np.zeros(N, np.float32)
lov = dec(S22 + 'score-lovers.mp3'); LV = np.float32(1 / (rms(lov) + 1e-9))
BRK = word_at(7, "Her body sleeps")
lp1 = tilex(lov, int((BRK - T[4] + 2) * SR), 2.0); lp1 = fio(lp1, 4.0, .4)                 # his happy dream
lp1 *= np.repeat(np.power(np.float32(10), np.interp(np.arange(len(lp1) // 441 + 1) / CR, [0, BRK - T[4] - .3, BRK - T[4] + .1], [0, 0, -60]).astype(np.float32) / 20), 441)[:len(lp1)]
put(mus, lp1 * LV * np.float32(10 ** (-34 / 20)), T[4])
chord(VC, [33, 40], BRK + .2, T[8], .2, 2.5, 2.0)                                          # the news
for m in (40, 46, 52, 58, 64): put(strg, tone(VCS if m < 55 else VLN, m, 2.4, .01, 1.6), word_at(8, 'Then I defy you') + .1, .26)   # "I defy you, stars!"
chord(VCT, [40, 46], T[8] + 2.5, T[13] + 2, .16, 1.0, 2.0)
chord(VC, [33], DUSK, T[15], .16, 4.0, 2.0); chord(VLT, [76, 82], word_at(14, 'I do remember an apothecary'), T[15], .06, 4.0, 2.0)   # the shop
chord(VCT, [33, 39], T[17], T[22], .14, 3.0, 2.0)
chord(VC, [28, 35], T[22], T[23], .2, 1.0, 2.0)                                            # "Put this in any liquid thing"
CG = word_at(23, 'Come, cordial')
lp2 = lp(tilex(lov, int((END - CG + 1) * SR), 2.0), 1200); put(mus, fio(lp2, 3.0, 8.0) * LV * np.float32(10 ** (-31 / 20)), CG - .5)   # to Juliet's grave
chord(VC, [33, 40, 45], CG, END - 1, .16, 3.0, 6.0)

# ── 6. the mix ────────────────────────────────────────────────────────────────────────────────────────────
def roomverb(x, wet=.25, tail=1.8):
    n_ = int(tail * SR); ir = (rng.standard_normal(n_) * np.exp(-np.arange(n_) / (n_ / 6))).astype(np.float32); ir /= np.sqrt(np.sum(ir ** 2))
    return (x + sg.oaconvolve(x, ir)[:len(x)].astype(np.float32) * wet).astype(np.float32)
strg = roomverb(strg, .3, 2.2) * np.float32(10 ** (-8 / 20))
mus = roomverb(mus, .15, 1.5)
bed = mus * duck(5); bed += strg * duck(4); bed += amb * duck(2)
bed *= np.power(np.float32(10), ctl([(0, -60), (2.0, 0), (END - 5, 0), (END, -60)]) / 20)
mix = np.stack([VL + bed * np.float32(.97), VR + bed * np.float32(1.03)], 1)
pk = np.abs(mix).max(); print('peak', round(float(pk), 3))
if pk > .93:
    a_ = np.abs(mix); over = a_ > .8; mix[over] = np.sign(mix[over]) * (.8 + np.tanh((a_[over] - .8) / .2) * .15)
sf.write('/tmp/e22.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e22.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e22-times.json', 'w'))
print('wrote', OUT)
