# R&J IV.5 · 25 Dec 2026 · Juliet found as if dead; the wedding turns to a funeral; Peter and the musicians.
# The whole scene baked into one track. Voices: the archive's own takes (transcription-checked) and the recorded cue 16.
#   dawn            birds at the window; the County's musicians still playing the bright pavane down in the courtyard,
#                   faint, as the Nurse teases the sleeper — it stops dead at "Alas, alas! Help, help!"
#   the discovery   a string sting; then slow low strings in D minor under the lamentations, swelling through the chorus of woe
#   the Friar       "Peace, ho, for shame": the strings settle; a soft high violin over a low drone
#   "Our instruments to melancholy bells"   the passing bell begins to toll and goes on as they go out
#   Peter and the musicians   no score; a musician idly plucking his lute; they go in to dinner; the bell far off
# VSCO 2 CE strings (CC0); FreePats guitar as the lute (CC0); this production's passing bell. usage: ep21-build.py <voice dir> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
ROMEO = {int(k): v for k, v in json.load(open(sys.argv[4])).items()} if len(sys.argv) > 4 else {}   # the new Romeo's takes, by cue
SR = 44100; rng = np.random.default_rng(2110)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S21 = '/tmp/e21src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e21rec', exist_ok=True)
def rec(url):
    f = '/tmp/e21rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 6.0, .05
EXTRA = {1: .6, 2: .8, 3: .6, 4: .2, 9: .4, 10: .6, 14: .4, 15: .3, 16: .4, 17: 1.0, 18: 1.0, 20: .5, 21: .3, 22: .3, 23: .3, 24: .3, 25: .8,
         26: .8, 27: .6, 28: .6, 29: 2.5, 33: .6, 34: .6, 40: .2, 54: .4, 55: .6, 58: 10.0}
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

# ── 2. the voices: the great hall ───────────────────────────────────────────────────────────────────
REF = -21.0
LOUD = {3: .5, 6: 1.0, 15: 1.0, 23: .5}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(NC, np.float32)
n_ir = int(.6 * SR); IR = (rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / (n_ir / 7))).astype(np.float32); IR /= np.sqrt(np.sum(IR ** 2))
for n, parts in Y.items():
    whole = np.concatenate([p[1] for p in parts]); g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 100), 7800); L_, R_ = y.copy(), y.copy()
            for d, gg in ((.009, .17), (.021, .12), (.038, .07)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 30:] += gg * y[:-k - 30]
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

# ── 4. the chamber at dawn, the hall, the bell ────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
def word_at(n, words):
    c = next(c for c in cues if c['n'] == n); txt = ' '.join(ch['text'] for ch in c['chunks']).replace('\n', ' ')
    i = txt.find(words); assert i >= 0, (n, words); f = i / max(1, len(txt)); return T[n] + LAT + f * (E_[n] - T[n] - LAT)
ALAS = word_at(3, 'Alas, alas!')
room = lvl(tilex(lp(dec(S21 + 'chamber.mp3'), 5000), N)); amb += room * np.float32(10 ** (-47 / 20))
birds = lvl(tilex(far(dec(S21 + 'dawn.mp3'), 5000, .3, .7), N))
amb += birds * np.power(np.float32(10), ctl([(0, -44), (ALAS, -45), (ALAS + 4, -52), (T[30], -50), (END, -50)]) / 20)
steps = far(dec(S21 + 'steps_stone--dracula.mp3'), 3000, .4, .8); dopen = far(dec(S21 + 'door_open.mp3'), 3800, .35, .8); dshut = far(dec(S21 + 'door_close--dracula.mp3'), 3500, .4, .9)
put(amb, fio(steps[:int(2.0 * SR)], .2, .6), T[2] - .2, 10 ** (-41 / 20))
put(amb, fio(steps[int(2.2 * SR):int(4.4 * SR)], .1, .5), T[4] - .1, 10 ** (-38 / 20))         # Lady Capulet runs in
put(amb, fio(steps[int(4.4 * SR):], .1, .6), T[10] - .2, 10 ** (-38 / 20))                     # Capulet
put(amb, dopen, T[18] - .2, 10 ** (-37 / 20)); put(amb, fio(steps[:int(2.5 * SR)], .2, .8), T[18] + .6, 10 ** (-40 / 20))
put(amb, fio(steps[int(2.0 * SR):int(5.0 * SR)], .2, 1.0), T[29] + .2, 10 ** (-40 / 20)); put(amb, dshut, T[29] + 2.8, 10 ** (-38 / 20))
put(amb, fio(steps[:int(2.0 * SR)], .2, .6), T[33], 10 ** (-41 / 20)); put(amb, fio(steps[int(2.2 * SR):int(4.4 * SR)], .2, .6), T[34], 10 ** (-41 / 20))
put(amb, fio(steps[:int(2.0 * SR)], .2, .6), T[55], 10 ** (-41 / 20))
put(amb, fio(steps[int(2.0 * SR):int(5.0 * SR)], .2, 1.0), T[58] + .2, 10 ** (-41 / 20)); put(amb, dopen, T[58] + 2.0, 10 ** (-40 / 20))
kit = lvl(far(dec(S21 + 'b1192.mp3'), 3000, .5, 1.4)); put(amb, fio(kit[:int(9 * SR)], 1.0, 3.0), T[58] + 3.0, 10 ** (-49 / 20))   # dinner, through the door
pb = far(dec(S21 + 'passing-bell.mp3'), 2400, .6, 2.5)
BL = word_at(27, 'melancholy bells') - .5; t_ = BL; k = 0
while t_ < T[30] + 6:
    put(amb, pb, t_, 10 ** ((-36 - max(0, t_ - T[29]) * .4) / 20)); t_ += 5.5; k += 1      # the passing bell, tolling
