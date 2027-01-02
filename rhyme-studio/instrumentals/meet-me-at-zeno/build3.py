# Meet Me at Zeno — instrumental v3 (Ian, 2 Jan 2027: "it wanders and has no real center… I don't recognize it as Meet Me
#   at Zeno"). Rebuilt as the song itself, bar for bar, from its own lossless stems (masters/meet-me-at-zeno-band-v1 and
#   -effects-v1: the chords, the rain and thunder, Romeo's 12-string and guitar solos, the Latin choir, the strings, the drum
#   pickup, the bell, the boys' choir), with only the voices taken out and their tune given to one clear lead each:
#   solo violin for Juliet, cello for Romeo (VSCO 2 CE, CC0), placed on the singers' own timing.
#   · the tune is read from the dry voices stem: pitch smoothed, cut into notes at each sung syllable, each note held at the
#     middle of its pitch, folded into its phrase's octave and snapped to A minor, so the lead plays a steady line and not
#     the voice's wobble;
#   · the song runs to bar 79; then Juliet's verse and the guitar solo come round once more (bars 10–26: violin with the
#     flute doubling an octave up), and the song's own ending follows (Juliet alone, the flourish, the bell, the boys' choir);
#   · v3b: each note set on a tone of the chord under it; the cello samples' octave corrected
#   · v5: a guitar duet before the ending, Romeo's 12-string (his own solos from the song) and Juliet's 6-string
#   · the lead sits clearly above the band (about 2 dB over where the voices sat), in a small church room.
#   usage: build3.py stems_dir out.wav     (stems_dir holds band.flac, effects.flac, voices.flac)
import sys, json, glob, re, numpy as np, soundfile as sf, librosa, scipy.signal as sg
D, OUT = sys.argv[1:3]; SR = 44100
S = json.load(open('/home/claude/Amenti-Readings/rhyme-studio/song-two/song.json')); B = 60 / float(S['bpm']); BAR = 4 * B
band, _ = sf.read(f'{D}/band.flac', dtype='float32'); eff, _ = sf.read(f'{D}/effects.flac', dtype='float32')
vox, _ = sf.read(f'{D}/voices.flac', dtype='float32'); bed = (band + eff) * 1.19; N = len(bed)
# ---- 1 · the tune, from the dry voices
sr2 = 22050; v = librosa.resample(vox.mean(1), orig_sr=SR, target_sr=sr2); hop = 256
f0, vf, _ = librosa.pyin(v, fmin=70, fmax=900, sr=sr2, frame_length=1024, hop_length=hop)
tf = librosa.frames_to_time(np.arange(len(f0)), sr=sr2, hop_length=hop)
mid = np.where(vf, librosa.hz_to_midi(np.nan_to_num(f0, nan=1.0)), np.nan)
sm = mid.copy()
for i in range(len(mid)):
    w = mid[max(0, i - 3):i + 4]; w = w[~np.isnan(w)]
    if not np.isnan(mid[i]) and len(w) >= 3: sm[i] = np.median(w)
on = librosa.onset.onset_detect(y=v, sr=sr2, hop_length=hop, units='time', backtrack=True, delta=.05)
SCALE = {9, 11, 0, 2, 4, 5, 7, 8}
def snap(m):
    r = int(round(m)); c = [r + d for d in range(-2, 3) if (r + d) % 12 in SCALE]; return min(c, key=lambda x: abs(x - m))
who = []
for c in S['clips']:
    if c['who'] in 'JR' and c.get('len') and c['id'] != 'J-12':
        t0 = c['beat'] * B - c.get('anchor', 0); who.append((t0, t0 + c['len'] + .05, c['who']))
def whose(t):
    for a, b_, w in who:
        if a - .05 <= t <= b_: return w
    return None
# segments between onsets (and voicing starts), each one note
starts = sorted(set([round(x, 3) for x in on] + [round(tf[i], 3) for i in range(1, len(vf)) if vf[i] and not vf[i - 1]]))
notes = []
for k, s0 in enumerate(starts):
    s1 = starts[k + 1] if k + 1 < len(starts) else tf[-1]
    idx = np.where((tf >= s0) & (tf < s1) & ~np.isnan(sm))[0]
    if len(idx) * hop / sr2 < .07: continue
    a, b_ = idx[0], idx[-1]; core = idx[(idx >= a + (b_ - a) * .2) & (idx <= a + (b_ - a) * .8)]
    m = float(np.median(sm[core if len(core) else idx])); w = whose(tf[a])
    if w is None: continue
    notes.append([float(tf[a]), float(tf[b_] + hop / sr2), snap(m), w])
