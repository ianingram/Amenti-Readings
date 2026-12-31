# R&J I.5 · 30 Dec 2026 · v28 over v27 (Ian: "the sound of the uncle is still too weak for the scene… during the opening his
#   voice [is] raised and forceful… here it is weak"; "the slap is hardly audible"; go free — no new takes).
#   · Capulet's "He shall be endured!" (cue 28) and "Go to, go to! You are a saucy boy… Cheerily, my hearts!" (cue 30, to
#     543.0 s) lifted ~5 dB where he speaks: the voice band (200 Hz up) only, gated by his own speech energy, with a little
#     presence (2–4 kHz) to bring him a step closer; below 200 Hz (the cello and kick through the wall) left as it was, so the
#     band sits lower under him. Tybalt's lines between (cue 29) untouched.
#   · The slap on "Be quiet, or—" made a real crack on the voices' own plane: BigSoundBank CC0 0597 (the loudest hit),
#     as loud as his voice, only the hall's early reflections; Tybalt's fall (2454) and the rolling cup (0247) raised to be
#     heard, a step further off. (v27 had the slap ~12 dB under the voices and low-passed.)
#   usage: ep05-quarrel-lift.py v27.mp3 b0597.mp3 b2454.mp3 b0247.mp3 out.wav
import sys, subprocess, numpy as np, scipy.signal as sg
V, SLAP, FALL, CUP, OUT = sys.argv[1:6]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def zf(sos, x): return sg.sosfiltfilt(sos, x, axis=0).astype(np.float32)
x = dec(V); out = x.copy()
lo = zf(sg.butter(4, 200, 'low', fs=SR, output='sos'), x); hi = x - lo
pres = zf(sg.butter(2, [2000, 4000], 'band', fs=SR, output='sos'), x)
# Capulet's spans
SPANS = [(494.25, 513.70), (516.37, 543.00)]
sp = zf(sg.butter(2, [300, 3000], 'band', fs=SR, output='sos'), x.mean(1))
w = S(.04); e = np.sqrt(np.convolve(sp ** 2, np.ones(w) / w, 'same')) + 1e-9; edb = 20 * np.log10(e)
g = np.zeros(len(x), np.float32)
for a, b in SPANS:
    i, j = S(a), S(b); fl = np.percentile(edb[i:j], 20); act = np.clip((edb[i:j] - fl - 4) / 8, 0, 1)
    gdb = 1.0 + 4.2 * act                                                      # +1 dB in his gaps, +5.2 dB on his words
    ramp = np.minimum(1, np.minimum(np.arange(j - i), np.arange(j - i)[::-1]) / S(.15))
    g[i:j] = np.maximum(g[i:j], gdb * ramp)
sm = S(.06); g = np.convolve(g, np.ones(sm) / sm, 'same').astype(np.float32)   # smooth: no pumping
lin = 10 ** (g / 20)[:, None]
out = lo + hi * lin + pres * (10 ** (g * .3 / 20)[:, None] - 1)                # +~1.5 dB presence at full lift
# the slap, the fall, the cup
def mono(p): return dec(p, 1)
def hall(y, wet=.12):                                                          # the hall's early reflections, a short tail
    o = np.zeros((len(y) + S(.5), 2), np.float32); o[:len(y)] += y[:, None]
    for d, a, c in ((.011, .32, 0), (.019, .3, 1), (.031, .22, 0), (.047, .18, 1), (.071, .12, 0)): k = S(d); o[k:k + len(y), c] += y * a
    rng = np.random.default_rng(5); n = S(.45); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5)); ir /= np.sqrt((ir ** 2).sum())
    t = sg.oaconvolve(y, ir)[:len(o)] * wet; o[:len(t)] += t[:, None]; return o
s = mono(SLAP); hits = [1.17, 2.06, 2.96, 3.94, 4.82]                           # its onsets; take the strongest crack
best = max(hits, key=lambda t: np.abs(s[S(t - .02):S(t + .05)]).max()); s = s[S(best - .01):S(best + .35)].copy()
s[-S(.15):] *= np.linspace(1, 0, S(.15)); s = s / np.abs(s).max()
vpk = float(np.percentile(np.abs(x[S(530):S(536)]), 99.9)) * 10 ** (5 / 20)   # his voice's peaks just before, as lifted
T0 = 535.70                                                                    # just after "or—" (word end ~535.6)
def put(y, t, g_):
    i = S(t); n = min(len(y), len(out) - i); out[i:i + n] += y[:n] * g_
put(hall(s), T0, vpk * 2.1)                                                    # a crack reads quieter than speech at the same peak
f = mono(FALL); f = f / np.abs(f).max(); put(hall(zf(sg.butter(2, 7000, 'low', fs=SR, output='sos'), f), .2), T0 + .85, vpk * .55)
c = mono(CUP)[:S(1.4)]; c = c / np.abs(c).max(); c[-S(.3):] *= np.linspace(1, 0, S(.3))
put(hall(zf(sg.butter(2, 6500, 'low', fs=SR, output='sos'), c), .25), T0 + 1.05, vpk * .35)
pk = np.abs(out).max()
if pk > .985:
    over = np.abs(out) > .985; out[over] = np.sign(out[over]) * (.985 + (np.abs(out[over]) - .985) * .2)
print('peak in/out', round(float(np.abs(x).max()), 3), round(float(pk), 3), '| slap take at', best, 's, voice peak', round(vpk, 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
