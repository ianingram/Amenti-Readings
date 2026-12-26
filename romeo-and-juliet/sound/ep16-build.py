# R&J III.5 · 25 Dec 2026 · the gallery at dawn, then Juliet's chamber: "it was the lark" — the whole scene baked into one track.
# Voices: the archive's own takes (fetch_voice.js, cache only; transcription-checked), the recorded cues 16 and 66 (Capulet's
# "God's bread" seam), and Romeo's seven lines in the new voice (Puck, boyish — voice-sampler run 51875442857, picked by ear-check).
#   dawn            the grey first light: a nightingale fading as the dawn birds wake; a cock far off; the lovers' theme, tender
#   the Nurse       strings tighten under "your lady mother is coming"; Romeo goes down; his steps fade across the garden
#   "O Fortune"     one violin alone
#   Lady Capulet    calls from within (far off); the morning room; uneasy low strings under vengeance and the dram from Mantua;
#                   III.4's hollow wedding pavane at "early next Thursday morn", broken off at "He shall not make me there a joyful bride"
#   Capulet         the door and his heavy steps; cello tremolo and timpani under his outbursts, building through "God's bread!";
#                   the door slammed; Lady Capulet's door
#   Juliet alone    near-silence under the Nurse's counsel; one low held cello note under "Ancient damnation!", a far church bell
# VSCO 2 CE strings and timpani (CC0); BigSoundBank (CC0). usage: ep16-build.py <voice dir> <out.mp3> <marks.json> [romeo.json]
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
ROMEO = {int(k): v for k, v in json.load(open(sys.argv[4])).items()} if len(sys.argv) > 4 else {}   # the new Romeo's takes, by cue
SR = 44100; rng = np.random.default_rng(1605)
VS = '/tmp/vsco/Strings/'; S13 = '/tmp/e13src/'; S16 = '/tmp/e16src/'; E12 = '/tmp/e12src/'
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
os.makedirs('/tmp/e16rec', exist_ok=True)
def rec(url):
    f = '/tmp/e16rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, LEAD, REC_LAT = .12, .02, 7.0, .05
EXTRA = {1: .6, 2: 1.2, 7: .4, 8: .6, 9: .3, 12: .3, 13: .6, 14: .5, 15: .3, 16: 1.6, 22: .4, 23: 2.5, 24: 1.2, 25: .2, 26: .5, 27: .4,
         28: 1.0, 30: .4, 37: .3, 42: .4, 44: .3, 47: .3, 48: .3, 49: .6, 50: 1.6, 55: .2, 56: .2, 57: .3, 58: .4, 66: .3, 67: 1.4, 68: .3,
         69: .2, 70: 1.4, 72: .3, 75: .4, 76: .3, 78: .2, 79: 1.6, 80: .2, 81: 10.0}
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

# ── 2. the voices: the open gallery at dawn, then the chamber ──────────────────────────────────────────────
REF = -21.0
LOUD = {6: .5, 7: .5, 26: -1.0, 53: .5, 55: 1.0, 58: 1.5, 60: 1.0, 62: 1.0, 64: 1.5, 66: 1.0}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(NC, np.float32)
def mkir(sec, k):
    n_ = int(sec * SR); x = (rng.standard_normal(n_) * np.exp(-np.arange(n_) / (n_ / k))).astype(np.float32); return x / np.sqrt(np.sum(x ** 2))
IRO = mkir(.35, 8); IRC = mkir(.5, 7)
OUT_ = set(range(1, 25))                                          # cues on the open gallery
for n, parts in Y.items():
    whole = np.concatenate([p[1] for p in parts]); g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 100), 7800); L_, R_ = y.copy(), y.copy()
            if n == 26:                                             # "Ho, daughter, are you up?" — from within, down the stair
                y = far(y, 3200, .45, 1.0); L_, R_ = y.copy(), y.copy()
            elif n in OUT_:                                         # open air: a wall behind, little tail
                for d, gg in ((.013, .10), (.034, .05)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 40:] += gg * y[:-k - 40]
                tail = sg.oaconvolve(y, IRO)[:len(y)].astype(np.float32) * .035; L_ += tail; R_ += tail
            else:
                for d, gg in ((.008, .17), (.019, .12), (.033, .07)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 30:] += gg * y[:-k - 30]
                tail = sg.oaconvolve(y, IRC)[:len(y)].astype(np.float32) * .06; L_ += tail; R_ += tail
        else: L_, R_ = y, y
        put(VL, L_, s); put(VR, R_, s); speech[int(s * CR):int((s + len(y) / SR) * CR) + 1] = 1
