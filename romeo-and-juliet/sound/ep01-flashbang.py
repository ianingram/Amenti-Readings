# R&J I.1 · 28 Dec 2026 · v28. Ian: "can you create some type of flash bang effect with high-pitch ringing in the
# ears momentarily. This is our first big animation effect so I want to make it stunning." The rockets clip
# (ep01-s-rockets-tower-2-fb.mp4) flashes white on the biggest air burst and comes back in slow motion; here the
# ear does the same: at that burst the hearing goes — a high whine (two close tones, beating), the whole scene
# muffled as if through cotton — then the world comes back over about five seconds. The original rockets and every
# other sound are left exactly as they were outside that window; inside it they are only filtered, never replaced.
# 28 Dec (v29), Ian: "add another flash-bang after 'seek a foe', so there are two": a short one on the first
# launch boom (366.2 s, recovers in ~2.6 s, just before the big one) and the long one at the big burst.
# usage: ep01-flashbang.py <scene-ep01-v27.mp3> <out.mp3>
import sys, subprocess, numpy as np, scipy.signal as sg
SRC, OUT = sys.argv[1:3]; SR = 44100
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def peak(lo, hi):
    a, b = int(lo * SR), int(hi * SR); return (a + int(np.argmax(np.abs(x[a:b]).max(1)))) / SR
BANGS = [(peak(365.95, 366.6), 2.6, 2.8, -5), (peak(368.8, 369.8), 5.5, 6.5, -2)]   # (time, muffle s, ring s, ring dB)
print('bursts at', [round(b[0], 3) for b in BANGS])
for T0, MUF, RL, RDB in BANGS:
    # 1 · the muffle: a low-pass that starts at 350 Hz just after the burst and opens to full over 5.5 s, level down 7 dB
    #     at first, coming back with it. Block-wise filter with carried state, 10 ms blocks.
    M0, M1 = T0 + 0.06, T0 + 0.06 + MUF
    i0, i1 = int((T0 - 0.02) * SR), int((M1 + 0.2) * SR)
    seg = x[i0:i1].astype(np.float64); out = seg.copy(); blk = int(.01 * SR)
    zi = None
    for s in range(0, len(seg), blk):
        t = (i0 + s) / SR
        p = 0.0 if t < M0 else min(1.0, (t - M0) / (M1 - M0))
        fc = 350 * (18000 / 350) ** (p ** 1.6)                     # log sweep, slow at first
        sos = sg.butter(2, min(fc, 0.45 * SR), 'low', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2, 2))
        y, zi = sg.sosfilt(sos, seg[s:s + blk], axis=0, zi=zi)
        g = 10 ** (-7 * (1 - p) ** 1.3 / 20) if t >= M0 else 1.0
        out[s:s + blk] = y * g if t >= M0 else seg[s:s + blk]
    # crossfade into and out of the filtered stretch so nothing clicks
    n = int(.03 * SR); r = np.linspace(0, 1, n)[:, None]
    k0 = int((M0 - (T0 - 0.02)) * SR); out[k0:k0 + n] = seg[k0:k0 + n] * (1 - r) + out[k0:k0 + n] * r
    out[-n:] = out[-n:] * (1 - r) + seg[-n:] * r
    x[i0:i1] = out.astype(np.float32)
    # 2 · the ringing: 6.0 kHz and 6.37 kHz (a slow beat), sharp onset, decaying over ~6 s, a little louder in the left ear
    L = int(RL * SR); t = np.arange(L) / SR
    ring = np.sin(2 * np.pi * 6000 * t) + 0.55 * np.sin(2 * np.pi * 6370 * t + 1.1)
    env = (1 - np.exp(-t / 0.015)) * np.exp(-t / (RL / 2.7)); env[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR)) ** 2
    ring *= env
    ref = np.sqrt(np.mean(x[int((T0 - 3) * SR):int((T0 + 3) * SR)].astype(np.float64) ** 2))   # the scene around the burst
    ring *= ref * 10 ** (RDB / 20) / np.sqrt(np.mean(ring[:int(min(1.5, RL / 3) * SR)] ** 2))
    j = int((T0 + 0.05) * SR)
    x[j:j + L, 0] += (ring * 1.0).astype(np.float32); x[j:j + L, 1] += (ring * 0.8).astype(np.float32)
pk = float(np.abs(x).max()); print('peak', round(pk, 3))
if pk > .98: x = np.tanh(x / .98) * .98
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
