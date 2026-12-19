"""Romeo and Juliet Production Board builder (Ian, 19 Dec 2026: "the picture picker is limited… i need more freedom to add pictures and remove them").

usage: python3 tools/board/build_rj.py <out.html> [--thumbs DIR] [--tray tray.json]
Run from the Amenti-Readings root. The Dracula board (build3.py) for this play: one tab per scene,
every picture in the order the reading shows it, at its recorded time (the scene's marks), with a
free note on each. Notes live in the artifact's db collection `notes`, doc id `e<ep>-<file>`;
"check notes" = list them, act, write `reply` on each, rebuild, republish.
A last tab, "Tray", holds takes not placed (tray.json: [{tag, src (local file), note?}] plus every
painting on the Door that no scene uses), each tagged so a note can say "add S93-2-1 here".
Timing follows player/art.js on recorded scenes: a scene starts at its cue's mark (an "at" phrase
at its share of the cue's text), picture k of N at k/N of the way, never sooner than MIN_HOLD
after the one before; a scene with "hold" shows each picture for that long.
"""
import sys, os, json, base64, io, concurrent.futures as cf, urllib.request
GET = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8.5'}), timeout=60)
from PIL import Image

W = 'romeo-and-juliet/'
DOOR = 'https://amenti-media.ingram-ian.workers.dev/m/romeo-and-juliet/site/art/'
MIN_HOLD, COLS, TW, TH = 9, 8, 320, 180
out = sys.argv[1]
thumbs = sys.argv[sys.argv.index('--thumbs') + 1] if '--thumbs' in sys.argv else '/tmp/board-rj-thumbs'
trayf = sys.argv[sys.argv.index('--tray') + 1] if '--tray' in sys.argv else None
os.makedirs(thumbs, exist_ok=True)
art = json.load(open(W + 'art.json'))
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board3.template.html')).read()
T = (T.replace('<title>Book III Production Board</title>', '<title>Romeo and Juliet Production Board</title>')
      .replace('Dracula · <em>Book III, The Hunt</em> — production board', 'Romeo and Juliet · <em>production board</em>')
      .replace("let ch=17,", "let ch=1,")
      .replace('>Ch ${c.roman}<span>', '>${c.roman}<span>')
      .replace("' in Book III'", "' on the board'")
      .replace('placeholder="Note: remove, swap, animate, wrong face…"', 'placeholder="Note: remove · add 5 here · add S93-2-1 after this · swap for… · anything"')
      .replace("const body=Object.assign({},old,{note:v,ch:ch,", "const body=Object.assign({},old,{note:v,ep:ch,"))
ROM = {1: 'Prologue · I.1', 2: 'I.2', 3: 'I.3', 4: 'I.4', 5: 'I.5', 6: 'II.1', 7: 'II.2', 8: 'II.3', 9: 'II.4', 10: 'II.5', 11: 'II.6'}


def scene(n):
    E = json.load(open(W + 'ep%02d.json' % n)); cues = E['cues']; head = cues[0]
    mk = {}
    for c, t in head.get('marks', []): mk.setdefault(c, t)
    txt = {q['n']: q['text'] for q in cues}; who = {q['n']: q.get('role', '') for q in cues}
    ns = [q['n'] for q in cues]
    last = max(mk.values()) if mk else 0
    end = last + 12

    def nxt_mark(c):
        for x in ns[ns.index(c) + 1:]:
            if mk.get(x, -1) > mk[c]: return mk[x]
        return end

    def time_of(c, at=None):
        t = mk.get(c, 0)
        if at and at in txt.get(c, ''):
            t += (txt[c].find(at) / max(len(txt[c]), 1)) * (nxt_mark(c) - t)
        return t
    sc = sorted(art['episodes'].get(str(n), []), key=lambda s: (s['from'], 'at' in s))
    pics = []
    for si, s in enumerate(sc):
        s0 = time_of(s['from'], s.get('at'))
        s1 = time_of(sc[si + 1]['from'], sc[si + 1].get('at')) if si + 1 < len(sc) else end
        imgs = s.get('images', []); N = len(imgs); starts = []; prev = None
        for k in range(N):
            st = s0 + (k * s['hold'] if s.get('hold') else k * (s1 - s0) / max(N, 1))
            if prev is not None and not s.get('hold'): st = max(st, prev + MIN_HOLD)
            starts.append(st); prev = st
        for k, f in enumerate(imgs):
            st = starts[k]; en = min(starts[k + 1] if k + 1 < N else s1, s1)
            on = max(0, round(en - st)) if st < s1 else 0
            pics.append(dict(k=f'e{n}-{f}', file=f, url=DOOR + f, cue=s['from'], t=int(st), on=on, first=(k == 0),
                             at=s.get('at', ''), cap=s.get('caption', '') if k == 0 else '', snd=[],
                             who=who.get(s['from'], ''), line=txt.get(s['from'], '').replace('\n', ' ')[:260], mv=f.endswith('.mp4')))
    return dict(n=n, roman=ROM.get(n, str(n)), pics=pics, mins=round(end / 60))


