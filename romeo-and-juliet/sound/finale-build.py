# R&J · the curtain call · 26 Dec 2026
# Ian: "end the play with a musical number by the band … go bigger … the best curtain call of all time." The band are the
# major cast (Romeo lead vocals and rhythm guitar, Mercutio lead guitar, Tybalt drums and the big tom, Benvolio bass, Paris
# flute, Juliet harp, the Nurse tambourine; the I.1 brawlers as the drum corps; the Prince the emcee). His notes, in order:
# "pun-ish-ED, so it rhymes"; "the aerial missiles should fly overhead at the climax of the hook"; "a big church bell in
# the mix"; "parade and show horses and carriages, the works"; "end with a 12-string guitar solo"; "bring William
# Shakespeare to the party, he can do the rap … he has to get a big entrance: ladies and gentlemen, William Shakespeare!
# crowd goes wild … he will count himself in in Latin."
# A minor, 4/4, 120 bpm (a bar = 2 s), the I.5 song's band and tune (ep05-party-song.py, here /tmp/fin/fsong.py).
#   bells   6 bars  the big bell tolls three times over Verona, silence
#   march  14 bars  a lone snare far off, coming closer; the drum corps arrives; the Prince's horse, the mounted guard,
#                   the families' carriages, the band's flower wagon; the city pours out
#   v1      8 bars  the band comes in on the big bell — Romeo sings the Prince's last lines ("…and some pun-ish-ED")
#   h1, h2 16 bars  the hook, the crowd with it; at the climax a huge "OH!" and
#   rockets 4 bars  the I.1 rockets overhead (BigSoundBank 0831 from 40 s, as in I.1 v22, and the October whistles), the
#                   air bursts, the big bell under the first burst, a horse startled
#   intro   7 bars  "Ladies and gentlemen… William Shakespeare!" — the Arena goes wild; the quill raised, the hush;
#                   "Unus, duo, tres, quattuor!"
#   rap    26 bars  Shakespeare raps the Prologue (lines 1-12) over the drum corps and the big tom; the crowd answers "O!"
#   v2      4 bars  on the couplet the band crashes back: Romeo, "The which if you with patient ears attend…"
#   solo    8 bars  Mercutio's guitar solo (the I.5 solo), the volleys going up
#   build   4 bars  Mercutio's bridge "For never was a story of more woe…", the crowd's "Oh! Oh! Oh! OH!"
#   lift   12 bars  the lift-off: techno, shells, all the bells of Verona pealing, the big bell on the one
#   call    8 bars  the curtain call: the drum corps rolls under each bow, the Arena cheering
#   hook    8 bars  the last hook, everyone
#   end    12 bars  Romeo alone on a 12-string; the crowd thinning, the horses going home; the big bell's three last strokes
# Sources: VSCO 2 CE (CC0); our own synthesis (Karplus-Strong guitars, the 12-string doubled at the octave on its four low
# courses); voices Gemini Pro TTS through the voice sampler (rj-finale.json; the hook and the crowd's "Oh!" from I.5);
# BigSoundBank (CC0): bell 3446, peals 0829 0994, fireworks 0831, crowd 3515, cheering 0019 2479, applause 2363 0237,
# stadium 1048 1049, horses 0610 0611 1852 1853, wheels 1316, neighs 0284 0460; the October whistles (scene-ep01-v1);
# library horses (walk up, halt, start, snort).
# usage: finale-build.py <pick.json> <out.f32 stereo> <out.json>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
sys.path.insert(0, '/tmp/fin'); sys.path.insert(0, '/tmp/band'); sys.path.insert(0, '/tmp/dream')
import scipy.signal
scipy.signal.fftconvolve = scipy.signal.oaconvolve
import fsong as P
import dream as D
SR = P.SR; BAR = P.BAR; BEAT = P.BEAT; B = P.B
PICK, OUT, OUTJ = sys.argv[1:4]
PK = json.load(open(PICK))
S_ = '/tmp/fin/src/'; LIB = '/tmp/fix4/lib/'
rng = np.random.default_rng(2612)
def dec(p, ch=2, ss=None, t=None, af=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t else []) + ['-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def mono(p, **k): return dec(p, 1, **k)[:, 0]
def _filt(x, sos):
    x = np.asarray(x, np.float32); out = np.empty_like(x); step = 10 * SR; zi = np.zeros((sos.shape[0], 2) + x.shape[1:])
    for a in range(0, len(x), step):
        y, zi = sg.sosfilt(sos, x[a:a + step], axis=0, zi=zi); out[a:a + step] = y
    return out
def lp(x, f, o=2): return _filt(x, sg.butter(o, f, 'low', fs=SR, output='sos'))
def hp(x, f, o=2): return _filt(x, sg.butter(o, f, 'high', fs=SR, output='sos'))
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def at_db(x, db):
    a = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); return x * (10 ** (db / 20) / rms(x[a > 1e-4]))
