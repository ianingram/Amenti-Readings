# R&J I.5 · the party song · 22 Dec 2026
# Ian: "the band can play a song as the ladies exit the carriage and walk in, and the party gets started, dancing … 4/4
# time with catchy lyrics … the preamble, this is what the band is playing … more upbeat. 'Star-crossed lover, he's my
# star-crossed lover, star-crossed lover, she's my star-crossed lover' could be the hook … before the do, do, do, blast
# off techno vibe, but only towards the end. It starts off smooth as they are entering, and then the party gets started …
# the drums should be heavy." And: "the preamble should continue till verse 3."
# A minor, 4/4, 120 bpm (a bar = 2 s). Form: intro 8 · V1 8 · hook 8 · V2 8 · hook 8 · V3 8 · hook 8 · do-do-do 4 · lift-off 12.
# The band: lute (harp played short), violin section, solo violin on the hook, cello, a drummer with bass drum, snare and
# timpani; at the lift-off a synth kick, hats, a saw bass and stabs join (our own synthesis). Samples: VSCO 2 CE (CC0).
# Library: song() -> dry stems of the opening; groove(n_bars, kind) -> instrumental stems for under the scene.
import sys, numpy as np, scipy.signal as sg
sys.path.insert(0, '/tmp/band')
import band as B
SR = B.SR
# 23 Dec 2026 (Ian: "I don't hear any flutes? Flutes were popular back then"): a flute and a piccolo join the band —
# VSCO 2 CE woodwinds (CC0). The flute samples are named an octave low (their A4 sounds A5), so their keys move up 12.
B.BANK['flute'] = {k + 12: v for k, v in B.bank('Woodwinds/Flute/susvib/*.wav', r'susvib_([A-G]#?\d)_v1').items()}
B.BANK['flute_st'] = {k + 12: v for k, v in B.bank('Woodwinds/Flute/stac/*.wav', r'stac_([A-G]#?\d)_v2_rr').items()}
B.BANK['picc_st'] = B.bank('Woodwinds/Piccolo/Stac/*.wav', r'piccolo_([A-G]#?\d)_staccato')
BPM = 120.0; BEAT = .5; BAR = 2.0
CH = {'Am': (9, 1), 'F': (5, 0), 'C': (0, 0), 'G': (7, 0), 'E': (4, 0), 'Dm': (2, 1)}
V_CH = ['Am', 'F', 'C', 'G'] * 2
H_CH = ['F', 'G', 'Am', 'Am', 'F', 'G', 'E', 'Am']
# the hook (Ian, 23 Dec 2026): A "She's my star-crossed lover, he's my star-crossed love" (lead) · B "Star-crossed love,
# star-crossed love" (all three voices, long notes climbing) · A again with he's/she's swapped · B falling home to A.
HA = [(72, 0, .5), (74, .5, .5), (77, 1, 1), (76, 2, .5), (74, 2.5, .5), (72, 3, 1), (71, 4, .5), (74, 4.5, .5), (79, 5, .5), (77, 5.5, .5), (74, 6, 2)]
HB1 = [(72, 0, 1), (74, 1, 1), (76, 2, 2), (76, 4, 1), (79, 5, 1), (81, 6, 2)]
HB2 = [(76, 0, 1), (74, 1, 1), (71, 2, 2), (72, 4, 1), (71, 5, 1), (69, 6, 2)]
HOOK_LINES = [HA, HB1, HA, HB2]
H_MEL = [(m, b + 8 * k, d) for k, L in enumerate(HOOK_LINES) for (m, b, d) in L]
# the lift-off chant: only "star-crossed love", B1 and B2 in turn, over Am Am E Am
LIFT_CH = ['Am', 'Am', 'E', 'Am']
LIFT_MEL = [(m, b + 8 * k, d) for k, L in enumerate((HB1, HB2)) for (m, b, d) in L]
# a verse riff for the fiddle between the sung lines (beats 6-8 of each two-bar line)
V_RIFF = [(69, 6, .5), (72, 6.5, .5), (76, 7, .5), (74, 7.5, .5)]
def pc_to(pc, lo): return lo + ((pc - lo) % 12)
def tri(c):
    r, mi = CH[c]; return r, [r, r + (3 if mi else 4), r + 7]
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)

# ── synthesis (ours) ─────────────────────────────────────────────────────────────────────────────────────────
def kick(g=1.0):
    n = int(.42 * SR); t = np.arange(n) / SR
    f = 46 + 110 * np.exp(-t / .045); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / .16) + .35 * np.random.default_rng(1).standard_normal(n) * np.exp(-t / .004)
    return (x * g).astype(np.float32)
