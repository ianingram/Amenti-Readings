# Fortune's Fool — instrumental, about 6 minutes (Ian, 1 Jan 2027: "make this into a 6 minute track, it is the most
# aggressive and dynamic track we have... the drum corps can shine here"). Built from the song's own master
# (rhyme-studio/masters/fortunes-fool-song-m1.flac: the III.1 duel strings, C minor lifting to D minor, 132 bpm, its low
# drum pulse, thunder and timpani), cut on its bars and laid out longer, with the R&J drum corps (drums.py: Capulet and
# Paris on snares, Tybalt's tenors, Lady Montague's bass drum) marching through it and taking three sections alone,
# crash cymbals (VSCO 2 CE) and real recorded sword clashes from Prince of Cats through the gallops, climbs and trades
# (Ian: "some clashing of swords, with reverb matching the notes"): each clash's ring nudged onto a chord note, in the strings' hall.
# usage: build.py out.mp3|out.flac
import sys, glob, json, subprocess, numpy as np
sys.path.insert(0, '/home/claude/Amenti-Readings/rhyme-studio/san-zeno-suite')
from suite_lib import inside, dec, SR
import drums as DR
BPM = 132.0; BEAT = 60 / BPM; BAR = 4 * BEAT
M = dec('/tmp/ff.flac')
PCS = {c['id']: c for c in json.load(open('/home/claude/Amenti-Readings/rhyme-studio/heartless-hinds/song.json'))['clips']}
PCV = dec('/tmp/zi/pc-voices.mp3')
import librosa
TONES = {'Cm': (0, 3, 7), 'Dm': (2, 5, 9)}
def blade(cid, key='Dm'):
    """a real sword clash, its ring nudged (at most 2 semitones) onto a note of the chord under it"""
    c = PCS[cid]; y = PCV[int(c['at'] * SR): int((c['at'] + c['len']) * SR)].copy()
    seg = y[int(0.03 * SR): int(0.6 * SR)].mean(1); sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1 / SR)
    band = (fr > 900) & (fr < 6000); f0 = fr[band][np.argmax(sp[band])]; m = librosa.hz_to_midi(f0)
    cands = [n for n in range(int(m) - 3, int(m) + 4) if n % 12 in TONES[key]]; tgt = min(cands, key=lambda n: abs(n - m)); sh = float(np.clip(tgt - m, -2, 2))
    if abs(sh) > 0.05: y = librosa.resample(y.T, orig_sr=SR * 2 ** (sh / 12), target_sr=SR).T
    return y
import scipy.signal as sgn
NOTEHZ = {'Dm': (1174.7, 1396.9, 1760.0, 2349.3, 2793.8, 3520.0), 'Cm': (1046.5, 1244.5, 1568.0, 2093.0, 2489.0, 3136.0)}
def ring(y, key):
    """the clash's own steel made to ring on the chord: its energy through narrow resonators at the chord's notes
    (Ian: "the clash of steel and the ringing and reverb... the high ringing sound we need, most of the track is low")"""
    out = np.zeros((len(y) + int(2.2 * SR), 2)); x = np.vstack([y, np.zeros((int(2.2 * SR), 2))])
    for j, f in enumerate(NOTEHZ[key]):
        b, a = sgn.iirpeak(f, Q=180 + 40 * j, fs=SR); r = sgn.lfilter(b, a, x, axis=0)
        r *= np.exp(-np.arange(len(r)) / SR / (1.4 - 0.12 * j))[:, None]; out += r * (0.9 if j < 3 else 0.6)
    return out
HS = sgn.butter(2, 2500, 'high', fs=SR, output='sos')
def clash(t, k, key='Dm', g=1.0):
    y = blade(CLASH[k % len(CLASH)], key); y = y + 1.2 * sgn.sosfilt(HS, y, axis=0)        # brighter: the high edge of the strike
    r = ring(y, key); r *= 0.8 * np.abs(y).max() / max(np.abs(r).max(), 1e-9)
    z = r.copy(); z[:len(y)] += y
    place('blade', z, t, g, 0.35 * (-1) ** k)
CLASH = ['fx-blade-1', 'fx-blade-3', 'fx-blade-5', 'fx-blade-7', 'fx-blade-r1', 'fx-blade-r2', 'fx-blade-2', 'fx-blade-4', 'fx-blade-6', 'fx-blade-r3']
CRASH = [DR.load(f) for f in sorted(glob.glob('/tmp/vsco/Percussion/cymbal-crash1_ff*.wav'))]

