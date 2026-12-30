# "In the Garden" (C. Austin Miles, 1912, public domain) — Juliet sings it alone on her balcony, before "O Romeo, Romeo"
#   (Ian, 30 Dec 2026). The tune and its four-part harmony from the Timeless Truths MusicXML (public domain), played on the
#   harp (VSCO 2 CE, CC0): every chord of the hymn rolled gently, the tune a little louder on top so it is recognisable under
#   the singer. A♭ major, 6/8, slow (a dotted quarter = 46). The fake book's bar = one 6/8 bar (its four marks are not 6/8's
#   beats): 2 bars of harp alone (the end of the refrain), verse 1, the refrain, 2 bars to end.
#   usage: build.py score.xml harp_dir OUT_DIR   (writes band.wav, voices.wav, song.json)
import sys, json, time, numpy as np, scipy.signal as sg, soundfile as sf, xml.etree.ElementTree as ET, glob, re, os
XML, HD, OUT = sys.argv[1:4]; SR = 44100; BPM = 92.0; BT = 60 / BPM; E8 = 4 * BT / 6        # an eighth note, in seconds
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(p): return 12 * (int(p.findtext('octave')) + 1) + STEP[p.findtext('step')] + int(float(p.findtext('alter') or 0))
notes = []
for part in ET.parse(XML).getroot().findall('part'):
    ms = 0
    for m in part.findall('measure'):
        t = ms; last = t; mx = 0
        for el in m:
            if el.tag == 'backup': t -= int(el.findtext('duration'))
            elif el.tag == 'forward': t += int(el.findtext('duration'))
            elif el.tag == 'note':
                d = int(el.findtext('duration') or 0); ch = el.find('chord') is not None; on = last if ch else t
                p = el.find('pitch'); ties = [x.get('type') for x in el.findall('tie')]
                if p is not None:
                    ly = {l.get('number'): l.findtext('text') for l in el.findall('lyric')}
                    notes.append(dict(part=part.get('id'), on=on / 128, dur=d / 128, midi=midi(p), ly=ly, tie=ties))
                if not ch: last = t; t += d
                mx = max(mx, t - ms)
        ms += mx
# merge tied notes
notes.sort(key=lambda n: (n['part'], n['midi'], n['on'])); merged = []
for n in notes:
    if merged and 'stop' in n['tie'] and merged[-1]['part'] == n['part'] and merged[-1]['midi'] == n['midi'] and abs(merged[-1]['on'] + merged[-1]['dur'] - n['on']) < 1e-6:
        merged[-1]['dur'] += n['dur']; continue
    merged.append(dict(n))
notes = merged
END = max(n['on'] + n['dur'] for n in notes)                     # 96 eighths: a pickup, then 16 bars of 6/8
INTRO_E = 12                                                     # two bars of harp alone
def T(e): return (INTRO_E - 1 + e) * E8                          # eighth 1 of the score (the first downbeat) = bar 2
# the harp
files = {}
for f in glob.glob(HD + '/KSHarp_*.wav'):
    m = re.search(r'KSHarp_([A-G])(\d)_', f); files[12 * (int(m.group(2)) + 1) + STEP[m.group(1)]] = f
cache = {}
def pluck(n, dur, vel):
    k = min(files, key=lambda x: abs(x - n))
    if k not in cache:
        y, sr = sf.read(files[k], dtype='float32'); y = y.mean(1) if y.ndim > 1 else y; cache[k] = y / np.abs(y).max()
    y = cache[k]; r = 2 ** ((n - k) / 12)
    y = sg.resample_poly(y, 1000, int(round(1000 * r))).astype(np.float32) if abs(r - 1) > 1e-3 else y.copy()
    L = min(len(y), int((dur + 1.6) * SR)); y = y[:L]; y[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR)); return y * vel
total = T(END) + 2 * 6 * E8 + 4.0
OLDT = 33 * 4 * BT + 4.0
total = 47 * 4 * BT + 1.5                                          # 4/4 groove under her spoken lines (bars 21-25), the last chord 26-27
band = np.zeros(int(total * SR) + SR, np.float32)
def put(y, t, pan=0.0):
    i = int(t * SR); n = min(len(y), len(band) - i); band[i:i + n] += y[:n]
