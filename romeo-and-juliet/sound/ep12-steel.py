# R&J III.1 · 29 Dec 2026 · v3 = v2 + the steel and the storm (Ian: "there is no thunder … wasn't there supposed to be a
#   thunder clap and lightning during the duel" · "I also heard no blade sounds or sword clashing in either scene").
#   v2's swords sat so far back that the drums and the rain covered them. Both duels now get the real recorded clashes,
#   parries, beats, binds and whips (Freesound, courter, CC0 — the I.1 set), each cut to its impact so nothing rings,
#   a few paces off (HP 150, LP 6 kHz, stone reflections): duel one (Mercutio and Tybalt) from "They fight" through
#   Romeo's "beat down their weapons", lighter under his words; duel two (Romeo and Tybalt) hard and fast to Tybalt's fall.
#   The storm: a real thunderclap as the second fight breaks, and another before Tybalt falls (BigSoundBank CC0 3115,
#   3114), wide across the sky, on top of v2's far rumbles.
# v6 (29 Dec, Ian: "the thunder is still very soft … another thunder clap when Tybalt is struck … why do the sword strikes
#   sound so weak — use the sword sounds from the I.1 market fight, they were more resonant" · "a lightning strobe should
#   accompany the thunder as Tybalt is struck" · "we should hear his rapier fall to the ground, hit the street and
#   reverberate"): run on ep12-lift.py's output (voices up, bed down in the fights). The steel is the I.1 set; here it is
#   4 dB louder with a longer, fuller ring-off in the stone square (a 0.7 s tail, no bell); the big strike is driven harder;
#   the 559.6 clap moves to the strike itself (561.7, v2 time) as a full thunderbolt with the lightning in the picture
#   (art/ep12-r-falls-1-l.mp4); the roll ducks for Tybalt's rapier hitting the street (BigSoundBank CC0 1774), with a
#   bounce and the square's echo.
# usage: ep12-steel.py <v2.mp3> <dir of rj-game-*.mp3> <dir of b3114/b3115.mp3> <out.mp3>
import sys, subprocess, numpy as np, scipy.signal as sg
V2, SD, TD, OUT = sys.argv[1:5]; SR = 44100; S = lambda t: int(round(t * SR))
rng = np.random.default_rng(1229)
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def flt(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x).astype(np.float32)
x = dec(V2)
def hit(name, keep=.22, tau=.05):
    y = dec('%s/rj-game-%s-v1.mp3' % (SD, name), 1); i = int(np.argmax(np.abs(y)))
    y = y[max(0, i - S(.004)):i + S(keep)].copy(); y *= np.exp(-np.arange(len(y)) / (tau * SR)); y[-S(.03):] *= np.linspace(1, 0, S(.03))
    return y / (np.abs(y).max() + 1e-9)
K = {'clash': [hit('clash-%d' % i, .3, .07) for i in range(3)], 'parry': [hit('parry-%d' % i, .16, .035) for i in range(3)],
     'beat': [hit('beat-%d' % i, .14, .03) for i in range(3)], 'bind': [hit('bind', .45, .2)],
     'swish': [hit('whip-fast-%d' % i, .3, .12) for i in range(3)]}
GAIN = {'clash': 1.0, 'parry': .8, 'beat': .6, 'bind': .55, 'swish': .35}
SQ = np.random.default_rng(612).standard_normal((S(.7), 2)).astype(np.float32) * np.exp(-np.arange(S(.7)) / (.16 * SR))[:, None].astype(np.float32)
SQ = sg.sosfilt(sg.butter(2, [250, 4500], 'band', fs=SR, output='sos'), SQ, axis=0).astype(np.float32); SQ /= np.sqrt((SQ ** 2).sum(0))
def place(y):
    y = flt(y, 150, 6000); out = np.zeros((len(y) + S(.75), 2), np.float32)
    for c in (0, 1): t_ = sg.fftconvolve(y, SQ[:, c]) * .35; out[S(.02):S(.02) + len(t_), c] += t_[:len(out) - S(.02)]
    out[:len(y), 0] += y * .9; out[:len(y), 1] += y * .9
    for d, g, p in [(.017, .32, -.5), (.029, .27, .6), (.047, .2, -.3), (.071, .14, .4), (.11, .08, 0)]:
        i = S(d); z = flt(y, 200, 3500) * g; out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    return out
