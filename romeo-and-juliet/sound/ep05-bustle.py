# R&J I.5 · the hall before the guests: servants running, dishes, the din of voices (Ian, 22 Dec 2026)
# Six seconds of bustle before the first line, carrying on under the servants' talk and thinning as Capulet welcomes
# the guests. Real recordings only (BigSoundBank, CC0): running steps 1318/0514/1028 on stone; plates 1643–1650; cups and
# spoons 1192–1196; glasses 0471/0472; voices from restaurant talk 3542/3376/0624/0480/2561, cut into shuffled grains and
# low-passed so no words survive. All of it in the stone hall (early reflections and a long tail), ducked under speech.
# usage: bustle5.py <scene.mp3> <ep05.json> <out.mp3> <out marks.json>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
SRC, EPF, OUT, OUTM = sys.argv[1:5]; SR = 44100; B = '/tmp/f5/bsb/'; LEAD = 6.0
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
rng = np.random.default_rng(1597)
v0 = dec(SRC); v = np.concatenate([np.zeros((int(LEAD * SR), 2), np.float32), v0]); N = len(v)
E = json.load(open(EPF)); marks = [[n, round(t + LEAD, 2)] for n, t in E['cues'][0]['marks']]; mk = dict(map(tuple, marks))
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
act = env[int(LEAD / .05):int((LEAD + 120) / .05)]; thr = np.percentile(act, 50)
voice_db = 20 * np.log10(np.mean(10 ** (act[act > thr] / 20)))
speech = np.convolve((env > thr - 4).astype(np.float32), np.ones(8) / 8, 'same')
duck = np.repeat(1 - .55 * np.clip(speech * 1.6, 0, 1), w); duck = np.concatenate([duck, np.ones(N - len(duck))])[:N]
T_WELCOME = mk[11]; T_END = mk[12] + 6          # thin out as Capulet welcomes; gone a few seconds into the dance
lvl = np.ones(N, np.float32); a, b = int(T_WELCOME * SR), int(T_END * SR)
lvl[a:b] = np.linspace(1, .35, b - a); lvl[b:] = 0
lead_env = np.ones(N, np.float32); k = int(1.2 * SR); lead_env[:k] = np.linspace(0, 1, k)
# the hall
irs = []
for sd in (3, 9):
    r = np.random.default_rng(sd); rt = 1.6; n = int(rt * SR); tt = np.arange(n) / SR
    ir = lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 3800); irs.append(ir / np.sqrt(np.sum(ir ** 2)))
def hall(x, pan=0.0, wet=.35):
    x = x.mean(1) if x.ndim == 2 else x
    y = np.zeros((len(x) + len(irs[0]), 2), np.float32)
    y[:len(x), 0] += x * np.sqrt((1 - pan) / 2) * 1.2; y[:len(x), 1] += x * np.sqrt((1 + pan) / 2) * 1.2
    for d, g, p in [(.023, .35, -.5), (.041, .3, .6), (.067, .22, -.2)]:
        i = int(d * SR); y[i:i + len(x), 0] += x * g * (1 - p) / 2; y[i:i + len(x), 1] += x * g * (1 + p) / 2
    for ch in range(2):
        c = sg.fftconvolve(x, irs[ch])[:len(y)] * wet; y[:len(c), ch] += c
    return y
fx = np.zeros((N + 3 * SR, 2), np.float32)
def put(y, t, db):
    y = y * (10 ** (db / 20) / rms(y[np.abs(y).max(1) > 1e-4])); i = int(t * SR); n = min(len(y), len(fx) - i)
    if n > 0 and i >= 0: fx[i:i + n] += y[:n]
# the din of voices: shuffled grains, no words
talk = [dec(B + f, 1)[:, 0] for f in ('3542.mp3', '3376.mp3', '0624.mp3', '0480.mp3', '2561.mp3')]
din = np.zeros(N + SR, np.float32); t = 0.0
while t < T_END + 2:
    src = talk[rng.integers(len(talk))]; L = rng.uniform(.6, 1.8); o = rng.integers(0, len(src) - int(L * SR) - 1)
    g = src[o:o + int(L * SR)].copy(); f = int(.08 * SR); g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f)
    i = int(t * SR); din[i:i + len(g)] += g[:len(din) - i]; t += L * rng.uniform(.45, .75)
din = lp(hp(din, 200), 1700, 4)
dst = hall(din, 0.0, .3)[:N]; dst *= 10 ** ((voice_db - 17) - 20 * np.log10(rms(dst[: int(T_WELCOME * SR)]))) / 20
# a swell at the very start: the hall is busy before anyone speaks
sw = np.ones(N, np.float32); sw[int(LEAD * SR):int((LEAD + 4) * SR)] = np.linspace(1.35, 1, int(4 * SR)); sw[:int(LEAD * SR)] = 1.35
fx[:N] += dst * sw[:, None]
# running steps: a servant crossing the hall every few seconds
steps = [dec(B + f, 1)[:, 0] for f in ('1318.mp3', '0514.mp3', '1028.mp3')]
t = .4
while t < T_WELCOME + 4:
    s = steps[rng.integers(len(steps))]; L = rng.uniform(1.2, 2.6); o = rng.integers(0, len(s) - int(L * SR) - 1)
    g = s[o:o + int(L * SR)].copy(); f = int(.15 * SR); g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f)
    p = rng.choice([-1, 1]) * rng.uniform(.3, .8)
    y = hall(lp(g, 6000), p, .4)
    put(y, t, voice_db - (13 if t < LEAD else 18))
    t += rng.uniform(1.5, 3.0) if t < LEAD else rng.uniform(3.5, 7.0)
# dishes: plates set down and stacked, spoons and cups, glass
plates = [dec(B + '%d.mp3' % n, 1)[:, 0] for n in range(1643, 1651)]
cutl = [dec(B + '%d.mp3' % n, 1)[:, 0] for n in range(1192, 1197)] + [dec(B + f, 1)[:, 0] for f in ('0471.mp3', '0472.mp3')]
t = .9
while t < T_WELCOME + 6:
    if rng.random() < .55:
        g = plates[rng.integers(len(plates))]
    else:
        s = cutl[rng.integers(len(cutl))]; L = rng.uniform(.8, 2.0); o = rng.integers(0, len(s) - int(L * SR) - 1)
        g = s[o:o + int(L * SR)].copy(); f = int(.05 * SR); g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f)
    put(hall(g, rng.uniform(-.8, .8), .35), t, voice_db - (14 if t < LEAD else 19))
    t += rng.uniform(.8, 2.0) if t < LEAD else rng.uniform(2.0, 4.5)
# on the words: "He shift a trencher! He scrape a trencher!" and "look to the plate" get their own clatter
for cue, frac in ((3, .45), (5, .25)):
    a = mk[cue]; b = min(t2 for n2, t2 in marks if t2 > a)
    put(hall(plates[3], .4, .35), a + (b - a) * frac, voice_db - 15)
fx = fx[:N] * (lvl * lead_env * duck)[:, None]
y = v + fx
pk = np.abs(y).max()
if pk > .97: y = np.tanh(y / .97) * .97
sf.write('/tmp/f5/_o.wav', y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/f5/_o.wav', '-b:a', '128k', OUT], check=True)
json.dump(marks, open(OUTM, 'w'))
print('voice', round(voice_db, 1), 'peak', round(20 * np.log10(pk), 1), 'welcome', T_WELCOME, 'end', round(T_END, 1))
