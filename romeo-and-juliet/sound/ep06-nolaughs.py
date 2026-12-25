# R&J II.1 v6 · 23 Dec 2026, Ian: "the laughing noises… are strange and weird, get rid of them" — no laughs; the fall
# and the bottles stay.
# (v5) R&J II.1 · the friends at the wall, drunk and laughing (Ian, 22 Dec 2026: "laughing and mocking and jesting, and falling
# down drunk… holding a bottle"). Real recordings (BigSoundBank, CC0): men laughing 2561, 0490, 0489; body falls 2452,
# 2453, 2455; two wine bottles clinking 0230. Short gaps are opened in the talk for the laughs (the lines are not moved
# against each other otherwise); the two always laugh together, a few paces off in the lane, never one close laugh.
# usage: laughs.py <nobed.mp3> <marks.json key 6> <out.mp3> <out marks.json>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
SRC, MK, OUT, OUTM = sys.argv[1:5]; SR = 44100; B = '/tmp/ii1s/'
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f): return sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def trim(y, th=-40):
    w = int(.01 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > th)[0]
    return y[max(0, on[0] - 1) * w:(on[-1] + 2) * w]
v = dec(SRC); marks = json.load(open(MK))
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9); thr = np.percentile(env, 55)
voice_db = 20 * np.log10(np.mean(10 ** (env[env > thr] / 20)))
def lane(x, pan):
    """a few paces off in the lane: rounded top, the wall's slap, a short open tail"""
    x = lp(hp(x, 150), 6500); y = np.zeros(len(x) + int(1.2 * SR), np.float32); y[:len(x)] += x * .8
    for d, g in ((.014, .3), (.033, .18), (.061, .1)): i = int(d * SR); y[i:i + len(x)] += x * g
    rg = np.random.default_rng(3); n = int(.7 * SR); ir = lp(rg.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n), 3000); ir /= np.sqrt(np.sum(ir ** 2))
    y[:len(x) + n - 1] += sg.fftconvolve(x, ir) * .12
    return np.stack([y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)], 1) * 1.414
L = {k: trim(dec(B + 'b%s.mp3' % k, 1)[:, 0]) for k in ('2561', '0490', '0489')}
FALLS = {k: trim(dec(B + 'b%s.mp3' % k, 1)[:, 0]) for k in ('2452', '2453', '2455')}
clink = trim(dec(B + 'b0230.mp3', 1)[:, 0])
def laugh_pair(a, b, dur, db):
    """two men laughing together: two different recordings, offset, panned apart, trimmed to dur"""
    x = np.zeros((int((dur + 1.4) * SR), 2), np.float32)
    for k, (src, off, pan, g) in enumerate(((L[a], 0, -.35, 1.0), (L[b], .25, .35, .8))):
        s = src[:int(dur * SR)].copy(); f = int(.35 * SR); s[-f:] *= np.linspace(1, 0, f)
        y = lane(s, pan); y *= 10 ** ((db - (0 if k == 0 else 2)) / 20) / rms(y[np.abs(y).max(1) > 1e-4]); i = int(off * SR); x[i:i + len(y)] += y[:len(x) - i]
    return x
# (after this time, open this many seconds, what goes in)
W = {'bed': 91.70, 'ape': 140.92, 'us': 160.18, 'pear': 219.84, 'sleep': 227.74}
EV = [(W['sleep'], 1.6, ('fall',))]
# the gaps are filled with the scene's own night (the mix from a stretch nearby where nobody speaks), crossfaded in
quiet = env < thr - 4
def night(t, n):
    need = int(np.ceil(n / w)) + 2; c = int(t * SR / w)
    for d in sorted(range(-len(quiet), len(quiet)), key=abs):
        a = c + d
        if a > 0 and a + need < len(quiet) and quiet[a:a + need].all(): return v[a * w:a * w + n].copy()
    raise SystemExit('no quiet stretch near %.1f' % t)
