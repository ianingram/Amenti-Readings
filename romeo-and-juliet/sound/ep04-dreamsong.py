# R&J I.4 → v3 · the feast band's dream song in three cut-ins (Ian's lyric; our tune, dream.py)
#   A  before "A visor for a visor" (cue 13, the stage direction, becomes the cut-in): the band sets up, "Ready, lads?",
#      the count-in, two bars, the refrain with the band's call-backs, two bars out.
#   B  after "Why, may one ask?" (end of cue 21): verse 1, then Romeo: "I dreamt a dream tonight."
#   C  after "Strike, drum." and the maskers' drum (cue 33, the exit): verse 2 with the drummer's break, the tag, the end.
# Each cut-in is inserted into the scene (the street stops while we are inside); as we cut back out the band carries on
# for a few seconds, muffled through the palazzo walls, and fades.
# usage: mix4.py <scene-ep04-v2.mp3> <ep04.json> <out.mp3> <out marks.json>
import sys, json, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, '/tmp/dream')
import dream as D
B = D.B; SR = D.SR; BAR = D.BAR; BEAT = D.BEAT
SRCF, EPF, OUTF, OUTM = sys.argv[1:5]
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy()
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def db(x): return 20 * np.log10(rms(x))
def trim(y, th=-42):
    w = int(.01 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > th)[0]
    return y[max(0, on[0] - 1) * w:(on[-1] + 2) * w]
def take(f, fit=None):
    y = dec(f, 1)[:, 0]; y = trim(y)
    if fit and len(y) / SR > fit:
        r = min(1.3, len(y) / SR / fit)
        y = dec_pipe(y, r)
    return y
def dec_pipe(y, r):
    sf.write('/tmp/dream/_t.wav', y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/dream/_t.wav', '-af', 'atempo=%.4f' % r, '/tmp/dream/_t2.wav'], check=True)
    return sf.read('/tmp/dream/_t2.wav', dtype='float32')[0]

QA = json.load(open('/tmp/dream/qa.json'))
PICK = {1: 2, 2: 1, 3: 2, 4: 2, 5: 2, 6: 1, 7: 1, 8: 1, 9: 2, 10: 1, 11: 2, 12: 1, 13: 1, 14: 2, 15: 2, 16: 1}
def lead(n): return QA['lead-%02d/%d' % (n, PICK[n])]['f']
ANS = {'and': ['takes/34.wav', 'takes/36.wav'], 'that': ['takes/35.wav', 'takes/37.wav']}

# ── voices on the little stage ───────────────────────────────────────────────────────────────────────────
def stage_voice(y, wet=.16, pan=0.0):
    y = B.hp(y, 120); y = B.lp(y, 7500, 2)
    out = np.zeros((len(y) + int(2.2 * SR), 2), np.float32)
    out[:len(y), 0] += y * (1 - pan) * .8; out[:len(y), 1] += y * (1 + pan) * .8
    for d, gg, p in [(.019, .3, -.4), (.031, .26, .5), (.052, .2, -.2), (.08, .15, .3)]:
        i = int(d * SR); z = B.lp(y, 5000) * gg
        out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    import scipy.signal as sg
    for ch, sd in ((0, 3), (1, 9)):
        r = np.random.default_rng(sd); rt = 1.6; n = int(rt * SR); tt = np.arange(n) / SR
        ir = B.lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 3600); ir /= np.sqrt(np.sum(ir ** 2))
        w = sg.fftconvolve(y, ir)[:len(out)]; out[:len(w), ch] += w * wet
    return out

# ── the three cut-ins: bar plans and where each sung line falls (bar index) ─────────────────────────────────
S = D.section
def bars_R(tune, under, n=8, start=0, drums='full'): return S('R', tune, under, drums, start, n)
def bars_V(tune, under, n=8, start=0, drums='full'): return S('V', tune, under, drums, start, n)
def tuning_bar():   # the band setting up: a few lute strings, the fiddle's fifths, a tap on the tabor
    return [dict(ch=None, mel=[], tune=None, drums=None)]
A_plan = ([dict(ch=None, mel=[], tune=None, drums=None)] * 2 +              # setting up, "Ready, lads?"
          [dict(ch=None, mel=[], tune=None, drums=None)] +                    # the count
          bars_R('both', False, 2, 6) + bars_R('rec', True) + bars_R('fid', False, 2, 6) + bars_R('fid', False, 2, 0))
