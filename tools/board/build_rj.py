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
import subprocess, re, sys, os, json, base64, io, concurrent.futures as cf, urllib.request
GET = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8.5'}), timeout=60)
from PIL import Image

W = 'romeo-and-juliet/'
DOOR = 'https://amenti-media.ingram-ian.workers.dev/m/romeo-and-juliet/site/art/'
MIN_HOLD, COLS, TW, TH = 9, 12, 240, 135
out = sys.argv[1]
thumbs = sys.argv[sys.argv.index('--thumbs') + 1] if '--thumbs' in sys.argv else '/tmp/board-rj-thumbs'
trayf = sys.argv[sys.argv.index('--tray') + 1] if '--tray' in sys.argv else None
os.makedirs(thumbs, exist_ok=True)
art = json.load(open(W + 'art.json'))
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board_rj.template.html')).read()
EPOF = {('I', 1): 1, ('I', 2): 2, ('I', 3): 3, ('I', 4): 4, ('I', 5): 5, ('II', 1): 6, ('II', 2): 7, ('II', 3): 8, ('II', 4): 9, ('II', 5): 10, ('II', 6): 11, ('III', 1): 12, ('III', 2): 13, ('III', 3): 14, ('III', 4): 15, ('III', 5): 16, ('IV', 1): 17, ('IV', 2): 18, ('IV', 3): 19, ('IV', 4): 20, ('IV', 5): 21, ('V', 1): 22, ('V', 2): 23, ('V', 3): 24}
ROM = {1: 'Prologue · I.1', 2: 'I.2', 3: 'I.3', 4: 'I.4', 5: 'I.5', 6: 'II.1', 7: 'II.2', 8: 'II.3', 9: 'II.4', 10: 'II.5', 11: 'II.6', 12: 'III.1', 13: 'III.2', 14: 'III.3', 15: 'III.4', 16: 'III.5', 17: 'IV.1', 18: 'IV.2', 19: 'IV.3', 20: 'IV.4', 21: 'IV.5', 22: 'V.1', 23: 'V.2', 24: 'V.3'}


def scene(n):
    E = json.load(open(W + 'ep%02d.json' % n)); cues = E['cues']; head = cues[0]
    mk = {}
    for c, t in head.get('marks', []): mk.setdefault(c, t)
    txt = {q['n']: q['text'] for q in cues}
    if not mk:   # 25 Dec: a scene still read live by the engine (III.1) has no marks — estimate them: recorded cues by
        t_ = 0.0  # their file's length, spoken ones at 2.5 words a second, stage directions a short beat
        for q in cues:
            mk[q['n']] = round(t_, 2); d_ = None
            if q.get('audio'):
                try: d_ = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', q['audio']],
                                               capture_output=True, text=True, timeout=60).stdout.strip())
                except Exception: d_ = None
            if not d_: d_ = 1.5 if q.get('role') == 'Stage directions' else len(q['text'].split()) / 2.5 + 0.6
            t_ += d_ + 0.4
    ns = [q['n'] for q in cues]
    end = (max(mk.values()) if mk else 0) + 12
    # 24 Dec (Ian: "why do these show 0 sec"): the scene ends when its recording ends, not 12 s after the last cue
    # starts — a closing cue with music under it (I.1's yard band) runs well past that
    if head.get('audio'):
        try:
            d_ = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', head['audio']],
                                      capture_output=True, text=True, timeout=60).stdout.strip())
            if d_ > 0: end = max(end, d_)
        except Exception: pass

    def nxt_mark(c):
        for x in ns[ns.index(c) + 1:]:
            if mk.get(x, -1) > mk[c]: return mk[x]
        return end

    def time_of(c, at=None):
        t = mk.get(c, 0)
        if at and at in txt.get(c, ''):
            t += (txt[c].find(at) / max(len(txt[c]), 1)) * (nxt_mark(c) - t)
        return round(t, 2)
    spots, keys = [], set()
    for s in sorted(art['episodes'].get(str(n), []), key=lambda s: (s['from'], 'at' in s)):
        key = '%d|%s' % (s['from'], s.get('at', ''))
        while key in keys: key += '#'
        keys.add(key)
        spots.append(dict(key=key, frm=s['from'], at=s.get('at', ''), s0=time_of(s['from'], s.get('at')), hold=s.get('hold'), durs=s.get('durs'),
                          cap=s.get('caption', ''), images=list(s.get('images', []))))
    for sp in spots: sp['from'] = sp.pop('frm')
    cl = [dict(n=q['n'], t=mk.get(q['n'], 0), who=q.get('role', ''), line=' '.join(q['text'].split())[:200]) for q in cues if q['n'] in mk]
    return dict(n=n, roman=ROM.get(n, str(n)), end=round(end, 1), cues=cl, spots=spots)


eps_n = sorted(int(k) for k in art['episodes'])
ONLY = [int(v) for v in sys.argv[sys.argv.index('--eps') + 1].split(',')] if '--eps' in sys.argv else None   # 29 Dec: a one-scene board (Ian: "the production board and tray for the scene")
if ONLY: eps_n = [n for n in eps_n if n in ONLY]
eps = [scene(n) for n in eps_n]
used = {i for e in art['episodes'].values() for x in e for i in x['images']}
door = json.load(GET('https://amenti-media.ingram-ian.workers.dev/list?prefix=romeo-and-juliet/site/art/'))
door = door if isinstance(door, list) else door.get('objects', door.get('files', []))
names = [(x.get('path') or x.get('key')) for x in door]
spare = sorted(p.split('/')[-1] for p in names if p.count('/') == 3 and p.split('/')[-1].startswith('ep') and p.split('/')[-1] not in used)
tray, src, tag = [], {}, {}


