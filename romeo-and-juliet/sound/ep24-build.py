# R&J V.3 · 26 Dec 2026 · the churchyard and the Capulet monument: the end. The whole scene baked into one track.
# Voices: the archive's own takes (transcription-checked) and Romeo's nine lines in the new voice (Puck, boyish — voice-sampler
# sheet rj-romeo-v3.json, run 51899461376); the recorded cue 45.
#   the churchyard  night: crickets, an owl, the torch; a low dark pedal; Paris's flowers on one cello line
#   Romeo comes     steps, the mattock and iron, the tomb wrenched open; strings tightening; the fight with real blades, timpani;
#                   Paris falls; one low note
#   the vault       the voices move inside the stone; water dripping; the lovers' theme slow and low under "O my love, my wife",
#                   building — cut to silence at "Here's to my love!"; after "Thus with a kiss I die", one high violin note dying away
#   the Friar       lantern and stumbling; low tremolo; Juliet wakes: the theme on a single high violin; the Watch heard far off;
#                   after she falls, silence, then shouts
#   dawn            the Watch, the Prince's horses, the dawn birds grey and thin, the town crying out far off; sober strings under the
#                   Friar's long account
#   the end         "O brother Montague, give me thy hand": the lovers' theme rising in full under the families and the Prince's last
#                   words; the passing bell tolls; a long fade
# VSCO 2 CE strings and timpani (CC0); score-lovers (this production's); this production's sword clashes and draws; BigSoundBank (CC0).
# usage: ep24-build.py <voice dir> <out.mp3> <marks.json> <romeo.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
ROMEO = {int(k): v for k, v in json.load(open(sys.argv[4])).items()} if len(sys.argv) > 4 else {}   # the new Romeo's takes, by cue
SR = 44100; rng = np.random.default_rng(2413)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S24 = '/tmp/e24src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e24rec', exist_ok=True)
def rec(url):
    f = '/tmp/e24rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 7.0, .05
EXTRA = {1: .8, 2: 1.2, 3: .6, 6: .8, 7: .8, 8: 2.0, 9: .4, 10: .8, 11: 2.5, 12: .6, 14: .4, 15: .6, 16: 1.0, 17: .3, 18: 3.0, 19: .4,
         20: .4, 21: .6, 22: .3, 23: .3, 24: .2, 25: .2, 26: 7.0, 27: .2, 28: 1.0, 29: .4, 30: 1.2, 31: .4, 32: 2.0, 33: .6, 34: 2.5, 35: .2,
         36: 2.5, 37: .3, 38: 5.0, 39: 1.0, 50: .6, 52: .4, 53: .8, 55: 1.5, 56: .6, 57: 3.0, 58: .4, 59: 1.0, 60: .4, 61: .3, 62: 1.5, 63: .3, 64: 1.2,
         65: .4, 66: .3, 68: .3, 69: .5, 70: .2, 71: 1.0, 72: .3, 73: 5.0, 74: 1.0, 79: .6, 81: .6, 84: .6, 87: 1.5, 89: 1.2, 98: 1.0, 103: .6,
         106: .6, 111: .6, 112: .4, 113: .3, 114: .4, 115: .3, 116: 16.0}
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
        if not c.get('chunks'): T[n] = t; E_[n] = t; Y[n] = []; KIND[n] = 'narr'; continue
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

# ── 2. the voices: the churchyard, then inside the stone vault, then the churchyard at dawn ─────────────────
REF = -21.0
LOUD = {22: .5, 24: .5, 25: 1.0, 29: .5, 88: .5, 96: .5, 103: .5}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(NC, np.float32)
def mkir(sec, k):
    n_ = int(sec * SR); x = (rng.standard_normal(n_) * np.exp(-np.arange(n_) / (n_ / k))).astype(np.float32); return x / np.sqrt(np.sum(x ** 2))