# the rocket volleys of Act I (Ian: "add the rocket volleys from act 1"): the Prince's guard's two October volleys as they are
# in scene-ep01-v1 (a launch boom, the falling whistle, the burst), and shell bursts from BigSoundBank 0831 (CC0) held under
# 1.2 kHz, the thump without the crackle, as Ian asked for in I.1
V1 = dec('/tmp/rk/v1.mp3'); FW = dec('/tmp/rk/fw0831.mp3')
VOLLEY = [(335.55, 339.05, 3.05), (339.1, 342.3, 2.5)]          # (from, to, where the burst falls)
import scipy.signal as sg
LP = sg.butter(4, 1200, 'low', fs=SR, output='sos')
BURST = [sg.sosfilt(LP, FW[int(a * SR): int((a + 1.6) * SR)], axis=0) for a in (41.15, 43.5, 44.65)]
def volley(t_burst, k):
    a, b, bt = VOLLEY[k % 2]; y = V1[int(a * SR): int(b * SR)].copy(); f = int(0.08 * SR)
    y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]
    place('rocket', y, t_burst - bt, 1.0, 0.0)
    for j, dt in enumerate((1.1, 1.9)):
        z = BURST[(k + j) % 3].copy(); z[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))[:, None]; place('rocket', z, t_burst + dt, 0.55 - 0.15 * j, 0.5 * (-1) ** (j + k))
TOTAL = 400; L = int(TOTAL * SR)
mix = {k: np.zeros((L, 2)) for k in ('strings', 'blade', 'rocket')}
CORPS = DR.Line(TOTAL)
SEC = []
SOLO = []                                            # corps-only stretches, lifted in the mix so the corps shines
def mark(n, t): SEC.append((round(t, 1), n))
def place(track, y, t, g=1.0, pan=0.0):
    i = int(max(0, t) * SR); j = min(L, i + len(y)); l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    mix[track][i:j, 0] += y[:j - i, 0] * l * g; mix[track][i:j, 1] += y[:j - i, 1] * r * g
def master(b0, n, t0, g=1.0, fi=0.03, fo=0.06, tail=0.0):
    y = M[int(b0 * BAR * SR): int(((b0 + n) * BAR + fo + tail) * SR)].copy()
    a = int(fi * SR); y[:a] *= np.linspace(0, 1, a)[:, None]; b = int((fo + tail) * SR); y[-b:] *= np.linspace(1, 0, b)[:, None]
    place('strings', y, t0, g)
def crash(t, v=0.6): CORPS.hit(t, DR.norm(CRASH[int(t * 7) % len(CRASH)]) * v, 'cap')
def feature(t0):
    SOLO.append((t0, t0 + 16 * BAR))
    """the corps takes a solo: Capulet alone, Tybalt's tenor sweeps against Lady Montague's bass drum, then everyone"""
    for b in range(4):                                  # Capulet: 16ths, accents on the offbeats, a roll to the bar line
        for k in range(16):
            acc = k % 4 == 2 or k % 8 == 7
            if b == 3 and k >= 12: break
            CORPS.hit(t0 + b * BAR + k * BEAT / 4, DR.capulet(0.9 if acc else 0.45), 'cap')
    CORPS.roll(t0 + 3 * BAR + 3 * BEAT, BEAT, 'cap', 0.5, 1.0)
    for b in range(4):                                  # tenors sweep high to low; the bass drum answers on the beats
        tb = t0 + (4 + b) * BAR
        for k in range(12): CORPS.hit(tb + k * BEAT / 4, DR.tenor(k % 3 if b % 2 == 0 else 2 - k % 3, 0.8), 'ten')
        for k in (0, 1.5, 2, 3, 3.5): CORPS.hit(tb + k * BEAT, DR.bass(0.95), 'bd')
    DR.cadence(CORPS, t0 + 8 * BAR, BPM, 8, dyn=lambda b: 0.9 + 0.012 * b, roll_end=True)
    crash(t0 + 8 * BAR, 0.7); crash(t0 + 12 * BAR, 0.6)
t = 0.0
mark('the dark strings: C minor, the low drum', t)
master(0, 20, t, fi=0.02); DR.cadence(CORPS, t + 12 * BAR, BPM, 8, dyn=lambda b: 0.25 + 0.04 * b, roll_end=True); t += 20 * BAR
mark('the drum corps alone: the first cadence', t)
DR.cadence(CORPS, t, BPM, 8, dyn=lambda b: 0.75 + 0.02 * b, roll_end=True); crash(t, 0.5); SOLO.append((t, t + 8 * BAR)); t += 8 * BAR
mark('the dark strings again, the corps marching under them', t)
master(4, 16, t); DR.cadence(CORPS, t, BPM, 16, dyn=lambda b: 0.5 + 0.01 * b, roll_end=True); t += 16 * BAR
mark('thunder and timpani; the gallop, a whole step up', t)
master(20, 17, t); DR.cadence(CORPS, t + BAR, BPM, 16, dyn=lambda b: 0.75 + 0.01 * b, roll_end=True); crash(t + BAR, 0.6)
for k, b in enumerate((1, 5, 9, 11, 13, 15, 16)): clash(t + b * BAR, k, 'Dm', 0.9)
t += 17 * BAR
mark('Capulet and Paris trading', t)
DR.trade(CORPS, t, BPM, 8); crash(t + 8 * BAR - 0.02, 0.5); SOLO.append((t, t + 8 * BAR))
for k, b in enumerate(range(1, 8, 2)): clash(t + b * BAR + 3.5 * BEAT, k + 2, 'Dm', 0.8)
t += 8 * BAR
mark('the climb: the strings build, the corps rising', t)
master(37, 15, t); DR.cadence(CORPS, t, BPM, 15, dyn=lambda b: 0.55 + 0.03 * b, roll_end=True)
for k, b in enumerate((1, 3, 5, 7, 9, 11, 12, 13, 14)): clash(t + b * BAR, k + 4, 'Dm', 0.75 + 0.03 * k)
t += 15 * BAR
mark('the drum corps feature: Capulet alone, the tenors and the bass drum, then everyone', t)
feature(t); t += 16 * BAR
mark('the dark strings, quiet: only rim taps', t)
master(4, 16, t, 0.9)
for b in range(16):
    for q in (0, 2.5): CORPS.hit(t + b * BAR + q * BEAT, DR.norm(DR.CAP['click'][0]) * 0.3, 'cap')
