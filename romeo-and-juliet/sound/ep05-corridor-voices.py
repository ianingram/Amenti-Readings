# R&J I.5 · 30 Dec 2026 · v29 over v28 (Ian: "its a nice effect, we can hear the argument below while Romeo and Juliet are
#   speaking… keep the muffled music the same, and turn down the voices of uncle and Tybalt"). Under the sonnet, the hall's
#   voices below the corridor (the party's talk) read as the quarrel going on. From "If I profane" to "You kiss by the book"
#   (561.2–638.6 s) the hall is split into what repeats (the band's groove, kept exactly) and what does not (voices), by
#   nearest-neighbour filtering of the spectrogram (librosa REPET-SIM, soft masks); the voices of the hall come down ~8 dB
#   in the pauses between the lovers' words. Under their words nothing is changed, so their voices are untouched.
#   usage: ep05-corridor-voices.py v28.mp3 words.json out.wav
import sys, json, subprocess, numpy as np, librosa
V, WJ, OUT = sys.argv[1:4]; SR = 44100; S = lambda t: int(round(t * SR))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
A, B, PAD = 561.2, 638.6, 3.0
i0, i1 = S(A - PAD), S(B + PAD); seg = x[i0:i1]
words = [(a, b) for a, b, _ in json.load(open(WJ)) if b > A and a < B]
act = np.zeros(i1 - i0, np.float32)
for a, b in words: act[max(0, S(a - .12) - i0):max(0, S(b + .18) - i0)] = 1
k = S(.08); act = np.convolve(act, np.ones(k) / k, 'same')
span = np.zeros(i1 - i0, np.float32); span[S(A) - i0:S(B) - i0] = 1
r = S(1.2); span = np.convolve(span, np.ones(r) / r, 'same')
cut = span * (1 - act)                                                         # 1 = a pause inside the corridor
g = 1 - cut * (1 - 10 ** (-8 / 20))                                            # voices of the hall: -8 dB in the pauses
out = seg.copy(); NF, HOP = 2048, 512
for c in (0, 1):
    D = librosa.stft(seg[:, c], n_fft=NF, hop_length=HOP); M = np.abs(D)
    rep = librosa.decompose.nn_filter(M, aggregate=np.median, metric='cosine', width=int(librosa.time_to_frames(2.0, sr=SR, hop_length=HOP)))
    rep = np.minimum(M, rep)
    mask_mus = librosa.util.softmask(rep, 2 * (M - rep), power=2); mask_voc = 1 - mask_mus
    mus = librosa.istft(D * mask_mus, hop_length=HOP, length=len(seg)); voc = librosa.istft(D * mask_voc, hop_length=HOP, length=len(seg))
    out[:, c] = mus + voc * g
res = x.copy(); res[i0:i1] = out
print('pauses lowered: %.1f s of %.1f' % (float((cut > .5).sum()) / SR, B - A),
      '| max change under their words', float(np.abs((out - seg)[(act * span) > .99]).max()) if ((act * span) > .99).any() else 0)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=res.astype(np.float32).tobytes(), check=True)
