# R&J II.4 · 30 Dec 2026 · v4: Tybalt's song goes by (Ian: "the tybalt prince o cats … in the back ground … like the opening
#   of the guests arriving at the party … like the sound of someone driving by playing music … a carriage go by with black
#   horses"). Over v3, while Mercutio tells Benvolio what Tybalt is (56–91 s): a carriage with a band aboard passes in the
#   next street, playing Heartless Hinds, band only (bars 1–16: the intro and the Tybalt verse, no singer).
#   · it comes in faint and muffled round a corner on "Why, what is Tybalt?", is nearest between "the first and second
#     cause" and "Ah, the immortal passado", and goes off down the street by Benvolio's "The what?";
#   · distance does the work: low-passed far off (900 Hz) opening to 3.4 kHz at its nearest, the street's reflections,
#     drifting left to right; always well under Mercutio, ducked under his words and rising a little in his breaths;
#   · the black horses: the library's horse coming up and going away (Treasure Island horse-come-go) doubled for a pair,
#     and the cart's wheels (Dracula cart), on the same path.
#   The voices and everything else in v3 are untouched; the length is unchanged.
#   usage: ep09-hinds-pass.py v3.mp3 band.mp3 horse-come-go.mp3 cart.mp3 out.wav
import sys, subprocess, numpy as np, scipy.signal as sg
V3, BAND, HORSE, CART, OUT = sys.argv[1:6]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f): return sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def bp(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def street(x, wet=.4, seed=9):
    """mono in, mono out: the next street's walls (early slaps) and a short open tail"""
    n = S(.8); rng = np.random.default_rng(seed)
    ir = (rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
    y = x * (1 - wet) * .7
    for d, a in ((.021, .3), (.047, .22), (.083, .16), (.131, .1)): k = S(d); y[k:] += x[:-k] * a
    return (y + sg.oaconvolve(x, ir)[:len(x)] * wet).astype(np.float32)
x = dec(V3); N = len(x)
T0, T1, NEAR = 56.0, 91.0, 82.6; L = S(T1 - T0); tt = np.arange(L) / SR + T0
# the path: distance 0 (nearest) .. 1 (far); level, brightness and side follow it
dist = np.clip(np.where(tt < NEAR, (NEAR - tt) / (NEAR - T0), (tt - NEAR) / (T1 - NEAR)), 0, 1).astype(np.float32)
lvl = (10 ** (-17 * dist ** 1.3 / 20)).astype(np.float32)                                    # 17 dB quieter far off
lvl *= np.clip((tt - T0) / 2.5, 0, 1) * np.clip((T1 - tt) / 2.0, 0, 1)                    # in from silence, out to silence
pan = np.clip((tt - NEAR) / 12, -.75, .75).astype(np.float32)                              # from the left, away to the right
def place(m, cut_far=900, cut_near=3400):
    """a mono layer along the path: two filtered copies crossfaded by distance, street walls, panned"""
    m = hp(m, 120); a, b = street(lp(m, cut_far)), street(lp(m, cut_near)); w = dist
    y = a * w + b * (1 - w); y *= lvl
    return np.stack([y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)], 1) * 1.41
# Mercutio's words, for ducking: speech band energy of the scene itself, smoothed
sp = bp(x[S(T0):S(T1)].mean(1), 300, 3000); w = S(.05)
e = np.sqrt(np.convolve(sp ** 2, np.ones(w) / w, 'same')); e = np.convolve(e, np.ones(S(.25)) / S(.25), 'same')
talk = np.clip((20 * np.log10(e + 1e-9) - (-46)) / 10, 0, 1).astype(np.float32)          # 0 silence .. 1 speech
duck = 10 ** (-6 * talk / 20)                                                               # 6 dB under his words
vref = float(np.sqrt(np.mean(x[S(60):S(88)] ** 2)))                                         # the speech's own level
# the band: Heartless Hinds, band only, from bar 1 (the guitar intro, drums in at bar 3, the Tybalt verse)
BAR = 60 / 104 * 4; band = dec(BAND)[S(1 * BAR):S(1 * BAR) + L].mean(1)
band = band / float(np.sqrt(np.mean(band[S(10):] ** 2)))
mus = place(band) * duck[:, None] * vref * 10 ** (-11 / 20)                                 # nearest: 11 dB under the speech
# the black horses and the wheels: the library's pass-by centred on the nearest point, a second horse just behind
h = dec(HORSE, 1); hc = 10.0                                                                # its nearest hooves ~10 s in
hooves = np.zeros(L, np.float32)
for off, g in ((0.0, 1.0), (.37, .8)):
    i0 = S(NEAR - hc + off - T0); seg = h[max(0, -i0):]; i0 = max(0, i0); n = min(len(seg), L - i0); hooves[i0:i0 + n] += seg[:n] * g
c = dec(CART, 1)
while len(c) < L: c = np.concatenate([c, c[S(.5):]])
wheels = c[:L] * .45
hw = hooves + wheels; hw = np.tanh(hw / (np.percentile(np.abs(hw), 99.5) + 1e-9) * .8)       # tame the odd close knock
hw = hw / float(np.sqrt(np.mean(hw[S(NEAR - 4 - T0):S(NEAR + 4 - T0)] ** 2)))
hor = place(hw, 1200, 4200) * duck[:, None] * vref * 10 ** (-15 / 20)                      # nearest: 15 dB under the speech
add = mus + hor
out = x.copy(); out[S(T0):S(T0) + L] += add
pk = np.abs(out).max()
if pk > .985:                                                                               # round off any new peak only
    over = np.abs(out) > .985; out[over] = np.sign(out[over]) * (.985 + (np.abs(out[over]) - .985) * .2)
print('added layer rms vs speech (dB):', round(20 * np.log10(np.sqrt(np.mean(add[S(NEAR - 3 - T0):S(NEAR + 3 - T0)] ** 2)) / vref), 1),
      ' peak before/after', round(float(pk), 3), round(float(np.abs(out).max()), 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