spc = np.clip(np.convolve(speech, np.ones(30) / 30, 'same') * 1.4, 0, 1).astype(np.float32)
duck = lambda db: np.repeat(np.power(np.float32(10), -db * spc / 20).astype(np.float32), 441)[:N]
def word_at(n, words):
    c = next(c for c in cues if c['n'] == n)
    txt = ' '.join(ch['text'] for ch in c['chunks']).replace('\n', ' ') if c['kind'] != 'recorded' else ''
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

# ── 4. dawn on the gallery, then the house ────────────────────────────────────────────────────────────────
amb = np.zeros(N, np.float32)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
def lvl(x): return x / np.float32(rms(x[::50]) + 1e-9)
IN = T[25]                                                          # into the chamber
dawn = lvl(tilex(far(dec(S16 + 'dawn.mp3'), 7000, .25, .6), N))
amb += dawn * np.power(np.float32(10), ctl([(0, -60), (3, -42), (IN - 2, -42), (IN + 4, -50), (T[50], -52), (END, -54)]) / 20)
wake = lvl(tilex(far(dec(S16 + 'b1906.mp3'), 6000, .3, .8), N))     # the dawn birds waking
amb += wake * np.power(np.float32(10), ctl([(0, -70), (T[3], -62), (T[4], -50), (T[7], -41), (IN - 2, -41), (IN + 4, -53), (T[50], -56), (END, -58)]) / 20)
ng = [far(dec(S16 + f), 5500, .35, 1.0) for f in ('b3086.mp3', 'b3088.mp3')]    # the nightingale, fading as the light comes
t_ = 2.0; j = 0
while t_ < T[7]:
    db = -36 - 14 * max(0, (t_ - T[3]) / (T[7] - T[3])); put(amb, fio(ng[j % 2], .05, .8), t_, 10 ** (db / 20)); t_ += len(ng[j % 2]) / SR + rng.uniform(2.5, 5.5); j += 1
cock = far(dec(S16 + 'b0955.mp3')[:int(4.5 * SR)], 2600, .55, 1.6)
put(amb, fio(cock, .05, 1.0), word_at(7, 'hunt') + .5, 10 ** (-41 / 20)); put(amb, fio(cock, .05, 1.0), T[12] + 2.0, 10 ** (-44 / 20))
steps = far(dec(S16 + 'steps_stone--dracula.mp3'), 3000, .4, .8)
put(amb, fio(steps[:int(2.5 * SR)], .2, .8), T[9] - .2, 10 ** (-37 / 20))      # the Nurse hurrying in
put(amb, fio(steps[int(2.5 * SR):int(5.5 * SR)], .2, .8), T[13] + .1, 10 ** (-39 / 20))
grass = lp(steps, 1400)                                            # Romeo across the wet garden, going away
for j, db in enumerate((-40, -43, -47, -52)): put(amb, fio(grass[int(j * 1.6 * SR):int((j * 1.6 + 1.8) * SR)], .1, .4), T[23] + .4 + j * 1.7, 10 ** (db / 20))
room = lvl(tilex(lp(dec(S16 + 'chamber.mp3'), 5000), N)); amb += room * np.power(np.float32(10), ctl([(0, -70), (IN - 1, -70), (IN + 3, -47), (END, -47)]) / 20)
put(amb, fio(steps, .2, 1.0), word_at(27, 'Is she not down') - .5, 10 ** (-41 / 20))   # Lady Capulet on the stair
put(amb, far(dec(S16 + 'door_open.mp3'), 3800, .35, .7), T[28] - .2, 10 ** (-35 / 20))
put(amb, far(dec(S16 + 'door_open.mp3'), 3800, .35, .7), T[50] - .1, 10 ** (-34 / 20))     # Capulet and the Nurse
heavy = lp(steps, 1800) * 1.4
put(amb, fio(heavy[:int(3.0 * SR)], .1, .8), T[50] + .6, 10 ** (-35 / 20))
slam = far(dec(S16 + 'door_close--dracula.mp3'), 4500, .35, 1.0)
put(amb, fio(heavy[int(2 * SR):int(4.5 * SR)], .1, .6), T[67] - .2, 10 ** (-35 / 20)); put(amb, slam, T[67] + 1.4, 10 ** (-29 / 20))   # he storms out
put(amb, fio(steps[:int(2.0 * SR)], .1, .6), T[70] - .1, 10 ** (-40 / 20)); put(amb, slam, T[70] + 1.1, 10 ** (-37 / 20))
put(amb, fio(steps[:int(2.0 * SR)], .1, .6), T[79], 10 ** (-41 / 20)); put(amb, slam, T[79] + 1.2, 10 ** (-41 / 20))
bell = far(dec(S16 + 'church_one.mp3'), 2200, .6, 2.4)
for j in range(2): put(amb, bell, E_[80] + 1.0 + j * 3.2, 10 ** ((-37 - j) / 20))   # the friary bell: she goes to the Friar
amb = (np.tanh(amb / .05) * .05).astype(np.float32)

