# R&J I.4 → v7 · the torches passage in three courses (Ian, 22 Dec 2026: "a lot of words being spoken … break it up in three
# courses, with sound effects … like the watermelon scene, it needs a bit of breathing room")
#   1 · "A torch for me" — a torch catches and burns; the dancers' heels heard faintly through the palazzo walls;
#       after "I am done" a breath: the torch crackles, the band thumps on inside.
#   2 · "Tut, dun's the mouse … we'll draw thee from the mire … we burn daylight, ho!" — a mouse squeaks on "mouse",
#       a horse struggles in the mud on "mire"; after "daylight, ho" a breath: the torches flare up.
#   3 · "Nay, that's not so." / "I mean sir, in delay we waste our lights in vain" — the torches gutter, a candle is
#       blown out after "vain"; after "five wits" a breath: a church bell tells the hour far off, the band swells.
# Breaths: 2.2 s each, opened in the street's own sound from a quiet stretch nearby; nothing moves against the words.
# Sources (BigSoundBank, CC0): fire 1341 (the catch and the flare), fire foley 3322 (the torch burning), mouse 0458,
# steps in mud 0495, horse neighing 0460, blowing out 1603, church bell 3446, steps on parquet 0376 (the dancers);
# the band through the walls: dream.py's feast band (/tmp/dream/feast.mp3).
# usage: torches.py <scene-ep04-v6.mp3> <marks.json> <out.mp3> <out marks.json>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
SRC, MK, OUT, OUTM = sys.argv[1:5]; SR = 44100; B = '/tmp/t4/'
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def at_db(x, db):
    a = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); return x * (10 ** (db / 20) / rms(x[a > 1e-4]))
def st(x, pan=0.0): return np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.414
def seg(x, a, b, f=.05):
    y = x[int(a * SR):int(b * SR)].copy(); n = int(f * SR); y[:n] *= np.linspace(0, 1, n)[:, None] if y.ndim == 2 else np.linspace(0, 1, n); y[-n:] *= (np.linspace(1, 0, n)[:, None] if y.ndim == 2 else np.linspace(1, 0, n)); return y
v = dec(SRC); marks = json.load(open(MK))
# Ian: "a torch for me, just speed up the lines more for Romeo … he sounds sappy and sad, so if we speed up his speech
# patterns in this scene it will help, brighten the mood" — every Romeo line in the street (cue to next cue) at 1.2x
# 23 Dec 2026: Romeo re-voiced in I.4 (plain young conversation, like I.1 and I.2) — no speed-up on the new takes; the
# hard-coded word times below were measured on v6 and are carried onto the re-voiced scene through the cue marks
import os
RATE = float(os.environ.get('RATE', '1.2'))
OLDMK = os.environ.get('OLDMK')
if OLDMK:
    _o = dict(map(tuple, json.load(open(OLDMK)))); _n = dict(map(tuple, marks))
    _k = sorted(set(_o) & set(_n)); _gx = [0.0] + [_o[k] for k in _k]; _gy = [0.0] + [_n[k] for k in _k]
    _p = sorted(set(zip(_gx, _gy))); _gx = [a for a, b in _p]; _gy = [b for a, b in _p]
    _gx.append(_gx[-1] + 1000); _gy.append(_gy[-1] + 1000)
    def gmap(t): return float(np.interp(t, _gx, _gy))
else:
    def gmap(t): return t
RM = dict(map(tuple, marks)); NS_ = sorted(RM)
REG = []
for n in (3, 5, 7, 9, 11, 16, 18, 20, 22, 24, 26, 28, 31):
    a_ = RM[n]; b_ = RM[NS_[NS_.index(n) + 1]] if NS_.index(n) + 1 < len(NS_) else None
    if n == 20: b_ = gmap(206.0)               # "…'tis no wit to go." — the cut-in after "Why, may one ask?" stays as it is
    if n == 31: b_ = gmap(432.85)              # to the band's third cut-in
    if n == 16: a_, b_ = gmap(152.95), gmap(171.45)
    REG.append((a_ - .05, b_ - .02))
J = int(.03 * SR); jr = np.linspace(0, 1, J)[:, None]
pieces = []; prev = 0; MAP = [(0.0, 0.0)]; cur = 0.0
for (r0, r1) in (REG if RATE != 1.0 else []):
    i0, i1 = int(r0 * SR), int(r1 * SR)
    pieces.append(v[prev:i0]); cur += (i0 - prev) / SR; MAP.append((r0, cur))
    sf.write('/tmp/t4/_r.wav', v[i0:i1], SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/t4/_r.wav', '-af', 'atempo=%.3f' % RATE, '/tmp/t4/_r2.wav'], check=True)
    fast = sf.read('/tmp/t4/_r2.wav', dtype='float32')[0]
    pieces.append(fast); cur += len(fast) / SR; MAP.append((r1, cur)); prev = i1
pieces.append(v[prev:])
out_ = pieces[0]
for p_ in pieces[1:]:
    if len(p_) > 2 * J and len(out_) > 2 * J:
        p_ = p_.copy(); p_[:J] = out_[-J:] * (1 - jr) + p_[:J] * jr; out_ = out_[:-J]
    out_ = np.concatenate([out_, p_])
v = out_
MAP.append((10000.0, 10000.0 - (MAP[-1][0] - MAP[-1][1])))
_mx = np.array([m_[0] for m_ in MAP]); _my = np.array([m_[1] for m_ in MAP])
def f(t): return float(np.interp(gmap(t), _mx, _my))
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9); thr = np.percentile(env, 55)
voice_db = 20 * np.log10(np.mean(10 ** (env[env > thr] / 20))); quiet = env < thr - 4
def street(t, n):
    need = int(np.ceil(n / w)) + 2; c = int(t * SR / w)
    for d in sorted(range(-len(quiet), len(quiet)), key=abs):
        a = c + d
        if a > 0 and a + need < len(quiet) and quiet[a:a + need].all(): return v[a * w:a * w + n].copy()
    return np.zeros((n, 2), np.float32)