A_lines = [(5, 'L', 1), (6, 'and', None), (7, 'L', 2), (8, 'that', None), (9, 'L', 3), (11, 'L', 4)]
A_END = 15          # the cut back outside after bar 15; bars 15-16 play on through the walls
B_plan = bars_V('fid', False, 1, 7) + bars_V('rec', True) + bars_R('fid', False, 3, 0)
B_lines = [(1, 'L', 5), (3, 'L', 6), (5, 'L', 7), (7, 'L', 8)]
B_END = 10
C_plan = (bars_R('both', False, 1, 7) + bars_V('rec', True, 6) +
          [dict(ch=None, mel=[], tune=None, drums='hits', lute=False, viol=False)] +
          bars_V('rec', True, 6, 2) + bars_R('rec', True, 7, 1) +
          [dict(ch=('G', 'G'), mel=[(67, 0, 4)], tune='both', drums='down')])
C_lines = [(1, 'L', 9), (3, 'L', 10), (5, 'L', 11), (8, 'L', 12), (10, 'L', 13), (13, 'L', 14),
           (15, 'L', 15), (18, 'L', 16)]
C_END = len(C_plan) + 1

def tuning(L):
    """setting-up noises for the first L seconds: lute strings plucked one at a time, the fiddle's open fifths, a tap"""
    x = np.zeros(int(L * SR), np.float32); rng = np.random.default_rng(4)
    for t, m in [(.3, 55), (.9, 62), (1.4, 67), (2.6, 59), (3.1, 62)]:
        B.put(x, B.short('harp', m, .9), t, .35 + rng.random() * .1)
    for t in (.6, 2.0):
        B.put(x, B.held('solo', 69, 1.0, xf=.2), t, .22); B.put(x, B.held('solo', 76, 1.0, xf=.2), t + .05, .16)
    B.put(x, B.perc('Conga-Tap1_v1_rr1_Sum.wav', 0, .3), 1.8, .3)
    B.put(x, B.perc('Tumba-HitN_v1_rr1_Sum.wav', -2.0, .5), 3.6, .25)
    return x

def build(plan, lines, end_bar, setup=False):
    st, L = D.score(plan, seed=len(plan) * 7 + 1)
    band = D.mix(st, {'fid': 1.1, 'rec': .9, 'lute': .9, 'viol': .8, 'drum': .95})
    if setup: band[:int(3 * BAR * SR)] = 0; B.put(band, tuning(2 * BAR), 0.0, 1.0)
    voc = np.zeros(len(band) + int(4 * SR), np.float32); vstereo = []
    for (bar, kind, n) in lines:
        t = bar * BAR + .04
        if kind == 'L':
            slot = (2 if n not in (15, 16) else 3) * BAR - .25
            if n in (1, 2): slot = BAR - .1
            y = take(lead(n), slot); vstereo.append((t, stage_voice(y, pan=0.0)))
            B.put(voc, y, t, 1.0)
        else:
            for k, f in enumerate(ANS[kind]):
                y = take(f, BAR - .15); vstereo.append((t + .02 * k, stage_voice(y * .8, wet=.2, pan=(-.35, .35)[k])))
                B.put(voc, y * .8, t + .02 * k, 1.0)
    if setup:
        y = take(QA['chat-ready/1']['f']); vstereo.append((1.2, stage_voice(y * .9, pan=-.15))); B.put(voc, y * .9, 1.2, 1.0)
        c, sr0 = sf.read('/tmp/dream/takes/38.wav', dtype='float32')
        for k, (s0, s1) in enumerate([(0.24, 0.84), (1.0, 1.72), (2.0, 2.46), (2.9, 3.6)]):
            w = c[int(s0 * sr0):int(s1 * sr0)]
            w = np.interp(np.arange(0, len(w) * SR / sr0) * sr0 / SR, np.arange(len(w)), w).astype(np.float32)
            tt = 2 * BAR + k * BEAT - .03
            vstereo.append((tt, stage_voice(w * 1.05, wet=.2, pan=.3))); B.put(voc, w * 1.05, tt, 1.0)
    return band, voc, vstereo, end_bar * BAR

# ── the scene ──────────────────────────────────────────────────────────────────────────────────────────────
v = dec(SRCF, 2)
ep = json.load(open(EPF)); marks = [list(m) for m in ep['cues'][0]['marks']]
sp = B.sg.sosfilt(B.sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1))
w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
thr = np.percentile(env, 50); speech_db = 20 * np.log10(np.mean(10 ** (env[env > thr] / 20)))
print('scene speech level', round(speech_db, 1))
VOC_DB = speech_db + 1.0          # the singer sits as a lead voice
TAV = dec('/tmp/dream/tavern.mp3', 2)
def hall_room(L, seed):
    r = np.random.default_rng(seed); o = r.integers(0, len(TAV) - 1)
    idx = (np.arange(int(L * SR)) + o) % len(TAV); x = TAV[idx]
    x = np.stack([B.lp(x[:, 0], 1500), B.lp(x[:, 1], 1500)], 1)
    return x

