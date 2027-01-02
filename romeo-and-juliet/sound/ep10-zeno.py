# II.5 v3 (Ian, 1 Jan 2027: "meet me at zeno this needs to go in … a few images to lay into the splice, before and after,
# so it doesn't look hacked … also fade in the sound and fade out"). "Meet Me at Zeno" after Juliet's exit, before the
# wedding. In: her last line, the garden's birds, thunder far off, the rain coming in, and the song rising out of it.
# Out: the song and its rain sink away, the birds come back after the storm, one bell far off, into II.6.
# usage: ep10-zeno.py OUT.wav     sources: /tmp/zi/{scene-ep10-v2.mp3,zeno-v2.flac,voices-86477b8d.mp3,birds.mp3}
import json, subprocess, sys, numpy as np, scipy.signal as sg, soundfile as sf
SR = 44100; D = '/tmp/zi/'
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
lp = lambda x, f: sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
def rms(x, db): return x * 10 ** (db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9)
def env(x, pts):                                                       # smooth level curve: [(seconds, gain)…]
    t = np.arange(len(x)) / SR; u = np.interp(t, [p for p, _ in pts], [g for _, g in pts]); return x * np.sin(u * np.pi / 2)[:, None] ** 1.5
S0, SONG, END = 309.0, 216.0, 537.0                                    # the song's first second; its length; the scene's end
out = np.zeros((int(END * SR), 2), np.float32)
def put(x, t): i = int(t * SR); n = min(len(x), len(out) - i); out[i:i + n] += x[:n].astype(np.float32)
a = dec('scene-ep10-v2.mp3'); f = int(3 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]; put(a, 0)
z = dec('zeno-v2.flac')[:int(SONG * SR)] * 10 ** (-5.9 / 20); put(env(z, [(0, 0), (4, 1), (204, 1), (215.5, 0)]), S0)
C = {c['id']: c for c in json.load(open('/home/claude/Amenti-Readings/rhyme-studio/song-two/song.json'))['clips']}; V = dec('voices-86477b8d.mp3')
clip = lambda k: V[int(C[k]['at'] * SR): int((C[k]['at'] + C[k]['len']) * SR)]
b = dec('birds.mp3'); b = np.concatenate([b] * 3)
put(env(rms(b[:int(16 * SR)], -35), [(0, 0), (3, 1), (8, 1), (15.5, 0)]), 293.5)                    # the garden after she runs
put(env(rms(lp(clip('s-thunder-3'), 900), -33), [(0, .3), (1, 1), (7, 1), (10, 0)]), 299.0)         # thunder, a long way off
put(env(rms(clip('s-rain')[:int(18 * SR)], -31), [(0, 0), (7, 1), (12, 1), (17.5, 0)]), 300.5)        # the rain coming, under the song's own
put(env(rms(b[int(20 * SR):int(44 * SR)], -35), [(0, 0), (7, 1), (17, 1), (23.5, 0)]), 513.0)       # the birds after the storm
put(env(rms(lp(clip('s-bell'), 2200), -37), [(0, 1), (5, 1), (10.5, 0)]), 521.5)                    # one bell, far off
n = int(1.5 * SR); out[-n:] *= np.linspace(1, 0, n)[:, None]
sf.write(sys.argv[1], out, SR)
m = out.mean(1); d = lambda t: int(round(20 * np.log10(np.sqrt(np.mean(m[int(t * SR):int((t + 1) * SR)] ** 2)) + 1e-9)))
print('in ', [(t, d(t)) for t in range(288, 320)]); print('out', [(t, d(t)) for t in range(500, 537)]); print('jump at any join:', round(float(np.abs(np.diff(m[int(290 * SR):int(312 * SR)])).max()), 3), round(float(np.abs(np.diff(m[int(510 * SR):])).max()), 3))
