# R&J I.1 → v19 · the yard band under Romeo and Benvolio, the rehearsal at the end of the scene
# usage: mix_ep01.py <v18.mp3> <out.mp3> <layout.json>
import sys, json, subprocess, numpy as np
sys.path.insert(0, '/tmp/band'); sys.path.insert(0, '/tmp/rj1n/work')
SRCF, OUTF, LAY = sys.argv[1:4]
import band as B
from bed import birds, group_laugh
SR = B.SR; BEAT = B.BEAT; BAR = B.BAR
lp, hp = B.lp, B.hp
def dec(p, ch=1):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def rmsdb(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
def trim(y, th=-45):
    w = int(.02 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > th)[0]
    return y[on[0] * w:(on[-1] + 1) * w]

v = dec(SRCF, 2); N0 = len(v)
# speech envelope (50 ms) for ducking and for finding the last line's end
sp = B.sg.sosfilt(B.sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1))
w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
T_IN0, T_IN1 = 670.0, 686.0                   # the cousins come near the yard as Romeo enters
reg = env[int(T_IN1 * 20):int(990 * 20)]
thr = np.percentile(reg, 45)
speech = env > thr
last = max(i for i in range(int(985 * 20), m) if speech[i]) * 0.05 + .05
print('speech thr', round(thr, 1), 'last line ends', round(last, 2))
sp_lvl = np.mean(env[int(T_IN1 * 20):int(990 * 20)][speech[int(T_IN1 * 20):int(990 * 20)]])

# ── the band through the conversation ──────────────────────────────────────────────────────────────────
SEQ = ['R', 'V', 'R', 'R2', 'V2', 'I', 'R', 'V', 'R2', 'R', 'V', 'I', 'R', 'R2', 'V2', 'R', 'V', 'R']
TB = 660.0                                    # beat 0 of the tune (we join them mid-song)
stop = TB + np.ceil((last + .9 - TB) / BAR) * BAR
print('band stops at', round(stop, 2))
L1 = stop + 3 - T_IN0
st = B.score(SEQ, T_IN0, (T_IN0 - TB) / BEAT, L1, rng_seed=1597, stop_at=stop)
dry = B.mixdown(st, {'mel': 1.6, 'pad': 2.4, 'harp': .5, 'bass': 1.3, 'drum': 1.05})
# the players stop: what is still ringing is damped within a third of a second; the fiddler carries on a beat alone
t = np.arange(len(dry)) / SR + T_IN0
dry *= np.clip(1 - (t - (stop + .18)) / .35, 0, 1)
stray = B.held('solo', 69, .5, xf=.2); B.put(dry, stray, stop + .06 - T_IN0, .55)
B.put(dry, B.perc('Tumba-HitN_v3_rr1_Sum.wav', -1, .6), stop + .02 - T_IN0, .5)
band = B.place(dry, seed=11)[:len(dry)]
# the walk: they come close as Romeo enters, then the yard drifts nearer and farther as they walk
tt = np.arange(len(band)) / SR + T_IN0
rr = np.random.default_rng(92); ph = rr.uniform(0, 6.28, 2)
drift = 1.6 * np.sin(2 * np.pi * tt / 31 + ph[0]) + 1.0 * np.sin(2 * np.pi * tt / 17 + ph[1])
fade = np.clip((tt - T_IN0) / (T_IN1 - T_IN0), 0, 1) ** 1.5
duck = np.interp(tt, np.arange(m) * .05, speech.astype(float))
k = int(.6 * SR); c = np.cumsum(np.r_[0, duck]); dk = np.empty_like(duck); s_ = (c[k:] - c[:-k]) / k; dk[:len(s_)] = s_; dk[len(s_):] = s_[-1]
voice_db = rmsdb(v[int(T_IN1 * SR):int(990 * SR)].mean(1))
target = voice_db - 13.5                      # the band sits about 15 dB under the voices
gain_db = target - rmsdb(band[int((T_IN1 + 10 - T_IN0) * SR):int((stop - 20 - T_IN0) * SR)].mean(1))
g = 10 ** ((gain_db + drift - 4.0 * dk) / 20) * fade
band *= g[:, None]

# ── the rehearsal: stop, talk, a laugh, count in, and away ─────────────────────────────────────────────────
TK = '/tmp/band/takes/%02d.wav'
def vplace(y, db):
    y = hp(lp(y, 4800), 170); y = y / (10 ** (rmsdb(y) / 20)) * 10 ** (db / 20)
    return B.place(y * 1.0, seed=31)[:len(y) + int(.9 * SR)] * 1.6
talk_db = sp_lvl - 6.0
ev = []; tcur = stop + .75
for n, gap in ((2, .3), (3, .25), (6, -.1)):
    y = trim(dec(TK % n)); ev.append((tcur, vplace(y, talk_db))); tcur += len(y) / SR + gap
lg = group_laugh(5); lg = hp(lp(lg, 3800), 200)
ev.append((tcur - .15, B.place(lg / (10 ** (rmsdb(lg) / 20)) * 10 ** ((talk_db - 7) / 20), seed=41)[:len(lg) + SR]))
tcur += len(lg) / SR * .6 + .5
y = trim(dec(TK % 8)); ev.append((tcur, vplace(y, talk_db))); tcur += len(y) / SR + .7
# the count, in half time: uno (1) · due (3) · tre (5) · quattro (7); the band comes in on the next 1
cnt = dec(TK % 9); wd = [(0.0, .66), (1.32, 1.9), (2.48, 3.14), (3.92, 4.64)]
TC = tcur
for i, (a, b) in enumerate(wd):
    seg = cnt[int(a * SR):int((b + .08) * SR)].copy(); f = int(.02 * SR); seg[-f:] *= np.linspace(1, 0, f)
    ev.append((TC + i * 2 * BEAT, vplace(seg, talk_db + 1)))
