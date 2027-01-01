# Meet Me at Zeno — instrumental (Ian, 1 Jan 2027: "drums as planned"). A minor, 104 bpm, the song's own chords.
# The melody is Juliet's and Romeo's, as sung in the song (melody.py pitch-tracks their takes); real recorded instruments
# (VSCO 2 CE, CC0): solo violin, flute, cello section, harp; the San Zeno pipe organ (suite_lib); drums from the R&J corps
# (drums.py). From the song itself, exactly as recorded: the rain and thunder, Romeo's 12-string solo and its flourish,
# his masked guitar solos, the Latin choir (Veni sancte Spiritus, O lux beatissima), the strings, the drum pickup, the
# church bell and the Berlin boys' choir far off (1926, public domain).
# Drums as planned: none at the opening; a soft bass drum and brushed snare under the verses; the drum corps (Capulet and
# Paris on snares, Tybalt's tenors, Lady Montague's bass drum) for the break and the choir; none at the end.
# usage: build.py out.mp3|out.flac
import sys, json, glob, re, subprocess, numpy as np, librosa, soundfile as sf
sys.path.insert(0, '/home/claude/Amenti-Readings/rhyme-studio/san-zeno-suite')
from suite_lib import inside, lp, hp, norm, dec, SR, organ_part
import drums as DR
rng = np.random.default_rng(5)
S = json.load(open('/home/claude/Amenti-Readings/rhyme-studio/song-two/song.json'))
BPM = S['bpm']; B = 60 / BPM; BAR = 4 * B
CH = S['chords']; CLIP = {c['id']: c for c in S['clips']}
V = '/tmp/vsco'
# ---- sample banks (as in In the Garden)
NOTE = re.compile(r'_([A-G]#?b?)(-?\d)')
def bank(pattern, prefer=None):
    return [f for f in sorted(glob.glob(pattern)) if (not prefer or any(p in f for p in prefer)) and NOTE.search(f.split('/')[-1])]
CACHE = {}
def measured(f):
    if f in CACHE: return CACHE[f]
    x, sr = sf.read(f, dtype='float32', always_2d=True); x = x.mean(1); seg = x[int(0.15 * sr):int(1.4 * sr)]
    f0, vf, _ = librosa.pyin(librosa.resample(seg, orig_sr=sr, target_sr=22050), fmin=40, fmax=2500, sr=22050, frame_length=2048)
    CACHE[f] = float(np.nanmedian(librosa.hz_to_midi(f0[vf]))) if np.any(vf) else None; return CACHE[f]
def load(f):
    x, sr = sf.read(f, dtype='float32', always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)
    if sr != SR: x = librosa.resample(x.T, orig_sr=sr, target_sr=SR).T
    i = int(np.argmax(np.abs(x).max(1) > 0.02 * np.abs(x).max())); return x[max(0, i - 60):].astype(float)
FL = bank(f'{V}/Woodwinds/Flute/susvib/*.wav')
VN = bank(f'{V}/Strings/Solo Violin/Arco Vib/*.wav', prefer=['_p.wav', '_mp']) or bank(f'{V}/Strings/Solo Violin/Arco Vib/*.wav')
VC = bank(f'{V}/Strings/Cello Section/susvib/*.wav')
HP = bank(f'{V}/Strings/Harp/*.wav')
def namemidi(f): m = NOTE.search(f.split('/')[-1]); return librosa.note_to_midi(m.group(1) + m.group(2))
OFFS = {}
def true_pitch(bl, f):
    k = id(bl)
    if k not in OFFS:
        d = [round((measured(g) - namemidi(g)) / 12) * 12 for g in bl if measured(g) is not None]; OFFS[k] = int(np.median(d)) if d else 0
    exp = namemidi(f) + OFFS[k]; p = measured(f); return p if (p is not None and abs(p - exp) <= 1.5) else exp
def nearest(bl, m):
    return min(((f, true_pitch(bl, f)) for f in bl), key=lambda fp: abs(fp[1] - m))
