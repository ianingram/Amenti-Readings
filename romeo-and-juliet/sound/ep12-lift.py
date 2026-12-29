# R&J III.1 · 29 Dec 2026 · v6 step 1 (Ian: "their voices still seem very low during the fight scene").
#   Run on v2, before the steel. The voices are rebuilt exactly as ep12-build.py laid them (same takes, same processing;
#   checked: they sit in v2 at lag 0, gain 0.97), so in the two fight passages the voices come up 4.5 dB and everything
#   under them (guitar, drums, rain, crowd) goes down 3 dB, with 1 s ramps:
#   duel one, from "O calm, dishonourable" (281 s) through "I am hurt" (367.5 s); duel two, from Benvolio's "Here comes the
#   furious Tybalt" (507.2 s, v2 time) through "Romeo, away, be gone!" (577 s).
# usage: ep12-lift.py <v2.mp3> <VL.npy> <VR.npy> <out.wav>
import sys, subprocess, numpy as np
V2, FL, FR, OUT = sys.argv[1:5]; SR = 44100; S = lambda t: int(round(t * SR))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V2, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
V = np.stack([np.load(FL), np.load(FR)], 1)[:len(x)] * .97
GV, GB = 10 ** (4.5 / 20), 10 ** (-3 / 20)
w = np.zeros(len(x), np.float32)
for a, b in ((281.0, 367.5), (507.2, 577.0)):
    w[S(a):S(b)] = 1; r = S(1.0); w[S(a):S(a) + r] = np.linspace(0, 1, r); w[S(b) - r:S(b)] = np.linspace(1, 0, r)
gb = 1 + (GB - 1) * w; gv = (GV - GB) * w
x = x * gb[:, None] + V * gv[:, None]
# Romeo's loudest shouts (533 s) would now pass full scale: a smooth limiter holds the peaks at -1 dB (20 ms look, 0.2 s release)
import scipy.ndimage as nd
pk = nd.maximum_filter1d(np.abs(x).max(1), S(.02)); g = np.minimum(1, .89 / np.maximum(pk, 1e-9))
g = nd.minimum_filter1d(g, S(.02)); g = nd.uniform_filter1d(g, S(.02)); g = np.minimum(g, nd.minimum_filter1d(g, S(.2), origin=-S(.1) + 1))
x *= g[:, None]
print('peak', round(float(np.abs(x).max()), 3), 'at', round(int(np.abs(x).max(1).argmax()) / SR, 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_f32le', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
