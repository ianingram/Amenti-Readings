# R&J Act II · the Capulet orchard at night, rebuilt (Ian, 22 Dec 2026: "the bell is too repetitive; the insect and bird
# sounds should ebb and flow, not remain the same volume the entire time").
# No loop and no tonal bed: real night recordings (BigSoundBank, CC0) — a distant field of insects (0425, 0426) that
# swells and sinks on its own slow breath; crickets near by (1470, 3090, 3187) that sing for 8-16 s and fall silent for
# 6-14 s, never two the same; a nightingale far off (3086, 3088) every 18-40 s; a tawny owl (0429, 0936) two or three
# times a scene. All of it ducks under the voices.
# usage: night.py <in.mp3> <out.mp3> <start s> [seed]
import sys, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
SRC, OUT, T0 = sys.argv[1], sys.argv[2], float(sys.argv[3]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1597
SR = 44100; B = '/tmp/ii1/'
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
rng = np.random.default_rng(seed)
v = dec(SRC); N = len(v)
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
thr = np.percentile(env, 55); voice_db = 20 * np.log10(np.mean(10 ** (env[env > thr] / 20)))
speech = np.convolve((env > thr - 5).astype(np.float32), np.ones(10) / 10, 'same')
duck = np.repeat(1 - .5 * np.clip(speech * 1.5, 0, 1), w); duck = np.concatenate([duck, np.ones(N - len(duck))])[:N]
def slow_walk(n, lo, hi, step_s=(6, 18)):
    """a level that drifts between lo and hi, changing every 6-18 s with smooth turns"""
    pts = [(0, rng.uniform(lo, hi))]; t = 0
    while t < n / SR:
        t += rng.uniform(*step_s); pts.append((t, rng.uniform(lo, hi)))
    tt = np.arange(n) / SR; e = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])
    k = int(3 * SR); c = np.cumsum(np.concatenate([[0], e])); e = (c[k:] - c[:-k]) / k
    return np.concatenate([e, np.full(n - len(e), e[-1])]).astype(np.float32)
out = np.zeros((N, 2), np.float32)
# the far field of insects, breathing
far = [dec(B + f) for f in ('b0425.mp3', 'b0426.mp3')]
field = np.zeros((N, 2), np.float32); pos = 0; k = 0
while pos < N:
    s = far[k % 2]; o = int(rng.uniform(0, max(1, len(s) / SR - 40)) * SR); seg = s[o:o + int(rng.uniform(30, 60) * SR)].copy()
    f = int(4 * SR); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    n = min(len(seg), N - pos); field[pos:pos + n] += seg[:n]; pos += len(seg) - f; k += 1
field = hp(field, 300); field *= 10 ** ((voice_db - 21) / 20) / rms(field)
out += field * slow_walk(N, .25, 1.0)[:, None]
# crickets near by: sing, stop, start again somewhere else
near = [dec(B + f) for f in ('b1470.mp3', 'b3090.mp3', 'b3187.mp3')]
t = rng.uniform(0, 4)
while t < N / SR:
    s = near[rng.integers(len(near))]; L = rng.uniform(8, 16); o = int(rng.uniform(0, max(1, len(s) / SR - L - 1)) * SR)
    seg = hp(s[o:o + int(L * SR)].copy(), 1500); f = int(1.5 * SR); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    p = rng.uniform(-.8, .8); g = np.array([np.sqrt((1 - p) / 2), np.sqrt((1 + p) / 2)]) * 1.414
    seg = seg.mean(1, keepdims=True) * g; seg *= 10 ** ((voice_db - rng.uniform(19, 25)) / 20) / rms(seg)
    i = int(t * SR); n = min(len(seg), N - i); out[i:i + n] += seg[:n]
    t += L + rng.uniform(6, 14)
# the nightingale, far off; the owl now and then
def far_bird(s, t, db, pan):
    s = lp(s, 6000); s = s.mean(1); y = np.zeros(len(s) + int(1.2 * SR), np.float32); y[:len(s)] += s * .7
    for d, gg in ((.031, .3), (.067, .2), (.12, .12)): i = int(d * SR); y[i:i + len(s)] += s * gg
    st = np.stack([y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)], 1) * 1.414
    st *= 10 ** (db / 20) / rms(st[np.abs(st).max(1) > 1e-4]); i = int(t * SR); n = min(len(st), N - i)
    if n > 0: out[i:i + n] += st[:n]
ng = [dec(B + f) for f in ('b3086.mp3', 'b3088.mp3')]
t = rng.uniform(5, 15)
while t < N / SR - 6:
    far_bird(ng[rng.integers(2)], t, voice_db - rng.uniform(16, 21), rng.uniform(-.7, .7)); t += rng.uniform(18, 40)
owl = [dec(B + f) for f in ('b0429.mp3', 'b0936.mp3')]
for k in range(max(1, int(N / SR / 120))):
    s = owl[k % 2][: int(5 * SR)]; far_bird(s, rng.uniform(20, N / SR - 10), voice_db - 18, rng.uniform(-.8, .8))
# in from T0, out at the end
lvl = np.ones(N, np.float32); a = int(max(0, T0 - 1) * SR); b = int((T0 + 3) * SR); lvl[:a] = 0; lvl[a:b] = np.linspace(0, 1, b - a)
e = int(3 * SR); lvl[-e:] *= np.linspace(1, 0, e)
y = v + out * (lvl * duck)[:, None]
pk = np.abs(y).max()
if pk > .95: y = np.tanh(y / .95) * .95
sf.write('/tmp/ii1/_n.wav', y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/ii1/_n.wav', '-b:a', '128k', OUT], check=True)
print('voice', round(voice_db, 1), 'night', round(20 * np.log10(rms(out)), 1), 'peak', round(20 * np.log10(pk), 1))