SC = {}
def note(bl, m, dur, rel=0.35, att=0.06, vel=1.0):
    k = (id(bl), m)
    if k not in SC:
        f, p = nearest(bl, m); x = load(f); sh = m - p
        if abs(sh) > 0.02: x = librosa.resample(x.T, orig_sr=SR * 2 ** (sh / 12), target_sr=SR).T
        SC[k] = x
    x = SC[k]; n = min(len(x), int((dur + rel) * SR)); y = x[:n].copy()
    a = int(att * SR); y[:a] *= np.linspace(0, 1, a)[:, None]; r = min(n, int(rel * SR)); y[-r:] *= np.linspace(1, 0, r)[:, None] ** 1.5
    return y * vel
# ---- the song's own audio
VOX = dec('/tmp/zi/voices-86477b8d.mp3'); TRAY = dec('/tmp/zi/tray-b1b7e030.mp3')
def clipaudio(cid, src=None):
    c = CLIP[cid]; a = VOX if src is None else src; return a[int(c['at'] * SR): int((c['at'] + c['len']) * SR)].copy() * 10 ** (c.get('g', 0) / 20)
# ---- the melody, the chords
MEL = json.load(open('/tmp/zi/melody.json'))
def phrase(b0, n, who=None):
    ns = [(t - b0 * BAR, m, d) for t, m, d, c in MEL if b0 * BAR - 0.3 <= t < (b0 + n) * BAR - 0.1 and (who is None or c.startswith(who))]
    if not ns: return []
    med = np.median([m for _, m, _ in ns]); ns = [(t, m + 12 * round((med - m) / 12) if abs(m - med) > 7 else m, d) for t, m, d in ns]
    out = []
    for i, (t, m, d) in enumerate(ns):
        nxt = ns[i + 1][0] if i + 1 < len(ns) else t + 1.2; out.append((t, m, max(d, min(nxt - t, 1.6))))
    return out
ROOT = {'Am': 45, 'C': 48, 'Dm': 50, 'E': 52, 'F': 53, 'G': 55}
TONES = {'Am': [0, 3, 7], 'Dm': [0, 3, 7], 'C': [0, 4, 7], 'E': [0, 4, 7], 'F': [0, 4, 7], 'G': [0, 4, 7]}
TOTAL = 540; L = int(TOTAL * SR)
T = ('fl', 'vn', 'vc', 'vcm', 'hp', 'org', 'kit', 'corps', 'clip', 'choir', 'sfx', 'far')
mix = {k: np.zeros((L, 2)) for k in T}
def place(track, y, t, pan=0.0, g=1.0):
    i = int(max(0, t) * SR); j = min(L, i + len(y)); l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    mix[track][i:j, 0] += y[:j - i, 0] * l * g; mix[track][i:j, 1] += y[:j - i, 1] * r * g
def fade(y, fi=0.0, fo=0.0):
    y = y.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: y[:a] *= np.linspace(0, 1, a)[:, None]
    if b: y[-b:] *= np.linspace(1, 0, b)[:, None]
    return y
def melody(track, bl, ns, t0, shift, pan, g, lo=None, slow_from=None):
    for t, m, d in ns:
        mm = m + shift
        if lo is not None:
            while mm < lo: mm += 12
        tt, dd = t0 + t, d
        if slow_from is not None and t > slow_from: tt = t0 + slow_from + (t - slow_from) * 1.3; dd = d * 1.3
        place(track, note(bl, mm, dd, vel=1.0 + rng.normal(0, 0.05)), tt + rng.normal(0, 0.008), pan, g)
PATS = [[0, 2, 1, 3, 2, 1, 3, 2], [0, 1, 2, 3, 2, 1, 2, 3], [3, 2, 1, 0, 1, 2, 3, 2]]
def harp(chords, t0, g=1.0, pat=0, up=12):
    for b, c in enumerate(chords):
        if c not in ROOT: continue
        r = ROOT[c] + up; ts = [r + k for k in TONES[c]] + [r + 12]; P = PATS[(pat + b) % len(PATS)]
        for k, i in enumerate(P): place('hp', note(HP, ts[i], 1.8, rel=1.0, att=0.005, vel=0.75 if k else 0.95), t0 + b * BAR + k * B / 2, -0.25 + 0.12 * (k % 3), g)
def cello(chords, t0, g=1.0):
    for b, c in enumerate(chords):
        if c not in ROOT: continue
        m = ROOT[c] if ROOT[c] >= 43 else ROOT[c] + 12
        place('vc', note(VC, m, BAR + 0.15, rel=0.6, att=0.18), t0 + b * BAR, 0.2, g)
