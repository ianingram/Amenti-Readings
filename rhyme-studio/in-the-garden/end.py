# the end of "In the Garden" (Ian, 30 Dec): the wind rises, shutters strain, chimes ring; Juliet: "Oh, the room grows warm…";
# the balcony door opens; a light breeze. Sounds from BigSoundBank (CC0), all well away from the mic. Writes ends.wav + ends.json
import json, subprocess, numpy as np, soundfile as sf, scipy.signal as S
SR = 44100; BT = 60 / 92; rng = np.random.default_rng(38)
def load(n, a=0, b=None):
    x = np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f'/tmp/end/{n}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    return x[int(a*SR):int(b*SR) if b else None].copy()
def bp(x, lo, hi): return S.sosfilt(S.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x, axis=0)
def far(x, wet=.35, tail=.9, early=(.019, .043, .071)):
    out = np.zeros((len(x) + int(tail * 1.6 * SR), 2)); out[:len(x)] += x * (1 - wet * .6)
    for d in early: k = int(d * SR); out[k:k + len(x)] += x * .18
    n = int(tail * 1.6 * SR); ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (tail / 3))[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
    for c in (0, 1): r = S.fftconvolve(x[:, c], ir[:, c]); m = min(len(out), len(r)); out[:m, c] += r[:m] * wet
    return out
def rms_db(x, y): a = np.abs(x).max(1) > np.abs(x).max() * .05; return x * 10 ** ((y - 20 * np.log10(np.sqrt(np.mean(x[a] ** 2)) + 1e-12)) / 20)
def env(n, pts):                 # [(seconds, dB)] -> gain curve
    t = np.arange(n) / SR; tt, dd = zip(*pts); return (10 ** (np.interp(t, tt, dd) / 20))[:, None]
clips = []
# 1) the wind rises (wind and creaking wood in the trees: the shutters strain), ~20 s, swelling with the gust, then easing under her words
w = load('1051', 22, 44); w = bp(w, 90, 7000); w = rms_db(w, -27)
w *= env(len(w), [(0, -40), (2.5, -10), (5.5, 0), (8.0, -2), (9.0, -9), (13.5, -11), (15.5, -7), (20, -14), (22, -60)])
clips.append(('fx-wind', 'the wind rises, the shutters strain', 146.0, far(w, .25, .8)))
# 2) chimes caught by the gust (two rings, far off on the balcony)
for k, (n, beat, lvl) in enumerate((('2087', 150.5, -31), ('2088', 154.0, -33))):
    c = load(n); c = bp(c, 900, 12000); c = rms_db(c, lvl); clips.append((f'fx-chime-{k + 1}', 'wind chimes', beat, far(c, .4, 1.4)))
# 3) the balcony door opens (an old glass door), a few paces from the mic
d = load('1270'); d = bp(d, 70, 9000); d = rms_db(d, -27); clips.append(('fx-door', 'the balcony door opens', 163.0, far(d, .3, .7, (.009, .021, .036))))
# 4) out on the balcony: a light breeze in the garden trees, fading out — the end of the song
b = load('0659', 30, 44); b = bp(b, 120, 9000); b = rms_db(b, -33); b *= env(len(b), [(0, -30), (1.5, 0), (8, -2), (13.5, -40), (14, -80)])
clips.append(('fx-breeze', 'a light breeze', 164.5, far(b, .2, .6)))
parts = []; pos = 0.; meta = []
for cid, name, beat, y in clips:
    meta.append(dict(id=cid, who='S', beat=beat, at=round(pos, 4), len=round(len(y) / SR, 3), anchor=0.0, words=[[name, 0.0]]))
    parts += [y, np.zeros((int(.4 * SR), 2))]; pos += len(y) / SR + .4
v = np.concatenate(parts); sf.write('ends.wav', v, SR); json.dump(meta, open('ends.json', 'w'), indent=1)
print('effects', round(len(v) / SR, 1), 's, peak', round(float(np.abs(v).max()), 2)); [print(' ', m['id'], 'beat', m['beat'], 'bar', int(m['beat'] // 4) + 1, round(m['len'], 1), 's') for m in meta]
