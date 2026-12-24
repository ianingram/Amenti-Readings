# Silence the borrowed room fill between the re-voiced words of cues 27–31 (it held Juliet's soft lines, chopped and repeated)
import numpy as np, subprocess, json, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfiltfilt
SR = 44100
def dec(f, ch=2, sr=SR): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac',str(ch),'-ar',str(sr),'-'],capture_output=True).stdout,np.float32).reshape(-1,ch)
x = dec('/tmp/cape/v7g.mp3'); mk = dict(map(tuple, json.load(open('/tmp/cape/marks-v7g.json'))))
tk = json.load(open('/tmp/cape/tk-all.json')); order = sorted(mk, key=lambda k: mk[k])
sos = butter(4, [300, 3000], 'band', fs=8000, output='sos')
def d8(y): return sosfiltfilt(sos, y)
x8 = d8(dec('/tmp/cape/v7g.mp3', 1, 8000)[:, 0])
g = np.ones(len(x), np.float32); FLOOR = .05; rep = []
for c in (27, 28, 29, 30, 31):
    t = dec(tk[str(c)], 1, 8000)[:, 0]; t8 = d8(t)
    nxt = order[order.index(c) + 1]; a = int((mk[c] - 4) * 8000); b = int((mk[nxt] + 8) * 8000)
    seg = x8[a:b]; cc = fftconvolve(seg, t8[::-1], 'valid'); k = int(np.argmax(cc))
    nrm = cc[k] / (np.linalg.norm(t8) * np.linalg.norm(seg[k:k + len(t8)]) + 1e-9)
    st = (a + k) / 8000; L = len(t) / 8000; rep.append((c, round(st, 2), round(L, 2), round(float(nrm), 2)))
    # the take's own envelope at SR
    tt = dec(tk[str(c)], 1)[:, 0]; w = int(.03 * SR)
    env = np.sqrt(np.convolve(tt ** 2, np.ones(w) / w, 'same')); on = (env > env.max() * .02).astype(np.float32)
    pre, post = int(.12 * SR), int(.45 * SR)
    on = np.convolve(on, np.ones(pre + post), 'full')[post:post + len(on)] > 0          # widen: a little before, the reverb tail after
    on = on.astype(np.float32); r = int(.06 * SR); on = np.convolve(on, np.ones(r) / r, 'same')
    m = FLOOR + (1 - FLOOR) * np.clip(on, 0, 1)
    i0 = int(st * SR); seg_g = g[i0:i0 + len(m)]; g[i0:i0 + len(m)] = np.minimum(seg_g, m[:len(seg_g)])
print(rep)
y = x * g[:, None]
sf.write('/tmp/gate/v7h.wav', y, SR); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/gate/v7h.wav','-b:a','192k','/tmp/cape/v7h.mp3'], check=True)
print('gated seconds', round(float((g < .5).sum()) / SR, 1))