# ── 5. the score ──────────────────────────────────────────────────────────────────────────────────────────
VLA = bank(VS + 'Viola Section/susvib/*_v1*.wav', r'susvib_([A-G]#?)(\d)_v1') or VLN
SOLO = bank(VS + 'Solo Violin/Arco Vib/*_p.wav', r'ArcoVib_([A-G]#?)(\d)_p', 0)
lov = dec(S16 + 'score-lovers.mp3'); LV = np.float32(1 / (rms(lov) + 1e-9))
mus = np.zeros(N, np.float32)
# dawn: the lovers' theme, tender, under the parting
lp1 = tilex(lov, int((T[9] - T[3] + 3) * SR), 2.0); put(mus, fio(lp1, 6.0, 2.5) * LV * np.float32(10 ** (-34 / 20)), T[3] - 1.0)
chord(VLT, [64, 69], T[9], T[16] + 1.0, .14, .5, 2.0); chord(VCT, [45, 52], T[12], T[16] + 1.0, .2, .4, 2.0)    # the Nurse: urgency
lp2 = tilex(lov[int(3 * SR):], int((T[21] - T[17] + 2) * SR), 2.0); put(mus, fio(lp2, 3.0, 3.0) * LV * np.float32(10 ** (-36 / 20)), T[17])
chord(VC, [33, 40, 45, 48], T[21] + .5, E_[22] + 2, .26, 2.5, 3.0)                     # "an ill-divining soul": low A minor
for k, (m, d) in enumerate(((76, 2.4), (74, 1.6), (72, 1.6), (71, 2.4), (69, 4.0))):   # "O Fortune": one violin alone
    put(strg, tone(SOLO, m, d + .8, .3, 1.0), T[24] + .8 + sum(x[1] for x in ((76, 2.4), (74, 1.6), (72, 1.6), (71, 2.4), (69, 4.0))[:k]), .16)
# Lady Capulet: unease
chord(VC, [38, 45], T[29], T[41], .2, 3.0, 2.5); chord(VLA, [56], T[35], T[41], .1, 3.0, 2.0)
chord(VCT, [38, 44], T[41], T[43], .22, 1.0, 2.0)                                         # vengeance, the dram from Mantua
chord(VC, [36, 43], T[43], word_at(47, 'early next Thursday'), .18, 2.0, 2.0)
BEAT = 60 / 64; BAR = 4 * BEAT                                                           # III.4's wedding pavane, hollow
PH = [((38, 45, 53), (69, 74)), ((43, 50, 58), (70, 74)), ((36, 43, 52), (76, 72)), ((41, 48, 57), (77, None)),
      ((34, 41, 50), (74, 77)), ((43, 50, 55), (79, 70)), ((33, 45, 49), (73, 76)), ((38, 45, 50), (74, None))]