def hat(open_=False, seed=0):
    n = int((.22 if open_ else .05) * SR); t = np.arange(n) / SR
    x = np.random.default_rng(seed).standard_normal(n) * np.exp(-t / (.07 if open_ else .012))
    return B.hp(x.astype(np.float32), 7000, 4) * .5
def saw(f, dur, det=(0,), cut=1800, env=(.005, .12, .6, .08)):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for d in det:
        ff = f * 2 ** (d / 1200); x += sg.sawtooth(2 * np.pi * ff * t + np.random.default_rng(int(abs(d) * 7 + f)).random() * 6.28)
    x /= len(det)
    a, dcy, s, r = env; e = np.ones(n) * s
    na = int(a * SR); nd = int(dcy * SR); nr = int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[na:na + nd] = np.linspace(1, s, len(e[na:na + nd]))
    if nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return B.lp((x * e).astype(np.float32), cut, 2)
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.random.default_rng(9).standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32); seg = int(.05 * SR)
    for i in range(0, n, seg):
        fc = 400 + 7000 * (i / n) ** 2; out[i:i + seg] = B.lp(x[i:i + seg + 2000], fc, 2)[:len(out[i:i + seg])]
    return out * (t / dur) ** 2 * .35

def score(plan, seed=1222):
    """plan: list of bars {ch, sect:'I'|'V'|'H'|'D'|'L', drums:'soft'|'band'|'heavy'|'roll'|'techno'|None, mel:[...]}
    returns dry mono stems"""
    rng = np.random.default_rng(seed)
    N = int((len(plan) * BAR + 4) * SR)
    st = {k: np.zeros(N, np.float32) for k in ('lute', 'str', 'solo', 'bass', 'drum', 'synth', 'flute', 'corps', 'tom')}
    def P(buf, x, t, g, jit=.004):
        t = t + rng.normal(0, jit)
        if t >= 0: B.put(st[buf], x, t, g * (1 + rng.normal(0, .06)))
    for bi, b in enumerate(plan):
        t0 = bi * BAR; c = b.get('ch'); s = b.get('sect'); d = b.get('drums')
        if c:
            r, tr = tri(c)
            # lute: eighth-note broken chord
            pat = [pc_to(tr[0], 57), pc_to(tr[2], 60), pc_to(tr[1], 64), pc_to(tr[2], 67)] * 2
            if s != 'L' or b.get('lute'):
                for k, m in enumerate(pat):
                    P('lute', B.short('harp', m, .45, rr=k), t0 + k * BEAT / 2 * 2 / 2, .42 if k % 4 == 0 else .28)
            # bass: cello
            if s in ('I',):
                P('bass', B.held('vc_sus', pc_to(r, 33), BAR * .97, xf=.4), t0, .3)
            elif s != 'L':
                for k in range(4):
                    P('bass', B.short('vc_pizz', pc_to(r, 33) + (12 if k == 2 else 0), .4), t0 + k * BEAT, .55 if k % 2 == 0 else .4)
                P('bass', B.held('vc_sus', pc_to(r, 45), BAR * .97, xf=.3), t0, .18)
            # strings: soft pads in the intro and hook; offbeat chops in the verses
            if s in ('I', 'H', 'D'):
                for m in (pc_to(tr[1], 64), pc_to(tr[2], 67), pc_to(tr[0], 69)):
                    P('str', B.held('vln_sus', m, BAR * .98, xf=.4), t0, .14 if s == 'I' else .2)
            if s in ('V', 'H', 'L') and d in ('band', 'heavy', 'techno'):
                for k in range(4):
                    for m in (pc_to(tr[1], 64), pc_to(tr[2], 67)):
                        P('str', B.short('vln_spic', m, .18), t0 + k * BEAT + BEAT / 2, .2)
            # the lift-off: saw bass on eighths, ducked by the kick; stabs on the offbeats
            if s == 'L' or b.get('synth'):
                for k in range(8):
                    f = mtof(pc_to(r, 33)); x = saw(f, .24, det=(-6, 6), cut=900, env=(.003, .08, .55, .05))
                    P('synth', x, t0 + k * BEAT / 2, .55 if k % 2 else .35, 0)
                for k in range(4):
                    chord = [pc_to(tr[0], 57), pc_to(tr[1], 60), pc_to(tr[2], 64)]
                    x = sum(saw(mtof(m), .16, det=(-14, -5, 0, 6, 15), cut=3200, env=(.002, .06, .3, .05)) for m in chord) / 3
                    P('synth', x, t0 + k * BEAT + BEAT / 2, .5, 0)
        # melody
        for (m, bt, du) in b.get('mel', []):
            dur = du * BEAT * .95; t = t0 + bt * BEAT
            if b.get('who', 'solo') in ('solo', 'both'): P('solo', B.held('solo', m, dur, xf=.2), t, .5)
            if b.get('who') in ('synth', 'both'):
                P('synth', saw(mtof(m), dur, det=(-10, 0, 10), cut=4200, env=(.004, .1, .7, .06)), t, .3, 0)
        # flute: the tune held (intro, hook doubling an octave up), short answers in the verses
        for (m, bt, du) in b.get('fl', []):
            dur = du * BEAT * .95; t = t0 + bt * BEAT
            if b.get('fl_st'): P('flute', B.short('flute_st', m, min(dur, .35), rr=int(bt * 2)), t, .5)
            else: P('flute', B.held('flute', m, dur, xf=.2), t, b.get('fl_g', .5))
        # piccolo: a trill climbing with the snare roll in the build
        if b.get('sect') == 'D':
            k_ = b.get('k', 0); lo = (84, 86, 88, 91)[k_]; hi = lo + 2; div = (4, 4, 8, 8)[k_]; stop = 4 if k_ < 3 else 3
            for j in range(int(stop * div)):
                prog = (k_ * 4 + j / div) / 16.0
                P('flute', B.short('picc_st', hi if j % 2 else lo, .12, rr=j), t0 + j * BEAT / div, .18 + .5 * prog, .001)
        # drums
        bd = lambda v: B.perc('BDrumNewhit_v%d_rr%d_Sum.wav' % (v, 1 + bi % 2), 0, .9)
        sn = lambda v: B.perc('Snare2-HitNS_v%d_rr%d_Sum.wav' % ({1: 1, 2: 1, 3: 3, 4: 3, 5: 5, 6: 6}[v], 1 + bi % 2), 0, .6)
        if d == 'soft':
            P('drum', B.perc('Conga-HitN_v1_rr1_Sum.wav', 0, .4), t0 + BEAT, .25); P('drum', B.perc('Conga-HitN_v1_rr2_Sum.wav', 0, .4), t0 + 3 * BEAT, .25)
            for k in range(8): P('drum', B.perc('Tamb1-Shake_v1_rr%d_Sum.wav' % (1 + k % 2), 0, .3), t0 + k * BEAT / 2, .06 if k % 2 else .09)
            P('drum', bd(2), t0, .35)
        elif d in ('band', 'heavy'):
            hv = d == 'heavy'
            for kb in ((0, 2.5) if not hv else (0, 1.5, 2.5)):
                P('drum', bd(5 if hv else 3), t0 + kb * BEAT, .8 if hv else .6)
                if hv: P('drum', kick(.55), t0 + kb * BEAT, 1, 0)
            for kb in (1, 3):
                P('drum', sn(5 if hv else 3), t0 + kb * BEAT, .75 if hv else .5)
                if hv: P('drum', B.perc('Snare2-HitSN_v5_rr1_Sum.wav', 0, .5), t0 + kb * BEAT, .35)
            for k in range(8): P('drum', B.perc('Tamb1-Hit_v1_rr%d_Sum.wav' % (1 + k % 2), 0, .25), t0 + k * BEAT / 2, .12 if k % 2 else .18)
            if b.get('crash'): P('drum', B.perc('cymbal-crash1_ff_rr1.wav' if hv else 'cymbal-crash1_mf_rr1.wav', 0, 2.5), t0, .4)
            if b.get('fill'):
                for k in range(4): P('drum', B.perc('Tumba-HitN_v3_rr%d_Sum.wav' % (1 + k % 2), -3 - k, .4), t0 + 3 * BEAT + k * BEAT / 4, .6)
        elif d == 'roll':
            # the build (Ian: "in techno … the do, do, do represents the drums"): a kick on every "do", a snare roll that
            # doubles every bar (quarters, eighths, sixteenths, thirty-seconds) and climbs in pitch, hats opening up, a
            # riser; the last beat drops out to silence before the lift-off lands
            k_ = b.get('k', 0); lvl = b.get('lvl', 1.0)
            kicks = [0, 1, 2, 3] if k_ < 3 else [0, .5, 1, 1.5, 2, 2.5]
            for kb in kicks:
                P('drum', kick(1.0), t0 + kb * BEAT, .95, 0); P('drum', bd(5), t0 + kb * BEAT, .5, 0)
            div = (1, 2, 4, 8)[k_]; stop = 4 if k_ < 3 else 3
            nh = int(stop * div)
            for j in range(nh):
                tt = t0 + j * BEAT / div; prog = (k_ * 4 + j / div) / 16.0
                x = B.perc('Snare2-HitNS_v%d_rr%d_Sum.wav' % ((3, 5, 5, 6)[k_], 1 + j % 2), 5.0 * prog, .4)
                P('drum', x, tt, .35 + .55 * prog, .001)
            for j in range(int(stop * 4)):
                P('drum', hat(k_ >= 2 and j % 2 == 1, bi * 16 + j), t0 + j * BEAT / 4, .12 + .1 * k_, .001)
            if k_ == 0: P('synth', riser(4 * BAR - BEAT), t0, 1.0, 0)
        elif d == 'techno':
            for k in range(4):
                P('drum', kick(1.0), t0 + k * BEAT, .95, 0); P('drum', bd(4), t0 + k * BEAT, .35, 0)
                P('drum', hat(True, bi * 4 + k), t0 + k * BEAT + BEAT / 2, .5, 0)
            for k in range(16): P('drum', hat(False, k + bi), t0 + k * BEAT / 4, .25 if k % 2 else .15, .001)
            for kb in (1, 3): P('drum', sn(5), t0 + kb * BEAT, .65, 0)
            if b.get('crash'): P('drum', B.perc('cymbal-crash1_ff_rr2.wav', 0, 2.5), t0, .45)
        # 23 Dec (Ian: "I did not hear much percussion... Amenti has a drum corps, does it not?"): the drum corps
        # marches through the song as it did in I.1's fight — a snare line, split bass drums and tenors. Verses: a light
        # cadence (snares on the backbeat, taps between, bass drums on one and three); hooks, the dance and the
        # lift-off: the full line — sixteenths in 3-3-2 accents, bass drums answering in pitches, tenors on the
        # accents, a crash every eight bars. The intro and the build are left to the band's own drummer.
        cp = b.get('corps')
        if cp is None and s in ('V', 'H', 'L') and d in ('band', 'heavy', 'techno'):
            cp = 'light' if (s == 'V' and d == 'band') else 'full'
        if cp:
            SNA = lambda v, r: B.perc('Snare2-HitSN_v%d_rr%d_Sum.wav' % (v, r), 0, .45)
            TAPS = lambda r: B.perc('Snare2-taps_v1_rr%d_Sum.wav' % r, 0, .3)
            BDp = lambda semi, v: B.perc('BDrumNewhit_v%d_rr%d_Sum.wav' % (v, 1 + bi % 2), semi, .8)
            if cp == 'light':
                for j in range(8):
                    tt = t0 + j * BEAT / 2
                    if j in (2, 6): P('corps', SNA(7, 1 + j % 2), tt, .8)
                    else: P('corps', SNA(1, 1 + j % 2), tt, .28)
                for j in (13, 14, 15): P('corps', SNA(3, 1 + j % 2), t0 + j * BEAT / 4, .22)
                P('corps', BDp(-3, 4), t0, .7); P('corps', BDp(-7, 3), t0 + 2 * BEAT, .55)
            else:
                ACC = (1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1)
                for j in range(16):
                    tt = t0 + j * BEAT / 4
                    P('corps', SNA(9 if ACC[j] else 3, 1 + j % 2), tt, .85 if ACC[j] else .3)
                for j, semi in ((0, 0), (3, -3), (6, -5), (8, 0), (10, -7), (12, -5)):
                    P('corps', BDp(semi, 5), t0 + j * BEAT / 4, .75)
                for j, semi in ((0, 2), (3, -1), (6, -4), (12, 2)):
                    P('corps', B.perc('Tumba-HitN_v3_rr%d_Sum.wav' % (1 + j % 2), semi, .4), t0 + j * BEAT / 4, .45)
                if bi % 8 == 0: P('corps', B.perc('cymbal-crash1_ff_rr1.wav', 0, 2.5), t0, .35)
        # the big tom (Ian, 24 Dec: "the big tom drum, I don't hear it"): a deep drum you feel — a low timpani hit with a
        # bass drum's beater on top, choked to a second — booming through the corps: once a bar in the verses, a
        # taiko-like figure in the hooks, the dance and the lift-off, and a run down the drums every other bar
        if cp:
            BIG = lambda semi, r: (B.perc('Timpani/Timpani1_Hit_v3_rr%d_Sum.wav' % r, semi, 1.1) * 1.0)
            BEAT_ = lambda v: B.perc('BDrumNewhit_v%d_rr1_Sum.wav' % v, 4, .5)
            def boom(tt, g, semi=0):
                P('tom', BIG(semi, 1 + int(tt * 7) % 2), tt, g); P('tom', BEAT_(6), tt, g * .5)
            if cp == 'light': boom(t0, .8)
            else:
                for bt, g in ((0, 1.0), (1.5, .75), (3, .85), (3.5, .9)): boom(t0 + bt * BEAT, g)
                if bi % 2 == 1:
                    for k, semi in enumerate((3, 1, -1, -3)): boom(t0 + 3 * BEAT + k * BEAT / 4, .7 + .08 * k, semi)
    return st, len(plan) * BAR