def trayep(t):
    # which scene a take belongs to: its note names it ("I.2 · …"), else its batch tag
    m = re.match(r'\s*([IVX]+)\.(\d+)', t.get('note', ''))
    if m: return EPOF.get((m.group(1), int(m.group(2))), 0)
    g = re.match(r'[A-Z]+', t['tag']).group()
    return {'BAND': 1, 'R': 1, 'S': 1, 'BANDB': 2, 'X': 2}.get(g, 0)



for t in (json.load(open(trayf)) if trayf else []):
    tray.append(dict(file=t['tag'], cap=t.get('note', ''), ep=trayep(t))); src[t['tag']] = t['src']; tag[t['tag']] = t['tag']
for f in spare:
    m = re.match(r'ep0*(\d+)-', f); tray.append(dict(file=f, cap='on the Door, not used', ep=int(m.group(1)) if m else 0))
# pictures Ian has asked for by scene, shown first in that scene's tray (23 Dec: the ladies stepping down from the
# coach with lamps along its roof was painted for I.4's cut-aways but belongs to the I.5 arrivals)
PIN = {5: ['ep04-band-carriage-2.jpg', 'ep04-band-carriage-0.jpg', 'ep04-band-carriage-1.jpg', 'ep05-o-ladies-1.jpg', 'ep05-o-ladies-3.jpg',
           'ep05-o-carriage-0.jpg', 'ep05-o-carriage-2.jpg', 'ep05-o-carriage-3.jpg',
           # the meeting in the stained-glass corridor (23 Dec, "is this all we have to choose from")
           'ep05-c-lead-1.jpg', 'ep05-c-nurse-0.jpg', 'ep05-c-nurse-2.jpg', 'ep05-c-hands-0.jpg', 'ep05-c-hands-2.jpg', 'ep05-c-hands-3.jpg',
           'ep05-c-corr-free-2.jpg', 'ep05-c-corr-free-3.jpg', 'ep05-c-glass-1.jpg', 'ep05-c-glass-3.jpg', 'ep05-c-wide-1.jpg',
           'ep05-c-wide-2.jpg', 'ep05-c-wide-3.jpg', 'ep05-dance-1.jpg']}
for ep_, fs_ in PIN.items():
    for f_ in reversed(fs_):
        hit = [t for t in tray if t['file'] == f_]
        if hit:
            t = hit[0]; tray.remove(t); t['ep'] = ep_; t['cap'] = 'asked for · ' + t['cap']; tray.insert(0, t)
# 24 Dec (Ian: "put what flute players we have in the tray"): every picture with a flute or recorder player, at the top
# of the I.5 tray — those already used in I.4 are added as copies, so they can go in both places
FLUTES = ['ep04-band-recorder-0.jpg', 'ep04-band-play-b-3.jpg', 'ep04-band-recorder-3.jpg', 'ep04-band-play-b-2.jpg', 'ep04-band-play-b-1.jpg',
          'ep04-band-play-a-1.jpg', 'ep04-band-play-a-3.jpg', 'ep04-band-behind-1.jpg', 'ep04-band-behind-2.jpg', 'ep04-band-behind-3.jpg']
for f_ in reversed(FLUTES):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['cap'] = 'flute player · ' + t['cap']
    else: t = dict(file=f_, cap='flute player · also in I.4')
    t['ep'] = 5; tray.insert(0, t)
# 24 Dec (sessions 131/132): the new guitar solo and flute player paintings, at the very top of the I.5 tray
NEW131 = ['ep05-gtr-%s-%d.jpg' % (k, i) for k in ('knees', 'low', 'face', 'fingers', 'ring', 'last', 'free') for i in range(4)] + \
         ['ep05-flute-%s-%d.jpg' % (k, i) for k in ('two', 'close', 'fingers', 'fife', 'wide', 'lone', 'free') for i in range(4)]
for f_ in reversed(NEW131):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 5; t['cap'] = 'new · ' + ('guitar solo' if '-gtr-' in f_ else 'flute players'); tray.insert(0, t)
# 24 Dec (sessions 133/134): the balcony's long holds, at the top of the II.2 tray, with the II.1 orchard spares that fit
NEW133 = ['ep07-holds-%s-%d.jpg' % (k, i) for k in ('far', 'juliet-rail', 'juliet-close', 'romeo-shadow', 'romeo-steps', 'wall', 'guards',
          'juliet-reach', 'lightning', 'rosebud', 'juliet-turns', 'falconer', 'free') for i in range(4)] + ['ep07-holds2-free-%d.jpg' % i for i in range(4)] + \
         ['ep06-d-orchard-3.jpg', 'ep06-trees-1.jpg', 'ep06-d2-wall-free-0.jpg', 'ep06-d2-wall-free-2.jpg', 'ep06-d-medlar-0.jpg', 'ep06-d-medlar-3.jpg', 'ep06-d-romeo-hid-2.jpg']
