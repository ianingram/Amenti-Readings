# R&J I.4 · 28 Dec 2026 · v20 = v19 + a light, rapid snare roll over the hiccup in the dream song (Ian: "there is a hiccup
#   right before 'she rides across the soldier's neck' … a splice artifact … there is room to cover it with a light rapid
#   snare"). The hole sits just after the join of verse 1 into verse 2 (≈448.3-449.1 s): a roll of real snare strokes
#   (VSCO 1 Percussion, OldSnare pp/p, CC0) in 32nds at the song's 108 bpm, swelling pp→p, landing on the next beat, set in
#   the band's hall (a few paces off, short reflections), so the band runs on without a gap.
# usage: ep04-snare.py <v19.mp3> <vsco OldSnare dir> <out.mp3>
import sys, glob, subprocess, numpy as np, scipy.signal as sg
V19, SN, OUT = sys.argv[1:4]; SR = 44100; S = lambda t: int(round(t * SR)); BEAT = 60 / 108.0
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
x = dec(V19)
hits = []
for n in ['snare_pp', 'snare_pp2', 'snare_pp3', 'snare_p', 'snare_p2']:
    y = dec('%s/%s.wav' % (SN, n), 1); i = int(np.argmax(np.abs(y))); y = y[max(0, i - S(.002)):i + S(.22)].copy()
    y *= np.exp(-np.arange(len(y)) / (.06 * SR)); y /= np.abs(y).max() + 1e-9; hits.append(y)
T0, T1 = 448.22, 449.22                       # the roll, landing on the beat after
step = BEAT / 8                               # 32nd notes
rng = np.random.default_rng(1228)
roll = np.zeros(S(T1 - T0) + S(.6), np.float32); t = 0.0; k = 0
while t <= (T1 - T0) + 1e-6:
    p = t / (T1 - T0); g = .35 + .55 * p ** 1.4  # pp swelling to p
    if t >= (T1 - T0) - 1e-6: g = 1.0             # the landing tap
    h = hits[rng.integers(0, 3) if p < .6 else rng.integers(2, 5)]   # pp strokes first, then p
    i = max(0, S(t + rng.uniform(-.004, .004))); roll[i:i + len(h)] += h * g * rng.uniform(.9, 1.05)
    t += step; k += 1
roll = sg.sosfilt(sg.butter(2, [180, 7000], 'band', fs=SR, output='sos'), roll).astype(np.float32)
st = np.zeros((len(roll) + S(.2), 2), np.float32); st[:len(roll), 0] += roll * .95; st[:len(roll), 1] += roll * .85
for d, g, pan in [(.019, .3, -.4), (.033, .25, .5), (.052, .18, -.2), (.081, .12, .3)]:
    i = S(d); st[i:i + len(roll), 0] += roll * g * (1 - pan) / 2; st[i:i + len(roll), 1] += roll * g * (1 + pan) / 2
# level: the band around it (446.5-448.2 and 449.3-450.0)
ref = np.concatenate([x[S(446.5):S(448.2)], x[S(449.3):S(450.0)]]); rr = float(np.sqrt((ref ** 2).mean()))
sr = float(np.sqrt((st[:S(T1 - T0)] ** 2).mean())); st *= rr * 0.8 / (sr + 1e-9)
x[S(T0):S(T0) + len(st)] += st
pk = float(np.abs(x).max()); print('peak', round(pk, 3), 'roll rms', round(20 * np.log10(float(np.sqrt((st ** 2).mean())) + 1e-9), 1))
if pk > .97: x = np.tanh(x / .97) * .97
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