def sect(kind, n, start=0, **kw):
    out = []
    for i in range(start, start + n):
        if kind == 'H': c = H_CH[i % 8]; mel = [(m, bt - 4 * (i % 8), du) for (m, bt, du) in H_MEL if 4 * (i % 8) <= bt < 4 * (i % 8) + 4]
        else: c = V_CH[i % 8]; mel = [(m, bt, du) for (m, bt, du) in V_RIFF] if (i % 2 == 1 and kind == 'V' and kw.get('riff', True)) else []
        if kind == 'V': mel = [(m, bt - 4, du) for (m, bt, du) in mel]
        b = dict(ch=c, sect=kind, mel=mel); b.update({k: v for k, v in kw.items() if k != 'riff'})
        if kind == 'V' and mel and i % 4 == 3: b['mel'] = []; b['fl'] = [(m + 12, bt, du) for (m, bt, du) in mel]; b['fl_st'] = True
        if kind == 'H': b['fl'] = [(m + 12, bt, du) for (m, bt, du) in mel]; b['fl_g'] = .32
        if i == start and kind in ('V', 'H', 'L'): b['crash'] = True
        if i == start + n - 1 and kind in ('V', 'H'): b['fill'] = True
        out.append(b)
    return out

FORM = (sect('I', 12, drums='soft', mel=[]) +
        sect('V', 8, drums='band') + sect('H', 8, drums='band', who='solo') +
        sect('V', 8, drums='band') + sect('H', 8, drums='heavy', who='solo') +
        sect('H', 8, drums='heavy', who='both') +                       # the dance: the band alone, fiddle on the tune
        sect('V', 8, drums='heavy') + sect('H', 8, drums='heavy', who='both') +
        [dict(ch=c, sect='D', drums='roll', lvl=l, k=k, mel=[]) for k, (c, l) in enumerate((('F', .3), ('F', .5), ('G', .75), ('E', 1.0)))] +
        sect('L', 4, drums='techno', who='synth', mel=[]) + sect('H', 12, drums='techno', who='both', synth=True))