for f_ in reversed(NEW133):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 7; t['cap'] = ('new · the balcony' if f_.startswith('ep07') else 'from II.1 · moonlit orchard'); tray.insert(0, t)
# 24 Dec (session 135): Juliet close and medium on her balcony, at the very top of the II.2 tray
NEW135 = ['ep07-jul-%s-%d.jpg' % (k, i) for k in ('chin', 'sigh', 'startled', 'blush', 'railing', 'candle', 'free') for i in range(4)]
for f_ in reversed(NEW135):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 7; t['cap'] = 'new · Juliet close and medium'; tray.insert(0, t)
# 25 Dec (sessions 138/139): II.4's long holds — Romeo's arrival and the wit duel, the Nurse and Peter — at the top of the II.4 tray
NEW139 = ['ep09-h-%s-%d.jpg' % (k, i) for k in ('street-far', 'letter-gate', 'seal', 'mock-death', 'tybalt-practice', 'fencer-pose', 'morning-free', 'romeo-arrives', 'romeo-bow', 'jests', 'fountain', 'fops', 'geese', 'piazza-free',
          'nurse-sails', 'nurse-fan', 'farewell-bow', 'nurse-scolds', 'noon-free') for i in range(4)]
for f_ in reversed(NEW139):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 9; t['cap'] = 'new · II.4 the street'; tray.insert(0, t)
# 25 Dec (sessions 149/150): II.1 the leap and the coach, the rest at the top of the II.1 tray
NEW149 = ['ep06-%s-%d.jpg' % (k, i) for k in ('ladies-beckon', 'ladies-climb', 'ladies-inside', 'ladies-kerchief', 'ladies-window', 'ladies-free', 'coach-wait', 'coach-climb', 'coach-whip', 'coach-away', 'coach-bridge', 'coach-lane', 'leap-lane', 'leap-hands', 'leap-top', 'leap-jump', 'leap-land') for i in range(4)]
for f_ in reversed(NEW149):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 6; t['cap'] = 'new · II.1 the leap and the coach'; tray.insert(0, t)
# 26 Dec: the Amenti Studios carved name (Google: Nano Banana 2.1 and Flash, black marble, gilded) — opening ones at the top of the
# Prologue · I.1 tray, dusk and night ones at the top of the V.3 tray, for Ian to drag in
STUD = ['ep01-mjstudios-0c02af02-0.jpg', 'ep01-mjstudios-0c02af02-1.jpg', 'ep01-mjstudios-0c02af02-2.jpg', 'ep01-mjstudios-0c02af02-3.jpg', 'ep01-mjstudios-0f0d1d1e-0.jpg', 'ep01-mjstudios-0f0d1d1e-1.jpg', 'ep01-mjstudios-0f0d1d1e-2.jpg', 'ep01-mjstudios-0f0d1d1e-3.jpg', 'ep01-mjstudios-1b1ea8d1-0.jpg', 'ep01-mjstudios-1b1ea8d1-1.jpg', 'ep01-mjstudios-1b1ea8d1-2.jpg', 'ep01-mjstudios-1b1ea8d1-3.jpg', 'ep01-mjstudios-29f120d3-0.jpg', 'ep01-mjstudios-29f120d3-1.jpg', 'ep01-mjstudios-29f120d3-2.jpg', 'ep01-mjstudios-29f120d3-3.jpg', 'ep01-mjstudios-3c97083c-0.jpg', 'ep01-mjstudios-3c97083c-1.jpg', 'ep01-mjstudios-3c97083c-2.jpg', 'ep01-mjstudios-3c97083c-3.jpg', 'ep01-mjstudios-9e2aa103-0.jpg', 'ep01-mjstudios-9e2aa103-1.jpg', 'ep01-mjstudios-9e2aa103-2.jpg', 'ep01-mjstudios-9e2aa103-3.jpg', 'ep01-mjstudios-ca1c09df-0.jpg', 'ep01-mjstudios-ca1c09df-1.jpg', 'ep01-mjstudios-ca1c09df-2.jpg', 'ep01-mjstudios-ca1c09df-3.jpg', 'ep01-mjstudios-e393be65-0.jpg', 'ep01-mjstudios-e393be65-1.jpg', 'ep01-mjstudios-e393be65-2.jpg', 'ep01-mjstudios-e393be65-3.jpg', 'ep24-mjstudios-8c79de61-0.jpg', 'ep24-mjstudios-8c79de61-1.jpg', 'ep24-mjstudios-8c79de61-2.jpg', 'ep24-mjstudios-8c79de61-3.jpg', 'ep24-mjstudios-94f254bf-0.jpg', 'ep24-mjstudios-94f254bf-1.jpg', 'ep24-mjstudios-94f254bf-2.jpg', 'ep24-mjstudios-94f254bf-3.jpg', 'ep24-mjstudios-96496581-0.jpg', 'ep24-mjstudios-96496581-1.jpg', 'ep24-mjstudios-96496581-2.jpg', 'ep24-mjstudios-96496581-3.jpg', 'ep24-mjstudios-b0b99389-0.jpg', 'ep24-mjstudios-b0b99389-1.jpg', 'ep24-mjstudios-b0b99389-2.jpg', 'ep24-mjstudios-b0b99389-3.jpg'] + ['ep01-studios-day-fl0.jpg', 'ep01-studios-day-fl1.jpg', 'ep01-studios-day-nb0.jpg', 'ep01-studios-day-nb1.jpg', 'ep01-studios-frieze-fl0.jpg', 'ep01-studios-frieze-fl1.jpg', 'ep01-studios-frieze-nb0.jpg', 'ep01-studios-frieze-nb1.jpg', 'ep01-studios-portico-fl0.jpg', 'ep01-studios-portico-fl1.jpg', 'ep01-studios-portico-nb0.jpg', 'ep01-studios-portico-nb1.jpg', 'ep24-studios-dusk-fl0.jpg', 'ep24-studios-dusk-fl1.jpg', 'ep24-studios-dusk-nb0.jpg', 'ep24-studios-dusk-nb1.jpg', 'ep24-studios-night-fl0.jpg', 'ep24-studios-night-fl1.jpg', 'ep24-studios-night-nb0.jpg', 'ep24-studios-night-nb1.jpg']
for f_ in reversed(STUD):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = int(f_[2:4]); t['cap'] = 'new · Amenti Studios'; tray.insert(0, t)
# 26 Dec (sessions 199-203): the curtain call pastes A, C-F — the takes not placed, at the top of the V.3 tray
NEWFIN = ['ep24-fb-arches-0.jpg', 'ep24-fb-arches-1.jpg', 'ep24-fb-arches-2.jpg', 'ep24-fb-arches-3.jpg', 'ep24-fb-dancing-0.jpg', 'ep24-fb-dancing-1.jpg', 'ep24-fb-dancing-2.jpg', 'ep24-fb-dancing-3.jpg', 'ep24-fb-fathers-0.jpg', 'ep24-fb-fathers-1.jpg', 'ep24-fb-fathers-2.jpg', 'ep24-fb-fathers-3.jpg', 'ep24-fb-free-0.jpg', 'ep24-fb-free-1.jpg', 'ep24-fb-free-2.jpg', 'ep24-fb-free-3.jpg', 'ep24-fb-inside-0.jpg', 'ep24-fb-inside-1.jpg', 'ep24-fb-inside-2.jpg', 'ep24-fb-inside-3.jpg', 'ep24-fb-parade-0.jpg', 'ep24-fb-parade-1.jpg', 'ep24-fb-parade-2.jpg', 'ep24-fb-parade-3.jpg'] + ['ep24-fa-carriages-0.jpg', 'ep24-fa-carriages-1.jpg', 'ep24-fa-carriages-2.jpg', 'ep24-fa-carriages-3.jpg', 'ep24-fa-corps-0.jpg', 'ep24-fa-corps-1.jpg', 'ep24-fa-corps-2.jpg', 'ep24-fa-corps-3.jpg', 'ep24-fa-free-0.jpg', 'ep24-fa-free-1.jpg', 'ep24-fa-free-2.jpg', 'ep24-fa-free-3.jpg', 'ep24-fa-guard-0.jpg', 'ep24-fa-guard-1.jpg', 'ep24-fa-guard-2.jpg', 'ep24-fa-guard-3.jpg', 'ep24-fa-petals-0.jpg', 'ep24-fa-petals-1.jpg', 'ep24-fa-petals-2.jpg', 'ep24-fa-petals-3.jpg', 'ep24-fa-prince-0.jpg', 'ep24-fa-prince-1.jpg', 'ep24-fa-prince-2.jpg', 'ep24-fa-prince-3.jpg', 'ep24-fa-wagon-0.jpg', 'ep24-fa-wagon-1.jpg', 'ep24-fa-wagon-2.jpg', 'ep24-fa-wagon-3.jpg', 'ep24-fc-band-0.jpg', 'ep24-fc-band-1.jpg', 'ep24-fc-band-2.jpg', 'ep24-fc-band-3.jpg', 'ep24-fc-free-0.jpg', 'ep24-fc-free-1.jpg', 'ep24-fc-free-2.jpg', 'ep24-fc-free-3.jpg', 'ep24-fc-mercutio-0.jpg', 'ep24-fc-mercutio-1.jpg', 'ep24-fc-mercutio-2.jpg', 'ep24-fc-mercutio-3.jpg', 'ep24-fc-paris-nurse-0.jpg', 'ep24-fc-paris-nurse-1.jpg', 'ep24-fc-paris-nurse-2.jpg', 'ep24-fc-paris-nurse-3.jpg', 'ep24-fc-romeo-0.jpg', 'ep24-fc-romeo-1.jpg', 'ep24-fc-romeo-2.jpg', 'ep24-fc-romeo-3.jpg', 'ep24-fc-stage-0.jpg', 'ep24-fc-stage-1.jpg', 'ep24-fc-stage-2.jpg', 'ep24-fc-stage-3.jpg', 'ep24-fc-tybalt-0.jpg', 'ep24-fc-tybalt-1.jpg', 'ep24-fc-tybalt-2.jpg', 'ep24-fc-tybalt-3.jpg', 'ep24-fd-crowd-0.jpg', 'ep24-fd-crowd-1.jpg', 'ep24-fd-crowd-2.jpg', 'ep24-fd-crowd-3.jpg', 'ep24-fd-free-0.jpg', 'ep24-fd-free-1.jpg', 'ep24-fd-free-2.jpg', 'ep24-fd-free-3.jpg', 'ep24-fd-front-0.jpg', 'ep24-fd-front-1.jpg', 'ep24-fd-front-2.jpg', 'ep24-fd-front-3.jpg', 'ep24-fd-prince-0.jpg', 'ep24-fd-prince-1.jpg', 'ep24-fd-prince-2.jpg', 'ep24-fd-prince-3.jpg', 'ep24-fd-quill-0.jpg', 'ep24-fd-quill-1.jpg', 'ep24-fd-quill-2.jpg', 'ep24-fd-quill-3.jpg', 'ep24-fd-shakes-0.jpg', 'ep24-fd-shakes-1.jpg', 'ep24-fd-shakes-2.jpg', 'ep24-fd-shakes-3.jpg', 'ep24-fd-shakes-on-0.jpg', 'ep24-fd-shakes-on-1.jpg', 'ep24-fd-shakes-on-2.jpg', 'ep24-fd-shakes-on-3.jpg', 'ep24-fe-adige-0.jpg', 'ep24-fe-adige-1.jpg', 'ep24-fe-adige-2.jpg', 'ep24-fe-adige-3.jpg', 'ep24-fe-aerial-0.jpg', 'ep24-fe-aerial-1.jpg', 'ep24-fe-aerial-2.jpg', 'ep24-fe-aerial-3.jpg', 'ep24-fe-band-0.jpg', 'ep24-fe-band-1.jpg', 'ep24-fe-band-2.jpg', 'ep24-fe-band-3.jpg', 'ep24-fe-bells-0.jpg', 'ep24-fe-bells-1.jpg', 'ep24-fe-bells-2.jpg', 'ep24-fe-bells-3.jpg', 'ep24-fe-free-0.jpg', 'ep24-fe-free-1.jpg', 'ep24-fe-free-2.jpg', 'ep24-fe-free-3.jpg', 'ep24-fe-golden-0.jpg', 'ep24-fe-golden-1.jpg', 'ep24-fe-golden-2.jpg', 'ep24-fe-golden-3.jpg', 'ep24-fe-rockets-0.jpg', 'ep24-fe-rockets-1.jpg', 'ep24-fe-rockets-2.jpg', 'ep24-fe-rockets-3.jpg', 'ep24-ff-ben-par-nur-0.jpg', 'ep24-ff-ben-par-nur-1.jpg', 'ep24-ff-ben-par-nur-2.jpg', 'ep24-ff-ben-par-nur-3.jpg', 'ep24-ff-company-0.jpg', 'ep24-ff-company-1.jpg', 'ep24-ff-company-2.jpg', 'ep24-ff-company-3.jpg', 'ep24-ff-free-0.jpg', 'ep24-ff-free-1.jpg', 'ep24-ff-free-2.jpg', 'ep24-ff-free-3.jpg', 'ep24-ff-merc-tyb-0.jpg', 'ep24-ff-merc-tyb-1.jpg', 'ep24-ff-merc-tyb-2.jpg', 'ep24-ff-merc-tyb-3.jpg', 'ep24-ff-shakes-0.jpg', 'ep24-ff-shakes-1.jpg', 'ep24-ff-shakes-2.jpg', 'ep24-ff-shakes-3.jpg', 'ep24-ff-twelve-0.jpg', 'ep24-ff-twelve-1.jpg', 'ep24-ff-twelve-2.jpg', 'ep24-ff-twelve-3.jpg']
for f_ in reversed(NEWFIN):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 24; t['cap'] = 'new · the curtain call'; tray.insert(0, t)
# 26 Dec: more Verona aerials (Moon Racer tour, sets B and C) — the city at the top of the Prologue · I.1 tray, the country
# (hills, the Po plain, Lake Garda, the mountains) at the top of the V.1 tray for Romeo's ride to Mantua
VRBC = ['ep01-vrb-panorama-0.jpg', 'ep01-vrb-panorama-1.jpg', 'ep01-vrb-panorama-2.jpg', 'ep01-vrb-panorama-3.jpg', 'ep01-vrb-sanpietro-0.jpg', 'ep01-vrb-sanpietro-1.jpg', 'ep01-vrb-sanpietro-2.jpg', 'ep01-vrb-sanpietro-3.jpg', 'ep01-vrb-theatre-0.jpg', 'ep01-vrb-theatre-1.jpg', 'ep01-vrb-theatre-2.jpg', 'ep01-vrb-theatre-3.jpg', 'ep01-vrb-walls-0.jpg', 'ep01-vrb-walls-1.jpg', 'ep01-vrb-walls-2.jpg', 'ep01-vrb-walls-3.jpg', 'ep22-vrc-baldo-0.jpg', 'ep22-vrc-baldo-1.jpg', 'ep22-vrc-baldo-2.jpg', 'ep22-vrc-baldo-3.jpg', 'ep22-vrc-country-0.jpg', 'ep22-vrc-country-1.jpg', 'ep22-vrc-country-2.jpg', 'ep22-vrc-country-3.jpg', 'ep22-vrc-garda-far-0.jpg', 'ep22-vrc-garda-far-1.jpg', 'ep22-vrc-garda-far-2.jpg', 'ep22-vrc-garda-far-3.jpg', 'ep22-vrc-hills-0.jpg', 'ep22-vrc-hills-1.jpg', 'ep22-vrc-hills-2.jpg', 'ep22-vrc-hills-3.jpg', 'ep22-vrc-lessini-0.jpg', 'ep22-vrc-lessini-1.jpg', 'ep22-vrc-lessini-2.jpg', 'ep22-vrc-lessini-3.jpg', 'ep22-vrc-po-plain-0.jpg', 'ep22-vrc-po-plain-1.jpg', 'ep22-vrc-po-plain-2.jpg', 'ep22-vrc-po-plain-3.jpg', 'ep22-vrc-torricelle-0.jpg', 'ep22-vrc-torricelle-1.jpg', 'ep22-vrc-torricelle-2.jpg', 'ep22-vrc-torricelle-3.jpg', 'ep22-vrc-valley-0.jpg', 'ep22-vrc-valley-1.jpg', 'ep22-vrc-valley-2.jpg', 'ep22-vrc-valley-3.jpg', 'ep22-vrc-valpolicella-0.jpg', 'ep22-vrc-valpolicella-1.jpg', 'ep22-vrc-valpolicella-2.jpg', 'ep22-vrc-valpolicella-3.jpg']
for f_ in reversed(VRBC):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = int(f_[2:4]); t['cap'] = 'new · Verona from the air' if f_.startswith('ep01') else 'new · the country around Verona'; tray.insert(0, t)
# 26 Dec (sessions 192-197): V.3 pastes A-F (Michelangelo) — the takes not placed, at the top of the V.3 tray
import os as _os
NEW192 = ['ep24-%s-%d.jpg' % (k, i) for k in ('a-free','a-est','a-walk','a-page','a-strew','a-close','a-torch','b-free','b-mattock','b-letter','b-hide','b-door','b-confront','b-fight','c-free','c-paris-fallen','c-vault','c-kneel','c-tybalt','c-weep','c-vial','d-free','d-friar-graves','d-tells','d-swords','d-friar-enters','d-juliet','d-watch-run','e-free','e-watch','e-balthasar','e-friar-held','e-prince','e-capulets','e-montague','f-free','f-confess','f-letter','f-hands','f-statues','f-prince-mourners','f-monument') for i in range(4)]
for f_ in reversed(NEW192):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 24; t['cap'] = 'new · V.3 the tomb'; tray.insert(0, t)
# 26 Dec: the Verona aerial tour paintings (Moon Racer's interactive tour) — the ones not placed, at the top of their scene trays
VRA = [('ep01-vra-%s.jpg' % n, 1) for n in ('free-0', 'free-1', 'free-2', 'arena-2', 'arena-3', 'castelvecchio-0', 'castelvecchio-1', 'castelvecchio-3')] + \
      [('ep09-vra-pontepietra-0.jpg', 9), ('ep09-vra-arena2-1.jpg', 9), ('ep12-vra-pontepietra-3.jpg', 12), ('ep12-vra-arena2-2.jpg', 12), ('ep12-vra-arena2-3.jpg', 12), ('ep24-vra-sanzeno-0.jpg', 24), ('ep24-vra-sanzeno-2.jpg', 24)]