GAP = 2.2
BRE = [f(171.9), f(186.3), f(200.5)]                     # after "I am done", after "daylight, ho", after "five wits"
X = int(.05 * SR); ramp = np.sqrt(np.linspace(0, 1, X))[:, None]
parts = []; prev = 0; ins = []
vv = v.copy()
for t in BRE:
    i = int(t * SR); g = int(GAP * SR); F = street(t, g + 2 * X)
    s_ = vv[prev:i].copy(); s_[-X:] = s_[-X:] * ramp[::-1] + F[:X] * ramp; parts.append(s_)
    ins.append(sum(len(p) for p in parts) / SR); parts.append(F[X:X + g])
    vv[i:i + X] = vv[i:i + X] * ramp + F[X + g:X + g + X] * ramp[::-1]; prev = i
parts.append(vv[prev:]); y = np.concatenate(parts)
def nt(t):                                                          # time in v6 → new time
    t = f(t); return t + GAP * sum(1 for b in BRE if b <= t)
def put(x, t):
    i = int(t * SR); n = min(len(x), len(y) - i)
    if n > 0: y[i:i + n] += x[:n]
fire = dec(B + 'b1341.mp3', 1)[:, 0]; foley = dec(B + 'b3322.mp3', 1)[:, 0]
mouse = dec(B + 'b0458.mp3', 1)[:, 0]; mud = dec(B + 'b0495.mp3', 1)[:, 0]; neigh = dec(B + 'b0460.mp3', 1)[:, 0]
blow = dec(B + 'b1603.mp3', 1)[:, 0]; bell = dec(B + 'b3446.mp3', 1)[:, 0]; steps = dec(B + 'b0376.mp3', 1)[:, 0]
feast = dec('/tmp/dream/feast.mp3')
wall = lambda x, f=600: lp(lp(x, f), f + 200)
# course 1
catch = seg(fire, .1, 2.6, .02); catch[-int(.8 * SR):] *= np.linspace(1, .3, int(.8 * SR))
put(st(at_db(lp(catch, 6000), voice_db - 15), .35), nt(153.7))
burn = seg(foley, 3, 3 + (f(171.9) - f(154.5)) + GAP + 1, .4)
burn *= np.r_[np.full(int(len(burn) - 1.5 * SR), .6), np.linspace(.6, 0, int(1.5 * SR))][:len(burn)]
put(st(at_db(lp(burn, 5000), voice_db - 25), .35), nt(154.5))
dancers = seg(steps, 4, 4 + 6, .5); put(st(at_db(wall(dancers, 900), voice_db - 27), -.4), nt(157.4))
band1 = seg(feast, 10, 10 + GAP + 6, .8); put(at_db(wall(band1), voice_db - 24), nt(171.9) - 2.5)
# course 2
put(st(at_db(hp(seg(mouse, 1.0, 1.25, .01), 900), voice_db - 17), -.5), nt(174.0))
put(st(at_db(lp(seg(mud, 1.0, 3.2, .05), 5000), voice_db - 21), .3), nt(178.3))
put(st(at_db(lp(seg(neigh, .25, 1.7, .03), 6000), voice_db - 19), .45), nt(178.45))
flare = seg(fire, .2, 3.2, .02); put(st(at_db(lp(flare, 6500), voice_db - 12), .0), nt(186.25))
# course 3
gutter = seg(foley, 20, 26, .3); gutter *= (.55 + .45 * np.abs(np.sin(np.linspace(0, 19, len(gutter)))))
put(st(at_db(lp(gutter, 4500), voice_db - 24), .3), nt(189.6))
put(st(at_db(seg(blow, .55, 1.4, .01), voice_db - 16), -.2), nt(192.15))
put(st(at_db(hp(lp(seg(bell, .1, 7.2, .02), 3000), 250), voice_db - 22), -.6), nt(200.5) + .1)
band3 = seg(feast, 18, 18 + GAP + 4, .8); band3 *= np.r_[np.linspace(.3, 1, int(GAP * SR)), np.linspace(1, .25, len(band3) - int(GAP * SR))][:, None]
put(at_db(wall(band3, 800), voice_db - 21), nt(200.5) - .3)
pk = np.abs(y).max()
if pk > .97: y = np.tanh(y / .97) * .97
sf.write('/tmp/t4/_o.wav', y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/t4/_o.wav', '-b:a', '128k', OUT], check=True)
json.dump([[n, round(nt(t), 2)] for n, t in marks], open(OUTM, 'w'))
print('voice', round(voice_db, 1), 'added', GAP * len(BRE), 'peak', round(float(pk), 3))
