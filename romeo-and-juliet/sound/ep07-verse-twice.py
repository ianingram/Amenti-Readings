# R&J II.2 · 31 Dec 2026 · v7 over v6 (Ian: "let's just repeat the first verse, for now… add the chorus as well").
#   Juliet sings the verse and refrain twice: verse, refrain, verse, refrain, then the ringing chord into the spoken rhyme
#   as before. The second pass is the song itself from the verse's pickup ("I come…", 29.49 s, 1.5 beats before bar 2 at
#   92 bpm), laid in 1.5 beats before bar 18 (71.23 s) so its bar 2 lands on the first pass's bar 18: sixteen bars,
#   41.74 s. The first refrain's "known" rings on and fades over 71.95–72.45 s as the second verse begins; after the
#   second refrain the song simply carries on, so its own ring and the chord into the rhyme are untouched. The song's
#   fade-in is taken back out of the second verse's first notes. Everything after 71.23 s moves 41.74 s later.
#   usage: ep07-verse-twice.py v6.mp3 out.wav
import sys, subprocess, numpy as np
V, OUT = sys.argv[1:3]; SR = 44100; S = lambda t: int(round(t * SR))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
A, J = 29.49, 71.23; F0 = 25.25                                                # copy from A; lay it in at J
second = x[S(A):].copy()
t = np.arange(S(31.25 - A) + 1) / SR + A; u = np.clip((t - F0) / 6.0, 0, 1)
second[:len(t)] /= (10 ** (-12 * (0.5 + 0.5 * np.cos(np.pi * u)) / 20))[:, None].astype(np.float32)   # full voice again
first = x[:S(72.45)].copy()                                                    # through the first refrain's ring
fo = np.ones(len(first), np.float32); a, b = S(71.95), S(72.45)
fo[a:b] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b - a)); fo[b:] = 0
first *= fo[:, None]
out = np.zeros((S(J) + len(second), 2), np.float32)
out[:len(first)] += first; out[S(J):] += second
print('second pass of %.2f s laid in at %.2f; song now %.1f s longer' % (J - A, J, J - A))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
