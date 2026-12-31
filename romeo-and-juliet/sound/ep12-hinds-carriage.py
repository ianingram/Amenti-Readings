# R&J III.1 · 31 Dec 2026 · v11 over v9 (v10 was 8 dB quieter: Ian, "the music is still very low")
#   first built as v10 over v9 (Ian: "the new street scene with Tybalt's coach… I thought the point was to have
#   Heartless Hinds playing in the background during this"). Under Benvolio and Mercutio's talk of the heat and of
#   quarrelling (24.5–137.4 s), while Tybalt's carriage scene runs in the pictures, his song plays from the carriage:
#   Heartless Hinds, band only (from bar 1: the intro, the Tybalt verse, the hook — no singer), following the pictures:
#   far down the street at first, nearer as the carriage passes (~65–82 s), easing while it goes away (~88–98 s), near
#   again on the black horses and Tybalt himself (~104–137 s), and stopping as "Enter Tybalt" is read (137.4 s).
#   · distance does the work: low-passed far off (900 Hz) opening to 3.4 kHz at its nearest, the street's reflections, a
#     drift from left to right as it passes; always under the two men, ducked under their words;
#   · the carriage's two black horses and its wheels pass with it (library horse-come-go and cart), well back;
#   · nothing else in v9 changes; the length is unchanged.
#   usage: ep12-hinds-carriage.py v9.mp3 band.mp3 horse-come-go.mp3 cart.mp3 out.wav
import sys, subprocess, numpy as np, scipy.signal as sg
V, BAND, HORSE, CART, OUT = sys.argv[1:6]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f): return sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def bp(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def street(x, wet=.4, seed=9):
    n = S(.8); rng = np.random.default_rng(seed)
    ir = (rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
    y = x * (1 - wet) * .7
    for d, a in ((.021, .3), (.047, .22), (.083, .16), (.131, .1)): k = S(d); y[k:] += x[:-k] * a
    return (y + sg.oaconvolve(x, ir)[:len(x)] * wet).astype(np.float32)
x = dec(V); T0, T1 = 24.5, 137.4; L = S(T1 - T0); tt = np.arange(L) / SR + T0
# the carriage's path, from the pictures: (time, distance 0 near .. 1 far)
PATH = [(24.5, 1.0), (43, .85), (57, .55), (66, .12), (80, .15), (90, .6), (98, .65), (104, .25), (118, .1), (137.4, .05)]
dist = np.interp(tt, *zip(*PATH)).astype(np.float32)
lvl = (10 ** (-10 * dist ** 1.3 / 20)).astype(np.float32)                              # 10 dB quieter far off (31 Dec, Ian: 'still very low')
lvl *= np.clip((tt - T0) / 3.0, 0, 1) * np.clip((T1 - tt) / .6, 0, 1)                 # in from silence; stops for Tybalt
pan = np.interp(tt, [24.5, 60, 72, 84, 96, 137.4], [-.5, -.45, 0, .55, .3, .1]).astype(np.float32)
def place(m, cut_far=900, cut_near=3400):
    m = hp(m, 120); a, b = street(lp(m, cut_far)), street(lp(m, cut_near)); y = (a * dist + b * (1 - dist)) * lvl
    return np.stack([y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)], 1) * 1.41
sp = bp(x[S(T0):S(T1)].mean(1), 300, 3000); w = S(.05)
e = np.sqrt(np.convolve(sp ** 2, np.ones(w) / w, 'same')); e = np.convolve(e, np.ones(S(.25)) / S(.25), 'same')
talk = np.clip((20 * np.log10(e + 1e-9) - (-46)) / 10, 0, 1).astype(np.float32)
duck = 10 ** (-4.5 * talk / 20)
vref = float(np.sqrt(np.mean(x[S(38):S(125)] ** 2)))
band = dec(BAND)[:L].mean(1); band = band / float(np.sqrt(np.mean(band[S(10):] ** 2)))
mus = place(band) * duck[:, None] * vref * 10 ** (-5 / 20)
# the horses and the wheels: passing at ~72 s, and close again with the horses' pictures ~104 s
h = dec(HORSE, 1); hc = 10.0; hooves = np.zeros(L, np.float32)
for centre, gain in ((72.0, 1.0), (104.0, .8)):
    for off, g in ((0.0, 1.0), (.37, .8)):
        i0 = S(centre - hc + off - T0); seg = h[max(0, -i0):]; i0 = max(0, i0); n = min(len(seg), L - i0); hooves[i0:i0 + n] += seg[:n] * g * gain
c = dec(CART, 1)
while len(c) < L: c = np.concatenate([c, c[S(.5):]])
wheels = c[:L] * .45 * np.interp(tt, [24.5, 55, 62, 112, 120, 137.4], [0, 0, 1, 1, .4, .3]).astype(np.float32)
hw = hooves + wheels; hw = np.tanh(hw / (np.percentile(np.abs(hw), 99.5) + 1e-9) * .8)
hw = hw / float(np.sqrt(np.mean(hw[S(68 - T0):S(76 - T0)] ** 2)))
hor = place(hw, 1200, 4200) * duck[:, None] * vref * 10 ** (-11 / 20)
add = mus + hor; out = x.copy(); win = out[S(T0):S(T0) + L]; win += add
pk = np.abs(win).max()                                                         # only inside the carriage stretch: v9's own peaks
if pk > .985:                                                                  # (the storm's thunder) are left exactly as they were
    over = np.abs(win) > .985; win[over] = np.sign(win[over]) * (.985 + (np.abs(win[over]) - .985) * .2)
print('nearest layer vs speech %.1f dB' % (20 * np.log10(np.sqrt(np.mean(add[S(68 - T0):S(78 - T0)] ** 2)) / vref)), '| peak', round(float(pk), 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
