# R&J I.1 v25 · Ian 20 Dec: "add two more volleys while the horses are approaching." Two more of the October whistles, the
# originals as they are in v1 (the falling one at 339.9–341.8 s, the rising one at 336.9–338.4 s), laid over the hooves before
# the fanfare, at the same October balance.
import subprocess, numpy as np
SR = 44100
def dec(p, ss=None, t=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
v = dec('/tmp/rock2/scene-ep01-v24.mp3'); g = 1.07
for (a, b), at in (((339.9, 341.8), 373.1), ((336.9, 338.4), 375.2)):
    x = dec('/tmp/rock/ab/v1.mp3', a, b - a); n = len(x); e = np.ones(n); f = int(.12 * SR); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
    i = int(at * SR); v[i:i + n] += x * e[:, None] * g
print('peak', round(float(np.abs(v).max()), 3))
np.clip(v, -0.99, 0.99).astype(np.float32).tofile('/tmp/rock2/v25.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/rock2/v25.f32', '-b:a', '128k', '/tmp/rock2/scene-ep01-v25.mp3'], check=True)
