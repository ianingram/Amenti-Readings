#!/usr/bin/env python3
"""A Tale of Two Cities: the title song (v2, 11 Dec: Ian heard it as Spanish; the A-major turnarounds,
the Andalusian Bb–A close, the tambourine and the solo violin are gone; English hymn-like moves to C and F)
The title song for the Amenti Studios page · 11 Dec 2026.
Ian: the old suite was "1234 all the way through"; he asked for a breakbeat in 4/4,
a chord progression, a verse and a chorus. So this is a song, not a suite:
  intro 12 bars (v12: the effects re-placed on the current pictures and louder where the story is loud; v3: the beat waits 4 bars longer; v4: Dickens speaks the opening couplets, and the book's sound effects sit under the pictures; v5: spoken lines in the intro, the bridge and the outro; v6: a classical guitar solo in place of chorus 2; v7: the solo gentler, no river at the start, winter of despair a bar later; v8: no fountain under France; v9: no water anywhere, the first spoken line later; v10: "You are recalled to life!" in the last chorus; v11: the spoken lines four bars apart, no repeats) · verse 16 · chorus 8 · verse 16 · chorus 8 · bridge 8 (the Terror,
  half-time) · last chorus 16 · outro 6 (Carton's farewell, F major)
D minor, 88 bpm, a swung breakbeat (synthesised kick and hats, the VSCO side drum).
The chorus hook is the book's own motif, "Recalled to Life" (fifth below, root, second,
third, rising), on the violins. Strings, piano, timpani, cymbals: VSCO 2 CE (CC0).
Writes theme-two-cities.mp3 (on the door as theme-two-cities-song-20261212k.mp3: door names are never reused) and prints where each section starts (the page's scenes follow it).
usage: build-song.py [out dir]   (needs VSCO 2 CE at /tmp/vsco)"""
import sys, os, glob, re, subprocess
import numpy as np, scipy.signal as sg, scipy.io.wavfile as wv
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = (sys.argv[1] if len(sys.argv) > 1 else HERE).rstrip('/') + '/'
JR = os.path.join(HERE, '..', '..', 'dracula', 'sound', 'build-journey.py')
SR = 44100
sys.argv = [sys.argv[0], OUTDIR]
exec(open(JR).read().split('# ── the form')[0])
rng = np.random.default_rng(1775)

# ── the piano: VSCO Upright, one sample every 4 semitones (file i = key 21 + 2i)
PIANO = {}
for f in glob.glob(V + 'Keys/Upright Piano/Player_dyn*_rr1_*.wav'):
    m = re.search(r'dyn(\d)_rr1_(\d+)', f); PIANO.setdefault(int(m.group(1)), {})[21 + 2 * int(m.group(2))] = f
def piano(m, dur, dyn=2):
    b = PIANO[dyn]; k = min(b, key=lambda x: abs(x - m)); x = load(b[k], m - k)
    n = min(len(x), int(dur * SR)); y = x[:n].copy(); r = min(int(0.25 * SR), n // 2); y[-r:] *= np.linspace(1, 0, r); return y

# ── the kit
def kick(g=1.0):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 44 + 120 * np.exp(-t * 32); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 9.0) + 0.35 * np.exp(-t * 400) * rng.standard_normal(n)
    return (np.tanh(1.6 * x) * g).astype(np.float32)
SN = [load(V + 'Percussion/Snare2-HitSN_v%d_rr%d_Sum.wav' % (v, r)) for v in (5, 7, 9) for r in (1, 2)]
def snare(g=1.0, k=0):
    s = SN[k % len(SN)]; n = int(0.35 * SR); t = np.arange(n) / SR
    body = np.zeros(n, np.float32); m = min(n, len(s)); body[:m] = s[:m] / (np.abs(s).max() + 1e-9)
    crack = hp(rng.standard_normal(n).astype(np.float32), 1800) * np.exp(-t * 22) * 0.55
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28) * 0.4
    return ((body * 0.8 + crack + tone) * g).astype(np.float32)
def hat(g=1.0, open_=False):
    n = int((0.45 if open_ else 0.08) * SR); t = np.arange(n) / SR
    x = hp(hp(rng.standard_normal(n).astype(np.float32), 7000), 7000) * np.exp(-t * (9 if open_ else 70))
    return (x * g).astype(np.float32)
def crash(g=0.5): return load(V + 'Percussion/cymbal-crash1_mf_rr%d.wav' % (1 + int(rng.integers(2)))) * g
def tamb(g=0.3, k=0):
    fs = sorted(glob.glob(V + 'Percussion/Tamb1-Hit*.wav')); return load(fs[k % len(fs)]) * g