PH = [['swish', 'clash', 'parry', 'beat'], ['beat', 'beat', 'clash', 'parry'], ['clash', 'bind', 'swish', 'clash'],
      ['parry', 'clash', 'beat'], ['swish', 'clash', 'clash', 'parry', 'beat'], ['bind', 'swish', 'clash']]
def phrases(a, b, rest=(.5, 1.2), step=(.18, .34)):
    ev, t = [], a
    while t < b:
        for k in PH[rng.integers(len(PH))]:
            if t >= b: break
            ev.append((t, k)); t += rng.uniform(*step)
        t += rng.uniform(*rest)
    return ev
w = x[S(536):S(545.5)].mean(1); spk = float(np.sqrt(np.mean(w[np.abs(w) > .01] ** 2)))
EV = [(t, k, 2.0) for t, k in phrases(333.0, 344.4)]                          # duel one, full
EV += [(t, k, .8) for t, k in phrases(345.2, 358.6, rest=(1.0, 2.2))]         # under Romeo's "beat down their weapons"
EV += [(t, k, 1.7) for t, k in phrases(546.9, 561.0, rest=(.35, .9), step=(.15, .3))]   # duel two, harder
EV += [(561.3, 'clash', 2.6), (561.45, 'bind', 2.0)]
# 29 Dec (Ian: "when their swords cross for the first time in the animation, pause for a moment, a strobe, and fire our
#   biggest thunder strike"): the clip ep12-r-duel-0-c freezes at the first crossing (1.70 s into it, scene 548.45 before
#   the beat after "I am hurt" is opened) for 1.4 s under a lightning strobe; the steel stops for the freeze but for the one
#   big crossing, and the biggest strike in our library lands on it (the Dracula thunderbolt crack, PD, stephan, with the
#   library's long thunder crash under it).
BIG = 548.45
EV = [e for e in EV if not (BIG - .35 <= e[0] <= BIG + 1.45)] + [(BIG, 'clash', 3.0), (BIG + .03, 'bind', 1.6)]                              # the last meeting before Tybalt falls
for t, k, g0 in EV:
    y = K[k][rng.integers(len(K[k]))]; r = rng.choice([.88, .94, 1.0, 1.06, 1.12])
    y = sg.resample_poly(y, 100, int(round(100 * r))).astype(np.float32)
    z = place(y) * (spk * 16.0 * GAIN[k] * g0 * rng.uniform(.85, 1.1)); i = S(t + rng.uniform(-.015, .015)); x[i:i + len(z)] += z
def clap(f, a, b, pk):
    y = dec('%s/%s' % (TD, f), 1)[S(a):S(b)].copy()
    y = sg.sosfilt(sg.butter(2, 50, 'high', fs=SR, output='sos'), y); y = sg.sosfilt(sg.butter(2, 7000, 'low', fs=SR, output='sos'), y)
    y[-S(.6):] *= np.linspace(1, 0, S(.6))
    st = np.zeros((len(y) + 800, 2), np.float32); st[:len(y), 0] = y; st[400:400 + len(y), 1] = y * .95
    return st * (10 ** (pk / 20) / np.abs(st).max())
crack = dec(TD + '/crack.mp3', 1)[S(.45):S(6.4)]; roll = dec(TD + '/crash.mp3', 1)[S(2.15):S(15.5)]
st = np.zeros((max(len(crack), len(roll) + S(.12)) + 800, 2), np.float32)
for c_, o_, g_ in ((crack, 0, 1.0), (roll, S(.12), .8)):
    c_ = sg.sosfilt(sg.butter(2, 35, 'high', fs=SR, output='sos'), c_).astype(np.float32); c_[-S(.8):] *= np.linspace(1, 0, S(.8))
    c_ = c_ / np.abs(c_).max() * g_; st[o_:o_ + len(c_), 0] += c_; st[o_ + 300:o_ + 300 + len(c_), 1] += c_ * .96
