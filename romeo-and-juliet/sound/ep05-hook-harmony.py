# R&J I.5 · the new hook (Ian, 23 Dec 2026) sung on the tune: A "She's my star-crossed lover, he's my star-crossed love"
# (lead alone) and B "Star-crossed love, star-crossed love" (lead, Iapetus above, Sadachbia below).
# (first version, same day: "the musicians' voices should harmonize")
# Each take of "Star-crossed lover, he's/she's my star-crossed lover" is cut into its ten syllables (word times by listening,
# two-syllable words split at their quietest point), and re-sung with WORLD (pyworld): every syllable's vowel is held for
# its note of the hook melody (L1/L2/L1/L4, the solo violin's tune, an octave or two down to the man's own range),
# consonants kept at their own speed, a short glide between notes and a light vibrato on the held ones. The lead sings
# the tune; Iapetus the nearest chord tone a third or more above it; Sadachbia the nearest chord tone a third or more below.
# Every rendering lasts exactly two bars (8 beats at 120 bpm), so the three land together on the beat.
import sys, json, re, numpy as np, soundfile as sf, pyworld as pw, librosa
sys.path.insert(0, '/tmp/party')
from faster_whisper import WhisperModel
CH = {'Am': (9, 1), 'F': (5, 0), 'C': (0, 0), 'G': (7, 0), 'E': (4, 0), 'Dm': (2, 1)}
H_CH = ['F', 'G', 'Am', 'Am', 'F', 'G', 'E', 'Am']
HA = [(72, 0, .5), (74, .5, .5), (77, 1, 1), (76, 2, .5), (74, 2.5, .5), (72, 3, 1), (71, 4, .5), (74, 4.5, .5), (79, 5, .5), (77, 5.5, .5), (74, 6, 2)]
HB1 = [(72, 0, 1), (74, 1, 1), (76, 2, 2), (76, 4, 1), (79, 5, 1), (81, 6, 2)]
HB2 = [(76, 0, 1), (74, 1, 1), (71, 2, 2), (72, 4, 1), (71, 5, 1), (69, 6, 2)]
LINES = {'A': (HA, ('F', 'G')), 'B1': (HB1, ('Am', 'Am')), 'B2': (HB2, ('E', 'Am'))}
BEAT = .5; SR = 24000; FP = 5.0
QA = json.load(open('/tmp/hk2/qa.json'))
wm = WhisperModel('small.en', compute_type='int8')
def chord_tones(c):
    r, mi = CH[c]; return {r % 12, (r + (3 if mi else 4)) % 12, (r + 7) % 12}
def harm(m, chord, up):
    tones = chord_tones(chord); d = 3
    while True:
        c = m + (d if up else -d)
        if c % 12 in tones: return c
        d += 1
def syllables(y):
    segs, _ = wm.transcribe(y.astype(np.float32) if SR == 16000 else librosa.resample(y, orig_sr=SR, target_sr=16000), word_timestamps=True)
    W = [(re.sub(r"[^a-z']", '', w.word.lower()), w.start, w.end) for s in segs for w in s.words]
    W = [w for w in W if w[0]]
    hop = int(.01 * SR); e = librosa.feature.rms(y=y, frame_length=4 * hop, hop_length=hop)[0]
    out = []
    for word, a, b in W:
        parts = [p for p in word.split('-') if p] if '-' in word else [word]
        n = sum(2 if p in ('lover', 'lovers', 'starcrossed', 'starcross') else 1 for p in parts)
        if word in ('starcrossed', 'starcross'): n = 2
        if n == 1: out.append([a, b]); continue
        i0, i1 = int((a + .3 * (b - a)) / .01), int((a + .7 * (b - a)) / .01)
        k = i0 + int(np.argmin(e[i0:i1])) if i1 > i0 else (i0 + i1) // 2
        out += [[a, k * .01], [k * .01, b]]
    return out
