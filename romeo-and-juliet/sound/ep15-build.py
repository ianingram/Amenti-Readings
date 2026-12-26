# R&J III.4 · 25 Dec 2026 · Capulet's hall, late on the Monday night: Juliet's marriage to Paris is set for Thursday.
# The whole scene baked into one track. Voices: the archive's own takes (fetch_voice.js, cache only; transcription-checked).
#   the hall        a low fire, rain dripping from the eaves after the day's storm, a dog far off; a house in mourning
#   Tybalt          a hollow low D in the cellos, a soft minor chord on "we were born to die"
#   "a desperate tender"   a stately wedding tune begins, in a minor key, so it sounds hollow
#   "Monday! Ha, ha!"      the fire flares; "a Thursday let it be": the tune swells
#   "Light to my chamber, ho!"   the tune trails off; a servant's steps, a door, the church bell striking the late hour far off,
#                   a low dread note carried on toward III.5's dawn
# VSCO 2 CE strings (CC0); BigSoundBank (CC0). usage: ep15-build.py <voice dir> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
SR = 44100; rng = np.random.default_rng(1504)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S15 = '/tmp/e15src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e15rec', exist_ok=True)
def rec(url):
    f = '/tmp/e15rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 6.0, .05
EXTRA = {1: .6, 2: 1.4, 3: .5, 4: .4, 5: .9, 6: .15, 7: .35, 8: .4, 9: .5, 10: .8, 11: 10.0}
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

# ── 2. the voices: a high dark hall ───────────────────────────────────────────────────────────────────────
REF = -21.0
LOUD = {8: 1.0, 10: .5}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(NC, np.float32)
n_ir = int(.6 * SR); IR = (rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / (n_ir / 6))).astype(np.float32); IR /= np.sqrt(np.sum(IR ** 2))
for n, parts in Y.items():
    whole = np.concatenate([p[1] for p in parts]); g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 100), 7800); L_, R_ = y.copy(), y.copy()
            for d, gg in ((.009, .17), (.021, .12), (.038, .07)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 30:] += gg * y[:-k - 30]
            tail = sg.oaconvolve(y, IR)[:len(y)].astype(np.float32) * .07; L_ += tail; R_ += tail
        else: L_, R_ = y, y
        put(VL, L_, s); put(VR, R_, s); speech[int(s * CR):int((s + len(y) / SR) * CR) + 1] = 1
spc = np.clip(np.convolve(speech, np.ones(30) / 30, 'same') * 1.4, 0, 1).astype(np.float32)
duck = lambda db: np.repeat(np.power(np.float32(10), -db * spc / 20).astype(np.float32), 441)[:N]
def word_at(n, words):                                           # time of a phrase inside a spoken cue, by its place in the text
    txt = ' '.join(ch['text'] for ch in next(c for c in cues if c['n'] == n)['chunks']).replace('\n', ' ')
    i = txt.find(words); f = i / max(1, len(txt)); return T[n] + LAT + f * (E_[n] - T[n] - LAT)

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

