# R&J I.1 · 19 Dec 2026: Lady Montague's "O where is Romeo…" (v1d 492.75-499.45) re-voiced in Sulafat, take 1 (Ian's pick),
# so she is one voice in the scene. Old line covered with the room tone just before it; the new take (7.4 s) uses
# 0.7 s of the pause after it. Length unchanged. v1d.wav -> v1e.wav
import subprocess, numpy as np
SR = 44100
def dec(p, ch=2, af=None):
    a = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
v = dec('/tmp/rj1n/work/v1d.wav')
A, B = 492.70, 499.50; a, b = int(A*SR), int(B*SR)
ref = v[a:b].copy()
room = v[int(490.65*SR):int(492.6*SR)]; fill = np.zeros_like(ref); p = 0; f = int(.25*SR)
while p < len(fill):
    seg = room.copy(); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    k = min(len(seg), len(fill)-p); fill[p:p+k] += seg[:k]; p += len(seg)-f
x = int(.06*SR); r = np.linspace(0, 1, x)[:, None]
fill[:x] = fill[:x]*r + ref[:x]*(1-r); fill[-x:] = fill[-x:]*(1-r) + ref[-x:]*r
v[a:b] = fill
y = dec('/tmp/lm2/01.wav', 1, 'highpass=f=100,lowpass=f=6200,lowpass=f=6800')[:, 0]
w = int(.02*SR); e = 20*np.log10(np.sqrt((y[:len(y)//w*w]**2).reshape(-1, w).mean(1))+1e-9); on = np.where(e > -45)[0]
y = y[on[0]*w:(on[-1]+1)*w]
L = y.copy(); R = y.copy()
for d, g in ((0.019, .16), (0.043, .10), (0.071, .06)): k = int(d*SR); L[k:] += g*y[:-k]
for d, g in ((0.024, .15), (0.037, .11), (0.083, .05)): k = int(d*SR); R[k:] += g*y[:-k]
s = np.stack([L, R], 1)
def vdb(z):
    mm = z.mean(1); q = int(.05*SR); n_ = len(mm)//q; d_ = 20*np.log10(np.sqrt((mm[:n_*q]**2).reshape(n_, q).mean(1))+1e-9); return np.percentile(d_[d_ > d_.max()-20], 60)
s *= 10**((vdb(ref) - vdb(s))/20)
g = int(.015*SR); s[:g] *= np.linspace(0, 1, g)[:, None]; s[-g:] *= np.linspace(1, 0, g)[:, None]
p0 = int(492.75*SR); v[p0:p0+len(s)] += s
print('take', round(len(s)/SR, 2), 's, ends', round(492.75+len(s)/SR, 2), '(next line at 501.05)')
v.astype(np.float32).tofile('/tmp/rj1n/work/v1e.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/rj1n/work/v1e.f32','/tmp/rj1n/work/v1e.wav'], check=True)