put(amb, pb, END - 9, 10 ** (-44 / 20))
amb = (np.tanh(amb / .05) * .05).astype(np.float32)

VLA = bank(VS + 'Viola Section/susvib/*_v1*.wav', r'susvib_([A-G]#?)(\d)_v1') or VLN
# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
mus = np.zeros(N, np.float32)
FL = bank('/tmp/vsco/Woodwinds/Flute/susNV/*_v1_1.wav', r'susNV_([A-G]#?)(\d)_v1')
GT = {}
for f in glob.glob('/tmp/fpg/SpanishClassicalGuitar-SFZ-20190618/samples/*.wav'):
    m = re.match(r'([A-G]#?)(\d)\.wav', f.split('/')[-1])
    if m: GT[12 * (int(m.group(2)) + 1) + NOTE[m.group(1)]] = f
band = np.zeros(N, np.float32)
BEAT = 60 / 84; BAR = 4 * BEAT                                                           # the pavane, lighter: a street serenade
PH = [((50, 57, 62, 66), (69, 74)), ((55, 59, 62, 67), (71, 74)), ((57, 61, 64, 69), (76, 73)), ((50, 57, 62, 66), (74, None)),
      ((55, 59, 62, 67), (74, 79)), ((52, 59, 64, 67), (78, 76)), ((57, 61, 64, 69), (73, 76)), ((50, 57, 62, 66), (74, None))]
M0 = 0.0; t_ = M0; b = 0
while t_ < ALAS:                                                                         # the musicians in the courtyard, faint
    lo, mel = PH[b % 8]
    for k in range(4):
        for j, m in enumerate(lo): put(band, fio(tone(GT, m, 1.4, .002, .6), .002, .5) * .22, t_ + k * BEAT + j * .045)
    for k, m in enumerate(mel):
        if m is None: continue
        d = BAR if mel[1] is None else BAR / 2; put(band, tone(FL, m, d + .3, .06, .4) * .3, t_ + k * BAR / 2)
    t_ += BAR; b += 1
band *= np.power(np.float32(10), ctl([(0, 0), (ALAS - .05, 0), (ALAS + .25, -80), (END, -80)]) / 20)      # stops dead
band = far(lp(band, 1400), 1400, .45, 1.2) * np.float32(10 ** (-37 / 20) * 6)
mus += band
for m in (38, 44, 50, 57, 63): put(strg, tone(VCS if m < 55 else VLN, m, 2.2, .01, 1.6), ALAS + .05, .26)   # the sting
G = [(T[9], T[11], [38, 45, 50, 53]), (T[11], T[14], [34, 41, 50, 53]), (T[14], T[17], [31, 43, 50, 55]), (T[17], T[18] + 2, [33, 45, 49, 52])]
for a, b_, ch in G: chord(VC, ch, a, b_, .22, 2.5, 3.0)                                  # the lamentations: slow D minor
W1 = T[22]; W2 = T[26]                                                                    # the chorus of woe, swelling
seq = [[38, 45, 50, 53], [34, 41, 50, 53], [31, 43, 50, 55], [33, 45, 49, 52]]; t_ = T[20]; i = 0
while t_ < W2 - 1:
    dur = 7.0; g = .2 + .12 * max(0, min(1, (t_ - W1) / (W2 - W1)))
    chord(VC, seq[i % 4], t_, t_ + dur, g, 2.5, 2.5); chord(VLA, [m + 12 for m in seq[i % 4][1:]], t_, t_ + dur, g * .6, 2.5, 2.5)
    t_ += dur; i += 1
chord(VC, [38], T[26] + .5, T[28], .16, 4.0, 3.0); chord(VLN, [74, 81], T[26] + 6, T[27], .07, 5.0, 4.0)   # the Friar: calm
chord(VC, [38, 45], T[27], T[30], .18, 3.0, 4.0)
for s_, ns in ((T[30] + 2.0, (57, 62, 66)), (T[31] + 5.0, (55, 59, 62)), (T[37] + 2.5, (57, 61, 64))):   # a musician idly plucks his lute
    for j, m in enumerate(ns): put(mus, far(fio(tone(GT, m, 1.6, .002, .8), .002, .6), 3500, .3, .7) * np.float32(.08), s_ + j * .22)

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
sf.write('/tmp/e21.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e21.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e21-times.json', 'w'))
print('wrote', OUT)