def fio(x, a, b):
    x = np.asarray(x, np.float32).copy(); n = len(x); ia = min(n, int(round(a * SR))); ib = min(n, int(round(b * SR)))
    if ia: x[:ia] *= np.linspace(0, 1, ia)[(slice(None),) + (None,) * (x.ndim - 1)]
    if ib: x[n - ib:] *= np.linspace(1, 0, ib)[(slice(None),) + (None,) * (x.ndim - 1)]
    return x
def far(x, cut=3500, tail=.9, wet=.45, pan=0.0, seed=7):
    """well away from the microphone: low-passed, early reflections, a decaying tail, the direct sound pulled back"""
    x = np.asarray(x, np.float32); x = x.mean(1) if x.ndim > 1 else x
    x = lp(hp(x, 120), cut); n = int(tail * SR); r = np.random.default_rng(seed)
    ir = (r.standard_normal((n, 2)) * np.exp(-np.arange(n) / (n / 5.5))[:, None]).astype(np.float32); ir /= np.sqrt((ir ** 2).sum(0))
    out = np.zeros((len(x) + n, 2), np.float32); g = (1 - pan) / 2, (1 + pan) / 2
    for c in (0, 1): out[:len(x), c] += x * (.55 * (1 - wet)) * (1.4 * g[c] if pan else 1)
    for d, a in ((.019, .3), (.033, .25), (.057, .2), (.089, .15)):
        k = int(d * SR); out[k:k + len(x), 0] += x * a; out[k + 37:k + 37 + len(x), 1] += x * a
    for c in (0, 1): rv = sg.oaconvolve(x, ir[:, c])[:len(out)]; out[:len(rv), c] += rv * wet
    return out
def put(buf, x, t, g=1.0):
    i = int(round(t * SR))
    if x.ndim == 1 and buf.ndim == 2: x = np.stack([x, x], 1)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g
def env_curve(points, N):
    tt = np.arange(N) / SR; ts, vs = zip(*points); return np.interp(tt, ts, vs).astype(np.float32)
def trim(y, th=-42):
    w = int(.01 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > th)[0]
    return y[max(0, on[0] - 1) * w:(on[-1] + 2) * w]