def held(track, bl, chords, t0, base, pan, g, tone=1):
    for b, c in enumerate(chords):
        if c not in ROOT: continue
        pc = (ROOT[c] + TONES[c][tone]) % 12; m = base + ((pc - base) % 12)
        place(track, note(bl, m, BAR + 0.2, rel=0.5, att=0.25, vel=0.6), t0 + b * BAR, pan, g)
ORG = []
def organ(chords, t0, lev=0.5, reg=('principal8',), ped=True):
    for b, c in enumerate(chords):
        if c not in ROOT: continue
        r = ROOT[c] + 12; ns = [r + k for k in TONES[c]]; ns = [n if n >= 55 else n + 12 for n in ns]
        ORG.append((t0 + b * BAR, BAR, ns, [ROOT[c] - 12] if ped else [], lev, list(reg)))
# the kit: a soft bass drum and a brushed snare (a soft hit and a short press-roll swish on 2 and 4)
KIT = DR.Line(TOTAL)
def kit(nbars, t0, bd=True, br=True, g=1.0):
    for b in range(nbars):
        tb = t0 + b * BAR
        if bd:
            KIT.hit(tb, DR.bass(0.45 * g), 'bd'); KIT.hit(tb + 2 * B, DR.bass(0.32 * g), 'bd')
            if b % 2: KIT.hit(tb + 3.5 * B, DR.bass(0.22 * g), 'bd')
        if br:
            for q in (1, 3):
                KIT.hit(tb + q * B, lp(DR.paris(0.25 * g), 3500) * 0.8, 'par')
                sw = lp(DR.PROLL[1][:int(0.32 * SR)], 2500) * np.linspace(1, 0, int(0.32 * SR))[:, None] * 0.55 * g
                KIT.hit(tb + q * B + 0.01, sw, 'par')
            for q in (0.5, 1.5, 2.5, 3.5):
                KIT.hit(tb + q * B, lp(DR.paris(0.08 * g), 2500) * 0.35, 'par')
CORPS = DR.Line(TOTAL)
SEC = []
def mark(name, t): SEC.append((round(t, 1), name))
def reuse(cid, t0_song_bar, t0, track='clip', g=1.0, src=None, fi=0.0, fo=0.0):
    c = CLIP[cid]; at = t0 + c['beat'] * B - t0_song_bar * BAR - c.get('anchor', 0)
    place(track, fade(clipaudio(cid, src), fi, fo), at, 0.0, g)
# ================= the arrangement =================
# 0 the prelude (Ian, 1 Jan 2027: "lengthen the opening"): the company gathers at San Zeno. Rain outside, the organ far
#   off in the nave playing the verse chords slowly, the drum corps warming up (taps, a roll, the tenors checked, the bass
#   drum), the harp tried, a cello note; then the song's opening.
PRE = 44 * BAR
mark('prelude: the company gathers at San Zeno', 0.0)
rain0 = clipaudio('s-rain'); rl = np.concatenate([rain0, rain0[int(1 * SR):], rain0[int(1 * SR):], rain0[int(1 * SR):]])[:int((PRE + 4) * SR)]
place('sfx', fade(rl, 6, 3), 0.0, 0, 0.9); reuse('s-thunder-3', 0, 38.0 - 16 * B, 'sfx', 0.35)
for k, c in enumerate(CH[10:18]):
    r = ROOT[c] + 12; ns = [n if n >= 55 else n + 12 for n in (r + x for x in TONES[c])]
    ORG.append((4.0 + k * 2 * BAR, 2 * BAR, ns, [ROOT[c] - 12], 0.4, ['bourdon16', 'principal8']))
for k, c in enumerate(CH[10:18]):
    r = ROOT[c] + 12; ns = [n if n >= 55 else n + 12 for n in (r + x for x in TONES[c])]
    ORG.append((4.0 + 16 * BAR + k * 2 * BAR, 2 * BAR, ns, [ROOT[c] - 12], 0.34, ['bourdon16', 'principal8']))
for k, c in enumerate(CH[10:14]):
    r = ROOT[c] + 12; ns = [n if n >= 55 else n + 12 for n in (r + x for x in TONES[c])]
    ORG.append((4.0 + 32 * BAR + k * 2 * BAR, 2 * BAR + (1.5 if k == 3 else 0), ns, [ROOT[c] - 12], 0.3, ['bourdon16']))
