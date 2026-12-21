# R&J I.2 → v2 · the yard band plays on across the street, a rehearsal for Capulet's feast, and finishes as he and
# Paris go (Ian, 20 Dec: "they will continue into the next scene").
# usage: mix_ep02.py <ep02-v1.mp3> <out.mp3> <layout.json>
import sys, json, subprocess, numpy as np
sys.path.insert(0, '/tmp/band'); sys.path.insert(0, '/tmp/rj1n/work')
SRCF, OUTF, LAY = sys.argv[1:4]
import band as B
from bed import birds
SR = B.SR; BEAT = B.BEAT; BAR = B.BAR
def dec(p, ch=1):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def rmsdb(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)

v1 = dec(SRCF, 2)
SKIP = 10                                     # they are mid-refrain, where I.1 left them
SEQ = ['R', 'V', 'R', 'R2', 'V2', 'R', 'V', 'T']
music = sum(B.SECT[s][0] * 4 for s in SEQ) * BEAT - SKIP * BEAT
EXIT_V1 = 136.9                               # [Exeunt Capulet and Paris.] in v1
LEAD = music + .8 - (EXIT_V1 - 2.0)           # the last chord lands just after they go
SH = LEAD - 2.0                               # v1 has 2 s before Capulet speaks
print('lead', round(LEAD, 2), 'shift', round(SH, 2), 'music', round(music, 2))
v = np.r_[np.zeros((int(SH * SR), 2), np.float32), v1]; N = len(v)
sp = B.sg.sosfilt(B.sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1))
w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
thr = np.percentile(env[int(LEAD * 20):int((music + 2) * 20)], 45); speech = env > thr

st = B.score(SEQ, 0.0, SKIP, music + 4, rng_seed=1601)
dry = B.mixdown(st, {'mel': 1.6, 'pad': 2.4, 'harp': .5, 'bass': 1.3, 'drum': 1.05})
B.put(dry, B.perc('Tumba-HitN_v3_rr2_Sum.wav', -1, .8), music - 4 * BEAT, .6)     # the last bar's downbeat
band = B.place(dry, street=True, seed=13)
tt = np.arange(len(band)) / SR
voice_db = rmsdb(v[int(LEAD * SR):int((LEAD + 120) * SR)].mean(1))
gain_db = voice_db - 15.0 - rmsdb(band[int(5 * SR):int((music - 5) * SR)].mean(1))
duck = np.interp(tt, np.arange(m) * .05, speech.astype(float))
k = int(.6 * SR); c = np.cumsum(np.r_[0, duck]); dk = np.empty_like(duck); s_ = (c[k:] - c[:-k]) / k; dk[:len(s_)] = s_; dk[len(s_):] = s_[-1]
lead_up = np.where(tt < LEAD - 1, 3.0, 0.0)   # alone at the top of the scene they are a little nearer
lu = np.convolve(lead_up, np.ones(int(SR)) / SR, 'same')
g = 10 ** ((gain_db + lu - 4.0 * dk) / 20) * np.clip(tt / 2.5, 0, 1)
band *= g[:, None]
out = v.copy()
n = min(len(band), N); out[:n] += band[:n]
bd = birds(LEAD + 4); bd = bd / (10 ** (rmsdb(bd) / 20)) * 10 ** ((voice_db - 30) / 20)
tb = np.arange(len(bd)) / SR; bd *= np.clip(tb / 2, 0, 1) * np.clip((LEAD + 3 - tb) / 3, 0, 1)
dly = int(.011 * SR); out[:len(bd), 0] += bd; out[dly:len(bd), 1] += bd[:-dly]
print('peak', round(float(np.abs(out).max()), 3), 'len', round(N / SR, 2))
out = np.clip(out, -.99, .99); out.tofile('/tmp/band/ep02.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/band/ep02.f32',
                '-b:a', '128k', OUTF], check=True)
json.dump({'lead': LEAD, 'shift': SH, 'music_end': music, 'voice_db': float(voice_db), 'gain_db': float(gain_db)}, open(LAY, 'w'), indent=1)
