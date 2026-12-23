# R&J I.4 → v6 · the dream song's third cut-in (C) rebuilt (Ian, 22 Dec 2026 evening): "he dreams of Spanish ladies wet —
# replace wet with next; can we get a guitar solo after this line, that continues on as he tells his story."
# C is the last thing in the scene (after cue 33), so the scene up to the cut is kept as it is (v5) and only C is new:
# verse 2 to "Spanish ladies next", then a four-bar Spanish guitar solo with the band, then the guitar stays on under the
# rest of the story, answering each line, through the drummer's break and the tag to the end.
# Guitar: our own plucked-string synthesis (Karplus-Strong, nylon-soft pluck, a small wooden body). Band: dream.py (VSCO 2 CE).
# usage: dreamC.py <scene-ep04-v5.mp3> <cut start s> <new line-10 take.wav> <out.mp3>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
sys.path.insert(0, '/tmp/dream')
import dream as D
B = D.B; SR = D.SR; BAR = D.BAR; BEAT = D.BEAT
SRCF, CUT, L10, OUTF = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy()
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def db(x): return 20 * np.log10(rms(x))
def trim(y, th=-42):
    w = int(.01 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > th)[0]
    return y[max(0, on[0] - 1) * w:(on[-1] + 2) * w]
def dec_pipe(y, r):
    sf.write('/tmp/dream/_t.wav', y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/dream/_t.wav', '-af', 'atempo=%.4f' % r, '/tmp/dream/_t2.wav'], check=True)
    return sf.read('/tmp/dream/_t2.wav', dtype='float32')[0]
def take(f, fit=None):
    y = trim(dec(f, 1)[:, 0])
    if fit and len(y) / SR > fit: y = dec_pipe(y, min(1.3, len(y) / SR / fit))
    return y
QA = json.load(open('/tmp/dream/qa.json'))
PICK = {9: 2, 10: 1, 11: 2, 12: 1, 13: 1, 14: 2, 15: 2, 16: 1}
def lead(n): return L10 if n == 10 else QA['lead-%02d/%d' % (n, PICK[n])]['f']
def stage_voice(y, wet=.16, pan=0.0):
    y = B.hp(y, 120); y = B.lp(y, 7500, 2)
    out = np.zeros((len(y) + int(2.2 * SR), 2), np.float32)
    out[:len(y), 0] += y * (1 - pan) * .8; out[:len(y), 1] += y * (1 + pan) * .8
    for d, gg, p in [(.019, .3, -.4), (.031, .26, .5), (.052, .2, -.2), (.08, .15, .3)]:
        i = int(d * SR); z = B.lp(y, 5000) * gg
        out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    for ch, sd in ((0, 3), (1, 9)):
        r = np.random.default_rng(sd); rt = 1.6; n = int(rt * SR); tt = np.arange(n) / SR
        ir = B.lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 3600); ir /= np.sqrt(np.sum(ir ** 2))
        w = sg.fftconvolve(y, ir)[:len(out)]; out[:len(w), ch] += w * wet
    return out