wr = np.random.default_rng(17); tt = 24.0
while tt < 70:                                     # the corps warming up, never in time
    w = wr.random()
    if w < 0.35: CORPS.hit(tt, DR.capulet(wr.uniform(0.15, 0.5)) * 0.5, 'cap')
    elif w < 0.6: CORPS.hit(tt, DR.paris(wr.uniform(0.15, 0.45)) * 0.5, 'par')
    elif w < 0.72:
        for k in range(3): CORPS.hit(tt + k * 0.22, DR.tenor(k, 0.45) * 0.5, 'ten')
    elif w < 0.82: CORPS.hit(tt, DR.bass(0.4) * 0.5, 'bd'); CORPS.hit(tt + 0.6, DR.bass(0.5) * 0.5, 'bd')
    elif w < 0.9: CORPS.roll(tt, wr.uniform(1.0, 2.2), 'cap' if wr.random() < 0.5 else 'par', 0.1, 0.35)
    else: CORPS.hit(tt, DR.norm(DR.CAP['click'][0]) * 0.35, 'cap')
    tt += wr.uniform(0.6, 2.8)
for k, m in enumerate([57, 60, 64, 69, 64, 60, 57, 52]):             # the harp tried
    place('hp', note(HP, m, 1.6, rel=1.0, att=0.005, vel=0.6), 60 + k * 0.42, -0.2, 0.7)