def tempo(y, r):
    sf.write('/tmp/fin/_t.wav', y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/fin/_t.wav', '-af', 'atempo=%.4f' % r, '/tmp/fin/_t2.wav'], check=True)
    return sf.read('/tmp/fin/_t2.wav', dtype='float32')[0]
def fit(y, L):                                         # tempo only, never pitch: at most 1.3x
    y = trim(y); d = len(y) / SR
    return tempo(y, min(1.3, d / L)) if d > L else y
def grains(src, dur, lo=.6, hi=1.8, cut=1500, seed=0):
    r = np.random.default_rng(seed); out = np.zeros(int(dur * SR) + SR, np.float32); t = 0
    while t < dur:
        g = r.uniform(lo, hi); n = int(g * SR); a = r.integers(0, len(src) - n); seg = src[a:a + n].copy()
        f = int(.08 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        put(out, seg, t); t += g - .08
    return lp(out[:int(dur * SR)], cut)
def tilex(x, n, xf=2.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out

# ── the plan, bar by bar ──────────────────────────────────────────────────────────────────────────────────────
def X(**k): d = dict(ch=None, sect='X', mel=[]); d.update(k); return d
plan, SEC = [], {}
def add(name, bars): SEC[name] = len(plan); plan.extend(bars)
add('bells', [X() for _ in range(6)])
add('march', [X(corps='light') for _ in range(8)])
add('march2', [X(corps='full') for _ in range(6)])
add('v1', P.sect('V', 8, drums='band'))
add('h1', P.sect('H', 8, drums='band', who='solo'))
add('h2', P.sect('H', 8, drums='heavy', who='both'))
add('rockets', [X() for _ in range(4)])
add('intro', [X(corps='light') for _ in range(6)])
add('count', [X()])
RAP_AT = [0, 2, 4, 6, 9, 11, 13, 15, 18, 20, 22, 24]; O_AT = [8, 17]
rap = []
for i in range(26):
    rap.append(dict(ch=P.V_CH[i % 8], sect='R', mel=[], drums='band', corps='full', crash=(i in (0, 9, 18)), fill=(i in (7, 16, 25))))
add('rap', rap)
add('v2', P.sect('V', 4, drums='heavy'))
solo = P.sect('H', 8, drums='heavy', who='solo')
for n, b in enumerate(solo): b['ch'] = P.LIFT_CH[n % 4]; b['mel'] = []; b['fl'] = []
add('solo', solo)
add('build', [dict(ch=c, sect='D', drums='roll', lvl=l, k=k, mel=[]) for k, (c, l) in enumerate((('F', .3), ('F', .5), ('G', .75), ('E', 1.0)))])
lift = P.sect('L', 4, drums='techno', who='synth', mel=[]) + P.sect('H', 8, drums='techno', who='both', synth=True)
for n, b in enumerate(lift[4:]):
    b['sect'] = 'L'; b['lute'] = True; b['ch'] = P.LIFT_CH[n % 4]; b['fl'] = []
    b['mel'] = [(m, bt - 4 * (n % 4), du) for (m, bt, du) in P.LIFT_MEL if 4 * (n % 4) <= bt < 4 * (n % 4) + 4]
add('lift', lift)
add('call', [X(corps='full') for _ in range(8)])
add('hook', P.sect('H', 8, drums='heavy', who='both'))
add('end', [X() for _ in range(12)])
T = {k: v * BAR for k, v in SEC.items()}
NB = len(plan); L = NB * BAR + 10; N = int(L * SR)
print('bars', NB, 'length', L, {k: round(v, 1) for k, v in T.items()}, flush=True)

# ── the band ──────────────────────────────────────────────────────────────────────────────────────────────────
st, _ = P.score(plan)
TG = {'lute': -27, 'str': -30, 'solo': -27, 'bass': -27, 'drum': -20, 'synth': -25, 'flute': -28, 'corps': -15, 'tom': -15}
def band_mix(st):
    out = 0
    for k, x in st.items():
        nz = np.abs(x) > 1e-5
        if nz.sum() == 0: continue
        out = out + x * (10 ** (TG[k] / 20) / rms(x[nz]))
    return out
band = D.place_hall(band_mix(st))
del st
bandf = np.zeros((N, 2), np.float32); put(bandf, band[:N], 0); band = bandf * np.float32(10 ** (-7 / 20))   # the band under the voices, as a song sits
# the march comes from far off: dull and quiet at first, fully here when the band comes in
M0, M1 = T['march'], T['v1']
far_mix = env_curve([(0, 1), (M0, 1), (T['march2'], .6), (M1 - 1, 0), (L, 0)], N)[:, None]
dull = lp(lp(band, 900), 1200)
band = band * (1 - far_mix) + dull * far_mix
band *= env_curve([(0, .18), (M0, .18), (T['march2'], .5), (M1, 1.0), (L, 1.0)], N)[:, None]
# the lift-off lands bigger than the build
band *= env_curve([(0, 1), (T['lift'] - .05, 1), (T['lift'] + .05, 1.6), (T['call'], 1.6), (T['call'] + .5, 1.0), (L, 1.0)], N)[:, None]

# ── the voices ────────────────────────────────────────────────────────────────────────────────────────────────
def sing_voice(y, wet=.1, pan=0.0, rt=1.6):
    """on the stage of an open-air arena: the stone tiers answer, a long open tail"""
    y = B.hp(y, 120); y = B.lp(y, 8000, 2)
    out = np.zeros((len(y) + int(2.5 * SR), 2), np.float32)
    out[:len(y), 0] += y * (1 - pan) * .85; out[:len(y), 1] += y * (1 + pan) * .85
    for d, gg, p in [(.024, .22, -.4), (.041, .2, .5), (.068, .16, -.2), (.11, .12, .3), (.17, .08, -.5)]:
        i = int(d * SR); z = B.lp(y, 4500) * gg
        out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    for ch, sd in ((0, 3), (1, 9)):
        r = np.random.default_rng(sd); n = int(rt * SR); tt = np.arange(n) / SR
        ir = B.lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 3400); ir /= np.sqrt(np.sum(ir ** 2))
        w = sg.oaconvolve(y, ir)[:len(out)]; out[:len(w), ch] += w * wet
    return out
vox = np.zeros((N, 2), np.float32)
VDB = -20.0
def take(tag): return mono(PK[tag])                   # takes are 24 kHz: decoded at the mix rate
# Romeo: verse 1 and verse 2, one line to two bars (the I.5 lead's way)
for k in range(4): put(vox, at_db(sing_voice(fit(take('rv-%02d' % (k + 1)), 3.7)), VDB), T['v1'] + 2 * k * BAR - .03)
for k in range(2): put(vox, at_db(sing_voice(fit(take('rv-%02d' % (k + 5)), 3.7)), VDB), T['v2'] + 2 * k * BAR - .03)
# the hook: the lead singer's own takes as he sang them, beat-quantized by time only (I.5 v21, /tmp/hk2/warped)
def sung_raw(tag, db, t):
    y = mono('/tmp/hk2/warped/%s.wav' % tag.replace('/', '-')); pre = .06
    put(vox, at_db(sing_voice(y), db), t - pre)
    last = int((pre + (7.0 if tag[0] == 'A' else 6.0) * BEAT) * SR); z = fio(y[last:last + int(.75 * SR)].copy(), 0, .25)
    z = B.lp(B.hp(z, 400), 3200)
    for r, (dd, pn) in enumerate(((-10, -.6), (-15, .6), (-20, -.4))):
        put(vox, at_db(sing_voice(z, wet=.2, pan=pn), db + dd), t - pre + last / SR + (r + 1) * BEAT)
for hi, sec in enumerate(('h1', 'h2', 'hook')):
    t = lambda k: T[sec] + 2 * k * BAR - .03
    db = VDB + (2 if sec == 'hook' else 0)
    sung_raw('A1/%d' % (1 + hi % 2), db, t(0)); sung_raw('B/2', db, t(1)); sung_raw('A2/%d' % (2 - hi % 2), db, t(2)); sung_raw('B/2', db, t(3))
for k in range(4): sung_raw('B/2', VDB + 3, T['lift'] + (4 + 2 * k) * BAR - .03)
# the crowd's "Oh!": the twelve I.5 voices sliced and stacked
QA = json.load(open('/tmp/party/qa.json'))
def chunks(y):
    y = trim(y); w = int(.01 * SR); e = np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1))
    on = e > e.max() * .15; segs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or (j + 3 < len(on) and on[j:j + 4].any())): j += 1
            if j - i > 6: segs.append(y[max(0, i - 2) * w:(j + 3) * w])
            i = j
        else: i += 1
    return segs
