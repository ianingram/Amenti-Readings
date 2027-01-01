# R&J II.2 · 31 Dec 2026 · v9 over v8 (Ian: "at some point Juliet's song should start to play as we exit the scene…
#   after she goes inside and comes back the score should be heard below the lines… the band is practising… on a
#   rooftop, in a rooftop garden, very comfortable… this is dawn"; then "no harp in the band").
#   From Juliet's return ("Enter Juliet above", 727.4 s) to the end of the scene, a small band on a neighbouring roof
#   practises In the Garden (C. Austin Miles, 1912, public domain; the hymn's own four parts from the Timeless Truths
#   MusicXML) — NO HARP: the harp is Juliet's alone. The rooftop band, all VSCO 2 CE (CC0):
#   · a fiddle (solo violin, arco) on the tune;
#   · a lute — the inner voices and bass broken in the 6/8 lilt, plucked (solo violin pizzicato above G3, cello pizzicato below);
#   · a viol (cello section, held, soft) on the bass line;
#   · a frame drum (conga, low-passed, soft) on beats 1 and 4, only when they play through.
#   Practising: the verse from the top, broken off and tried again; the refrain, stopped partway; the lute alone working out
#   the refrain's chords, then the verse with the drum; the fiddle alone on the end of the refrain near "'Tis almost morning";
#   and, as Romeo leaves, the refrain played right through, rising as the scene ends.
#   Open air across the roofs: high-cut by distance (3 kHz), slaps off tiles and walls, an open tail, off to the right;
#   under the lovers (−17 dB), ducked under their words, up to −8 dB once Romeo has gone. Nothing before 720 s changes.
#   31 Dec, v10 (Ian: "add the tail"): as Romeo leaves the band plays the song through — the verse under his last lines,
#   the refrain alone after his exit, a final rolled A-flat chord — so the scene now runs on ~24 s past its old end, the band's
#   and the rooftop pictures' own time. Nothing before the last run changes.
#   usage: ep07-rooftop-band.py v8.mp3 vsco_dir score.xml out.wav
import sys, re, glob, subprocess, numpy as np, scipy.signal as sg, soundfile as sf, xml.etree.ElementTree as ET
V, VS, XML, OUT = sys.argv[1:5]; SR = 44100; S = lambda t: int(round(t * SR))
BPM = 92.0; E8 = 4 * 60 / BPM / 6; BAR = 6 * E8                     # 6/8, a dotted quarter = 46; one bar = 2.6087 s
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
# ---- the hymn's four parts
notes = []
for part in ET.parse(XML).getroot().findall('part'):
    ms = 0
    for m in part.findall('measure'):
        t = ms; last = t; mx = 0
        for el in m:
            if el.tag == 'backup': t -= int(el.findtext('duration'))
            elif el.tag == 'forward': t += int(el.findtext('duration'))
            elif el.tag == 'note':
                d = int(el.findtext('duration') or 0); ch = el.find('chord') is not None; on = last if ch else t
                p = el.find('pitch'); ties = [x.get('type') for x in el.findall('tie')]
                if p is not None:
                    mi = 12 * (int(p.findtext('octave')) + 1) + STEP[p.findtext('step')] + int(float(p.findtext('alter') or 0))
                    notes.append(dict(part=part.get('id'), on=on / 128, dur=d / 128, midi=mi, tie=ties))
                if not ch: last = t; t += d
                mx = max(mx, t - ms)
        ms += mx
notes.sort(key=lambda n: (n['part'], n['midi'], n['on'])); mg = []
for n in notes:
    if mg and 'stop' in n['tie'] and mg[-1]['part'] == n['part'] and mg[-1]['midi'] == n['midi'] and abs(mg[-1]['on'] + mg[-1]['dur'] - n['on']) < 1e-6:
        mg[-1]['dur'] += n['dur']; continue
    mg.append(dict(n))
notes = mg; END = max(n['on'] + n['dur'] for n in notes)
LEAD = .3; TE = lambda e: LEAD + e * E8                            # eighth 0 = the pickup; bar k (0-based) starts at eighth 1 + 6k
BT0 = lambda k: TE(1 + 6 * k)
def top(part):                                                      # the top line of a part, one note per onset
    on = {}
    for n in notes:
        if n['part'] == part and (n['on'] not in on or n['midi'] > on[n['on']]['midi']): on[n['on']] = n
    return sorted(on.values(), key=lambda n: n['on'])
def bottom(part):
    on = {}
    for n in notes:
        if n['part'] == part and (n['on'] not in on or n['midi'] < on[n['on']]['midi']): on[n['on']] = n
    return sorted(on.values(), key=lambda n: n['on'])
