# R&J IV.3 · 25 Dec 2026 · Juliet's chamber at night: alone with the potion. The whole scene baked into one track.
# Voices: the archive's own takes (transcription-checked) and the recorded soliloquy seam (cue 11).
#   the chamber     night: a candle, an owl far off; the door as her mother and the Nurse go
#   "Farewell. God knows when we shall meet again"   a few notes of the lovers' theme, then the cold fear: a low cello pedal
#                   and high cold tremolo (the potion's sound from IV.1)
#   the dagger      laid down on the table
#   the soliloquy   the vault: tremolo cellos and dissonance growing; a heartbeat from "the horrible conceit of death and night",
#                   quickening to "Stay, Tybalt, stay!" — then it stops dead
#   "Romeo, Romeo, Romeo, here's drink! I drink to thee."   the lovers' theme, high and tender; she falls; one held note;
#                   the bell strikes far off
# VSCO 2 CE strings and drums (CC0); score-lovers (this production's). usage: ep19-build.py <voice dir> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
ROMEO = {int(k): v for k, v in json.load(open(sys.argv[4])).items()} if len(sys.argv) > 4 else {}   # the new Romeo's takes, by cue
SR = 44100; rng = np.random.default_rng(1908)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S19 = '/tmp/e19src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e19rec', exist_ok=True)
def rec(url):
    f = '/tmp/e19rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 6.0, .05
EXTRA = {1: .6, 2: 1.0, 3: .5, 4: .6, 5: .3, 6: .5, 7: .6, 8: 2.5, 9: .8, 10: 1.5, 11: 2.0, 12: 12.0}
T, E_, Y, KIND = {}, {}, {}, {}
t = LEAD
for c in cues:
    n = c['n']; T[n] = t
    if c['kind'] == 'recorded':
        y = rec(c['audio']); Y[n] = [(t + REC_LAT, y)]; t += REC_LAT + len(y) / SR
    else:
        t += LAT; parts = []
        if n in ROMEO:                                             # 25 Dec, Ian: Romeo in the new voice (Puck, boyish; as I.1)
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

# ── 2. the voices: Juliet's chamber ───────────────────────────────────────────────────────────────────
REF = -21.0
LOUD = {11: .5}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(NC, np.float32)
n_ir = int(.45 * SR); IR = (rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / (n_ir / 7))).astype(np.float32); IR /= np.sqrt(np.sum(IR ** 2))
for n, parts in Y.items():
    whole = np.concatenate([p[1] for p in parts]); g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 100), 7800); L_, R_ = y.copy(), y.copy()
            for d, gg in ((.007, .17), (.017, .12), (.029, .07)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 30:] += gg * y[:-k - 30]
            tail = sg.oaconvolve(y, IR)[:len(y)].astype(np.float32) * .06; L_ += tail; R_ += tail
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

# ── 4. the chamber at night ───────────────────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
S11 = T[11] + REC_LAT                                              # the soliloquy's clock (times from its transcript)
room = lvl(tilex(lp(dec(S19 + 'chamber.mp3'), 5000), N)); amb += room * np.power(np.float32(10), ctl([(0, -46), (S11 + 60, -46), (S11 + 120, -52), (END, -50)]) / 20)
owl = far(dec(S19 + 'owl.mp3'), 3500, .45, 1.0)
for s_, db in ((3.0, -42), (T[9] + 8, -45), (S11 + 76, -46)): put(amb, owl, s_, 10 ** (db / 20))
steps = far(dec(S19 + 'steps_stone--dracula.mp3'), 3200, .4, .8)
put(amb, far(dec(S19 + 'door_open.mp3'), 3800, .35, .7), T[4] - .2, 10 ** (-37 / 20)); put(amb, fio(steps[:int(2.0 * SR)], .2, .6), T[4] + .6, 10 ** (-41 / 20))
put(amb, fio(steps[int(2.0 * SR):int(4.5 * SR)], .2, .8), T[8] + .2, 10 ** (-41 / 20)); put(amb, far(dec(S19 + 'door_close--dracula.mp3'), 3500, .4, .8), T[8] + 2.2, 10 ** (-36 / 20))
ring = dec(S19 + 'church_one.mp3')
bell = far(ring, 2200, .6, 2.4)
for j in range(3): put(amb, bell, E_[12] + 2.0 + j * 3.2, 10 ** ((-38 - j) / 20))
amb = (np.tanh(amb / .05) * .05).astype(np.float32)

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
mus = np.zeros(N, np.float32)
lov = dec(S19 + 'score-lovers.mp3'); LV = np.float32(1 / (rms(lov) + 1e-9))
put(mus, fio(lov[int(4 * SR):int(12 * SR)], 1.5, 3.0) * LV * np.float32(10 ** (-35 / 20)), T[9] + .3)   # "God knows when we shall meet again"
chord(VC, [33], T[9] + 7, S11 + 22, .16, 4.0, 3.0)                                       # the cold fear: a low pedal
chord(VLT, [81, 88], T[9] + 10, S11 + 34, .06, 5.0, 3.0)                                  # high cold tremolo
chord(VCT, [33, 39], S11 + 22, S11 + 73, .16, 4.0, 2.0)                                   # the tomb, the vault
chord(VCT, [33, 39, 44], S11 + 73, S11 + 120, .2, 3.0, 2.0)                               # "spirits resort", the shrieks
chord(VLT, [75, 81, 82], S11 + 94, S11 + 134.6, .09, 6.0, .15)                           # the ghost: high, close dissonance
chord(VCT, [32, 38, 44], S11 + 120, S11 + 134.6, .26, 2.0, .15)
# the heartbeat: VSCO bass drum, low and soft, quickening, stopping dead at "Romeo"
bd = lp(dec('/tmp/vsco/Percussion/BDrumNewhit_v1_rr1_Sum.wav'), 260);
lub = fio(bd[:int(.35 * SR)], .002, .2); dub = lub * .6
hb = np.zeros(N, np.float32); t_ = S11 + 50
while t_ < S11 + 134.4:
    f = (t_ - (S11 + 50)) / 84.4; bpm = 58 + 70 * f ** 1.6; g = .35 + .5 * f
    put(hb, lub * g, t_); put(hb, dub * g, t_ + .28 * 60 / max(bpm, 60) + .05); t_ += 60 / bpm
strg += hb * np.float32(1.6)
strg *= np.power(np.float32(10), ctl([(0, 0), (S11 + 18, 0), (S11 + 30, 4), (S11 + 134.4, 6), (S11 + 134.6, 0), (END, 0)]) / 20)   # the fear builds
put(mus, fio(lov[int(2 * SR):int(22 * SR)], .6, 8.0) * LV * np.float32(10 ** (-30 / 20)), S11 + 137.6)   # "I drink to thee": the theme
chord(VLN, [76], S11 + 150, END - 1, .1, 4.0, 6.0)                                        # one held note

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
sf.write('/tmp/e19.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e19.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e19-times.json', 'w'))
print('wrote', OUT)