def render(path, line, role):
    mel, chs = LINES[line]; NS = len(mel)
    y, sr = sf.read(path); y = y.mean(1) if y.ndim > 1 else y
    if sr != SR: y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    y = y.astype(np.float64)
    syl = syllables(y)
    if len(syl) != NS: raise RuntimeError('%s: %d syllables' % (path, len(syl)))
    f0, t = pw.harvest(y, SR, f0_floor=60, f0_ceil=500, frame_period=FP); sp = pw.cheaptrick(y, f0, t, SR); ap = pw.d4c(y, f0, t, SR)
    nf = len(f0); fr = lambda s: min(nf - 1, max(0, int(round(s * 1000 / FP))))
    starts = [fr(s[0]) for s in syl] + [fr(syl[-1][1] + .05)]
    # midi target per note in the singer's octave
    notes = []; prev = None
    for j, (m, b, d) in enumerate(mel):
        c = chs[int(b // 4)]; m = m - 24          # every voice in the same octave as the lead
        if role == 'lead': mm = m
        elif role == 'high': mm = harm(m, c, True)
        else:      # the low voice: a chord tone at least a third under the tune, not below E2 (44), moving as little as it can
            cand = [x for x in range(44, m - 2) if x % 12 in chord_tones(c)] or [x for x in range(44, m) if x % 12 in chord_tones(c)] or [m]
            mm = min(cand, key=lambda x: abs(x - (prev if prev is not None else m - 4))); prev = mm
        notes.append((mm, b, d))
    out_idx, out_f0 = [], []
    T = int(8 * BEAT * 1000 / FP); lead_in = int(40 / FP)
    for j in range(NS):
        a, b = starts[j], starts[j + 1]
        if b <= a: b = a + 1
        seg = np.arange(a, b)
        v = f0[seg] > 0
        on = int(round(notes[j][1] * BEAT * 1000 / FP)) - lead_in
        end = int(round((notes[j + 1][1] if j < NS - 1 else notes[j][1] + min(notes[j][2], 1.5)) * BEAT * 1000 / FP)) - (lead_in if j < NS - 1 else 0)
        L = max(1, end - max(on, len(out_idx)))
        if j == 0: out_idx += [a] * max(0, on - len(out_idx)); out_f0 += [0.0] * (len(out_idx) - len(out_f0))
        # consonant head (unvoiced before the vowel) at its own speed, then the voiced part stretched to fill, then the unvoiced tail
        vi = np.where(v)[0]
        if len(vi) == 0: idx = list(np.linspace(a, b - 1, L).astype(int)); fz = [0.0] * L
        else:
            h, tl = seg[:vi[0]], seg[vi[-1] + 1:]; vv = seg[vi[0]:vi[-1] + 1]
            nv = max(4, L - len(h) - len(tl))
            idx = list(h) + list(np.linspace(vv[0], vv[-1], nv).astype(int)) + list(tl)
            hz = librosa.midi_to_hz(notes[j][0])
            tt = np.arange(nv) * FP / 1000
            vib = 0.25 * np.sin(2 * np.pi * 5.5 * tt) * np.clip((tt - .15) / .2, 0, 1)        # cents/100 → semitones
            fz = [0.0] * len(h) + list(hz * 2 ** (vib / 12)) + [0.0] * len(tl)
        out_idx += idx; out_f0 += fz
    out_idx = out_idx[:T + 200]; out_f0 = np.array(out_f0[:len(out_idx)])
    # a short glide between notes, in log pitch, voiced frames only
    lf = np.where(out_f0 > 0, np.log(np.maximum(out_f0, 1)), np.nan); g = lf.copy()
    for i in range(len(lf)):
        if np.isnan(lf[i]): continue
        w = lf[max(0, i - 5):i + 6]; g[i] = np.nanmean(w)
    nf0 = np.where(np.isnan(g), 0, np.exp(np.nan_to_num(g)))
    idx = np.array(out_idx)
    yo = pw.synthesize(np.ascontiguousarray(nf0), np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx]), SR, FP)
    n = int(8 * BEAT * SR) + int(.6 * SR); yo = np.concatenate([yo, np.zeros(max(0, n - len(yo)))])[:n]
    f = int(.08 * SR); yo[-f:] *= np.linspace(1, 0, f)
    return yo.astype(np.float32), [round(x[0], 1) for x in notes]
if __name__ == '__main__':
    done = {}
    jobs = [('A1/1', 'A', 'lead'), ('A1/2', 'A', 'lead'), ('A2/1', 'A', 'lead'), ('A2/2', 'A', 'lead')]
    for line in ('B1', 'B2'):
        jobs += [('B/2', line, 'lead'), ('B-Iapetus/1', line, 'high'), ('B-Iapetus/2', line, 'high'), ('B-Sadachbia/1', line, 'low'), ('B-Sadachbia/2', line, 'low')]
    for tag, line, role in jobs:
        try: y, nts = render(QA[tag]['f'], line, role)
        except RuntimeError as e: print('SKIP', e); continue
        fn = '/tmp/harm2/%s-%s.wav' % (tag.replace('/', '_'), line); sf.write(fn, y, SR); done['%s|%s' % (tag, line)] = fn
        print(tag, line, role, nts, flush=True)
    json.dump(done, open('/tmp/harm2/sung.json', 'w'), indent=1)
