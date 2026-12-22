# R&J I.4 · the street outside the Capulet house at night (Ian: "background noise, people going by, carriages, outside")
# A night street bed (library rome_night), carriages bringing guests (horses walk up, halt, a snort, drive off; cart
# wheels), and passers-by talking as they go (wordless murmur from the library tavern bed, low-passed, moving across).
# Everything ducks under the speech and sits back from the voices.
# usage: street4.py <in.mp3> <out.mp3>
import sys, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
SRC, OUT = sys.argv[1:3]; SR = 44100; L = '/tmp/fix4/lib/'
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
v = dec(SRC); N = len(v); rng = np.random.default_rng(1595)
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
thr = np.percentile(env, 50); voice_db = 20 * np.log10(np.mean(10 ** (env[env > thr] / 20)))
speech = (env > thr - 4).astype(np.float32)
k = 8; speech = np.convolve(speech, np.ones(k) / k, 'same')            # 0.4 s smoothing
duck = np.repeat(1 - .62 * np.clip(speech * 1.6, 0, 1), w)[:N]; duck = np.concatenate([duck, np.ones(N - len(duck))])
def at_db(x, db): return x * (10 ** (db / 20) / rms(x[np.abs(x).max(1) > 1e-4] if x.ndim == 2 else x))
out = np.zeros((N, 2), np.float32)
# the night street
bed = dec(L + 'rome_night.mp3'); idx = (np.arange(N) + 3 * SR) % len(bed); bed = lp(bed[idx], 5000)
out += at_db(bed, voice_db - 24)
def pan_move(x, a, b):
    p = np.linspace(a, b, len(x)); g = np.stack([np.sqrt((1 - p) / 2), np.sqrt((1 + p) / 2)], 1) * 1.414
    return x.mean(1, keepdims=True) * g if x.ndim == 2 else x[:, None] * g
def put(x, t, db, a=-.6, b=.6, far=4500):
    y = pan_move(lp(x, far), a, b); y = at_db(y, db)
    i = int(t * SR); n = min(len(y), N - i)
    if n > 0: out[i:i + n] += y[:n]
# carriages: one arrives about every 50-70 s (walk up, halt, a snort, then later one drives off), wheels with them
walk, halt, start, cart = dec(L + 'horse_walk_up.mp3'), dec(L + 'horses_halt.mp3'), dec(L + 'horses_start.mp3'), dec(L + 'cart.mp3')
snort, neigh = dec(L + 'horse_snort.mp3'), dec(L + 'horse_neigh.mp3')
t = 14.0; kk = 0
while t < N / SR - 20:
    side = 1 if kk % 2 else -1
    if kk % 3 == 2:
        put(start, t, voice_db - 15, 0, side * .9); put(cart[: int(12 * SR)], t + .5, voice_db - 20, 0, side * .9)
    else:
        put(walk, t, voice_db - 15, -side * .9, side * .1); put(cart, t + 2, voice_db - 21, -side * .9, side * .1)
        put(halt, t + len(walk) / SR - 2.5, voice_db - 15, side * .1, side * .1)
        if rng.random() < .7: put(snort, t + len(walk) / SR + 6, voice_db - 19, side * .2, side * .2)
        elif rng.random() < .5: put(neigh, t + len(walk) / SR + 5, voice_db - 22, side * .2, side * .2)
    t += rng.uniform(48, 68); kk += 1
# passers-by: small groups talking as they go by (no words survive)
tav = dec('/tmp/dream/tavern.mp3')
t = 6.0
while t < N / SR - 8:
    L_ = rng.uniform(4, 7); o = int(rng.uniform(0, len(tav) / SR - L_ - 1) * SR)
    g = tav[o:o + int(L_ * SR)].copy(); g = lp(hp(g, 250), 1300, 4)
    f = int(1.5 * SR); g[:f] *= np.linspace(0, 1, f)[:, None]; g[-f:] *= np.linspace(1, 0, f)[:, None]
    a = rng.choice([-1, 1]) * .9; put(g, t, voice_db - 25, a, -a, 1300)
    t += rng.uniform(14, 26)
y = v + out * duck[:, None]
pk = np.abs(y).max()
if pk > .97: y = np.tanh(y / .97) * .97
sf.write('/tmp/fix4/_s.wav', y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/fix4/_s.wav', '-b:a', '128k', OUT], check=True)
print('voice', round(voice_db, 1), 'street bed', round(20 * np.log10(rms(out)), 1), 'peak', round(20 * np.log10(pk), 1))