# ── 4. the hall after midnight ────────────────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
room = lvl(tilex(lp(dec(S15 + 'chamber.mp3'), 5000), N)); amb += room * np.float32(10 ** (-48 / 20))
fire = dec(S15 + 'b2855.mp3'); fire = lvl(tilex(far(fire, 5500, .3, .7), N))
FL = word_at(8, 'Ha, ha')
amb += fire * np.power(np.float32(10), ctl([(0, -41), (FL - .2, -41), (FL + .4, -35), (FL + 3.5, -40), (END - 8, -42), (END, -46)]) / 20)  # the fire flares at his laugh
drip = lvl(tilex(far(np.r_[dec(S15 + 'b1290.mp3'), dec(S15 + 'b1289.mp3')], 4200, .35, .8), N)); drip = np.tanh(drip / 2.5) * np.float32(2.5)   # no splashes
amb += drip * np.power(np.float32(10), ctl([(0, -42), (T[6], -45), (END, -47)]) / 20)       # rain from the eaves, thinning
rain = lvl(tilex(far(lp(dec(S15 + 'b1019.mp3'), 2500), 2000, .3, .8), N)); amb += rain * np.power(np.float32(10), ctl([(0, -50), (T[5], -56), (END, -60)]) / 20)
dog = far(dec(S15 + 'b2353.mp3')[:int(5 * SR)], 2500, .55, 1.5)
for s_, db in ((T[4] + 2.0, -46), (T[9] + 1.0, -48)): put(amb, fio(dog, .1, 1.5), s_, 10 ** (db / 20))
steps = far(dec(S15 + 'steps_stone--dracula.mp3'), 3000, .4, .8)
LT = word_at(10, 'Light to my chamber')
put(amb, fio(steps[:int(3.0 * SR)], .4, 1.0), word_at(10, 'Farewell, my lord') - .5, 10 ** (-38 / 20))   # Paris goes out
put(amb, far(dec(S15 + 'door_close--dracula.mp3'), 3000, .45, .9), word_at(10, 'Farewell, my lord') + 2.0, 10 ** (-38 / 20))
put(amb, fio(steps[int(3.0 * SR):], .3, 1.2), LT + 1.8, 10 ** (-37 / 20))      # a servant comes with a light
put(amb, far(dec(S15 + 'creak_7.mp3'), 3500, .4, .7), E_[10] + .4, 10 ** (-38 / 20))
bell = far(dec(S15 + 'church_one.mp3'), 2200, .6, 2.4)
BL = E_[10] + 2.2
for j in range(3): put(amb, bell, BL + j * 2.9, 10 ** ((-36 - j * .5) / 20))   # the late hour, far off

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
VLA = bank(VS + 'Viola Section/susvib/*_v1*.wav', r'susvib_([A-G]#?)(\d)_v1') or VLN
chord(VC, [38, 45], 1.0, T[3] + 4, .24, 3.5, 3.0)                              # the hall: a hollow low D and A
chord(VC, [38, 45, 50, 53], word_at(3, 'Look you') - .5, E_[3] + 1.5, .26, 3.0, 3.5)   # Tybalt: a soft D minor
chord(VC, [38], E_[3], T[6] + 3, .2, 2.0, 3.0)
# the wedding tune: a stately pavane in D minor, two half notes a bar, violins over cellos
BEAT = 60 / 64; BAR = 4 * BEAT
PH = [((38, 45, 53), (69, 74)), ((43, 50, 58), (70, 74)), ((36, 43, 52), (76, 72)), ((41, 48, 57), (77, None)),
      ((34, 41, 50), (74, 77)), ((43, 50, 55), (79, 70)), ((33, 45, 49), (73, 76)), ((38, 45, 50), (74, None))]
W0 = word_at(6, 'desperate tender') + .8; W1 = E_[9] + 1.0; SW = word_at(8, 'A Thursday let it be')
t_ = W0; b = 0
while t_ < W1 - 1:
    lo, mel = PH[b % 8]; first = b < 8
    g = .2 if first else .3                                         # the first phrase timid, then fuller
    if t_ >= SW: g = .34
    chord(VC, list(lo), t_, t_ + BAR - .1, g * 1.05, .5 if b else 2.5, 1.2)
    for k, m in enumerate(mel):
        if m is None: continue
        d = BAR / 2 if mel[1] is not None or k else BAR
        if mel[1] is None: d = BAR
        put(strg, tone(VLN, m, d + .6, .25, .8), t_ + k * BAR / 2, g * (.55 if first else .75))
        if t_ >= SW: put(strg, tone(VLA, m - 12, d + .6, .25, .8), t_ + k * BAR / 2, g * .35)   # the swell: violas double below
    t_ += BAR; b += 1
TE = t_
chord(VLN, [74], TE - .2, LT, .12, 1.0, 3.0)                    # the tune trails off to a single held D
chord(VCT, [38, 44], LT - 1.0, END - 1, .16, 3.0, 5.0)          # dread: a low tremolo, D against A-flat, carried to the end
chord(VC, [26 + 12], BL - 1, END - 1, .18, 2.5, 6.0)
mus = np.zeros(N, np.float32)
amb = (np.tanh(amb / .05) * .05).astype(np.float32)                   # nothing in the room jumps out at the mic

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
sf.write('/tmp/e15.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e15.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e15-times.json', 'w'))
print('wrote', OUT)
