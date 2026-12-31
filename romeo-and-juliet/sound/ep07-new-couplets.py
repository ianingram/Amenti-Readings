# R&J II.2 · 31 Dec 2026 · v8 over v7 (Ian's new spoken lines for In the Garden, take 1):
#     "By my own self I swear before the envious moon, I love him, I love him, whatever the doom.
#      Whatever the night brings, whatever its harms, to thee I sing, and wait for your warm arms."
#   Juliet speaks them (sampler rj-garden-5: take 3 for the first couplet, take 4 for the second — same voice and direction
#   as the rest of the spoken rhyme) at the end of the rhyme, after "…and my breath on the air" and before "Romeo, Romeo,
#   my love, can you hear?". Six bars of the band's own groove are laid in at that bar line (bar 31 of the song,
#   147.86 s): band bars 24–26 then 28–30 (A-flat, D-flat, E-flat seventh, twice — mid-groove, no fills), so the last
#   bar is the E-flat seventh that led into the final chord before. Each couplet starts on the first beat of its three
#   bars, with the fake book's own room on her voice (the page's taps and 0.3 s tail, as in mixdown.py), matched in
#   level to her other spoken lines. Everything after 147.86 s moves 15.65 s later.
#   usage: ep07-new-couplets.py v7.mp3 band.mp3 c1.wav c2.wav out.wav
import sys, subprocess, numpy as np, scipy.signal as sg
V, BAND, C1, C2, OUT = sys.argv[1:6]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
zf = lambda sos, y: sg.sosfiltfilt(sos, y, axis=0)
x = dec(V); band = dec(BAND); BAR = 4 * 60 / 92; ORG = 25.25 + 41.74                # song bar b (b>=18) sits at ORG + b*BAR
T = ORG + 31 * BAR; L = S(6 * BAR)
# the band: find its alignment and level against the scene over bars 26–30 (low band, where the voice is weak)
lo = lambda y: zf(sg.butter(4, 180, 'low', fs=SR, output='sos'), y.mean(1) if y.ndim > 1 else y)
a = lo(x[S(ORG + 26 * BAR):S(ORG + 30 * BAR)]); b = lo(band[S(26 * BAR - .5):S(30 * BAR + .5)])
cc = sg.fftconvolve(b, a[::-1], 'valid'); off = (np.argmax(cc) - S(.5)) / SR          # band time = song time + off
bb = lo(band[S(26 * BAR + off):S(30 * BAR + off)]); g = float(np.dot(a, bb) / np.dot(bb, bb))
bars = [24, 25, 26, 28, 29, 30]
fill = np.concatenate([band[S(k * BAR + off):S(k * BAR + off) + S(BAR)] for k in bars]) * g
L = len(fill)                                                                  # six whole bars as cut
# her voice, with the page's room, level-matched to "With a song, in my breast, and my breath on the air"
def room(y):
    n = S(1.2); ir = np.zeros((n, 2)); rng = np.random.default_rng(5)
    for ch in (0, 1):
        for t, gg in ((.011, .25), (.023, .19), (.041, .125), (.067, .09)): ir[S(t + ch * .0013), ch] += gg
        ir[:, ch] += rng.uniform(-1, 1, n) * np.exp(-np.arange(n) / SR / .3) * .044
    return np.stack([y + sg.fftconvolve(y, ir[:, k])[:len(y)] for k in (0, 1)], 1)
sp = lambda y: zf(sg.butter(2, [300, 3000], 'band', fs=SR, output='sos'), y.mean(1) if y.ndim > 1 else y)
ref = sp(x[S(142.4):S(147.5)]); bref = sp(band[S(29 * BAR + off - .24):S(29 * BAR + off - .24) + len(ref)] * g)
vrms = np.sqrt(max(np.mean(ref ** 2) - np.mean(bref ** 2), 1e-12))
voice = np.zeros((L + S(2), 2))
for f, bar0 in ((C1, 0), (C2, 3)):
    y = room(dec(f, 1)); y *= vrms / (np.sqrt(np.mean(sp(y) ** 2)) + 1e-12)
    i = S(bar0 * BAR); voice[i:i + len(y)] += y
ins = fill + voice[:L]
# lay in: the scene fades out just past the bar line ("air" has decayed ~6 dB), the inserted bars start on it,
# the scene resumes on the same bar line after them with a short fade-in
head = x[:S(T + .6)].copy(); fo = np.ones(len(head)); fo[S(T):] = np.cos(np.linspace(0, np.pi / 2, len(head) - S(T))) ** 2; head *= fo[:, None]
tail = x[S(T):].copy(); fi = S(.4); tail[:fi] *= (np.sin(np.linspace(0, np.pi / 2, fi)) ** 2)[:, None]
out = np.zeros((S(T) + L + len(tail), 2)); out[:len(head)] += head
vtail = voice[L:]; out[S(T):S(T) + L] += ins; out[S(T) + L:S(T) + L + len(vtail)] += vtail      # her last word may ring over
out[S(T) + L:] += tail
pk = np.abs(out[S(T):S(T) + L + S(3)]).max()
if pk > .97: out[S(T):S(T) + L + S(3)] *= .97 / pk
print('band offset %.3f s, gain %.3f | voice rms %.4f | inserted %.2f s at %.2f | peak %.3f' % (off, g, vrms, L / SR, T, pk))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
