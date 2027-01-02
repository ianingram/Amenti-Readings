# Meet Me at Zeno — instrumental v6 (Ian, 2 Jan 2027: "let's start with a coach going around the city, picking up Romeo at
#   his place, and then picking up Juliet… he gets into the coach, guitar in hand; Juliet is also picked up at her hotel,
#   carrying her guitar case"). A 30-second coach ride before the song, in sound only (no music until the song's own start):
#   · the song's own rain (s-rain from the song's recordings) and one far roll of its thunder;
#   · the coach: real recorded horses walking on a road and wooden wheels (BigSoundBank 0610, 0611, 1316; CC0), kept well
#     back in the street, approaching, stopping at Romeo's door (a snort), rolling on, stopping at the inn (a soft whinny),
#     and rolling off toward San Zeno as the song's rain and thunder take over;
#   · v6b: San Zeno's bell tolling far off, a low cello on the song's chords and the flute with Juliet's first notes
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
rain = hp(rain, 350) * 10 ** (-7 / 20)                                           # v6b (Ian: "light rain"): a light patter, thinner and 7 dB down
rain[:S(3)] *= np.linspace(0, 1, S(3))[:, None]
thun = dec(VX, CL['s-thunder-1']['at'], CL['s-thunder-1']['len']); thun = lp(thun, 1800) * .55
out = rain.copy(); i = S(9.0); out[i:i + len(thun)] += thun[:L - i]
# the coach: (start, end, distance 1 far .. 0 near)
hooves = np.concatenate([dec(f'{BSB}/0610.mp3'), dec(f'{BSB}/0611.mp3'), dec(f'{BSB}/0610.mp3')])
wheel = dec(f'{BSB}/1316.mp3'); wheel = np.concatenate([wheel, wheel])
hooves = hp(hooves, 90) / (float(np.sqrt(np.mean(hooves ** 2))) + 1e-9); wheel = hp(wheel, 60) / (float(np.sqrt(np.mean(wheel ** 2))) + 1e-9)
RUNS = [(0.0, 3.2, [.8, .45]), (5.8, 8.4, [.45, .4]), (13.2, IN, [.4, .95])]      # v7b (Ian's board order): to the inn, to Romeo's door, off to San Zeno
coach = np.zeros((L, 2), np.float32); hp_ = 0
for a, b, (d0, d1) in RUNS:
    n = S(b - a); h = hooves[hp_:hp_ + n] * .9 + wheel[hp_:hp_ + n] * .5; hp_ += n
    tt = np.linspace(0, 1, n); d = d0 + (d1 - d0) * tt
    env = np.minimum(np.clip(tt * (b - a) / .8, 0, 1), np.clip((1 - tt) * (b - a) / 1.2, 0, 1)) if b < IN - .1 else np.clip(tt * (b - a) / .8, 0, 1)
    far = street(lp(h, 1500), .55, 7); near = street(lp(h, 5000), .35, 8)
    y = (far * d[:, None] + near * (1 - d[:, None])) * (10 ** (-14 * d / 20) * env)[:, None]
    coach[S(a):S(a) + n] += y
for t, f, g in ((3.6, '1541', .35), (8.8, '0285', .6), (24.5, '0285', .4)):                         # a soft whinny at the inn, a snort at Romeo's door
    y = street(lp(dec(f'{BSB}/{f}.mp3'), 4000), .4, 9); y /= float(np.sqrt(np.mean(y ** 2))) + 1e-9
    coach[S(t):S(t) + len(y)] += y[:L - S(t)] * g * .5