pav = np.zeros(N, np.float32); t_ = word_at(47, 'early next Thursday'); b = 0
def tput(x, s, g):
    i = at(s); n_ = min(len(x), N - i); pav[i:i + n_] += x[:n_] * g
while t_ < T[48] - .5:
    lo, mel = PH[b % 8]
    for m in lo: tput(tone(VC, m, BAR + 1.2, .5 if b else 2.0, 1.2), t_, .2 / 3 ** .5)
    for k, m in enumerate(mel):
        if m is None: continue
        d = BAR if mel[1] is None else BAR / 2; tput(tone(VLN, m, d + .6, .25, .8), t_ + k * BAR / 2, .13)
    t_ += BAR; b += 1
pav *= np.power(np.float32(10), ctl([(0, 0), (T[48] - .1, 0), (T[48] + .35, -60), (END, -60)]) / 20)   # broken off
strg += pav
for m in (38, 44, 50): put(strg, tone(VCS, m, 3.0, .01, 2.0), T[48] + .05, .2)          # the break: a hard dissonant chord
# Capulet's rage
chord(VC, [36, 43], T[51], T[53], .16, 3.0, 2.0)                                          # "when the sun sets, the air doth drizzle dew"
chord(VCT, [38, 44], T[53], T[66], .2, 1.5, 1.5)
TP = [dec(f) for f in sorted(glob.glob('/tmp/vsco/Percussion/Timpani/Timpani1_Hit_v3_rr*_Sum.wav'))]
ROLL = dec('/tmp/vsco/Percussion/Timpani/Rolls/Timpani1_Roll_v3_rr1_Sum.wav')
drm = np.zeros(N, np.float32)
for s_, g in ((T[55] + .1, .5), (T[58] + .05, .8), (word_at(58, 'get thee to church') - .1, .55), (T[64] + .05, .7), (T[66] + .1, .6)):
    put(drm, TP[0] * g, s_)
rl = tilex(ROLL[int(.2 * SR):], int((E_[66] - T[66]) * SR), .5)                          # "God's bread!": a roll building to its end
rl *= np.linspace(.05, .5, len(rl)).astype(np.float32); put(drm, rl, T[66])
put(drm, TP[-1] * .9, E_[66] - .1)
chord(VCT, [39, 45, 51], T[66] + 30, E_[66], .24, 8.0, 1.0)
# Juliet alone
chord(VC, [36], T[67] + 2, T[71], .14, 3.0, 2.0)
for k, (m, d) in enumerate(((72, 2.0), (71, 2.0), (69, 3.0), (68, 4.0))):              # "Is there no pity sitting in the clouds"
    put(strg, tone(SOLO, m, d + .8, .3, 1.0), T[68] + 1.5 + sum(x[1] for x in ((72, 2.0), (71, 2.0), (69, 3.0), (68, 4.0))[:k]), .13)
chord(VC, [33], T[72], T[80], .1, 3.0, 2.0)
chord(VC, [36], T[80], END - 1, .2, 2.0, 6.0); chord(VC, [36, 43, 48, 51], word_at(80, "I’ll to the Friar") if "I’ll to the Friar" in ' '.join(ch['text'] for ch in next(c for c in cues if c['n'] == 80)['chunks']) else E_[80] - 6, END - 1, .22, 3.0, 6.0)
strg += drm * np.float32(2.0)
strg *= np.power(np.float32(10), ctl([(0, 0), (T[53] - 1, 0), (T[53] + 2, 5), (E_[66], 7), (T[67] + 2, 0), (END, 0)]) / 20)   # the rage louder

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
sf.write('/tmp/e16.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e16.wav', '-b:a', '192k', OUT], check=True)
json.dump([[n, round(T[n], 2)] for n in sorted(T)], open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e16-times.json', 'w'))
print('wrote', OUT)
