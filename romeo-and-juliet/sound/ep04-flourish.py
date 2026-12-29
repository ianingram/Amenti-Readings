# R&J I.4 · 28 Dec 2026 · v21 = v19 + a quick Spanish-guitar flourish over the hiccup in the dream song, in place of v20's
#   snare roll (Ian: "you could have suggested a guitar flourish instead"). Same window (≈448.2-449.2 s, the join of verse 1
#   into verse 2, before "She rides across the soldier's neck"): a rising run in E minor on the song's own guitar (the same
#   Karplus-Strong nylon pluck and wooden body as ep04-dreamsong-c.py's solo), landing on an Em strum on the verse's first
#   beat, set in the band's hall.
# usage: ep04-flourish.py <v19.mp3> <out.mp3>
import sys, subprocess, numpy as np, scipy.signal as sg
V19, OUT = sys.argv[1:3]; SR = 44100; S = lambda t: int(round(t * SR)); BEAT = 60 / 108.0
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V19, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
rng = np.random.default_rng(1228)
def lp(y, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), y).astype(np.float32)
def hp(y, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), y).astype(np.float32)
def pluck(m, dur, vel=1.0, bright=.55):
    f = 440.0 * 2 ** ((m - 69) / 12); N = int(round(SR / f)); n = int(dur * SR) + N
    exc = sg.lfilter([1 - bright], [1, -bright], rng.standard_normal(N) * vel)
    xx = np.zeros(n); xx[:N] = exc
    g = .996 - .0035 * max(0, (m - 60) / 24)
    a = np.zeros(N + 2); a[0] = 1; a[N] = -g / 2; a[N + 1] = -g / 2
    y = sg.lfilter([1], a, xx)[N:]; fo = int(.02 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    return y.astype(np.float32)
def body(y):
    z = y.copy()
    for fc, q, gg in ((105, 4, .5), (210, 5, .35), (420, 3, .2)):
        b, a = sg.iirpeak(fc, q, fs=SR); z = z + sg.lfilter(b, a, y).astype(np.float32) * gg
    return lp(hp(z, 80), 5200)
T0, T1 = 448.20, 449.22
buf = np.zeros(S(T1 - T0) + S(2.0), np.float32)
def put(y, t, g=1.0): i = S(t); buf[i:i + len(y)] += y * g
E = BEAT / 4
run = [59, 62, 64, 66, 67, 69, 71, 74, 76]          # B D E F# G A B D E: a quick rising run in E minor
t = 0.0
for k, m in enumerate(run): put(pluck(m, E * 1.8 + .15, .75 + .03 * k), t); t += (T1 - T0 - .04) / len(run)
for k, m in enumerate([40, 47, 52, 55, 59, 64]): put(pluck(m, 1.3, .7), (T1 - T0) + k * .012)   # Em on the downbeat
g = body(buf)
out = np.zeros((len(g), 2), np.float32); out[:, 0] = g * .9; out[:, 1] = g * .95
for ch, sd in ((0, 3), (1, 9)):                      # the hall, as in ep04-dreamsong-c.py
    r = np.random.default_rng(sd); rt = 1.6; n = int(rt * SR); tt = np.arange(n) / SR
    ir = lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 3600); ir /= np.sqrt(np.sum(ir ** 2))
    w = sg.fftconvolve(g, ir)[:len(out)]; out[:len(w), ch] += w * .18
ref = np.concatenate([x[S(446.5):S(448.2)], x[S(449.3):S(450.0)]]); rr = float(np.sqrt((ref ** 2).mean()))
sr = float(np.sqrt((out[:S(T1 - T0)] ** 2).mean())); out *= rr * 0.9 / (sr + 1e-9)
x[S(T0):S(T0) + len(out)] += out[:len(x) - S(T0)]
pk = float(np.abs(x).max()); print('peak', round(pk, 3))
if pk > .97: x = np.tanh(x / .97) * .97
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', OUT],
               input=x.astype(np.float32).tobytes(), check=True)
