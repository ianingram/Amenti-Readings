# Prince of Cats — instrumental (Ian, 1 Jan 2027: "prince of cats should be the next instrumental… go, crowd chant is
# not needed"). The song is spoken, so the lead is new: a fiery violin line in A minor with the Spanish turn to E, the
# flute answering (as in the song's break), the cello for Romeo; written per chord from small motif banks (Tybalt: swagger
# and runs; Romeo: longer, lyrical notes; the hook: driving repeated notes in octaves; the duel: 16th-note runs traded).
# From the song itself, exactly as recorded: the band track (guitar, the guitar-and-flute break), the sword draws and
# blade strikes on their beats, the thunder, the rain, the church bells. No crowd chants, no words.
# Drums (drums.py, VSCO 2 CE, CC0): a driving kit (bass drum, snare, tambourine, claves as palmas), Tybalt's tenors in
# the fills, the drum corps for the duel; none in the rain.
# v3 (Ian, 1 Jan 2027: "we need to push it to 7.5 min… we can take various elements of our other score and make a 7-10 min
# score… Free"): four passages from our own music join it, each at its own tempo and in its own key (nothing re-pitched):
#   the crowd gathers  = Roar of the Crowd, the band, bars 10-17 (D minor, 92; ends on A, which leads home to A minor)
#   the gallop         = Fortune's Fool, bars 21-51 (the III.1 duel strings, D minor, 132), with Tybalt's theme and the corps
#   the lovers         = Star-Crossed Lover, the intro and the dance (A minor, 120), with the cello
#   the guitar solo    = Star-Crossed Lover, bars 80-87 (A minor, 120)
# sources on the Door: rhyme-studio/masters/{roar-of-the-crowd,fortunes-fool,star-crossed-lover}-band-m1.mp3, in /tmp/zi/src
# usage: build.py out.mp3|out.flac
import sys, json, glob, re, subprocess, numpy as np, librosa, soundfile as sf
sys.path.insert(0, '/home/claude/Amenti-Readings/rhyme-studio/san-zeno-suite')
from suite_lib import inside, lp, hp, norm, dec, SR
import drums as DR
rng = np.random.default_rng(12)
S = json.load(open('/home/claude/Amenti-Readings/rhyme-studio/heartless-hinds/song.json'))
BPM = S['bpm']; B = 60 / BPM; BAR = 4 * B; CH = S['chords']; CLIP = {c['id']: c for c in S['clips']}
V = '/tmp/vsco'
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
VN = bank(f'{V}/Strings/Solo Violin/Arco Vib/*.wav')
VC = bank(f'{V}/Strings/Cello Section/susvib/*.wav')
def namemidi(f): m = NOTE.search(f.split('/')[-1]); return librosa.note_to_midi(m.group(1) + m.group(2))
OFFS = {}
def true_pitch(bl, f):
    k = id(bl)
    if k not in OFFS:
        d = [round((measured(g) - namemidi(g)) / 12) * 12 for g in bl if measured(g) is not None]; OFFS[k] = int(np.median(d)) if d else 0
    exp = namemidi(f) + OFFS[k]; p = measured(f); return p if (p is not None and abs(p - exp) <= 1.5) else exp
def nearest(bl, m): return min(((f, true_pitch(bl, f)) for f in bl), key=lambda fp: abs(fp[1] - m))
SC = {}
def note(bl, m, dur, rel=0.25, att=0.03, vel=1.0):
    k = (id(bl), m)
    if k not in SC:
        f, p = nearest(bl, m); x = load(f); sh = m - p
        if abs(sh) > 0.02: x = librosa.resample(x.T, orig_sr=SR * 2 ** (sh / 12), target_sr=SR).T
        SC[k] = x
    x = SC[k]; n = min(len(x), int((dur + rel) * SR)); y = x[:n].copy()
    a = int(att * SR); y[:a] *= np.linspace(0, 1, a)[:, None]; r = min(n, int(rel * SR)); y[-r:] *= np.linspace(1, 0, r)[:, None] ** 1.5
    return y * vel
