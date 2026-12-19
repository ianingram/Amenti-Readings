# R&J I.1 · 19 Dec 2026 (Ian: "after the preamble, we need a few establishing shots and some score before the men start speaking")
# scene-ep01-v10b.mp3 -> scene-ep01-v11b.mp3: GAP seconds opened at AT (the Prologue's last note has died away; Sampson starts at 64.66).
# In the gap: the lovers' theme over the morning market, the market coming up under it as the theme fades and the men walk in.
import sys; sys.path.insert(0, '/tmp/rj1n/work')
from bed import *
AT, GAP = 64.30, 34.0
v = dec('/tmp/rj1n/work/scene-ep01-v10b.mp3', ch=2)
a = int(AT*SR); g = int(GAP*SR)
t = np.arange(g)/SR
# score: the lovers' theme from the top, faded in over 2 s and out over the last 7 s
sc = dec('/tmp/est/snd/score-lovers.mp3', ch=2)[:g]
sc = np.r_[sc, np.zeros((g-len(sc), 2), np.float32)]
sc *= (np.clip(t/2, 0, 1)*np.clip((GAP-t)/7, 0, 1))[:, None] * 10**(-2/20)
# the market under it, far back at first, rising to the scene's own level as the theme goes
TAIL = 4.0; n2 = g + int(TAIL*SR); t2 = np.arange(n2)/SR
tex = texture(n2/SR); bir = birds(n2/SR)
lv = np.interp(t2, [0, 3, GAP-12, GAP-2, GAP, GAP+TAIL], [-60, -41, -40, -31, -30.5, -30.5])
bed = tex*10**(lv/20) + bir*10**((lv-20.5)/20)
bed *= np.clip((GAP+TAIL-t2)/3.0, 0, 1)          # hands over to the scene's own bed (it fades in over 3 s at Sampson)
d = int(0.011*SR); B = np.stack([bed, np.r_[np.zeros(d), bed[:-d]]], 1).astype(np.float32)
gap = sc + B[:g]
out = np.concatenate([v[:a], gap, v[a:]])
out[a+g:a+n2] += B[g:]
print('peak', np.abs(out).max(), 'len', len(out)/SR)
out = np.clip(out, -0.99, 0.99).astype(np.float32)
out.tofile('/tmp/rj1n/work/v11b.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/rj1n/work/v11b.f32','-b:a','128k','/tmp/rj1n/work/scene-ep01-v11b.mp3'], check=True)