for f_, ep_ in reversed(VRA):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = ep_; t['cap'] = 'new · Verona from the air'; tray.insert(0, t)
# 25 Dec (session 187): V.2 paste A (Leonardo)
NEW187 = ['ep23-%s-%d.jpg' % (k, i) for k in ('a-letter', 'a-meet', 'a-free', 'a-plague-house', 'a-road', 'a-knock', 'a-crowbar') for i in range(4)]
for f_ in reversed(NEW187):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 23; t['cap'] = 'new · V.2 the letter'; tray.insert(0, t)
# 25 Dec (sessions 185/186): V.1 pastes A and B (Leonardo)
NEW185 = ['ep22-%s-%d.jpg' % (k, i) for k in ('a-defy', 'a-free', 'a-funeral', 'a-mantua', 'a-news', 'a-rides-in', 'a-street', 'b-alley', 'b-apothecary', 'b-free', 'b-gold', 'b-leaves', 'b-shop', 'b-vial') for i in range(4)]
for f_ in reversed(NEW185):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 22; t['cap'] = 'new · V.1 Mantua'; tray.insert(0, t)
# 25 Dec (sessions 182-184): IV.5 pastes A-C (Leonardo)
NEW182 = ['ep21-%s-%d.jpg' % (k, i) for k in ('a-capulet', 'a-gown', 'a-lady-rushes', 'a-lady-weeps', 'a-nurse-curtains', 'a-nurse-wails', 'b-arrive', 'b-black-cloth', 'b-capulet-paris', 'b-free', 'b-friar', 'b-paris', 'b-rosemary', 'c-dinner', 'c-free', 'c-laughing', 'c-lute', 'c-peter-pleads', 'c-peter-sings', 'c-put-up') for i in range(4)]
for f_ in reversed(NEW182):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 21; t['cap'] = 'new · IV.5 the mourning'; tray.insert(0, t)
# 25 Dec (session 181): IV.4 paste A
NEW181 = ['ep20-%s-%d.jpg' % (k, i) for k in ('a-dawn-hall', 'a-logs', 'a-free', 'a-keys', 'a-capulet', 'a-servants', 'a-musicians') for i in range(4)]
for f_ in reversed(NEW181):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 20; t['cap'] = 'new · IV.4 before dawn'; tray.insert(0, t)
# 25 Dec (sessions 179/180): IV.3 pastes A and B
NEW179 = ['ep19-%s-%d.jpg' % (k, i) for k in ('a-alone', 'a-dagger', 'a-fear', 'a-free', 'a-gowns', 'a-mother', 'a-vial', 'b-curtains', 'b-drinks', 'b-empty-vial', 'b-ghost', 'b-terror', 'b-vault') for i in range(4)]
for f_ in reversed(NEW179):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 19; t['cap'] = 'new · IV.3 the potion'; tray.insert(0, t)
# 25 Dec (session 178): IV.2 paste A
NEW178 = ['ep18-%s-%d.jpg' % (k, i) for k in ('a-servants', 'a-list', 'a-nurse', 'a-free', 'a-cook', 'a-kitchen') for i in range(4)]
for f_ in reversed(NEW178):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 18; t['cap'] = 'new · IV.2 the bustle'; tray.insert(0, t)
# 25 Dec (session 177): IV.2 paste B
NEW177 = ['ep18-%s-%d.jpg' % (k, i) for k in ('b-kneels', 'b-runner', 'b-comes-home', 'b-free', 'b-beams', 'b-window', 'b-stair') for i in range(4)]
for f_ in reversed(NEW177):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 18; t['cap'] = 'new · IV.2 the hall'; tray.insert(0, t)
# 25 Dec (sessions 174/175): IV.1 paste A and the rest of B and C
NEW174 = ['ep17-%s-%d.jpg' % (k, i) for k in ('a-cell', 'a-free', 'a-friar-paris', 'a-juliet-close', 'a-juliet-door', 'a-paris-bows', 'a-paris-close', 'b-dagger', 'b-free', 'b-hold', 'b-paris-goes', 'b-shuts-door', 'c-free', 'c-shelf') for i in range(4)]
for f_ in reversed(NEW174):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 17; t['cap'] = 'new · IV.1 the cell'; tray.insert(0, t)
# 25 Dec (session 176): IV.1 pastes B and C in part, the rest at the top of the IV.1 tray
NEW176 = ['ep17-%s-%d.jpg' % (k, i) for k in ('b-friar-brow', 'b-pleads', 'c-vault', 'c-vial', 'c-hand', 'c-mantua-road', 'c-leaves') for i in range(4)]
for f_ in reversed(NEW176):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 17; t['cap'] = 'new · IV.1 the potion'; tray.insert(0, t)
# 25 Dec (sessions 169-173): III.5 pastes A-E, the rest at the top of the III.5 tray
NEW169 = ['ep16-%s-%d.jpg' % (k, i) for k in ('a-gallery', 'a-juliet', 'a-lark', 'a-nightingale', 'a-orchard', 'a-romeo', 'a-streaks', 'b-climb', 'b-free', 'b-juliet-reach', 'b-ladder', 'b-nurse', 'b-romeo-away', 'b-romeo-grass', 'c-chamber', 'c-lady-close', 'c-lady-enters', 'c-lady-stair', 'c-together', 'c-vial', 'c-weeping', 'd-bursts', 'd-free', 'd-kneels', 'd-lady-turns', 'd-nurse-defends', 'd-points', 'd-roars', 'e-cloak', 'e-close', 'e-door', 'e-free', 'e-nurse-shrug', 'e-sinks', 'e-stares') for i in range(4)]
for f_ in reversed(NEW169):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 16; t['cap'] = 'new · III.5 dawn and the chamber'; tray.insert(0, t)
# 25 Dec (session 168): III.4 paste A, the rest at the top of the III.4 tray
NEW168 = ['ep15-a-%s-%d.jpg' % (k, i) for k in ('free', 'paris-leave', 'door', 'laugh', 'palazzo', 'stair', 'capulet-paris') for i in range(4)]
for f_ in reversed(NEW168):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 15; t['cap'] = 'new · III.4 the hall'; tray.insert(0, t)
# 25 Dec (sessions 164/165): III.3 pastes A and B, the rest at the top of the III.3 tray
NEW164 = ['ep14-%s-%d.jpg' % (k, i) for k in ('c-door', 'c-hiding', 'c-asks', 'c-friar-hurries', 'c-free', 'c-nurse-door', 'c-nurse-looks', 'd-free', 'd-counsel', 'd-ring', 'd-sword', 'd-hope', 'd-mantua', 'd-blessing', 'a-romeo-close', 'a-friar-door', 'a-friary', 'a-free', 'a-friar-tells', 'a-romeo-out', 'a-cell', 'b-friar-book', 'b-herbs', 'b-knees', 'b-free', 'b-floor', 'b-points', 'b-hair') for i in range(4)]
for f_ in reversed(NEW164):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 14; t['cap'] = 'new · III.3 the cell'; tray.insert(0, t)
# 25 Dec (sessions 160/161): III.2 pastes A and B, the rest at the top of the III.2 tray
NEW160 = ['ep13-%s-%d.jpg' % (k, i) for k in ('c-stair', 'c-wail', 'c-door', 'c-free', 'c-cords', 'c-turns', 'c-stricken', 'd-sinks', 'd-anger', 'd-ring', 'd-nurse-weeps', 'd-free', 'd-candle', 'd-cords', 'a-sky', 'a-window', 'a-free', 'a-pacing', 'a-sunset', 'a-star', 'a-swifts', 'b-candle', 'b-gaze', 'b-palazzo', 'b-waiting', 'b-lamps', 'b-stars', 'b-free') for i in range(4)]
for f_ in reversed(NEW160):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 13; t['cap'] = 'new · III.2 the chamber'; tray.insert(0, t)
# 25 Dec (sessions 146/147): III.1 pastes A and B, the rest at the top of the III.1 tray
NEW146 = ['ep12-%s-%d.jpg' % (k, i) for k in ('r-duel', 'r-tybalt-back', 'r-blades', 'r-storm', 'r-free-a', 'r-falls', 'r-alone', 'r-still', 'r-houses', 'r-free-b', 'r-away', 'r-runs', 'r-fool', 'r-prince', 'd-romeo-between', 'd-free', 'd-capulets-run', 'd-duel', 'd-laughing', 'd-ring', 'd-thrust', 'e-doorway', 'e-page', 'e-free', 'e-stagger', 'e-plague', 'e-grim', 'e-holds', 'f-fury', 'f-fight', 'f-tybalt-back', 'f-benvolio-grief', 'f-clouds', 'f-free', 'f-alone', 'g-away', 'g-duel', 'g-blades', 'g-runs', 'g-fool', 'g-free', 'g-still', 'h-prince', 'h-free', 'h-prince-rides', 'h-benvolio-tells', 'h-houses', 'h-citizens', 'h-lament', 'c-romeo-enters', 'c-tybalt-turns', 'c-tybalt-sneer', 'c-open-hands', 'c-mercutio-disgust', 'c-mercutio-draws', 'c-free', 'a-verona-noon', 'a-piazza-empty', 'a-strolling', 'a-tavern', 'a-fountain-tease', 'a-shutters', 'a-free', 'b-tybalt-enters', 'b-benvolio-alarm', 'b-unconcerned', 'b-over-shoulder', 'b-fiddle', 'b-townsfolk', 'b-free') for i in range(4)]
for f_ in reversed(NEW146):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 12; t['cap'] = 'new · III.1 the piazza'; tray.insert(0, t)
# 25 Dec (session 144): II.5 the Nurse's teasing, the rest at the top of the II.5 tray
NEW144 = ['ep10-n-%s-%d.jpg' % (k, i) for k in ('bench', 'back', 'plead', 'brow', 'news', 'run', 'garden-free') for i in range(4)]
for f_ in reversed(NEW144):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 10; t['cap'] = 'new · II.5 the Nurse'; tray.insert(0, t)
# 25 Dec (session 143): II.5 Juliet waiting, the rest at the top of the II.5 tray
NEW143 = ['ep10-w-%s-%d.jpg' % (k, i) for k in ('gate', 'bell', 'pacing', 'fountain', 'doves', 'street', 'garden-free') for i in range(4)]
for f_ in reversed(NEW143):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 10; t['cap'] = 'new · II.5 Juliet waits'; tray.insert(0, t)
# 25 Dec (sessions 141/142): II.3's long holds, the rest at the top of the II.3 tray
NEW141 = ['ep08-h-%s-%d.jpg' % (k, i) for k in ('dawn', 'basket', 'flower', 'stillroom', 'sunrise', 'weed', 'arrives', 'blessing', 'news', 'astonished', 'cheek', 'walk-out', 'dawn-free', 'garden-free') for i in range(4)]
for f_ in reversed(NEW141):
    hit = [t for t in tray if t['file'] == f_]
    if hit: t = hit[0]; tray.remove(t); t['ep'] = 8; t['cap'] = 'new · II.3 the Friar'; tray.insert(0, t)
