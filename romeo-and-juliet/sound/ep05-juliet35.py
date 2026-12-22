# R&J I.5 · Juliet's "Good pilgrim" (cue 35): her archived take said Romeo's "My lips, two blushing pilgrims, ready stand"
# where "For saints have hands that pilgrims' hands do touch, And palm to palm is holy palmers' kiss" belongs. The whole
# speech is replaced by a fresh take (Kore, voice sampler, take 2), placed in the hall (RT 1.4, wet .2, low-pass 4.5 kHz,
# her old loudness) over the hall's own sound from a quiet stretch nearby. Later marks move by the difference.
# usage: fix35.py <v6.mp3> <marks.json> <take.wav> <out.mp3> <out marks.json>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
SRC, MK, TAKE, OUT, OUTM = sys.argv[1:6]; SR = 44100
A, Bn = 369.95, 381.75
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
v = dec(SRC); y = dec(TAKE, 1)[:, 0]
w = int(.01 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > -42)[0]
y = y[max(0, on[0] - 2) * w:(on[-1] + 4) * w]
y = sg.sosfilt(sg.butter(2, 100, 'high', fs=SR, output='sos'), y); y = sg.sosfilt(sg.butter(2, 4500, 'low', fs=SR, output='sos'), y)
old = v[int(A * SR):int(Bn * SR)].mean(1)
def speech_rms(x):
    k = int(.05 * SR); f = np.sqrt((x[:len(x) // k * k] ** 2).reshape(-1, k).mean(1)); return float(np.sqrt(np.mean(f[f > np.percentile(f, 50)] ** 2)))
r = np.random.default_rng(35); n = int(1.4 * SR); tt = np.arange(n) / SR
ir = r.standard_normal(n) * np.exp(-6.91 * tt / 1.4); ir = sg.sosfilt(sg.butter(2, 3500, 'low', fs=SR, output='sos'), ir); ir /= np.sqrt(np.sum(ir ** 2))
wet = sg.fftconvolve(y, ir)[:len(y) + int(.8 * SR)]
dry = np.concatenate([y, np.zeros(len(wet) - len(y))])
take = dry + wet * .2
take *= speech_rms(old) / speech_rms(take[:len(y)])
lead = int(.18 * SR); L = lead + len(take)
# the hall's own sound under her: a quiet stretch nearby (no speech)
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); k = int(.05 * SR); m = len(sp) // k
env = 20 * np.log10(np.sqrt((sp[:m * k] ** 2).reshape(m, k).mean(1)) + 1e-9); quiet = env < np.percentile(env, 55) - 4
need = int(np.ceil(L / k)) + 2; c = int(A * SR / k); room = None
for d in sorted(range(-len(quiet), len(quiet)), key=abs):
    a = c + d
    if a > 0 and a + need < len(quiet) and quiet[a:a + need].all(): room = v[a * k:a * k + L].copy(); break
if room is None:   # no stretch long enough: stitch two
    room = np.concatenate([v[int(300 * SR):int(300 * SR) + L // 2], v[int(300 * SR):int(300 * SR) + L - L // 2]])
seg = room.copy(); seg[lead:lead + len(take)] += np.stack([take, take], 1).astype(np.float32)
X = int(.04 * SR); ramp = np.sqrt(np.linspace(0, 1, X))[:, None]
a_ = v[:int(A * SR)].copy(); b_ = v[int(Bn * SR):].copy()
a_[-X:] = a_[-X:] * ramp[::-1] + seg[:X] * ramp
b_[:X] = b_[:X] * ramp + seg[-X:] * ramp[::-1]
out = np.concatenate([a_, seg[X:-X], b_]).astype(np.float32)
delta = (len(out) - len(v)) / SR
sf.write('/tmp/j35/_o.wav', out, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/j35/_o.wav', '-b:a', '160k', OUT], check=True)
marks = json.load(open(MK)); nm = [[n, round(t + (delta if t >= Bn - .5 else 0), 2)] for n, t in marks]
json.dump(nm, open(OUTM, 'w')); print('delta', round(delta, 2))