def roll(d, g=0.5):
    fs = sorted(glob.glob(V + 'Percussion/Snare2-rollSN*.wav')); x = load(fs[0]); n = int(d * SR)
    y = np.zeros(n, np.float32); m = min(n, len(x)); y[:m] = x[:m]; return y * np.linspace(0.1, 1, n) ** 1.5 * g
TIMP = (V + 'Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav', 41.5)
def timp(m, g): return load(TIMP[0], m - TIMP[1]) * g

# ── harmony
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), 'sus': (0, 5, 7), '7': (0, 4, 7, 10)}
def parse(c):
    r = c[:2] if len(c) > 1 and c[1] in '#b' else c[:1]; return NOTE[r], QUAL[c[len(r):]]
def voicing(prev, root, q, lo=55, hi=76):
    pcs = [(root + i) % 12 for i in q]; cands = [m for m in range(lo, hi + 1) if m % 12 in pcs]
    if prev is None: prev = [60, 64, 67, 72]
    out = []
    for p in prev:
        out.append(min((m for m in cands if m not in out), key=lambda m: abs(m - p) + (0.6 if m % 12 in [x % 12 for x in out] else 0)))
    for pc in pcs[:3]:
        if pc not in [m % 12 for m in out]:
            i = max(range(len(out)), key=lambda i: [x % 12 for x in out].count(out[i] % 12))
            out[i] = min((m for m in cands if m % 12 == pc), key=lambda m: abs(m - out[i]))
    return sorted(out)

# ── the form: (name, chords one per bar, drums, strings level, melody)
def motif(b, root, minor=False, beats=(1.5, 1, 1, 4.5)):
    third = 3 if minor else 4; out = []; t = 0.0
    for m, d in zip((root - 5, root, root + 2, root + third), beats): out.append((b, t, m, d)); t += d
    return out
def ph(b, notes):                 # notes: (beat, midi, beats) within bar b onward
    return [(b, t, m, d) for (t, m, d) in notes]
VA = [[(0, 69, 1), (1, 74, 1), (2, 76, .5), (2.5, 77, 1.5)], [(0, 77, 1), (1, 74, 1), (2, 70, 2)],
      [(0, 72, 1), (1, 69, .5), (1.5, 72, .5), (2, 77, 2)], [(0, 76, 1), (1, 74, .5), (1.5, 72, .5), (2, 76, 2)]]
VB = [[(0, 69, 1), (1, 74, 1), (2, 77, 1), (3, 81, 1)], [(0, 79, 1.5), (1.5, 77, .5), (2, 74, 2)],
      [(0, 70, 1), (1, 74, 1), (2, 79, 1), (3, 77, 1)], [(0, 76, 2), (2, 72, 2)]]
def verse_mel(b0):
    out = []
    for k, phrase in enumerate((VA, VB, VA, VB)):
        for i, bar in enumerate(phrase): out += ph(b0 + 4 * k + i, bar)
    return out
def chorus_mel(b0):
    return (motif(b0, 77) + motif(b0 + 2, 74, True)
            + [(b0 + 4, 0, 72, 1.5), (b0 + 4, 1.5, 77, 1), (b0 + 4, 2.5, 79, 1), (b0 + 4, 3.5, 81, 2.5), (b0 + 5, 2, 84, 2),
               (b0 + 6, 0, 82, 2), (b0 + 6, 2, 81, 1), (b0 + 6, 3, 79, 1), (b0 + 7, 0, 79, 2), (b0 + 7, 2, 76, 2)])
VERSE = 'Dm Bb F C Dm Bb Gm C Dm Bb F C Gm Bb F C'.split()
CHORUS = 'F C Dm Bb F C Bb C'.split()
FORM = [
    ('intro',  'Dm Bb F C Dm Bb Gm C Dm Bb F C'.split(), 'none',  0.55),
    ('verse',  VERSE,  'break', 0.45),
    ('chorus', CHORUS, 'full',  1.0),
    ('verse',  VERSE,  'break2', 0.5),
    ('solo',   'Dm C Bb A Dm C Bb A'.split(), 'break', 0.7),   # v6: a classical Spanish guitar solo in place of chorus 2
    ('bridge', 'Gm Dm Bb F Gm Dm C C'.split(), 'half', 0.8),
    ('chorus', CHORUS + CHORUS, 'full2', 1.1),
    ('outro',  'F Bb F C F F'.split(), 'none', 0.9),
]
BPM = 88; BEAT = 60 / BPM; BAR = 4 * BEAT; S16 = BEAT / 4; SWING = 0.12 * S16; T0 = 0.2
NB = sum(len(c) for _, c, _, _ in FORM); L = T0 + NB * BAR + 6.0; N = int(L * SR)
st = {k: np.zeros(N, np.float32) for k in ('drums', 'bass', 'piano', 'pad', 'lead', 'fx')}
def at(b, step=0, beat=None):
    if beat is not None: return T0 + b * BAR + beat * BEAT
    return T0 + b * BAR + step * S16 + (SWING if step % 2 else 0)

