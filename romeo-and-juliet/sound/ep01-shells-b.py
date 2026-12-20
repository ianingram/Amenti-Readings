# R&J I.1 · 19 Dec 2026 (Ian's board: the Prince's guard fires rockets from the tower, shells burst over the crowd before he enters)
# scene-ep01-v11b.mp3 -> scene-ep01-v14.mp3: real fireworks (BigSoundBank 0831, CC0, 40-55.5 s) from 384 s,
# kept far off (low-passed), dipped under the fanfare (389.8-394.8), gone before the Prince speaks (400.1).
import subprocess, numpy as np
SR = 44100
def dec(p, ss=0, t=None):
    a = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', p, '-af', 'highpass=f=60,lowpass=f=5000', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
v = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/rj1n/work/scene-ep01-v11b.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
fw = dec("/tmp/cb/fw0831.mp3", 40, 21.5)
AT = 378.0; t = AT + np.arange(len(fw))/SR
g = np.interp(t, [AT, AT+1.0, 389.6, 390.2, 394.6, 395.2, 397.5, 399.5], [0, 1, 1, .5, .5, 1, 1, 0])
pk = np.abs(fw).max(); fw *= (10**(-15/20)/pk) * g[:, None]
a = int(AT*SR); v[a:a+len(fw)] += fw
print('peak', np.abs(v).max())
np.clip(v, -0.99, 0.99).astype(np.float32).tofile('/tmp/rj1n/work/v14.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/rj1n/work/v14.f32','-b:a','128k','/tmp/rj1n/work/scene-ep01-v14.mp3'], check=True)
