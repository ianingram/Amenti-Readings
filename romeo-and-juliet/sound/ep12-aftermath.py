# R&J III.1 · 29 Dec 2026 · v8: after Tybalt falls (Ian: "Romeo must stand, linger for a few beats as the music plays and
#   the rain and thunder continue … bells, clanking bells at 8 sec, and then rockets … the flash-bang … the explosions
#   should be impactful and loud"). On v7: 20 s opened just before Benvolio's "Romeo, away" (582.45):
#    0-8  Romeo stands: Heartless Hinds' rain section (bars 52-56, the drums out) under the rain, two thunder rolls;
#    8    the alarm bells start clanking from the towers (library alarm_bells, far, in the stone square), growing;
#   10-20 the crowd stirs under the arcades (BigSoundBank CC0 3515 cut into grains so no words survive), rising;
#         [shouts slot 10.5-14.5: villain, Romeo, Tybalt is slain — added once recorded];
#   13.5  the warning rockets (BigSoundBank CC0 0831 from 107 s), the bursts made heavy with the library cannon, loud;
#   17.0  the flash-bang on the biggest burst: hearing muffled, a ringing in the ears, back by 19.8 s, Benvolio at 20.
#   Everything after 582.45 moves 20 s later. usage: ep12-aftermath.py v7.mp3 sfx_dir e12src_dir band.mp3 rain.mp3 out.mp3 [shouts.wav]
import sys, subprocess, numpy as np, scipy.signal as sg
V7, FX, TD, BAND, RAIN, OUT = sys.argv[1:7]; SH = sys.argv[7] if len(sys.argv) > 7 else None
SR = 44100; S = lambda t: int(round(t * SR)); rng = np.random.default_rng(1231)
def dec(p, ch=2, ss=None, t=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t is not None else []) + ['-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    x = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def bp(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f): return sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def st(y): return y if y.ndim == 2 else np.stack([y, y * .97], 1)
def put(buf, y, t, g=1.0):
    y = st(y); i = S(t); n = min(len(y), len(buf) - i)
    if n > 0: buf[i:i + n] += y[:n] * g
def rms(y): return float(np.sqrt(np.mean(y.astype(np.float64) ** 2)) + 1e-12)
def db(v): return 10 ** (v / 20)
def room(y, secs=1.4, wet=.35, seed=1):
    y = st(y); ir = np.random.default_rng(seed).standard_normal((S(secs), 2)).astype(np.float32) * np.exp(-np.arange(S(secs)) / (secs / 5 * SR))[:, None]
    ir = bp(ir, 200, 5000); ir /= np.sqrt((ir ** 2).sum(0))
    return y * (1 - wet) + np.stack([sg.fftconvolve(y[:, c], ir[:, c])[:len(y)] for c in (0, 1)], 1) * wet
x = dec(V7); P, D = 582.45, 20.0; BAR = 60 / 104 * 4
seg = np.zeros((S(D), 2), np.float32)
# rain, at the scene's level
r = hp(dec(RAIN), 300)
while len(r) < len(seg): r = np.concatenate([r, r[S(1):]])
ref = bp(x[S(506.0):S(508.4)], 3000, 9000); r = r[:len(seg)] * (rms(ref) / rms(bp(r[:S(10)], 3000, 9000))); seg += r
# Hinds' rain section, the drums out, 0-8 s, fading 8-10.5
b = dec(BAND)[S(52 * BAR):S(52 * BAR + 10.5)]; e = np.ones(len(b), np.float32); e[:S(.6)] = np.linspace(0, 1, S(.6)); e[S(8):] = np.linspace(1, 0, len(b) - S(8))
b *= e[:, None]; put(seg, b, 0.0, db(-21) / rms(b[:S(8)]))
# thunder rolls passing over
for f, a, t0, l, g in (('b3115.mp3', 2.0, .8, 9.0, -13), ('b3114.mp3', 1.5, 5.4, 10.0, -15)):
    y = lp(hp(dec(TD + '/' + f, 1, a, l), 40), 3000); y[-S(1.5):] *= np.linspace(1, 0, S(1.5)); put(seg, y, t0, db(g) / np.abs(y).max())
# the alarm bells from 8 s, far in the square, growing
bl = dec(FX + '/alarm_bells.mp3'); bl = np.concatenate([bl, bl[S(2):]])[:S(12.5)]; bl = room(lp(hp(bl, 250), 5500), 1.8, .45, 7)
e = np.linspace(db(-24), db(-13), len(bl)).astype(np.float32); e[-S(1):] *= np.linspace(1, 0, S(1)); put(seg, bl * e[:, None], 8.0, 1 / rms(bl))
# the crowd stirring, grains with no words, low-passed, rising from 10 s
c = dec(FX + '/crowd3515.mp3'); cr = np.zeros((S(10.5), 2), np.float32); t_ = 0.0
while t_ < 10.0:
    L = rng.uniform(.6, 1.8); a = rng.uniform(5, 100); g = dec(FX + '/crowd3515.mp3', 2, a, L) if False else c[S(a):S(a + L)].copy()
    w = np.hanning(len(g)).astype(np.float32)[:, None]; put(cr, g * w, t_); t_ += L * rng.uniform(.35, .6)
cr = room(lp(hp(cr, 200), 1500), 1.6, .4, 9); e = np.linspace(db(-32), db(-21), len(cr)).astype(np.float32); e[-S(1):] *= np.linspace(1, 0, S(1))
put(seg, cr * e[:, None], 9.8, 1 / rms(cr[S(1):]))
if SH: put(seg, room(dec(SH), 1.5, .4, 11), 0.0, 1.0)             # the shouts, already placed on this segment's clock
# the rockets: the volley from 0831, the bursts made heavy with cannon, driven, loud
fw = hp(dec(FX + '/fw0831.mp3', 2, 107.0, 6.5), 45); fw[-S(.8):] *= np.linspace(1, 0, S(.8))[:, None]
k = np.abs(fw).max(1); bursts = []
for i in np.argsort(k)[::-1]:
    if all(abs(i - j) > S(.4) for j in bursts): bursts.append(i)
    if len(bursts) >= 5: break
bursts = sorted(bursts); fwm = fw.copy()
can = hp(dec(FX + '/cannon_near.mp3', 1), 35); can = can[int(np.argmax(np.abs(can))) - S(.01):][:S(3.5)]; can[-S(1):] *= np.linspace(1, 0, S(1))
for j, i in enumerate(bursts): put(fwm, can * (np.abs(fw).max() / np.abs(can).max()) * (1.0 if j else .8), i / SR - .01, .9)
fwm = (np.tanh(fwm / np.abs(fwm).max() * 2.6) / np.tanh(2.6)).astype(np.float32)
T_ROCK = 13.5; put(seg, fwm, T_ROCK, db(-1.5))
big = T_ROCK + bursts[int(np.argmax([k[i] for i in bursts]))] / SR
# the flash-bang at the biggest burst: the world muffled (low-pass opening from 350 Hz) and 7 dB down, a ringing, back by 19.8
T0, MUF = big + .06, min(2.8, 19.8 - big)
i0, i1 = S(T0), min(len(seg), S(T0 + MUF)); blk = S(.01); sos_state = [None, None]; out = seg.copy()
for s in range(i0, i1, blk):
    f = (s - i0) / max(1, i1 - i0); fc = 350 * (16000 / 350) ** (f ** 1.6); g = db(-7 * (1 - f))
    sos = sg.butter(2, min(fc, 18000), 'low', fs=SR, output='sos')
    for ch in (0, 1):
        if sos_state[ch] is None: sos_state[ch] = sg.sosfilt_zi(sos) * seg[s, ch]
        y, sos_state[ch] = sg.sosfilt(sos, seg[s:s + blk, ch], zi=sos_state[ch]); out[s:s + blk, ch] = y * g
seg = out; tt = np.arange(S(MUF + .3)) / SR
ring = (np.sin(2 * np.pi * 3520 * tt) + .8 * np.sin(2 * np.pi * 3547 * tt)) * np.exp(-tt / (MUF / 3)) * np.minimum(1, tt / .05)
put(seg, ring.astype(np.float32), T0, db(-20))
# splice: v7 up to just before Benvolio, the 20 s, v7 from there on; a short crossfade on each side
xf = S(.3); A_ = x[:S(P)].copy(); Bx = x[S(P):].copy()
A_[-xf:] *= np.linspace(1, 0, xf)[:, None]; seg[:xf] = seg[:xf] * np.linspace(0, 1, xf)[:, None] + A_[-xf:]
outall = np.concatenate([A_[:-xf], seg, Bx])
ceil = db(-.8); g = np.minimum(1, ceil / np.maximum(np.abs(outall).max(1), 1e-9))
k_ = S(.005); g = np.minimum(g, -sg.convolve(-np.pad(g, (k_, k_), mode='edge'), np.ones(2 * k_ + 1) / (2 * k_ + 1), mode='valid')[:len(g)])
outall *= g[:, None]; print('big burst at seg', round(big, 2), 'bursts', [round(T_ROCK + i / SR, 2) for i in bursts], 'len', round(len(outall) / SR, 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', OUT],
               input=outall.astype(np.float32).tobytes(), check=True)