# ── the guitar ──────────────────────────────────────────────────────────────────────────────────────────────
rng = np.random.default_rng(1222)
def pluck(m, dur, vel=1.0, bright=.55):
    f = 440.0 * 2 ** ((m - 69) / 12); N = int(round(SR / f)); n = int(dur * SR) + N
    exc = rng.standard_normal(N) * vel
    exc = sg.lfilter([1 - bright], [1, -bright], exc)                     # a soft (nylon) pluck: fewer highs
    x = np.zeros(n); x[:N] = exc
    g = .996 - .0035 * max(0, (m - 60) / 24)                              # higher strings ring shorter
    a = np.zeros(N + 2); a[0] = 1; a[N] = -g / 2; a[N + 1] = -g / 2
    y = sg.lfilter([1], a, x)[N:]
    fo = int(.02 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    return y.astype(np.float32)
def body(x):
    y = x.copy()
    for fc, q, gg in ((105, 4, .5), (210, 5, .35), (420, 3, .2)):
        b, a = sg.iirpeak(fc, q, fs=SR); y = y + sg.lfilter(b, a, x).astype(np.float32) * gg
    return B.lp(B.hp(y, 80), 5200, 2)
CHP = {'Em': [40, 47, 52, 55, 59, 64], 'C': [48, 52, 55, 60, 64], 'G': [43, 47, 50, 55, 59, 67], 'D': [50, 57, 62, 66], 'Am': [45, 52, 57, 60, 64]}
def strum(t0, ch, dur, vel=.7, down=True, buf=None):
    notes = CHP[ch] if down else CHP[ch][::-1]
    for k, m in enumerate(notes): B.put(buf, pluck(m, dur, vel * (.8 + .2 * rng.random())), t0 + k * .012, 1.0)
def solo_line(t0, buf):
    """four bars over Em | C | Am | D: a Spanish run, a climbing arpeggio, a cry at the top, a falling run into the verse"""
    E = BEAT / 4; Q = BEAT; H = BEAT / 2
    seq = []
    t = 0
    for m in (64, 66, 67, 69, 71, 69, 67, 66): seq.append((m, t, E * 1.6, .9)); t += E
    for m, d in ((64, H), (59, H), (64, H), (67, H), (71, Q)): seq.append((m, t, d * 1.5, 1.0)); t += d
    seq.append((75, t - E, E * .8, .6))                                   # a grace note: D#, the Spanish colour
    t = BAR
    for m in (72, 71, 69, 67): seq.append((m, t, H * 1.4, .9)); t += H
    for m in (64, 67, 72, 76): seq.append((m, t, H * 1.6, 1.0)); t += H
    t = 2 * BAR
    for m in (69, 72, 76, 81): seq.append((m, t, H * 1.6, 1.0)); t += H
    seq.append((83, t, Q * 1.2, 1.0)); t += Q                              # the cry
    for m in (81, 79, 76): seq.append((m, t, E * 2, .85)); t += E * 1.33
    t = 3 * BAR
    for m in (78, 76, 74, 72, 71, 69, 67, 66, 64, 62, 61, 62): seq.append((m, t, E * 1.5, .85)); t += E
    seq.append((62, 3 * BAR + 3 * Q, Q * 2, 1.0))
    for (m, tt, d, v) in seq: B.put(buf, pluck(m, d + .25, v), t0 + tt, 1.0)
    for k, ch in enumerate(('Em', 'C', 'Am', 'D')):                         # the strummed chord under the solo
        strum(t0 + k * BAR, ch, 1.2, .35, buf=buf); strum(t0 + k * BAR + 2 * BEAT + BEAT / 2, ch, .6, .25, down=False, buf=buf)

# ── the plan ────────────────────────────────────────────────────────────────────────────────────────────────
S = D.section
def bars_R(tune, under, n=8, start=0, drums='full'): return S('R', tune, under, drums, start, n)
def bars_V(tune, under, n=8, start=0, drums='full'): return S('V', tune, under, drums, start, n)
SOLO_AT = 5                                    # bar
C_plan = (bars_R('both', False, 1, 7) + bars_V('rec', True, 4) +          # 0 · 1-4: "She rides…", "he dreams of Spanish ladies next"
          bars_V('rec', True, 4, 4) +                                     # 5-8: the guitar solo
          bars_V('rec', True, 2, 0) +                                     # 9-10: "drums are near his ear at night"
          [dict(ch=None, mel=[], tune=None, drums='hits', lute=False, viol=False)] +   # 11: the drummer's break
          bars_V('rec', True, 6, 2) + bars_R('rec', True, 7, 1) +         # 12-17 · 18-24
          [dict(ch=('G', 'G'), mel=[(67, 0, 4)], tune='both', drums='down')])
for b in C_plan[SOLO_AT:SOLO_AT + 4]: b['tune'] = None; b['lute'] = False  # the guitar takes the lead
C_lines = [(1, 'L', 9), (3, 'L', 10), (9, 'L', 11), (12, 'L', 12), (14, 'L', 13), (17, 'L', 14), (19, 'L', 15), (22, 'L', 16)]
C_END = len(C_plan) + 1

st, L = D.score(C_plan, seed=len(C_plan) * 7 + 1)
band = D.mix(st, {'fid': 1.1, 'rec': .9, 'lute': .9, 'viol': .8, 'drum': .95})
gtr = np.zeros(len(band) + 4 * SR, np.float32)
solo_line(SOLO_AT * BAR, gtr)
# the guitar stays on under the story: a soft strum on each chord, and a short answer after each sung line
gcomp = np.zeros_like(gtr)
for bi, b in enumerate(C_plan):
    if bi <= SOLO_AT + 3 or not b.get('ch') or b.get('drums') == 'hits': continue
    c1, c2 = b['ch']
    strum(bi * BAR, c1, .9, .3, buf=gcomp); strum(bi * BAR + 2 * BEAT, c2, .6, .22, down=False, buf=gcomp); strum(bi * BAR + 3 * BEAT, c2, .5, .18, buf=gcomp)
ANSW = {(11, 'Em'): [64, 67, 71, 69], (12, 'Em'): [71, 69, 67, 64], (13, 'G'): [67, 71, 74, 71], (14, 'G'): [74, 72, 71, 67], (15, 'G'): [67, 69, 71, 74]}
for (bar, kind, n) in C_lines:
    if n < 11: continue
    t = (bar + 1) * BAR + 2 * BEAT
    run = ANSW.get((n, 'Em')) or ANSW.get((n, 'G')) or [67, 71, 74, 79]
    for k, m in enumerate(run): B.put(gcomp, pluck(m, .5, .8), t + k * BEAT / 2, 1.0)
gtr = body(gtr); gcomp = body(gcomp)
band = band + gtr[:len(band)] * (rms(band) / rms(gtr[gtr != 0]) * 1.25) + gcomp[:len(band)] * (rms(band) / rms(gcomp[gcomp != 0]) * .45)

voc = np.zeros(len(band) + int(4 * SR), np.float32); vst = []
for (bar, kind, n) in C_lines:
    t = bar * BAR + .04; slot = (2 if n not in (15, 16) else 3) * BAR - .25
    y = take(lead(n), slot); vst.append((t, stage_voice(y))); B.put(voc, y, t, 1.0)
Lin = C_END * BAR

# ── mix, as mix4b did for the cut-ins ──────────────────────────────────────────────────────────────────────
v = dec(SRCF, 2)
cut = int(CUT * SR); pre = v[:cut]
spv = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), pre.mean(1)); w = int(.05 * SR); m = len(spv) // w
env = 20 * np.log10(np.sqrt((spv[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
thr = np.percentile(env, 50); speech_db = 20 * np.log10(np.mean(10 ** (env[env > thr] / 20)))
VOC_DB = speech_db + 1.0
TAV = dec('/tmp/dream/tavern.mp3', 2)
k = int(.05 * SR); vv = np.convolve(np.abs(voc), np.ones(k) / k, 'same')[:len(band)]
vact = (vv > np.percentile(vv[vv > 0], 30) * .5).astype(np.float32)
vact = np.convolve(vact, np.ones(int(.25 * SR)) / int(.25 * SR), 'same')
band_st = D.place_hall(band * (1 - .45 * vact[:len(band)]))
vs = np.zeros((len(band_st) + int(6 * SR), 2), np.float32)
for (t, y) in vst: B.put(vs[:, 0], y[:, 0], t, 1.0); B.put(vs[:, 1], y[:, 1], t, 1.0)
act = np.abs(voc) > 1e-4
g_v = 10 ** ((VOC_DB - db(voc[act])) / 20)
g_b = 10 ** ((VOC_DB - 8.5 - db(band_st[: int(Lin * SR)].mean(1))) / 20)
r = np.random.default_rng(34); o = r.integers(0, len(TAV) - 1)
room = TAV[(np.arange(int((Lin + 6) * SR)) + o) % len(TAV)]; room = np.stack([B.lp(room[:, 0], 1500), B.lp(room[:, 1], 1500)], 1)
g_r = 10 ** ((VOC_DB - 26 - db(room)) / 20)
n_in = int(Lin * SR)
band_st = np.concatenate([band_st, np.zeros((max(0, n_in - len(band_st)), 2), np.float32)])
inside = band_st[:n_in] * g_b + vs[:n_in] * g_v + room[:n_in] * g_r
fi = int(.35 * SR); inside[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(.25 * SR); inside[-fo:] *= np.linspace(1, .0, fo)[:, None]
a_ = band_st[n_in:n_in + int(5 * SR)] * g_b; b_ = vs[n_in:n_in + len(a_)] * g_v; rest = a_ + b_[:len(a_)]
rest = np.stack([B.lp(rest[:, 0], 700), B.lp(rest[:, 1], 700)], 1) * .32
rest *= np.linspace(1, 0, len(rest))[:, None] ** 1.5
y = np.concatenate([pre, inside, rest, np.zeros((int(.6 * SR), 2), np.float32)])
pk = np.abs(y).max(); print('peak', round(20 * np.log10(pk), 2), 'C', round(Lin, 1), 's (was 51.1)', 'total', round(len(y) / SR, 1))
if pk > .97: y = np.tanh(y / .97) * .97
sf.write('/tmp/dream/_outC.wav', y, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/dream/_outC.wav', '-b:a', '128k', OUTF], check=True)