# octaves: the tracker jumps octaves on half-spoken syllables; fold each note into the octave of its neighbours
for w in 'JR':
    idx = [i for i, n in enumerate(notes) if n[3] == w]
    for kk, i in enumerate(idx):
        loc = np.median([notes[j][2] for j in idx[max(0, kk - 8):kk + 9]])
        while notes[i][2] - loc > 6: notes[i][2] -= 12
        while loc - notes[i][2] > 6: notes[i][2] += 12
# harmony: every note onto a tone of the chord under it (the song's own chord chart), so the lead never rubs the band
# (v3b, Ian: "the violins seem off" — the scale-snapped notes of the half-spoken lines clashed with the chords)
TONES = {'Am': (9, 0, 4), 'Dm': (2, 5, 9), 'E': (4, 8, 11), 'C': (0, 4, 7), 'F': (5, 9, 0), 'G': (7, 11, 2), 'E7': (4, 8, 11, 2)}
CHS = S['chords']
for n in notes:
    ch = CHS[min(len(CHS) - 1, int(n[0] / BAR))]
    if ch not in TONES: continue
    m = n[2]; n[2] = min((m + d for d in range(-6, 7) if (m + d) % 12 in TONES[ch]), key=lambda c: (abs(c - m), c))
# very short blips join the note before them
nn = []
for n in notes:
    if nn and n[1] - n[0] < .1 and nn[-1][3] == n[3] and n[0] - nn[-1][1] < .05: nn[-1][1] = n[1]
    else: nn.append(n)
notes = nn
# tidy: merge tiny same-pitch repeats, legato inside a phrase
out = []
for n in notes:
    if out and out[-1][3] == n[3] and out[-1][2] == n[2] and n[0] - out[-1][1] < .06: out[-1][1] = n[1]
    else: out.append(n)
for i, n in enumerate(out):
    if i + 1 < len(out) and out[i + 1][3] == n[3] and out[i + 1][0] - n[1] < .28: n[1] = out[i + 1][0] + .03
for w in 'JR':
    ms = [n[2] for n in out if n[3] == w]; print(w, len(ms), 'notes, median', np.median(ms), 'range', min(ms), max(ms))
json.dump(out, open('/tmp/mz/tune.json', 'w'))
# ---- 2 · instruments (VSCO 2 CE)
V = '/tmp/vsco'; NOTE = re.compile(r'_([A-G]#?b?)(-?\d)')
def bank(p): return [f for f in sorted(glob.glob(p)) if NOTE.search(f.split('/')[-1])]
VN = [f for f in bank(f'{V}/Strings/Solo Violin/Arco Vib/*.wav') if f.endswith('_p.wav')] or bank(f'{V}/Strings/Solo Violin/Arco Vib/*.wav')
VC = bank(f'{V}/Strings/Cello Section/susvib/*.wav'); FL = bank(f'{V}/Woodwinds/Flute/susvib/*.wav')
def nm(f):
    m = NOTE.search(f.split('/')[-1]); k = librosa.note_to_midi(m.group(1) + m.group(2))
    return k + 12 if '/Cello Section/' in f else k                              # VSCO's cello section files sound an octave above their names (measured)
def load(f):
    x, sr = sf.read(f, dtype='float32', always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)
    if sr != SR: x = librosa.resample(x.T, orig_sr=sr, target_sr=SR).T
    i = int(np.argmax(np.abs(x).max(1) > .02 * np.abs(x).max())); return x[max(0, i - 60):]
SC = {}
def note(bl, m, dur, att=.05, rel=.3):
    if (id(bl), m) not in SC:
        f = min(bl, key=lambda g: abs(nm(g) - m)); x = load(f); sh = m - nm(f)
        if sh: x = librosa.resample(x.T, orig_sr=SR * 2 ** (sh / 12), target_sr=SR).T
        SC[(id(bl), m)] = x / (np.sqrt(np.mean(x[:int(.8 * SR)] ** 2)) + 1e-9)
    x = SC[(id(bl), m)]; n = min(len(x), int((dur + rel) * SR)); y = x[:n].copy()
    a = int(att * SR); y[:a] *= np.linspace(0, 1, a)[:, None]; r = min(n, int(rel * SR)); y[-r:] *= np.linspace(1, 0, r)[:, None] ** 1.5
    return y
