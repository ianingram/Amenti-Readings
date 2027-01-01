#!/usr/bin/env python3
# The lunch break (Ian, 1 Jan 2027: the burger pictures go "at the end of the prior video ... where they are talking
# about In-N-Out"). After "Once more, then lunch." the nave gives way to the cloister garden at midday: birds, the band
# talking at the table (BigSoundBank 2968 cut into shuffled grains, no words), cups and paper wrappers, one far group
# laugh, and the In the Garden instrumental playing softly from 1:05 (the harp interlude on). v5 + this tail = v6.
# usage: lunch.py v5.mp3 garden-instrumental.mp3 out.mp3   (BigSoundBank CC0 files in /tmp/lunch, laugh in /tmp/ot)
import sys, subprocess, numpy as np
from suite_lib import SR, dec, norm, lp, hp, rng
V5, ITG, OUT = sys.argv[1:4]
v5 = dec(V5); n5 = len(v5) / SR
T0, LEN = 306.0, 66.0                     # the garden comes in under the last of the nave's echo
N = int(LEN * SR); g = np.zeros((N, 2))
def put(x, at, gain=1.0):
    a = int(at * SR); x = x[:max(0, N - a)]; g[a:a + len(x)] += x * gain
def fade(x, fi, fo):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x
# birds, far off
b = norm(lp(dec('/tmp/lunch/0222.mp3', 20, LEN + 2), 7000), -31); put(fade(b, 4, 6), 0)
# the table talking: grains 0.6-1.8 s, shuffled, muffled so no words survive
src = dec('/tmp/lunch/2968.mp3'); talk = np.zeros((N, 2)); t = 0.0
while t < LEN:
    d = rng.uniform(0.6, 1.8); a = rng.uniform(0, len(src) / SR - d); x = src[int(a * SR): int((a + d) * SR)].copy()
    x = fade(x, 0.08, 0.12); k = int(t * SR); x = x[:N - k]; talk[k:k + len(x)] += x; t += d * rng.uniform(0.55, 0.8)
talk = norm(lp(hp(talk, 180), 1500), -33); env = np.clip(0.75 + 0.25 * np.sin(np.linspace(0, 5.3, N))[:, None], 0, 1)
put(fade(talk * env, 5, 7), 0)
# cups and spoons, a paper wrapper opened
put(fade(norm(lp(dec('/tmp/lunch/1193.mp3', 4, 40), 4500), -37), 2, 4), 8)
put(fade(norm(lp(dec('/tmp/lunch/1250.mp3', 2, 2.5), 5000), -36), 0.05, 0.6), 6.5)
put(fade(norm(lp(dec('/tmp/lunch/1250.mp3', 11, 2.0), 5000), -38), 0.05, 0.6), 21)
# one far group laugh (after Mercutio's toast)
put(fade(norm(lp(dec('/tmp/ot/laugh0490.mp3', 0, 3.5), 3000), -36), 0.1, 1.2), 24)
# the In the Garden instrumental, softly, from the harp interlude
m = dec(ITG, 65.0, LEN); m = norm(lp(m, 6500), -25)
put(fade(m, 5, 9), 1.5)
g = fade(g, 0, 8)
# match the outtakes' level
ref = np.sqrt(np.mean(v5[int(258 * SR): int(304 * SR)] ** 2)); cur = np.sqrt(np.mean(g[int(10 * SR):int(50 * SR)] ** 2))
g *= ref / cur * 10 ** (-2 / 20)
out = np.zeros((int((T0 + LEN) * SR), 2)); out[:len(v5)] += v5
fi = int(4 * SR); g[:fi] *= np.linspace(0, 1, fi)[:, None]
out[int(T0 * SR): int(T0 * SR) + N] += g
pk = np.abs(out).max(); out = out / pk * 0.97 if pk > 0.97 else out
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-b:a', '192k', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
print('v5', round(n5, 2), '-> length', round(len(out) / SR, 2))
