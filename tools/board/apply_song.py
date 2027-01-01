#!/usr/bin/env python3
""""check the Zeno board": turn the song board's saved layout (db layout/e1) into song.json `pics`.
A spot left as it was keeps its beats; a changed spot spreads its pictures evenly from its line to the next spot's line.
The first picture starts at beat 0. New takes (tray entries with a local src) get song names (zeno-…) and are written,
1456x816 q76, to OUT_DIR for the Door and the song's page. Juliet pictures with a low neckline are left out (BAD).
usage: apply_song.py song.json board.html layout.txt tray.json OUT_DIR   → OUT_DIR/plan.json {pics, newfiles, left_out}"""
import sys, json, re, os
from PIL import Image
SONG, BOARD, LAY, TRAY, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
BAD = {'ep07-jul-free-3.jpg', 'ep07-jul-candle-3.jpg', 'ep07-jul-free-2.jpg', 'ep07-jul-blush-1.jpg', 'ep07-jul-railing-3.jpg'}
l = open(LAY).read(); L = json.loads(l[l.find('{'):])['data']['spots']
h = open(BOARD).read(); i0 = h.index('const D=') + 8; D = json.loads(h[i0:h.index(';\n', i0)])
E = D['eps'][0]; S = json.load(open(SONG)); SPB = 60 / S['bpm']
cueb = {c['n']: round(c['t'] / SPB, 2) for c in E['cues']}
orig = {s['key']: s['images'] for s in E['spots']}
beatof = {}
for p in S['pics']: beatof.setdefault(p[1] + '.jpg', []).append(p[0])
src = {t['tag']: t.get('src') for t in json.load(open(TRAY))}
def songname(f):
    if f.startswith('SOLO-'): return 'zeno-solo-' + f[5:].lower().replace('solo-', '', 1) if f[5:].lower().startswith('solo-') else 'zeno-solo-' + f[5:].lower()
    if f.startswith('ZENO-'): return 'zeno-' + f[5:].lower()
    return f[:-4] if f.endswith('.jpg') else f
spots = sorted([s for s in L if s['images']], key=lambda s: cueb[s['from']])
pics, newfiles, left = [], {}, []
for i, s in enumerate(spots):
    b0 = 0.0 if i == 0 else cueb[s['from']]; b1 = cueb[spots[i + 1]['from']] if i + 1 < len(spots) else S['fadeOut']
    imgs = [f for f in s['images'] if f not in BAD]; left += [f for f in s['images'] if f in BAD]
    same = orig.get(s['key']) == s['images'] and i > 0
    for j, f in enumerate(imgs):
        name = songname(f)
        if src.get(f): newfiles[name + '.jpg'] = src[f]
        bt = beatof[f].pop(0) if (same and beatof.get(f)) else round(b0 + (b1 - b0) * j / len(imgs), 2)
        pics.append([bt, name])
pics.sort(key=lambda p: p[0])
for n, p in newfiles.items(): Image.open(p).convert('RGB').resize((1456, 816), Image.LANCZOS).save(os.path.join(OUT, n), quality=76)
json.dump(dict(pics=pics, newfiles=newfiles, left_out=left), open(os.path.join(OUT, 'plan.json'), 'w'), indent=1)
print(len(pics), 'pictures;', len(newfiles), 'new files; left out', left)
