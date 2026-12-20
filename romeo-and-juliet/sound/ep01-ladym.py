# R&J I.1 · 19 Dec 2026 (Ian's board note: "the female voice is not strong enough for the occasion… more like kindly scolding a child")
# v1c.wav -> v1d.wav: Lady Montague's "Thou shalt not stir one foot to seek a foe." (329.84-333.06) re-voiced
# (voice-sampler, Kore, direction: firm and warm, a mother kindly scolding a child). The old line is covered with the
# melee that follows it (333.2-336.6, no voices), then the new take is laid on at the street distance. Length unchanged.
import sys, subprocess, numpy as np
sys.path.insert(0, '/tmp/rj1n/work')
SR = 44100
TAKE = sys.argv[1] if len(sys.argv) > 1 else '/tmp/lm/01.wav'
def dec(p, ch=2, af=None):
    a = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
v = dec('/tmp/rj1n/work/v1c.wav')
A, B, F = 329.75, 333.15, 333.2
a, b, f = int(A*SR), int(B*SR), int(F*SR); n = b - a
fill = v[f:f+n].copy(); x = int(.08*SR)
ramp = np.linspace(0, 1, x)[:, None]
fill[:x] = fill[:x]*ramp + v[a:a+x]*(1-ramp); fill[-x:] = fill[-x:]*(1-ramp) + v[b-x:b]*ramp
ref = v[a:b].copy()
v[a:b] = fill
y = dec(TAKE, 1, 'highpass=f=100,lowpass=f=6200,lowpass=f=6800')[:, 0]
w = int(.02*SR); e = 20*np.log10(np.sqrt((y[:len(y)//w*w]**2).reshape(-1, w).mean(1))+1e-9); on = np.where(e > -45)[0]
y = y[on[0]*w:(on[-1]+1)*w]
L = y.copy(); R = y.copy()
for d, g in ((0.019, .16), (0.043, .10), (0.071, .06)): k = int(d*SR); L[k:] += g*y[:-k]
for d, g in ((0.024, .15), (0.037, .11), (0.083, .05)): k = int(d*SR); R[k:] += g*y[:-k]
s = np.stack([L, R], 1)
def vdb(z):
    mm = z.mean(1); q = int(.05*SR); n_ = len(mm)//q; d_ = 20*np.log10(np.sqrt((mm[:n_*q]**2).reshape(n_, q).mean(1))+1e-9); return np.percentile(d_[d_ > d_.max()-20], 60)
s *= 10**((vdb(ref) + 4.5 - vdb(s))/20)          # well above the old line: she has to carry over the fight (Ian, Sulafat, 19 Dec)
g = int(.015*SR); s[:g] *= np.linspace(0, 1, g)[:, None]; s[-g:] *= np.linspace(1, 0, g)[:, None]
p0 = int(329.84*SR)
t_ = np.arange(len(v))/SR; duck = np.interp(t_, [329.5, 329.84, 329.84+len(s)/SR, 329.84+len(s)/SR+0.6], [1, 10**(-7/20), 10**(-7/20), 1], left=1, right=1)
v *= duck[:, None]                                 # the din drops under her line
v[p0:p0+len(s)] += s
print('take', round(len(s)/SR, 2), 's, ends', round(329.84+len(s)/SR, 2))
v.astype(np.float32).tofile('/tmp/rj1n/work/v1d.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/rj1n/work/v1d.f32','/tmp/rj1n/work/v1d.wav'], check=True)
