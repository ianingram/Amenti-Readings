# Seam splice: archived measures + one new take for the split pair, joined with the engine's rests.
# python3 splice.py <ep> <cue> <take.wav> <out.mp3>
import json, sys, subprocess, numpy as np, soundfile as sf
ep, cue, take, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
plan = json.load(open('/tmp/seamplan.json'))[f'{ep}:{cue}']; k = plan['k']
m = json.load(open(f'/tmp/fv/{ep}/manifest.json')); c = [x for x in m['cues'] if x['n'] == cue][0]; ch = c['chunks']
SR = 24000
def load(p):
    a, sr = sf.read(p, dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    if sr != SR:
        a = np.interp(np.arange(0, len(a) * SR / sr) * sr / SR, np.arange(len(a)), a).astype('float32')
    return a
def trim(a, th=0.004):
    i = np.where(np.abs(a) > th)[0]
    return a[max(0, i[0] - 240): i[-1] + 480] if len(i) else a
parts = []
i = 0
while i < len(ch):
    if i == k:
        a = trim(load(take)); rest = ch[k + 1]['rest']; i += 2
    else:
        a = load(f"/tmp/fv/{ep}/voice/{ch[i]['file']}"); rest = ch[i]['rest']; i += 1
    parts += [a, np.zeros(int(rest * SR), 'float32')]
y = np.concatenate(parts[:-1])
# match the new piece's level to its neighbours
sf.write('/tmp/seam/tmp.wav', y, SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/seam/tmp.wav', '-ar', '44100', '-ac', '1', '-b:a', '128k', out], check=True)
print(out, round(len(y) / SR, 1), 's')
