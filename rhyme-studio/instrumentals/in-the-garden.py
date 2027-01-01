# In the Garden — instrumental (Ian, 1 Jan 2027: "lets start with In the Garden: flutes, cello, boys choir, violin?").
# The melody is Juliet's own, as she sang it (take 1): her notes pitch-tracked and snapped to A-flat major, her phrasing kept.
# Real recorded instruments (VSCO 2 CE, CC0): flute (susvib), solo violin (arco vib), cello section (susvib), harp.
# The boys' choir: the Berlin Staats- und Domchor, Mass in the Eighth Mode (1926, public domain), far off in San Zeno,
# at the start and the end (it sings its own chant; it never sounds under the hymn, so the keys never meet).
#   0:00 the choir far off · 0:12 harp · verse 1 flute · refrain 1 violin (flute holding) · verse 2 cello (flute above)
#   · refrain 2 violin and flute in octaves, a slowing last phrase · harp's last chord · the choir again, fading
import sys, json, glob, re, subprocess, numpy as np, librosa, soundfile as sf
sys.path.insert(0, '/home/claude/Amenti-Readings/rhyme-studio/san-zeno-suite')
from suite_lib import inside, lp, hp, norm, dec, SR
rng = np.random.default_rng(3)
V = '/tmp/vsco'
BPM = 92; B = 60 / BPM; BAR = 4 * B
# ---- sample banks: every file, its real pitch measured once
NOTE = re.compile(r'_([A-G]#?b?)(-?\d)')
def bank(pattern, prefer=None):
    out = []
    for f in sorted(glob.glob(pattern)):
        if prefer and not any(p in f for p in prefer): continue
        m = NOTE.search(f.split('/')[-1].replace('s_', '#_'))
        if not m: continue
        out.append(f)
    return out
CACHE = {}
def measured(f):
    if f in CACHE: return CACHE[f]
    x, sr = sf.read(f, dtype='float32', always_2d=True); x = x.mean(1)
    seg = x[int(0.15 * sr):int(1.4 * sr)]
    f0, vf, _ = librosa.pyin(librosa.resample(seg, orig_sr=sr, target_sr=22050), fmin=40, fmax=2500, sr=22050, frame_length=2048)
    mid = float(np.nanmedian(librosa.hz_to_midi(f0[vf]))) if np.any(vf) else None
    CACHE[f] = mid; return mid
def load(f):
    x, sr = sf.read(f, dtype='float32', always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)
    if sr != SR: x = librosa.resample(x.T, orig_sr=sr, target_sr=SR).T
    i = int(np.argmax(np.abs(x).max(1) > 0.02 * np.abs(x).max())); return x[max(0, i - 60):].astype(float)
FL = bank(f'{V}/Woodwinds/Flute/susvib/*.wav')
VN = bank(f'{V}/Strings/Solo Violin/Arco Vib/*.wav', prefer=['_p.wav', '_mp'] ) or bank(f'{V}/Strings/Solo Violin/Arco Vib/*.wav')
VC = bank(f'{V}/Strings/Cello Section/susvib/*.wav')
HP = bank(f'{V}/Strings/Harp/*.wav')
def namemidi(f):
    m = NOTE.search(f.split('/')[-1]); return librosa.note_to_midi(m.group(1) + m.group(2))
OFFS = {}
def true_pitch(banklist, f):
    # a bank's names may be an octave off; a single reading may be an octave wrong (pyin): trust readings that agree
    k = id(banklist)
    if k not in OFFS:
        d = [round((measured(g) - namemidi(g)) / 12) * 12 for g in banklist if measured(g) is not None]
        OFFS[k] = int(np.median(d)) if d else 0
    exp = namemidi(f) + OFFS[k]; p = measured(f)
    return p if (p is not None and abs(p - exp) <= 1.5) else exp
def nearest(banklist, midi):
    best = None
    for f in banklist:
        p = true_pitch(banklist, f)
        if best is None or abs(p - midi) < abs(best[1] - midi): best = (f, p)
    return best
