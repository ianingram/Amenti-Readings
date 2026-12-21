# R&J I.2 · 21 Dec 2026. Ian: "Benvolio's voice sounds strange — didn't we address this earlier?" (we had, in I.1 only).
# Benvolio's five I.2 speeches re-voiced in his I.1 voice (Achird, conversational): scene-ep02-v2 + takes -> v3 + new marks.
# Kept: every other line, the gaps between lines (with their room), the tail.
import sys, json, subprocess, numpy as np
PICK = set(json.load(open('/tmp/ben2/pick.json')))
TAKES, EP, OUT = sys.argv[1], sys.argv[2], '/tmp/ben2'
SR = 44100
def dec(p, ch=2):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()
v = dec('/tmp/band/scene-ep02-v2.mp3')
m = v.mean(1); w = int(.05*SR); nf = len(m)//w
db = 20*np.log10(np.sqrt((m[:nf*w]**2).reshape(nf, w).mean(1)) + 1e-9)
E = json.load(open(EP)); mk = [x for x in E['cues'][0]['marks'] if x[0] >= 11]
role = {q['n']: q['role'] for q in E['cues']}
tags = json.load(open(TAKES + '/../sheet.json'))['tags']
take = {n: TAKES + '/%02d.wav' % (i+1) for i, n in enumerate(tags) if TAKES + '/%02d.wav' % (i+1) in PICK}
SH = 0.0; END = len(v)/SR
# voiced span of each spoken cue (v1b time): first and last frame within 26 dB of the cue's loudest
cues = []
for i, (n, t) in enumerate(mk):
    if role[n] == 'Stage directions': continue
    nxt = next((tt for nn, tt in mk[i+1:] if tt > t), END + SH)
    a, b = int((t-SH)*20), min(int((nxt-SH)*20), nf)
    seg = db[a:b]; on = np.where(seg > seg.max() - 26)[0]
    cues.append((n, (a+on[0])/20, (a+on[-1]+1)/20))
# room tone: the quietest 3 s between lines
best = None
for (n1, s1, e1), (n2, s2, e2) in zip(cues, cues[1:]):
    if s2 - e1 > 0.7:
        c = e1 + 0.2; lv = db[int(c*20):int((c+0.4)*20)].mean()
        if best is None or lv < best[0]: best = (lv, c)
room = v[int(best[1]*SR):int((best[1]+0.45)*SR)]
print('room tone at', round(best[1], 2), round(best[0], 1), 'dB')
def bed(nsamp):
    f = int(.2*SR); out = np.zeros((nsamp, 2), np.float32); p = 0; r = np.random.default_rng(5)
    while p < nsamp:
        o = int(r.integers(0, len(room)//3)); seg = room[o:].copy(); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
        k = min(len(seg), nsamp - p); out[p:p+k] += seg[:k]; p += len(seg) - f
    return out
def place(path, ref):
    # match the old lines: low-pass ~6 kHz, high-pass 100 Hz, a little stereo street reflection, same loudness
    r = subprocess.run(['ffmpeg','-v','error','-i',path,'-af',
        'highpass=f=100,lowpass=f=6200,lowpass=f=6800',
        '-f','f32le','-ac','1','-ar',str(SR),'-'], capture_output=True, check=True)
    y = np.frombuffer(r.stdout, np.float32).copy()
    # trim leading/trailing quiet
    ww = int(.02*SR); e = np.sqrt((y[:len(y)//ww*ww]**2).reshape(-1, ww).mean(1)); on = np.where(20*np.log10(e+1e-9) > -45)[0]
    y = y[on[0]*ww: (on[-1]+1)*ww]
    L = y.copy(); R = y.copy()
    for d, g in ((0.019, .16), (0.043, .10), (0.071, .06)):
        k = int(d*SR); L[k:] += g*y[:-k]
    for d, g in ((0.024, .15), (0.037, .11), (0.083, .05)):
        k = int(d*SR); R[k:] += g*y[:-k]
    s = np.stack([L, R], 1)
    def vdb(x):
        mm = x.mean(1); n_ = len(mm)//w; d_ = 20*np.log10(np.sqrt((mm[:n_*w]**2).reshape(n_, w).mean(1))+1e-9); return np.percentile(d_[d_ > d_.max()-20], 60)
    s *= 10**((vdb(ref) - vdb(s))/20)
    f = int(.015*SR); s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]
    return s.astype(np.float32)
first = cues[0][1]
parts = [v[:int(first*SR)]]; cmap = [(0.0, 0.0), (first, first)]; tpos = first; newmarks = {}
for i, (n, s, e) in enumerate(cues):
    nxt = cues[i+1][1] if i+1 < len(cues) else END
    if n in take:
        y = place(take[n], v[int(s*SR):int(e*SR)])
        y = y + bed(len(y))
    else:
        y = v[int(s*SR):int(e*SR)]
    newmarks[n] = tpos; parts.append(y); tpos += len(y)/SR; cmap.append((e, tpos))
    gap = v[int(e*SR):int(nxt*SR)]; parts.append(gap); tpos += len(gap)/SR; cmap.append((nxt, tpos))
    print(n, role[n][:8], 'old %.1f  new %.1f' % (e-s, len(y)/SR))
out = np.concatenate(parts)
out.astype(np.float32).tofile(OUT + '/v3.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',OUT+'/v3.f32','-b:a','128k',OUT+'/scene-ep02-v3.mp3'], check=True)
json.dump({'map': cmap, 'marks': newmarks}, open(OUT + '/cmap.json', 'w'))
print('length', round(END, 2), '->', round(len(out)/SR, 2))
