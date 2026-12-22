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
    """a smooth room tone with the spectrum and level of the scene's own quiet moments near this speech"""
    key = (round(s), round(e))
    idx = [i for i in range(max(0, int((s - 30) * 20)), min(len(voiced), int((e + 30) * 20))) if not voiced[i]]
    if len(idx) < 10: return None
    en = np.array([np.sqrt(np.mean(v[i * fw:(i + 1) * fw] ** 2)) for i in idx]); thr = np.percentile(en, 35)
    idx = [i for i, q in zip(idx, en) if q <= thr]
    segs = np.concatenate([v[i * fw:(i + 1) * fw] for i in idx])
    n = 1 << 15; out = np.zeros((need + n, 2), np.float32); rng = np.random.default_rng(7)
    for ch in range(2):
        x = segs[:, ch]; m = len(x) // n
        if m < 1: x = np.tile(x, n // max(1, len(x)) + 2)[:n]; m = 1
        P = np.mean([np.abs(np.fft.rfft(x[k * n:(k + 1) * n] * np.hanning(n))) for k in range(m)], 0)
        y = np.zeros(need + n, np.float32); hop = n // 2; win = np.hanning(n)
        for p in range(0, need, hop):
            ph = np.exp(2j * np.pi * rng.random(len(P)))
            y[p:p + n] += (np.fft.irfft(P * ph, n) * win).astype(np.float32)
        out[:, ch] = y
    out = out[:need]
    out *= np.sqrt(np.mean(segs ** 2)) / (np.sqrt(np.mean(out ** 2)) + 1e-12)
    return out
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
    def vdb(x):
        mm = x.mean(1); n_ = len(mm) // fw; d_ = 20 * np.log10(np.sqrt((mm[:n_ * fw] ** 2).reshape(n_, fw).mean(1)) + 1e-9); return np.percentile(d_[d_ > d_.max() - 20], 60)
    s *= 10 ** ((vdb(ref) - vdb(s)) / 20)
    f = int(.04 * SR); s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]
    return s.astype(np.float32)
parts, cmap, prev, tpos = [], [(0.0, 0.0)], 0.0, 0.0
xf = int(.08 * SR)
for n, s, e, r in spans:
    keep = v[int(prev * SR):int(s * SR)].copy(); parts.append(keep); tpos += len(keep) / SR; cmap.append((s, tpos))
    y = place(take[n], v[int(s * SR):int(e * SR)]); rm = room(s, e, len(y))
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
np.clip(out, -.99, .99).astype(np.float32).tofile('/tmp/f5b/out.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/f5b/out.f32', '-b:a', '128k', OUTF], check=True)
print('length', round(END, 2), '->', round(len(out) / SR, 2))