SCACHE = {}
def note(banklist, midi, dur, rel=0.35, att=0.06, vel=1.0):
    k = (id(banklist), midi)
    if k not in SCACHE:
        f, p = nearest(banklist, midi); x = load(f)
        shift = midi - p
        if abs(shift) > 0.02:                                   # resample, like a sampler does (a few semitones at most)
            r = 2 ** (shift / 12); x = librosa.resample(x.T, orig_sr=SR * r, target_sr=SR).T
        SCACHE[k] = x
    x = SCACHE[k]; n = min(len(x), int((dur + rel) * SR)); y = x[:n].copy()
    a = int(att * SR); y[:a] *= np.linspace(0, 1, a)[:, None]
    r = int(rel * SR); y[-r:] *= np.linspace(1, 0, r)[:, None] ** 1.5
    return y * vel
# ---- Juliet's melody (pitch-tracked from her take), the chords per bar
MEL = json.load(open('/tmp/itg/melody.json'))          # [song_time, midi, dur, clip]
S = json.load(open('/home/claude/Amenti-Readings/rhyme-studio/in-the-garden/takes/take-1/song.json'))
CH = S['chords']
VERSE0, REFR0 = 2 * BAR, 10 * BAR                        # where verse and refrain start in her take
verse = [(t - VERSE0, m, d) for t, m, d, c in MEL if c.startswith('J-v')]
refr = [(t - REFR0, m, d) for t, m, d, c in MEL if c.startswith('J-r')]
def legato(ns, end):
    out = []
    for i, (t, m, d) in enumerate(ns):
        nxt = ns[i + 1][0] if i + 1 < len(ns) else end
        out.append((t, m, max(d, min(nxt - t, 1.8))))
    return out
