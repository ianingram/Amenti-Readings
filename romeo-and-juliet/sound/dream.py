# R&J I.4 · the feast band's dream song · 22 Dec 2026
# Ian: "cut to the band on stage, a much younger band than before, 5-piece band, setting up and playing a song for the
# guests as they arrive" … "lets do it in 4/4 time, traditional 5 piece band". The lyric is Ian's (from Mercutio's dream
# lines); the tune is ours. G major, 4/4, 108 bpm; every lyric line has two bars.
# The five: fiddle (solo violin, the tune), recorder (flute without vibrato, the tune an octave up, and soft long notes
# under the singer), lute (harp played short, broken chords), bass viol (cello section, held roots), tabor (a low drum on
# 1 and 3, a light hit and a tambourine shake on 2 and 4).
# Instruments: VSCO 2 Community Edition (CC0). Library: score(plan) -> dry stems; place_hall(x) puts them on a little stage
# at the far end of a stone hall.
import sys, numpy as np
sys.path.insert(0, '/tmp/band')
import band as B
SR = B.SR
B.BANK['rec'] = B.bank('Woodwinds/Flute/susNV/*.wav', r'susNV_([A-G]#?\d)_v1')
BPM = 108.0; BEAT = 60.0 / BPM; BAR = 4 * BEAT
CH = {'G': (7, 0), 'Em': (4, 1), 'C': (0, 0), 'D': (2, 0), 'Am': (9, 1)}
# chords per half bar
R_CH = [('G', 'G'), ('Em', 'Em'), ('C', 'C'), ('D', 'D'), ('G', 'G'), ('Em', 'Em'), ('Am', 'D'), ('G', 'G')]
V_CH = [('Em', 'Em'), ('C', 'C'), ('G', 'G'), ('D', 'D'), ('Em', 'Em'), ('C', 'C'), ('Am', 'Am'), ('D', 'D')]
R_MEL = [(71, 0, 1), (74, 1, 1), (71, 2, 1), (67, 3, 1), (76, 4, 1.5), (74, 5.5, .5), (71, 6, 2),
         (72, 8, 1), (76, 9, 1), (79, 10, 1), (76, 11, 1), (78, 12, 1), (76, 13, 1), (74, 14, 2),
         (71, 16, 1), (74, 17, 1), (79, 18, 1), (74, 19, 1), (76, 20, 1.5), (79, 21.5, .5), (83, 22, 2),
         (81, 24, 1), (79, 25, 1), (78, 26, 1), (76, 27, 1), (74, 28, 1), (71, 29, 1), (67, 30, 2)]
V_MEL = [(76, 0, 1), (78, 1, .5), (79, 1.5, .5), (83, 2, 2), (81, 4, 1), (79, 5, 1), (76, 6, 2),
         (74, 8, 1), (76, 9, 1), (79, 10, 1), (74, 11, 1), (78, 12, 1.5), (81, 13.5, .5), (78, 14, 1), (74, 15, 1),
         (76, 16, 1), (79, 17, 1), (83, 18, 2), (84, 20, 1), (83, 21, 1), (79, 22, 2),
         (81, 24, 1), (79, 25, .5), (76, 25.5, .5), (72, 26, 2), (74, 28, 1), (78, 29, 1), (81, 30, 2)]

def pc_to(pc, lo): return lo + ((pc - lo) % 12)
def tri(name):
    r, mi = CH[name]; return r, [r, r + (3 if mi else 4), r + 7]

