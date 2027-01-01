# R&J score suite v3 — "in the Basilica of San Zeno" (Ian, 1 Jan 2027: the rearranged suite "sounds nice... a pipe organ
# in a large cathedral may sound nice"; room: option 1, San Zeno). Same weave as v2, but:
#  - a new pipe organ, built here from pipes (additive flue ranks: 16' bourdon, 8' principal, 4' octave, 2', mixture; pedal
#    16' + 32'), a wind chiff on each note, slight detune between ranks — D minor, grand chords and a low pedal
#  - one room: everything inside sits in a long stone nave (about 6 s), the organ deepest in it
#  - the market and the band at dawn are OUTSIDE: heard through the great west doors, which creak open as Verona wakes
#    and close again, then open once more for the band at the end (BigSoundBank 0539, CC0)
import numpy as np, subprocess, scipy.signal as sg, sys
SR = 44100; D = '/tmp/sz'
rng = np.random.default_rng(7)
def dec(f, a=0, d=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
def norm(x, db=-19): return x / max(np.sqrt(np.mean(x ** 2)), 1e-9) * 10 ** (db / 20)
lp = lambda x, f: sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
hp = lambda x, f: sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)

# ---- the nave: 6 s stone reverb, darker as it decays, with early reflections off far walls
def nave_ir(sec=6.2):
    n = int(sec * SR); t = np.arange(n) / SR
    h = rng.standard_normal((n, 2)) * np.exp(-t / (sec / 6.9))[:, None]
    # frequency-dependent decay: blend a bright early part into a dark late part
    dark = lp(h, 1400); bright = lp(h, 6000)
    w = np.clip(t / 1.2, 0, 1)[:, None]
    h = bright * (1 - w) + dark * w
    h[:int(0.045 * SR)] = 0                                   # pre-delay: the far walls
    for ms, g in ((47, .5), (71, .42), (103, .36), (139, .3), (181, .25)):
        i = int(ms / 1000 * SR); h[i, 0] += g * rng.choice([-1, 1]); h[i + 37, 1] += g * rng.choice([-1, 1])
    h = hp(h, 60)
    return h / np.sqrt((h ** 2).sum(0))
IR = nave_ir()
def inside(x, wet=0.8, dry=0.45):
    w = np.stack([sg.fftconvolve(x[:, c], IR[:, c])[:len(x) + len(IR) // 2] for c in (0, 1)], 1)
    y = np.zeros_like(w); y[:len(x)] = x * dry; return y + w * wet

# ---- the pipe organ
def midi(m): return 440 * 2 ** ((m - 69) / 12)
RANKS = {   # name: (octave factor, harmonic amplitudes fn, level)
    'bourdon16': (0.5, lambda n: (n % 2 == 1) / n ** 1.6, 0.55),
    'principal8': (1, lambda n: 1 / n ** 1.25, 1.0),
    'octave4': (2, lambda n: 1 / n ** 1.35, 0.55),
    'fifteenth2': (4, lambda n: 1 / n ** 1.5, 0.3),
    'mixture': (6, lambda n: 1 / n ** 1.6, 0.18),
}
PEDAL = {'subbass16': (1, lambda n: (n % 2 == 1) / n ** 1.8, 1.0), 'contra32': (0.5, lambda n: 1 / n ** 2.2, 0.7)}
def pipe(f, dur, ranks, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for name, (oct_, amp, lev) in ranks.items():
        f0 = f * oct_ * 2 ** (rng.normal(0, 1.5) / 1200)
        for h in range(1, 14):
            fh = f0 * h
            if fh > 9000: break
            a = amp(h)
            if a == 0: continue
            out += lev * a * np.sin(2 * np.pi * fh * t + rng.uniform(0, 6.28))
    att = int(0.09 * SR); rel = int(0.45 * SR)
    env = np.ones(n); env[:att] = np.sin(np.linspace(0, np.pi / 2, att)) ** 2; env[-rel:] *= np.linspace(1, 0, rel) ** 1.5
    out *= env
    ch = int(0.04 * SR)                                        # the chiff: a puff of wind as the pipe speaks
    chiff = sg.sosfilt(sg.butter(2, [min(f * 3, 8000), min(f * 7, 12000)], 'band', fs=SR, output='sos'), rng.standard_normal(ch)) * np.exp(-np.arange(ch) / (0.012 * SR))
    out[:ch] += chiff * 0.25
    return out * vel
def organ_part(events, total):
    """events: (start_s, dur_s, [midi notes manual], [midi pedal], level, registration)"""
    L = int(total * SR); m = np.zeros((L, 2))
    for st, du, notes, ped, lev, reg in events:
        ranks = {k: RANKS[k] for k in reg}
        for j, nn in enumerate(notes):
            s = pipe(midi(nn), du + 0.4, ranks) * lev / max(1, len(notes)) ** 0.5
            pan = 0.5 + 0.25 * np.sin(nn)                     # pipes spread across the case
            i = int(st * SR); e = min(L, i + len(s))
            m[i:e, 0] += s[:e - i] * (1 - pan); m[i:e, 1] += s[:e - i] * pan
        for nn in ped:
            s = pipe(midi(nn), du + 0.4, PEDAL) * lev * 0.8
            i = int(st * SR); e = min(L, i + len(s)); m[i:e] += s[:e - i, None] * 0.5
    m += rng.standard_normal((L, 2)) * 0.0006                 # wind
    return m