def drive(st, k=4.0): return (np.tanh(st / np.abs(st).max() * k) / np.tanh(k)).astype(np.float32)
BOLT = drive(st)
def hush(t, db=-6):                                             # a breath of near-silence before a bolt makes it land harder
    e = np.ones(len(x), np.float32); a_, b_ = S(t - .55), S(t - .02); e[a_:b_] = 10 ** (db / 20)
    sm = S(.08); e[a_ - sm:b_ + sm] = np.convolve(e[a_ - sm:b_ + sm], np.ones(sm) / sm, 'same'); x[:] *= e[:, None]
hush(BIG - .15); hush(561.7 - .15)
st = BOLT * 10 ** (-1.0 / 20); i = S(BIG - .15); x[i:i + len(st)] += st[:len(x) - i]
# Tybalt struck (561.7): the thunderbolt again, with 3114's long roll; the roll dips 9 dB while his rapier hits the street
STRIKE = 561.7; DROP = 562.55
c = clap('b3114.mp3', 1.50, 12.0, -3.0); c[:len(BOLT)] += BOLT[:len(c)] * 10 ** (-2.0 / 20)
dip = np.ones(len(c), np.float32); a_, b_ = S(DROP - STRIKE + .15 - .2), S(DROP - STRIKE + .15 + 1.6)
dip[a_:b_] = 10 ** (-9 / 20); dip = np.convolve(dip, np.ones(S(.15)) / S(.15), 'same').astype(np.float32); c *= dip[:, None]
i = S(STRIKE - .15); x[i:i + len(c)] += c[:len(x) - i]
y = dec(SD + '/b1774.mp3', 1); y = y / np.abs(y).max()
y2 = sg.resample_poly(y, 100, 108).astype(np.float32)          # the bounce: the same blade, a touch higher, softer
rap = np.zeros(len(y) + S(.5), np.float32); rap[:len(y)] += y; rap[S(.32):S(.32) + len(y2)] += y2 * .45
rap = flt(rap, 120, 9000); out = np.zeros((len(rap) + S(1.6), 2), np.float32); out[:len(rap)] += rap[:, None] * .9
ir = np.random.default_rng(1774).standard_normal((S(1.5), 2)).astype(np.float32) * np.exp(-np.arange(S(1.5)) / (.32 * SR))[:, None].astype(np.float32)
ir = sg.sosfilt(sg.butter(2, [300, 6000], 'band', fs=SR, output='sos'), ir, axis=0).astype(np.float32); ir /= np.sqrt((ir ** 2).sum(0))
for d, g_, p_ in [(.021, .35, -.4), (.037, .3, .5), (.058, .22, -.2), (.09, .15, .3)]:
    k_ = S(d); out[k_:k_ + len(rap), 0] += rap * g_ * (1 - p_) / 2; out[k_:k_ + len(rap), 1] += rap * g_ * (1 + p_) / 2
for ch in (0, 1): t_ = sg.fftconvolve(rap, ir[:, ch]) * .5; out[:len(t_), ch] += t_[:len(out)]
out *= spk * 9.0 / np.abs(out).max(); i = S(DROP); x[i:i + len(out)] += out[:len(x) - i]
ceil = 10 ** (-.8 / 20); g = np.minimum(1, ceil / np.maximum(np.abs(x).max(1), 1e-9))
k_ = S(.005); g = np.minimum(g, -sg.convolve(-np.pad(g, (k_, k_), mode='edge'), np.ones(2 * k_ + 1) / (2 * k_ + 1), mode='valid')[:len(g)])
x *= g[:, None]; print('events', len(EV), 'peak', round(float(np.abs(x).max()), 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