def score(plan, seed=2212):
    """plan: list of bars, each a dict {ch:(c1,c2), mel:[(midi, beat_in_bar, beats)], tune:'fid'|'rec'|'both'|None,
    under:bool (singer over it: tune drops to soft recorder holds), drums:'full'|'light'|'hits'|None, lute, viol}
    Returns stems dict (mono) and total seconds."""
    rng = np.random.default_rng(seed)
    N = int((len(plan) * BAR + 4) * SR)
    st = {k: np.zeros(N, np.float32) for k in ('fid', 'rec', 'lute', 'viol', 'drum')}
    def P(buf, x, t, g):
        t = t + rng.normal(0, .005)
        if t < 0: return
        B.put(st[buf], x, t, g * (1 + rng.normal(0, .07)))
    for bi, b in enumerate(plan):
        t0 = bi * BAR
        chs = b.get('ch')
        if chs:
            for half, c in enumerate(chs):
                tb = t0 + half * 2 * BEAT; r, tr = tri(c)
                if b.get('viol', True):
                    P('viol', B.held('vc_sus', pc_to(r, 43), 2 * BEAT * .97, xf=.3), tb, .34)
                if b.get('lute', True):
                    pat = [pc_to(tr[0], 55), pc_to(tr[2], 59), pc_to(tr[1], 62), pc_to(tr[2], 59)]
                    for k, m in enumerate(pat):
                        P('lute', B.short('harp', m, .6, rr=k), tb + k * .5 * BEAT, .5 if k == 0 else .32)
                if b.get('under') and b.get('tune') != 'none':
                    # soft recorder holds on the third under the singer
                    P('rec', B.held('rec', pc_to(tr[1], 67), 2 * BEAT * .95, xf=.3), tb, .16)
        d = b.get('drums')
        if d in ('full', 'light'):
            P('drum', B.perc('Tumba-HitN_v2_rr%d_Sum.wav' % (1 + bi % 2), -2.0, .6), t0, .55)
            P('drum', B.perc('Tumba-HitN_v1_rr%d_Sum.wav' % (1 + bi % 2), -2.0, .6), t0 + 2 * BEAT, .42)
            for bb in (1, 3):
                P('drum', B.perc('Conga-HitN_v1_rr%d_Sum.wav' % (1 + bb // 3), 1.0, .35), t0 + bb * BEAT, .38 if d == 'full' else .26)
                P('drum', B.perc('Tamb1-Shake_v1_rr%d_Sum.wav' % (1 + bb // 3), 0, .5), t0 + bb * BEAT, .12)
            if d == 'full' and rng.random() < .5:
                P('drum', B.perc('Quinto-Tap1_v1_rr1_Sum.wav', 0, .3), t0 + 3.5 * BEAT, .22)
        elif d == 'hits':      # the drummer's own moment: four hard hits and a roll into the bar
            for k, g in ((0, .9), (1, .8), (2, .85), (3, .95)):
                P('drum', B.perc('Tumba-HitN_v3_rr%d_Sum.wav' % (1 + k % 2), -3.0, .7), t0 + k * BEAT, g)
                P('drum', B.perc('Conga-HitN_v3_rr%d_Sum.wav' % (1 + k % 2), 0, .4), t0 + k * BEAT, g * .6)
            for k in range(6):
                P('drum', B.perc('Conga-HitN_v2_rr%d_Sum.wav' % (1 + k % 2), 1.0, .25), t0 + 3 * BEAT + k * BEAT / 6, .3 + .07 * k)
        elif d == 'down':      # one hit on the downbeat
            P('drum', B.perc('Tumba-HitN_v3_rr1_Sum.wav', -3.0, .9), t0, .9)
            P('drum', B.perc('Tamb1-Shake_v1_rr1_Sum.wav', 0, .6), t0, .2)
        tune = b.get('tune')
        for (m, bt, du) in b.get('mel', []):
            dur = du * BEAT * .95; t = t0 + bt * BEAT
            if tune in ('fid', 'both'): P('fid', B.held('solo', m, dur, xf=.25), t, .5)
            if tune in ('rec', 'both'): P('rec', B.held('rec', m + (12 if tune == 'rec' else 0), dur, xf=.25), t, .42 if tune == 'rec' else .3)
    return st, len(plan) * BAR

def section(kind, tune='fid', under=False, drums='full', start=0, n=8, **kw):
    chs, mel = (R_CH, R_MEL) if kind == 'R' else (V_CH, V_MEL)
    out = []
    for i in range(start, start + n):
        out.append(dict(ch=chs[i % 8], mel=[(m, b - 4 * (i % 8), d) for (m, b, d) in mel if 4 * (i % 8) <= b < 4 * (i % 8) + 4]
                        if not under else [], tune=tune, under=under, drums=drums, **kw))
    return out

def mix(st, g=None):
    g = g or {'fid': 1.0, 'rec': .9, 'lute': .8, 'viol': .9, 'drum': .9}
    return sum(st[k] * g[k] for k in st)

def place_hall(x, seed=5):
    """the band on a little stage at the far end of a stone hall: rounded top, wide early reflections, a long tail"""
    x = B.hp(x, 110); x = B.lp(x, 6000, 2)
    out = np.zeros((len(x) + int(3 * SR), 2), np.float32)
    out[:len(x), 0] += x * .55; out[:len(x), 1] += x * .55
    for d, gg, pan in [(.021, .45, -.5), (.034, .4, .6), (.055, .33, -.2), (.083, .28, .4), (.12, .22, -.7), (.16, .16, .3)]:
        i = int(d * SR); y = B.lp(x, 4200) * gg
        out[i:i + len(x), 0] += y * (1 - pan) / 2 * 1.4; out[i:i + len(x), 1] += y * (1 + pan) / 2 * 1.4
    import scipy.signal as sg
    for ch, sd in ((0, seed), (1, seed + 7)):
        r = np.random.default_rng(sd); rt = 1.8; n = int(rt * SR); tt = np.arange(n) / SR
        ir = B.lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 3200); ir /= np.sqrt(np.sum(ir ** 2))
        w = sg.fftconvolve(x, ir)[:len(out)]; out[:len(w), ch] += w * .3
    return out
