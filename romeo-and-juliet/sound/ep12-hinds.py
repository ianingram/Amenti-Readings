# R&J III.1 · 29 Dec 2026 · v7: the duel opened to 30 s and scored with Heartless Hinds (Ian: "as soon as they cross swords
#   and we have the terrific lightning strike … the band only … use the snare drums from the Treasure Island score … that
#   escalating sound … this is a climax"). On v6 (v5 timeline): the second duel from the big strike (550.10) to just before
#   the hush of Tybalt's blow (562.70) is replaced by 30.0 s, 13 bars of Hinds at 104 bpm:
#   · the band (Hinds bars 58-71: the end of "the rain", drums out, then the hook and the tag), from the crossing of blades
#     and stopping dead on the last downbeat, right into the hush and the thunderbolt of Tybalt's blow;
#   · the Treasure Island drums gathering for Israel Hands (VSCO kettle rolls, the marching snare rising pp→fff and
#     quickening), stopping dead with the band;
#   · the I.1 steel: a clash on every picture cut (each bar), phrases between them growing denser;
#   · a lightning crack on the four strobe stills; heavy rain under it all (BigSoundBank CC0 0124), matched to the scene.
#   Everything after 562.70 moves 17.4 s later. usage: ep12-hinds.py v6.mp3 rjg_dir e12src_dir band.mp3 vsco_dir rain.mp3 out.mp3
import sys, subprocess, numpy as np, scipy.signal as sg
V6, SD, TD, BAND, VS, RAIN, OUT = sys.argv[1:8]; SR = 44100; S = lambda t: int(round(t * SR))
rng = np.random.default_rng(1230)
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def flt(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f): return sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def put(buf, y, t, g=1.0):
    i = S(t); y = y if y.ndim == 2 else np.stack([y, y], 1); n = min(len(y), len(buf) - i)
    if n > 0: buf[i:i + n] += y[:n] * g
x = dec(V6)
A, B, D = 550.10, 562.70, 30.0; BAR = 60 / 104 * 4; INS = D - (B - A)
seg = np.zeros((S(D), 2), np.float32)
# the rain, at the scene's own level (high band, measured where only rain plays)
r = hp(dec(RAIN), 300)
while len(r) < len(seg): r = np.concatenate([r, r[S(1):]])
ref = flt(x[S(506.0):S(508.4)], 3000, 9000); mine = flt(r[:S(10)], 3000, 9000)
r = r[:len(seg)] * float(np.sqrt(np.mean(ref ** 2)) / np.sqrt(np.mean(mine ** 2))); seg += r
# the big strike as the blades cross (as in the steel step)
crack = dec(TD + '/crack.mp3', 1)[S(.45):S(6.4)]; roll = dec(TD + '/crash.mp3', 1)[S(2.15):S(15.5)]
st = np.zeros((max(len(crack), len(roll) + S(.12)) + 800, 2), np.float32)
for c_, o_, g_ in ((crack, 0, 1.0), (roll, S(.12), .8)):
    c_ = hp(c_, 35); c_[-S(.8):] *= np.linspace(1, 0, S(.8)); c_ = c_ / np.abs(c_).max() * g_
    st[o_:o_ + len(c_), 0] += c_; st[o_ + 300:o_ + 300 + len(c_), 1] += c_ * .96
def drive(s, k=4.0): return (np.tanh(s / np.abs(s).max() * k) / np.tanh(k)).astype(np.float32)
BOLT = drive(st)
put(seg, BOLT, 0.0, 10 ** (-1.0 / 20))
# the band: Hinds bars 58-71, in from the crossing, growing, stopping dead
b = dec(BAND)[S(58 * BAR):S(71 * BAR)]; b = b[:len(seg)]
w = np.linspace(.75, 1.15, len(b), dtype=np.float32)[:, None]; b = b * w; b[-S(.015):] *= np.linspace(1, 0, S(.015))[:, None]
bl = float(np.sqrt(np.mean(b[S(4.6):] ** 2))); put(seg, b, 0.0, 10 ** (-17 / 20) / bl)
# the Treasure Island drums: kettle rolls swelling, the marching snare rising and quickening from bar 2
def load(p):
    y = dec(p, 1); return y
TR = lambda d, v: VS + '/Percussion/Timpani/Rolls/Timpani%d_Roll_v%d_rr1_Sum.wav' % (d, v)
SN = lambda nm: VS + '/VSCO 1 Percussion/drums/snare/drum3_marching/%s.wav' % nm
dr = np.zeros(len(seg), np.float32)
def troll(t0, dur, d, v=5, g=1.0):
    y = load(TR(d, v))
    while len(y) < S(dur): y = np.concatenate([y, y[S(.3):]])
    y = y[:S(dur)]; tt = np.arange(len(y)) / SR; i = S(t0); dr[i:i + len(y)] += y * np.clip(.15 + .85 * tt / dur, 0, 1) * g
troll(1.0, D - 1.0, 2, 5, .9); troll(BAR * 4, D - BAR * 4, 4, 5, .8)
SNS = {nm: load(SN(nm)) for nm in ['snare3_pp_1', 'snare3_p_1', 'snare3_p_3', 'snare3_mp_1', 'snare3_f_1', 'snare3_fff_1']}
t_, t1 = 2 * BAR, D - .03
while t_ < t1:
    f = (t_ - 2 * BAR) / (t1 - 2 * BAR); nm = list(SNS)[min(5, int(f * 6))]
    y = SNS[nm]; i = S(t_); n = min(len(y), len(dr) - i); dr[i:i + n] += y[:n] * (.3 + .6 * f); t_ += .115 - .05 * f
