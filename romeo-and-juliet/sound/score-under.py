# R&J · 2 Jan 2027 · lay music already in the production under a baked scene (Ian: "are there any other scenes that need
#   filling in with score and music… we have plenty to choose from… no need to create anything: a simple mix and room,
#   mic placement and we are good").
#   A plan (json) lists layers: {src, src_t, at, until, fin, fout, db, lp, wet, pan, duck}
#     src     a music file (the production's score, the band's instrumentals)      src_t  where in it to start (s)
#     at/until  where in the scene it plays (s)       fin/fout  fade in / out (s)
#     db      its level against the scene's spoken voices (median speech RMS) in the gaps; under words it dips by `duck` dB
#     lp      softened above this (Hz, default 6000)   wet  the room's air (0..1, default .22)   pan  -1..1 (default 0)
#   The words are found with the Silero VAD (faster-whisper), so the music gives way under every line without hand marks.
#   Nothing outside the layers changes; the voices and the scene's own sound are untouched.
#   usage: score-under.py scene.mp3 plan.json out.wav
import sys, json, subprocess, numpy as np, scipy.signal as sg
from faster_whisper.vad import get_speech_timestamps, VadOptions
SCENE, PLAN, OUT = sys.argv[1:4]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2, sr=SR, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t is not None else []) + \
          ['-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(sr), '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def air(x, wet, seed):
    n = S(1.1); rng = np.random.default_rng(seed); y = x.copy()
    for c in (0, 1):
        ir = (rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
        y[:, c] = x[:, c] * (1 - wet) + sg.oaconvolve(x[:, c], ir)[:len(x)] * wet
    return y
x = dec(SCENE); N = len(x)
m16 = dec(SCENE, 1, 16000)
ts = get_speech_timestamps(m16, VadOptions(min_silence_duration_ms=250, speech_pad_ms=80))
sp = np.zeros(N, np.float32)
for t in ts: sp[int(t['start'] * SR / 16000):int(t['end'] * SR / 16000)] = 1
k = S(.2); sp = np.convolve(sp, np.ones(k) / k, 'same').astype(np.float32)
mono = x.mean(1); w = S(.1); nb = N // w
fr = mono[:nb * w].reshape(nb, w); rms = np.sqrt((fr ** 2).mean(1)); spf = sp[:nb * w].reshape(nb, w).mean(1) > .5
vref = float(np.median(rms[spf])); print('speech ref %.1f dBFS' % (20 * np.log10(vref)))
P = json.load(open(PLAN)); add = np.zeros_like(x)
for i, L in enumerate(P['layers']):
    at, until = float(L['at']), float(L['until']); n = S(until - at)
    m = dec(L["src"], ss=L.get("src_t", 0), t=until - at + 2)
    while len(m) < n: m = np.concatenate([m, dec(L["src"])])
    m = m[:n]
    if len(m) < n: m = np.pad(m, ((0, n - len(m)), (0, 0)))
    e = np.sqrt((m.mean(1)[:len(m) // w * w].reshape(-1, w) ** 2).mean(1)); act = e[e > 10 ** (-50 / 20)]
    m = m / (float(np.sqrt(np.mean(act ** 2))) if len(act) else 1.0)
    m = sg.sosfilt(sg.butter(2, L.get('lp', 6000), 'low', fs=SR, output='sos'), m, axis=0).astype(np.float32)
    m = air(m, L.get('wet', .22), 40 + i)
    p = L.get('pan', 0); m[:, 0] *= np.sqrt(1 - p); m[:, 1] *= np.sqrt(1 + p)
    tt = np.arange(n) / SR
    env = np.minimum(np.clip(tt / max(.01, L.get('fin', 3)), 0, 1), np.clip((until - at - tt) / max(.01, L.get('fout', 4)), 0, 1))
    duck = 10 ** (-L.get('duck', 5) * sp[S(at):S(at) + n] / 20)
    g = vref * 10 ** (L['db'] / 20) * env * duck
    add[S(at):S(at) + n] += m * g[:, None]
    seg = add[S(at):S(at) + n]; print('layer %d  %s  %.1f–%.1f s  %.1f dB vs voices' % (i, L['src'].split('/')[-1], at, until,
          20 * np.log10(float(np.sqrt(np.mean(seg ** 2))) / vref + 1e-9)))
out = x.copy(); pk = 0.0
for L in P['layers']:                                                             # soft-limit only inside the layers:
    a_, b_ = S(float(L['at'])), S(float(L['until'])); win = out[a_:b_]           # the scene's own peaks stay as they were
    win += add[a_:b_]; add[a_:b_] = 0; pk = max(pk, float(np.abs(win).max()))
    over = np.abs(win) > .985; win[over] = np.sign(win[over]) * (.985 + (np.abs(win[over]) - .985) * .2)
print('peak in the layers %.3f' % pk)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_f32le', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
