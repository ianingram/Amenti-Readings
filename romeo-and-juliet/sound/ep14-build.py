# R&J III.3 · 25 Dec 2026 · Friar Laurence's cell: Romeo hears he is banished — the whole scene baked into one track.
# Voices: the archive's own takes (fetch_voice.js, cache only; transcription-checked) and the two recorded cues (38, 44).
# The Friar, Romeo and the Nurse in one small stone cell. Under them:
#   the cell        a candle, crickets in the friary garden, an owl far off; a low cello note, the dark of III.2's end
#   "banishment"    the single held violin note from Juliet's "banished" in III.2, then slow cellos under Romeo's despair
#   "Heaven is here where Juliet lives"   a few broken notes of the lovers' theme
#   the knocking    real knocks, louder and more urgent each time; strings tightening; Romeo scrambling, the Friar's steps,
#                   the bolt and the door; the Nurse comes in
#   the sword       a sharp string sting on the real draw; the blade sheathed again
#   the counsel     the lovers' theme returns, quietly hopeful, as the Friar lays out Mantua and the plan
#   the ring        the theme on its solo violin; "a joy past joy": it rises a little and fades; the friary bell far off
# VSCO 2 CE strings (CC0); score-lovers (this production's). usage: ep14-build.py <voice dir> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
SR = 44100; rng = np.random.default_rng(1403)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S14 = '/tmp/e14src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e14rec', exist_ok=True)
def rec(url):
    f = '/tmp/e14rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 5.0, .05
EXTRA = {1: .5, 2: 1.0, 3: .4, 4: 1.5, 9: .3, 13: .3, 21: .5, 22: .8, 24: .2, 25: .6, 27: .6, 28: .3, 29: .8, 31: .2, 33: .3, 34: 1.6,
         36: .3, 42: .2, 43: 1.4, 47: .5, 48: 1.6, 50: .5, 51: .6, 52: 9.0}
T, E_, Y, KIND = {}, {}, {}, {}
t = LEAD
for c in cues:
    n = c['n']; T[n] = t
    if c['kind'] == 'recorded':
        y = rec(c['audio']); Y[n] = [(t + REC_LAT, y)]; t += REC_LAT + len(y) / SR
    else:
        t += LAT; parts = []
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

# ── 2. the voices: one small stone chamber ─────────────────────────────────────────────────────────────────
REF = -21.0
LOUD = {9: 1.0, 11: .5, 12: 1.0, 26: 1.0, 30: 1.0, 32: 1.0, 44: 1.5}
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

# ── 4. the cell at night ──────────────────────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
room = tilex(lp(dec(S14 + 'cell.mp3'), 6000), N); room /= np.float32(rms(room[::50]) + 1e-9); amb += room * np.float32(10 ** (-45 / 20))
night = tilex(far(lp(dec(S14 + 'garden-night.mp3'), 7000), 6000, .3, .6), N); night /= np.float32(rms(night[::50]) + 1e-9)
amb += night * np.power(np.float32(10), ctl([(0, -42), (T[22], -42), (T[22] + .5, -50), (T[34] + 3, -50), (T[35], -43), (END, -43)]) / 20)  # the crickets hush at the knocking
owl = far(dec(S14 + 'owl.mp3'), 3500, .45, 1.0)
for s_, db in ((2.0, -40), (T[10] + 6, -43), (T[46], -42)): put(amb, owl, s_, 10 ** (db / 20))
kn = dec(S14 + 'knock.mp3'); kn = kn[int(.1 * SR):int(1.05 * SR)]
def knocks(s_, n_, db, gap=.24):
    for j in range(n_): put(amb, lp(kn[int(.06 * SR):int(.3 * SR)], 3000) * rng.uniform(.85, 1), s_ + j * gap, 10 ** (db / 20))