rng = np.random.default_rng(1912)
def play(seq, shift, g=1.0, tv=.55):
    by_on = {}
    for n in seq: by_on.setdefault(round(n['on'], 3), []).append(n)
    for on, grp in sorted(by_on.items()):
        grp.sort(key=lambda n: n['midi'])
        top = max(n['midi'] for n in grp if n['part'] == 'P1')
        for j, n in enumerate(grp):                                # roll the chord upward, the tune on top
            is_tune = n['part'] == 'P1' and n['midi'] == top
            vel = g * (tv if is_tune else .26 + (.06 if n['midi'] < 52 else 0))
            put(pluck(n['midi'], n['dur'] * E8, vel), shift(on) + j * .028 + rng.uniform(0, .006))
        if min(n['midi'] for n in grp) >= 43:                       # a low octave under the bass for warmth
            b = min(grp, key=lambda n: n['midi']); put(pluck(b['midi'] - 12, b['dur'] * E8, .18 * g), shift(on))
play(notes, T)
# the intro: the last two bars of the refrain ("none other has ever known"), harp alone
tail = [n for n in notes if n['on'] >= END - 13 + 1e-6]
play(tail, lambda e: (e - (END - 12)) * E8)
# the end: a rolled A♭ chord, let ring
for j, n in enumerate([44, 51, 56, 60, 63, 68]): put(pluck(n, 4 * BT * 2, .3 if n != 68 else .45), T(END) + 6 * E8 * .0 + j * .05 + .2)
# under Juliet's spoken lines (Ian, 30 Dec): from bar 21 a 4/4 groove at the same 92, the harp on the hymn's chords,
# a muted bass drum on 1 and 3, a soft snare tap with claves on 2 and 4, a shaker on the eighths; it stops dead after bar 31
PD = '/tmp/vsco/VSCO 1 Percussion/'
def hit(f, g):
    y, sr = sf.read(f, dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
    if sr != SR: y = sg.resample_poly(y, SR, sr).astype(np.float32)
    return y / np.abs(y).max() * g
KICK = [hit(PD + 'drums/bass/bdrum_muted_pp_%d.wav' % k, .42) for k in (1, 2)]
TAP = [hit('/tmp/vsco/Percussion/Snare2-HitNS_v6_rr1_Sum.wav', .13)]; CLV = [hit(PD + 'varWood/claves_pp1.wav', .10), hit(PD + 'varWood/claves_mp.wav', .08)]
SHK = [hit(PD + 'varWood/maraca%d.wav' % k, .05) for k in (1, 2, 3, 4)]
CH4 = {'Ab': [44, 56, 60, 63], 'Db': [49, 56, 61, 65], 'Eb7': [51, 55, 58, 61]}
GROOVE = [(c, CH4[c]) for c in ['Ab', 'Db', 'Eb7', 'Ab'] * 2 + ['Ab', 'Db', 'Eb7']]          # 11 bars (21-31): her couplets as recorded need ~2 bars each
G0 = 20 * 4 * BT; band0 = band.copy()                                                    # bar 21, beat 1
for k, (nm, (root, *up)) in enumerate(GROOVE):
    t0 = G0 + k * 4 * BT
    for q in (0, 2):                                                # kick on 1 and 3 (and a push into 3 every other bar)
        put(KICK[q // 2] * rng.uniform(.9, 1.05), t0 + q * BT)
    if k % 2: put(KICK[1] * .6, t0 + 1.75 * BT)
    for q in (1, 3): put(TAP[0] * rng.uniform(.85, 1.), t0 + q * BT); put(CLV[q // 2 - (q == 1) * 0], t0 + q * BT + .004)
    for e in range(8): put(SHK[(e + k) % 4] * (1. if e % 2 else .7), t0 + e * BT / 2 + rng.uniform(0, .008))
    put(pluck(root - 12, 2 * BT, .34), t0); put(pluck(root, 2 * BT, .22), t0 + .01)          # the harp: low root on 1, the fifth on 3
    put(pluck(root + 7 - 12, 2 * BT, .26), t0 + 2 * BT)
    for j, n in enumerate(up): put(pluck(n, BT, .16), t0 + .03 + j * .028)                  # the chord on 1, rolled
    for q, n in ((1.5, up[-1]), (2.75, up[1]), (3.5, up[2])): put(pluck(n, BT * .8, .14), t0 + q * BT)
band[:] = band0 + (band - band0) * 1.26                             # the groove +2 dB, so it carries her flow
for j, n in enumerate([44, 51, 56, 60, 63, 68]): put(pluck(n, 4 * BT * 2, .26 if n != 68 else .38), 31 * 4 * BT + j * .05)   # bar 32: the last chord, alone
# bars 19-20 (Ian, 30 Dec: "between ever known and Romeo is silence"): the harp keeps picking softly in the hymn's 6/8 lilt
# (A-flat, then E-flat 7), and a shaker and soft kick lead into the 4/4 beat at bar 21. Own rng; nothing else moves.
r3 = np.random.default_rng(1919)
for k, ch in enumerate(([32, 44, 51, 56, 60, 63], [39, 51, 55, 58, 61, 63])):
    t0 = 18 * 4 * BT + k * 4 * BT + .35 * (k == 0) * 0
    for e, ix in enumerate([0, 2, 3, 5, 3, 2]):                      # six eighths of 6/8 across the bar
        if k == 0 and e < 2: continue                                # let "known" land before the harp moves
        put(pluck(ch[ix], E8 * 2.2, (.55 if e == 0 else .38 + .06 * (ix == 5)) * r3.uniform(.9, 1.04)), t0 + e * E8 + r3.uniform(0, .008))
t1 = 19 * 4 * BT
for q, g in ((2.0, .35), (2.5, .5), (3.0, .65), (3.25, .75), (3.5, .85), (3.75, 1.)):
    put(SHK[int(q * 4) % 4] * g, t1 + q * BT)
put(KICK[0] * .55, t1 + 3.5 * BT)
# a trailing solo (Ian, 30 Dec): after her closing line, ~10 s of finger-picked harp (bars 34-37: Db Ab Eb7 Ab), the score
# under it (viola and cello sections, soft, sustained, swelling and falling), ending together on A-flat (bar 38). Own rng, so the
# rest of the track stays sample-for-sample as before.
r2 = np.random.default_rng(2026)
SOLO = [('Db', [37, 49, 56, 61, 65, 68]), ('Ab', [32, 44, 51, 56, 60, 63]), ('Eb7', [39, 51, 55, 58, 61, 67]), ('Ab', [32, 44, 51, 56, 60, 63])]
PICK = [0, 2, 3, 4, 5, 4, 3, 2]                                      # bass, then up and back down the chord, eighth notes
for k, (nm, ch) in enumerate(SOLO):
    t0 = 33 * 4 * BT + k * 4 * BT
    for e, ix in enumerate(PICK):
        n = ch[ix]; sw = .018 if e % 2 else 0                       # a little swing, a little human
        put(pluck(n, BT * (2.2 if e == 0 else 1.2), (.34 if e == 0 else .2 + .04 * (ix == 5)) * r2.uniform(.88, 1.05)), t0 + e * BT / 2 + sw + r2.uniform(0, .01))
    put(pluck(ch[1] + 12, BT * 1.5, .1), t0 + 3 * BT + .02)           # a high answer on beat 4
for j, n in enumerate([32, 44, 51, 56, 60, 63, 68]): put(pluck(n, 4 * BT * 2, .24 if n != 68 else .34), 37 * 4 * BT + j * .06)   # bar 38
SD = '/tmp/vsco/Strings/'
def held(sec, mid, dur, g):
    fs = glob.glob(SD + sec + '/*.wav'); best = None
    for f in fs:
        mm = re.search(r'_([A-G]#?)(\d)_v1', f)
        if not mm: continue
        k = 12 * (int(mm.group(2)) + 1) + {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}[mm.group(1)]
        if best is None or abs(k - mid) < abs(best[0] - mid): best = (k, f)
    y, sr = sf.read(best[1], dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
    r = 2 ** ((mid - best[0]) / 12); y = sg.resample_poly(y, 1000, int(round(1000 * r))).astype(np.float32) if abs(r - 1) > 1e-3 else y
    y = y[int(.05 * sr):]; L = int(dur * SR); y = np.pad(y, (0, max(0, L - len(y))))[:L]
    a = int(.9 * SR); y[:a] *= np.linspace(0, 1, a) ** 1.5; f2 = int(.9 * SR); y[-f2:] *= np.linspace(1, 0, f2)
    return y / (np.abs(y).max() + 1e-9) * g
for k, (nm, ch) in enumerate(SOLO + [('Ab', [32, 44, 51, 56, 60, 63])]):
    t0 = 33 * 4 * BT + k * 4 * BT - .4; last = k == 4; d = 4 * BT + (5.5 if last else 1.0); sw = [.55, .75, .9, .8, .7][k]
    put(held('Cello Section/susvib', ch[1] - 12 if ch[1] - 12 >= 36 else ch[1], d, .085 * sw), t0)
    for n in (ch[3], ch[4]): put(held('Viola Section/susvib', n, d, .06 * sw), t0 + .05)
for k, ch in enumerate(([32, 44, 51, 56, 60, 63], [39, 51, 55, 58, 61, 63])):   # bars 19-20: the score holds them up (Ian: no silence)
    t0 = 18 * 4 * BT + k * 4 * BT + (.6 if k == 0 else -.3); d = 4 * BT + (1.0 if k == 0 else 1.4)
    put(held('Cello Section/susvib', ch[1] - 12 if ch[1] - 12 >= 36 else ch[1], d, .11), t0)
    for n in (ch[3], ch[4]): put(held('Viola Section/susvib', n, d, .08), t0 + .05)
# a small hall: two short reflections and a soft tail
ir = rng.standard_normal(int(1.8 * SR)).astype(np.float32) * np.exp(-np.arange(int(1.8 * SR)) / (.45 * SR)); ir /= np.sqrt((ir ** 2).sum())
wet = sg.fftconvolve(band, ir)[:len(band)] * .22
st = np.stack([band + wet, np.roll(band, 90) * .97 + np.roll(wet, 40)], 1)
st = st[:int(total * SR)]; st *= .7 / np.abs(st[:int(OLDT * SR)]).max()          # the old part's level fixes the scale
os.makedirs(OUT, exist_ok=True); sf.write(OUT + '/band.wav', st, SR); sf.write(OUT + '/voices.wav', np.zeros((SR, 2), np.float32), SR)
# the sheet: chords per bar, sections, the lines to be sung (empty until recorded)
PC = {'Ab': 8, 'Bbm': 10, 'Cm': 0, 'Db': 1, 'Eb': 3, 'Eb7': 3, 'Fm': 5, 'Bb7': 10, 'Ab7': 8, 'Dbm': 1, 'Gdim': 7}
CH = {'Ab': {8, 0, 3}, 'Bbm': {10, 1, 5}, 'Cm': {0, 3, 7}, 'Db': {1, 5, 8}, 'Eb': {3, 7, 10}, 'Eb7': {3, 7, 10, 1}, 'Fm': {5, 8, 0}, 'Bb7': {10, 2, 5, 8}, 'Ab7': {8, 0, 3, 6}, 'Dbm': {1, 4, 8}}
def chord_of(a, b):
    w = np.zeros(12)
    for n in notes:
        o = max(0, min(b, n['on'] + n['dur']) - max(a, n['on']))
        if o > 0: w[n['midi'] % 12] += o * (1.6 if n['midi'] < 52 else 1)
    best = max(CH, key=lambda c: sum(w[p] for p in CH[c]) - .7 * sum(w[p] for p in range(12) if p not in CH[c]) + (1.2 * w[PC[c]]) - (.4 if len(CH[c]) > 3 else 0))
    return best
NB = 2 + 16 + 2
chords = ['Ab', 'Eb7'] + [chord_of(1 + 6 * k, 7 + 6 * k) for k in range(16)] + ['Ab', 'Ab']
LINES = [('v1', 'I come to the garden alone,', 0, 'verse'), ('v2', 'While the dew is still on the roses;', 11, 'verse'),
         ('v3', 'And the voice I hear falling on my ear,', 24, 'verse'), ('v4', 'The Son of God discloses.', 36, 'verse'),
         ('r1', 'And he walks with me, and he talks with me,', 47, 'refrain'), ('r2', 'And he tells me I am his own;', 60, 'refrain'),
         ('r3', 'And the joy we share as we tarry there,', 72, 'refrain'), ('r4', 'None other has ever known.', 84, 'refrain')]
# Ian's own lines (30 Dec 2026), SPOKEN by Juliet after the harp's last bar (bar 20): two lines to a bar, no harp
SPOKEN = [('Romeo, Romeo, wherefore art thou, Romeo?', [3, 3, 2, 1, 1, 3]), ('My heart and soul is with thee,', [1] * 7),
          ('But my heart is still lonely. Oh...', [1, 1, 1, 1, 1, 2, 1]), ('I conjure thee, Romeo,', [1, 2, 1, 3]),
          ('By the light of this sick moon,', [1] * 7), ('Wherefore art thou, love?', [2, 1, 1, 1]),
          ('I am alone in my room,', [1, 1, 2, 1, 1, 1]), ('With the night passing fair,', [1, 1, 1, 2, 1]),
          ('With a song, and my breast, and my breath in the air.', [1] * 12)]
syl = sorted({(round(n['on'], 3), n['ly'].get('part1verse1') or n['ly'].get('part1verse0')) for n in notes if n['part'] == 'P1' and (n['ly'].get('part1verse1') or n['ly'].get('part1verse0'))})
def beat(e): return round((INTRO_E - 1 + e) * 2 / 3, 4)
clips = []
for i, (cid, text, e0, _) in enumerate(LINES):
    e1 = LINES[i + 1][2] if i + 1 < len(LINES) else END
    ons = [o for o, s in syl if e0 - 1e-6 <= o < e1 - 1e-6 and not s.startswith(('2.', '3.'))]
    words = text.split(); starts = []
    sy = [(o, s) for o, s in syl if e0 - 1e-6 <= o < e1 - 1e-6]
    # word starts: a syllable that does not continue the word before it (MusicXML syllabic is lost here, so join by count)
    k = 0; wi = 0
    W = [w.strip(',.;').lower() for w in words]
    for o, s in sy:
        s2 = re.sub(r'^\d+\.\s*', '', s).strip(',.;').lower()
        if wi < len(W) and W[wi].startswith(s2) or wi < len(W) and s2 and W[wi][:2] == s2[:2]:
            starts.append(o); wi += 1
    starts = (starts + [starts[-1] + 1] * len(words))[:len(words)] if starts else [e0 + j for j in range(len(words))]
    b0 = beat(starts[0])
    clips.append(dict(id='J-' + cid, who='J', beat=b0, at=0.0, len=round((beat(e1) - b0) * BT, 3), anchor=0.0,
                      words=[[w, round(beat(o) - b0, 3)] for w, o in zip(words, starts)], silent=True))
for k in range(0, len(SPOKEN), 2):                                  # Ian: two lines to every bar (a rhyming pair), from bar 21
    pair = SPOKEN[k:k + 2]; bar0 = 80 + 2 * k; n = sum(sum(sc) for _, sc in pair)
    step = min(.25, 4 / n) if len(pair) == 2 else .25                # sixteenths when they fit, else even across the bar
    pos = 0.0
    for i, (text, sc) in enumerate(pair):
        words = text.split(); st = []; q = pos
        for c in sc: st.append(q); q += c * step
        b0 = bar0 + st[0]; ln = (q - pos) if i == 0 else (len(pair) == 1 and q - pos or 4 - pos)
        clips.append(dict(id='J-s%d' % (k + i + 1), who='J', beat=round(b0, 4), at=0.0, len=round(ln * BT, 3), anchor=0.0,
                          words=[[w, round(t - st[0], 3)] for w, t in zip(words, st)], silent=True, spoken=True))
        pos = q if len(pair) == 2 and 4 / n < .25 else max(q, 2.0)
chords += [g for g, _ in GROOVE] + ['Ab', 'Ab']
song = dict(rev=time.strftime('%Y%m%d%H%M%S'), bpm=BPM, chords=chords,
            sections=[[0, 'Intro', 'the harp alone (the end of the refrain)'], [2, 'Verse', 'Juliet, alone on her balcony at night; lines 3-4 optional'],
                      [10, 'Refrain', 'softly, to herself'], [18, 'Ring', 'the harp lets the chord ring'], [20, 'Spoken 4/4', 'a rhyming pair to each line of the beat'], [31, 'End', 'the last chord rings']],
            roles={'J': ['Juliet', 1], 'S': ['Sound effect', 4]}, clips=clips, title='In the Garden',
            store='rj-in-the-garden-fakebook-v1', feel='A♭ major, 92. Sung in 6/8 (bars 1-20: one 6/8 bar per bar of the sheet, its marks are not beats), then spoken in 4/4 (bar 21 on: the marks are the beats).',
            credit='C. Austin Miles, 1912 (public domain); spoken lines by Ian Ingram; the nightingale from BigSoundBank (CC0)|Juliet sings it on her balcony, II.2',
            desc='A working fake book for Juliet\'s song on her balcony in Romeo and Juliet II.2: "In the Garden" (C. Austin Miles, 1912), on the harp, with her lines waiting to be sung. Move lines, add sounds, set levels, leave notes. White manuscript paper with handwritten jazz lettering. Also called a lead sheet or songwriting tool.')
json.dump(song, open(OUT + '/song.json', 'w'), indent=1, ensure_ascii=False)
print('bars', NB, 'length', round(total, 1), 's'); print(chords); [print(c['id'], c['beat'], c['words']) for c in clips]
