# Meet Me at Zeno instrumental: the sung melody, pitch-tracked from the song's own takes (voices-86477b8d.mp3),
# every Juliet and Romeo line placed at its beat, snapped to A minor (G and G# both allowed). Writes /tmp/zi/melody.json.
import json, numpy as np, librosa, subprocess
S = json.load(open('/home/claude/Amenti-Readings/rhyme-studio/song-two/song.json')); B = 60 / S['bpm']
SR = 22050
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '/tmp/zi/voices-86477b8d.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)
SCALE = {9, 11, 0, 2, 4, 5, 7, 8}
def snap(m):
    r = int(round(m)); cands = [r + d for d in range(-2, 3) if (r + d) % 12 in SCALE]
    return min(cands, key=lambda c: abs(c - m))
out = []
skip = {'J-12'}                                 # taken out of the song (Ian)
for c in S['clips']:
    if c['who'] not in 'JR' or c['id'] in skip or not c.get('len'): continue
    seg = x[int(c['at'] * SR): int((c['at'] + c['len']) * SR)]
    f0, vf, _ = librosa.pyin(seg, fmin=80, fmax=900, sr=SR, frame_length=1024, hop_length=256)
    t = librosa.frames_to_time(np.arange(len(f0)), sr=SR, hop_length=256)
    mid = np.where(vf, librosa.hz_to_midi(np.nan_to_num(f0, nan=1.0)), np.nan)
    # notes: runs of voiced frames that stay on one snapped pitch
    cur = None
    for i in range(len(mid)):
        m = mid[i]; s_ = snap(m) if not np.isnan(m) else None
        if cur and (s_ is None or abs(s_ - cur[1]) >= 1):
            if t[i] - cur[0] >= 0.09: out.append([round(c['beat'] * B + cur[0] - c.get('anchor', 0), 3), cur[1], round(t[i] - cur[0], 3), c['id']])
            cur = None
        if s_ is not None and cur is None: cur = [t[i], s_]
    if cur and t[-1] - cur[0] >= 0.09: out.append([round(c['beat'] * B + cur[0] - c.get('anchor', 0), 3), cur[1], round(t[-1] - cur[0], 3), c['id']])
out.sort()
json.dump(out, open('/tmp/zi/melody.json', 'w'))
for who in 'JR':
    ms = [n[1] for n in out if n[3].startswith(who)]
    print(who, len(ms), 'notes, median', np.median(ms), 'range', min(ms), max(ms))
