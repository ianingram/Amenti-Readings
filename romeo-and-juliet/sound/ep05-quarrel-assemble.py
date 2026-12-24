# R&J I.5 · the quarrel rebuilt from scratch (24 Dec 2026): the scene up to Tybalt's first line, then the eleven fresh
# whole-speech takes (cues 21–31) in a row with natural gaps, then the scene again from Romeo's "If I profane" on.
# Each take gets the same treatment as before (splice-v3's place(): the room's reflections and tail, tone-matched and
# level-matched to the line it replaces); nothing from the old recording is kept between them.
import json, subprocess, numpy as np, soundfile as sf, os, sys
SR = 44100; RT = .7; WET = .11
def dec(p, ch=2, af=None, sr=SR):
    a = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', str(ch), '-ar', str(sr), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
src = open('/home/claude/Amenti-Readings/romeo-and-juliet/sound/splice-v3.py').read()
pl = src[src.index('def place(path, ref):'):src.index('parts, cmap, prev, tpos')]
fw = int(.05 * SR); v = dec('/tmp/cape/v7j.mp3')
exec(pl)
OLD = {21: (197.09, 23.25), 22: (222.93, 4.8), 23: (230.03, 10.45), 24: (242.33, 2.06), 25: (247.51, 3.01), 26: (253.53, 36.21),
       27: (291.79, 5.13), 28: (299.27, 22.65), 29: (324.85, 2.29), 30: (329.49, 28.44), 31: (361.67, 16.01)}
TK = json.load(open('/tmp/cape/tk-q.json'))
GAP = {21: 1.0, 22: .35, 23: .4, 24: .25, 25: .6, 26: .3, 27: .2, 28: .5, 29: .2, 30: 1.0, 31: 1.2}
PRE_END, POST_AT = float(sys.argv[1]), float(sys.argv[2])        # cut after Romeo's line 20; Romeo's "If I profane" starts at POST_AT
pre = v[:int(PRE_END * SR)].copy(); f = int(.05 * SR); pre[-f:] *= np.linspace(1, 0, f)[:, None]
buf = np.zeros((int(200 * SR), 2), np.float32); pos = .3; starts = {}
for c in range(21, 32):
    a, L = OLD[c]; y = place(TK[str(c)], v[int(a * SR):int((a + L) * SR)])
    i = int(pos * SR); buf[i:i + len(y)] += y; starts[c] = pos
    vend = pos + (len(y) / SR - RT); pos = vend + GAP[c]
    print(c, 'at %.2f len %.2f' % (starts[c], len(y) / SR - RT))
qlen = pos
post = v[int((POST_AT - .25) * SR):].copy(); post[:f] *= np.linspace(0, 1, f)[:, None]
out = np.concatenate([pre, np.zeros((int(qlen * SR), 2), np.float32)])
out[len(pre):len(pre) + int(qlen * SR)] += buf[:int(qlen * SR)]
tail_extra = buf[int(qlen * SR):int((qlen + RT + .5) * SR)]
out = np.concatenate([out, post]); j = len(pre) + int(qlen * SR); out[j:j + len(tail_extra)] += tail_extra
mk = json.load(open('/tmp/cape/marks-v7j.json')); shift = (PRE_END + qlen) - (POST_AT - .25)
nm = []
for n, t in mk:
    if n < 21: nm.append([n, t])
    elif n <= 31: nm.append([n, round(PRE_END + starts[n], 2)])
    else: nm.append([n, round(t + shift, 2)])
json.dump(nm, open('/tmp/cape/marks-v8c.json', 'w'))
sf.write('/tmp/qa2/v8c.wav', np.clip(out, -.99, .99), SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/qa2/v8c.wav', '-b:a', '192k', '/tmp/cape/v8c.mp3'], check=True)
print('quarrel %.1f s (was %.1f), shift %.2f' % (qlen, POST_AT - .25 - PRE_END, shift))
