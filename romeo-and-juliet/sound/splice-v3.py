# R&J · 21 Dec 2026 · Benvolio re-voiced in his I.1 voice (Achird, conversational) across the baked scenes (Ian: "do the rest").
# usage: splice3.py <scene mp3> <epNN.json> <takes.json {cue: wav}> <out.mp3> <out marks.json>
# Where each of his old speeches lies is found by listening (word timestamps, aligned to the cue's text), not from the marks,
# which in these October scenes are only approximate. Each speech is cut at its first and last word and the new take put in its
# place, matched in tone and loudness, with the scene's own room under it (from the unvoiced moments nearest the line).
import os, sys, json, subprocess, re, difflib, numpy as np
from faster_whisper import WhisperModel
SRC, EP, TK, OUTF, OUTM = sys.argv[1:6]
SR = 44100
RT = float(os.environ.get('RT', '.7')); WET = float(os.environ.get('WET', '.11'))
def dec(p, ch=2, af=None, sr=SR):
    a = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', str(ch), '-ar', str(sr), '-']
    r = subprocess.run(a, capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()
v = dec(SRC); END = len(v) / SR
E = json.load(open(EP)); mk = dict(map(tuple, E['cues'][0]['marks'])); text = {q['n']: q['text'] for q in E['cues']}
order = [n for n, t in E['cues'][0]['marks']]
take = {int(k): p for k, p in json.load(open(TK)).items()}
# every word in the scene, with its time
wm = WhisperModel('small.en', compute_type='int8')
x16 = dec(SRC, 1, None, 16000)[:, 0]
segs, _ = wm.transcribe(x16, word_timestamps=True, vad_filter=False)
W = [(re.sub(r'[^a-z]', '', w.word.lower()), w.start, w.end) for s in segs for w in s.words]
W = [w for w in W if w[0]]
def norm(t): return [x for x in re.sub(r'[^a-z ]', ' ', t.lower().replace('’', '')).split() if x]
def find(n):
    """the old speech's first and last word, near its mark"""
    words = norm(text[n]); t0 = mk[n]
    nxt = min([mk[k] for k in order if mk[k] > t0] + [END])
    lo, hi = t0 - 6, max(nxt, t0 + 4) + 12
    cand = [i for i, w in enumerate(W) if lo <= w[1] <= hi]
    if not cand: return None
    best = None
    for a in cand:
        for L in range(max(1, len(words) - 3), len(words) + 4):
            b = a + L
            if b > len(W): break
            r = difflib.SequenceMatcher(None, words, [w[0] for w in W[a:b]]).ratio()
            if best is None or r > best[0]: best = (r, a, b)
    r, a, b = best
    return W[a][1], W[b - 1][2], r
spans = []
for n in sorted(take, key=lambda k: mk[k]):
    f = find(n)
    if f is None or f[2] < 0.5: print('cue', n, 'NOT FOUND', f); continue
    s, e, r = f; spans.append((n, max(0, s - 0.06), min(END, e + 0.12), r))
# the room: everything not within a word
voiced = np.zeros(int(END * 20) + 1, bool)
for w in W: voiced[max(0, int((w[1] - .15) * 20)):int((w[2] + .15) * 20) + 1] = True
fw = int(.05 * SR)
_ROOM = {}
def room(s, e, need):
    """the scene's own room under the new line (23 Dec 2026, Ian heard the old way as a hiss switching on): real stretches
    of the scene where nobody speaks, from near this speech, laid end to end in pieces of 0.6–1.6 s with soft crossfades —
    the street, the hall, the night as they really sound, never a steady synthetic noise"""
    lo, hi = max(0, int((s - 90) * 20)), min(len(voiced), int((e + 90) * 20))
    excl = [tuple(map(float, r.split('-'))) for r in os.environ.get('EXCL', '').split(',') if r]   # music cut-ins etc.: never borrow from them
    blocked = np.zeros(len(voiced), bool)
    for a_, b_ in excl: blocked[max(0, int(a_ * 20)):int(b_ * 20) + 1] = True
    runs = []; i = lo
    while i < hi:
        if not voiced[i] and not blocked[i]:
            j = i
            while j < hi and not voiced[j] and not blocked[j]: j += 1
            if j - i >= 12: runs.append((i * fw, j * fw))          # at least 0.6 s of no speech
            i = j
        else: i += 1
    if not runs: return None
    rng = np.random.default_rng(int(s * 10) + 3); out = np.zeros((need + 4 * SR, 2), np.float32); pos = 0; X = int(.15 * SR)
    ramp = np.sqrt(np.linspace(0, 1, X))[:, None]
    while pos < need:
        a0, b0 = runs[rng.integers(0, len(runs))]; L = min(b0 - a0, int(rng.uniform(.6, 1.6) * SR))
        st = a0 + int(rng.integers(0, max(1, b0 - a0 - L + 1))); g = v[st:st + L].copy()
        if len(g) < 2 * X + 10: continue
        if pos == 0:
            out[:len(g)] += g; pos = len(g)
        else:
            g[:X] *= ramp; out[pos - X:pos] *= ramp[::-1]
            out[pos - X:pos - X + len(g)] += g; pos = pos - X + len(g)
    return out[:need]
def place(path, ref):
    y = dec(path, 1, 'highpass=f=100,lowpass=f=%d' % int(os.environ.get('LPF', '8500')))[:, 0]
    ww = int(.02 * SR); e = np.sqrt((y[:len(y) // ww * ww] ** 2).reshape(-1, ww).mean(1)); on = np.where(20 * np.log10(e + 1e-9) > -45)[0]
    y = y[on[0] * ww:(on[-1] + 1) * ww]
    y = np.concatenate([y, np.zeros(int(RT * SR), np.float32)])
    L = y.copy(); R = y.copy()
    for d, g in ((0.019, .16), (0.043, .10), (0.071, .06)): k = int(d * SR); L[k:] += g * y[:-k]
    for d, g in ((0.024, .15), (0.037, .11), (0.083, .05)): k = int(d * SR); R[k:] += g * y[:-k]
    s = np.stack([L, R], 1)
    import scipy.signal as _sg
    for ch, sd in ((0, 5), (1, 11)):
        rg = np.random.default_rng(sd); rt = RT; nn = int(rt * SR); tt = np.arange(nn) / SR
        ir = rg.standard_normal(nn) * np.exp(-6.91 * tt / rt); ir = _sg.sosfilt(_sg.butter(2, 3500, 'low', fs=SR, output='sos'), ir); ir /= np.sqrt(np.sum(ir ** 2))
        s[:, ch] += _sg.fftconvolve(y, ir)[:len(y)].astype(np.float32) * WET
    if os.environ.get('MATCH', '1') == '1':
        # the same microphone (23 Dec 2026, Ian: "a hissing and a change in mic as they exchange lines"): shape the new take's
        # tone to the old line it replaces, which was recorded through the scene's own chain — long-term spectra compared in
        # third-octave bands, the difference (±12 dB at most) applied as one linear-phase filter
        from scipy.signal import welch, firwin2
        mr = os.environ.get('MATCHREF')     # "a-b": match to this stretch of the scene instead (e.g. the same man's clean lines)
        if mr: ra, rb = map(float, mr.split('-')); ref_t = v[int(ra * SR):int(rb * SR)]
        else: ref_t = ref
        fr, Pr = welch(ref_t.mean(1), SR, nperseg=4096); _, Ps = welch(s.mean(1), SR, nperseg=4096)
        def sm(P):
            o = np.empty_like(P)
            for i, f0 in enumerate(fr):
                m = (fr >= f0 / 2 ** (1 / 6)) & (fr <= f0 * 2 ** (1 / 6)) if f0 > 0 else (fr == 0)
                o[i] = P[m].mean()
            return o
        g = 10 * np.log10(sm(Pr) + 1e-14) - 10 * np.log10(sm(Ps) + 1e-14)
        g -= np.median(g[(fr > 300) & (fr < 3000)]); g = np.clip(g, -12, 12); g[fr < 60] = g[(fr >= 60)][0]
        h = firwin2(2049, fr / (SR / 2), 10 ** (g / 20)); D = 1024
        s = np.stack([_sg.fftconvolve(s[:, c], h)[D:D + len(s)] for c in (0, 1)], 1).astype(np.float32)
    def vdb(x):
        mm = x.mean(1); n_ = len(mm) // fw; d_ = 20 * np.log10(np.sqrt((mm[:n_ * fw] ** 2).reshape(n_, fw).mean(1)) + 1e-9); return np.percentile(d_[d_ > d_.max() - 20], 60)
    gp = os.environ.get('GAINPAT', '')     # GAIN only for takes whose path holds this text (e.g. 'cap' for Capulet's)
    s *= 10 ** ((vdb(ref) - vdb(s) + (float(os.environ.get('GAIN', '0')) if (not gp or gp in path) else 0)) / 20)
    f = int(.04 * SR); s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]
    return s.astype(np.float32)
parts, cmap, prev, tpos = [], [(0.0, 0.0)], 0.0, 0.0
xf = int(.08 * SR)
for n, s, e, r in spans:
    keep = v[int(prev * SR):int(s * SR)].copy(); parts.append(keep); tpos += len(keep) / SR; cmap.append((s, tpos))
    y = place(take[n], v[int(s * SR):int(e * SR)]); rm = None if os.environ.get('NOROOM') == '1' else room(s, e, len(y))   # NOROOM=1: the new take alone, nothing borrowed (24 Dec)
    if rm is not None: y = y + rm
    y[:xf] *= np.linspace(0, 1, xf)[:, None]; y[-xf:] *= np.linspace(1, 0, xf)[:, None]
    parts.append(y); tpos += len(y) / SR; cmap.append((e, tpos)); prev = e
    print('cue %d  old %.1f s (%.2f–%.2f, match %.2f)  new %.1f s%s' % (n, e - s, s, e, r, len(y) / SR, '' if rm is not None else '  NO ROOM'))
parts.append(v[int(prev * SR):]); cmap.append((END, tpos + (END - prev)))
out = np.concatenate(parts)
xs = [a for a, b in cmap]; ys = [b for a, b in cmap]
# a mark inside a replaced speech goes to where that speech now starts
marks = []
for n, t in E['cues'][0]['marks']:
    t2 = float(np.interp(t, xs, ys))
    for k, s, e, r in spans:
        if s <= t < e: t2 = float(np.interp(s, xs, ys))
    marks.append([n, round(t2, 2)])
json.dump(marks, open(OUTM, 'w'))
os.makedirs('/tmp/f5b', exist_ok=True); np.clip(out, -.99, .99).astype(np.float32).tofile('/tmp/f5b/out.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/f5b/out.f32', '-b:a', '128k', OUTF], check=True)
print('length', round(END, 2), '->', round(len(out) / SR, 2))
