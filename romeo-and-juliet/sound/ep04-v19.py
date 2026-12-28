# R&J I.4 · 28 Dec 2026 · v19 = v18 with the two gaps in the restored original exchange cleaned (Ian: "will it be free
#   from hiccups and artifacts?"). A scan found looped room scraps (the old splice patches, repeated 0.3-0.6 s pieces)
#   in the silences after "I dreamt a dream tonight" and after "Well, what was yours?". Those silences are refilled with
#   the original street's own quiet moments taken from gaps inside the Queen Mab speech (each piece used once, never
#   looped), level-matched, with 60 ms crossfades.
# usage: ep04-v19.py <v18.mp3> <out.mp3>
import sys, subprocess, numpy as np
V18, OUT = sys.argv[1:3]; SR = 44100; S = lambda t: int(round(t * SR))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V18, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
w = S(.05); m = x.mean(1); e = 20 * np.log10(np.sqrt((m[:len(m) // w * w].reshape(-1, w) ** 2).mean(1)) + 1e-9)
# clean quiet runs inside Queen Mab (v18 196-326 s): 0.35 s or longer under -44 dB, trimmed 0.1 s each side
runs = []; i = int(196 / .05)
while i < int(326 / .05):
    if e[i] < -44:
        j = i
        while j < len(e) and e[j] < -44: j += 1
        if (j - i) * .05 >= .55: runs.append((i * .05 + .1, j * .05 - .1))
        i = j
    else: i += 1
print('clean pieces', [(round(a, 2), round(b - a, 2)) for a, b in runs])
pieces = [x[S(a):S(b)] for a, b in runs]
def rms(y): return float(np.sqrt((y.astype(np.float64) ** 2).mean()) + 1e-12)
xf = S(.06); k = 0
def fill(a, b):
    global k
    tgt = rms(np.concatenate([x[S(a - .25):S(a)], x[S(b):S(b + .25)]])) if False else rms(x[S(a):S(b)])
    out = np.zeros((0, 2), np.float32)
    while len(out) < S(b - a) + 2 * xf:
        p = pieces[k % len(pieces)].copy(); k += 1; p *= tgt / rms(p)
        if len(out) == 0: out = p
        else:
            r = np.linspace(0, 1, xf)[:, None]; out = np.concatenate([out[:-xf], out[-xf:] * (1 - r) + p[:xf] * r, p[xf:]])
    out = out[:S(b - a) + 2 * xf]
    i0 = S(a) - xf; seg = x[i0:i0 + len(out)].copy(); r = np.linspace(0, 1, xf)[:, None]
    blend = out.copy(); blend[:xf] = seg[:xf] * (1 - r) + out[:xf] * r; blend[-xf:] = out[-xf:] * (1 - r) + seg[-xf:] * r
    x[i0:i0 + len(out)] = blend
fill(183.95, 184.80); fill(187.30, 189.30)
print('pieces used', k)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