eps = sorted(int(k) for k in art['episodes'])
chapters = [scene(n) for n in eps]
# the tray: takes not placed
used = {i for e in art['episodes'].values() for x in e for i in x['images']}
door = json.load(GET('https://amenti-media.ingram-ian.workers.dev/list?prefix=romeo-and-juliet/site/art/'))
door = door if isinstance(door, list) else door.get('objects', door.get('files', []))
names = [(x.get('path') or x.get('key')) for x in door]
spare = [p.split('/')[-1] for p in names if p.count('/') == 3 and p.split('/')[-1].startswith('ep') and p.split('/')[-1] not in used]
tray = []
for t in (json.load(open(trayf)) if trayf else []):
    tray.append(dict(k='tray-' + t['tag'], file=t['tag'], url='', src=t['src'], cue='—', t=0, on=1, first=True, at='',
                     cap=t.get('note', ''), snd=[], who='Not placed · ' + t['tag'], line=t.get('line', ''), mv=False))
for f in sorted(spare):
    tray.append(dict(k='tray-' + f, file=f, url=DOOR + f, cue='—', t=0, on=1, first=True, at='', cap='on the Door, not used',
                     snd=[], who='Not placed', line='', mv=False))
chapters.append(dict(n=99, roman='Tray · not placed', pics=tray, mins=0))


def fetch(p):
    key = p.get('src') or p['file']; out_ = os.path.join(thumbs, os.path.basename(key) + '.t.jpg')
    if not (os.path.exists(out_) and os.path.getsize(out_)):
        try:
            data = open(p['src'], 'rb').read() if p.get('src') else GET(p['url']).read()
            Image.open(io.BytesIO(data)).convert('RGB').resize((TW, TH)).save(out_, quality=80)
        except Exception as e:
            print('miss', key, e); return key, None
    return key, out_


allp = {(p.get('src') or p['file']): p for c in chapters for p in c['pics'] if not p['file'].endswith('.mp4')}
with cf.ThreadPoolExecutor(16) as ex: got = dict(ex.map(fetch, allp.values()))
for c in chapters:
    keys = list(dict.fromkeys((p.get('src') or p['file']) for p in c['pics']))
    rows = (len(keys) + COLS - 1) // COLS
    sheet = Image.new('RGB', (COLS * TW, max(rows, 1) * TH)); pos = {}
    for i, k in enumerate(keys):
        pos[k] = i
        if got.get(k): sheet.paste(Image.open(got[k]), ((i % COLS) * TW, (i // COLS) * TH))
    b = io.BytesIO(); sheet.save(b, 'JPEG', quality=60)
    c['sprite'] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    c['cols'], c['rows'] = COLS, max(rows, 1)
    for p in c['pics']:
        k = p.pop('src', None) or p['file']; p['ti'] = pos[k] if got.get(k) else -1
        if not p['url']: p['url'] = '#'
html = T.replace('/*__DATA__*/', 'const D=' + json.dumps({'chapters': chapters}, ensure_ascii=False, separators=(',', ':')) + ';')
open(out, 'w').write(html)
print('wrote', out, round(len(html) / 1e6, 1), 'MB;', sum(len(c['pics']) for c in chapters[:-1]), 'placed;', len(tray), 'in the tray')
