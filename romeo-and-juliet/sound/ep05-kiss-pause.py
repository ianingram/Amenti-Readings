# R&J I.5 · 30 Dec 2026 · v30 over v29 (Ian: "tender kiss. let's pause for five seconds, and let the argument pass
#   underneath"). After Romeo's "…with a tender kiss" (ends 574.6 s, on a beat of the band's 117.5 bpm groove) the scene
#   holds ten beats (5.11 s) before Juliet's "Good pilgrim":
#   · the band carries on through it: the groove's repeating part (librosa REPET-SIM, as in ep05-corridor-voices.py) of the
#     ten beats before, so it joins on the beat at both ends;
#   · the argument passes underneath: Capulet's "Am I the master here, or you?" and Tybalt's "Why, uncle, 'tis a shame" as
#     they sound in the quarrel, heard from the hall below — low-passed through the floor, the hall's tail, well under the
#     lovers' level;
#   · everything after moves 5.11 s later (ep05.json marks shifted from cue 35 on).
#   usage: ep05-kiss-pause.py v29.mp3 out.wav
import sys, subprocess, numpy as np, scipy.signal as sg, librosa
V, OUT = sys.argv[1:3]; SR = 44100; S = lambda t: int(round(t * SR))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
T = 574.62; BEAT = 60 / 117.45; L = 10 * BEAT
# the band: repeating part of the ten beats before T
a0, a1 = S(T - L - 4), S(T + 2); seg = x[a0:a1]; NF, HOP = 2048, 512; mus = np.zeros_like(seg)
for c in (0, 1):
    D = librosa.stft(seg[:, c], n_fft=NF, hop_length=HOP); M = np.abs(D)
    rep = np.minimum(M, librosa.decompose.nn_filter(M, aggregate=np.median, metric='cosine',
                                                    width=int(librosa.time_to_frames(2.0, sr=SR, hop_length=HOP))))
    mask = librosa.util.softmask(rep, 4 * (M - rep), power=2)                 # strict: keep only what clearly repeats
    mus[:, c] = librosa.istft(D * mask, hop_length=HOP, length=len(seg))
XF = S(.04); fill = mus[S(T - L) - a0 - XF:S(T) - a0 + XF].copy()   # with a little overlap at both ends
# the argument below: the quarrel's own words, through the floor
def grab(t0, t1): return x[S(t0):S(t1)].mean(1)
arg = np.concatenate([grab(500.10, 502.35), np.zeros(S(.35), np.float32), grab(513.55, 516.10)])     # word times of v29
arg = sg.sosfiltfilt(sg.butter(2, [160, 850], 'band', fs=SR, output='sos'), arg).astype(np.float32)
n = S(1.1); rng = np.random.default_rng(7); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5)); ir /= np.sqrt((ir ** 2).sum())
arg = (arg * .55 + sg.oaconvolve(arg, ir)[:len(arg)] * .45).astype(np.float32)
f = S(.25); arg[:f] *= np.linspace(0, 1, f); arg[-f:] *= np.linspace(1, 0, f)
lov = float(np.sqrt(np.mean(x[S(561.5):S(574.5)].mean(1) ** 2)))               # the lovers' passage level
arg = arg / (float(np.sqrt(np.mean(arg ** 2))) + 1e-9) * lov * 10 ** (-12 / 20)
off = S(.45); k = min(len(arg), len(fill) - off)
fill[off:off + k] += np.stack([arg[:k] * .92, arg[:k]], 1)                     # a touch to one side, from below
# join on the beat: equal-power crossfades over the overlap at both ends
w = np.sin(np.linspace(0, np.pi / 2, XF))[:, None]; v = np.cos(np.linspace(0, np.pi / 2, XF))[:, None]
head = x[:S(T)].copy(); tail = x[S(T):].copy(); mid = fill[XF:-XF].copy()
head[-XF:] = head[-XF:] * v + fill[:XF] * w                                   # the mix hands over to the band
tail[:XF] = tail[:XF] * w + fill[-XF:] * v                                    # and takes it back on the beat
out = np.concatenate([head, mid, tail])
print('inserted %.3f s at %.2f; the argument at %.1f dB under the lovers' % (len(mid) / SR, T, -12))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
