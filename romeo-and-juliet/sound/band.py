# R&J · the yard band · 20 Dec 2026
# Ian: "low-fi score after the riot… 4/4 back beat, light strings… a quartet in the yard, down below, as they are walking",
# then "the band talking… let's take it from here, 1 2 3 4… a real rehearsal sound… they continue into the next scene".
# The tune is ours, written for Ian's refrain ("It was the roar of the crowd, / it was the sword and the sling. / It was the
# lies that they told / to sell their arms to the king.") and the approved verses; D minor, 92 bpm.
# The consort: solo violin (the tune), viola section (soft chords, and the tune in the second refrain), harp played short
# and dark as a lute, contrabass pizzicato, and a tabor kit (tumba on 1 and 3, conga on the backbeat, a tambourine shake).
# Instruments: VSCO 2 Community Edition (CC0). Library module: band.score(...) returns the dry band; band.place(...) puts
# it down in a stone yard (or across a street).
import numpy as np, scipy.signal as sg, sys
HERE = '/home/claude/Amenti-Readings/'
_src = open(HERE + 'dracula/sound/build-journey.py').read().split('# ── the form')[0].replace('SR = 48000', 'SR = 44100')
_argv = sys.argv; sys.argv = [sys.argv[0], '/tmp/band/']
exec(_src)
sys.argv = _argv
BANK['harp'] = bank('Strings/Harp/*.wav', r'KSHarp_([A-G]#?\d)_')
BANK['vc_pizz'] = bank('Strings/Cello Section/pizzT/*.wav', r'pizzT_([A-G]#?\d)_v1_RR1')
BPM = 92.0; BEAT = 60.0 / BPM; BAR = 4 * BEAT

CH = {'Dm': (2, 1), 'Bb': (10, 0), 'Gm': (7, 1), 'A': (9, 0), 'F': (5, 0), 'C': (0, 0)}
# chords per beat-pair: each bar is (first half, second half)
R_CH = [('Dm', 'Dm'), ('Bb', 'Bb'), ('Gm', 'A'), ('A', 'A'), ('F', 'F'), ('C', 'C'), ('Bb', 'A'), ('Dm', 'Dm')]
V_CH = [('Dm', 'Dm'), ('Dm', 'Dm'), ('Gm', 'Gm'), ('Dm', 'Dm'), ('Bb', 'Bb'), ('F', 'F'), ('Gm', 'Gm'), ('A', 'A')]
I_CH = [('Dm', 'Dm'), ('Bb', 'Bb'), ('Gm', 'Gm'), ('A', 'A')]
# the refrain (midi, beat in phrase, beats); negative beats are the pickup "It was the"
R_MEL = [(57, -1.5, .5), (60, -1, .5), (62, -.5, .5),
         (65, 0, 1), (64, 1, .5), (62, 1.5, .5), (69, 2, 2),                    # It was the ROAR of the CROWD
         (69, 6.5, .5), (67, 7, .5), (65, 7.5, .5),
         (67, 8, 1), (65, 9, .5), (67, 9.5, .5), (64, 10, 2),                   # it was the SWORD and the SLING
         (57, 14.5, .5), (61, 15, .5), (62, 15.5, .5),
         (65, 16, 1), (67, 17, .5), (69, 17.5, .5), (72, 18, 2),                # It was the LIES that they TOLD
         (69, 23.5, .5),
         (70, 24, 1), (69, 25, .5), (67, 25.5, 1.5), (65, 27, .5), (64, 27.5, .5),  # to SELL their ARMS to the
         (62, 28, 4)]                                                           # KING
