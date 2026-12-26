# R&J IV.1 · 25 Dec 2026 · Friar Lawrence's cell: Paris, then Juliet — the potion. The whole scene baked into one track.
# Voices: the archive's own takes (fetch_voice.js, cache only; all 52 pieces transcription-checked).
#   the cell        morning: the friary bell, birds in the garden through the high window, a cock far off
#   Paris           III.4's hollow wedding pavane, faint, as he talks of Thursday
#   Juliet comes    the door and her steps; the sparring with Paris over silence; Paris goes, the door
#   "O shut the door"   the door shut; low cellos under her despair; strings tighten under "bid me leap"
#   "I do spy a kind of hope"   a few notes of the lovers' theme
#   the potion      high tremolo violins over a low cello pedal; darker at "that same ancient vault"; the lovers' theme
#                   returns at "Shall Romeo bear thee hence to Mantua"
#   "Give me, give me!"   a sting; her farewell on the theme; the friary bell
# VSCO 2 CE strings (CC0); score-lovers (this production's); BigSoundBank (CC0). usage: ep17-build.py <voice dir> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
ROMEO = {int(k): v for k, v in json.load(open(sys.argv[4])).items()} if len(sys.argv) > 4 else {}   # the new Romeo's takes, by cue
SR = 44100; rng = np.random.default_rng(1706)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S17 = '/tmp/e17src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e17rec', exist_ok=True)
def rec(url):
    f = '/tmp/e17rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 7.0, .05
EXTRA = {1: .8, 2: 1.0, 3: .8, 8: .2, 9: .5, 10: 1.2, 14: .3, 21: .2, 27: .3, 28: .3, 29: .4, 30: 1.6, 31: .5, 32: .4,
         33: .6, 34: .9, 35: .5, 36: .8, 37: .6, 38: .5, 39: 1.5, 40: 10.0}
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

# ── 2. the voices: the small stone cell ───────────────────────────────────────────────────────────────────
REF = -21.0
LOUD = {35: .5, 37: 1.0}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(NC, np.float32)
n_ir = int(.45 * SR); IR = (rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / (n_ir / 7))).astype(np.float32); IR /= np.sqrt(np.sum(IR ** 2))
for n, parts in Y.items():
    whole = np.concatenate([p[1] for p in parts]); g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 100), 7800); L_, R_ = y.copy(), y.copy()
            for d, gg in ((.007, .18), (.017, .12), (.031, .07)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 30:] += gg * y[:-k - 30]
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