SOP, BASS = top('P1'), bottom('P2')
def sounding(e):                                                    # alto, tenor, bass sounding at eighth e
    return sorted({n['midi'] for n in notes if n['on'] <= e + 1e-6 < n['on'] + n['dur'] and not (n['part'] == 'P1' and n in SOP)})
# ---- samples
NM = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def bank(pat, rx):
    b = {}
    for f in glob.glob(VS + pat):
        m = re.search(rx, f.split('/')[-1])
        if m: b.setdefault(12 * (int(m.group(2)) + 1) + NM[m.group(1)], []).append(f)
    return b
cache = {}
def load(f):
    if f not in cache:
        y, sr = sf.read(f, dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
        if sr != SR: y = sg.resample_poly(y, SR, sr).astype(np.float32)
        cache[f] = y / (np.abs(y).max() + 1e-9)
    return cache[f]
rng = np.random.default_rng(1597)
def note(b, n, dur, g, rel=.15, atk=.02, ring=0.):
    k = min(b, key=lambda x: abs(x - n)); y = load(b[k][rng.integers(len(b[k]))]); r = 2 ** ((n - k) / 12)
    if abs(r - 1) > 1e-3: y = sg.resample_poly(y, 1000, int(round(1000 * r))).astype(np.float32)
    L = S(dur + rel + ring); y = np.pad(y, (0, max(0, L - len(y))))[:L].copy()
    a = S(atk); y[:a] *= np.linspace(0, 1, a); f = S(rel); y[-f:] *= np.linspace(1, 0, f) ** 2
    return y * g
FID = bank('Strings/Solo Violin/Arco Vib/*.wav', r'_([A-G]#?)(\d)_p\.wav')
VPZ = bank('Strings/Solo Violin/Pizz/*.wav', r'_([A-G]#?)(\d)_p_RR')
CPZ = bank('Strings/Cello Section/pizzT/*.wav', r'_([A-G]#?)(\d)_v1_RR')
VIOL = bank('Strings/Cello Section/susvib/*.wav', r'_([A-G]#?)(\d)_v1_')
CONGA = [load(f) for f in sorted(glob.glob(VS + 'Percussion/Conga-HitN_v1_rr*_Sum.wav'))]
TAP = [load(f) for f in sorted(glob.glob(VS + 'Percussion/Conga-Tap1_v1_rr*_Sum.wav'))]
LEN = S(TE(END) + 8)
stems = {k: np.zeros(LEN, np.float32) for k in ('fid', 'lute', 'viol', 'drum')}
def put(k, y, t):
    i = S(t); n = min(len(y), LEN - i); stems[k][i:i + n] += y[:n]
# fiddle: the tune, small timing and level changes so it breathes
for n in SOP:
    put('fid', note(FID, n['midi'], n['dur'] * E8 * .97, .42 * (1 + rng.uniform(-.08, .08)), rel=.18, atk=.035), TE(n['on']) + rng.uniform(0, .015))
# lute: on each dotted quarter, the bass, then the chord tones broken upward on the next two eighths
for e in np.arange(0, END, 3):
    ch = sounding(e) or sounding(e + 1)
    if not ch: continue
    lo, up = ch[0], ch[1:] or ch
    pz = lambda m: VPZ if m >= 55 else CPZ
    put('lute', note(pz(lo), lo, 2 * E8, .5, rel=.25, atk=.003, ring=.4), TE(e) + rng.uniform(0, .01))
    for j, m in enumerate(up[:2]):
        put('lute', note(pz(m), m, E8, .34, rel=.2, atk=.003, ring=.3), TE(e + 1 + j) + rng.uniform(0, .012))
    if len(up) > 2: put('lute', note(pz(up[2]), up[2], E8, .26, rel=.2, atk=.003, ring=.3), TE(e + 2) + .03)
# the last chord: the lute rolls A-flat and lets it ring, the viol holds the low A-flat, the fiddle's last note rings on
t_last = TE(max(n['on'] for n in BASS))
for j, m in enumerate([44, 51, 56, 60, 63, 68]):
    put('lute', note(VPZ if m >= 55 else CPZ, m, 2.5, .42 if m != 68 else .5, rel=1.2, atk=.003, ring=1.5), t_last + .02 + j * .06)
put('viol', note(VIOL, 32 + 12, 4.0, .22, rel=1.5, atk=.15), t_last)
# viol: the bass line held, soft
for n in BASS:
    put('viol', note(VIOL, n['midi'], n['dur'] * E8, .2, rel=.35, atk=.12), TE(n['on']))
# frame drum: 1 and 4 of every bar
for k in range(16):
    put('drum', CONGA[k % len(CONGA)] * .5, BT0(k)); put('drum', TAP[k % len(TAP)] * .3, BT0(k) + 3 * E8)
    if k % 2: put('drum', TAP[(k + 1) % len(TAP)] * .18, BT0(k) + 5 * E8)
stems['drum'] = sg.sosfilt(sg.butter(2, 1500, 'low', fs=SR, output='sos'), stems['drum']).astype(np.float32)
MIXW = dict(fid=1.0, lute=1.0, viol=.8, drum=.7)
# ---- practising: (scene time, first bar, last bar, which players, fade at the end in s); bars 0-7 verse, 8-15 refrain
ALL = ('fid', 'lute', 'viol'); DRUM = ALL + ('drum',)
PLAN = [(728.5, 0, 4.4, ALL, .25),             # from the top; they break off
        (745.0, 0, 8.0, ALL, 1.0),             # and again, the verse through
        (781.0, 8, 12.5, ALL, .3),             # the refrain; stopped partway
        (812.0, 8, 11.0, ('lute',), .6),       # the lute alone, working out the refrain's chords
        (825.0, 0, 8.0, DRUM, 1.2),            # the verse with the drum
        (857.0, 12, 16.0, ('fid',), 1.8),      # the fiddle alone, the end of the refrain, near "'Tis almost morning"
        (897.2, 0, 16.0, DRUM, 3.5)]           # the song through as Romeo leaves: the verse under him, the refrain alone, the last chord
END_AT = 946.0                                  # the scene's new end (the old end was 921.8)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); N0 = len(x)
x = np.vstack([x, np.zeros((max(0, S(END_AT) - N0), 2), np.float32)]); N = len(x)
lay = np.zeros(N, np.float32)
for t0, b0, b1, who, fo in PLAN:
    a = S(BT0(b0) - E8 - .05) if b0 in (0, 8) else S(BT0(b0)); b = S(min(BT0(b1) if b1 < 16 else TE(END) + 5.5, LEN / SR))
    seg = sum(stems[k][a:b] * MIXW[k] for k in who).copy(); f = S(.03); seg[:f] *= np.linspace(0, 1, f)
    k = S(fo); seg[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    i = S(t0); n = min(len(seg), N - i); lay[i:i + n] += seg[:n]
zf = lambda sos, y: sg.sosfiltfilt(sos, y, axis=0).astype(np.float32)
y = zf(sg.butter(2, [140, 3000], 'band', fs=SR, output='sos'), lay)
o = y * .6
for d, g in ((.062, .22), (.097, .16), (.141, .12), (.188, .08)): k = S(d); o[k:] += y[:-k] * g
n = S(1.1); r = np.random.default_rng(21); ir = r.standard_normal(n) * np.exp(-np.arange(n) / (n / 5)); ir /= np.sqrt((ir ** 2).sum())
o = (o + sg.oaconvolve(y, ir)[:N] * .35).astype(np.float32)
pan = .45; st = np.stack([o * np.sqrt((1 - pan) / 2), o * np.sqrt((1 + pan) / 2)], 1) * 1.41
sp = zf(sg.butter(2, [300, 3000], 'band', fs=SR, output='sos'), x.mean(1)); w = S(.05)
e = np.sqrt(np.convolve(sp ** 2, np.ones(w) / w, 'same')); e = np.convolve(e, np.ones(S(.25)) / S(.25), 'same')
talk = np.clip((20 * np.log10(e + 1e-9) + 46) / 10, 0, 1)
tt = np.arange(N) / SR
gdb = np.interp(tt, [0, 727.0, 731.0, 914.5, 917.5, N / SR], [-60, -60, -17, -17, -2.5, -2.5]) - 6 * talk
vref = float(np.sqrt(np.mean(x[S(729):S(900)] ** 2)))
act = np.abs(st[S(729):S(900)]).max(1) > 1e-4                       # level the band by when it is playing
mref = float(np.sqrt(np.mean(st[S(729):S(900)][act] ** 2)) + 1e-9)
out = x + st * (vref / mref * 10 ** (gdb / 20))[:, None]
endf = S(1.2); out[-endf:] = x[-endf:] + (out[-endf:] - x[-endf:]) * np.linspace(1, 0, endf)[:, None]
win = out[S(720):]; pk = np.abs(win).max()
if pk > .985:
    over = np.abs(win) > .985; win[over] = np.sign(win[over]) * (.985 + (np.abs(win[over]) - .985) * .2)
print('peak %.3f | changed before 720 s: %.2e | length %.2f s (was %.2f)' % (pk, float(np.abs(out[:S(720)] - x[:S(720)]).max()), N / SR, N0 / SR))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