knocks(T[22] - .1, 3, -26); knocks(T[25] - .1, 4, -24, .2); knocks(T[27] - .1, 5, -22, .17); knocks(T[29] - .1, 6, -20, .15)
steps = far(dec(S14 + 'steps_stone--dracula.mp3'), 3200, .35, .6)
put(amb, fio(steps[:int(2.2 * SR)], .2, .8), T[24] + 2.0, 10 ** (-34 / 20))       # Romeo will not hide
put(amb, fio(steps[int(2.2 * SR):int(4.4 * SR)], .2, .8), E_[28] - 1.5, 10 ** (-33 / 20))  # into the study
put(amb, fio(steps[int(4.4 * SR):], .2, 1.0), T[30] - .2, 10 ** (-33 / 20))      # the Friar to the door
put(amb, far(dec(S14 + 'creak_7.mp3'), 4000, .3, .5), E_[33] + .1, 10 ** (-34 / 20))   # the bolt
put(amb, far(dec(S14 + 'door_open.mp3'), 4000, .3, .6), E_[33] + .5, 10 ** (-31 / 20))
put(amb, fio(steps[:int(2.5 * SR)], .2, .8), T[34] + .8, 10 ** (-33 / 20))       # the Nurse comes in
put(amb, dec(S14 + 'rj-sword-draw-a-v1.mp3')[:int(1.4 * SR)], T[43] + .05, 10 ** (-24 / 20))   # the draw
sh = dec(S14 + 'rj-sword-draw-b-v1.mp3')[::-1][int(.6 * SR):int(1.8 * SR)].copy()
put(amb, fio(sh, .05, .2), E_[45] + .2, 10 ** (-29 / 20))                        # back into the sheath
put(amb, fio(steps[:int(2.5 * SR)], .2, 1.2), T[48] + .3, 10 ** (-34 / 20))
put(amb, far(dec(S14 + 'door_close--dracula.mp3'), 3500, .35, .6), T[48] + 2.4, 10 ** (-34 / 20))
put(amb, far(dec(S14 + 'church_one.mp3'), 2600, .55, 2.0), E_[51] + 1.5, 10 ** (-37 / 20))  # the friary bell for the night office

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
lov = dec(S13 + 'score-lovers.mp3'); LV = np.float32(1 / (rms(lov) + 1e-9))
mus = np.zeros(N, np.float32)
chord(VC, [36], 1.0, T[8], .28, 3.0, 3.0)                                       # the cell: one low C
chord(VLN, [69], T[9] + .2, E_[9] + 1.5, .17, 2.5, 3.0)                          # "banishment": III.2's held note
chord(VC, [33, 40, 45], T[10], T[13], .34); chord(VC, [29, 36, 41], T[13] - .5, T[14], .3)
put(mus, fio(lov[int(4 * SR):int(13 * SR)], 1.5, 3.0) * LV * np.float32(10 ** (-34 / 20)), T[13] + 3.0)   # "Heaven is here"
chord(VC, [31, 38, 43], T[16], T[21], .3); chord(VC, [33, 40, 45], T[21], T[22], .3)
chord(VLT, [64, 70], T[22], T[34] + 1.5, .2, .4, 1.5); chord(VCT, [40, 46], T[25], T[34] + 1.5, .26, .3, 1.5)   # the knocking: tight
chord(VC, [33, 40], T[35], T[42], .26)
for m in (40, 52, 58, 64, 70): put(strg, tone(VCS if m < 55 else VLN, m, 1.4, .01, 1.0), T[43] + .1, .3)   # the sword: a sting
F44 = lambda f: T[44] + f * (E_[44] - T[44])                     # a point in the Friar's long speech (cue 44), by its text
R44 = F44(0.52)                                                   # "What, rouse thee, man! Thy Juliet is alive"
chord(VC, [36, 43, 48], T[44] + 1.5, R44, .28)                  # the chiding: cellos, steady
lp_ = tilex(lov, int((E_[45] - R44 + 4) * SR), 2.0); lp_ = fio(lp_, 5.0, 4.0) * np.linspace(.55, 1, len(lp_)).astype(np.float32)
put(mus, lp_ * LV * np.float32(10 ** (-32 / 20)), R44)          # the counsel: the theme returns, hopeful, through Mantua and the plan
put(mus, fio(lov[int(2 * SR):int(11 * SR)], 1.0, 3.0) * LV * np.float32(10 ** (-31 / 20)), T[47] + .3)   # the ring
lp2 = tilex(lov, int((E_[50] - T[50] + 2) * SR), 2.0); put(mus, fio(lp2, 3.0, 2.5) * LV * np.float32(10 ** (-33 / 20)), T[50])
put(mus, fio(lov[:int(16 * SR)], 1.5, 7.0) * LV * np.float32(10 ** (-27 / 20)), T[51] + 1.0)   # "a joy past joy"
mus = mus[:N]

# ── 6. the mix ────────────────────────────────────────────────────────────────────────────────────────────
def roomverb(x, wet=.25, tail=1.8):
    n_ = int(tail * SR); ir = (rng.standard_normal(n_) * np.exp(-np.arange(n_) / (n_ / 6))).astype(np.float32); ir /= np.sqrt(np.sum(ir ** 2))
    return (x + sg.oaconvolve(x, ir)[:len(x)].astype(np.float32) * wet).astype(np.float32)
strg = roomverb(strg, .3, 2.2) * np.float32(10 ** (-15 / 20))
mus = roomverb(mus, .15, 1.5)
bed = mus * duck(5); bed += strg * duck(4); bed += amb * duck(2)
bed *= np.power(np.float32(10), ctl([(0, -60), (2.0, 0), (END - 5, 0), (END, -60)]) / 20)
mix = np.stack([VL + bed * np.float32(.97), VR + bed * np.float32(1.03)], 1)
pk = np.abs(mix).max(); print('peak', round(float(pk), 3))
if pk > .93:
    a_ = np.abs(mix); over = a_ > .8; mix[over] = np.sign(mix[over]) * (.8 + np.tanh((a_[over] - .8) / .2) * .15)
sf.write('/tmp/e14.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e14.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e14-times.json', 'w'))
print('wrote', OUT)
