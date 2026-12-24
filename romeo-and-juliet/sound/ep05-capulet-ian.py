# R&J I.5 · Capulet's lines with the quarrel, timed to Ian's own reading (23 Dec 2026: "ok let me read the uncles part").
# Ian's recording is transcribed with word times; each of Capulet's phrases takes Ian's length (the cast take sped up or
# slowed within 0.8–1.25 so the voice stays natural), Ian's pauses between phrases (at least 0.75 s after "mutiny" and
# after "among my guests", his own earlier note), and a little of Ian's loudness from phrase to phrase (half his swing,
# at most ±4 dB). The voice is Capulet's; the timing is Ian's. Takes: sheets rj-i5-capulet-c/-d/-goto.
import json, subprocess, numpy as np, soundfile as sf, sys
SR = 24000
IAN = json.load(open('/tmp/ian/ianmap.json'))
IAN['22a'] = dict(a=0.0, b=2.18, db=-11); IAN['22b'] = dict(a=3.18, b=4.8, db=-13)   # his second take of the opening
Q = {}
for f in ('/tmp/capc/qa.json', '/tmp/capg/qa.json', '/tmp/capdd/qa.json', '/tmp/capr/qa.json'): Q.update(json.load(open(f)))
CUES = {'22': [('22a', 'cap-22a/1'), ('22b', 'cap-22b/2')],
        '24': [('24', 'cap-24/2')],
        '26': [('26a', 'cap-26a/1'), ('26b', 'cap-26b/1'), ('26c', 'cap-26c/2'), ('26d', 'cap-26d/1'), ('26e', 'cap-26e/2'),
               ('26f', 'cap-26f/2'), ('26g', 'cap-26g/1'), ('26h', 'cap-26h/2'), ('26i', 'cap-26i/2'), ('26j', 'cap-26j/2')],
        '28': [('28a', 'cap-28aR/2'), ('28b', 'cap-28bF/1'), ('28c', 'cap-28cF/1'), ('28d', 'cap-28d/1'), ('28e', 'cap-28e/1'),
               ('28f', 'cap-28f/1'), ('28g', 'cap-28g/1')],
        '30': [('30a', 'cap-30aF/3'), ('30b', 'cap-30b/2'), ('30c', 'cap-30c/2'), ('30d', 'cap-30d/2'), ('30e', 'cap-30e/1'),
               ('30f', 'cap-30f/1'), ('30g', 'cap-30g/2'), ('30h', 'cap-30h/2'), ('30i', 'cap-30i/2'), ('30j', 'cap-30j/1'), ('30k', 'cap-30k/1')]}
MINBEAT = {'28e': .75, '28f': .75, '28a': .8}
# Ian, 23 Dec: "HE SHALL BE ENDURED — this is where the uncle turns the tables on Tybalt": roared, every word hammered out,
# never sped up, and a beat after it
TMAX = {'28a': 1.0}
def trim(y):
    w = int(.01 * SR); e = np.sqrt((y[:len(y) // w * w].reshape(-1, w) ** 2).mean(1)); on = np.where(e > e.max() * .04)[0]
    a = max(0, (on[0] - 3) * w); b = min(len(y), (on[-1] + 8) * w); y = y[a:b].copy(); r = int(.03 * SR); y[-r:] *= np.linspace(1, 0, r); return y
def tempo(y, f):
    if abs(f - 1) < .02: return y
    sf.write('/tmp/cape/t.wav', y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/cape/t.wav', '-filter:a', 'atempo=%.4f' % f, '-ar', str(SR), '/tmp/cape/t2.wav'], check=True)
    return sf.read('/tmp/cape/t2.wav')[0]
out = {}
for cue, ph in CUES.items():
    med = np.median([IAN[p]['db'] for p, _ in ph]); parts = []
    for i, (p, tag) in enumerate(ph):
        y, sr = sf.read(Q[tag]['f']); y = y.mean(1) if y.ndim > 1 else y; assert sr == SR
        y = trim(y); ian = IAN[p]['b'] - IAN[p]['a']
        f = float(np.clip(len(y) / SR / max(ian, .1), .8, TMAX.get(p, 1.25))); y = tempo(y, f)
        g = float(np.clip(.5 * (IAN[p]['db'] - med), -4, 4)); y = y * 10 ** (g / 20)
        parts.append(y)
        if i < len(ph) - 1:
            # Ian's start-to-start time sets the pause: whatever of his slot this line does not fill (his word times are
            # sometimes short where the transcript slipped, so the line can run over his end into the pause)
            slot = IAN[ph[i + 1][0]]['a'] - IAN[p]['a']; gap = float(np.clip(slot - len(y) / SR, .2, 1.6)); gap = max(gap, MINBEAT.get(p, 0))
            parts.append(np.zeros(int(gap * SR)))
        print(cue, p, tag, 'take %.2f ian %.2f tempo %.2f gain %+.1f' % (len(y) / SR * f, ian, f, g), ('gap %.2f' % gap) if i < len(ph) - 1 else '')
    y = np.concatenate(parts).astype(np.float32); fn = '/tmp/cape/cap%s-ian.wav' % cue; sf.write(fn, y, SR); out[cue] = fn
json.dump(out, open('/tmp/cape/tk.json', 'w'))
