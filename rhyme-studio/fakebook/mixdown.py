# mixdown of a fake book as the page plays it: song.json + placement (cuts, pos, vol, off) + band + voices, the voices' live room
import json, sys, numpy as np, soundfile as sf, subprocess
SONG, PLACE, BAND, VOX, OUT = sys.argv[1:6]
S = json.load(open(SONG)); D = json.load(open(PLACE)); BT = 60 / S['bpm']; SR = 44100
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
band = load(BAND); vox = load(VOX)
dry = np.zeros((len(band) + 20 * SR, 2)); wetin = np.zeros_like(dry); fx = np.zeros_like(dry)
pieces = []
for c in S['clips']:
    if c.get('silent'): continue
    cu = D.get('cuts', {}).get(c['id'], {}); js = sorted(int(j) for j, v in cu.items() if v and 0 < int(j) < len(c['words'])); st = [0] + js
    for n, j in enumerate(st):
        e = st[n + 1] if n + 1 < len(st) else len(c['words'])
        s0 = cu[str(j)] if n else 0; s1 = cu[str(e)] if n + 1 < len(st) else c['len']; ref = c['words'][j][1] if n else 0
        pid = c['id'] + ('~%d' % j if n else '')
        pieces.append(dict(id=pid, who=c['who'], beat=c['beat'] + ref, at=c['at'] + s0, len=s1 - s0, anchor=c['anchor'] + ref * BT - s0, g=c.get('g', 0)))
for p in pieces:
    if D.get('off', {}).get(p['id']): continue
    b = D.get('pos', {}).get(p['id'], p['beat']); t = b * BT - p['anchor']; g = 10 ** ((p['g'] + D.get('vol', {}).get(p['id'], 0)) / 20)
    y = vox[int(p['at'] * SR):int((p['at'] + p['len']) * SR)].copy() * g
    f = int(.004 * SR); y[:f] *= np.linspace(0, 1, f)[:, None]; f = int(.02 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR)
    if i < 0: y = y[-i:]; i = 0
    tgt = fx if p['who'] == 'S' else dry
    tgt[i:i + len(y)] += y
    if p['who'] != 'S': wetin[i:i + len(y)] += y
# the page's room: taps + a 0.3 s tail
n = int(1.2 * SR); ir = np.zeros((n, 2)); rng = np.random.default_rng(5)
for ch in (0, 1):
    for t, g in ((.011, .25), (.023, .19), (.041, .125), (.067, .09)): ir[int((t + ch * .0013) * SR), ch] += g
    ir[:, ch] += rng.uniform(-1, 1, n) * np.exp(-np.arange(n) / SR / .3) * .044
from scipy.signal import fftconvolve
wet = np.stack([fftconvolve(wetin[:, k], ir[:, k])[:len(dry)] for k in (0, 1)], 1)
mix = dry + wet + fx; mix[:len(band)] += band
end = np.where(np.abs(mix).max(1) > 1e-4)[0][-1] + int(.5 * SR); mix = mix[:end]
pk = np.abs(mix).max(); mix *= min(1, .97 / pk)
sf.write(OUT + '.wav', mix, SR); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',OUT + '.wav','-b:a','192k',OUT],check=True)
print('pieces', len(pieces), 'length', round(len(mix) / SR, 1), 's, peak was', round(pk, 2))