BAND = dec('/tmp/zi/pc-band.mp3'); VOX = dec('/tmp/zi/pc-voices.mp3')
def clipaudio(cid): c = CLIP[cid]; return VOX[int(c['at'] * SR): int((c['at'] + c['len']) * SR)].copy()
TOTAL = 580; L = int(TOTAL * SR)
mix = {k: np.zeros((L, 2)) for k in ('band', 'vn', 'fl', 'vcm', 'kit', 'corps', 'blade', 'rain', 'thunder', 'bell', 'roar', 'fool', 'star', 'solo')}
def place(track, y, t, pan=0.0, g=1.0):
    i = int(max(0, t) * SR); j = min(L, i + len(y)); l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    mix[track][i:j, 0] += y[:j - i, 0] * l * g; mix[track][i:j, 1] += y[:j - i, 1] * r * g
def fade(y, fi=0.0, fo=0.0):
    y = y.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: y[:a] *= np.linspace(0, 1, a)[:, None]
    if b: y[-b:] *= np.linspace(1, 0, b)[:, None]
    return y
def band(b0, n, t0, g=1.0, fi=0.02, fo=0.05):
    place('band', fade(BAND[int(b0 * BAR * SR): int((b0 + n) * BAR * SR) + int(0.05 * SR)], fi, fo), t0, 0, g)
def fx(b0, n, t0, kinds=('blade', 'draw')):
    """the song's sword sounds that fall inside band bars b0..b0+n, moved with them"""
    for c in S['clips']:
        if c['who'] != 'S' or not any(k in c['id'] for k in kinds): continue
        if b0 * 4 <= c['beat'] < (b0 + n) * 4:
            place('blade', clipaudio(c['id']), t0 + (c['beat'] - b0 * 4) * B - c.get('anchor', 0), 0.25 * np.sin(c['beat']), 1.0)
# ---- the other scores: whole bars of a band track, at its own tempo
SRC = {'roar': ('roar-of-the-crowd', 92), 'fool': ('fortunes-fool', 132.07), 'star': ('star-crossed-lover', 120), 'solo': ('star-crossed-lover', 120)}
SRCA = {}
def other(track, b0, n, t0, g=1.0, fi=0.03, fo=0.25):
    f, bpm = SRC[track]; bar = 240 / bpm
    if f not in SRCA: SRCA[f] = dec(f'/tmp/zi/src/{f}-band-m1.mp3')
    place(track, fade(SRCA[f][int(b0 * bar * SR): int(((b0 + n) * bar + fo) * SR)], fi, fo), t0, 0, g); return n * bar