def drums(kind, b, i, n):
    d = st['drums']; last = i == n - 1; fill = (i % 4 == 3)
    if kind in ('break', 'break2', 'full', 'full2'):
        K = [0, 10] + ([3] if i % 2 else [7]) ; S = [4, 12]; G = [7, 9, 15] if i % 2 == 0 else [6, 14]
        for s in K: put(d, kick(1.0 if s == 0 else 0.8), at(b, s))
        for s in S: put(d, snare(0.9, b + s), at(b, s))
        for s in G: put(d, snare(0.22, b + s + 1), at(b, s))
        for s in range(0, 16, 2): put(d, hat(0.32 if s % 4 else 0.42), at(b, s))
        if kind in ('break2', 'full', 'full2'):
            for s in range(1, 16, 2): put(d, hat(0.16), at(b, s))
        if kind in ('full', 'full2'):
            if i % 4 == 0: put(d, crash(0.45), at(b, 0))
        if i % 4 == 1: put(d, hat(0.3, True), at(b, 14))
        if fill and not last:
            for s, g in ((13, .35), (14, .5), (15, .65)): put(d, snare(g, b + s), at(b, s))
        if last: put(d, roll(2 * BEAT, 0.55), at(b, 8))
    elif kind == 'half':                                   # the Terror: half-time, a timpani tolling
        put(d, kick(1.0), at(b, 0)); put(d, kick(0.7), at(b, 11)); put(d, snare(1.0, b), at(b, 8))
        for s in range(0, 16, 4): put(d, hat(0.22), at(b, s))
        if last: put(d, roll(4 * BEAT, 0.7), at(b, 0))

