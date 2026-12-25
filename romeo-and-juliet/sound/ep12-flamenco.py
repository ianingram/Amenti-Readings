# III.1 flamenco guitar (Ian, 25 Dec: "what about some flamenco guitar?" ... "ok minor key").
# Real nylon-string notes: FreePats Spanish classical guitar (CC0, freepats.zenvoid.org, SFZ set 2019-06-18).
# Everything is built from single recorded notes: a picked falseta, rasgueado strums (six strings staggered a few ms apart,
# down and up, four-finger rolls) and a tremolo lament, all in A minor around the Andalusian descent Am - G - F - E.
# Usage: ep12-flamenco.py <samples dir> <out.wav>   (the sampler preview; the scene build imports the functions)
import sys, glob, os, re, numpy as np, soundfile as sf, scipy.signal as sg, librosa
SR = 44100
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
_BANK = {}; _CACHE = {}
def load(d):
    for f in glob.glob(os.path.join(d, '*.wav')):
        m = re.match(r'([A-G]#?)(\d)\.wav', os.path.basename(f))
        if m: _BANK[12 * (int(m.group(2)) + 1) + NOTE[m.group(1)]] = f
def note(midi, vel=1.0, dur=None, bright=0.0):
    key = (midi, dur)
    if key not in _CACHE:
        k = min(_BANK, key=lambda q: abs(q - midi)); y, sr0 = sf.read(_BANK[k], dtype='float32')
        y = y.mean(1) if y.ndim > 1 else y
        if sr0 != SR: y = librosa.resample(y, orig_sr=sr0, target_sr=SR)
        if midi != k: y = librosa.resample(y, orig_sr=SR * 2 ** ((midi - k) / 12), target_sr=SR)
        i0 = int(np.argmax(np.abs(y) > np.abs(y).max() * .05)); y = y[max(0, i0 - 30):]
        y = y / (np.abs(y).max() + 1e-9)
        if dur: n = int(dur * SR); y = y[:n].copy(); r = min(len(y), int(.06 * SR)); y[-r:] *= np.linspace(1, 0, r)
        _CACHE[key] = y.astype(np.float32)
    y = _CACHE[key] * vel
    if bright: y = y + bright * sg.lfilter([1, -1], [1], y) * .5
    return y
CH = {'Am': [45, 52, 57, 60, 64], 'G': [43, 47, 50, 55, 59, 67], 'F': [41, 48, 53, 57, 60, 65], 'E': [40, 47, 52, 56, 59, 64],
      'Dm': [50, 57, 62, 65], 'E7': [40, 47, 50, 56, 59, 64]}
rng = np.random.default_rng(3)
def put(buf, x, t):
    i = int(t * SR); n = min(len(x), len(buf) - i)
    if n > 0 and i >= 0: buf[i:i + n] += x[:n]
def strum(buf, t, chord, down=True, vel=1.0, spread=.011, dur=None, mute=None):
    ns = CH[chord] if down else CH[chord][::-1]
    for j, m in enumerate(ns):
        v = vel * (.75 + .25 * rng.random()) * (1.0 if j < len(ns) - 1 or down else .8)
        x = note(m, v, dur=mute or dur, bright=.6)
        put(buf, x * .32, t + j * spread * (.8 + .4 * rng.random()))
    # the nails across the strings
    n = int(.018 * SR); c = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (n / 4))
    c = sg.lfilter(*sg.butter(2, 2500, 'high', fs=SR), c).astype(np.float32); put(buf, c * .05 * vel, t)
def rasg(buf, t, chord, vel=1.0, mute=None):         # four-finger roll (e, a, m, i) then the accent
    for k in range(4): strum(buf, t + k * .028, chord, True, vel * (.55 + .1 * k), spread=.006, mute=.25)
    strum(buf, t + .13, chord, True, vel * 1.15, spread=.008, mute=mute)
def pick(buf, t, m, vel=.8, dur=None): put(buf, note(m, vel, dur=dur) * .45, t)
def tremolo(buf, t, bass, mel, beats, bpm=72, vel=.6):
    q = 60 / bpm
    for b in range(beats):
        tb = t + b * q; pick(buf, tb, bass, vel * .9)
        for k in range(1, 4): pick(buf, tb + k * q / 4, mel[b % len(mel)], vel * (.55 + .08 * rng.random()), dur=q / 3)
def room(x, wet=.18, tail=1.4):
    n = int(tail * SR); ir = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (n / 6)); ir /= np.sqrt(np.sum(ir ** 2))
    w = sg.oaconvolve(x, ir)[:len(x)]; return (x + w * wet).astype(np.float32)
if __name__ == '__main__':
    load(sys.argv[1]); out = sys.argv[2]
    buf = np.zeros(int(36 * SR), np.float32)
    # 1 · the heat: a slow falseta, free and spare
    t = .3
    for chord, mel in (('Am', [69, 72, 71, 69]), ('G', [67, 71, 69, 67]), ('F', [65, 69, 67, 65]), ('E', [64, 68, 65, 64])):
        pick(buf, t, CH[chord][0], .9)
        for k, m in enumerate(mel): pick(buf, t + .35 + k * .42 + rng.random() * .05, m, .75 - .05 * k)
        t += 2.4
    strum(buf, t, 'E', True, .7, spread=.03); t += 1.6
    # 2 · the street player egging Mercutio on: compás in twelve, accents on 3 6 8 10 12, rolls on the accents
    bpm = 180; q = 60 / bpm; seq = ['Am'] * 3 + ['G'] * 3 + ['F'] * 2 + ['E'] * 4
    for bar in range(2):
        for b in range(12):
            ch = seq[b]; tb = t + (bar * 12 + b) * q
            if b + 1 in (3, 6, 8, 10, 12): rasg(buf, tb - .13, ch, 1.0)
            else: strum(buf, tb, ch, b % 2 == 0, .55, mute=.2)
    t += 24 * q + .2
    strum(buf, t, 'E', True, 1.1, mute=.12)              # stopped dead
    t += 1.4
    # 3 · the lament: tremolo, slow
    tremolo(buf, t, 45, [76, 76, 74, 72], 4); t += 4 * 60 / 72
    tremolo(buf, t, 41, [72, 71, 69, 69], 4); t += 4 * 60 / 72
    tremolo(buf, t, 40, [68, 68, 71, 68], 4); t += 4 * 60 / 72
    strum(buf, t, 'E', True, .6, spread=.05)
    buf = room(buf[:int((t + 4) * SR)]); buf = buf / np.abs(buf).max() * .8
    sf.write(out, np.stack([buf, buf], 1), SR); print(round(len(buf) / SR, 1), 's')
