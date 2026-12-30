# Juliet's recorded takes onto the sheet (30 Dec 2026, sampler rj-garden-1): the sung lines on their first note, the spoken
# couplets from bar 21, each starting on a downbeat, the two lines split at her breath. Writes voices.wav (takes + nightingale).
import json, sys, numpy as np, soundfile as sf, scipy.signal as S, librosa
SR = 44100; BT = 60 / 92
PICK = {'v1': 3, 'v2': 5, 'v3': 7, 'v4': 10, 'r1': 15, 'r2': 17, 'r3': 20, 'r4': 24, 'b21': 27, 'b22': 29, 'b23': 33, 'b24': 34, 'b25': 37}
if len(sys.argv) > 1: PICK.update({k: int(v) for k, v in (a.split('=') for a in sys.argv[1:])})
chk = {c['i']: c for c in json.load(open('/tmp/gt/check.json'))}
song = json.load(open('song.json')); old = {c['id']: c for c in song['clips']}
def take(i):
    y, sr = sf.read('/tmp/gt/takes/%02d.wav' % i); y = y.mean(1) if y.ndim > 1 else y
    if sr != SR: y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    on = np.where(np.abs(y) > .01)[0]; a = max(0, on[0] - int(.06 * SR)); b = min(len(y), on[-1] + int(.25 * SR)); y = y[a:b].copy()
    y = S.sosfilt(S.butter(2, 110, 'hp', fs=SR, output='sos'), y)
    # her balcony: a few paces from the mic, the house wall behind her (never point-blank)
    out = np.zeros(len(y) + int(1.2 * SR)); out[:len(y)] += .8 * y
    for d, g in ((.011, .2), (.023, .15), (.041, .1), (.067, .07)): k = int(d * SR); out[k:k + len(y)] += g * y
    t = np.arange(int(1.0 * SR)) / SR; ir = np.random.default_rng(7).standard_normal(len(t)) * np.exp(-t / .3) * .035
    r = S.fftconvolve(y, ir); out[:len(r)] += r[:len(out)]
    out = S.sosfilt(S.butter(2, 7500, 'lp', fs=SR, output='sos'), out)
    act = np.abs(out) > np.abs(out).max() * .05; out *= 10 ** (-16.5 / 20) / np.sqrt(np.mean(out[act] ** 2))
    return out, a / SR
clips = [c for c in song['clips'] if not c['id'].startswith('J-')]; parts = [np.zeros(int(.5 * SR))]; pos = .5
def add(cid, beat, y, t0, t1, ws):
    """a piece of a take from t0 to t1 (s, in the trimmed take), its first word on `beat`"""
    global pos
    seg = y[int(t0 * SR):int(t1 * SR)].copy(); f = int(.04 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))
    anc = ws[0][1] - t0
    clips.append(dict(id=cid, who='J', beat=round(beat, 4), at=round(pos, 4), len=round(len(seg) / SR, 3), anchor=round(anc, 3),
                      words=[[w, round((s - ws[0][1]) / BT, 3)] for w, s, e in ws]))
    parts.extend([seg, np.zeros(int(.4 * SR))]); pos += len(seg) / SR + .4
# sung lines: first word on the line's first note (as on the sheet)
for k in ('v1', 'v2', 'v3', 'v4', 'r1', 'r2', 'r3', 'r4'):
    i = PICK[k]; y, lead = take(i); ws = [(w, s - lead, e - lead) for w, s, e in chk[i]['words']]
    words = old['J-' + k]['words'] if 'J-' + k in old else None
    add('J-' + k, old['J-' + k]['beat'], y, 0, len(y) / SR, ws)
# spoken couplets: each on a downbeat from bar 21; the next one starts on the first downbeat after this one ends
bar = 20; A = {'b21': ('s1', 's2', 'my'), 'b22': ('s3', 's4', 'i'), 'b23': ('s5', 's6', 'wherefore'), 'b24': ('s7', 's8', 'with'), 'b25': ('s9', None, None)}   # line B's first word
starts = {}
for k in ('b21', 'b22', 'b23', 'b24', 'b25'):
    i = PICK[k]; y, lead = take(i); ws = [(w, s - lead, e - lead) for w, s, e in chk[i]['words']]
    ida, idb, last = A[k]; starts[k] = bar + 1
    if idb:
        j = next(n for n, (w, s, e) in enumerate(ws) if n > 1 and w.lower().strip(',.?!') == last)
        cut = (ws[j - 1][2] + ws[j][1]) / 2
        add('J-' + ida, bar * 4, y, 0, cut + .05, ws[:j]); add('J-' + idb, bar * 4 + (ws[j][1] - ws[0][1]) / BT, y, cut - .02, len(y) / SR, ws[j:])
    else: add('J-' + ida, bar * 4, y, 0, len(y) / SR, ws)
    spoken = (ws[-1][2] - ws[0][1]) / BT                         # beats from her first word to her last
    bar += int(np.ceil((spoken + .1) / 4))
print('couplets start on bars', starts, '-> groove must run to bar', bar)
song['clips'] = clips; json.dump(song, open('song.json', 'w'), indent=1, ensure_ascii=False)
v = np.concatenate(parts); v = np.stack([v, v], 1)
sf.write('/home/claude/ngb/juliet.wav', v, SR); print('voices', round(len(v) / SR, 1), 's peak', round(float(np.abs(v).max()), 2))