TE = TC + 8 * BEAT                            # the band comes in
fill = np.zeros(int(2 * SR), np.float32)
for j, b in enumerate((6.5, 7, 7.5)):
    B.put(fill, B.perc('Quinto-HitN_v%d_rr1_Sum.wav' % (1 + j), 0, .3), (b - 6.5) * BEAT, .45)
# in again, together: two bars of vamp, then the singer speaks the refrain in time over them, and we leave them behind
SEQ2 = ['P', 'R', 'V']
L2 = 14 * BAR + 2
st2 = B.score(SEQ2, TE, 0, L2, rng_seed=1600)
dry2 = B.mixdown(st2, {'mel': .9, 'pad': 2.4, 'harp': .55, 'bass': 1.35, 'drum': 1.15})
band2 = B.place(np.r_[np.zeros(int(1.5 * BEAT * SR), np.float32), dry2], seed=11)
fl = B.place(fill, seed=11)[:len(fill) + SR]
band2[:len(fl)] += fl
band2 *= 10 ** ((voice_db - 9.0 - rmsdb(band2.mean(1)[int(1.5 * BEAT * SR):int((1.5 * BEAT + 3 * BAR) * SR)])) / 20)   # nearer
t2 = np.arange(len(band2)) / SR - 1.5 * BEAT
FO0, FO1 = 10.5 * BAR, 13.2 * BAR
band2 *= (np.clip(1 - (t2 - FO0) / (FO1 - FO0), 0, 1) ** 2)[:, None]
# the singer: each line of the refrain stretched so its strong words fall on the beats the tune gives them
def splace(y, db):
    # the singer is the one they all listen to: clearer than the talk, the yard still around him
    y = hp(lp(y, 7000), 140); y = y / (10 ** (rmsdb(y) / 20)) * 10 ** (db / 20)
    o = np.zeros((len(y) + int(1.6 * SR), 2), np.float32); o[:len(y)] += y[:, None] * .8
    for d, gg, pan in ((.019, .3, -.5), (.033, .26, .6), (.052, .2, -.2), (.077, .15, .4)):
        i = int(d * SR); z = lp(y, 4500) * gg; o[i:i + len(y), 0] += z * (1 - pan) / 2 * 1.4; o[i:i + len(y), 1] += z * (1 + pan) / 2 * 1.4
    for ch, sd in ((0, 51), (1, 58)):
        r_ = np.random.default_rng(sd); n = int(1.3 * SR); tt_ = np.arange(n) / SR
        ir = lp(r_.standard_normal(n) * np.exp(-6.91 * tt_ / 1.3), 3500); ir /= np.sqrt(np.sum(ir ** 2))
        wv_ = B.sg.fftconvolve(y, ir)[:len(o)] * .2; o[:len(wv_), ch] += wv_
    return o
RB = TE + 2 * BAR                             # the refrain's first downbeat
SING = json.load(open('/tmp/band/singer.json'))
for ln in SING:
    r = ln['r']
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', ln['file'], '-af', 'atempo=%.4f' % (1 / r), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32).copy()
    ev.append((RB + ln['b0'] * BEAT - ln['w0'] * r, splace(y, talk_db + 4.0)))
# the band gives way a little under him
tr = np.arange(len(band2)) / SR + TE - 1.5 * BEAT
band2 *= (10 ** (-3.5 * np.clip(np.minimum((tr - (RB - 1.5)) / 1.0, (RB + 30 * BEAT - tr) / 1.5), 0, 1) / 20))[:, None]
END = TE + FO1 + 1.2

# ── assemble ──────────────────────────────────────────────────────────────────────────────────────────
N = int(END * SR) + 1
out = np.zeros((N, 2), np.float32); out[:min(N, N0)] += v[:N]
def add(x, at):
    i = int(at * SR); n = min(len(x), N - i)
    if n > 0: out[i:i + n] += x[:n]
add(band, T_IN0)
for at, x in ev: add(x, at)
add(band2, TE - 1.5 * BEAT)
# the yard's birds carry on where the scene's own bed fades out
bd = birds(END - 988 + 2); bd = bd / (10 ** (rmsdb(bd) / 20)) * 10 ** ((sp_lvl - 27) / 20)
tb = np.arange(len(bd)) / SR + 988
bd *= np.clip((tb - 989) / 6, 0, 1) * np.clip((END - tb) / 2.5, 0, 1)
dly = int(.011 * SR); add(np.c_[bd, np.r_[np.zeros(dly, np.float32), bd[:-dly]]], 988)
pk = np.max(np.abs(out)); print('peak', round(float(pk), 3), 'end', round(END, 2), 'was', round(N0 / SR, 2))
out = np.clip(out, -.99, .99)
out.tofile('/tmp/band/ep01.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/band/ep01.f32',
                '-b:a', '128k', OUTF], check=True)
json.dump({'band_in': T_IN0, 'stop': stop, 'talk': [round(a, 2) for a, _ in ev], 'count': TC, 'enter': TE, 'end': END,
           'gain_db': float(gain_db), 'sp_lvl': float(sp_lvl), 'voice_db': float(voice_db)}, open(LAY, 'w'), indent=1)