for b in FORM[-12:]: b['sect'] = 'L'; b['lute'] = True
for n, b in enumerate(FORM[-12:]):           # the lift-off: Am Am E Am under the "star-crossed love" chant, no flute
    b['ch'] = LIFT_CH[n % 4]; b['mel'] = [(m, bt - 4 * (n % 4), du) for (m, bt, du) in LIFT_MEL if 4 * (n % 4) <= bt < 4 * (n % 4) + 4]; b['fl'] = []
for n in range(8):                           # the intro: the solo flute plays the hook tune softly over the lute
    FORM[4 + n]['fl'] = [(m, bt - 4 * n, du) for (m, bt, du) in H_MEL if 4 * n <= bt < 4 * n + 4]; FORM[4 + n]['fl_g'] = .4
for b in FORM[-16:-12]: b['mel'] = []
SECTIONS = {'intro': 0, 'v1': 12, 'h1': 20, 'v2': 28, 'h2': 36, 'dance': 44, 'v3': 52, 'h3': 60, 'do': 68, 'lift': 72, 'end': 88}
assert len(FORM) == 88

def song():
    return score(FORM)

def groove(n, seed=7, drums='band', lift=False):
    """n bars of the band playing on, instrumental: verse and hook in turn (the lift version with the synth layers)"""
    plan = []
    while len(plan) < n:
        if lift:
            plan += sect('V', 8, drums='techno', riff=False) + sect('H', 8, drums='techno', who='both', synth=True)
            for b in plan[-16:]: b['sect'] = 'L'; b['lute'] = True
        else:
            plan += sect('V', 8, drums=drums) + sect('H', 8, drums=drums, who='solo')
    return score(plan[:n], seed)