V_MEL = [(62, 0, 1), (62, 1, .5), (64, 1.5, .5), (65, 2, 1), (64, 3, .5), (62, 3.5, .5),
         (64, 4, 1), (65, 5, .5), (64, 5.5, .5), (62, 6, 2),
         (67, 8, 1), (67, 9, .5), (69, 9.5, .5), (70, 10, 1), (69, 11, .5), (67, 11.5, .5),
         (65, 12, .5), (69, 12.5, 1), (67, 13.5, .5), (65, 14, 2),
         (65, 16, 1), (62, 17, .5), (65, 17.5, .5), (70, 18, 1), (69, 19, .5), (70, 19.5, .5),
         (72, 20, .5), (69, 20.5, .5), (65, 21, 1), (69, 22, 2),
         (67, 24, .5), (69, 24.5, .5), (70, 25, .5), (74, 25.5, 1.5), (72, 27, .5), (70, 27.5, .5),
         (69, 28, 1), (67, 29, .5), (65, 29.5, .5), (64, 30, 2)]

SECT = {  # name: (bars, chords, melody, who sings the tune)
    'R': (8, R_CH, R_MEL, 'violin'), 'R2': (8, R_CH, R_MEL, 'viola'),
    'V': (8, V_CH, V_MEL, 'violin'), 'V2': (8, V_CH, V_MEL, 'harp'),
    'I': (4, I_CH, [], None), 'P': (2, [('Dm', 'Dm'), ('Dm', 'Dm')], [], None), 'T': (2, [('Bb', 'A'), ('Dm', 'Dm')], [(70, 0, 1), (69, 1, 1), (64, 2, 2), (62, 4, 4)], 'violin')}

def pc_to(pc, lo): return lo + ((pc - lo) % 12)
def chord_notes(name):
    r, mi = CH[name]; return r, [r, r + (3 if mi else 4), r + 7]