# ---- the lead, written per chord: (beat, midi, beats)
A4 = 69
MOT = {
 'tybalt': {
  'Am': [[(0, 76, 1.5), (1.5, 74, .5), (2, 72, .5), (2.5, 71, .5), (3, 69, 1)], [(0, 81, 1), (1, 80, .5), (1.5, 77, .5), (2, 76, 1), (3, 72, 1)],
         [(0, 72, .5), (.5, 71, .5), (1, 69, .5), (1.5, 68, .5), (2, 69, 1), (3, 64, 1)]],
  'Dm': [[(0, 77, 1), (1, 76, .5), (1.5, 74, .5), (2, 69, 1), (3, 74, 1)], [(0, 74, .5), (.5, 76, .5), (1, 77, 1), (2, 81, 1), (3, 77, 1)]],
  'E':  [[(0, 68, .5), (.5, 69, .5), (1, 71, .5), (1.5, 72, .5), (2, 74, .5), (2.5, 72, .5), (3, 71, 1)], [(0, 71, 1), (1, 68, 1), (2, 64, 1.5)],
         [(0, 80, .5), (.5, 77, .5), (1, 76, .5), (1.5, 74, .5), (2, 72, .5), (2.5, 71, .5), (3, 68, 1)]]},
 'romeo': {
  'Am': [[(0, 69, 2), (2, 72, 1), (3, 76, 1)], [(0, 76, 2), (2, 72, 1), (3, 69, 1)], [(0, 69, 1), (1, 71, 1), (2, 72, 1), (3, 76, 1)]],
  'Dm': [[(0, 74, 3), (3, 77, 1)], [(0, 77, 2), (2, 76, 1), (3, 74, 1)]],
  'E':  [[(0, 71, 3), (3, 68, 1)], [(0, 71, 4)]]},
 'hook': {
  'Am': [[(0, 69, .5), (.5, 69, .5), (1, 72, .5), (1.5, 69, .5), (2, 76, 1), (3, 69, 1)], [(0, 76, .5), (.5, 76, .5), (1, 72, .5), (1.5, 69, .5), (2, 72, 1), (3, 76, 1)]],
  'Dm': [[(0, 74, .5), (.5, 74, .5), (1, 77, .5), (1.5, 74, .5), (2, 81, 1), (3, 77, 1)]],
  'E':  [[(0, 80, .5), (.5, 77, .5), (1, 76, .5), (1.5, 74, .5), (2, 72, .5), (2.5, 71, .5), (3, 68, 1)]]},
}
SCALE = [57, 59, 60, 62, 64, 65, 68, 69, 71, 72, 74, 76, 77, 80, 81, 83, 84]       # A harmonic minor
def run(chord, up=True, start=None):
    """a bar of 16th notes through the scale, from a chord tone"""
    s0 = {'Am': 69, 'Dm': 74, 'E': 68}[chord] if start is None else start; i = SCALE.index(s0)
    out = []
    for k in range(16):
        d = k if k < 8 else 15 - k; j = i + (d if up else -d)
        j = max(0, min(len(SCALE) - 1, j)); out.append((k * .25, SCALE[j], .25))
    return out
