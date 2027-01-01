# San Zeno outtakes (Ian, 1 Jan 2027: "at the end can we show some outtakes where we hear the band talking, and joking and
# discussing the music"). After the suite: a false start (the drum corps, two bars), Romeo stops it, the band talks in the
# nave. Voices from the sampler sheet rj-sz-outtakes.json (Vertex Pro, probe renders), all in the same nave, each from
# their place in the ring; one far group laugh (BigSoundBank 0490, CC0). Appended to v4 → v5.
import sys; sys.path.insert(0, '.')
from suite_lib import *
import drums as DR, soundfile as sf, json, librosa
TAKES = '/tmp/ot/takes'
L = json.load(open('/home/claude/Amenti-Readings/tools/sampler/rj-sz-outtakes.json'))['lines']
PAN = {'Romeo': 0.0, 'Capulet': -0.45, 'Paris': 0.45, 'Tybalt': -0.1, 'Mercutio': 0.5, 'Friar Lawrence': 0.05, 'Juliet': 0.35,
       'Nurse': -0.35, 'Lady Montague': 0.1, 'Benvolio': -0.5}
GAP = [0.0, 0.55, 0.2, 0.25, 0.45, 0.15, 0.9, 0.2, 1.0, 0.5, 0.35, 1.1, 0.3, 0.2, 0.9]   # after the line before: quick comebacks, beats
out = np.zeros((int(70 * SR), 2))
# the false start: sticks count in, two bars of the cadence, cut dead by "No, no, no!"
q = 60 / 116; DL = DR.Line(12); t = 0.4
for i in range(4): DL.hit(t + i * q, DR.norm(DR.CAP['click'][0]) * 0.8, 'cap')
DR.cadence(DL, t + 4 * q, 116, 2, dyn=lambda b: 0.8, roll_end=False)
stop = t + 4 * q + 6.2 * q                         # the band stops raggedly in the second bar
d = DL.out[:int((stop + 0.05) * SR)].copy(); d = d / np.sqrt(np.mean(d[d.any(1)] ** 2)) * 10 ** (-21 / 20)
fo = int(0.09 * SR); d[-fo:] *= np.linspace(1, 0, fo)[:, None]
out[:len(d)] += d
now = stop - 0.25
for i, l in enumerate(L):
    x, sr = sf.read(f'{TAKES}/{i + 1:02d}.wav'); x = x if x.ndim == 1 else x.mean(1)
    x = librosa.resample(x.astype(np.float32), orig_sr=sr, target_sr=SR).astype(float)
    nz = np.where(np.abs(x) > 0.01 * np.abs(x).max())[0]; x = x[max(0, nz[0] - 200): nz[-1] + 2000]
    x = x / np.sqrt(np.mean(x ** 2)) * 10 ** (-21 / 20)
    p = PAN[l[0]]; st = np.stack([x * np.sqrt(0.5 * (1 - p)), x * np.sqrt(0.5 * (1 + p))], 1)
    now += GAP[i]; a = int(now * SR); out[a:a + len(st)] += st; now += len(x) / SR
    if l[3] == 'Animal style.':
        lg = norm(dec('/tmp/ot/laugh0490.mp3'), -34); lg = lp(lg[:int(3.5 * SR)], 3500); lg[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
        b = int((now + 0.15) * SR); out[b:b + len(lg)] += lg
end = int((now + 2.5) * SR)
out = inside(out[:end], wet=0.38, dry=0.85)[:end + int(2.5 * SR)]
out += rng.standard_normal(out.shape) * 0.0015 * 0.3                 # a little room tone
fo = int(2.0 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
sf.write('/tmp/ot/outtakes.wav', out.astype(np.float32), SR); print('outtakes', round(len(out) / SR, 1))
