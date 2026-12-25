# II.1 coda (Ian, 25 Dec: "act ii scene one should end with growing violins... we need to see the youths getting into a
# coach at the end of the lane, and head off"). On top of scene-ep06-v6 (voices untouched): from Mercutio's "Come,
# shall we go?" a string choir (VSCO 2 CE violin and cello sections) rises softly under the last lines and grows
# through D - Bm - G - A - D into a full swell; after the Exeunt their steps go off down the lane, a coach waits at the end:
# a snort, the coach rocks as they climb in, the horses start and the wheels roll away into the night (all well back
# from the mic), and the strings fade with the night. The scene runs ~24 s longer.
import sys, glob, re, subprocess, numpy as np, soundfile as sf, scipy.signal as sg, librosa
SR = 44100
SRC, OUT = sys.argv[1:3]
LIB = '/tmp/fix4/lib/'; VS = '/tmp/vsco/Strings/'
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def at_db(x, db):
    a = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); return x * (10 ** (db / 20) / rms(x[a > 1e-4]))
def fio(x, a, b):
    x = np.asarray(x, np.float32).copy(); n = len(x); ia = min(n, int(a * SR)); ib = min(n, int(b * SR))
    if ia: x[:ia] *= np.linspace(0, 1, ia)[:, None] if x.ndim == 2 else np.linspace(0, 1, ia)
    if ib: x[n - ib:] *= np.linspace(1, 0, ib)[:, None] if x.ndim == 2 else np.linspace(1, 0, ib)
    return x
def far(x, cut=3500, tail=.9, wet=.45, pan=0.0, seed=7):
    x = np.asarray(x, np.float32); x = x.mean(1) if x.ndim > 1 else x
    x = lp(hp(x, 160), cut); n = int(tail * SR); rng = np.random.default_rng(seed)
    ir = (rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / (n / 5.5))[:, None]).astype(np.float32); ir /= np.sqrt((ir ** 2).sum(0))
    out = np.zeros((len(x) + n, 2), np.float32); g = (1 - pan) / 2, (1 + pan) / 2
    for c in (0, 1): out[:len(x), c] += x * (.55 * (1 - wet)) * (1.4 * g[c] if pan else 1)
    for d, a in ((.019, .3), (.033, .25), (.057, .2), (.089, .15)):
        k = int(d * SR); out[k:k + len(x), 0] += x * a; out[k + 37:k + 37 + len(x), 1] += x * a
    for c in (0, 1): rv = sg.oaconvolve(x, ir[:, c])[:len(out)]; out[:len(rv), c] += rv * wet
    return out
def put(buf, x, t):
    i = int(t * SR); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n]
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def bank(pat, rx):
    out = {}
    for f in glob.glob(pat):
        m = re.search(rx, f.split('/')[-1])
        if m: out.setdefault(12 * (int(m.group(2)) + 1) + NOTE[m.group(1)], f)
    return out
VLN = bank(VS + 'Violin Section/susVib/*_v2.wav', r'susVib_([A-G]#?)(\d)_v2')
VC = bank(VS + 'Cello Section/susvib/*_v3_1.wav', r'susvib_([A-G]#?)(\d)_v3')
# VSCO names these an octave low (measured with pyin: 'A3' sounds A4, the cello's 'A2' sounds A3)
VLN = {k + 12: v for k, v in VLN.items()}; VC = {k + 12: v for k, v in VC.items()}
def tone(bnk, midi, dur):
    k = min(bnk, key=lambda q: abs(q - midi)); y, sr0 = sf.read(bnk[k], dtype='float32')
    y = y.mean(1) if y.ndim > 1 else y
    if sr0 != SR: y = librosa.resample(y, orig_sr=sr0, target_sr=SR)
    s = midi - k
    if s: y = librosa.resample(y, orig_sr=SR * 2 ** (s / 12), target_sr=SR)
    y = y[int(.05 * SR):]; n = int(dur * SR)
    if len(y) < n: y = np.concatenate([y, np.zeros(n - len(y), np.float32)])
    return fio(y[:n], .9, 1.8)
base = dec(SRC); L0 = len(base) / SR
T_GO = 226.0   # "Come, shall we go?" (cue 17 last words) — the strings begin under it
T_EX = 236.93  # Exeunt
END = 277.0
buf = np.zeros((int(END * SR), 2), np.float32); buf[:len(base)] = base
# the night carries on past the old end: the scene's own last seconds (after the Exeunt, no voices) laid in turn
night = base[int(238.5 * SR):int(243.8 * SR)]; t = L0 - 1.0
while t < END:
    seg = fio(night, .8, .8); put(buf, seg * .9, t); t += len(night) / SR - .8