dr[-S(.02):] *= np.linspace(1, 0, S(.02))
drs = np.stack([dr, dr], 1); ir = rng.standard_normal((S(1.4), 2)).astype(np.float32) * np.exp(-np.arange(S(1.4)) / (.25 * SR))[:, None]
drs = drs + np.stack([sg.fftconvolve(dr, ir[:, c])[:len(dr)] for c in (0, 1)], 1) * .03
drs[-S(.02):] *= np.linspace(1, 0, S(.02))[:, None]
dl = float(np.sqrt(np.mean(drs[S(D - 8):] ** 2))); put(seg, drs, 0.0, 10 ** (-16 / 20) / dl)
# the steel (the I.1 set, as in ep12-steel)
def hit(name, keep=.22, tau=.05):
    y = dec('%s/rj-game-%s-v1.mp3' % (SD, name), 1); i = int(np.argmax(np.abs(y)))
    y = y[max(0, i - S(.004)):i + S(keep)].copy(); y *= np.exp(-np.arange(len(y)) / (tau * SR)); y[-S(.03):] *= np.linspace(1, 0, S(.03))
    return y / (np.abs(y).max() + 1e-9)
K = {'clash': [hit('clash-%d' % i, .3, .07) for i in range(3)], 'parry': [hit('parry-%d' % i, .16, .035) for i in range(3)],
     'beat': [hit('beat-%d' % i, .14, .03) for i in range(3)], 'bind': [hit('bind', .45, .2)],
     'swish': [hit('whip-fast-%d' % i, .3, .12) for i in range(3)]}
GAIN = {'clash': 1.0, 'parry': .8, 'beat': .6, 'bind': .55, 'swish': .35}
SQ = np.random.default_rng(612).standard_normal((S(.7), 2)).astype(np.float32) * np.exp(-np.arange(S(.7)) / (.16 * SR))[:, None].astype(np.float32)
SQ = flt(SQ, 250, 4500); SQ /= np.sqrt((SQ ** 2).sum(0))
def place(y):
    y = flt(y, 150, 6000); out = np.zeros((len(y) + S(.75), 2), np.float32)
    for c in (0, 1): t2 = sg.fftconvolve(y, SQ[:, c]) * .35; out[S(.02):S(.02) + len(t2), c] += t2[:len(out) - S(.02)]
    out[:len(y), 0] += y * .9; out[:len(y), 1] += y * .9
    for d, g, p in [(.017, .32, -.5), (.029, .27, .6), (.047, .2, -.3), (.071, .14, .4), (.11, .08, 0)]:
        i = S(d); z = flt(y, 200, 3500) * g; out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    return out
w_ = x[S(536):S(545.5)].mean(1); spk = float(np.sqrt(np.mean(w_[np.abs(w_) > .01] ** 2)))
EV = []
for k in range(2, 13): EV += [(k * BAR, 'clash', 2.2), (k * BAR + .03, 'bind', 1.2)]          # a clash on every cut
PH = [['swish', 'clash', 'parry', 'beat'], ['beat', 'beat', 'clash', 'parry'], ['clash', 'bind', 'swish', 'clash'], ['parry', 'clash', 'beat']]
t_ = 1.6
while t_ < D - .5:
    f = t_ / D
    for kk in PH[rng.integers(len(PH))]:
        if t_ >= D - .5: break
        if min(abs(t_ - k * BAR) for k in range(2, 13)) > .2: EV.append((t_, kk, 1.0 + .8 * f))
        t_ += rng.uniform(.17, .3)
    t_ += rng.uniform(.35, .9) * (1.4 - f)
for t, k, g0 in EV:
    y = K[k][rng.integers(len(K[k]))]; rr = rng.choice([.88, .94, 1.0, 1.06, 1.12])
    y = sg.resample_poly(y, 100, int(round(100 * rr))).astype(np.float32)
    put(seg, place(y), t + rng.uniform(-.01, .01), spk * 16.0 * GAIN[k] * g0 * rng.uniform(.85, 1.1))
# lightning on the strobe stills (bars 2, 4, 8, 11)
cr = hp(dec(TD + '/crack.mp3', 1)[S(.45):S(4.5)], 60); cr[-S(.6):] *= np.linspace(1, 0, S(.6)); cr = drive(np.stack([cr, cr * .95], 1), 3.0)
for k, db in ((2, -4), (4, -4), (8, -3), (11, -2)): put(seg, cr, k * BAR - .02, 10 ** (db / 20))
# splice: v6 up to the strike, the new 30 s, v6 from just before Tybalt's blow
xf = S(.06); out = np.concatenate([x[:S(A)], seg, x[S(B):]])
j = S(A) + len(seg); out[j:j + xf] = seg[-1:] * 0 + out[j:j + xf] * np.linspace(0, 1, xf)[:, None]
ceil = 10 ** (-.8 / 20); g = np.minimum(1, ceil / np.maximum(np.abs(out).max(1), 1e-9))
k_ = S(.005); g = np.minimum(g, -sg.convolve(-np.pad(g, (k_, k_), mode='edge'), np.ones(2 * k_ + 1) / (2 * k_ + 1), mode='valid')[:len(g)])
out *= g[:, None]; print('inserted', round(INS, 3), 'events', len(EV), 'len', round(len(out) / SR, 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