def lead(track, bl, style, chords, t0, shift=0, pan=0.0, g=1.0, last=None, bpm=None):
    B = 60 / (bpm or BPM); BAR = 4 * B
    for b, c in enumerate(chords):
        if style == 'duel': ns = run(c, up=(b % 2 == 0))
        else:
            ms = MOT[style][c]; ns = ms[(b // 4 + b) % len(ms)]
            if last and b == len(chords) - 1 and c == 'Am': ns = [(0, 69, 4)]
        for bt, m, d in ns:
            place(track, note(bl, m + shift, d * B * (0.9 if d < 1 else 1), vel=(1.0 if bt % 1 == 0 else 0.85) + rng.normal(0, .05)),
                  t0 + b * BAR + bt * B + rng.normal(0, .006), pan, g)
# ---- drums
KIT = DR.Line(TOTAL); CORPS = DR.Line(TOTAL)
TAMB = [DR.load(f) for f in sorted(glob.glob(f'{V}/Percussion/Tamb1-Hit_v*_Sum.wav'))]
CLAV = [DR.load(f) for f in sorted(glob.glob(f'{V}/Percussion/Claves1_Hit_v*_Sum.wav'))]
DR.PAN.update({'tam': 0.35, 'clv': -0.3})
def kit(n, t0, g=1.0, fills=True, palmas=True):
    for b in range(n):
        tb = t0 + b * BAR
        for q, v in ((0, .9), (1.5, .6), (2, .8), (3.5, .5)): KIT.hit(tb + q * B, DR.bass(v * g), 'bd')
        for q in (1, 3): KIT.hit(tb + q * B, DR.paris(.75 * g), 'par')
        for k in range(8): KIT.hit(tb + k * B / 2, DR.norm(TAMB[rng.integers(len(TAMB))]) * (.35 if k % 2 else .5) * g, 'tam')
        if palmas:                                  # palmas on the flamenco accents 1 . . 2 . . 3 . 4 .
            for q in (0, 0.75, 1.5, 2.5, 3.0): KIT.hit(tb + q * B, DR.norm(CLAV[rng.integers(len(CLAV))]) * .32 * g, 'clv')
        if fills and b % 4 == 3:
            for k, d_ in enumerate((0, 0, 1, 1, 2, 2)): CORPS.hit(tb + 2 * B + k * B / 3, DR.tenor(d_, .7 * g), 'ten')
SEC = []
def mark(n, t): SEC.append((round(t, 1), n))
def thunder(cid, t, g=1.0): place('thunder', clipaudio(cid), t, 0, g)
# ================= the arrangement =================
t = 0.0
mark('intro: the guitar, thunder far off', t)
band(0, 4, t); thunder('fx-thunder-far', t + 0.5, 0.7); fx(0, 4, t); kit(2, t + 2 * BAR, palmas=False); t += 4 * BAR
mark("Tybalt's theme: violin", t)
band(4, 24, t); fx(4, 24, t); kit(24, t)
lead('vn', VN, 'tybalt', CH[4:20], t, 0, -0.1); lead('fl', FL, 'tybalt', CH[20:28], t + 16 * BAR, 12, 0.2, 0.9); lead('vn', VN, 'tybalt', CH[20:28], t + 16 * BAR, 0, -0.1, 0.6)
t += 24 * BAR
mark('the hook: violin and flute in octaves', t)
band(28, 8, t); kit(8, t, 1.1); lead('vn', VN, 'hook', CH[28:36], t, 0, -0.15); lead('fl', FL, 'hook', CH[28:36], t, 12, 0.2, 0.7); t += 8 * BAR
mark("the break: the song's guitar and flute", t)
band(36, 4, t); kit(4, t, 0.8, fills=False); t += 4 * BAR
mark("Romeo's theme: cello", t)
band(40, 12, t); fx(40, 12, t); kit(12, t, 0.9); lead('vcm', VC, 'romeo', CH[40:52], t, -12, 0.1); lead('vn', VN, 'romeo', CH[44:52], t + 4 * BAR, 12, -0.15, 0.45)
t += 12 * BAR
mark('the crowd gathers: Roar of the Crowd, the band', t)
t += other('roar', 10, 8, t)
mark('the duel: the drum corps, the blades, violin and flute trading runs', t)
DUEL = (t, t + 16 * BAR)                           # Ian: "the duel should hit louder and harder"
band(4, 16, t, 0.8); DR.cadence(CORPS, t, BPM, 15, dyn=lambda b: 0.88 + 0.008 * b, roll_end=True); kit(16, t, 1.15, fills=False, palmas=False)
CRASH = [DR.load(f) for f in sorted(glob.glob(f'{V}/Percussion/cymbal-crash1*.wav'))] or [DR.load(f) for f in sorted(glob.glob(f'{V}/Percussion/susCymb1-hit*.wav'))]
for b in (0, 4, 8, 12, 15.5): KIT.hit(t + b * BAR, DR.norm(CRASH[int(b) % len(CRASH)]) * 0.55, 'tam')
for b in range(0, 16, 2): CORPS.hit(t + b * BAR, DR.tenor(2, 1.0), 'ten'); CORPS.hit(t + b * BAR, DR.bass(1.0), 'bd')
for b in range(16):
    lead('vn' if b % 2 == 0 else 'fl', VN if b % 2 == 0 else FL, 'duel', [CH[4 + b]], t + b * BAR, 0 if b % 2 == 0 else 12, -0.2 if b % 2 == 0 else 0.25, 0.85)
    c = ['fx-blade-1', 'fx-blade-3', 'fx-blade-5', 'fx-blade-7', 'fx-blade-r1', 'fx-blade-r2', 'fx-blade-2', 'fx-blade-4'][b % 8]   # a clash every bar
    place('blade', clipaudio(c), t + b * BAR, 0.3 * (-1) ** b, 1.25)
    if b % 4 == 3: place('blade', clipaudio(['fx-blade-6', 'fx-blade-r3'][b // 4 % 2]), t + b * BAR + 2.5 * B, -0.3 * (-1) ** b, 1.15)
place('blade', clipaudio('fx-draw-2'), t - 0.8, 0.2)
t += 16 * BAR
mark("the gallop: Fortune's Fool, the duel strings, faster", t)
FB = 132.07; FBAR = 240 / FB; t1 = t + 16 * FBAR
other('fool', 21, 31, t, fo=0.5)
lead('vn', VN, 'tybalt', ['Am'] * 8, t + 8 * FBAR, 5, -0.15, 0.85, bpm=FB)            # Tybalt's theme, a fourth up in D minor
DR.cadence(CORPS, t1, FB, 15, dyn=lambda b: 0.6 + 0.025 * b, roll_end=True)
lead('vn', VN, 'hook', ['Am'] * 15, t1, 5, -0.2, 0.8, bpm=FB); lead('fl', FL, 'hook', ['Am'] * 15, t1, 17, 0.25, 0.55, bpm=FB)
for k, b in enumerate((0, 4, 8, 10, 12, 13, 14)):
    place('blade', clipaudio(['fx-blade-1', 'fx-blade-5', 'fx-blade-r1', 'fx-blade-3', 'fx-blade-r2', 'fx-blade-7', 'fx-blade-4'][k]), t1 + b * FBAR, 0.3 * (-1) ** k, 1.1)
t += 31 * FBAR; DUEL = (DUEL[0], t); KIT.hit(t, DR.norm(CRASH[0]) * 0.6, 'tam')
mark('the rain: the drums stop, the storm breaks, the violin alone', t)
band(52, 8, t); thunder('fx-thunder-1', t - 0.5, 1.0); place('rain', fade(clipaudio('fx-rain-1'), 3, 4), t + 1.0, 0, 1.0)
lead('vn', VN, 'romeo', CH[52:60], t, 12, -0.05, 0.95); thunder('fx-thunder-2', t + 6 * BAR, 0.7); t += 8 * BAR
mark('the lovers remembered: Star-Crossed Lover, lute and flute, then the dance', t)
SBAR = 2.0
other('star', 0, 12, t, g=3.2, fi=0.6, fo=0.12); lead('vcm', VC, 'romeo', ['Am'], t + 11 * SBAR, -12, 0.1, 0.8, bpm=120)
t += 12 * SBAR; t += other('star', 44, 8, t, g=0.85, fo=0.12)
mark("the break again: the song's guitar and flute", t)
band(36, 4, t); kit(4, t, 0.7, fills=False); t += 4 * BAR
mark("Tybalt's theme again: flute, then violin", t)
band(4, 16, t); fx(4, 16, t); kit(16, t); lead('fl', FL, 'tybalt', CH[4:12], t, 12, 0.2); lead('vn', VN, 'tybalt', CH[12:20], t + 8 * BAR, 0, -0.1); t += 16 * BAR
mark('the hook again: violin and flute, the corps', t)
band(60, 8, t); kit(8, t, 1.1); DR.cadence(CORPS, t, BPM, 8, dyn=lambda b: 0.55, roll_end=False)
lead('vn', VN, 'hook', CH[60:68], t, 0, -0.15); lead('fl', FL, 'hook', CH[60:68], t, 12, 0.2, 0.7); t += 8 * BAR
mark("Romeo's theme: violin, high", t)
band(40, 12, t); fx(40, 12, t); kit(12, t); lead('vn', VN, 'romeo', CH[40:52], t, 12, -0.1); lead('vcm', VC, 'romeo', CH[40:52], t, -12, 0.15, 0.5); t += 8 * BAR + 4 * BAR
mark('the corps alone: Capulet and Paris trading, the blades', t)
DR.trade(CORPS, t, BPM, 8)
for k, c in enumerate(['fx-blade-2', 'fx-blade-4', 'fx-blade-6', 'fx-blade-r3']): place('blade', clipaudio(c), t + (2 * k + 1.5) * BAR, 0.3 * (-1) ** k)
t += 8 * BAR
mark('the guitar solo: Star-Crossed Lover', t)
t += other('solo', 80, 8, t, fo=0.3)
mark('the last hook and the tag: everyone', t)
band(60, 11, t); kit(11, t, 1.2); DR.cadence(CORPS, t, BPM, 11, dyn=lambda b: 0.75, roll_end=True)
lead('vn', VN, 'hook', CH[60:68], t, 0, -0.15); lead('fl', FL, 'hook', CH[60:68], t, 12, 0.2, 0.75)
lead('vn', VN, 'tybalt', CH[68:71], t + 8 * BAR, 0, -0.15); lead('fl', FL, 'tybalt', CH[68:71], t + 8 * BAR, 12, 0.2, 0.7)
place('blade', clipaudio('fx-draw-6'), t + 10.5 * BAR, 0.1); place('blade', clipaudio('fx-blade-r3'), t + 11 * BAR - 0.05, -0.1)
t += 11 * BAR
mark('the end: the rain and the bells, the violin last', t)
band(71, 2, t, fo=1.5); place('rain', fade(clipaudio('fx-rain-2'), 2, 6), t, 0, 1.0); thunder('fx-thunder-3', t + 3, 0.6)
for k, c in enumerate(['fx-bell-1', 'fx-bell-2', 'fx-bell-3', 'fx-bell-4']): place('bell', clipaudio(c), t + 1 + k * 4 * B * 2, 0, 0.9 - 0.1 * k)
lead('vn', VN, 'romeo', ['Am', 'Dm', 'E', 'Am'], t + 2 * BAR, 12, -0.05, 0.8, last=True)
T_END = t + 28
# ================= the mix =================
mix['kit'] += KIT.out[:L]; mix['corps'] += CORPS.out[:L]
lev = {'band': -20, 'vn': -21, 'fl': -23, 'vcm': -22, 'kit': -24, 'corps': -23, 'blade': -23, 'rain': -30, 'thunder': -25, 'bell': -25, 'roar': -16.5, 'fool': -19.5, 'star': -19, 'solo': -16.5}   # levels while playing
wet = {'band': 0.15, 'vn': 0.3, 'fl': 0.3, 'vcm': 0.3, 'kit': 0.2, 'corps': 0.3, 'blade': 0.25, 'rain': 0.0, 'thunder': 0.0, 'bell': 0.6, 'roar': 0.18, 'fool': 0.18, 'star': 0.2, 'solo': 0.15}
out = np.zeros((L + 8 * SR, 2))
for k, x in mix.items():
    if not np.any(x): continue
    act = np.abs(x).max(1) > 1e-4; x = x / max(np.sqrt(np.mean(x[act] ** 2)), 1e-9) * 10 ** (lev[k] / 20); w = inside(x, wet=wet[k], dry=0.85) if wet[k] else x
    out[:len(w)] += w[:len(out)]
out = out[:int(T_END * SR)]; fo = int(6 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out *= 10 ** (-17.0 / 20) / np.sqrt(np.mean(out ** 2))
env = np.ones(len(out)); a, b = int(DUEL[0] * SR), int(DUEL[1] * SR); r = int(0.4 * SR); env[a:b] = 10 ** (4 / 20); env[a - r:a] = np.linspace(1, 10 ** (4 / 20), r); env[b:b + r] = np.linspace(10 ** (4 / 20), 1, r)
out *= env[:, None]                                   # the duel sits 4 dB above the rest
OUT = sys.argv[1]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'alimiter=limit=0.86:level=disabled', '-ar', '44100',
                *(['-c:a', 'flac'] if OUT.endswith('.flac') else ['-c:a', 'libmp3lame', '-b:a', '192k']), OUT], input=out.astype(np.float32).tobytes(), check=True)
json.dump(SEC, open('/tmp/zi/pc-sections.json', 'w'))
print('length', round(T_END, 1)); [print(' ', '%d:%04.1f' % (s // 60, s % 60), n) for s, n in SEC]