rng = np.random.default_rng(8)
def lead(buf, ns, bl, lo, pan, g=1.0, shift=0, tmap=lambda t: t):
    for t0, t1, m, w in ns:
        mm = m + shift
        while mm < lo: mm += 12
        y = note(bl, mm, max(.12, t1 - t0)) * g * (1 + rng.normal(0, .04)); i = int(tmap(t0) * SR); j = min(len(buf), i + len(y))
        if i < 0 or i >= len(buf): continue
        buf[i:j, 0] += y[:j - i, 0] * np.sqrt((1 - pan) / 2); buf[i:j, 1] += y[:j - i, 1] * np.sqrt((1 + pan) / 2)
# ---- 3 · the form: the song to bar 79, Juliet's verse and the guitar solo again (bars 10-26), then (v5, Ian: "lengthen this
# with a guitar duet at the end by Romeo and Juliet… since Romeo has the 12-string we can give Juliet the 6") 24 bars of
# the two guitars over the band's chords alone, then the song's ending
cut1 = int(79 * BAR * SR); r0, r1 = int(10 * BAR * SR), int(26 * BAR * SR); RL = r1 - r0
d0 = int(26 * BAR * SR); DB = 24; DL = int(DB * BAR * SR)                        # the duet's bed: band stem bars 26-50 (Am Dm Am E)
TOT = N + RL + DL + SR * 2
bedx = np.zeros((TOT, 2), np.float32); xf = int(.03 * SR)
bedx[:cut1] = bed[:cut1]; bedx[cut1:cut1 + RL] = bed[r0:r1]
dstart = cut1 + RL
dbed = band[d0:d0 + DL] * 1.19 * 10 ** (-2 / 20)
dbed[:int(.8 * SR)] *= np.linspace(0, 1, int(.8 * SR))[:, None] ** .5
bedx[dstart:dstart + DL] = dbed
bedx[dstart + DL:dstart + DL + N - cut1] = bed[cut1:]
for p_ in (cut1, dstart, dstart + DL):                                           # short crossfades at the bar-line joins
    bedx[p_ - xf:p_ + xf] *= np.concatenate([np.linspace(1, .7, xf), np.linspace(.7, 1, xf)])[:, None]
VN_lo, VC_lo = 55, 43
ld = np.zeros_like(bedx)
Jsh = 12 if np.median([n[2] for n in out if n[3] == 'J']) < 60 else 0
main = [n for n in out if n[0] < 79 * BAR]; tail = [n for n in out if n[0] >= 79 * BAR]
lead(ld, [n for n in main if n[3] == 'J'], VN, VN_lo, -.12, 1.0, Jsh)
lead(ld, [n for n in main if n[3] == 'R'], VC, VC_lo, .12, 1.05)
rep = [n for n in out if 10 * BAR - .3 <= n[0] < 26 * BAR]
sh = lambda t: t - 10 * BAR + 79 * BAR
lead(ld, [n for n in rep if n[3] == 'J'], VN, VN_lo, -.12, 1.0, Jsh, sh)
lead(ld, [n for n in rep if n[3] == 'J'], FL, 62, .2, .45, Jsh + 12, sh)
lead(ld, [n for n in tail], VN, VN_lo, -.12, 1.0, Jsh, lambda t: t + (RL + DL) / SR)
# ---- 4 · the duet. Romeo: his own 12-string solos from the song, exactly as recorded, each on a bar of the chord cycle it
# was played on. Juliet: the 6-string (FreePats Spanish classical guitar, CC0, as III.1's flamenco), answering with the
# tune of her own lines, then picking the chords under his long 12-string solo and singing her last line on the strings.
import subprocess, importlib.util
VX = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '/tmp/zi/voices-86477b8d.mp3', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                  capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
CL = {c['id']: c for c in S['clips']}
def clip(cid): c = CL[cid]; return VX[int(c['at'] * SR):int((c['at'] + c['len']) * SR)].copy(), c.get('anchor', 0)
gt = np.zeros_like(bedx)                                                         # Romeo's 12-string (left of centre)
# how loud his solos sat in the song: effects stem vs the clip, over solo-a
sa, _ = clip('solo-a'); t_sa = CL['solo-a']['beat'] * B
ref_e = float(np.sqrt(np.mean(eff[int(t_sa * SR):int((t_sa + 5) * SR)] ** 2))); ref_c = float(np.sqrt(np.mean(sa[:int(5 * SR)] ** 2)))
gR = 1.19 * ref_e / (ref_c + 1e-9) * 10 ** (2 / 20)
def put(buf, y, t, g, pan):
    i = int(t * SR); j = min(len(buf), i + len(y))
    buf[i:j, 0] += y[:j - i, 0] * g * np.sqrt((1 - pan) / 2); buf[i:j, 1] += y[:j - i, 1] * g * np.sqrt((1 + pan) / 2)
