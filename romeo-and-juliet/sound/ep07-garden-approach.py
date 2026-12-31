# R&J II.2 · 31 Dec 2026 · v5 over v4 (Ian: "after 'He jests at scars that never felt a wound' Juliet's song begins at once…
#   there should be some time between his line and the song. We should hear him stumbling in the garden, tripping over a
#   pail, a tile falling… images of him sneaking closer to the house as music floats in the distance, and then the song").
#   Eighteen seconds are opened at 7.25 s, between Romeo's line and the song:
#   · the night garden: insects (BigSoundBank CC0 0425/0426), which stop dead at the clatter and creep back;
#   · Romeo creeping on: slow steps in the grass (1253), a twig (1299); he kicks a metal pail (0543) and half stumbles (2455);
#     a dog barks far off (2954); silence; on again (1253, twigs 1301); he brushes a wall and a roof tile slides and smashes
#     (stone 1022, clay 1645) — all a few paces off in the garden walls, never at the mic;
#   · music floats out of the house: the song's own harp (In the Garden band, the harp solo, bars 34–37), far and muffled,
#     growing over the last eight seconds and handing over to the song's opening harp.
#   · the song then fades in: -12 dB at its first note, full over six seconds as Juliet begins.
#   Marks after 7.25 s move 18 s later.  usage: ep07-garden-approach.py v4.mp3 bsb_dir band.mp3 out.wav
import sys, subprocess, numpy as np, scipy.signal as sg
V, B, BAND, OUT = sys.argv[1:5]; SR = 44100; S = lambda t: int(round(t * SR)); CUT, G = 7.25, 18.0
def dec(p, ch=1):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
zf = lambda sos, y: sg.sosfiltfilt(sos, y, axis=0).astype(np.float32)
lp = lambda y, f: zf(sg.butter(2, f, 'low', fs=SR, output='sos'), y); hp = lambda y, f: zf(sg.butter(2, f, 'high', fs=SR, output='sos'), y)
x = dec(V, 2); vref = float(np.sqrt(np.mean(x[S(3.0):S(7.0)] ** 2)))         # Romeo's line, for levels
gap = np.zeros((S(G), 2), np.float32)
def garden(y, cut=6000, wet=.3, pan=0.0, seed=3):
    """a few paces off in a walled garden: low-passed, wall slaps 23–97 ms, a short open tail; mono in, stereo out"""
    y = lp(hp(y, 90), cut); n = S(.7); r = np.random.default_rng(seed)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (n / 5)); ir /= np.sqrt((ir ** 2).sum())
    o = y * (1 - wet) * .8
    for d, a in ((.023, .28), (.041, .22), (.067, .16), (.097, .1)): k = S(d); o[k:] += y[:-k] * a
    o = o + sg.oaconvolve(y, ir)[:len(y)] * wet
    return np.stack([o * np.sqrt((1 - pan) / 2), o * np.sqrt((1 + pan) / 2)], 1).astype(np.float32) * 1.41
def put(y, t, db, **k):
    y = garden(y, **k); y = y / (np.abs(y).max() + 1e-9) * vref * 10.0 * 10 ** (db / 20)  # db relative to his line's peaks (31 Dec: +8 dB after the first pass was too faint)
    i = S(t); n = min(len(y), len(gap) - i)
    if n > 0: gap[i:i + n] += y[:n]
def seg(f, a, b, fo=.05):
    y = dec(f'{B}/b{f}.mp3')[S(a):S(b)].copy(); k = S(fo); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); return y
# the insects, stopping dead at the pail and creeping back
ins = np.concatenate([dec(f'{B}/b0425.mp3'), dec(f'{B}/b0426.mp3')])[:S(G)]
env = np.interp(np.arange(S(G)) / SR, [0, .4, 4.5, 4.55, 7.6, 10.5, G], [1, 1, 1, 0, 0, .9, 1]).astype(np.float32)
ins = hp(ins, 1500) * env
gi = garden(ins, 9000, .35, seed=1); gap += gi / (np.sqrt(np.mean(gi ** 2)) + 1e-9) * vref * 10 ** (-19 / 20)
put(seg('1253', 2.8, 6.6), 0.4, -20, pan=-.2, seed=4)          # slow steps in the grass
put(seg('1299', .2, .9), 3.3, -17, pan=-.1, seed=5)            # a twig
put(seg('0543', .25, 2.6, .02), 4.5, -6, pan=.15, seed=6)      # the pail kicked over
put(seg('2455', .1, .9, .02), 4.62, -15, pan=.1, seed=7)       # a half stumble
put(seg('2954', 0, 3.3), 6.1, -24, cut=2500, wet=.55, pan=.6, seed=8)   # a dog far off
put(seg('1253', 10.6, 13.2), 8.7, -21, pan=.1, seed=9)         # on again, slower
put(seg('1301', .2, 1.0), 9.7, -19, pan=.2, seed=10)
put(seg('1022', .1, 1.5, .02), 11.3, -10, pan=.35, seed=11)    # a roof tile slides…
put(seg('1645', .05, 1.6, .02), 11.6, -8, pan=.4, seed=12)     # …and smashes on the path
# the harp floats out of the house, then hands over to the song's own opening
bar = 4 * 60 / 92; harp = dec(BAND, 2)[S(33 * bar):S(37 * bar)].mean(1)
h = garden(lp(harp, 1400), 1400, .55, seed=13)
t = np.arange(len(h)) / SR; hl = np.interp(t, [0, 7.5, len(h) / SR - 1.6, len(h) / SR], [0, 1, 1, 0]).astype(np.float32)
song_lvl = float(np.sqrt(np.mean(x[S(CUT):S(CUT + 6)] ** 2)))
h = h / (np.sqrt(np.mean(h ** 2)) + 1e-9) * song_lvl * 10 ** (-13 / 20) * hl[:, None]   # meets the song's faded-in start
i0 = S(G) - len(h); gap[max(0, i0):] += h[max(0, -i0):]
gap[:S(.05)] *= np.linspace(0, 1, S(.05))[:, None]
out = np.concatenate([x[:S(CUT)], gap, x[S(CUT):]])
# the song fades in (Ian, 31 Dec: "her song should fade in instead of starting at a high volume"): from -12 dB at its first
# note to full over 6 s, full as Juliet's first words come
F0, FL = S(CUT + G), S(6.0); fade = 10 ** (-12 * (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, FL))) / 20)
out[F0:F0 + FL] *= fade[:, None].astype(np.float32)
pk = float(np.abs(gap).max())
if pk > .95: out[S(CUT):S(CUT + G)] *= .95 / pk
print('gap %.1f s at %.2f | gap peak %.3f, line rms %.4f' % (G, CUT, pk, vref))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