if ONLY: tray = [t for t in tray if t.get('ep') in ONLY]
allf = list(dict.fromkeys([f for e in eps for s in e['spots'] for f in s['images']] + [t['file'] for t in tray]))


def fetch(f):
    out_ = os.path.join(thumbs, os.path.basename(src.get(f, f)) + '.%d.jpg' % TW)
    if not (os.path.exists(out_) and os.path.getsize(out_)):
        if f.endswith('.mp4'):   # 29 Dec: a clip shows its still (the picture it was made from) as its thumbnail
            twin = re.sub(r'(-[lcmb])?\.mp4$', '.jpg', f)
            try: data = GET(DOOR + twin).read()
            except Exception: return f, None
            Image.open(io.BytesIO(data)).convert('RGB').resize((TW, TH)).save(out_, quality=80); return f, out_
        try:
            data = open(src[f], 'rb').read() if f in src else GET(DOOR + f).read()
            Image.open(io.BytesIO(data)).convert('RGB').resize((TW, TH)).save(out_, quality=80)
        except Exception as e:
            print('miss', f, e); return f, None
    return f, out_


with cf.ThreadPoolExecutor(16) as ex: got = dict(ex.map(fetch, allf))
rows = (len(allf) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * TW, rows * TH)); idx = {}
for i, f in enumerate(allf):
    if got.get(f): sheet.paste(Image.open(got[f]), ((i % COLS) * TW, (i // COLS) * TH)); idx[f] = i
b = io.BytesIO(); sheet.save(b, 'JPEG', quality=58)
D = dict(eps=eps, tray=tray, tag=tag, idx=idx, cols=COLS, rows=rows, sprite='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())
html = T.replace('/*__DATA__*/', 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';')
open(out, 'w').write(html)
print('wrote', out, round(len(html) / 1e6, 1), 'MB;', sum(len(s['images']) for e in eps for s in e['spots']), 'placed;', len(tray), 'in the tray')