IRO = mkir(.35, 8); IRV = mkir(1.6, 4)
VAULT = set(range(33, 74)) - {39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 59, 66, 67}
for n, parts in Y.items():
    if not parts: continue
    whole = np.concatenate([p[1] for p in parts]); g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 100), 7800); L_, R_ = y.copy(), y.copy()
            if n == 67: y = far(y, 3000, .4, 1.0); L_, R_ = y.copy(), y.copy()                       # the Watch, outside
            elif n in VAULT:
                for d, gg in ((.011, .16), (.027, .12), (.047, .08), (.071, .05)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 40:] += gg * y[:-k - 40]
                tail = sg.oaconvolve(y, IRV)[:len(y)].astype(np.float32) * .12; L_ += tail; R_ += tail
            else:
                for d, gg in ((.013, .10), (.034, .05)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 40:] += gg * y[:-k - 40]
                tail = sg.oaconvolve(y, IRO)[:len(y)].astype(np.float32) * .035; L_ += tail; R_ += tail
        else: L_, R_ = y, y
        put(VL, L_, s); put(VR, R_, s); speech[int(s * CR):int((s + len(y) / SR) * CR) + 1] = 1
spc = np.clip(np.convolve(speech, np.ones(30) / 30, 'same') * 1.4, 0, 1).astype(np.float32)
duck = lambda db: np.repeat(np.power(np.float32(10), -db * spc / 20).astype(np.float32), 441)[:N]
import re as _re
_TX = {q['n']: _re.sub(r'\s*\n+\s*', ' ', q['text']) for q in json.load(open('/home/claude/Amenti-Readings/romeo-and-juliet/ep24.json'))['cues']}
def word_at(n, words):
    txt = _TX[n]; i = txt.find(words); assert i >= 0, (n, words); f = i / max(1, len(txt)); return T[n] + LAT + f * (E_[n] - T[n] - LAT)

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

# ── 4. the churchyard, the vault, the dawn ────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
IN = T[33]; LEAVE = T[74]; DAWN = T[87]
night = lvl(tilex(far(lp(dec(S24 + 'garden-night.mp3'), 7000), 6000, .3, .6), N))
amb += night * np.power(np.float32(10), ctl([(0, -44), (IN - 1, -44), (IN + 3, -58), (T[73], -58), (LEAVE, -50), (DAWN, -52), (DAWN + 20, -66), (END, -70)]) / 20)
drip = lvl(tilex(far(np.r_[dec(S24 + 'b1290.mp3'), dec(S24 + 'b1289.mp3')], 3000, .55, 1.6), N)); drip = np.tanh(drip / 2.5) * np.float32(2.5)
amb += drip * np.power(np.float32(10), ctl([(0, -90), (IN, -90), (IN + 3, -52), (T[73] + 2, -52), (LEAVE, -90), (END, -90)]) / 20)
torch = lvl(tilex(far(dec(S24 + 'b3322.mp3'), 4000, .3, .6), N))
amb += torch * np.power(np.float32(10), ctl([(0, -56), (T[3], -52), (T[11], -49), (T[36], -52), (T[74], -48), (DAWN + 30, -56), (END, -62)]) / 20)
owl = far(dec(S24 + 'owl.mp3'), 3500, .45, 1.0)
for s_, db in ((2.0, -40), (T[9] - 2, -44), (T[40] + 1, -45)): put(amb, owl, s_, 10 ** (db / 20))
steps = far(dec(S24 + 'steps_stone--dracula.mp3'), 3000, .4, .8)
put(amb, fio(steps[:int(3.0 * SR)], .2, .8), T[2] - .2, 10 ** (-42 / 20)); put(amb, fio(steps[int(3 * SR):], .2, .8), T[11] - .3, 10 ** (-40 / 20))
iron = far(dec(S24 + 'b0234.mp3'), 3500, .35, .7)
put(amb, fio(iron[:int(1.2 * SR)], .01, .5), T[13] - .6, 10 ** (-42 / 20))
for j in range(3): put(amb, fio(iron[:int(.8 * SR)], .01, .3), T[18] + .2 + j * .8, 10 ** ((-36 - j) / 20))   # the tomb wrenched open
put(amb, far(lp(dec(S24 + 'door_open.mp3'), 900), 1500, .5, 1.4), T[18] + 2.4, 10 ** (-30 / 20))     # the stone door grinding
put(amb, far(dec(S24 + 'creak_7.mp3'), 3000, .4, .8), T[18] + 2.0, 10 ** (-34 / 20))
# the fight: real draws, real clashes cut short so nothing rings
def ldn(p): x = dec(p); return nrm(x)
TICK = []
for i_, ons in ((0, [.06, .21, .37, .5, .64, .99, 1.08, 1.51]), (1, [.06, .14, .55, .78, .99, 1.22, 1.44]), (2, [.03])):
    xx = ldn(S24 + 'rj-game-clash-%d-v1.mp3' % i_)
    for o in ons:
        y = xx[int(max(0, o - .01) * SR):int((o + .26) * SR)].copy(); f_ = int(.16 * SR); y[-f_:] *= np.linspace(1, 0, f_) ** 2.5
        for r_ in (.9, 1.0, 1.1): TICK.append(sg.resample_poly(y, 100, int(round(100 * r_))).astype(np.float32))
