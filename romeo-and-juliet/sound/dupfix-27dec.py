# R&J · 27 Dec 2026 · the audio pass before animation (Ian: "look ahead and see if there are other audio anomalies").
# A scan of every scene (dead air, clipping, clicks, level by cue, transcript against the text) found two real faults:
#   I.3  (scene-ep03-v2 → v3): Lady Capulet's "Speak briefly, can you like of Paris' love?" (cue 28) was missing —
#        the Nurse's "No less, nay bigger: women grow by men" played twice in its place. Her line goes back in her
#        ledger voice (Despina, the engine's ledger style; tools/sampler/rj-i3-ladycap-28.json), matched in tone and
#        level to her own speech just before (cue 26). Nothing else in the scene moves.
#   II.5 (scene-ep10-v1 → v2): Juliet's "No, no: but all this did I know before. What says he of our marriage? What of
#        that?" played twice. The second copy is cut (8.1 s, at a quiet point either side); marks after it move up.
# usage: dupfix-27dec.py i3 <ep03-v2.mp3> <take.wav> <out.mp3>  |  dupfix-27dec.py ii5 <ep10-v1.mp3> <out.mp3>
import sys, subprocess, numpy as np, scipy.signal as sg
SR = 44100
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()
    return x.reshape(-1, ch)
def enc(y, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', out], input=y.astype(np.float32).tobytes(), check=True)
def active_db(x):
    w = int(.05 * SR); f = x[:len(x) // w * w].reshape(-1, w); r = np.sqrt((f ** 2).mean(1)); r = r[r > r.max() * .1]
    return 20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-12)
if sys.argv[1] == 'i3':
    v = dec(sys.argv[2]); t = dec(sys.argv[3], 1)[:, 0]
    w = int(.01 * SR); f = t[:len(t) // w * w].reshape(-1, w); d = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-12)
    on = np.where(d > d.max() - 42)[0]; t = t[max(0, on[0] - 3) * w:(on[-1] + 6) * w]
    ref = v[int(226.7 * SR):int(284.5 * SR)].mean(1)                      # her cue 26, in this scene
    # match tone: long-term spectrum of her own speech here over the new take's, smoothed, within ±10 dB
    fr, Pr = sg.welch(ref, SR, nperseg=4096); _, Pt = sg.welch(t, SR, nperseg=4096)
    g = np.sqrt((Pr + 1e-14) / (Pt + 1e-14)); g = np.exp(np.convolve(np.log(g), np.ones(9) / 9, 'same')); g = np.clip(g / np.median(g[(fr > 300) & (fr < 3000)]), .32, 3.2)
    h = sg.firwin2(1025, fr / (SR / 2), g); t = sg.fftconvolve(t, h)[512:512 + len(t)]
    t *= 10 ** ((active_db(ref) - active_db(t)) / 20)
    k = int(.015 * SR); t[:k] *= np.linspace(0, 1, k); t[-k:] *= np.linspace(1, 0, k)
    a, b = int(288.90 * SR), int(293.30 * SR)                               # the Nurse's line again → out
    y = v.copy(); n = int(.04 * SR)
    y[a:a + n] *= np.linspace(1, 0, n)[:, None]; y[a + n:b - n] = 0; y[b - n:b] *= np.linspace(0, 1, n)[:, None]
    i = int(289.00 * SR); y[i:i + len(t)] += np.stack([t, t], 1)
    print('take', round(len(t) / SR, 2), 's; ends', round(289 + len(t) / SR, 2), 'peak', round(float(np.abs(y).max()), 3))
    enc(y, sys.argv[4])
else:
    v = dec(sys.argv[2]); a, b = int(184.10 * SR), int(192.20 * SR); n = int(.04 * SR)
    head = v[:a].copy(); tail = v[b:].copy()
    head[-n:] = head[-n:] * np.linspace(1, 0, n)[:, None] + tail[:n] * np.linspace(0, 1, n)[:, None]
    y = np.concatenate([head, tail[n:]]); print('cut', round((b - a) / SR, 2), 's; length', round(len(y) / SR, 2))
    enc(y, sys.argv[3])
