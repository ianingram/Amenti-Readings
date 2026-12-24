# R&J I.5 · the hook, beat-locked (24 Dec 2026, Ian: "the timing on the hook is not so good — get a DJ to remix it").
# Each of the lead's own takes is quantized like a DJ would (Rubber Band, time only — pitch untouched): the line keeps
# his own phrasing, scaled so its last "love" lands on the bar's beat LAST and its first word on the downbeat, then every
# word is snapped to the nearest eighth note at 120 BPM. (Pinning every syllable to the flute's rhythm squeezed his words
# three or four times — tried and dropped.) Word starts come from a transcriber's word times, snapped to real onsets.
import json, subprocess, numpy as np, soundfile as sf, librosa, os
from faster_whisper import WhisperModel
Q = json.load(open('/tmp/hk2/qa.json')); OUT = '/tmp/hk2/warped'; os.makedirs(OUT, exist_ok=True)
BEAT = .5
LAST = {'A': 7.0, 'B': 6.0}; Q8 = .5           # beats; snap to eighths (half a beat)
TAILMAX = {'A': .7, 'B': 1.6}
m = WhisperModel('small.en', compute_type='int8'); rep = {}
for tag in ('A1/1', 'A1/2', 'A2/1', 'A2/2', 'B/2'):
    y, sr = sf.read(Q[tag]['f']); y = (y.mean(1) if y.ndim > 1 else y).astype(np.float32)
    y16 = librosa.resample(y, orig_sr=sr, target_sr=16000)
    ws = [w.start for s in m.transcribe(y16, word_timestamps=True)[0] for w in s.words]
    on = librosa.onset.onset_detect(y=y16, sr=16000, units='time', backtrack=True)
    src = []
    for i, w in enumerate(ws):
        c = [o for o in on if w - .12 <= o <= w + .25 and (not src or o > src[-1] + .1)]
        src.append(min(c, key=lambda o: abs(o - (w + .05))) if c else max(w, (src[-1] + .1) if src else 0))
    k = LAST[tag[0]] / (src[-1] - src[0]) * 1.0; g = [0.0]
    for x in src[1:-1]:
        b = round((x - src[0]) * k / Q8) * Q8; g.append(max(b, g[-1] + Q8))
    g.append(LAST[tag[0]]); g = [b * 1 for b in g]
    g = [b / BEAT * BEAT for b in g]      # in beats
    e = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]; last = np.where(e > e.max() * .03)[0][-1] * 256 / sr + .15
    pre = min(.06, src[0]); tail = min(last - src[-1], TAILMAX[tag[0]])  # the last word keeps its own length
    pts = [(src[0] - pre, 0)] + [(s, b * BEAT + pre) for s, b in zip(src, g)] + [(src[-1] + tail, g[-1] * BEAT + pre + tail)]
    a0 = int((src[0] - pre) * sr); seg = y[a0:int((src[-1] + tail) * sr)]
    sf.write('/tmp/hk2/_in.wav', seg, sr)
    with open('/tmp/hk2/_map.txt', 'w') as f:
        for s, t in pts[1:-1]: f.write('%d %d\n' % (int((s - (src[0] - pre)) * sr), int(t * sr)))
    D = pts[-1][1]
    subprocess.run(['rubberband', '-q', '--fine', '-D', '%.4f' % D, '--timemap', '/tmp/hk2/_map.txt', '/tmp/hk2/_in.wav',
                    '%s/%s.wav' % (OUT, tag.replace('/', '-'))], check=True)
    rep[tag] = dict(pre=pre, src=[round(s, 2) for s in src], grid=g, ratio=[round((g[i + 1] - g[i]) * BEAT / (src[i + 1] - src[i]), 2) for i in range(len(g) - 1)])
    print(tag, rep[tag])
json.dump(rep, open('%s/warp.json' % OUT, 'w'))
