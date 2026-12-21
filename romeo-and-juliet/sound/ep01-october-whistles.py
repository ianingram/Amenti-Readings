# R&J I.1 v23 · Ian 20 Dec: "use the original, like asked" — the October audio itself, as it was, between Lady Montague's
# line and the Prince: v1 336.0–342.6 (the whistling blades over the riot) and 342.6–349.4 (the Prince's horses coming),
# unfiltered. The hooves slowed to 0.77 (Ian: "slow down the horses' hooves, it sounds canned"), pitch kept, running on under
# the brass fanfare (dipped) and gone before the Prince speaks. October's own string 'fanfare' after it (349–355) is left out:
# Ian replaced it with the brass. The new mix under this stretch is drawn back 6 dB so the original leads.
import subprocess, numpy as np, json
SR = 44100
def dec(p, ss=None, t=None, af=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t else []) + ['-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
L = json.load(open('/tmp/fight/layout18.json')); FAN = L['FAN']; PRINCE = FAN + 5.2 + 3.0; END66 = L['end']['66']
v = dec('/tmp/lunge/scene-ep01-v21.mp3')
whis = dec('/tmp/rock/ab/v1.mp3', 336.0, 6.6)
hoof = dec('/tmp/rock/ab/v1.mp3', 342.6, 6.8, 'atempo=0.77')
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-12)
o_voice = rms(dec('/tmp/rock/ab/v1.mp3', 331.6, 3.7)); n_voice = rms(v[int(362.3 * SR):int(365.8 * SR)])
g = n_voice / o_voice                                                  # October's balance against the voices, kept
t = np.arange(len(v)) / SR
duck = np.interp(t, [END66 - 0.3, END66 + 0.3, FAN - 0.3, FAN], [1, 10 ** (-6 / 20), 10 ** (-6 / 20), 1])
v *= duck[:, None]
def lay(x, at, env_t, env_v):
    i = int(at * SR); n = min(len(x), len(v) - i); tt = at + np.arange(n) / SR
    v[i:i + n] += x[:n] * np.interp(tt, env_t, env_v)[:, None] * g
lay(whis, END66, [END66, END66 + 0.3, END66 + 6.3, END66 + 6.7], [0, 1, 1, 0.9])
H0 = END66 + 6.6
lay(hoof, H0, [H0, H0 + 0.2, FAN - 0.2, FAN + 0.4, PRINCE - 2.0, PRINCE - 0.6], [0.9, 1, 1, 0.55, 0.55, 0])
print('whistles %.2f, hooves %.2f–%.2f (%.1f s), gain %.2f, peak %.3f' % (END66, H0, H0 + len(hoof) / SR, len(hoof) / SR, g, np.abs(v).max()))
np.clip(v, -0.99, 0.99).astype(np.float32).tofile('/tmp/rock2/v23c.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/rock2/v23c.f32', '-b:a', '128k', '/tmp/rock2/scene-ep01-v23.mp3'], check=True)