def bass(kind, b, root):
    r = 38 + (root - 2) % 12                                # D2..C#3
    f = 440 * 2 ** ((r - 69) / 12)
    def note(dur, g):
        n = int(dur * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.12 * sg.sawtooth(2 * np.pi * f * t)
        env = np.minimum(1, t / 0.008) * np.exp(-t * 1.2); r_ = min(int(0.03 * SR), n // 3); env[-r_:] *= np.linspace(1, 0, r_)
        return lp((x * env).astype(np.float32), 420) * g
    if kind in ('break', 'break2', 'full', 'full2'):
        for s, d_, g in ((0, 5, 1.0), (6, 2, .6), (10, 4, .85), (14, 2, .6)): put(st['bass'], note(d_ * S16, g), at(b, s))
    elif kind == 'half':
        put(st['bass'], note(BAR * 0.95, 1.0), at(b, 0))

prev = None; b = 0; MARKS = []; lead = []
for name, chords, kind, lvl in FORM:
    MARKS.append((name, T0 + b * BAR)); n = len(chords)
    if name == 'verse': lead += [(x[0] + b, x[1], x[2], x[3], 'piano') for x in verse_mel(0)]
    if name == 'chorus':
        for r in range(n // 8): lead += [(x[0] + b + 8 * r, x[1], x[2], x[3], 'vln') for x in chorus_mel(0)]
    if name == 'intro': lead += [(x[0] + b + 4, x[1], x[2], x[3], 'piano') for x in motif(0, 74, True)] + [(x[0] + b + 8, x[1], x[2], x[3], 'vln') for x in motif(0, 77)]
    if name == 'bridge': lead += [(x[0] + b, x[1], x[2], x[3], 'vln') for x in motif(0, 67, True) + motif(4, 70)]
    if name == 'outro': lead += [(x[0] + b, x[1], x[2], x[3], 'vln') for x in motif(0, 77, False, (1.5, 1, 1, 8.5))]
    for i, c in enumerate(chords):
        root, q = parse(c); v = voicing(prev, root, q); prev = v; t = at(b)
        # strings: a held chord, cello on the root, swelling
        if not (name == 'intro' and i < 4):
            for j, m in enumerate(v): put(st['pad'], held('vla_sus' if j == 0 else 'vln_sus', m, BAR + 0.5, xf=0.3), t - 0.04, 0.32 * lvl)
            put(st['pad'], held('vc_sus', 48 + (root - 0) % 12 if (48 + root % 12) <= 55 else 36 + root % 12, BAR + 0.5, xf=0.3), t - 0.04, 0.4 * lvl)
        # piano: the chord, syncopated in the verses, on the beat in the chorus
        pv = [m - 12 for m in v[:3]] + [v[-1]]
        hits = {'none': [(0, 4)], 'break': [(0, 1.5), (1.5, 1), (2.5, 1.5)], 'break2': [(0, 1.5), (1.5, 1), (2.5, .5), (3, 1)],
                'full': [(0, 1), (1, 1), (2, 1), (3, 1)], 'full2': [(0, 1), (1, 1), (2, 1), (3, .5), (3.5, .5)], 'half': [(0, 4)]}[kind]
        for (bt, d_) in (hits if name != 'solo' else []):
            for m in pv: put(st['piano'], piano(m, d_ * BEAT + 0.3, 2 if kind != 'none' else 1), at(b, beat=bt), 0.22)
        put(st['piano'], piano(36 + root % 12 if root % 12 >= 2 else 48 + root % 12, BAR, 1), t, 0.16)
        drums(kind, b, i, n); bass(kind, b, root)
        if kind == 'half' and i % 2 == 0: put(st['fx'], timp(38 + (root - 2) % 12, 0.8), t)
        b += 1
    if name in ('chorus',): put(st['fx'], load(V + 'Percussion/susCymb1-cresc-Short_v1.wav') * 0.0, 0)
# a cymbal swell into each chorus and the bridge
for name, t in MARKS:
    if name in ('chorus', 'bridge', 'solo') and t > 4:
        x = load(sorted(glob.glob(V + 'Percussion/susCymb1-cresc-Median*.wav'))[0]); put(st['fx'], x * 0.35, t - len(x) / SR + 0.05)
for (bb, bt, m, d_, inst) in lead:
    t = at(bb, beat=bt)
    if inst == 'piano': put(st['lead'], piano(m, d_ * BEAT + 0.4, 3), t, 0.5)
    elif inst == 'solo':
        x = held('solo', m, d_ * BEAT + 0.3, xf=0.2); a = int(0.04 * SR); x[:a] *= np.linspace(0, 1, a); put(st['lead'], x, t, 0.42)
    else:
        for o, g in ((0, 0.5), (-12, 0.3)):
            x = held('vln_sus' if o == 0 else 'vla_sus', m + o, d_ * BEAT + 0.35, xf=0.25); a = int(0.06 * SR); x[:a] *= np.linspace(0, 1, a)
            put(st['lead'], x, t, g)

# ── the guitar (v6, 12 Dec 2026, Ian: "a solo, some guitar, classical, Spanish style"): nylon-string samples
# from tonejs-instruments (Nicholas Brosowsky, CC BY 3.0, github.com/nbrosowsky/tonejs-instruments).
# Rasgueado strums and a picado line over the Andalusian descent, Dm C Bb A, where chorus 2 was.
GDIR = '/tmp/tji/samples/guitar-nylon/'
if not os.path.isdir(GDIR):
    subprocess.run('cd /tmp && rm -rf tji && git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/nbrosowsky/tonejs-instruments.git tji && cd tji && git sparse-checkout set --no-cone /samples/guitar-nylon/ && git checkout -q', shell=True, check=True)
PC = {'C': 0, 'Cs': 1, 'D': 2, 'Ds': 3, 'E': 4, 'F': 5, 'Fs': 6, 'G': 7, 'Gs': 8, 'A': 9, 'As': 10, 'B': 11}
GTR = {}
for f in glob.glob(GDIR + '*.wav'):
    m = re.match(r'([A-G]s?)(\d)\.wav$', os.path.basename(f))
    if m: GTR[12 * (int(m.group(2)) + 1) + PC[m.group(1)]] = f
def gtr(m, dur, g=1.0):
    k = min(GTR, key=lambda x: abs(x - m)); x = load(GTR[k], m - k)
    n = min(len(x), int(dur * SR)); y = x[:n].copy(); r = min(int(0.06 * SR), n // 3); y[-r:] *= np.linspace(1, 0, r); return y * g
GV = {'Dm': [50, 57, 62, 65], 'C': [48, 52, 55, 60, 64], 'Bb': [46, 53, 58, 62, 65], 'A': [45, 52, 57, 61, 64]}
SOLO = [[(0, 74, .5), (.5, 76, .5), (1, 77, .5), (1.5, 81, .5), (2, 79, .5), (2.5, 77, .5), (3, 76, .5), (3.5, 74, .5)],
        [(0, 76, .5), (.5, 79, .5), (1, 84, .5), (1.5, 79, .5), (2, 76, .5), (2.5, 74, .5), (3, 74, .25), (3.25, 72, .25), (3.5, 70, .25), (3.75, 69, .25)],
        [(0, 74, .5), (.5, 77, .5), (1, 82, .5), (1.5, 81, .5), (2, 79, .5), (2.5, 77, .5), (3, 74, .5), (3.5, 77, .5)],
        [(0, 76, 2)] + [(2 + .25 * i, m, .25) for i, m in enumerate((77, 76, 74, 73, 74, 76, 77, 79))],
        [(0, 81, 1.5), (1.5, 79, .5), (2, 77, 1), (3, 76, 1)],
        [(0, 79, .5), (.5, 77, .5), (1, 76, .5), (1.5, 74, .5), (2, 72, .5), (2.5, 74, .5), (3, 76, .5), (3.5, 79, .5)],
        [(0, 77, 1.5), (1.5, 74, .5)] + [(2 + .25 * i, m, .25) for i, m in enumerate((70, 72, 74, 77, 76, 74, 72, 70))],
        [(0, 69, .5), (.5, 73, .5), (1, 76, .5), (1.5, 81, .5), (2, 81, 2)]]
st['gtr'] = np.zeros(N, np.float32)
sb = [i for i, (nm, _) in enumerate(MARKS) if nm == 'solo'][0]
b0 = round((MARKS[sb][1] - T0) / BAR)
for i, c in enumerate('Dm C Bb A Dm C Bb A'.split()):
    bb = b0 + i
    # v7 (Ian: "the guitar solo is too much"): fingerpicked, not strummed: bass on 1 and 3, the chord picked in eighths
    v_ = GV[c]
    for bt, m, g in ((0, v_[0], .5), (.5, v_[-3], .28), (1, v_[-2], .28), (1.5, v_[-1], .28), (2, v_[1], .42), (2.5, v_[-3], .25), (3, v_[-2], .25), (3.5, v_[-1], .25)):
        put(st['gtr'], gtr(m, BEAT * 1.4, g), at(bb, beat=bt))
    mel = [x for x in SOLO[i] if x[2] >= 0.5]                      # v7: the sixteenth-note runs are dropped
    for (bt, m, d_) in mel:
        put(st['gtr'], gtr(m, d_ * BEAT + 0.4, 0.8), at(bb, beat=bt))

# ── the sound effects: the book's own rooms and one-shots (site/sound/ on the door), placed on the
# intro's pictures, as the other title tracks carry theirs (11 Dec 2026, Ian: "the sound effects carry
# a lot of the weight"). v9: no file with the fountain (#0913) or the watercourse: village-evening, chateau-dawn,
# paris-fountain and seine-dawn are out. (seconds, file, seconds long or None for a one-shot, level dB)
SFXDIR = '/tmp/song-sfx/'; SFXURL = 'https://amenti-media.ingram-ian.workers.dev/m/a-tale-of-two-cities/site/sound/'
# v12 (14 Dec 2026, Ian: "the sound effects in the intro could be much better... the firing of muskets, the din
# of the crowd, the sound of riot, thunder... the courtroom sounds could be more"). Re-placed on the pictures as
# they now stand (Book II from 136.6 s), and louder where the story is loud. 'lib:' = the sound library on the
# door (sounds/<kind>/<id>.mp3); plain names are site/sound/. (seconds, file, seconds long or None, level dB, pan)
LIB = 'https://amenti-media.ingram-ian.workers.dev/m/sounds/'
# v14 (Ian: "we are using the same sounds repeatedly... the horses running, I heard the same sound twice";
# better hooves, lightning with rolling thunder, and Dracula's seascapes are already on the door).
# Every one-shot now plays once (the four opening bells excepted). 'door:' = any path on the Media Door.
DOOR = 'https://amenti-media.ingram-ian.workers.dev/m/'
SFX = [(1.5, 'church-one', None, -24, 0), (3.6, 'church-one', None, -25, 0),               # London and Paris: four strokes (Ian)
       (5.7, 'church-one', None, -25, 0), (7.8, 'church-one', None, -26, 0),
       (8.4, 'lib:bed/fleet_street', 8.2, -23, 0), (10.0, 'clock-hour', None, -24, .3),        # London
       (16.6, 'lib:bed/funeral_mob', 8.1, -25, 0),                                              # Saint Antoine: the din
       (24.7, 'lib:bed/village', 8.2, -28, 0), (27.0, 'owl', None, -25, -.4),                   # a sleeping town
       (32.9, 'lib:bed/holiday_street', 5.5, -24, 0), (33.5, 'lib:oneshot/horses_halt', None, -22, .3),   # best of times
       (38.4, 'lib:bed/escort_road', 5.4, -25, 0),                                               # the open road
       (43.8, 'lib:oneshot/bell_toll', None, -24, 0),                                            # the season of Light
       (49.3, 'lib:bed/coach_night', 5.4, -22, 0), (50.6, 'whip-crack', None, -20, .4),          # the Dover road
       (54.7, 'lib:bed/wind', 5.4, -24, 0), (55.2, 'lib:oneshot/thunder_far', None, -18, -.3),   # the season of Darkness
       (60.2, 'lib:bed/tavern', 5.4, -23, 0), (62.0, 'lib:oneshot/glass_crash', None, -22, .4),  # the ale-house
       (65.6, 'lib:oneshot/horse_neigh', None, -20, .3), (67.4, 'lib:oneshot/pistol_near', None, -13, -.2),  # stand and deliver
       (71.1, 'lib:oneshot/tribunes_ride', None, -17, 0), (73.6, 'lib:oneshot/musket_near', None, -13, .3),
       (75.0, 'lib:oneshot/musket_far', None, -17, -.4),                                         # the highway: riders, shots
       (76.6, 'lib:oneshot/horse_walk_up', 5.4, -21, 0), (79.5, 'lib:oneshot/horse_snort', None, -21, .3),  # in the King's name
       (82.0, 'lib:bed/street_fog', 5.4, -25, 0),                                                # a voice in the mist
       (87.5, 'door:the-three-musketeers/site/sound/horse-trot', 5.4, -21, .4),                  # the rider through the mist
       (92.9, 'lib:oneshot/trees_3', None, -26, 0),                                              # stillness
       (98.4, 'lib:bed/salon', 10.8, -27, 0), (109.3, 'lib:oneshot/chime', None, -24, .3),        # the two courts
       (114.7, 'lib:bed/winter_street', 5.4, -26, 0), (116.0, 'clock-two', None, -25, .3),
       (120.2, 'lib:oneshot/birds_day_2', None, -23, 0),                                         # the spring of hope
       (125.6, 'lib:bed/churchyard', 5.4, -26, 0), (126.5, 'lib:oneshot/funeral_toll', None, -24, 0),
       (131.1, 'lib:oneshot/trees_7', None, -23, 0),                                             # the winter of despair
       # the Old Bailey: the court full and humming, the buzz when the prisoner is brought in, a laugh
       (136.6, 'lib:bed/court', 16.3, -18, 0), (137.0, 'lib:oneshot/voices_far_2', None, -24, -.4),
       (142.0, 'lib:oneshot/mob', None, -18, 0), (146.0, 'lib:oneshot/crowd_giggle', None, -20, -.3),
       (152.9, 'lib:oneshot/birds_dawn_3', None, -22, 0),                                        # the jackal at dawn
       (158.4, 'lib:bed/soho', 5.4, -24, 0),                                                     # Soho
       (163.8, 'lib:bed/storm_night', 5.5, -20, 0), (164.3, 'lib:oneshot/lightning_depths', None, -13, 0),  # the lightning, rolling thunder
       (169.3, 'lib:bed/versailles', 5.4, -25, 0),                                               # Monseigneur
       (174.7, 'lib:bed/coach_dusk', 5.0, -17, -.2), (175.4, 'lib:oneshot/whip_crack', None, -17, .3),
       (177.2, 'lib:oneshot/scream_far', None, -21, .2),                                         # the halt at the fountain, the cry
       (179.8, 'lib:oneshot/coins--dracula', None, -19, .3),                                     # the coin tossed onto the street
       (182.4, 'lib:bed/chateau_night', 3.2, -25, 0), (185.6, 'lib:oneshot/passing_bell', None, -25, 0),   # the chateau, the stone faces
       (191.1, 'lib:oneshot/voices_far_4', None, -27, 0),                                        # knitting
       (196.6, 'lib:oneshot/wedding_bells', None, -22, 0),                                       # the golden thread
       # the sea rises: the tocsin, drums, the roar of Saint Antoine
       (202.0, 'lib:bed/rising', 5.6, -22, 0), (202.3, 'lib:oneshot/tocsin', None, -23, .4), (203.5, 'lib:oneshot/drum_beat', None, -23, -.3),
       (204.5, 'lib:oneshot/roar', None, -20, 0),
       (207.5, 'lib:bed/carmagnole', 5.4, -26, 0),
       # the Bastille: cannon, volleys, the crowd breaking in
       (212.9, 'lib:bed/bastille', 5.4, -20, 0), (213.0, 'lib:oneshot/cannonade', None, -19, 0), (213.3, 'lib:oneshot/volley', None, -16, -.4),
       (214.6, 'lib:oneshot/musket_volley_far', None, -19, .4), (215.6, 'lib:oneshot/cannon_near', None, -16, .2),
       (216.0, 'lib:oneshot/cheer--a-tale-of-two-cities', None, -18, 0), (216.8, 'lib:oneshot/alarm_bells', None, -25, -.3),
       # fire rises
       (218.4, 'lib:bed/chateau_fire', 5.4, -22, 0), (218.8, 'lib:oneshot/fire_roar', None, -20, 0), (221.0, 'lib:oneshot/chateau_bell', None, -25, .4),
       # the storm at sea: the Demeter's gale (Dracula), thunder rolling
       (223.8, 'lib:bed/demeter_gale', 5.5, -19, 0), (224.2, 'lib:oneshot/thunder_crash', None, -18, 0), (226.8, 'lib:oneshot/thunder', None, -22, -.4),
       (229.3, 'lib:bed/dover_beach', 7.5, -23, 0), (230.8, 'lib:oneshot/gull_far_1', None, -26, .3),   # Dover
       (236.8, 'lib:oneshot/birds_dawn_5', None, -28, 0)]                                         # you are recalled to life
os.makedirs(SFXDIR, exist_ok=True)
st['sfx'] = np.zeros(N, np.float32)
st['sfxR'] = np.zeros(N, np.float32)
for t, name, dur, db, pan in SFX:
    f = SFXDIR + name.replace(':', '-').replace('/', '-') + '.mp3'
    url = LIB + name[4:] + '.mp3' if name.startswith('lib:') else DOOR + name[5:] + '.mp3' if name.startswith('door:') else SFXURL + name + '.mp3'
    if not os.path.exists(f): subprocess.run(['curl', '-sf', '--retry', '3', '-o', f, url], check=True)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    if dur:
        off = int(min(len(x) * 0.3, 20 * SR)); x = x[off: off + int(dur * SR)]
        fi = int(min(1.2, dur / 4) * SR); x[:fi] *= np.linspace(0, 1, fi); x[-fi:] *= np.linspace(1, 0, fi)
    x = rms_db(x, db) if dur else x * (10 ** (db / 20) / (np.abs(x).max() + 1e-9)) * 4
    p_ = (pan + 1) * np.pi / 4; put(st['sfx'], x * np.cos(p_) * 1.414, t); put(st['sfxR'], x * np.sin(p_) * 1.414, t)

# ── the voice: Dickens (the ledger's narrator, Zubenelgenubi) reads four couplets from Chapter I;
# rendered by the voice-sampler Action (tools/sampler/tc-song-couplets.json, 11 Dec 2026), cut into
# pairs of lines, each pair starting on a downbeat. On the door at site/sound/song-vox/.
VOXDIR = '/tmp/song-vox/'; VOXURL = 'https://amenti-media.ingram-ian.workers.dev/m/a-tale-of-two-cities/site/sound/song-vox/'
VOX = [(12, 'c1a-0'), (16, 'c2-0'), (20, 'c2-1'),                                     # verse 1 (v11: four bars apart, no repeats)
       (36, 'c4-0'), (40, 'c4-1'), (44, 'c3-0'), (48, 'c3-1'),                         # verse 2
       (68, 'c1a-0')]          # v13 (Ian): "You are recalled to life!" moves to the very end          # the last chorus: best of times, then "You are recalled to life!" (Lorry)
# 12 Dec 2026 (Ian: a few lines to introduce the story, some in the middle, some at the end):
# Dickens over the establishing shots before the beat; Lorry (Newton) and the buried man (Nostradamus)
# trade the dream's questions over the bridge, one line a bar; Lorry greets the sunrise in the outro.
# (time in seconds, cut) — sheets tools/sampler/tc-song-intro.json, tc-song-dream.json
VOX_S = [(5.6, 'i1'), (11.6, 'i2'), (23.0, 'i3')]   # v9: the first line waits for the panorama to settle
VOX += [(60, 'd1'), (61, 'd2'), (62, 'd3'), (63, 'd4'), (64, 'd5'), (65, 'd6'), (84, 'e1'), (87, 'r1')]   # v13: Lorry greets the day, then the last line
os.makedirs(VOXDIR, exist_ok=True)
st['vox'] = np.zeros(N, np.float32)
for bar_, k in VOX:
    f = VOXDIR + 'song-%s.wav' % k
    if not os.path.exists(f): subprocess.run(['curl', '-s', '--retry', '3', '-o', f, VOXURL + 'song-%s.wav' % k], check=True)
    x = hp(load(f), 110); put(st['vox'], x, T0 + bar_ * BAR - 0.02)
for t_, k in VOX_S:
    f = VOXDIR + 'song-%s.wav' % k
    if not os.path.exists(f): subprocess.run(['curl', '-s', '--retry', '3', '-o', f, VOXURL + 'song-%s.wav' % k], check=True)
    put(st['vox'], hp(load(f), 110), t_)
vx = st['vox']; e = np.abs(vx); k = int(0.05 * SR)
c = np.concatenate([[0], np.cumsum(e, dtype=np.float64)]); e = ((c[k:] - c[:-k]) / k).astype(np.float32); e = np.concatenate([e, np.zeros(N - len(e), np.float32)])
e = sg.lfilter([1 - 0.9995], [1, -0.9995], (e > 0.01).astype(np.float32)).astype(np.float32)
DUCK = 1 - 0.45 * np.clip(e * 3, 0, 1)                              # the music steps back under the voice
for kk in ('piano', 'pad', 'lead', 'fx'): st[kk] *= DUCK
for kk in ('sfx', 'sfxR'): st[kk] *= 1 - 0.35 * np.clip(e * 3, 0, 1)
st['drums'] *= 1 - 0.2 * np.clip(e * 3, 0, 1)

# ── the mix
def norm(x, db): return rms_db(x, db) if np.any(x) else x
mix = {'drums': (norm(hp(st['drums'], 30), -17), 0.0), 'bass': (norm(st['bass'], -21), 0.0),
       'piano': (norm(st['piano'], -24), -0.3), 'pad': (norm(st['pad'], -22), 0.3),
       'lead': (norm(st['lead'], -20), -0.1), 'fx': (norm(st['fx'], -30), 0.15),
       'vox': (norm(st['vox'], -19), 0.0), 'sfx': (reverb(st['sfx'], 1.2, 0.12, seed=21), -1.0), 'sfxR': (reverb(st['sfxR'], 1.2, 0.12, seed=22), 1.0),
       'gtr': (norm(st['gtr'], -23), -0.2)}
Lc, Rc = np.zeros(N, np.float32), np.zeros(N, np.float32)
for k, (x, pan) in mix.items():
    if k in ('pad', 'lead', 'piano'): x = reverb(x, 2.6, 0.32 if k != 'piano' else 0.22, seed=len(k))
    if k == 'vox': x = reverb(x, 1.4, 0.14, seed=11)
    if k == 'gtr': x = reverb(x, 1.8, 0.2, seed=13)
    if k == 'drums': x = reverb(x, 0.8, 0.12, seed=9)
    if k in ('sfx', 'sfxR'): x = x  # already roomed above
    p = (pan + 1) * np.pi / 4; Lc += x * np.cos(p); Rc += x * np.sin(p)
out = np.stack([Lc, Rc], 1)
SEC = {'intro': 0.95, 'verse': 0.74, 'chorus': 1.12, 'solo': 0.82, 'bridge': 0.9, 'outro': 1.0}   # the chorus lifts over the verse
gain = np.ones(N, np.float32); ramp = int(BAR * SR)
for k, (name, t) in enumerate(MARKS):
    i = int(t * SR); j = int(MARKS[k + 1][1] * SR) if k + 1 < len(MARKS) else N
    gain[i:j] = SEC[name]
c = np.concatenate([[0], np.cumsum(gain, dtype=np.float64)]); g2 = (c[ramp:] - c[:-ramp]) / ramp; gain = np.concatenate([np.full(ramp // 2, g2[0]), g2, np.full(N - len(g2) - ramp // 2, g2[-1])]).astype(np.float32); out *= gain[:, None]
f = np.ones(N, np.float32); r = int(6 * SR); f[-r:] = np.linspace(1, 0, r) ** 1.5; out *= f[:, None]
out = rms_db(out, -19.5); out = limit(out, -2.5, -6.0)   # v12: more headroom for the volleys and thunder
tmp = OUTDIR + 'theme-two-cities.tmp.wav'; wv.write(tmp, SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'highpass=f=28', '-c:a', 'libmp3lame', '-b:a', '192k',
                '-metadata', 'title=A Tale of Two Cities: title song', OUTDIR + 'theme-two-cities.mp3'], check=True)
os.remove(tmp)
for name, t in MARKS: print('%-7s %6.1f s' % (name, t))
print('theme-two-cities.mp3 %.1f s' % L)