# ── 4. the cell in the morning ────────────────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
room = lvl(tilex(lp(dec(S17 + 'cell.mp3'), 6000), N)); amb += room * np.float32(10 ** (-46 / 20))
birds = lvl(tilex(far(dec(S17 + 'dawn.mp3'), 5000, .3, .7), N))       # the friary garden through the high window
amb += birds * np.power(np.float32(10), ctl([(0, -44), (T[31], -45), (T[31] + 2, -52), (T[36], -56), (E_[36], -54), (T[39], -47), (END, -47)]) / 20)
bell = far(dec(S17 + 'church_one.mp3'), 2400, .55, 2.2)
for j in range(2): put(amb, bell, 1.0 + j * 3.0, 10 ** ((-36 - j) / 20))
put(amb, fio(far(dec(S17 + 'b0955.mp3')[:int(4.5 * SR)], 2600, .55, 1.6), .05, 1.0), T[4] + 3.0, 10 ** (-47 / 20))
steps = far(dec(S17 + 'steps_stone--dracula.mp3'), 3200, .35, .6)
dopen = far(dec(S17 + 'door_open.mp3'), 4000, .3, .6); dshut = far(dec(S17 + 'door_close--dracula.mp3'), 4000, .3, .6)
put(amb, dopen, T[10] - .3, 10 ** (-33 / 20)); put(amb, fio(steps[:int(2.2 * SR)], .2, .8), T[10] + .5, 10 ** (-35 / 20))   # Juliet comes in
put(amb, fio(steps[int(2.2 * SR):int(4.4 * SR)], .2, .8), T[30] - .2, 10 ** (-35 / 20)); put(amb, dshut, T[30] + 1.0, 10 ** (-35 / 20))   # Paris goes
put(amb, far(dec(S17 + 'creak_7.mp3'), 4000, .3, .5), E_[31] - 1.0, 10 ** (-36 / 20)); put(amb, dshut, E_[31] - .4, 10 ** (-32 / 20))   # "O shut the door"
put(amb, fio(steps[int(4.4 * SR):], .2, 1.0), T[36] + 3.0, 10 ** (-39 / 20))   # the Friar to his shelf
put(amb, dopen, T[40] + .3, 10 ** (-36 / 20)); put(amb, fio(steps[:int(2.5 * SR)], .2, 1.2), T[40] + 1.0, 10 ** (-38 / 20))
for j in range(3): put(amb, bell, E_[39] + 3.0 + j * 3.0, 10 ** ((-38 - j) / 20))
amb = (np.tanh(amb / .05) * .05).astype(np.float32)

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
VLA = bank(VS + 'Viola Section/susvib/*_v1*.wav', r'susvib_([A-G]#?)(\d)_v1') or VLN
lov = dec(S17 + 'score-lovers.mp3'); LV = np.float32(1 / (rms(lov) + 1e-9))
mus = np.zeros(N, np.float32)
BEAT = 60 / 64; BAR = 4 * BEAT                                                           # III.4's wedding pavane, far off
PH = [((38, 45, 53), (69, 74)), ((43, 50, 58), (70, 74)), ((36, 43, 52), (76, 72)), ((41, 48, 57), (77, None))]
t_ = T[5] + .5; b = 0
while t_ < E_[7]:
    lo, mel = PH[b % 4]
    for m in lo: put(strg, tone(VC, m, BAR + 1.2, .6 if b else 2.5, 1.2), t_, .1 / 3 ** .5)
    for k, m in enumerate(mel):
        if m is None: continue
        d = BAR if mel[1] is None else BAR / 2; put(strg, tone(VLN, m, d + .6, .3, .8), t_ + k * BAR / 2, .07)
    t_ += BAR; b += 1
chord(VC, [36, 43], T[31] + 1.0, T[33], .2, 3.0, 2.5)                                   # her despair: low cellos
chord(VC, [34, 41, 46], T[33], T[34], .22, 2.0, 2.0)
put(mus, fio(lov[int(4 * SR):int(14 * SR)], 2.0, 3.0) * LV * np.float32(10 ** (-35 / 20)), word_at(34, 'I do spy') + .5)   # "a kind of hope"
chord(VLT, [64, 70], T[35], E_[35], .14, 3.0, 2.0); chord(VCT, [40, 46], T[35] + 4, E_[35], .2, 3.0, 2.0)   # "bid me leap": tight
V0 = word_at(36, 'Take thou this vial'); VA = word_at(36, 'Thou shalt be borne'); RM = word_at(36, 'Shall Romeo bear thee')
chord(VC, [33], T[36], E_[36], .18, 4.0, 3.0)                                             # the potion: a low pedal
chord(VLT, [81, 88], V0, VA, .07, 4.0, 3.0)                                               # high, cold tremolo
chord(VCT, [33, 39], VA - 1, RM, .16, 3.0, 2.0)                                           # the vault: darker
put(mus, fio(lov[int(2 * SR):int(16 * SR)], 3.0, 4.0) * LV * np.float32(10 ** (-34 / 20)), RM - 1.0)   # Romeo, Mantua
for m in (45, 57, 64, 69): put(strg, tone(VLN if m > 55 else VCS, m, 1.6, .01, 1.2), T[37] + .05, .22)   # "Give me, give me!"
lp_ = tilex(lov, int((END - T[39] + 1) * SR), 2.0); put(mus, fio(lp_, 3.0, 8.0) * LV * np.float32(10 ** (-31 / 20)), T[39] - .5)   # her farewell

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
sf.write('/tmp/e17.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e17.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e17-times.json', 'w'))
print('wrote', OUT)
