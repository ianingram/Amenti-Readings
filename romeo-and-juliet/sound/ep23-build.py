# R&J V.2 · 25 Dec 2026 · Friar Lawrence's cell at night: Friar John brings the letter back undelivered. The whole scene baked
# into one track. Voices: the archive's own takes (transcription-checked) and the recorded cue 6 (Friar John's tale).
#   night           the cell, crickets in the friary garden, an owl; knocking and "Brother, ho!" at the door
#   the plague      a low cold drone under the sealed house; the letter given back: a single high note
#   "Unhappy fortune!"   urgent cello tremolo; "Get me an iron crow": iron clanking
#   the end         "Now must I to the monument alone": the tremolo carried on; hurried steps; the church bell far off,
#                   leading into the tomb
# VSCO 2 CE strings (CC0); BigSoundBank (CC0). usage: ep23-build.py <voice dir> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
ROMEO = {int(k): v for k, v in json.load(open(sys.argv[4])).items()} if len(sys.argv) > 4 else {}   # the new Romeo's takes, by cue
SR = 44100; rng = np.random.default_rng(2312)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S23 = '/tmp/e23src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e23rec', exist_ok=True)
def rec(url):
    f = '/tmp/e23rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 7.0, .05
EXTRA = {1: .8, 2: 1.6, 3: .8, 4: .8, 5: .4, 6: .6, 7: .3, 8: .6, 9: .4, 10: .3, 11: 1.0, 12: .6, 13: 9.0}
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
LOUD = {3: 1.0, 9: .5}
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
    import re as _re
    txt = _re.sub(r'\s*\n+\s*', ' ', next(q['text'] for q in json.load(open('/home/claude/Amenti-Readings/romeo-and-juliet/ep23.json'))['cues'] if q['n'] == n))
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

# ── 4. the cell at night ──────────────────────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
room = lvl(tilex(lp(dec(S23 + 'cell.mp3'), 6000), N)); amb += room * np.float32(10 ** (-46 / 20))
night = lvl(tilex(far(lp(dec(S23 + 'garden-night.mp3'), 7000), 6000, .3, .6), N)); amb += night * np.float32(10 ** (-44 / 20))
owl = far(dec(S23 + 'owl.mp3'), 3500, .45, 1.0)
for s_, db in ((2.0, -41), (T[8] + 2, -45), (T[12] + 6, -44)): put(amb, owl, s_, 10 ** (db / 20))
kn = dec(S23 + 'knock.mp3'); kn = kn[int(.1 * SR):int(1.05 * SR)]
for j in range(3): put(amb, lp(kn[int(.06 * SR):int(.3 * SR)], 3000), T[2] + 1.0 + j * .25, 10 ** (-27 / 20))
for j in range(3): put(amb, lp(kn[int(.06 * SR):int(.3 * SR)], 3000), E_[3] + .3 + j * .22, 10 ** (-26 / 20))
steps = far(dec(S23 + 'steps_stone--dracula.mp3'), 3200, .35, .6)
put(amb, fio(steps[:int(2.2 * SR)], .2, .8), T[4], 10 ** (-36 / 20))
put(amb, far(dec(S23 + 'creak_7.mp3'), 4000, .3, .5), T[4] + 2.0, 10 ** (-35 / 20)); put(amb, far(dec(S23 + 'door_open.mp3'), 4000, .3, .6), T[4] + 2.3, 10 ** (-33 / 20))
iron = far(dec(S23 + 'b0234.mp3'), 3500, .35, .7)                              # an iron bar (BSB 0234)
put(amb, fio(iron[:int(1.2 * SR)], .01, .5), word_at(9, 'Get me an iron crow') + 1.5, 10 ** (-44 / 20))
put(amb, fio(steps[int(2.2 * SR):int(4.6 * SR)], .2, .8), T[11], 10 ** (-38 / 20)); put(amb, far(dec(S23 + 'door_close--dracula.mp3'), 3500, .4, .8), T[11] + 1.4, 10 ** (-37 / 20))
put(amb, fio(iron[:int(1.2 * SR)], .01, .5), T[13] + .2, 10 ** (-45 / 20))
put(amb, fio(steps, .1, 1.5) * np.linspace(1, .3, len(steps)).astype(np.float32), T[13] + 1.0, 10 ** (-36 / 20))   # hurrying out
bell = far(dec(S23 + 'church_one.mp3'), 2200, .6, 2.4)
for j in range(3): put(amb, bell, T[13] + 3.0 + j * 3.0, 10 ** ((-39 - j) / 20))
amb = (np.tanh(amb / .05) * .05).astype(np.float32)

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
mus = np.zeros(N, np.float32)
chord(VC, [33, 39], T[6], E_[6] + 1, .16, 3.0, 2.0)                                       # the plague, the sealed house
chord(VLN, [81], T[8] + .5, E_[8] + 1, .07, 2.0, 2.0)                                      # the letter given back
chord(VCT, [33, 39, 45], T[9], T[11] + 1, .22, .4, 2.0)                                    # "Unhappy fortune!"
chord(VCT, [33, 39], T[12], END - 1, .2, 2.0, 5.0); chord(VLT, [76, 82], word_at(12, 'Poor living corse'), END - 1, .07, 3.0, 5.0)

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
sf.write('/tmp/e23.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e23.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e23-times.json', 'w'))
print('wrote', OUT)