coach *= rref * 10 ** (3 / 20)                                                   # the coach just above the rain, never close
out += coach
# v6b (Ian: "maybe some ambient cello and light flute in the background, sound effects of horses, a church bell tolling in
# the distance"): San Zeno's bell (the song's own bell) tolling far off across the city; a low cello holding the song's
# chords (A minor, D minor, A minor, E) and, as Juliet comes down the inn steps, the flute breathing the first notes of her
# "Romeo, Romeo" — both soft, behind the rain (VSCO 2 CE, CC0)
bell = dec(VX, CL['s-bell']['at'], CL['s-bell']['len']); bell = street(lp(bell, 2200), .6, 11)
bell /= float(np.sqrt(np.mean(bell[:S(3)] ** 2))) + 1e-9
for t in (2.0, 11.5, 21.0):
    j = min(L, S(t) + len(bell)); out[S(t):j] += bell[:j - S(t)] * rref * 10 ** (-5 / 20)
import glob, re, librosa
NOTE = re.compile(r'_([A-G]#?b?)(-?\d)')
def bank(pat, oct_fix=0):
    B_ = {}
    for f in glob.glob(pat):
        m = NOTE.search(f.split('/')[-1])
        if m: B_.setdefault(librosa.note_to_midi(m.group(1) + m.group(2)) + oct_fix, f)
    return B_
VC = bank('/tmp/vsco/Strings/Cello Section/susvib/*.wav', 12); FL = bank('/tmp/vsco/Woodwinds/Flute/susvib/*.wav')
def note(B_, m, dur, att=.6, rel=1.2):
    k = min(B_, key=lambda q: abs(q - m)); x, sr = sf.read(B_[k], dtype='float32', always_2d=True)
    x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)
    if sr != SR or k != m: x = librosa.resample(x.T, orig_sr=sr * 2 ** ((m - k) / 12), target_sr=SR).T
    i0 = int(np.argmax(np.abs(x).max(1) > .02 * np.abs(x).max())); x = x[i0:]
    n = min(len(x), S(dur + rel)); y = x[:n].copy(); a = S(att); y[:a] *= np.linspace(0, 1, a)[:, None]
    r = min(n, S(rel)); y[-r:] *= np.linspace(1, 0, r)[:, None]; return y / (float(np.sqrt(np.mean(y ** 2))) + 1e-9)
mus = np.zeros((L, 2), np.float32)
BARL = 4 * 60 / 104 * 2                                                          # a slow bar: each chord two of the song's bars
for i, root in enumerate([45, 50, 45, 40, 45, 50]):                              # A2 D3 A2 E2 A2 D3
    t = 1.0 + i * BARL
    if t >= IN: break
    y = note(VC, root, BARL + .3, .8, 1.5); j = min(L, S(t) + len(y)); mus[S(t):j] += y[:j - S(t)] * .9
    y = note(VC, root + 7, BARL + .3, 1.0, 1.5); j = min(L, S(t) + len(y)); mus[S(t):j] += y[:j - S(t)] * .45
tune = json.load(open('/tmp/mz/tune.json'))
jn = [n for n in tune if n[3] == 'J' and 22.9 <= n[0] < 27.2]
for t0, t1, m, w in jn:                                                           # her "Romeo, Romeo, wherefore art thou Romeo", on the flute
    mm = m + 12
    while mm < 62: mm += 12
    y = note(FL, mm, max(.25, t1 - t0) * 1.15, .08, .5); t = 1.4 + (t0 - jn[0][0]) * 1.15; j = min(L, S(t) + len(y))
    if S(t) < L: mus[S(t):j] += y[:j - S(t)] * .8
mus = street(lp(mus, 5000), .45, 13)
out += mus * rref * 10 ** (-3 / 20)
fo = np.ones(L, np.float32); fo[-S(XF):] = np.cos(np.linspace(0, np.pi / 2, S(XF)))                # equal-power crossfade; out *= fo[:, None]
tot = np.zeros((L - S(XF) + len(v5), 2), np.float32); tot[:L] += out
fi = np.ones(len(v5), np.float32); fi[:S(XF)] = np.sin(np.linspace(0, np.pi / 2, S(XF)))
tot[L - S(XF):] += v5 * fi[:, None]
print('v6 %.1f s; the song starts at %.1f s' % (len(tot) / SR, IN - XF))
sf.write(OUT, tot, SR, subtype='FLOAT')