def score(seq, t_start=0.0, skip_beats=0.0, length=None, rng_seed=1597, stop_at=None, drums_from=0.0):
    """seq: list of section names; the music's beat 0 sits at t_start - skip_beats*BEAT (so skip_beats starts mid-phrase).
    Returns dict of dry stems (mono, SR) of `length` seconds from t_start, and a list of (time, kind) bar marks."""
    rng = np.random.default_rng(rng_seed)
    T0 = t_start - skip_beats * BEAT
    tot_beats = sum(SECT[s][0] * 4 for s in seq)
    L = length if length else tot_beats * BEAT - skip_beats * BEAT + 4
    N = int(L * SR); st = {k: np.zeros(N, np.float32) for k in ('mel', 'pad', 'harp', 'bass', 'drum')}
    def at(b): return T0 + b * BEAT - t_start
    def P(buf, x, b, g):
        tt = at(b) + rng.normal(0, .006)
        if stop_at is not None and tt + t_start >= stop_at: return
        if tt < -10: return
        if tt < 0:
            k = int(-tt * SR)
            if k >= len(x): return
            x = x[k:]; tt = 0
        put(st[buf], x, tt, g * (1 + rng.normal(0, .08)))
    # gather melody notes with absolute beats so pickups can cross section lines; clip overlaps
    notes = []; b0 = 0.0; prev = None
    for si, s in enumerate(seq):
        bars, chs, mel, who = SECT[s]
        for (m, b, d) in mel:
            if b < 0 and si == 0: continue
            if b < 0 and prev is not None and SECT[prev][1][-1][1] == 'A' and m == 60: m = 61   # leading note over A
            if b < 0 and prev in ('I',) : pass
            notes.append([b0 + b, m, d, who if b >= 0 else (who if who else 'violin')])
        # harmony
        for bi, (c1, c2) in enumerate(chs):
            for half, c in ((0, c1), (1, c2)):
                bb = b0 + bi * 4 + half * 2
                r, tri = chord_notes(c)
                # contrabass pizz: root on 1 and 3, fifth now and then
                bm = pc_to(r, 38)
                P('bass', short('pizz', bm if (half == 0 or rng.random() < .6) else bm + 7, 1.6), bb, .55 if half == 0 else .42)
                # harp as a lute: broken chord in eighths, short and dark
                pat = [pc_to(tri[0], 50), pc_to(tri[2], 55), pc_to(tri[1], 57), pc_to(tri[2], 55)]
                for k, m in enumerate(pat):
                    P('harp', short('harp', m, .55, rr=k), bb + k * .5, (.5 if k == 0 else .34))
                # viola chords, soft (not in the interlude)
                if s != 'I' and who != 'viola':
                    for m in (pc_to(tri[1], 57), pc_to(tri[2], 60)):
                        P('pad', held('vla_sus', m, 2 * BEAT * .98), bb, .16)
            # the drums: tumba on 1 and 3, conga on the backbeat, tambourine shake with it, a ghost on the "and" of 4
            bar_b = b0 + bi * 4
            if at(bar_b) + t_start >= drums_from:
                P('drum', perc('Tumba-HitN_v2_rr%d_Sum.wav' % (1 + bi % 2), -1.0, .6), bar_b, .55)
                P('drum', perc('Tumba-HitN_v1_rr%d_Sum.wav' % (1 + bi % 2), -1.0, .6), bar_b + 2, .42)
                for bb2 in (1, 3):
                    P('drum', perc('Conga-HitN_v2_rr%d_Sum.wav' % (1 + bb2 // 3), 0, .4), bar_b + bb2, .5)
                    P('drum', perc('Tamb1-Shake_v1_rr%d_Sum.wav' % (1 + bb2 // 3), 0, .5), bar_b + bb2, .13)
                if rng.random() < .55: P('drum', perc('Quinto-Tap1_v1_rr1_Sum.wav', 0, .3), bar_b + 3.5, .25)
                if rng.random() < .25: P('drum', perc('Conga-Tap1_v1_rr2_Sum.wav', 0, .3), bar_b + 1.5, .2)
        prev = s; b0 += bars * 4
    notes.sort()
    for i, (b, m, d, who) in enumerate(notes):
        if i + 1 < len(notes): d = min(d, notes[i + 1][0] - b)
        dur = d * BEAT * .96
        if who == 'violin':
            P('mel', held('solo', m, dur, xf=.3), b, .5)
        elif who == 'viola':
            P('mel', held('vla_sus', m, dur, xf=.3), b, .42)
            # the violin's descant over it: the chord's fifth or third, long
        elif who == 'harp':
            P('mel', short('harp', m + 12, max(.5, dur)), b, .5)
    # descant in R2: long high notes on the violin
    b0 = 0.0
    for s in seq:
        bars, chs, mel, who = SECT[s]
        if s == 'R2':
            for bi, (c1, c2) in enumerate(chs):
                r, tri = chord_notes(c1)
                P('mel', held('solo', pc_to(tri[1], 69), BAR * .95, xf=.4), b0 + bi * 4, .3)
        b0 += bars * 4
    return st

def mixdown(st, g=None):
    g = g or {'mel': 1.0, 'pad': .8, 'harp': .8, 'bass': .9, 'drum': .85}
    return sum(st[k] * g[k] for k in st)

def place(x, far=1.0, seed=11, street=False):
    """mono dry band -> stereo, down in a stone yard (far ~1) or across a street (street=True).
    Low-fi: rounded top, a little tape warmth; the walls do the rest."""
    x = hp(x, 140 if not street else 220)
    x = lp(x, 3600 if not street else 2600, 2)
    x = np.tanh(x * 1.6) / 1.6                                 # a touch of warmth
    out = np.zeros((len(x) + int(2.5 * SR), 2), np.float32)
    direct = .45 if not street else .3
    out[:len(x), 0] += x * direct; out[:len(x), 1] += x * direct
    refl = [(.017, .5, -.6), (.029, .42, .7), (.047, .36, -.3), (.071, .3, .5), (.098, .24, -.8), (.131, .18, .2)]
    for d, gg, pan in refl:
        i = int(d * SR); y = lp(x, 3000) * gg
        out[i:i + len(x), 0] += y * (1 - pan) / 2 * 1.4; out[i:i + len(x), 1] += y * (1 + pan) / 2 * 1.4
    for ch, sd in ((0, seed), (1, seed + 7)):
        r = np.random.default_rng(sd); rt = 1.5 if not street else 1.1; n = int(rt * SR); tt = np.arange(n) / SR
        ir = lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 2600); ir /= np.sqrt(np.sum(ir ** 2))
        w = sg.fftconvolve(x, ir)[:len(out)] * (.32 if not street else .26)
        out[:len(w), ch] += w
    return out
