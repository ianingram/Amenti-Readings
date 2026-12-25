# R&J III.2 · 25 Dec 2026 · Juliet's chamber: "Gallop apace", the Nurse's news — the whole scene baked into one track.
# Voices: the archive's own takes for every line (fetch_voice.js, cache only; all 41 pieces checked by transcription).
# Juliet and the Nurse in the same small stone chamber, one sound stage throughout. Under them:
#   "Gallop apace"   the storm passing outside (last drips, thunder going away), swifts and evening birds at the window;
#                    the lovers' theme (score-lovers, written for this production) rising with her impatience
#   the Nurse        her steps on the stair, the door, the rope ladder thrown down; the theme breaks off mid-phrase
#   "he's dead"      a low string tremolo, uneasy, no tune; the passing bell very far off
#   "banished"       one sharp chord, then slow cellos darkening through "O serpent heart", softening at "my husband"
#   "banished" again one held violin note
#   the ring         the lovers' theme once more, quiet, fading; the Nurse's steps going
# VSCO 2 CE strings (CC0). Every effect well back from the mic. usage: ep13-build.py <voice dir> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
SR = 44100; rng = np.random.default_rng(1302)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; E12 = '/tmp/e12src/'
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
LAT, GAP, LEAD = .12, .02, 6.0
EXTRA = {1: .5, 2: 1.5, 3: 1.2, 4: 2.5, 6: .3, 7: 1.0, 9: .4, 16: .5, 17: 1.2, 18: .4, 19: .6, 22: .3, 23: .5, 25: .4, 27: .4, 28: 1.0, 29: 8.0}
T, E_, Y, KIND = {}, {}, {}, {}
t = LEAD
for c in cues:
    n = c['n']; T[n] = t; t += LAT; parts = []
    for ch in c['chunks']:
        y = dec(os.path.join(VD, 'voice', ch['file'])); parts.append((t, y)); t += len(y) / SR / ch.get('rate', 1) + ch.get('rest', .3)
    Y[n] = parts; KIND[n] = 'narr' if c['role'] == 'Stage directions' else 'char'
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
LOUD = {9: 1.5, 12: 1.0, 20: 1.0, 22: 1.0, 14: -.5}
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

# ── 4. the room and the evening ───────────────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
room = tilex(lp(dec(S13 + 'chamber.mp3'), 6000), N); room /= np.float32(rms(room[::50]) + 1e-9)
amb += room * np.float32(10 ** (-44 / 20))
drips = tilex(far(lp(np.r_[dec(E12 + 'b1290.mp3'), dec(E12 + 'b1289.mp3')], 6500), 6000, .35, .7), N); drips /= np.float32(rms(drips[::50]) + 1e-9)
amb += drips * np.power(np.float32(10), ctl([(0, -36), (T[3], -40), (T[3] + 60, -48), (T[4], -60), (END, -80)]) / 20)
TH = [far(dec(E12 + 'b%s.mp3' % k), 1500, .55, 1.8) for k in ('3113', '3114')]
put(amb, TH[0], 1.5, 10 ** (-36 / 20)); put(amb, TH[1], T[3] + 35, 10 ** (-41 / 20))
birds = far(lp(dec(S13 + 'birds_dusk_1.mp3'), 7000), 6000, .4, .9)
for k, s in enumerate((T[3] + 18, T[3] + 52, T[3] + 85)):
    if s < T[4] - 3: put(amb, fio(birds, 1.0, 2.0), s, 10 ** ((-37 - 2 * k) / 20))
steps = far(dec(S13 + 'steps_stone--dracula.mp3'), 3200, .4, .7)
put(amb, fio(steps[:int(3.2 * SR)], .3, 1.0), T[4] - 1.2, 10 ** (-33 / 20))
put(amb, far(dec(S13 + 'door_open.mp3'), 4000, .3, .6), T[4] + 1.6, 10 ** (-32 / 20))
for k, f in enumerate(('rope_1', 'rope_3')): put(amb, far(dec(S13 + f + '.mp3'), 5000, .25, .5), T[7] + .15 + k * .25, 10 ** (-30 / 20))
bell = far(dec(S13 + 'passing-bell.mp3'), 2200, .6, 2.0)
put(amb, bell, E_[9] + .2, 10 ** (-44 / 20)); put(amb, bell, T[25] + 1.0, 10 ** (-45 / 20))
put(amb, fio(steps[int(3.5 * SR):], .3, 2.0), E_[28] + .5, 10 ** (-35 / 20))
put(amb, far(dec(S13 + 'door_close--dracula.mp3'), 3500, .35, .6), E_[28] + 3.2, 10 ** (-36 / 20))

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
lov = dec(S13 + 'score-lovers.mp3'); lov = tilex(lov, int((T[4] - T[3] + 6) * SR), 2.0)
lovl = lov[:at(T[4] + .8) - at(T[3] - 2.0)]; lovl = fio(lovl, 3.0, .35)                 # breaks off mid-phrase
k_ = np.linspace(0, 1, len(lovl)) ** 1.5; lovl = lovl * (10 ** ((-34 + 9 * k_) / 20)).astype(np.float32)   # rising with her
mus = np.zeros(N, np.float32); put(mus, lovl / np.float32(rms(lov) + 1e-9), T[3] - 2.0)
# "he's dead": a low tremolo, unresolved (A, C, E-flat, F-sharp: a diminished chord), swelling and sinking
chord(VCT, [45, 51], T[9] - .3, T[17], .32, 1.5, .4); chord(VLT, [60, 66], T[10], T[17], .22, 2.5, .4)
# "Tybalt is gone, and Romeo banished": one sharp chord, then slow cellos darkening, softening at "my husband"
for m in (38, 50, 57, 62, 65): put(strg, tone(VCS if m < 55 else VLN, m, 1.6, .01, 1.2), T[17] + .05, .32)
chord(VC, [38, 45, 50], T[18], T[20], .36); chord(VC, [34, 41, 50], T[20], T[22], .38)        # D minor, B-flat
chord(VC, [31, 43, 46], T[22], T[24], .34); chord(VC, [33, 45, 49], T[24] - .5, T[25], .3)     # G minor, A
chord(VC, [41, 48, 53], T[25], T[26], .26)                                                      # F: softer
chord(VLN, [69], T[26] + .4, E_[26] + 1.0, .16, 3.0, 2.5)                                       # "banished": one held note
lend = lov[:int(14 * SR)]; lend = fio(lend, 2.0, 7.0)
put(mus, lend / np.float32(rms(lov) + 1e-9) * np.float32(10 ** (-31 / 20) * .9), T[28] + .5)    # the ring: the theme, quiet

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
sf.write('/tmp/e13.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e13.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e13-times.json', 'w'))
print('wrote', OUT)