buf[int((L0 - 1.0) * SR):int((L0 - .2) * SR)] *= 1.0
# the strings: D - Bm - G - A - D, voiced wider and higher as they grow
CH = [(T_GO, 9.5, [57, 62, 66], [50, 57]), (T_GO + 8.0, 7.5, [59, 62, 66, 71], [47, 59]), (T_GO + 14.0, 7.5, [59, 62, 67, 74], [43, 55]),
      (T_GO + 20.0, 7.5, [61, 64, 69, 76], [45, 57]), (T_GO + 26.0, 16.0, [62, 66, 69, 74, 78], [38 + 12, 50 + 12])]
st = np.zeros((len(buf), 2), np.float32)
for i, (t0, d, vl, vc) in enumerate(CH):
    for j, m in enumerate(vl):
        x = tone(VLN, m, d + 1.5); pan = -.35 + .7 * j / max(1, len(vl) - 1)
        put(st, np.stack([x * (1 - pan) / 2 * 1.4, x * (1 + pan) / 2 * 1.4], 1), t0)
    for m in vc:
        x = tone(VC, m, d + 1.5) * 1.2; put(st, np.stack([x, x], 1) * .6, t0)
# a concert-hall tail on the choir
n = int(2.6 * SR); rng = np.random.default_rng(11)
ir = (rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / (n / 6))[:, None]).astype(np.float32); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([sg.oaconvolve(st[:, c], ir[:, c])[:len(st)] for c in (0, 1)], 1)
st = lp(st * .7 + wet * .55, 7000)
# the growth: a whisper under the last lines, swelling once the friends are gone, then fading with the night
pts = [(T_GO, -60), (T_GO + 1.5, -44), (T_EX, -36), (T_EX + 6, -27), (T_GO + 27, -21), (T_GO + 30, -19), (T_GO + 36, -22), (END - .5, -70)]
tt = np.arange(len(st)) / SR; gdb = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts]); gdb[tt < T_GO] = -120
ref = rms(base[int(100 * SR):int(230 * SR)])          # the scene's own level (voices and night)
st = st / (rms(st[int((T_GO + 27) * SR):int((T_GO + 33) * SR)]) + 1e-9) * ref * 10 ** (gdb[:, None] / 20) / 10 ** (-19 / 20) * 1.5
buf += st
# off down the lane to the coach, all well back from the mic
steps = dec(LIB + 'steps_approach.mp3')[::-1].copy()
put(buf, fio(at_db(far(steps[:int(5 * SR)], 2600, 1.2, .72, pan=.25, seed=21), -40), .3, 2.5), T_EX - .3)
put(buf, at_db(far(dec(LIB + 'horse_snort.mp3'), 2800, 1.2, .7, pan=.35, seed=22), -37), T_EX + 3.0)
cart = dec(LIB + 'cart.mp3')
put(buf, fio(at_db(far(cart[:int(2.5 * SR)], 2400, 1.2, .72, pan=.35, seed=23), -39), .1, .8), T_EX + 9.5)   # the coach rocks as they climb in
start = far(dec(LIB + 'horses_start.mp3'), 2600, 1.3, .7, pan=.3, seed=24)
put(buf, fio(at_db(start, -33), .05, 3.0), T_EX + 20.5)
put(buf, at_db(far(dec(LIB + 'horse_neigh.mp3'), 3000, 1.3, .7, pan=.4, seed=26), -40), T_EX + 21.1)
roll = far(cart[:int(16 * SR)] if len(cart) > 16 * SR else np.tile(cart, (3, 1))[:int(16 * SR)], 2200, 1.4, .75, pan=.45, seed=25)
roll = at_db(roll, -34); k = np.linspace(0, 1, len(roll)); roll *= ((1 - k) ** 2.2)[:, None]       # rolling away
roll = lp(roll, 1600); put(buf, fio(roll, 1.0, 2.0), T_EX + 22.0)
walk = far(dec(LIB + 'horse_walk_up.mp3')[::-1].copy(), 2200, 1.4, .75, pan=.45, seed=27)
walk = at_db(walk, -36); k = np.linspace(0, 1, len(walk)); walk *= ((1 - k) ** 2)[:, None]
put(buf, fio(walk, 1.0, 2.0), T_EX + 22.5)
# 25 Dec, second pass (Ian: "add sound effects of approaching coach ... and trailing voices and coach"):
# the coach is heard coming up to the end of the lane under the last lines (far off, walking, then halting), and after the
# Exeunt the two friends' own voices trail away down the lane (their lines from earlier in the scene, so far back the words
# are lost), then muffled inside the coach as it rolls off
appr = far(dec(LIB + 'horse_walk_up.mp3'), 2400, 1.4, .75, pan=.4, seed=31)
appr = at_db(appr, -41); k = np.linspace(0, 1, len(appr)); appr *= (.35 + .65 * k)[:, None]          # coming nearer
put(buf, fio(appr, 2.5, 1.5), T_GO - 4.0)
put(buf, fio(at_db(far(dec(LIB + 'horses_halt.mp3'), 2600, 1.3, .72, pan=.4, seed=32), -38), .2, 1.5), T_GO + 7.5)
def voices(a, b, cut, db, seed, pan):
    v = base[int(a * SR):int(b * SR)].mean(1); return at_db(far(hp(v, 220), cut, 1.4, .8, pan=pan, seed=seed), db)