SM, BG = [], []
for vn in ["Puck", "Sadachbia", "Iapetus", "Fenrir", "Orus", "Charon", "Achird", "Algenib", "Kore", "Aoede", "Leda", "Zephyr"]:
    tg = 'oh-%s/1' % vn
    if tg not in QA: continue
    c = chunks(mono(QA[tg]['f']))
    if len(c) >= 4: SM.append(c[:3]); BG.append(c[3])
    elif c: SM.append(c[:1]); BG.append(c[-1])
def cap(d, Lc):
    d = d[:int(Lc * SR)].copy(); f = min(600, len(d) // 3); d[-f:] *= np.linspace(1, 0, f); return d
crng = np.random.default_rng(77)
def crowd_hit(t, big=False, db=VDB):
    stack = np.zeros((int(3.5 * SR), 2), np.float32)
    for k in range(len(BG)):
        d = BG[k] if big else SM[k][crng.integers(0, len(SM[k]))]
        y = sing_voice(cap(d, 1.1 if big else .38), wet=.3, pan=float(crng.uniform(-.85, .85)), rt=2.0)
        put(stack, y * float(crng.uniform(.6, 1.0)), .03 + float(crng.normal(0, .02)))
    put(vox, at_db(stack, db), t - .03)
crowd_hit(T['h2'] + 7 * BAR + 3 * BEAT, big=True, db=VDB + 2)      # the climax of the hook: the rockets go up on it
for o in O_AT: crowd_hit(T['rap'] + o * BAR, big=True, db=VDB - 1)  # "O!" — the crowd answers each quatrain
for bar in range(2, 4):
    for beat in range(4):
        if bar == 3 and beat == 3: continue
        crowd_hit(T['build'] + (bar * 4 + beat) * BEAT, big=(beat == 3), db=VDB - 4 + 2 * (bar - 2) + (3 if beat == 3 else 0))
crowd_hit(T['lift'], big=True, db=VDB + 1)
# the Prince's introduction, Shakespeare's count and rap, Mercutio's bridge
intro = trim(take('intro')); IN0 = T['intro'] + .4
put(vox, at_db(sing_voice(intro, wet=.16, rt=2.2), VDB + 1), IN0)
NAME_END = IN0 + len(intro) / SR
cnt = chunks(take('count'))[:4]
for k, c in enumerate(cnt): put(vox, at_db(sing_voice(c, wet=.14, rt=2.0), VDB - 4 + (3 if k == 3 else 0)), T['count'] + k * BEAT - .04)
for i, at in enumerate(RAP_AT): put(vox, at_db(sing_voice(fit(take('rap-%02d' % (i + 1)), 3.7)), VDB), T['rap'] + at * BAR - .03)
br = trim(take('bridge')); put(vox, at_db(sing_voice(br, wet=.14, rt=2.0), VDB + 1), T['build'] + .1)
print('intro ends', round(NAME_END - T['intro'], 2), 's into its section; bridge', round(len(br) / SR, 2), 's', flush=True)

# ── guitars: Mercutio's solo (the I.5 solo) and Romeo's 12-string ─────────────────────────────────────────────
grng = np.random.default_rng(1222)
def pluck(m, dur, vel=1.0, bright=.62):
    f = 440.0 * 2 ** ((m - 69) / 12); Nn = int(round(SR / f)); n = int(dur * SR) + Nn
    exc = sg.lfilter([1 - bright], [1, -bright], grng.standard_normal(Nn) * vel)
    x = np.zeros(n); x[:Nn] = exc
    gg = .996 - .0035 * max(0, (m - 60) / 24)
    a = np.zeros(Nn + 2); a[0] = 1; a[Nn] = -gg / 2; a[Nn + 1] = -gg / 2
    y = sg.lfilter([1], a, x)[Nn:]; fo = int(.02 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    return y.astype(np.float32)
def gbody(x, top=6000):
    y = x.copy()
    for fc, q, gg in ((105, 4, .5), (210, 5, .35), (420, 3, .2)):
        b_, a_ = sg.iirpeak(fc, q, fs=SR); y = y + sg.lfilter(b_, a_, x).astype(np.float32) * gg
    return lp(hp(y, 80), top, 2)
GCH = {'Am': [45, 52, 57, 60, 64], 'E': [40, 47, 52, 56, 59, 64], 'F': [41, 48, 53, 57, 60, 65], 'C': [48, 52, 55, 60, 64],
       'G': [43, 47, 50, 55, 59, 67], 'A': [45, 52, 57, 61, 64]}
GL = int((8 * BAR + 3) * SR); gt = np.zeros(GL, np.float32)
def gput(buf, m, t, d, v=1.0): B.put(buf, pluck(m, d + .25, v), t, 1.0)
def gstrum(buf, t, ch, d, v=.35, down=True):
    for k_, m in enumerate(GCH[ch] if down else GCH[ch][::-1]): B.put(buf, pluck(m, d, v * (.8 + .2 * grng.random())), t + k_ * .012, 1.0)
Eg, Hg, Qg = BEAT / 4, BEAT / 2, BEAT
seq = []
t_ = 0
for m in (69, 71, 72, 74, 76, 74, 72, 71): seq.append((m, t_, Eg * 1.6, .9)); t_ += Eg
seq += [(69, t_, Qg, 1.0), (76, t_ + Qg, Qg * 1.4, 1.0)]
t_ = BAR
for m in (81, 79, 77, 76, 77, 76, 74, 72): seq.append((m, t_, Hg * 1.3, .9)); t_ += Hg
t_ = 2 * BAR
for m in (76, 77, 80, 81, 80, 77, 76, 77): seq.append((m, t_, Eg * 1.6, .95)); t_ += Eg
seq += [(80, t_, Qg * 1.5, 1.0), (83, t_ + Qg * 1.5 - Eg, Eg, .6)]
t_ = 3 * BAR
seq += [(81, t_, Hg * 3, 1.0), (76, t_ + 2 * Qg, Hg, .85), (72, t_ + 2.5 * Qg, Hg, .85), (69, t_ + 3 * Qg, Qg * 1.4, .9)]
t_ = 4 * BAR
for m in (69, 72, 76, 81, 84, 83): seq.append((m, t_, Hg * 1.5, .95)); t_ += Hg
seq += [(81, t_, Hg, .9), (84, t_ + Hg, Hg, .9)]
t_ = 5 * BAR
seq += [(88, t_, Qg * 2.2, 1.0), (86, t_ + 2 * Qg, Hg * 1.2, .9), (84, t_ + 2.5 * Qg, Hg * 1.2, .9), (83, t_ + 3 * Qg, Qg * 1.2, .9)]
t_ = 6 * BAR
for m in (83, 81, 80, 77, 76, 74, 72, 71): seq.append((m, t_, Eg * 1.5, .9)); t_ += Eg
for m in (68, 71, 74, 76): seq.append((m, t_, Hg * 1.4, .9)); t_ += Hg
t_ = 7 * BAR
seq += [(81, t_, Hg, 1.0), (76, t_ + Hg, Hg, .9), (72, t_ + 2 * Hg, Hg, .9), (69, t_ + 3 * Hg, Qg * 3, 1.0)]
for (m, tt, d, vv) in seq: gput(gt, m, tt, d, vv)
for k_, ch in enumerate(('Am', 'Am', 'E', 'Am', 'Am', 'Am', 'E', 'Am')):
    gstrum(gt, k_ * BAR, ch, 1.2); gstrum(gt, k_ * BAR + 2.5 * BEAT, ch, .6, .25, down=False)
gt = sing_voice(gbody(gt), wet=.14)[:GL]; so_ = gt[:int(8 * BAR * SR)]
put(vox, gt * (10 ** ((VDB + 1) / 20) / rms(so_[np.abs(so_).max(1) > 1e-4])), T['solo'])
del gt
# Romeo's 12-string: each of the four low courses an octave pair, the two high courses a unison pair, the second string of
# each pair plucked a hair later; slow and free over the hook's melody, then ringing arpeggios, ending on an A major chord
def pluck12(buf, m, t, d, v=1.0):
    B.put(buf, pluck(m, d + .4, v, .55), t, 1.0)
    if m < 62: B.put(buf, pluck(m + 12, d + .3, v * .6, .7), t + .007, 1.0)
    else: B.put(buf, pluck(m, d + .4, v * .8, .6), t + .004, 1.0)
TL = int(26 * SR); tw = np.zeros(TL, np.float32)
def strum12(t, ch, d, v=.4, down=True, gap=.018):
    for k_, m in enumerate(GCH[ch] if down else GCH[ch][::-1]): pluck12(tw, m, t + k_ * gap, d, v * (.8 + .2 * grng.random()))
mel = [(m, b * 1.5, du * 1.5) for (m, b, du) in P.HA]                 # the hook's tune, a little slower and free
for (m, b, du) in mel: pluck12(tw, m, b * BEAT * .75 + float(grng.normal(0, .015)), du * BEAT * .9, .85)
for k_, ch in enumerate(('F', 'G', 'Am', 'Am')): strum12(k_ * 1.5 * BAR * .75, ch, 2.4, .22)
t_ = 6.0
for k_, ch in enumerate(('Am', 'F', 'C', 'G', 'Am', 'E')):              # arpeggios, the octave strings shimmering
    notes = GCH[ch]; pat = [notes[0], notes[2], notes[3], notes[4], notes[3], notes[2]]
    for j_, m in enumerate(pat): pluck12(tw, m, t_ + j_ * Hg * .9, 1.6, .55 + .05 * (j_ == 0))
    t_ += BAR * 1.1
strum12(t_ + .3, 'A', 9.0, .5, gap=.045)                                # the last chord, A major, let ring
tw = gbody(tw, 7500); tw = fio(tw, 0, 4.0)
TW0 = T['end'] + .4
put(vox, at_db(sing_voice(tw, wet=.16, rt=2.2), VDB - 1), TW0)
del tw

# ── the city: bells, horses, carriages, the crowd, the rockets ────────────────────────────────────────────────
fx = np.zeros((N, 2), np.float32)
bell = mono(S_ + 'b3446.mp3'); bell = sg.resample_poly(bell, 100, 84).astype(np.float32)   # the big bell: a deeper bell
bell = fio(bell, 0, 1.5)
def big_bell(t, db=-27):
    put(fx, at_db(far(bell, 5200, 3.0, .5, pan=-.25, seed=31), db), t)
for t in (0.6, 6.6, 12.6): big_bell(t, -25)
big_bell(T['v1'] - .02, -27)
big_bell(T['rockets'] + 3.0, -27)
for k in range(0, 12, 2): big_bell(T['lift'] + k * BAR - .02, -29)
for k, t in enumerate((T['end'] + 9.0, T['end'] + 14.5, T['end'] + 20.0)): big_bell(t, -26 - k)
peal = np.concatenate([mono(S_ + 'b0829.mp3'), mono(S_ + 'b0994.mp3')])
pl = far(tilex(peal, int(28 * SR), 2.0), 6000, 2.2, .5, pan=.2, seed=33)
put(fx, at_db(fio(pl, .8, 5.0), -29), T['lift'] - .3)                    # all the bells of Verona
# the parade: the Prince's horse and the mounted guard on the stone, the carriages, the band's wagon
trot = np.concatenate([mono(S_ + 'b1852.mp3'), mono(S_ + 'b1853.mp3')])
walk = np.concatenate([mono(S_ + 'b0610.mp3'), mono(S_ + 'b0611.mp3')])
wheels = mono(S_ + 'b1316.mp3')
P0, P1 = T['march'] + 4, T['h1'] + 4 * BAR
n_ = int((P1 - P0) * SR)
hv = far(tilex(walk, n_), 3200, 1.2, .5, pan=-.3, seed=41) * env_curve([(0, 0), (4, .5), (14, 1), (P1 - P0 - 6, 1), (P1 - P0, 0)], n_ + int(1.2 * SR))[:, None]
put(fx, at_db(hv, -29), P0)
tr = far(tilex(trot, n_), 3400, 1.2, .5, pan=.35, seed=42) * env_curve([(0, 0), (8, 0), (16, 1), (P1 - P0 - 8, 1), (P1 - P0, 0)], n_ + int(1.2 * SR))[:, None]
put(fx, at_db(tr, -30), P0)
wh = far(tilex(wheels, n_), 2400, 1.2, .5, pan=-.1, seed=43) * env_curve([(0, 0), (12, 0), (20, 1), (P1 - P0 - 8, .8), (P1 - P0, 0)], n_ + int(1.2 * SR))[:, None]
put(fx, at_db(wh, -32), P0)
for f_, t, db, pn in (('horse_walk_up.mp3', T['march'] + 2, -31, -.4), ('horses_halt.mp3', T['v1'] - 2, -33, -.3), ('horse_snort.mp3', T['v1'] + 9, -36, .3)):
    try: put(fx, at_db(far(mono(LIB + f_), 3200, 1.0, .5, pan=pn, seed=44), db), t)
    except Exception as e: print('skip', f_, e)
put(fx, at_db(far(mono(S_ + 'b0284.mp3'), 3600, 1.0, .5, pan=.4, seed=45), -31), T['rockets'] + 1.6)   # a horse startled by the rockets
put(fx, at_db(far(mono(S_ + 'b0460.mp3'), 3400, 1.0, .5, pan=-.5, seed=46), -36), T['rap'] + 10 * BAR)
put(fx, at_db(far(tilex(trot, int(18 * SR)), 2800, 1.4, .55, pan=.5, seed=47), -36) * env_curve([(0, 0), (2, 1), (12, .6), (19, 0)], int(19.4 * SR))[:, None], T['end'] + 2)
# the crowd: talk without words through the march, ebbing under the songs; the eruption for Shakespeare; the bows
cr = mono(S_ + 'b3515.mp3')
talk = grains(cr, L, cut=1700, seed=5)
tk = far(talk, 2200, 1.6, .55, seed=48)[:N]
lvl = env_curve([(0, 0), (T['march'], 0), (T['march2'], .4), (T['v1'], 1), (T['v1'] + 2, .55), (T['rockets'], .55), (T['rockets'] + 2, .9),
                 (T['count'] - 1, .9), (T['count'], .15), (T['rap'] + 52, .35), (T['lift'], .8), (T['call'], 1.0), (T['end'], .6), (T['end'] + 14, .1), (L, 0)], N)
put(fx, at_db(tk, -31) * lvl[:len(tk), None], 0)
cheer = np.concatenate([mono(S_ + 'b0019.mp3'), mono(S_ + 'b2479.mp3')])
appl = np.concatenate([mono(S_ + 'b2363.mp3'), mono(S_ + 'b0237.mp3'), mono(S_ + 'b2363.mp3')])
stad = np.concatenate([mono(S_ + 'b1048.mp3'), mono(S_ + 'b1049.mp3')])
def roar(t, dur, db, up=.3, down=2.5, seed=50):
    n = int(dur * SR); x = tilex(cheer, n, 1.5) + .7 * tilex(appl, n, 1.0)
    y = far(x, 4200, 2.0, .5, seed=seed); put(fx, at_db(fio(y, up, down), db), t)
roar(NAME_END - .15, T['count'] - NAME_END - .4, -22, .2, 1.6)          # the Arena goes wild for Shakespeare
put(fx, at_db(far(stad, 4200, 2.0, .5, seed=51), -25), NAME_END)
roar(T['rockets'] + .5, 5.5, -29, .8, 2.5, 52)                         # cheering the rockets
roar(T['lift'], 22, -30, .5, 3.0, 53)
for k in range(8): roar(T['call'] + k * BAR, 2.6, -26 + (2 if k >= 6 else 0), .15, 1.2, 60 + k)   # a cheer for each bow
roar(T['hook'], 16, -30, .5, 3, 70)
roar(T['end'], 6, -27, .1, 4.5, 71)                                     # the last applause, falling away
# the drum corps: rolls under each bow, a roll and the big tom under the introduction
TP = [mono(f) for f in sorted(__import__('glob').glob('/tmp/vsco/Percussion/Timpani/Timpani1_Hit_v3_rr*_Sum.wav'))]
sn = [B.perc('Snare2-HitNS_v%d_rr%d_Sum.wav' % (v, r), 0, .4) for v in (3, 5) for r in (1, 2)]
def roll(t, dur, db0, db1):
    n = int(dur / (BEAT / 8)); buf = np.zeros(int((dur + 1) * SR), np.float32)
    for j in range(n): B.put(buf, sn[j % 4], j * BEAT / 8, 10 ** ((db0 + (db1 - db0) * j / n) / 20))
    put(fx, at_db(D.place_hall(buf)[:len(buf)], db1 - 2), t)
roll(T['intro'] + 1.0, NAME_END - T['intro'] - .9, -30, -18)
for k in range(8): roll(T['call'] + k * BAR, 1.4, -26, -18)
for k, t in enumerate((NAME_END, NAME_END + BEAT * 1.5, NAME_END + BAR, T['rockets'] + 3.0, T['rockets'] + 5.0)):
    put(fx, at_db(D.place_hall(TP[k % len(TP)]), -25), t)
# the rockets overhead (I.1 v22: BigSoundBank 0831 from 40 s, stereo, overhead not far off) and the October whistles
R0 = T['h2'] + 7 * BAR + 3 * BEAT
fw = dec(S_ + 'b0831.mp3', 2, 40, 15.5, 'highpass=f=50,lowpass=f=7500')
fw = fio(fw, .6, 3.0); put(fx, at_db(fw, -22), R0 - .4)
try:
    wh_ = dec('/tmp/rock/ab/v1.mp3', 2, 336.0, 6.6); put(fx, at_db(fio(wh_, .3, .4), -23), R0 + .8)
    v1a = dec('/tmp/rock/ab/v1.mp3', 2, 339.9, 1.9); v1b = dec('/tmp/rock/ab/v1.mp3', 2, 336.9, 1.5)
    for t, x in ((T['solo'] + 2 * BAR, v1b), (T['solo'] + 5 * BAR, v1a), (T['lift'] + 1 * BAR, v1b), (T['lift'] + 5 * BAR, v1a), (T['lift'] + 9 * BAR, v1b)):
        put(fx, at_db(fio(x, .12, .12), -26), t)
except Exception as e: print('no October whistles', e)
def burst(src, t, db=-23):
    b = dec(S_ + 'b0831.mp3', 2, src - .08, 1.8, 'lowpass=f=1200,lowpass=f=1200,highpass=f=35')
    pk = int(np.argmax(np.abs(b).max(1))); b = fio(b, .01, .6); put(fx, at_db(b, db), t - pk / SR)
burst(108.0, T['rockets'] + 3.0); burst(57.4, T['rockets'] + 5.0)
burst(108.0, T['solo'] + 3 * BAR, -26); burst(57.4, T['solo'] + 6 * BAR, -26)
for k in range(1, 12, 2): burst((108.0, 57.4)[k % 2], T['lift'] + k * BAR + 2 * BEAT, -26)
fw2 = dec(S_ + 'b0831.mp3', 2, 40, 15.5, 'highpass=f=50,lowpass=f=5000'); put(fx, at_db(fio(fw2, 1, 4), -28), T['lift'] + 4)

# ── mix ───────────────────────────────────────────────────────────────────────────────────────────────────────
vm = np.abs(vox.mean(1)); kk = int(.15 * SR); venv = np.convolve(vm, np.ones(kk) / kk, 'same'); vth = np.percentile(venv[venv > 1e-4], 60)
duck = (1 - .4 * np.clip(venv / vth, 0, 1)).astype(np.float32)[:, None]
fx = (np.tanh(fx / .45) * .45).astype(np.float32)                        # the bangs and bells rounded off before the mix
mix = band * duck + vox + fx * (1 - .25 * np.clip(venv / vth, 0, 1))[:, None]
mix *= env_curve([(0, 1), (L - 3, 1), (L, 0)], N)[:, None]
# the level of the play: the voices in the rap and the verses where the speech of V.3 sits (about -21 dB)
seg = vox[int(T['rap'] * SR):int(T['v2'] * SR)]; g_ = 10 ** (-21 / 20) / rms(seg[np.abs(seg).max(1) > 1e-3]); mix *= np.float32(g_); print('master gain', round(20 * np.log10(g_), 1), 'dB')
pk = float(np.abs(mix).max()); k = .88
m = np.abs(mix) > k; mix[m] = np.sign(mix[m]) * (k + (0.99 - k) * np.tanh((np.abs(mix[m]) - k) / (0.99 - k)))
print('peak before limit', round(pk, 3), 'after', round(float(np.abs(mix).max()), 3), flush=True)
mix.astype(np.float32).tofile(OUT)
json.dump({'sections': T, 'length': L, 'name_end': NAME_END, 'bars': NB}, open(OUTJ, 'w'), indent=1)
