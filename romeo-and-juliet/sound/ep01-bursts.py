# R&J I.1 v26 · Ian 20 Dec: "an air burst should follow two of the shots" — and no crackle. Two shell bursts taken from the
# fireworks recording (BigSoundBank 0831, CC0) at its cleanest booms (108.0 s, 57.4 s), held under 1.2 kHz so only the thump
# of the burst is left, no crackle, each just after a rising whistle: the October one (≈367.9 s) and the second new volley
# (≈376.1 s, before the fanfare).
import subprocess, numpy as np, scipy.signal as sg
SR = 44100
def dec(p, ss=None, t=None, af=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t else []) + ['-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
v = dec('/tmp/rock2/scene-ep01-v25.mp3')
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-12)
voice = rms(v[int(362.3 * SR):int(365.8 * SR)])
for src, at in ((108.0, 368.0), (57.4, 376.15)):
    b = dec('/tmp/cb/fw0831.mp3', src - 0.08, 1.8, 'lowpass=f=1200,lowpass=f=1200,highpass=f=35')
    n = len(b); e = np.ones(n); f = int(.01 * SR); e[:f] = np.linspace(0, 1, f); tt = np.arange(n) / SR; e *= np.clip((1.8 - tt) / 0.6, 0, 1)
    pk = np.argmax(np.abs(b).max(1)); body = b[max(0, pk - int(.05 * SR)):pk + int(.35 * SR)]
    g = voice * 10 ** (1.5 / 20) / rms(body)                           # an air burst overhead: a little above the voices
    i = int(at * SR) - pk; v[i:i + n] += b * e[:, None] * g
    print('burst from %.1f at %.2f (peak at %.2f), gain %.2f' % (src, at, (i + pk) / SR, g))
print('peak', round(float(np.abs(v).max()), 3))
mx = np.abs(v).max()
if mx > .97: k = .9; m = np.abs(v) > k; v[m] = np.sign(v[m]) * (k + (0.99 - k) * np.tanh((np.abs(v[m]) - k) / (0.99 - k)))
np.clip(v, -0.99, 0.99).astype(np.float32).tofile('/tmp/rock2/v26.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/rock2/v26.f32', '-b:a', '128k', '/tmp/rock2/scene-ep01-v26.mp3'], check=True)