put(amb, far(ldn(S24 + 'rj-sword-draw-a-v1.mp3')[:int(1.1 * SR)], 6000, .25, .5), T[22] - .4, 10 ** (-30 / 20))   # Paris draws
put(amb, far(ldn(S24 + 'rj-sword-draw-b-v1.mp3')[:int(1.1 * SR)], 6000, .25, .5), T[25] + 1.0, 10 ** (-30 / 20))  # Romeo draws
F0, F1 = T[26] + .6, T[29] - .2; t_ = F0
while t_ < F1:
    put(amb, far(TICK[rng.integers(len(TICK))], 6000, .3, .6) * rng.uniform(.6, 1), t_, 10 ** (-31 / 20)); t_ += rng.choice([.18, .26, .34, .5, .7])
put(amb, far(ldn(S24 + 'b2452.mp3'), 3500, .35, .8), T[30] + .2, 10 ** (-36 / 20))      # Paris falls
# the Watch, the Prince, the town
riot = lvl(tilex(far(lp(np.r_[ldn(S24 + 'b2980.mp3'), ldn(S24 + 'b2982.mp3')], 1300), 1300, .5, 1.5), N))
amb += riot * np.power(np.float32(10), ctl([(0, -90), (T[59] - .5, -90), (T[59] + 1, -56), (T[62], -60), (T[66], -52), (T[74], -50), (T[89], -54), (T[91], -50), (T[93], -60), (T[103], -70), (END, -90)]) / 20)
for s_ in (T[74] - .5, T[81] - .3, T[84] - .3): put(amb, fio(steps, .1, 1.0), s_, 10 ** (-38 / 20))
put(amb, fio(far(ldn(S24 + 'horse_walk_up.mp3'), 3500, .35, .8), .5, 1.0), T[87] - 6.0, 10 ** (-36 / 20))
put(amb, far(ldn(S24 + 'horses_halt.mp3'), 3500, .35, .8), T[87] - .5, 10 ** (-38 / 20)); put(amb, far(ldn(S24 + 'horse_snort.mp3'), 3500, .35, .8), T[88] + 3, 10 ** (-44 / 20))
wake = lvl(tilex(far(dec(S24 + 'b1906.mp3'), 6000, .3, .8), N))
amb += wake * np.power(np.float32(10), ctl([(0, -90), (DAWN - 2, -90), (DAWN + 10, -52), (T[106], -55), (END, -50)]) / 20)   # a grey, thin dawn chorus
pb = far(dec(S24 + 'passing-bell.mp3'), 2400, .6, 2.6); t_ = T[112] + 2.0
while t_ < END - 4: put(amb, pb, t_, 10 ** (-40 / 20)); t_ += 7.0                       # the passing bell
amb = (np.tanh(amb / .05) * .05).astype(np.float32)

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
VLA = bank(VS + 'Viola Section/susvib/*_v1*.wav', r'susvib_([A-G]#?)(\d)_v1') or VLN
SOLO = bank(VS + 'Solo Violin/Arco Vib/*_p.wav', r'ArcoVib_([A-G]#?)(\d)_p', 0)
mus = np.zeros(N, np.float32)
lov = dec(S24 + 'score-lovers.mp3'); LV = np.float32(1 / (rms(lov) + 1e-9))
chord(VC, [38], 1.0, T[11], .16, 4.0, 3.0)                                                 # the churchyard: a dark pedal
for k, (m, d) in enumerate(((57, 3.0), (55, 2.0), (53, 2.0), (52, 4.0))): put(strg, tone(VC, m, d + 1.0, .4, 1.4), T[7] + 1.0 + sum(x[1] for x in ((57, 3.0), (55, 2.0), (53, 2.0), (52, 4.0))[:k]), .12)   # Paris's flowers
chord(VCT, [38, 44], T[11], T[20], .16, 2.0, 2.0); chord(VCT, [38, 44, 50], T[20], T[26], .2, 1.0, 1.0)
TP = [dec(f) for f in sorted(glob.glob('/tmp/vsco/Percussion/Timpani/Timpani1_Hit_v3_rr*_Sum.wav'))]
for s_ in (T[26] + .5, T[26] + 2.4, T[26] + 4.6, T[29] - .1): put(strg, TP[0] * .5, s_)
for m in (38, 44, 50, 57, 63): put(strg, tone(VCS if m < 55 else VLN, m, 1.6, .01, 1.2), T[26] + .5, .22)
chord(VC, [33], T[30] + .5, T[33], .16, 1.5, 3.0)                                         # Paris dies
HL = word_at(35, "Here’s to my love")
lpv = lp(tilex(lov, int((HL - T[33] + 1) * SR), 2.0), 1600); lpv = fio(lpv, 8.0, .25)
lpv *= np.repeat(np.power(np.float32(10), np.interp(np.arange(len(lpv) // 441 + 1) / CR, [0, (HL - T[33]) * .4, HL - T[33] - .2, HL - T[33]], [-8, 0, 3, -60]).astype(np.float32) / 20), 441)[:len(lpv)]
put(mus, lpv * LV * np.float32(10 ** (-34 / 20)), T[33])                                    # the vault: the theme, slow and low, building
chord(VC, [33, 40], T[35] + 3, HL, .14, 6.0, .2)
put(strg, tone(SOLO, 81, 9.0, 1.5, 6.0), E_[37] + .8, .12)                                  # "Thus with a kiss I die"
chord(VCT, [33, 39], T[39], T[57], .14, 3.0, 3.0)                                           # the Friar in the dark
for k, (m, d) in enumerate(((76, 2.5), (74, 1.5), (76, 1.5), (81, 4.0))): put(strg, tone(SOLO, m, d + 1.0, .4, 1.4), T[57] + .6 + sum(x[1] for x in ((76, 2.5), (74, 1.5), (76, 1.5), (81, 4.0))[:k]), .13)   # Juliet wakes
chord(VCT, [33, 39, 44], T[63], T[73], .16, 2.0, .5)
put(mus, fio(lp(lov[int(3 * SR):int(11 * SR)], 2500), 1.5, 3.0) * LV * np.float32(10 ** (-36 / 20)), T[63] + 1.0)
chord(VC, [38, 45], T[74] + 3, T[87], .14, 4.0, 3.0)                                        # the Watch
chord(VC, [36, 43], T[87], T[104], .15, 3.0, 3.0)
P = [[38, 45, 50, 53], [34, 41, 50, 53], [31, 43, 50, 55], [33, 45, 49, 52]]; t_ = T[104]; i = 0   # the Friar's account: sober strings
while t_ < T[112] - 1:
    chord(VC, P[i % 4], t_, min(t_ + 8.0, T[112]), .16, 3.0, 3.0); chord(VLA, [m + 12 for m in P[i % 4][1:]], t_, min(t_ + 8.0, T[112]), .08, 3.0, 3.0); t_ += 8.0; i += 1
fin = tilex(lov, int((END - T[112] + 2) * SR), 2.0); fin = fio(fin, 6.0, 14.0)              # the end: the theme in full
fin *= np.linspace(.6, 1.15, len(fin)).astype(np.float32)
put(mus, fin * LV * np.float32(10 ** (-30 / 20)), T[112] - .5)
chord(VC, [38, 45, 50], T[115], END - 1, .2, 4.0, 12.0)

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
sf.write('/tmp/e24.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e24.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e24-times.json', 'w'))
print('wrote', OUT)
