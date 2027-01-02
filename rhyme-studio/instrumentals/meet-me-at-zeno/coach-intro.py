# Meet Me at Zeno — instrumental v6 (Ian, 2 Jan 2027: "let's start with a coach going around the city, picking up Romeo at
#   his place, and then picking up Juliet… he gets into the coach, guitar in hand; Juliet is also picked up at her hotel,
#   carrying her guitar case"). A 30-second coach ride before the song, in sound only (no music until the song's own start):
#   · the song's own rain (s-rain from the song's recordings) and one far roll of its thunder;
#   · the coach: real recorded horses walking on a road and wooden wheels (BigSoundBank 0610, 0611, 1316; CC0), kept well
#     back in the street, approaching, stopping at Romeo's door (a snort), rolling on, stopping at the inn (a soft whinny),
#     and rolling off toward San Zeno as the song's rain and thunder take over;
#   · joined to v5 with the intro's rain crossfading into the song's rain over 2.5 s.
#   usage: coach-intro.py v5.wav voices-86477b8d.mp3 bsb_dir out.wav
import sys, json, subprocess, numpy as np, scipy.signal as sg, soundfile as sf
V5, VX, BSB, OUT = sys.argv[1:5]; SR = 44100; S = lambda t: int(round(t * SR))
def dec(p, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t is not None else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f): return sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def street(x, wet, seed):
    n = S(1.0); rng = np.random.default_rng(seed); y = x * (1 - wet)
    for c in (0, 1):
        ir = (rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
        y[:, c] += sg.oaconvolve(x[:, c], ir)[:len(x)] * wet
        for d, a in ((.023, .25), (.051, .18), (.089, .12)): k = S(d); y[k:, c] += x[:-k, c] * a
    return y.astype(np.float32)
v5, _ = sf.read(V5, dtype='float32'); IN = 30.0; XF = 2.5; L = S(IN)
S_ = json.load(open('/home/claude/Amenti-Readings/rhyme-studio/song-two/song.json')); CL = {c['id']: c for c in S_['clips']}
rain = dec(VX, CL['s-rain']['at'], CL['s-rain']['len'])
rain = np.concatenate([rain, rain])[:L]
rref = float(np.sqrt(np.mean(v5[S(.5):S(4)] ** 2)))                              # the song's own rain level at its start
e = np.sqrt(np.convolve(rain.mean(1) ** 2, np.ones(S(3)) / S(3), 'same')) + 1e-6     # hold the rain steady (its recording swells and thins)
rain *= (rref / e)[:, None]
rain[:S(3)] *= np.linspace(0, 1, S(3))[:, None]
thun = dec(VX, CL['s-thunder-1']['at'], CL['s-thunder-1']['len']); thun = lp(thun, 1800) * .55
out = rain.copy(); i = S(9.0); out[i:i + len(thun)] += thun[:L - i]
# the coach: (start, end, distance 1 far .. 0 near)
hooves = np.concatenate([dec(f'{BSB}/0610.mp3'), dec(f'{BSB}/0611.mp3'), dec(f'{BSB}/0610.mp3')])
wheel = dec(f'{BSB}/1316.mp3'); wheel = np.concatenate([wheel, wheel])
hooves = hp(hooves, 90) / (float(np.sqrt(np.mean(hooves ** 2))) + 1e-9); wheel = hp(wheel, 60) / (float(np.sqrt(np.mean(wheel ** 2))) + 1e-9)
RUNS = [(0.0, 7.2, [1.0, .45]), (10.2, 15.8, [.45, .4]), (18.6, IN, [.4, .95])]   # to Romeo's door, to the inn, off to San Zeno
coach = np.zeros((L, 2), np.float32); hp_ = 0
for a, b, (d0, d1) in RUNS:
    n = S(b - a); h = hooves[hp_:hp_ + n] * .9 + wheel[hp_:hp_ + n] * .5; hp_ += n
    tt = np.linspace(0, 1, n); d = d0 + (d1 - d0) * tt
    env = np.minimum(np.clip(tt * (b - a) / .8, 0, 1), np.clip((1 - tt) * (b - a) / 1.2, 0, 1)) if b < IN - .1 else np.clip(tt * (b - a) / .8, 0, 1)
    far = street(lp(h, 1500), .55, 7); near = street(lp(h, 5000), .35, 8)
    y = (far * d[:, None] + near * (1 - d[:, None])) * (10 ** (-14 * d / 20) * env)[:, None]
    coach[S(a):S(a) + n] += y
for t, f, g in ((7.6, '0285', .6), (16.3, '1541', .35)):                         # a snort at Romeo's door, a soft whinny at the inn
    y = street(lp(dec(f'{BSB}/{f}.mp3'), 4000), .4, 9); y /= float(np.sqrt(np.mean(y ** 2))) + 1e-9
    coach[S(t):S(t) + len(y)] += y[:L - S(t)] * g * .5
coach *= rref * 10 ** (1 / 20)                                                   # the coach just above the rain, never close
out += coach
fo = np.ones(L, np.float32); fo[-S(XF):] = np.cos(np.linspace(0, np.pi / 2, S(XF)))                # equal-power crossfade; out *= fo[:, None]
tot = np.zeros((L - S(XF) + len(v5), 2), np.float32); tot[:L] += out
fi = np.ones(len(v5), np.float32); fi[:S(XF)] = np.sin(np.linspace(0, np.pi / 2, S(XF)))
tot[L - S(XF):] += v5 * fi[:, None]
print('v6 %.1f s; the song starts at %.1f s' % (len(tot) / SR, IN - XF))
sf.write(OUT, tot, SR, subtype='FLOAT')
