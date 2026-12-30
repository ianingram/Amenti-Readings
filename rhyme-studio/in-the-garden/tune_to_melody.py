# Juliet's sung lines set on Miles's written tune (the top note of each chord, an octave down in her register), her timing
# kept, a little of her own vibrato kept. From her untuned takes. (Ian, 30 Dec 2026: "a full auto tune pass")
import json, re, sys, subprocess, numpy as np, soundfile as sf, pyworld as pw, scipy.ndimage as nd, librosa
SONG, ORIG, CUR, DEST = sys.argv[1:5]; SR = 44100; BT = 60 / 92; FP = .005
src = open('build.py').read(); src = src[:src.index("# the harp")]
_argv = sys.argv; sys.argv = ['x', '/tmp/a36/In_the_Garden.xml', '/tmp/vsco/Strings/Harp', '/tmp/ngx']; exec(src); sys.argv = _argv
P1 = {}
for n in notes:
    if n['part'] == 'P1': P1.setdefault(round(n['on'], 3), []).append(n)
syls = []                                                        # (onset, syllable, melody midi)
for on in sorted(P1):
    ly = next((x['ly'].get('part1verse1') or x['ly'].get('part1verse0') for x in P1[on] if x['ly'].get('part1verse1') or x['ly'].get('part1verse0')), None)
    if ly and not re.match(r'^[23]\.', ly): syls.append((on, re.sub(r'^\d+\.\s*', '', ly).strip(), max(x['midi'] for x in notes if x['part'] == 'P1' and x['on'] <= on + 1e-6 < x['on'] + x['dur']) - 12))   # the top note sounding then
LINE0 = {'J-v1': 0, 'J-v2': 11, 'J-v3': 24, 'J-v4': 36, 'J-r1': 47, 'J-r2': 60, 'J-r3': 72, 'J-r4': 84}
ENDS = [11, 24, 36, 47, 60, 72, 84, 97]                         # where each line's syllables end (eighths)
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
S = json.load(open(SONG)); orig = load(ORIG); cur, _ = sf.read(CUR)
norm = lambda w: re.sub(r"[^a-z']", '', w.lower())
for cid, e0 in LINE0.items():
    c = next(x for x in S['clips'] if x['id'] == cid); e1 = ENDS[list(LINE0).index(cid)]
    ls = [s for s in syls if e0 - 1e-6 <= s[0] < e1 - 1e-6]
    # group the line's syllables into its words
    words = [w for w, o in c['words']]; groups = []; k = 0
    for w in words:
        target = norm(w); got = ''; g = []
        while k < len(ls) and (not got or len(got) < len(target)) and (not g or target.startswith(got + norm(ls[k][1])[:1]) or len(got) < len(target)):
            g.append(ls[k]); got += norm(ls[k][1]); k += 1
            if got == target or len(got) >= len(target): break
        groups.append(g)
    a, b = int(c['at'] * SR), int((c['at'] + c['len']) * SR); x = orig[a:b]
    f0, t = pw.harvest(x, SR, f0_floor=110, f0_ceil=800, frame_period=5); sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    v = f0 > 0; m = np.zeros_like(f0); m[v] = librosa.hz_to_midi(f0[v])
    st = [max(0., c['anchor'] + o * BT) for w, o in c['words']]; vend = np.where(v)[0][-1] * FP
    tgt = np.full(len(f0), np.nan); plan = []
    for i, g in enumerate(groups):
        if not g: continue
        s0 = st[i]; s1 = st[i + 1] if i + 1 < len(st) else vend
        if len(g) == 1: plan.append((s0, s1, g[0])); continue
        # split a word of several syllables at its quietest moments
        cuts = [s0]
        for j in range(1, len(g)):
            lo, hi = s0 + (s1 - s0) * (j - .35) / len(g), s0 + (s1 - s0) * (j + .35) / len(g)
            qs = np.arange(lo, hi, .01); en = [np.sum(x[int(q * SR):int((q + .02) * SR)] ** 2) for q in qs]
            cuts.append(qs[int(np.argmin(en))] if len(qs) else s0 + (s1 - s0) * j / len(g))
        cuts.append(s1)
        for j, sy in enumerate(g): plan.append((cuts[j], cuts[j + 1], sy))
    for s0, s1, sy in plan: tgt[int(s0 / FP):int(s1 / FP)] = sy[2]
    first = next(i for i in range(len(tgt)) if not np.isnan(tgt[i])); tgt[:first] = tgt[first]
    for i in range(1, len(tgt)):
        if np.isnan(tgt[i]): tgt[i] = tgt[i - 1]
    tgt = nd.uniform_filter1d(tgt, size=14, mode='nearest')
    slow = m.copy(); runs = [r for r in np.split(np.arange(len(m)), np.where(np.diff(v.astype(int)) != 0)[0] + 1) if v[r[0]] and len(r) > 3]
    for r in runs: slow[r] = nd.uniform_filter1d(m[r], size=min(len(r), 24), mode='nearest')
    new = f0.copy(); new[v] = librosa.midi_to_hz(tgt[v] + np.clip(m[v] - slow[v], -.5, .5) * .6)
    y = pw.synthesize(new, sp, ap, SR, frame_period=5)[:len(x)]; y = np.pad(y, (0, len(x) - len(y))); y *= np.sqrt(np.mean(x ** 2)) / np.sqrt(np.mean(y ** 2))
    cur[a:b, 0] = y; cur[a:b, 1] = y
    print(f"{cid}: " + ' '.join(f"{sy[1]}={librosa.midi_to_note(sy[2])}" for _, _, sy in plan) + f"  (her take sat around {librosa.midi_to_note(np.median(m[v]))})")
sf.write(DEST, cur, SR)