v1 = voices(199.5, 207.5, 1300, -42, 41, .2); v1 *= np.linspace(1, .45, len(v1))[:, None]
put(buf, fio(v1, .6, 2.0), T_EX + .2)                                    # talking and laughing off down the lane
v2 = lp(voices(214.0, 222.0, 700, -43, 42, .4), 500); v2 *= (np.linspace(1, 0, len(v2)) ** 1.5)[:, None]
put(buf, fio(v2, 1.0, 2.5), T_EX + 21.0)                                  # inside the coach as it pulls away
# the two ladies waiting in the coach (Ian, 25 Dec: "add ladies voices, in the middle distance... not too close to the
# mic"): voice-sampler run 51767324807 (rj-ii1-ladies.json: Aoede and Leda), nearer than the trailing men but still well back;
# the coach now waits for them before it pulls away (start moved 8.6 s later)
LAD = '/tmp/lad/takes/'; LAD2 = '/tmp/lad2/takes/'
# second pass (Ian: "the female voices sound boomy and ethereal... they should sound like normal humans, talking and laughing
# as the coach stops"): no hall tail now — open air in a lane, a dry voice with the ground and the coach side close by, a
# touch of air loss for the middle distance; and the two laugh together (voice-sampler run 51770380881,
# rj-ii1-ladies-laugh.json: takes 02 and 05, each opening on a real laugh)
def lane_voice(x, pan, db):
    x = np.asarray(x, np.float32); x = x.mean(1) if x.ndim > 1 else x
    x = lp(hp(x, 170), 6200); n = len(x); y = np.zeros(n + int(.5 * SR), np.float32); y[:n] += x
    for d, g in ((.009, .22), (.021, .12), (.037, .06)): k = int(d * SR); y[k:k + n] += x * g
    rg = np.random.default_rng(5); m = int(.35 * SR); ir = rg.standard_normal(m) * np.exp(-8 * np.arange(m) / m); ir /= np.sqrt(np.sum(ir ** 2))
    y[:n + m - 1] += sg.oaconvolve(x, ir) * .05
    out = np.stack([y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)], 1) * 1.414
    return at_db(out, db)
for f_, t_, pan_, db_ in ((LAD + '01.wav', T_EX + .8, -.25, -31), (LAD2 + '05.wav', T_EX + 6.4, .3, -31.5), (LAD2 + '02.wav', T_EX + 7.0, -.25, -31),
                          (LAD + '04.wav', T_EX + 12.0, .3, -31.5), (LAD + '08.wav', T_EX + 16.6, .25, -31.5)):
    put(buf, fio(lane_voice(dec(f_), pan_, db_), .03, .3), t_)
# the end fades with the night
tail = int((END - 6) * SR); buf[tail:] *= np.linspace(1, 0, len(buf) - tail)[:, None] ** 1.5
pk = np.abs(buf).max(); print('peak', round(float(pk), 3), 'old len', round(L0, 1), 'new', END)
if pk > .97:   # round off peaks only (fixed gain)
    over = np.abs(buf) > .9; buf[over] = np.sign(buf[over]) * (.9 + np.tanh((np.abs(buf[over]) - .9) / .1) * .07)
sf.write('/tmp/coda/out.wav', buf, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/coda/out.wav', '-b:a', '192k', OUT], check=True)