for k, m in enumerate([57, 62, 57, 64, 69]): place('hp', note(HP, m, 2.0, rel=1.2, att=0.005, vel=0.55), 71 + k * 0.6, -0.2, 0.7)
place('vc', note(VC, 45, 5.0, rel=1.5, att=0.4, vel=0.7), 78.0, 0.2, 0.8)                 # a cello note, held
place('vc', note(VC, 52, 4.0, rel=1.5, att=0.4, vel=0.6), 84.0, 0.2, 0.7)
t = PRE
# 1 the opening, as the song opens: rain, thunder far off, Romeo's 12-string (song bars 0-9)
mark('rain, thunder and the 12-string solo', t)
reuse('s-rain', 0, t, 'sfx', fi=2.5, fo=6); reuse('s-thunder-1', 0, t, 'sfx', 0.8); reuse('s-thunder-3', 0, t, 'sfx', 0.7)
reuse('s-12string', 0, t, 'clip')
organ(CH[6:10], t + 6 * BAR, 0.35, ('bourdon16', 'principal8')); cello(CH[8:10], t + 8 * BAR, 0.6)
t += 10 * BAR
# 2 Juliet's verse on the violin (song bars 10-21); the bass drum comes in, then the brushes
mark("Juliet's verse: violin", t)
melody('vn', VN, phrase(10, 12, 'J'), t, 12, -0.1, 1.0, lo=57); organ(CH[10:22], t, 0.4); cello(CH[10:22], t); harp(CH[10:22], t, 0.7)
kit(8, t + 4 * BAR, br=False); kit(4, t + 8 * BAR, bd=False); t += 12 * BAR
# 3 Romeo's masked guitar solos, from the song (bars 22-25)
mark("Romeo's guitar solo", t)
reuse('solo-a', 22, t); reuse('solo-b', 22, t); organ(CH[22:26], t, 0.4); cello(CH[22:26], t); kit(4, t); t += 4 * BAR
# 4 Romeo's verse on the cello, the violin holding above (bars 26-37)
mark("Romeo's verse: cello", t)
melody('vcm', VC, phrase(26, 12, 'R'), t, 0, 0.1, 1.0, lo=45); held('vn', VN, CH[26:38], t, 72, -0.15, 0.5); harp(CH[26:38], t, 0.6, pat=1)
organ(CH[26:38], t, 0.35); kit(12, t); t += 12 * BAR
# 5 the second solo (bars 38-41)
mark('the second guitar solo', t)
reuse('solo-c', 38, t); reuse('solo-d', 38, t); organ(CH[38:42], t, 0.4); cello(CH[38:42], t); kit(4, t, g=1.1); t += 4 * BAR
# 6 Hark: the flute (bars 42-49)
mark('Hark: flute', t)
melody('fl', FL, phrase(42, 8, 'R'), t, 24, 0.15, 1.0, lo=62); held('vn', VN, CH[42:50], t, 64, -0.15, 0.45, tone=2)
organ(CH[42:50], t, 0.4); cello(CH[42:50], t); harp(CH[42:50], t, 0.6, pat=2); kit(8, t, g=1.15); t += 8 * BAR
# 7 interlude: harp and organ alone, the rain far off (the verse chords), no drums
mark('harp and organ interlude', t)
harp(CH[10:18], t, 1.0, pat=1, up=12); harp(CH[10:18], t + B / 4, 0.4, pat=2, up=24); organ(CH[10:18], t, 0.45, ('bourdon16', 'principal8'))
reuse('s-rain-2', 84 / 4, t, 'sfx', 0.55, fi=4, fo=8); t += 8 * BAR
# 8 Juliet's verse again: flute, the violin an octave below
mark("Juliet's verse: flute and violin", t)
ph = phrase(10, 12, 'J'); melody('fl', FL, ph, t, 12, 0.2, 0.9, lo=62); melody('vn', VN, ph, t, 12, -0.15, 0.55, lo=57)
organ(CH[10:22], t, 0.4); cello(CH[10:22], t); harp(CH[10:22], t, 0.55, pat=2); kit(12, t); t += 12 * BAR
# 9 Romeo's verse on the violin, the flute holding, Tybalt's tenors answering
mark("Romeo's verse: violin", t)
melody('vn', VN, phrase(26, 12, 'R'), t, 12, -0.1, 1.0, lo=57); held('fl', FL, CH[26:38], t, 76, 0.2, 0.5)
organ(CH[26:38], t, 0.45); cello(CH[26:38], t); harp(CH[26:38], t, 0.5); kit(12, t, g=1.2)
for b in range(3, 12, 4): CORPS.hit(t + b * BAR + 3 * B, DR.tenor(1, 0.55), 'ten'); CORPS.hit(t + b * BAR + 3.5 * B, DR.tenor(2, 0.6), 'ten')
t += 12 * BAR
# 10 Hark again: violin and flute together
mark('Hark: violin and flute', t)
ph = phrase(42, 8, 'R'); melody('vn', VN, ph, t, 24, -0.1, 0.9, lo=60); melody('fl', FL, ph, t, 24, 0.2, 0.5, lo=62)
organ(CH[42:50], t, 0.5, ('bourdon16', 'principal8', 'octave4')); cello(CH[42:50], t); kit(8, t, g=1.25); t += 8 * BAR
# 11 the break: the drum corps alone over the organ pedal (Capulet and Paris trading, Tybalt's runs, Lady Montague)
mark('the drum corps break', t)
DR.trade(CORPS, t, BPM, 8)
for b in range(8): ORG.append((t + b * BAR, BAR, [], [33], 0.5, ['principal8']))
t += 8 * BAR
# 12 the finale, as the song builds it (bars 50-78): the 12-string again, the Latin choir, the strings, Romeo's truce
#    on the violin and cello, the full organ, the drum corps (resting where the song rests, the pickup into O lux)
mark('the 12-string, the Latin choir and the truce', t); F0 = t
reuse('s-12string-2', 50, t, 'clip'); reuse('s-thunder-7', 50, t, 'sfx', 0.6)
for cid in ('c-A1', 'c-A2', 'c-A3', 'c-O1', 'c-O2'): reuse(cid, 50, t, 'choir')
reuse('c-strings', 50, t, 'clip', 0.55); reuse('c-strings-2', 50, t, 'clip', 0.55); reuse('s-pickup', 50, t, 'corps', 0.8)
organ(CH[50:55], t, 0.35); organ(CH[55:58], t + 5 * BAR, 0.5, ('bourdon16', 'principal8', 'octave4'))
organ(CH[58:72], t + 8 * BAR, 0.6, ('bourdon16', 'principal8', 'octave4', 'fifteenth2'))
organ(CH[72:79], t + 22 * BAR, 0.75, ('bourdon16', 'principal8', 'octave4', 'fifteenth2', 'mixture'))
cello(CH[55:79], t + 5 * BAR, 0.9)
ph = phrase(58, 14, 'R'); melody('vn', VN, ph, t + 8 * BAR, 12, -0.1, 0.95, lo=57); melody('vcm', VC, ph, t + 8 * BAR, 0, 0.1, 0.6, lo=45)
kit(8, t, g=0.9)
DR.cadence(CORPS, t + 8 * BAR, BPM, 11, dyn=lambda b: 0.55 + 0.04 * b, roll_end=True)          # bars 58-68
DR.cadence(CORPS, t + 22 * BAR, BPM, 7, dyn=lambda b: 0.95, roll_end=True)                     # bars 72-78: O lux
mark('O lux beatissima', t + 22 * BAR)
t += 29 * BAR
# 13 Juliet alone: her verse on the violin, the harp, the organ soft, no drums; the rain coming back
mark("Juliet alone: violin", t)
melody('vn', VN, phrase(10, 12, 'J'), t, 12, -0.1, 0.9, lo=57, slow_from=8 * BAR); harp(CH[10:22], t, 0.7, pat=1); organ(CH[10:22], t, 0.3)
cello(CH[10:22], t, 0.7); reuse('s-rain-3', 192 / 4, t + 4 * BAR, 'sfx', 0.6, fi=6, fo=4); t += 12 * BAR + 4 * BAR * 0.3
# 14 the end: the slow 12-string flourish, the church bell, the boys' choir far off, the rain
mark('the 12-string flourish, the bell, the boys\' choir far off', t)
reuse('s-flourish', 81, t, 'clip'); place('hp', note(HP, 57, 4, rel=2.5, att=0.005, vel=0.6), t + 0.02, -0.2)
reuse('s-bell', 81, t - (337 - 324) * B + 9.0, 'sfx', 0.8)
reuse('c-boys', 78.5, t + 4.0, 'far', fi=4, fo=10)
rain = fade(clipaudio("s-rain"), 4, 0)
place('sfx', fade(np.concatenate([rain, rain[int(2 * SR):]])[:int(36 * SR)], 4, 12), t + 2, 0, 0.6)
T_END = t + 38
# ================= the room and the mix =================
mix['org'] += organ_part(ORG, TOTAL)[:L]
mix['kit'] += KIT.out[:L]; mix['corps'] += CORPS.out[:L]
lev = {'fl': -21, 'vn': -20, 'vc': -21.5, 'vcm': -19, 'hp': -24, 'org': -24.5, 'kit': -27, 'corps': -22, 'clip': -19, 'choir': -20, 'sfx': -29, 'far': -30}
wet = {'fl': 0.5, 'vn': 0.5, 'vc': 0.5, 'vcm': 0.5, 'hp': 0.5, 'org': 0.9, 'kit': 0.35, 'corps': 0.55, 'clip': 0.25, 'choir': 0.3, 'sfx': 0.0, 'far': 1.0}
out = np.zeros((L + 8 * SR, 2))
for k, x in mix.items():
    if not np.any(x): continue
    x = norm(x, lev[k])
    w = inside(x, wet=wet[k], dry=0.2 if k == 'far' else 0.8) if wet[k] else x
    out[:len(w)] += w[:len(out)]
out = out[:int(T_END * SR)]; fo = int(5 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
# a fixed gain, not loudnorm: loudnorm's single pass rides the gain and lifted the song's opening after the quiet prelude
out *= 10 ** (-18.0 / 20) / np.sqrt(np.mean(out ** 2))
env = np.ones(len(out)); a, b = int((PRE - 8) * SR), int((PRE + 1) * SR); env[:a] = 10 ** (8 / 20); env[a:b] = np.linspace(10 ** (8 / 20), 1, b - a)
out *= env[:, None]                                   # the prelude sits far off, but not so far it disappears
OUT = sys.argv[1]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af',
                'alimiter=limit=0.86:level=disabled', '-ar', '44100',
                *(['-c:a', 'flac'] if OUT.endswith('.flac') else ['-c:a', 'libmp3lame', '-b:a', '192k']), OUT],
               input=out.astype(np.float32).tobytes(), check=True)
json.dump(SEC, open('/tmp/zi/sections.json', 'w'))
print('length', round(T_END, 1)); [print(' ', '%d:%04.1f' % (s // 60, s % 60), n) for s, n in SEC]
