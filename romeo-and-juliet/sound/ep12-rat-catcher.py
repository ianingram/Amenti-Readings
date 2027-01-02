# R&J III.1 · 2 Jan 2027 · v16 over v15 — the drum corps into the first duel (Ian: "'Tybalt, you rat-catcher' — this line
#   should be accompanied by strings, and a few quick snare hits; it should add attention. Spread the snare hits into the
#   fight, and heighten the drums: this is what the drum corps is for.")
#   · strings: the dark strings of the Fortune's Fool instrumental (the band's own) swelling under "Alla stoccata… Tybalt,
#     you rat-catcher, will you walk?", then kept low and taut under the taunts to the fight;
#   · the Capulet snares (our rj-corps-march hits, VSCO 1 marching snare, VSCO 2 CE Snare2; CC0): flam accents on "Tybalt,"
#     "rat-catcher" and "walk?" with a drag between; single flams punctuating Mercutio's "Good King of Cats" speech at its
#     sentence ends; a roll on "I am for you", and a rising roll after "Come, sir, your passado";
#   · the fight: the full corps (both snares, Tybalt's tenors, Lady Montague's bass drum) in a cadence locked to the fight's
#     own beat (123 bpm, from the scene), growing through it, giving way a little under Romeo's "Draw, Benvolio… Hold,
#     Tybalt!", last accent on the final beat before Tybalt's thrust (360.74 s), then dead silence as before.
#   Nothing outside 289–362 s changes.
#   usage: ep12-rat-catcher.py v15.wav fortunes-fool-instrumental-v7.mp3 words.json out.wav   (CORPS=/tmp/dr)
import sys, os, json, subprocess, importlib.util, numpy as np, scipy.signal as sg
V, FF, WORDS, OUT = sys.argv[1:5]; SR = 44100; S = lambda t: int(round(t * SR))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('drums', os.path.join(HERE, '../../rhyme-studio/san-zeno-suite/drums.py'))
dr = importlib.util.module_from_spec(spec); spec.loader.exec_module(dr)
def dec(p, ch=2, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t is not None else []) + ['-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def square(x, wet=.22, seed=51):                                                 # the stone square's air
    n = S(.9); rng = np.random.default_rng(seed); y = x * (1 - wet)
    for c in (0, 1):
        ir = (rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
        y[:, c] += sg.oaconvolve(x[:, c], ir)[:len(x)] * wet
        for d, a in ((.019, .22), (.043, .15), (.077, .1)): k = S(d); y[k:, c] += x[:-k, c] * a
    return y.astype(np.float32)
x = dec(V); A, B = 289.0, 362.0; L = S(B - A); tt = np.arange(L) / SR + A
vref = float(np.sqrt(np.mean(x[S(38):S(125)] ** 2)))
W = json.load(open(WORDS)); talk = np.zeros(L, np.float32)
for s0, s1 in W:
    i0, i1 = S(max(A, s0 - .06) - A), S(min(B, s1 + .1) - A); talk[max(0, i0):max(0, i1)] = 1
k = S(.15); talk = np.convolve(talk, np.ones(k) / k, 'same').astype(np.float32)
# 1 · strings
st = dec(FF, ss=10.4, t=B - 292.4 + 1)[:S(B - 292.4)]
st = st / float(np.sqrt(np.mean(st[:S(8)] ** 2)))
st = np.pad(st, ((S(292.4 - A), 0), (0, 0)))[:L]
st = square(lp(st, 7000), .26)
sdb = np.interp(tt, [289, 292.4, 293.0, 296.2, 299.5, 330.0, 332.3, 334.0, 360.6, 361.1], [-60, -60, -10, -10, -19, -19, -14, -17, -15, -60])
strings = st * (vref * 10 ** (sdb / 20) * 10 ** (-3 * talk / 20))[:, None]
# 2 · snares: the line, the taunts, the roll into the fight
ln = dr.Line(B - A + 2); R = lambda t: t - A
def flam(t, v, tenor=False, bass=False):
    ln.hit(R(t) - .018, dr.capulet(v * .4), 'cap'); ln.hit(R(t) - .015, dr.paris(v * .4), 'par')
    ln.hit(R(t), dr.capulet(v), 'cap'); ln.hit(R(t) + .004, dr.paris(v * .95), 'par')
    if tenor: ln.hit(R(t) + .006, dr.tenor(1, v * .8), 'ten')
    if bass: ln.hit(R(t), dr.bass(v * .8), 'bd')
def drag(t, v):                                                                  # two grace strokes into a stroke
    for dt in (-.07, -.035): ln.hit(R(t) + dt, dr.capulet(v * .45), 'cap')
    ln.hit(R(t), dr.capulet(v), 'cap')
flam(293.04, .8); drag(293.84, .75); flam(294.12, .85, tenor=True); ln.roll(R(294.5), .5, 'par', .25, .6); flam(295.44, .95, True, True)
for t in (306.95, 311.95, 315.9, 320.5): flam(t, .7, tenor=(t > 315))
ln.roll(R(324.2), .9, 'cap', .3, .8); ln.roll(R(324.21), .9, 'par', .25, .75); flam(325.62, .85, True, True)
ln.roll(R(331.0), 1.45, 'cap', .2, .9); ln.roll(R(331.01), 1.45, 'par', .2, .9)
# the fight: beats from the scene (librosa, 123 bpm), a cadence on them
BEATS = [332.51, 333.04, 333.55, 334.04, 334.53, 335.06, 335.55, 336.04, 336.55, 337.08, 337.57, 338.03, 338.52, 338.96, 339.45,
         339.91, 340.38, 340.89, 341.38, 341.87, 342.35, 342.82, 343.31, 343.75, 344.21, 344.7, 345.19, 345.67, 346.16, 346.63,
         347.21, 347.72, 348.25, 348.74, 349.25, 349.74, 350.25, 350.76, 351.2, 351.66, 352.11, 352.57, 353.01, 353.5, 353.94,
         354.4, 354.87, 355.31, 355.8, 356.35, 356.84, 357.35, 357.86, 358.35, 358.79, 359.26, 359.77, 360.28, 360.74]
SN = ['3.1.2.1d', '2.1d3.1.', '3.d.2.1.', '2d1d3.2.', '3.1.2d2d', '3.11.2d.', '2.1.3.d.', '3d2d3.3.']   # a beat in 8ths/16ths
TN = ['0...', '..1.', '2...', '1.0.']
for j, tb in enumerate(BEATS[:-1]):
    q = BEATS[j + 1] - tb; s16 = q / 4; f = j / (len(BEATS) - 2); d = .6 + .38 * f
    pat = SN[(j // 2) % len(SN)][(j % 2) * 4:(j % 2) * 4 + 4] if len(SN[0]) == 8 else SN[j % len(SN)]
    for kk, c in enumerate(pat):
        if c == '.': continue
        t = tb + kk * s16; v = {'1': .55, '2': .8, '3': .93, 'd': .5}[c] * d
        if c == 'd':
            for dt in (0, s16 / 2): ln.hit(R(t + dt), dr.capulet(v), 'cap'); ln.hit(R(t + dt) + .004, dr.paris(v * .95), 'par')
            continue
        if c == '3': ln.hit(R(t) - .018, dr.capulet(v * .4), 'cap')
        ln.hit(R(t), dr.capulet(v), 'cap'); ln.hit(R(t) + .003, dr.paris(v * .95), 'par')
    tn = TN[j % len(TN)]
    for kk, c in enumerate(tn):
        if c != '.': ln.hit(R(tb + kk * s16), dr.tenor(int(c), .7 * d), 'ten')
    if j % 2 == 0: ln.hit(R(tb), dr.bass(.75 * d), 'bd')
ln.roll(R(BEATS[-2]), BEATS[-1] - BEATS[-2] - .02, 'cap', .5, 1.0); ln.roll(R(BEATS[-2]) + .006, BEATS[-1] - BEATS[-2] - .02, 'par', .5, 1.0)
flam(BEATS[-1], 1.0, True, True)
sn = ln.out[:L].astype(np.float32)
sn = square(lp(sn, 10000), .2, 61)
ref = float(np.sqrt(np.mean(sn[S(336 - A):S(344 - A)] ** 2))) + 1e-9
ddb = np.interp(tt, [289, 330.5, 332.5, 344.5, 345.3, 357.5, 358.2, 360.9, 361.15], [-4, -4, -6, -4.5, -8, -8, -5, -3.5, -80])
cut = np.ones(L, np.float32); cut[S(361.15 - A):] = 0
sn *= (vref * 10 ** (ddb / 20) / ref * 10 ** (-3 * talk / 20) * cut)[:, None]
add = strings + sn
out = x.copy(); win = out[S(A):S(A) + L]; win += add
pk = float(np.abs(win).max())
if pk > .985:
    over = np.abs(win) > .985; win[over] = np.sign(win[over]) * (.985 + (np.abs(win[over]) - .985) * .2)
for t0_, t1_ in ((293, 296), (300, 320), (333, 344), (346, 357), (358, 361)):
    r = float(np.sqrt(np.mean(add[S(t0_ - A):S(t1_ - A)] ** 2))); print('%.0f-%.0f s  added %.1f dB vs voices' % (t0_, t1_, 20 * np.log10(r / vref)))
print('peak', round(pk, 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_f32le', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