t += 16 * BAR
mark('thunder again; the gallop with swords', t)
master(20, 17, t); DR.cadence(CORPS, t + BAR, BPM, 16, dyn=lambda b: 0.85 + 0.008 * b, roll_end=True); crash(t + BAR, 0.7)
cl = ['fx-blade-1', 'fx-blade-3', 'fx-blade-5', 'fx-blade-7', 'fx-blade-r1', 'fx-blade-r2', 'fx-blade-2', 'fx-blade-4']
for k, b in enumerate(range(2, 17, 2)): clash(t + b * BAR, k, 'Dm', 1.0)
t += 17 * BAR
mark('the corps trading again, the tenors answering', t)
DR.trade(CORPS, t, BPM, 8); SOLO.append((t, t + 8 * BAR))
for b in range(1, 8, 2):
    for k in range(6): CORPS.hit(t + b * BAR + 2 * BEAT + k * BEAT / 3, DR.tenor(k // 2, 0.85), 'ten')
t += 8 * BAR
mark('the climb again, everything', t)
master(37, 15, t); DR.cadence(CORPS, t, BPM, 15, dyn=lambda b: 0.8 + 0.013 * b, roll_end=True); crash(t, 0.6); crash(t + 8 * BAR, 0.6)
for k, b in enumerate((1, 3, 5, 7, 9, 10, 11, 12, 13, 14)): clash(t + b * BAR, k + 1, 'Dm', 0.85 + 0.02 * k)
t += 15 * BAR
mark('the drum corps feature again', t)
feature(t); t += 16 * BAR
mark('the last gallop: all in', t)
master(21, 16, t); DR.cadence(CORPS, t, BPM, 16, dyn=lambda b: 1.0, roll_end=True); crash(t, 0.8); crash(t + 8 * BAR, 0.7); crash(t + 16 * BAR, 0.8)
for k, b in enumerate((2, 4, 6, 8, 10, 12, 14, 15)): clash(t + b * BAR, k + 3, 'Dm', 0.95)
t += 16 * BAR
mark('the dark strings to the end', t)
master(52, 6, t, fo=0.5, tail=3.0)
for k in range(3): CORPS.hit(t + k * 2 * BAR, DR.bass(0.6 - 0.15 * k), 'bd')
T_END = t + 6 * BAR + 3.8
for k, (a, n) in enumerate(((0, 'thunder and timpani'), (0, 'the drum corps feature:'), (0, 'thunder again'), (0, 'the drum corps feature again'), (0, 'the last gallop'), (0, 'the dark strings to the end'))):
    volley(next(t0 for t0, m in SEC if m.startswith(n)), k)
# mix
act = lambda x: np.sqrt(np.mean(x[np.abs(x).max(1) > 1e-4] ** 2))
strings = mix['strings'] / act(mix['strings']) * 10 ** (-19 / 20)
corps = CORPS.out[:L] / act(CORPS.out[:L]) * 10 ** (-20 / 20)
rockets = mix['rocket'] / max(act(mix['rocket']), 1e-9) * 10 ** (-19 / 20)
blades = mix['blade'] / max(act(mix['blade']), 1e-9) * 10 ** (-6 / 20)
out = strings + inside(corps, wet=0.3, dry=0.85)[:L] + inside(blades, wet=0.75, dry=0.85)[:L] + inside(rockets, wet=0.25, dry=0.9)[:L]
out = out[:int(T_END * SR)]; fo = int(3 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out *= 10 ** (-15.5 / 20) / np.sqrt(np.mean(out ** 2))
env = np.ones(len(out)); r = int(0.3 * SR)
for a, b in SOLO:
    a, b = int(a * SR), min(len(out), int(b * SR)); env[a:b] = 10 ** (3.5 / 20); env[a - r:a] = np.linspace(1, 10 ** (3.5 / 20), r); env[b:b + r] = np.linspace(10 ** (3.5 / 20), 1, len(env[b:b + r]))
out *= env[:, None]
OUT = sys.argv[1]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'alimiter=limit=0.86:level=disabled', '-ar', '44100',
                *(['-c:a', 'flac'] if OUT.endswith('.flac') else ['-c:a', 'libmp3lame', '-b:a', '192k']), OUT], input=out.astype(np.float32).tobytes(), check=True)
json.dump(SEC, open('/tmp/zi/ff-sections.json', 'w'))
print('length', round(T_END, 1)); [print(' ', '%d:%04.1f' % (s // 60, s % 60), n) for s, n in SEC]