verse = legato(verse, 8 * BAR); refr = legato(refr, 8 * BAR)
ROOT = {'Ab': 44, 'Eb7': 39, 'Ab7': 44, 'Db': 37, 'Bb7': 34, 'Eb': 39}
TONES = {'Ab': [0, 4, 7], 'Ab7': [0, 4, 7, 10], 'Eb7': [0, 4, 7, 10], 'Db': [0, 4, 7], 'Bb7': [0, 4, 7, 10], 'Eb': [0, 4, 7]}
TOTAL = 400
L = int(TOTAL * SR); mix = {k: np.zeros((L, 2)) for k in ('fl', 'vn', 'vc', 'vcm', 'hp', 'ch')}
def place(track, y, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(L, i + len(y)); l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    mix[track][i:j, 0] += y[:j - i, 0] * l * g; mix[track][i:j, 1] += y[:j - i, 1] * r * g
def melody(track, banklist, ns, t0, shift, pan, g, stretch_last=False):
    for i, (t, m, d) in enumerate(ns):
        tt = t0 + t; dd = d
        if stretch_last and t > 6 * BAR: tt = t0 + 6 * BAR + (t - 6 * BAR) * 1.35; dd = d * 1.35   # the last phrase slows
        place(track, note(banklist, m + shift, dd, vel=1.0 + rng.normal(0, 0.05)), tt + rng.normal(0, 0.01), pan, g)
PATS = [[0, 2, 1, 3, 2, 1, 3, 2], [0, 1, 2, 3, 2, 1, 2, 3], [0, 2, 3, 2, 1, 2, 3, 2], [3, 2, 1, 0, 1, 2, 3, 2]]
def harp_bars(chords, t0, g=1.0, last_slow=False, ks=0, pat=0, up=0):
    for b, c in enumerate(chords):
        if not c: continue
        r = ROOT[c] + 12 + ks + up; ts = [r + k for k in TONES[c][:3]] + [r + 12]
        P = PATS[(pat + (b if pat >= 1 else 0)) % len(PATS)]
        slow = last_slow and b >= 6
        tb = t0 + b * BAR + (BAR * 0.35 * (b - 6) if (last_slow and b >= 7) else 0)
        step = B / 2 * (1.35 if slow else 1)
        for k, i in enumerate(P):
            place('hp', note(HP, ts[i], 2.2, rel=1.2, att=0.005, vel=0.75 if k else 0.95), tb + k * step, -0.25 + 0.12 * (k % 3), g)
def cello_bars(chords, t0, g=1.0, last_slow=False, ks=0):
    for b, c in enumerate(chords):
        if not c: continue
        dur = BAR * (1.35 if (last_slow and b >= 6) else 1) + 0.15
        tb = t0 + b * BAR + (BAR * 0.35 * (b - 6) if (last_slow and b >= 7) else 0)
        m = ROOT[c] + ks; m = m if m >= 43 else m + 12
        place('vc', note(VC, m, dur, rel=0.6, att=0.18), tb, 0.2, g)
def held(track, banklist, chords, t0, octave_base, pan, g, ks=0, tone=1):
    for b, c in enumerate(chords):
        if not c: continue
        r = (ROOT[c] + ks) % 12; pc = (r + TONES[c][tone]) % 12
        m = octave_base + ((pc - octave_base) % 12)
        place(track, note(banklist, m, BAR + 0.2, rel=0.5, att=0.25, vel=0.6), t0 + b * BAR, pan, g)
VCH = CH[2:10]; RCH = CH[10:18]
t = 18.0                                                  # after the choir's opening
harp_bars(CH[0:2], t); cello_bars(CH[0:2], t, 0.7); t += 2 * BAR
SEC = []
def mark(name): SEC.append((round(t, 1), name))
# 1 verse — the flute
mark('verse: flute'); melody('fl', FL, verse, t, 24, 0.15, 1.0); harp_bars(VCH, t); cello_bars(VCH, t); t += 8 * BAR
# 2 refrain — the violin, the flute holding the thirds above
mark('refrain: violin'); melody('vn', VN, refr, t, 12, -0.1, 1.0); held('fl', FL, RCH, t, 77, 0.2, 0.55); harp_bars(RCH, t); cello_bars(RCH, t); t += 8 * BAR
# 3 harp interlude — the harp alone over the verse chords, the cello holding
mark('harp interlude'); harp_bars(VCH, t, 1.1, pat=1, up=0); harp_bars(VCH, t + B / 4, 0.45, pat=2, up=12); cello_bars(VCH, t, 0.8); t += 8 * BAR
# 4 verse — the cello sings it, the flute floats above
mark('verse: cello'); melody('vcm', VC, verse, t, 0, 0.1, 1.0); held('fl', FL, VCH, t, 79, 0.25, 0.5); harp_bars(VCH, t, 1.0); t += 8 * BAR
# 5 refrain — violin, with the flute answering in thirds, cello beneath
mark('refrain: violin and flute'); melody('vn', VN, refr, t, 12, -0.15, 1.0); held('fl', FL, RCH, t, 76, 0.2, 0.6, tone=1); harp_bars(RCH, t, pat=3); cello_bars(RCH, t); t += 8 * BAR
# 6 interlude — cello and harp alone, the cello's long notes walking the chords
mark('cello interlude'); held('vcm', VC, RCH, t, 55, 0.1, 0.9, tone=1); harp_bars(RCH, t, 0.9, pat=1); t += 8 * BAR
# 7 verse — flute and cello in duet (the cello on the fifths beneath)
mark('verse: flute and cello'); melody('fl', FL, verse, t, 24, 0.15, 1.0); held('vcm', VC, VCH, t, 50, 0.1, 0.8, tone=2); harp_bars(VCH, t, 0.9, pat=2); cello_bars(VCH, t, 0.8); t += 8 * BAR
# 7b refrain — the flute, the cello beneath and the harp rippling higher
mark('refrain: flute'); melody('fl', FL, refr, t, 24, 0.15, 0.95); harp_bars(RCH, t, 0.9, pat=3, up=12); cello_bars(RCH, t, 0.9); t += 8 * BAR
# 8 refrain — the violin alone with the harp, quiet, before the lift
mark('refrain: violin alone'); melody('vn', VN, refr, t, 12, -0.1, 0.85); harp_bars(RCH, t, 0.8, pat=0); t += 8 * BAR
# 9 the lift — up a half step: the verse on violin, flute and cello holding
mark('harp and flute interlude'); harp_bars(VCH, t, 1.0, pat=2, up=0); held('fl', FL, VCH, t, 79, 0.25, 0.5, tone=1); cello_bars(VCH, t, 0.6); t += 8 * BAR
mark('verse: cello and violin'); melody('vcm', VC, verse, t, 0, 0.1, 1.0); held('vn', VN, VCH, t, 74, -0.15, 0.5, tone=2); harp_bars(VCH, t, 0.9, pat=1); t += 8 * BAR
mark('refrain: the whole band'); melody('vn', VN, refr, t, 12, -0.15, 1.0); melody('fl', FL, refr, t, 24, 0.2, 0.55); harp_bars(RCH, t, 1.0, pat=3); cello_bars(RCH, t, 1.0); t += 8 * BAR
KS = 1
mark('verse, a half step up: violin'); melody('vn', VN, verse, t, 12 + KS, -0.1, 1.0); held('fl', FL, VCH, t, 78, 0.2, 0.55, ks=KS); harp_bars(VCH, t, ks=KS, pat=1); cello_bars(VCH, t, ks=KS); t += 8 * BAR
# 10 last refrain — violin and flute in octaves, the last phrase slowing
mark('last refrain: violin and flute'); melody('vn', VN, refr, t, 12 + KS, -0.15, 0.95, stretch_last=True); melody('fl', FL, refr, t, 24 + KS, 0.2, 0.7, stretch_last=True)
harp_bars(RCH, t, 1.0, last_slow=True, ks=KS); cello_bars(RCH, t, 1.0, last_slow=True, ks=KS)
t_end = t + 8 * BAR + 2 * BAR * 0.35
mark('the last chord')
for k, m in enumerate([45, 52, 57, 61, 64, 69]): place('hp', note(HP, m, 4, rel=2.5, att=0.005, vel=0.8), t_end + k * 0.07, -0.2 + 0.08 * k)
place('vc', note(VC, 45, 6.5, rel=2.5, att=0.2), t_end, 0.2); place('vn', note(VN, 73, 6.0, rel=2.5, att=0.3, vel=0.8), t_end + 0.1, -0.15)
place('fl', note(FL, 81, 6.0, rel=2.5, att=0.3, vel=0.6), t_end + 0.1, 0.2)
t_final = t_end + 7.5
# ---- the boys' choir, far off in the basilica (the part Ian chose, tape-speed to concert pitch)
ch = dec('/tmp/itg/berlin.mp3', 7, None).mean(1)
R = 2 ** (-.49 / 12)
def choir(a, b):
    y = librosa.resample(ch[int(a * SR):int(b * SR)].astype(np.float32), orig_sr=int(round(SR * R)), target_sr=SR).astype(float)
    y = lp(hp(y, 200), 3200); y = np.stack([y, y], 1); y = norm(y, -26)
    f = int(3 * SR); y[:f] *= np.linspace(0, 1, f)[:, None]; f = int(4 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    return y
c1 = choir(115, 135); place('ch', c1, 0.0)                      # the opening
c2 = choir(128, 160); place('ch', c2, t_final - 1.0, 0.0, 2.2)            # the ending, fading far off
T_ALL = t_final - 1.0 + len(c2) / SR + 1.0
# ---- the room: everything in San Zeno's nave; the choir deepest in it
lev = {'fl': -21, 'vn': -20, 'vc': -21, 'vcm': -18.5, 'hp': -23, 'ch': 0}
out = np.zeros((L + SR * 8, 2))
for k, x in mix.items():
    if k != 'ch': x = norm(x, lev[k]) if np.any(x) else x
    w = inside(x, wet=1.0 if k == 'ch' else 0.55, dry=0.2 if k == 'ch' else 0.75)
    out[:len(w)] += w[:len(out)]
out = out[:int(T_ALL * SR)]
fo = int(3 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/in-the-garden-instrumental-v1.mp3'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af',
                'loudnorm=I=-18:TP=-1.5:LRA=14,alimiter=limit=0.86:level=disabled', '-ar', '44100', *(['-c:a', 'flac'] if OUT.endswith('.flac') else ['-c:a', 'libmp3lame', '-b:a', '192k']), OUT],
               input=out.astype(np.float32).tobytes(), check=True)
print('length', round(T_ALL, 1), SEC); print('pitches', {k.split('/')[-1]: (round(v, 1) if v else v) for k, v in CACHE.items()})
