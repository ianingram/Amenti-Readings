# R&J I.4 · Romeo a bit quicker (Ian: "not fast but a bit faster", "with pauses"): every spoken stretch of Romeo's
# speeches tightened by 1.1×; the pauses between his phrases are kept as they were.
# usage: romeo_fast.py <in.mp3> <ep.json> <marks.json> <out.mp3> <out marks.json>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg
SRC, EPF, MK, OUT, OUTM = sys.argv[1:6]; SR = 44100; RATE = 1.1
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def tempo(x, r):
    sf.write('/tmp/fix4/_a.wav', x, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/fix4/_a.wav', '-af', 'atempo=%.4f' % r, '/tmp/fix4/_b.wav'], check=True)
    return sf.read('/tmp/fix4/_b.wav', dtype='float32')[0]
v = dec(SRC); END = len(v) / SR
E = json.load(open(EPF)); role = {q['n']: q.get('role') for q in E['cues']}
marks = json.load(open(MK)); order = [n for n, t in marks]; mk = dict(map(tuple, marks))
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); w = int(.02 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9)
regions = []
for i, n in enumerate(order):
    if role.get(n) != 'Romeo': continue
    a = mk[n]; b = min([mk[k] for k in order if mk[k] > a] + [END])
    seg = env[int(a / .02):int(b / .02)]
    if len(seg) < 5: continue
    thr = max(np.percentile(seg, 85) - 22, np.percentile(seg, 20) + 6)
    on = seg > thr; runs = []; j = 0
    while j < len(on):
        if on[j]:
            k = j
            while k < len(on) and (on[k] or on[k:k + 15].any()): k += 1      # bridge gaps under 0.3 s
            runs.append((a + j * .02 - .04, a + k * .02 + .04)); j = k
        else: j += 1
    regions += [(max(a, s), min(b, e)) for s, e in runs if e - s > .25]
regions.sort()
parts = []; cmap = [(0, 0)]; prev = 0.0; pos = 0.0; xf = int(.02 * SR)
for s, e in regions:
    keep = v[int(prev * SR):int(s * SR)]; parts.append(keep); pos += len(keep) / SR; cmap.append((s, pos))
    y = tempo(v[int(s * SR):int(e * SR)], RATE)
    y[:xf] *= np.linspace(0, 1, xf)[:, None]; y[-xf:] *= np.linspace(1, 0, xf)[:, None]
    if parts[-1].shape[0] > xf: parts[-1] = parts[-1].copy(); parts[-1][-xf:] *= np.linspace(1, 0, xf)[:, None] ** 0  # keep
    parts.append(y); pos += len(y) / SR; cmap.append((e, pos)); prev = e
parts.append(v[int(prev * SR):]); cmap.append((END, pos + END - prev))
out = np.concatenate(parts)
sf.write('/tmp/fix4/_o.wav', out, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/fix4/_o.wav', '-b:a', '128k', OUT], check=True)
xs, ys = zip(*cmap)
json.dump([[n, round(float(np.interp(t, xs, ys)), 2)] for n, t in marks], open(OUTM, 'w'))
print('regions', len(regions), 'Romeo speech', round(sum(e - s for s, e in regions), 1), 's ->', round(sum(e - s for s, e in regions) / RATE, 1), '; length', round(END, 1), '->', round(len(out) / SR, 1))