CUTS = [('A', json.load(open('/tmp/fix4/cuts.json'))['A'], A_plan, A_lines, A_END, True), ('B', json.load(open('/tmp/fix4/cuts.json'))['B'], B_plan, B_lines, B_END, False),
        ('C', None, C_plan, C_lines, C_END, False)]
pieces = []; pos = 0; shift = []; out_parts = []
tails = []
for name, tcut, plan, lines, end_bar, setup in CUTS:
    band, voc, vst, Lin = build(plan, lines, end_bar, setup)
    tc = tcut if tcut is not None else len(v) / SR
    # band level: voice-relative; ducked under the singer
    k = int(.05 * SR); vv = np.convolve(np.abs(voc), np.ones(k) / k, 'same')[:len(band)]
    vact = (vv > np.percentile(vv[vv > 0], 30) * .5).astype(np.float32) if (vv > 0).any() else np.zeros(len(band))
    vact = np.convolve(vact, np.ones(int(.25 * SR)) / int(.25 * SR), 'same')
    band_st = D.place_hall(band * (1 - .45 * vact[:len(band)] if len(vact) >= len(band) else 1))
    vs = np.zeros((len(band_st) + int(6 * SR), 2), np.float32)
    for (t, y) in vst: B.put(vs[:, 0], y[:, 0], t, 1.0); B.put(vs[:, 1], y[:, 1], t, 1.0)
    act = np.abs(voc) > 1e-4
    g_v = 10 ** ((VOC_DB - db(voc[act])) / 20)
    g_b = 10 ** ((VOC_DB - 8.5 - db(band_st[: int(Lin * SR)].mean(1))) / 20)
    room = hall_room(Lin + 6, 31 + len(name)); g_r = 10 ** ((VOC_DB - 26 - db(room)) / 20)
    n_in = int(Lin * SR)
    inside = np.zeros((n_in, 2), np.float32)
    band_st = np.concatenate([band_st, np.zeros((max(0, n_in - len(band_st)), 2), np.float32)])
    inside += band_st[:n_in] * g_b; inside += vs[:n_in] * g_v; inside += room[:n_in] * g_r
    fi = int(.35 * SR); inside[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(.25 * SR); inside[-fo:] *= np.linspace(1, .0, fo)[:, None]
    # through the walls afterwards: the rest of the band, muffled, fading over ~4 s
    a_ = band_st[n_in:n_in + int(5 * SR)] * g_b; b_ = vs[n_in:n_in + len(a_)] * g_v; rest = a_ + b_[:len(a_)]
    rest = np.stack([B.lp(rest[:, 0], 700), B.lp(rest[:, 1], 700)], 1) * .32
    rest *= np.linspace(1, 0, len(rest))[:, None] ** 1.5
    pieces.append((tc, inside, rest)); print(name, 'at', round(tc, 2), 'inside', round(Lin, 1), 's')

# assemble
segs = []; prev = 0; added = 0.0; outp = []
for (tc, inside, rest) in pieces:
    i = int(tc * SR)
    a = v[prev:i].copy(); fo = int(.3 * SR)
    if len(a) > fo: a[-fo:] *= np.linspace(1, 0, fo)[:, None] ** .5
    outp.append(a); outp.append(inside)
    b0 = len(np.concatenate(outp))
    prev = i
    tails.append((b0, rest))
outp.append(v[prev:].copy())
y = np.concatenate(outp)
for (b0, rest) in tails:
    n = min(len(rest), len(y) - b0)
    if n > 0: y[b0:b0 + n] += rest[:n]
    else:
        y = np.concatenate([y, rest])
# streets back in: a short fade-in after each cut so the street does not click in
y = np.concatenate([y, np.zeros((int(.6 * SR), 2), np.float32)])
pk = np.abs(y).max(); print('peak', round(20 * np.log10(pk), 2))
if pk > .97:
    # round off peaks only
    y = np.tanh(y / .97) * .97
sf.write('/tmp/dream/_out.wav', y, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/dream/_out.wav', '-b:a', '128k', OUTF], check=True)
# marks: every mark after a cut moves by the cut-in's length; cue 13 starts the first cut-in, cue 33 the last
ins = [(tc, len(inside) / SR) for (tc, inside, rest) in pieces]
nm = []
for n, t in marks:
    t2 = t + sum(L for (tc, L) in ins if tc < t - 1e-6)
    nm.append([n, round(t2, 2)])
d = dict(nm)
d[13] = round(ins[0][0] + .05, 2)
d[33] = round(ins[2][0] + sum(L for (tc, L) in ins[:2]) + .05, 2)
nm = [[n, d[n]] for n, _ in marks]
json.dump(nm, open(OUTM, 'w'))
print('length', round(len(y) / SR, 1), 'cut-ins', [(round(a, 1), round(b, 1)) for a, b in ins])
print({n: t for n, t in nm if n in (12, 13, 14, 21, 22, 31, 32, 33)})
