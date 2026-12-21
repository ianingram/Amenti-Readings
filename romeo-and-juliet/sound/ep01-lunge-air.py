# R&J I.1 v21 · Ian (board note on ep01-lunge-air-1, moved to "I strike quickly, being moved"): "sound of sword unsheathed
# and slicing through the air." The montage's draw sat a second before the picture; it is taken out there and a real draw
# (Freesound CC0, paulfabb) goes in as the picture comes up, then the blade through the air twice (BigSoundBank 0128, CC0).
import numpy as np, subprocess, scipy.signal as sg
SR = 44100
def dec(f, ch=1):
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32)
    return x.reshape(-1, ch).astype(np.float64) if ch > 1 else x.astype(np.float64)
v = dec('/tmp/band/scene-ep01-v20.mp3', 2)
dr = dec('/tmp/duel/drawb.mp3'); air = dec('/tmp/duel/src/0128.mp3')
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x)
# the old draw (1.2 s before the picture): its scrape dulled above 3 kHz for half a second
i0, i1 = int(114.85 * SR), int(115.45 * SR)
seg = v[i0:i1].copy(); hiS = np.stack([sg.sosfiltfilt(sg.butter(4, 3000, 'high', fs=SR, output='sos'), seg[:, c]) for c in range(2)], 1)
w = np.ones(i1 - i0); f = int(.06 * SR); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
v[i0:i1] -= hiS * (1 - 10 ** (-12 / 20)) * w[:, None]
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-12)
voice = rms(v[int(116.2 * SR):int(118.3 * SR)].mean(1))
di = int(np.argmax(np.abs(dr))); body = dr[max(0, di - int(.1 * SR)):di + int(.3 * SR)]
lvl = voice * 10 ** (-9 / 20) / rms(body)
def put(x, t, g, pan=0.0):
    i = int(t * SR); n = min(len(x), len(v) - i)
    v[i:i + n, 0] += x[:n] * g * (1 - pan); v[i:i + n, 1] += x[:n] * g * (1 + pan)
put(dr, 116.25, lvl, -0.15)                                        # unsheathed as the picture comes up
ai = int(np.argmax(np.abs(air))); A1 = lp(air, 9000); ab = A1[max(0, ai - int(.1 * SR)):ai + int(.1 * SR)]
la = voice * 10 ** (-10 / 20) / rms(ab)
for t, g, pan in ((117.75, 0.9, 0.2), (120.95, 1.0, -0.2)):         # and through the air
    put(A1, t - ai / SR, la * g, pan)
pk = np.abs(v).max(); print('peak', round(pk, 3))
np.clip(v, -.99, .99).astype(np.float32).tofile('/tmp/lunge/v21.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/lunge/v21.f32','-b:a','128k','/tmp/lunge/scene-ep01-v21.mp3'],check=True)