D0 = dstart / SR; bt = lambda d: D0 + d * BAR
for cid, d in (('solo-a', 0), ('solo-b', 2), ('solo-c', 8), ('solo-d', 10)):
    y, an = clip(cid); put(gt, y, bt(d) - an, gR, -.3)
y, an = clip('s-12string'); n_keep = int((8 * BAR + .4) * SR); y = y[:n_keep]; y[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))[:, None]
put(gt, y, bt(16) - an, gR, -.3)
spec = importlib.util.spec_from_file_location('fl', '/home/claude/Amenti-Readings/romeo-and-juliet/sound/ep12-flamenco.py')
fl = importlib.util.module_from_spec(spec); spec.loader.exec_module(fl); fl.load('/tmp/fpg/SpanishClassicalGuitar-SFZ-20190618/samples')
fl.SR = SR
six = np.zeros(TOT, np.float32)                                                  # Juliet's 6-string (right of centre)
def jphrase(src0, src1, d, gain=1.0):                                            # her sung tune between two song times, on the strings
    ns = [n for n in out if n[3] == 'J' and src0 <= n[0] < src1]
    if not ns: return
    for t0_, t1_, m, w in ns:
        mm = m + Jsh
        while mm > 79: mm -= 12
        fl.put(six, fl.note(int(mm), .8 * gain, dur=min(1.6, max(.2, t1_ - t0_ + .15))) * .5, bt(d) + (t0_ - ns[0][0]))
jphrase(22.9, 30.0, 6)                                                           # "Romeo, Romeo, wherefore art thou Romeo? Forswear…"
jphrase(39.0, 44.0, 14)                                                          # "Here still I wait, while the hour groweth late"
ARP = {'Am': [45, 52, 57, 60, 64, 60, 57, 52], 'Dm': [50, 57, 62, 65, 69, 65, 62, 57], 'E': [40, 47, 52, 56, 59, 56, 52, 47]}
CYC = ['Am', 'Dm', 'Am', 'E']
for d in range(16, 24):                                                          # picking the chords under his long solo
    ch = CYC[d % 4]
    for k, m in enumerate(ARP[ch]): fl.put(six, fl.note(m, .55 if k else .7, dur=BAR / 4) * .45, bt(d) + k * BAR / 8)
jphrase(44.0, 50.8, 20, .9)                                                      # "and the moon mounts the sky… to thee I would fly", over it
fl.rasg(six, bt(24) - .13, 'Am', .4)                                             # one strum together into the ending
six = fl.room(six, .2, 1.5)
sr6 = float(np.sqrt(np.mean(six[six != 0][:int(20 * SR)] ** 2))) + 1e-9; srR = float(np.sqrt(np.mean(gt[gt.any(1)] ** 2))) + 1e-9
six *= srR / sr6 * 10 ** (-1 / 20)
gt += np.stack([six * np.sqrt(.5 * (1 - .3)), six * np.sqrt(.5 * (1 + .3))], 1)
bedx += gt
print('duet %.1f–%.1f s' % (D0, D0 + DB * BAR))
# room: a small church, the lead a few paces away
n_ = int(1.6 * SR); ir = (rng.standard_normal(n_) * np.exp(-np.arange(n_) / (n_ / 6))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
ld = sg.sosfilt(sg.butter(2, 110, 'high', fs=SR, output='sos'), ld, axis=0)
ldw = np.stack([ld[:, c] * .8 + sg.oaconvolve(ld[:, c], ir)[:len(ld)] * .28 for c in (0, 1)], 1)
vref = float(np.sqrt(np.mean((vox * 1.19)[int(20 * SR):int(180 * SR)] ** 2)))
act = ldw[np.abs(ldw).max(1) > 1e-4]; lr = float(np.sqrt(np.mean(act ** 2)))
ldw *= vref / lr * 10 ** (2 / 20)
mix = bedx + ldw
pk = float(np.abs(mix).max())
ov = np.abs(mix) > .88; mix[ov] = np.sign(mix[ov]) * (.88 + np.tanh((np.abs(mix[ov]) - .88) / .12) * .1)   # round off the few hot peaks only
end = np.where(np.abs(mix).max(1) > 1e-4)[0][-1] + int(.5 * SR); mix = mix[:end]
print('length %.1f s, peak %.3f' % (len(mix) / SR, pk))
sf.write(OUT, mix, SR, subtype='FLOAT')