X = int(.05 * SR); ramp = np.sqrt(np.linspace(0, 1, X))[:, None]
parts = []; prev = 0; shift = []; ins = []
for t, gap, what in EV:
    t = t + .15; i = int(t * SR); g = int(gap * SR); F = night(t, g + 2 * X)
    seg = v[prev:i].copy(); seg[-X:] = seg[-X:] * ramp[::-1] + F[:X] * ramp; parts.append(seg)
    base = sum(len(p) for p in parts); parts.append(F[X:X + g]); nxt = F[X + g:X + g + X]
    prev = i; v[i:i + X] = v[i:i + X] * ramp + nxt * ramp[::-1]
    shift.append((t, gap)); ins.append((base / SR, what))
parts.append(v[prev:]); y = np.concatenate(parts)
y = np.concatenate([y, np.zeros((int(3 * SR), 2), np.float32)])
def put(x, t):
    i = int(t * SR); n = min(len(x), len(y) - i); y[i:i + n] += x[:n]
for t0, what in ins:
    if what[0] == 'laugh': put(laugh_pair(what[1], what[2], what[3], what[4]), t0 + .1)
    else:   # Mercutio lies down hard: a body into the grass, the bottle knocks, and both laugh
        f = lane(lp(FALLS['2453'], 2500), -.2); f *= 10 ** ((voice_db - 4) / 20) / rms(f[np.abs(f).max(1) > 1e-4]); put(f, t0 + .15)
        c = lane(clink[:int(.9 * SR)], .1); c *= 10 ** ((voice_db - 12) / 20) / rms(c[np.abs(c).max(1) > 1e-4]); put(c, t0 + .45)
# bottles clinking as they come up the lane (cue 9, the entrance)
M = dict(map(tuple, marks))
import os
if not os.environ.get('LEAP'):
    c = lane(clink[:int(1.6 * SR)], .5); c *= 10 ** ((voice_db - 14) / 20) / rms(c[np.abs(c).max(1) > 1e-4]); put(c, M[9] + .2)
else:
    # 25 Dec (Ian: "jumping over the wall, why is there a sound of water pouring"): the entrance clink (BSB 0230 runs on
    # into a pour) is gone; the dead-silent gap under the stage direction (the climb) gets the scene's own night, and
    # Romeo lands in the grass inside the wall, a few paces off
    a = int(M[8] * SR); b = int((M[10] - .05) * SR); n_ = b - a
    nt = v[int(67.7 * SR):int(70.9 * SR)].copy(); xf = int(.4 * SR); F = nt.copy()   # the night between the Chorus and Romeo
    while len(F) < n_:
        F[-xf:] = F[-xf:] * np.linspace(1, 0, xf)[:, None] + nt[:xf] * np.linspace(0, 1, xf)[:, None]; F = np.concatenate([F, nt[xf:]])
    F = F[:n_]
    w_ = int(.01 * SR); lv = 20 * np.log10(np.sqrt((y[a:a + n_ // w_ * w_] ** 2).mean(1).reshape(-1, w_).mean(1)) + 1e-9)
    mk = (lv < -52).astype(np.float32); mk = np.convolve(mk, np.ones(15) / 15, 'same'); mk = np.repeat(mk, w_)
    mk = np.concatenate([mk, np.zeros(n_ - len(mk), np.float32)]); y[a:b] += F * mk[:, None]
    print('night under the climb', round(a / SR, 2), round(b / SR, 2), round(float(mk.mean()), 2))
    f = lane(lp(FALLS['2452'], 1400), .3); f *= 10 ** ((voice_db - 15) / 20) / rms(f[np.abs(f).max(1) > 1e-4]); put(f, M[8] + 1.2)
y = y[:len(y) - int(3 * SR) + int(1.5 * SR)]
sf.write('/tmp/ii1s/_l.wav', y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/ii1s/_l.wav', '-b:a', '128k', OUT], check=True)
nm = [[n, round(t + sum(g for (tt, g) in shift if tt < t - 1e-6), 2)] for n, t in marks]
json.dump(nm, open(OUTM, 'w')); print('voice', round(voice_db, 1), 'added', sum(g for _, g in shift), 's')
