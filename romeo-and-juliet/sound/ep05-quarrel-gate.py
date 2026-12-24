# R&J I.5 · the quarrel (cues 21–31): keep only the re-voiced takes themselves; everything between them in the base
# (the borrowed room fill, which held chopped scraps of speech — "art, art, art" after "Cheerily, my hearts") goes to
# near-silence. The party layers (din, drums, smashes) carry the room there.
import numpy as np, subprocess, json, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfiltfilt
SR = 44100
def dec(f, ch=2, sr=SR): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac',str(ch),'-ar',str(sr),'-'],capture_output=True).stdout,np.float32).reshape(-1,ch)
src = '/tmp/cape/v7i.mp3'
x = dec(src); mk = dict(map(tuple, json.load(open('/tmp/cape/marks-v7g.json'))))
tk = json.load(open('/tmp/cape/tk-all.json')); order = sorted(mk, key=lambda k: mk[k])
sos = butter(4, [300, 3000], 'band', fs=8000, output='sos'); d8 = lambda y: sosfiltfilt(sos, y)
x8 = d8(dec(src, 1, 8000)[:, 0])
FLOOR = .03; A0, A1 = mk[21] - .3, mk[32] - .05
g = np.ones(len(x), np.float32); g[int(A0 * SR):int(A1 * SR)] = FLOOR; rep = []
for c in range(21, 32):
    if str(c) not in tk: continue
    t = dec(tk[str(c)], 1, 8000)[:, 0]; t8 = d8(t); nxt = order[order.index(c) + 1]
    a = int((mk[c] - 4) * 8000); b = int((mk[nxt] + 8) * 8000); seg = x8[a:b]
    cc = fftconvolve(seg, t8[::-1], 'valid'); k = int(np.argmax(cc))
    nrm = cc[k] / (np.linalg.norm(t8) * np.linalg.norm(seg[k:k + len(t8)]) + 1e-9); st = (a + k) / 8000; rep.append((c, round(st, 2), round(len(t) / 8000, 2), round(float(nrm), 2)))
    tt = dec(tk[str(c)], 1)[:, 0].copy()
    if c == 30: tt[:int(1.9 * SR)] = np.maximum(np.abs(tt[:int(1.9 * SR)]), .05)   # the new "Go to! Go to!" (1.51 s) replaced the old start
    w = int(.03 * SR); env = np.sqrt(np.convolve(tt ** 2, np.ones(w) / w, 'same')); on = (env > env.max() * .02).astype(np.float32)
    pre, post = int(.1 * SR), int(.4 * SR)
    on = (np.convolve(on, np.ones(pre + post), 'full')[post:post + len(on)] > 0).astype(np.float32)
    r = int(.05 * SR); on = np.convolve(on, np.ones(r) / r, 'same'); m = FLOOR + (1 - FLOOR) * np.clip(on, 0, 1)
    i0 = int(st * SR); g[i0:i0 + len(m)] = np.maximum(g[i0:i0 + len(m)], m[:len(g[i0:i0 + len(m)])])
r = int(.08 * SR); g = np.convolve(g, np.ones(r) / r, 'same').astype(np.float32)
print(rep)
sf.write('/tmp/gate/v7j.wav', x * g[:, None], SR); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/gate/v7j.wav','-b:a','192k','/tmp/cape/v7j.mp3'], check=True)
print('silenced s', round(float((g < .5)[int(A0 * SR):int(A1 * SR)].sum()) / SR, 1), 'of', round(A1 - A0, 1))
