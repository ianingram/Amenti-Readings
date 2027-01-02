#!/usr/bin/env python3
"""A production board for a Rhyme Studio song's pictures (Ian, 1 Jan 2027: "I would like to work on the San Zeno song
images. Can you create a production board for this song"). Same page as the Romeo and Juliet board
(board_rj.template.html): the song is one "scene", every sung line is a cue at its time in the song, and each picture
sits on the last line sung before it. Ian drags pictures in, out and around, and writes a note on any picture; the
board saves to its artifact's db (layout/e1, notes/f-<file>). "check the board" = read layout/e1 and write the
pictures back into song.json `pics` (a spot left as it was keeps its beats; a changed spot spreads its pictures
evenly over its time).
usage: build_song.py song.json out.html --thumbs DIR [--tray tray.json]   (tray.json: [{tag, src, note}] new takes)"""
import sys, os, re, io, json, base64, urllib.request, concurrent.futures as cf
from PIL import Image
GET = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8.5'}), timeout=60)
SONG, OUT = sys.argv[1], sys.argv[2]
thumbs = sys.argv[sys.argv.index('--thumbs') + 1] if '--thumbs' in sys.argv else '/tmp/board-song-thumbs'
trayf = sys.argv[sys.argv.index('--tray') + 1] if '--tray' in sys.argv else None
os.makedirs(thumbs, exist_ok=True)
COLS, TW, TH = 12, 240, 135
S = json.load(open(SONG)); SPB = 60 / S['bpm']; BASE = S['picbase']
T = lambda beat: round(beat * SPB, 2)
WHO = {'J': 'Juliet', 'R': 'Romeo', 'C': 'Choir', 'M': 'Mercutio', 'T': 'Tybalt'}
sec = sorted(S['sections'], key=lambda x: x[0])
def section_at(bar):
    name = ''
    for b, n, _ in sec:
        if b <= bar: name = n
    return name
# cues: every sung line (clips that are not sound effects), plus each section's first beat
cues = []
for b, n, _ in sec: cues.append(dict(beat=b * 4.0, who=n, line='— ' + n + ' —', sec=True))
for c in S['clips']:
    if c.get('who') in ('S', None): continue
    words = ' '.join(w[0] for w in c.get('words', []))
    if not words.strip(): continue
    r = S.get('roles', {}).get(c['who']); who = r[0] if isinstance(r, list) else WHO.get(c['who'], c['who'])
    cues.append(dict(beat=float(c['beat']), who=who, line=words))
cues.sort(key=lambda c: (c['beat'], not c.get('sec')))
for i, c in enumerate(cues): c['n'] = i + 1; c['t'] = T(c['beat'])
end = T(S.get('fadeOut') or max(p[0] for p in S['pics']) + 8)
# spots: each picture on the last cue at or before it; keep each picture's own time (durs)
spots = {}
for p_ in sorted(S['pics'], key=lambda p: p[0]):
    beat, name = p_[0], p_[1]
    t = T(beat); host = [c for c in cues if c['t'] <= t + 1e-6]; host = host[-1] if host else cues[0]
    spots.setdefault(host['n'], []).append((t, name if name.endswith('.mp4') else name + '.jpg'))
ep_spots = []
for n, items in sorted(spots.items()):
    s0 = items[0][0]; imgs = [f for _, f in items]
    d = dict(key='%d|' % n, from_=n, at='', s0=s0, images=imgs)
    if len(items) > 1: d['durs'] = [round(items[j + 1][0] - items[j][0], 2) for j in range(len(items) - 1)]
    ep_spots.append(d)
for d in ep_spots: d['from'] = d.pop('from_')
ep = dict(n=1, roman=S.get('title', 'Song'), cues=[dict(n=c['n'], t=c['t'], who=c['who'], line=c['line']) for c in cues], spots=ep_spots, end=end)
# the tray: new takes first (ep 1, shown by default), then every picture on the Door not in the song or the play (ep 0:
# shown with "show every scene's spares")
tray, src, tag = [], {}, {}
if trayf:
    for t in json.load(open(trayf)):
        tray.append(dict(file=t['tag'], cap=t.get('note', ''), ep=1))
        if t.get('src'): src[t['tag']] = t['src']; tag[t['tag']] = t['tag']
inSong = {f for s in ep_spots for f in s['images']} | {t['file'] for t in tray}
try:
    play = json.load(GET('https://raw.githubusercontent.com/ianingram/Amenti-Readings/main/romeo-and-juliet/art.json'))
    used = {f for sp in play['episodes'].values() for s in (sp['scenes'] if isinstance(sp, dict) else sp) for f in s['images']}
    door = json.load(GET('https://amenti-media.ingram-ian.workers.dev/list?prefix=romeo-and-juliet/site/art/'))
    door = door.get('objects', door) if isinstance(door, dict) else door
    for o in door:
        p = o['path']
        if p.count('/') != 3 or not p.endswith('.jpg'): continue
        f = p.split('/')[-1]
        if f in inSong or f in used: continue
        tray.append(dict(file=f, cap='spare from the play', ep=0))
except Exception as e: print('door list failed', e)
allf = list(dict.fromkeys([f for s in ep_spots for f in s['images']] + [t['file'] for t in tray]))
def fetch(f):
    out_ = os.path.join(thumbs, os.path.basename(src.get(f, f)) + '.%d.jpg' % TW)
    if not (os.path.exists(out_) and os.path.getsize(out_)):
        try:
            if f.endswith('.mp4'):   # a clip shows the still it was made from
                data = GET(BASE + re.sub(r'(-v|-loop|-pan|-more|-sweep|-close|-[lcmb])?\.mp4$', '.jpg', f)).read()
            else: data = open(src[f], 'rb').read() if f in src else GET(BASE + f).read()
            Image.open(io.BytesIO(data)).convert('RGB').resize((TW, TH)).save(out_, quality=80)
        except Exception as e: print('miss', f, e); return f, None
    return f, out_
with cf.ThreadPoolExecutor(16) as ex: got = dict(ex.map(fetch, allf))
allf = [f for f in allf if got.get(f)]; tray = [t for t in tray if got.get(t['file'])]
rows = (len(allf) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * TW, rows * TH)); idx = {}
for i, f in enumerate(allf): sheet.paste(Image.open(got[f]), ((i % COLS) * TW, (i // COLS) * TH)); idx[f] = i
b = io.BytesIO(); sheet.save(b, 'JPEG', quality=58)
D = dict(eps=[ep], tray=tray, tag=tag, idx=idx, cols=COLS, rows=rows, sprite='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())
TPL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board_rj.template.html')).read()
title = S.get('title', 'Song')
html = TPL.replace('/*__DATA__*/', 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';')
html = html.replace('<title>Romeo and Juliet Production Board</title>', '<title>%s Production Board</title>' % title)
html = html.replace('<h1>Romeo and Juliet · <em>production board</em></h1>', '<h1>%s · <em>production board</em></h1>' % title)
html = html.replace("Put this scene back the way it is in the play?", "Put the song’s pictures back the way they are now?").replace('Undo all changes in this scene', "Undo all changes to the song’s pictures")
html = html.replace('>cue <b>', '>line <b>').replace("<b>cue ${c.n}", "<b>line ${c.n}")
html = html.replace('and Claude puts it into the play', 'and Claude puts it into the song')
open(OUT, 'w').write(html)
print('wrote', OUT, round(len(html) / 1e6, 1), 'MB;', sum(len(s['images']) for s in ep_spots), 'placed on', len(ep_spots), 'lines;', len([t for t in tray if t['ep'] == 1]), 'new takes;', len(tray), 'in the tray')
