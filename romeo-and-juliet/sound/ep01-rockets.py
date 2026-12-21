# R&J I.1 v22 · Ian 20 Dec: "what happened to the original rocket sounds overhead?" The brawl rebuild (v17/v18) carried the
# fireworks in mono, soft-limited and some 10 dB under the v15 original. The original layer is put back on top as it was in
# v15: BigSoundBank 0831 (CC0) from 40 s, in stereo, 60 Hz–5 kHz, peaks at −8 dBFS (7 dB above v15, brighter: overhead, not far off), from the first rocket, dipped to half
# under the Prince's fanfare, gone before he speaks.
import subprocess, numpy as np, json
SR = 44100
def dec(p, ss=0, t=None, af=None):
    a = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
L = json.load(open('/tmp/fight/layout18.json')); ROCK, FAN = L['ROCK'], L['FAN']; PRINCE = FAN + 5.2 + 3.0
v = dec('/tmp/lunge/scene-ep01-v21.mp3')
fw = dec('/tmp/cb/fw0831.mp3', 40, PRINCE - ROCK + 0.5, 'highpass=f=50,lowpass=f=7500')
t = ROCK + np.arange(len(fw)) / SR
g = np.interp(t, [ROCK, ROCK + 1.0, FAN - 0.2, FAN + 0.4, FAN + 5.0, FAN + 5.6, PRINCE - 2.6, PRINCE - 0.6], [0, 1, 1, .5, .5, 1, 1, 0])
fw *= (10 ** (-8 / 20) / np.abs(fw).max()) * g[:, None]
a = int(ROCK * SR); v[a:a + len(fw)] += fw
print('rock', round(ROCK, 2), 'fan', round(FAN, 2), 'prince', round(PRINCE, 2), 'peak', round(float(np.abs(v).max()), 3))
np.clip(v, -0.99, 0.99).astype(np.float32).tofile('/tmp/rock/v22.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/rock/v22.f32', '-b:a', '128k', '/tmp/rock/scene-ep01-v22.mp3'], check=True)
