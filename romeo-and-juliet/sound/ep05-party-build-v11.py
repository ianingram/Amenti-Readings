# R&J I.5 v13 · 23 Dec 2026: Ian's new hook (A lead / B in harmony) and a flute and piccolo in the band.
# R&J I.5 v12 · 23 Dec 2026: the hook sung in three-part harmony (Ian: "the musicians' voices should harmonize").
# R&J I.5 v11 · 23 Dec 2026 (Ian: "the star crossed lover song starts in the wrong place… it should start after the welcome
# and before the two old men sit down to talk"): the scene now opens on the arrivals only (40 s: carriages and horses,
# chat outside, the band warming up behind the shut doors), then the servants and Capulet's welcome; the whole song is
# played in the hall at Shakespeare's own cue, "Music plays, and they dance", and the band plays on under the cousins.
# (Earlier: v7 · the party song opened the scene, and the band played on under it, Ian, 22 Dec 2026)
# Opening (72 bars, 144 s, before "Where's Potpan?"): carriages and horses arrive outside while the band starts smooth,
# heard through the doors; the ladies walk in; the doors open on the hook; verses 1-3 of the Prologue chanted by the
# lead singer, the hook "Star-crossed lover" in three voices, drums heavier each round, "do, do, do" over a snare roll,
# then the lift-off (synth kick, hats, saw bass, stabs) with the crowd cheering.
# Under the scene: the band plays on (party.groove) — through the wall under the servants and Capulet's welcome; full for
# a four-bar dance at "Music plays, and they dance" (4 bars opened in the scene); in the hall under the cousins and
# Romeo; loud enough that Tybalt and Capulet argue over it; full with heavy drums and the crowd under "If I profane";
# then muffled as the two slip away down the corridor, faint by "Have not saints lips"; back in the hall from the
# Nurse; ending on the band's last chord as the party breaks up ("More torches here!").
# Sources: VSCO 2 CE (CC0) and our synthesis (party.py); voices: Gemini Pro TTS (Puck lead, Sadachbia and Iapetus);
# BigSoundBank (CC0): crowd 3515, restaurant talk 3542/3376/0624, applause 0237/2363, cheering 0019/2479, chat outside
# 2970; library: horses walk up/halt/start/snort, cart, steps, palace night.
# usage: build.py <scene-ep05-v6.mp3> <marks05-v6.json> <out.mp3> <out marks.json>
import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as sg, librosa
sys.path.insert(0, '/tmp/party'); sys.path.insert(0, '/tmp/dream')
import scipy.signal
scipy.signal.fftconvolve = scipy.signal.oaconvolve
import resource
def mem(tag): print(tag, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'MB', flush=True)
import party as P
import dream as D
SR = P.SR; BAR = P.BAR; BEAT = P.BEAT; B = P.B
SRC, MK, OUT, OUTM = sys.argv[1:5]
LIB = '/tmp/fix4/lib/'; BSB = '/tmp/party/bsb/'
rng = np.random.default_rng(1222)
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def _filt(x, sos):
    x = np.asarray(x, np.float32); out = np.empty_like(x); zi = None; step = 10 * SR
    shp = (sos.shape[0], 2) + x.shape[1:]
    zi = np.zeros(shp)
    for a in range(0, len(x), step):
        y, zi = sg.sosfilt(sos, x[a:a + step], axis=0, zi=zi); out[a:a + step] = y
    return out
def lp(x, f, o=2): return _filt(x, sg.butter(o, f, 'low', fs=SR, output='sos'))
def hp(x, f, o=2): return _filt(x, sg.butter(o, f, 'high', fs=SR, output='sos'))
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def at_db(x, db):
    a = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); return x * (10 ** (db / 20) / rms(x[a > 1e-4]))
def st2(x): return np.stack([x, x], 1)
def fio(x, a, b):
    """fade in over a seconds and out over b seconds, whatever the length"""
    x = np.asarray(x, np.float32).copy(); n = len(x); ia = min(n, int(round(a * SR))); ib = min(n, int(round(b * SR)))
    if ia: x[:ia] *= np.linspace(0, 1, ia)
    if ib: x[n - ib:] *= np.linspace(1, 0, ib)
    return x
def far(x, cut=3500, tail=.9, wet=.45, pan=0.0, seed=7):
    """a sound well away from the microphone (Ian, 23 Dec: "far away from the mic"): low-passed, early reflections,
    a decaying tail, the direct sound pulled back; mono in, stereo out"""
    x = np.asarray(x, np.float32); x = x.mean(1) if x.ndim > 1 else x
    x = lp(hp(x, 160), cut); n = int(tail * SR); rng = np.random.default_rng(seed)
    ir = (rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / (n / 5.5))[:, None]).astype(np.float32); ir /= np.sqrt((ir ** 2).sum(0))
    out = np.zeros((len(x) + n, 2), np.float32)
    g = (1 - pan) / 2, (1 + pan) / 2
    for c in (0, 1): out[:len(x), c] += x * (.55 * (1 - wet)) * (1.4 * g[c] if pan else 1)
    for d, a in ((.019, .3), (.033, .25), (.057, .2), (.089, .15)):
        k = int(d * SR); out[k:k + len(x), 0] += x * a; out[k + 37:k + 37 + len(x), 1] += x * a
    for c in (0, 1): rv = sg.oaconvolve(x, ir[:, c])[:len(out)]; out[:len(rv), c] += rv * wet
    return out
def put(buf, x, t):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n]
def env_curve(points, N):
    """points [(t, value)] -> per-sample curve, linear between points"""
    tt = np.arange(N) / SR; ts, vs = zip(*points); return np.interp(tt, ts, vs).astype(np.float32)
def trim(y, th=-42):
    w = int(.01 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > th)[0]
    return y[max(0, on[0] - 1) * w:(on[-1] + 2) * w]
def tempo(y, r):
    sf.write('/tmp/party/_t.wav', y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/party/_t.wav', '-af', 'atempo=%.4f' % r, '/tmp/party/_t2.wav'], check=True)
    return sf.read('/tmp/party/_t2.wav', dtype='float32')[0]
def fit(y, L):
    y = trim(y); d = len(y) / SR
    return tempo(y, min(1.3, d / L)) if d > L else y
def grains(src, dur, lo=.6, hi=1.8, cut=1500, seed=0):
    """talk without words: shuffled grains of a crowd recording, low-passed"""
    r = np.random.default_rng(seed); x = src; out = np.zeros(int(dur * SR) + SR, np.float32); t = 0
    while t < dur:
        g = r.uniform(lo, hi); n = int(g * SR); a = r.integers(0, len(x) - n); seg = x[a:a + n].copy()
        f = int(.08 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        put(out, seg, t); t += g - .08
    return lp(out[:int(dur * SR)], cut)

# ── the song: band stems → a stage at the far end of the hall ─────────────────────────────────────────────────
TG = {'lute': -27, 'str': -30, 'solo': -27, 'bass': -27, 'drum': -20, 'synth': -25, 'flute': -28, 'corps': -15, 'tom': -15}   # 23 Dec: the drum corps, up front (Ian: "I did not hear much percussion"), and the drums up 1 dB
def band_mix(st):
    out = 0
    for k, x in st.items():
        nz = np.abs(x) > 1e-5
        if nz.sum() == 0: continue
        out = out + x * (10 ** (TG[k] / 20) / rms(x[nz]))
    return out
song_st, SONG_L = P.song()
band = D.place_hall(band_mix(song_st))
N0 = int(SONG_L * SR)
mem('band')
band = band[:N0 + 2 * SR]
# the lift-off must land bigger than the build: +5 dB from the drop to the end
lift_g = env_curve([(0, 1), (S0 := P.SECTIONS['lift'] * BAR - .05, 1), (S0 + .05, 1.78), (999, 1.78)], len(band))
band = band * lift_g[:, None]

# the singer and the band's voices
QA = json.load(open('/tmp/party/qa.json'))
LEAD = {1: 2, 2: 2, 3: 2, 4: 1, 5: 2, 6: 2, 7: 2, 8: 1, 9: 1, 10: 2, 11: 1, 12: 1}
def wav(tag): return dec(QA[tag]['f'], 1)[:, 0]          # the takes are 24 kHz: decode at the mix rate
def sing_voice(y, wet=.09, pan=0.0):
    y = B.hp(y, 120); y = B.lp(y, 8000, 2)
    out = np.zeros((len(y) + int(2 * SR), 2), np.float32)
    out[:len(y), 0] += y * (1 - pan) * .85; out[:len(y), 1] += y * (1 + pan) * .85
    for d, gg, p in [(.019, .28, -.4), (.031, .24, .5), (.052, .18, -.2), (.08, .14, .3)]:
        i = int(d * SR); z = B.lp(y, 5000) * gg
        out[i:i + len(y), 0] += z * (1 - p) / 2; out[i:i + len(y), 1] += z * (1 + p) / 2
    for ch, sd in ((0, 3), (1, 9)):
        r = np.random.default_rng(sd); rt = 1.5; n = int(rt * SR); tt = np.arange(n) / SR
        ir = B.lp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 3600); ir /= np.sqrt(np.sum(ir ** 2))
        w = sg.fftconvolve(y, ir)[:len(out)]; out[:len(w), ch] += w * wet
    return out
vox = np.zeros((N0 + 4 * SR, 2), np.float32)
VDB = -20.0
S = P.SECTIONS
for v, sec in enumerate(('v1', 'v2', 'v3')):
    for k in range(4):
        n = v * 4 + k + 1; y = fit(wav('lead-%02d/%d' % (n, LEAD[n])), 3.7)
        put(vox, at_db(sing_voice(y), VDB), (S[sec] + 2 * k) * BAR - .03)
# 24 Dec (Ian: "forget all the pitch shifting in the hook… it sounds like a computer"): the hook is the lead singer's
# own takes, as he sang them — no re-pitching. Each line is trimmed, its inner pauses closed up to 0.15 s, and sped
# up (tempo only, never pitch) by at most 1.25 to sit in its two bars, starting on the downbeat.
HK = json.load(open('/tmp/hk2/qa.json'))
def raw_line(tag, fit=2 * BAR - .1):
    y = dec(HK[tag]['f'], 1)[:, 0]
    w = int(.02 * SR); n = len(y) // w; e = np.sqrt((y[:n * w].reshape(n, w) ** 2).mean(1)); th = e.max() * .05
    on = np.where(e > th)[0]; y = y[max(0, (on[0] - 2) * w):(on[-1] + 6) * w]
    e = e[max(0, on[0] - 2):on[-1] + 6]; keep = np.ones(len(e), bool); run = 0
    for q in range(len(e)):
        run = run + 1 if e[q] <= th else 0
        if run > int(.15 / .02): keep[q] = False
    y = np.concatenate([y[q * w:(q + 1) * w] for q in range(len(e)) if keep[q]])
    f = min(1.25, max(1.0, len(y) / SR / fit))
    if f > 1.01:
        sf.write('/tmp/party/_l.wav', y, SR)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/party/_l.wav', '-filter:a', 'atempo=%.4f' % f, '-ar', str(SR), '-ac', '1', '/tmp/party/_l2.wav'], check=True)
        y = sf.read('/tmp/party/_l2.wav')[0].astype(np.float32)
    return y
def sung_raw(tag, db, t):
    # 24 Dec (Ian: "the timing on the hook is not so good — get a DJ to remix it"): his take quantized to the beat by
    # ep05-hook-warp.py (Rubber Band, time only); the file starts .06 s before the first word, which falls on the bar
    y = dec('/tmp/hk2/warped/%s.wav' % tag.replace('/', '-'), 1)[:, 0]; pre = .06
    put(vox, at_db(sing_voice(y), db), t - pre)
    # a DJ's echo throw on the last "love": three repeats a beat apart, thinner and further each time, left-right
    last = int((pre + (7.0 if tag[0] == 'A' else 6.0) * BEAT) * SR); z = fio(y[last:last + int(.75 * SR)].copy(), 0, .25)
    z = B.lp(B.hp(z, 400), 3200)
    for r, (dd, pn) in enumerate(((-10, -.6), (-15, .6), (-20, -.4))):
        put(vox, at_db(sing_voice(z, wet=.2, pan=pn), db + dd), t - pre + last / SR + (r + 1) * BEAT)
def hook_a(n, t, take=1, db=VDB):          # "She's my star-crossed lover, he's my star-crossed love" — the lead's own take
    sung_raw('A%d/%d' % (n, take), db, t)
def hook_b(line, t, take=1, db=VDB):       # "Star-crossed love, star-crossed love" — the lead's own take, no harmony
    sung_raw('B/2', db, t)
for hi, sec in enumerate(('h1', 'h2', 'h3')):
    t = lambda k: (S[sec] + 2 * k) * BAR - .03
    hook_a(1, t(0), take=1 + hi % 2); hook_b('B1', t(1), take=1 + hi % 2)
    hook_a(2, t(2), take=2 - hi % 2); hook_b('B2', t(3), take=2 - hi % 2)
# the lift-off: only "star-crossed love", chanted in harmony over the techno, the crowd with it
# 24 Dec (Ian: "the star-crossed lover riff is repeated too many times at the end of the song — add a guitar solo that
# fades into the conversation between the two men"): the chant twice, then the guitar takes the last eight bars
for k in range(2):
    hook_b('B1' if k % 2 == 0 else 'B2', (S['lift'] + 4 + 2 * k) * BAR - .03, take=1 + (k // 2) % 2, db=VDB + 3)
# the crowd over the build (Ian: "instead of them saying do do do … we should hear the crowd chanting o, o, o O!!!!"):
# twelve voices each chant "Oh! Oh! Oh! OH!"; every "Oh" is sliced out and the twelve are stacked, a little apart in time
# and across the hall, into one crowd. Each bar: oh, oh, oh, OH! — louder bar by bar; the last bar's fourth beat is the
# silence before the drop, and the drop itself lands on one huge "OH!".
def chunks(tag):
    y = trim(wav(tag)); w = int(.01 * SR); e = np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1))
    on = e > e.max() * .15; segs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or (j + 3 < len(on) and on[j:j + 4].any())): j += 1
            if j - i > 6: segs.append(y[max(0, i - 2) * w:(j + 3) * w])
            i = j
        else: i += 1
    return segs
OHV = ["Puck", "Sadachbia", "Iapetus", "Fenrir", "Orus", "Charon", "Achird", "Algenib", "Kore", "Aoede", "Leda", "Zephyr"]
SM, BG = [], []
for vname in OHV:
    tg = 'oh-%s/1' % vname
    if tg not in QA: continue
    c = chunks(tg)
    if len(c) >= 4: SM.append(c[:3]); BG.append(c[3])
    elif c: SM.append(c[:1]); BG.append(c[-1])
def cap(d, L):
    d = d[:int(L * SR)].copy(); f = min(600, len(d) // 3); d[-f:] *= np.linspace(1, 0, f); return d
crowd_r = np.random.default_rng(77)
def crowd_hit(t, big=False, db=VDB):
    stack = np.zeros((int(3.5 * SR), 2), np.float32)
    for k in range(len(BG)):
        d = BG[k] if big else SM[k][crowd_r.integers(0, len(SM[k]))]
        d = cap(d, 1.1 if big else .38)
        y = sing_voice(d, wet=.28, pan=float(crowd_r.uniform(-.8, .8)))
        put(stack, y * float(crowd_r.uniform(.6, 1.0)), .03 + float(crowd_r.normal(0, .018)))
    put(vox, at_db(stack, db), t - .03)
t0 = S['do'] * BAR
for bar in range(4):
    for beat in range(4):
        if bar == 3 and beat == 3: continue
        crowd_hit(t0 + (bar * 4 + beat) * BEAT, big=(beat == 3), db=VDB - 6 + 2 * bar + (3 if beat == 3 else 0))
crowd_hit(S['lift'] * BAR, big=True, db=VDB + 1)
vox = vox[:N0 + 2 * SR]

mem('vox')
# ── the opening's place: outside → the doors → inside ─────────────────────────────────────────────────────
vm = np.abs(vox[:len(band)].mean(1)); kk = int(.15 * SR)
venv = np.convolve(vm, np.ones(kk) / kk, 'same'); vth = np.percentile(venv[venv > 1e-4], 60)
duckv = (1 - .4 * np.clip(venv / vth, 0, 1)).astype(np.float32)          # the band steps back under the singer
music = band * duckv[:, None] + vox[:len(band)]
Nm = len(music)
cut = env_curve([(0, 650), (S['v1'] * BAR - 5, 800), (S['v1'] * BAR - 2, 2000), (S['v1'] * BAR - .2, 16000), (999, 16000)], Nm)
gain = env_curve([(0, .32), (S['v1'] * BAR - 5, .4), (S['v1'] * BAR - .2, .85), (S['h1'] * BAR, 1.0), (999, 1.0)], Nm)
# outside: a low-passed copy crossfading to the full mix as the doors open
dull = lp(lp(music, 700, 2), 900, 2)
mix_in = np.clip((cut - 650) / (16000 - 650), 0, 1)[:, None]
open_mix = (dull * (1 - mix_in) + music * mix_in) * gain[:, None]
# the arrivals outside (first 32 s): palace night, horses walk up and halt, a snort, a cart, the ladies' steps, chat
amb = np.zeros_like(open_mix)
night = dec(LIB + 'palace_night.mp3'); put(amb, at_db(night[:int(34 * SR)] * np.linspace(1, 0, int(34 * SR))[:len(night[:int(34 * SR)]), None], -36), 0)
walk, halt, start, cart = dec(LIB + 'horse_walk_up.mp3'), dec(LIB + 'horses_halt.mp3'), dec(LIB + 'horses_start.mp3'), dec(LIB + 'cart.mp3')
snort, neigh, steps = dec(LIB + 'horse_snort.mp3'), dec(LIB + 'horse_neigh.mp3'), dec(LIB + 'steps_approach.mp3')
# 24 Dec (Ian: "the rustling … is too close to the mic and up front"): the walk-up and halt recordings carry harness
# and tack rustle close to their mic — the same original recordings, now across the forecourt (far(): dull, mostly
# room, direct sound pulled back), a little lower
put(amb, at_db(far(walk, 2600, 1.2, .7, pan=-.2, seed=61), -30), .5); put(amb, at_db(far(halt, 2600, 1.2, .7, pan=-.2, seed=62), -30), .5 + len(walk) / SR - .3)
put(amb, at_db(far(snort, 3500, 1.0, .6, pan=-.2, seed=63), -33), 11.5); put(amb, at_db(far(steps, 3000, 1.0, .65, seed=64), -33), 13.0)
put(amb, at_db(far(cart, 2600, 1.2, .7, pan=.3, seed=65) * .7, -35), 4.0)
put(amb, at_db(far(start, 2600, 1.2, .7, pan=-.2, seed=66), -33), 24.0); put(amb, at_db(far(neigh, 3500, 1.0, .6, pan=-.2, seed=67), -37), 27.0)
chat_out = dec(BSB + 'b2970.mp3', 1)[:, 0]
co = grains(chat_out, 34, cut=1400, seed=3); co *= np.r_[np.linspace(0, 1, SR * 3), np.ones(len(co) - SR * 9), np.linspace(1, 0, SR * 6)]
put(amb, at_db(st2(co), -33), 2.0)
amb_out = amb.copy()
# 23 Dec (Ian): "a little more outdoor sound — laughing and greeting, and light footsteps — before 'Where's Potpan?'",
# all of it well back from the microphone: guests greeting at the steps (BSB 2968 outside talk), a bar's laughter in
# small groups (0480), ladies' heels on the stones going by (2627/2629/2630)
gr = dec(BSB + 'b2968.mp3', 1)[int(20 * SR):int(62 * SR), 0]; gr = fio(gr, 3, 3)
put(amb_out, at_db(far(gr, 2600, 1.0, .5), -39), 0)
lb = dec(BSB + 'b0480.mp3', 1)[int(30 * SR):int(70 * SR), 0]; lb = fio(lb, 4, 4)
put(amb_out, at_db(far(lb, 2300, 1.1, .55, seed=9), -41), 1.0)
# 23 Dec (Ian, board note on the carriage at 0:38: "need horse sounds, whinny and neighing, snorting"): the carriage
# horses at the steps as the ladies step down — a whinny, a neigh, snorts and a blow, from across the forecourt
for n_, t_, sl, dd, pn in (('0460', 34.0, (0, 2.6), -31, .35), ('0285', 35.4, (0, 1.6), -33, .3), ('1541', 36.4, (0, 2.4), -32, -.25), ('0286', 37.4, (0, 1.4), -34, .2)):
    hx = fio(dec(BSB + 'b%s.mp3' % n_, 1)[int(sl[0] * SR):int(sl[1] * SR), 0], .02, .3)
    put(amb_out, at_db(far(hx, 5500, .9, .4, pan=pn, seed=int(t_ * 10)), dd), t_)
for n_, t_, pn in (('2627', 6.0, -.5), ('2629', 15.5, .4), ('2630', 26.0, -.2)):
    # 24 Dec (Ian: "the rustling of the dresses in the entrance scene is too close to the mic and up front"): these are
    # close-miked recordings, skirts and all — keep only the heel strikes (90 ms from each onset, the rest gated out)
    # and set them right across the forecourt: dull, mostly reflection, and lower
    hl = dec(BSB + 'b%s.mp3' % n_, 1)[:int(7 * SR), 0]
    on = librosa.onset.onset_detect(y=hl, sr=SR, units='samples', backtrack=True, delta=.12)
    gate = np.zeros(len(hl), np.float32); a_ = int(.005 * SR); h_ = int(.09 * SR); r_ = int(.04 * SR)
    for o in on: seg_ = np.r_[np.linspace(0, 1, a_), np.ones(h_), np.linspace(1, 0, r_)]; gate[o:o + len(seg_)] = np.maximum(gate[o:o + len(seg_)], seg_[:len(gate[o:o + len(seg_)])])
    hl = fio(hl * gate, 1, 2)
    put(amb_out, at_db(far(hp(hl, 300), 2400, 1.2, .78, pan=pn, seed=int(t_)), -44), t_)
put(amb_out, at_db(lp(lp(st2(grains(dec(BSB + 'b3515.mp3', 1)[:, 0], 44, lo=1.2, hi=3.0, cut=900, seed=5)), 600, 2), 700, 2), -38), 0)   # the party faint behind the doors
# inside: the din of the party from the doors, applause on the doors, cheers at the drop
crowd = dec(BSB + 'b3515.mp3', 1)[:, 0]; talk = np.concatenate([dec(BSB + 'b%s.mp3' % n, 1)[:, 0] for n in ('3542', '3376', '0624')])
DIN_L = (Nm / SR) + 600
din = grains(talk, DIN_L, cut=1700, seed=11) * .7 + grains(crowd, DIN_L, lo=1.2, hi=3.0, cut=2400, seed=12)
din = st2(din)[:int(DIN_L * SR)]; din = np.stack([din[:, 0], np.roll(din[:, 1], int(.37 * SR))], 1)
din_lvl = env_curve([(0, 0), (S['v1'] * BAR - 5, 0), (S['v1'] * BAR, .6), (S['h1'] * BAR, 1), (999, 1)], Nm)
put(amb, at_db(din[:Nm], -27) * din_lvl[:, None], 0)
applause = dec(BSB + 'b0237.mp3'); put(amb, at_db(lp(applause, 6000), -31), S['v1'] * BAR - 1.5)
cheer = dec(BSB + 'b2479.mp3'); cheer2 = dec(BSB + 'b2363.mp3')
put(amb, at_db(lp(cheer, 5500), -24), S['lift'] * BAR - .2); put(amb, at_db(lp(cheer2, 5500), -28), S['lift'] * BAR + 1.2)
OPEN_L = 40.0                          # the arrivals only; the song itself moves to "Music plays"
NO = int(OPEN_L * SR)
# outside: the band warming up behind the shut doors (the song's smooth intro, muffled), the arrivals over it
outside = dull[:NO] * env_curve([(0, .32), (S['v1'] * BAR - 5, .4), (999, .4)], NO)[:, None]
opening = outside + amb_out[:NO]
# inside, for the dance: the full song in the hall, applause as the dancers take the floor, cheers at the drop
song_in = music.copy()
# 24 Dec (Ian: "the clapping sound here is too close to the microphone"): the applause and the cheers come from the
# guests across the hall — far(): dull, mostly room, the direct sound pulled back
put(song_in, at_db(far(applause, 3000, 1.3, .7, pan=.25, seed=71), -35), S['v1'] * BAR - 1.5)
put(song_in, at_db(far(cheer, 3800, 1.3, .62, pan=-.2, seed=72), -26), S['lift'] * BAR - .2); put(song_in, at_db(far(cheer2, 3200, 1.3, .7, pan=.3, seed=73), -31), S['lift'] * BAR + 1.2)
f2 = int(3 * SR); song_in[-f2:] *= np.linspace(1, 0, f2)[:, None]     # the lift-off falls back into the band playing on
# ── the guitar solo: the I.4 dream song's guitar (our own plucked-string synthesis, Karplus-Strong, a small wooden body),
# eight bars over Am Am E Am Am Am E Am in A harmonic minor, Spanish colour on the E, then a soft tail of arpeggios that
# carries past the song's end and fades under the two old men's talk
grng = np.random.default_rng(1222)
def pluck(m, dur, vel=1.0, bright=.62):
    f = 440.0 * 2 ** ((m - 69) / 12); Nn = int(round(SR / f)); n = int(dur * SR) + Nn
    exc = sg.lfilter([1 - bright], [1, -bright], grng.standard_normal(Nn) * vel)
    x = np.zeros(n); x[:Nn] = exc
    gg = .996 - .0035 * max(0, (m - 60) / 24)
    a = np.zeros(Nn + 2); a[0] = 1; a[Nn] = -gg / 2; a[Nn + 1] = -gg / 2
    y = sg.lfilter([1], a, x)[Nn:]; fo = int(.02 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    return y.astype(np.float32)
def gbody(x):
    y = x.copy()
    for fc, q, gg in ((105, 4, .5), (210, 5, .35), (420, 3, .2)):
        b_, a_ = sg.iirpeak(fc, q, fs=SR); y = y + sg.lfilter(b_, a_, x).astype(np.float32) * gg
    return lp(hp(y, 80), 6000, 2)
GCH = {'Am': [45, 52, 57, 60, 64], 'E': [40, 47, 52, 56, 59, 64]}
GL = int((8 * BAR + 7) * SR); gt = np.zeros(GL, np.float32)
def gput(m, t, d, v=1.0): B.put(gt, pluck(m, d + .25, v), t, 1.0)
def gstrum(t, ch, d, v=.35, down=True):
    for k_, m in enumerate(GCH[ch] if down else GCH[ch][::-1]): B.put(gt, pluck(m, d, v * (.8 + .2 * grng.random())), t + k_ * .012, 1.0)
Eg, Hg, Qg = BEAT / 4, BEAT / 2, BEAT
seq = []
t_ = 0                                                                     # bar 1, Am: a run up and a leap
for m in (69, 71, 72, 74, 76, 74, 72, 71): seq.append((m, t_, Eg * 1.6, .9)); t_ += Eg
seq += [(69, t_, Qg, 1.0), (76, t_ + Qg, Qg * 1.4, 1.0)]
t_ = BAR                                                                   # bar 2, Am: stepping down
for m in (81, 79, 77, 76, 77, 76, 74, 72): seq.append((m, t_, Hg * 1.3, .9)); t_ += Hg
t_ = 2 * BAR                                                               # bar 3, E: the Spanish turn
for m in (76, 77, 80, 81, 80, 77, 76, 77): seq.append((m, t_, Eg * 1.6, .95)); t_ += Eg
seq += [(80, t_, Qg * 1.5, 1.0), (83, t_ + Qg * 1.5 - Eg, Eg, .6)]
t_ = 3 * BAR                                                               # bar 4, Am: a held cry, falling home
seq += [(81, t_, Hg * 3, 1.0), (76, t_ + 2 * Qg, Hg, .85), (72, t_ + 2.5 * Qg, Hg, .85), (69, t_ + 3 * Qg, Qg * 1.4, .9)]
t_ = 4 * BAR                                                               # bar 5, Am: an arpeggio climbing
for m in (69, 72, 76, 81, 84, 83): seq.append((m, t_, Hg * 1.5, .95)); t_ += Hg
seq += [(81, t_, Hg, .9), (84, t_ + Hg, Hg, .9)]
t_ = 5 * BAR                                                               # bar 6, Am: the top
seq += [(88, t_, Qg * 2.2, 1.0), (86, t_ + 2 * Qg, Hg * 1.2, .9), (84, t_ + 2.5 * Qg, Hg * 1.2, .9), (83, t_ + 3 * Qg, Qg * 1.2, .9)]
t_ = 6 * BAR                                                               # bar 7, E: the falling run
for m in (83, 81, 80, 77, 76, 74, 72, 71): seq.append((m, t_, Eg * 1.5, .9)); t_ += Eg
for m in (68, 71, 74, 76): seq.append((m, t_, Hg * 1.4, .9)); t_ += Hg
t_ = 7 * BAR                                                               # bar 8, Am: home
seq += [(81, t_, Hg, 1.0), (76, t_ + Hg, Hg, .9), (72, t_ + 2 * Hg, Hg, .9), (69, t_ + 3 * Hg, Qg * 3, 1.0)]
for (m, tt, d, vv) in seq: gput(m, tt, d, vv)
for k_, ch in enumerate(('Am', 'Am', 'E', 'Am', 'Am', 'Am', 'E', 'Am')):
    gstrum(k_ * BAR, ch, 1.2); gstrum(k_ * BAR + 2.5 * BEAT, ch, .6, .25, down=False)
for k_, ch in enumerate(('Am', 'E', 'Am')):                                  # the tail: soft arpeggios past the song's end
    for j_, m in enumerate((GCH[ch][0], GCH[ch][2], GCH[ch][3], GCH[ch][4], GCH[ch][3], GCH[ch][2])):
        gput(m, 8 * BAR + k_ * BAR + j_ * Hg * .66, 1.2, .55 - .12 * k_)
gt = gbody(gt); gt = fio(gt, 0, 5.5)
sv_ = sing_voice(gt, wet=.14)[:GL]; so_ = sv_[:int(8 * BAR * SR)]
g2 = sv_ * (10 ** ((VDB + 1) / 20) / rms(so_[np.abs(so_).max(1) > 1e-4])); gst_ = None   # level set on the solo itself, like the singer
G0 = int(80 * BAR * SR); ins = min(len(song_in) - G0, GL)
song_in[G0:G0 + ins] += g2[:ins]
np.save('/tmp/party/gtail.npy', g2[ins:].astype(np.float32)); del gt, g2, gst_
np.save('/tmp/party/song_in.npy', song_in); del song_in
np.save('/tmp/party/opening.npy', opening)
del opening, open_mix, music, outside, amb_out, dull, band, vox, amb, mix_in, cut, gain, din_lvl, song_st, talk, crowd, chat_out, co
import gc; gc.collect(); mem('opening')

# ── the band plays on under the scene ────────────────────────────────────────────────────────────────────
v = dec(SRC); marks = json.load(open(MK)); M = dict(map(tuple, marks))
DANCE_AT = M[12]; DANCE = SONG_L
# open the dance: four bars of the hall's own sound from a quiet stretch, crossfaded in
sp = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), v.mean(1)); w = int(.05 * SR); m = len(sp) // w
env = 20 * np.log10(np.sqrt((sp[:m * w] ** 2).reshape(m, w).mean(1)) + 1e-9); thr = np.percentile(env, 55)
voice_db = 20 * np.log10(np.mean(10 ** (env[env > thr] / 20)))
quiet = env < thr - 4
def hall_tone(n):
    need = int(np.ceil(n / w)) + 2; c = int(DANCE_AT * SR / w)
    for d in sorted(range(-len(quiet), len(quiet)), key=abs):
        a = c + d
        if a > 0 and a + need < len(quiet) and quiet[a:a + need].all(): return v[a * w:a * w + n].copy()
    return np.zeros((n, 2), np.float32)
X = int(.05 * SR); ramp = np.sqrt(np.linspace(0, 1, X))[:, None]
i = int(DANCE_AT * SR); g = int(DANCE * SR); F = np.zeros((g + 2 * X, 2), np.float32); _ht = hall_tone(int(8 * SR))
F[:len(_ht)] += _ht; F[-len(_ht):] += _ht      # the hall's own sound either side of the song
a_ = v[:i].copy(); a_[-X:] = a_[-X:] * ramp[::-1] + F[:X] * ramp
b_ = v[i:].copy(); b_[:X] = b_[:X] * ramp + F[X + g:X + g + X] * ramp[::-1]
scene = np.concatenate([a_, F[X:X + g], b_])
def sh(t): return t + (DANCE if t >= DANCE_AT - 1e-6 else 0)       # old scene time -> new scene time
NS = len(scene); LS = NS / SR; del v, a_, b_, F
mem('scene')
# speech in the new scene (for the duck)
sp2 = sg.sosfilt(sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), scene.mean(1)); m2 = len(sp2) // w
env2 = 20 * np.log10(np.sqrt((sp2[:m2 * w] ** 2).reshape(m2, w).mean(1)) + 1e-9)
speech = np.convolve((env2 > thr - 4).astype(np.float32), np.ones(8) / 8, 'same')
duck = np.repeat(1 - .45 * np.clip(speech * 1.6, 0, 1), w)[:NS]; duck = np.concatenate([duck, np.ones(NS - len(duck))])
# the groove: the song's verse and hook played on, bar-locked to the opening's clock
nb = int(np.ceil((LS + 6) / BAR)) + 1
gst, _ = P.groove(nb, seed=31, drums='heavy')
groove = D.place_hall(band_mix(gst))[:NS + 4 * SR]
# 24 Dec (Ian: "bell ringing noises and funny burping noises during the argument"): through the wall the band's flute and
# solo lines came out as pure ringing tones, the tambourine and cymbal as jingles, the pitched-down conga fills as burps.
# Under the quarrel only the cello and the drums come through, and the drums are only kick and snare.
dq = np.zeros(len(gst['drum']), np.float32)
for bi_ in range(nb):
    t0_ = bi_ * BAR
    for kb in (0, 2): B.put(dq, B.perc('BDrumNewhit_v5_rr%d_Sum.wav' % (1 + bi_ % 2), 0, .9), t0_ + kb * BEAT, .85)
    B.put(dq, B.perc('BDrumNewhit_v3_rr1_Sum.wav', 0, .9), t0_ + 2.5 * BEAT, .45)
    for kb in (1, 3): B.put(dq, B.perc('Snare2-HitNS_v5_rr%d_Sum.wav' % (1 + bi_ % 2), 0, .6), t0_ + kb * BEAT, .7)
gq = {'bass': gst['bass'], 'drum': dq}            # only the cello and the drums (the harp-lute rang like bells through the wall too)
np.save('/tmp/party/groove_q.npy', D.place_hall(band_mix(gq))[:len(groove)].astype(np.float32))   # on disk: memory
np.save('/tmp/party/drums_only.npy', D.place_hall(dq)[:NS + 4 * SR].astype(np.float32))       # the drums heard through the quarrel (kept on disk: memory)
del gst, gq, dq; gc.collect(); mem('groove')
# the dance: the hook with the lift's synth layers for four bars, on the beat of the groove
# where we are (new scene seconds) -> (level dB vs the voices, low-pass Hz)
T = lambda c: sh(M[c])
pts = [(0, -15, 380), (T(11) - 1, -15, 380), (T(11) + 2, -17, 1100), (DANCE_AT - 1, -17, 1100),
       (DANCE_AT, -1, 16000), (DANCE_AT + DANCE - .5, -1, 16000), (DANCE_AT + DANCE + 1.5, -13, 6000),
       (T(21) - 1, -13, 6000), (T(21) + 2, -9, 1000), (T(32) - 1, -9, 1000), (T(32) + 1, -12, 7000),   # 23 Dec (Ian): under the quarrel the band is muffled — the drums thud through
       (T(34) - 1, -9, 9000), (T(34) + 1, -5, 16000), (T(36), -5, 16000), (T(37), -15, 1600), (T(38), -22, 450),
       (T(45) - 2, -22, 450), (T(45) + 2, -14, 4000), (T(51), -13, 5000), (T(52) - 2, -13, 5000), (T(52), -60, 3000), (LS, -60, 3000)]
ts = [p[0] for p in pts]
lvl = env_curve([(p[0], p[1]) for p in pts], NS); cutc = env_curve([(p[0], p[2]) for p in pts], NS)
# filter by blending three versions of the groove (wall, muffled, full) by cutoff
gv = groove[:NS]; del groove
qa, qb = T(21) - 1.5, T(32) + 1.5                     # the quarrel: the plain groove crossfades in over 1.5 s and out again
qx = env_curve([(0, 0), (qa, 0), (qa + 1.5, 1), (qb - 1.5, 1), (qb, 0), (LS + 10, 0)], NS)[:, None]
gq_ = np.load('/tmp/party/groove_q.npy', mmap_mode='r')
i0_, i1_ = int(qa * SR), min(NS, int(qb * SR) + 1)
gv[i0_:i1_] = gv[i0_:i1_] * (1 - qx[i0_:i1_]) + np.array(gq_[i0_:i1_]) * qx[i0_:i1_]; del gq_, qx
gm = gv.mean(1)
wall = lp(lp(gm, 300, 2), 380, 2) * 2.2 + lp(gm, 900, 2) * .25
mid = lp(gm, 1600, 2); full = gv
c = np.log(np.clip(cutc, 380, 16000))
wa = np.clip((np.log(1600) - c) / (np.log(1600) - np.log(380)), 0, 1)
fu = np.clip((c - np.log(1600)) / (np.log(16000) - np.log(1600)), 0, 1)
gmix = full * fu[:, None]; gmix += ((wall * wa + mid * (1 - wa - fu)))[:, None]; del wall, mid
ref = rms(full)
mem('gmix')
bandlvl = (10 ** ((voice_db + lvl) / 20) / ref)
under = gmix * bandlvl[:, None]; del gmix, gv, full; gc.collect()
# the hall's own duck: only where the band is in the room
inroom = np.clip((c - np.log(1600)) / (np.log(4000) - np.log(1600)), 0, 1)
under *= (1 - inroom * (1 - duck))[:, None]
# the dance burst sits on top of the groove's clock
i0 = int(DANCE_AT * SR); dn = np.load('/tmp/party/song_in.npy')
xg = int(2 * SR); gw = np.ones(NS, np.float32); gw[i0:i0 + int(DANCE * SR)] = 0
gw[i0 - xg:i0] = np.linspace(1, 0, xg); gw[i0 + int(DANCE * SR) - xg:i0 + int(DANCE * SR)] = np.linspace(0, 1, xg)
under *= gw[:, None]                              # the groove gives way to the song, and comes back as it ends
under[i0:i0 + len(dn)] += dn[:NS - i0]
gtl = np.load('/tmp/party/gtail.npy'); j0 = i0 + len(dn); under[j0:j0 + len(gtl)] += gtl[:max(0, NS - j0)]   # the guitar fades under the talk
# a last chord as the party breaks up
end_t = T(52) - 2
lastc = np.zeros(int(4 * SR), np.float32)
for mm in (57, 60, 64, 45): B.put(lastc, B.held('vln_sus', mm, 3.0, xf=.6) if mm > 50 else B.held('vc_sus', mm, 3.0, xf=.6), 0, .3)
B.put(lastc, B.perc('BDrumNewhit_v6_rr1_Sum.wav', 0, 1.2), 0, .8); B.put(lastc, B.perc('cymbal-crash1_mf_rr1.wav', 0, 3), 0, .3)
put(under, at_db(D.place_hall(lastc)[:int(5 * SR)], voice_db - 14), end_t)
# the crowd: more of it in the hall where the band is loud, cheering at the dance
crowd_lvl = env_curve([(0, 0), (T(9) + 1.5, 0), (T(11), .45), (DANCE_AT - .5, .6), (DANCE_AT, .7), (DANCE_AT + DANCE, .7), (DANCE_AT + DANCE + 2, .45),
                       (T(21), .45), (T(21) + 2, .8), (T(32), .8), (T(34), .9), (T(36), .9), (T(38), 0), (T(45), 0), (T(45) + 3, .35),
                       (T(52), .35), (T(52) + 4, 0), (LS, 0)], NS)
dn2 = din[int(OPEN_L * SR):int(OPEN_L * SR) + NS]
if len(dn2) < NS: dn2 = np.concatenate([dn2, din[:NS - len(dn2)]])
under += at_db(dn2, voice_db - 15) * (crowd_lvl * duck)[:, None]
# the quarrel (Ian, 23 Dec: "we should hear the muffled drums in the background, the crashing of bottles and plates, and
# the din of the party"): plates and a bottle smash somewhere across the hall in the gaps between their lines, and
# glasses clink under the din (BigSoundBank CC0: plates 1643/1645/1647/1649, bottle 0230, glasses 0471)
smash = [dec(BSB + 'b%s.mp3' % n, 1)[:, 0] for n in ('1643', '1647', '1645', '1649')] + [dec(BSB + 'b0230.mp3', 1)[:int(2.5 * SR), 0]]
for j, (cc, dd) in enumerate(((22, -17), (25, -19), (27, -16), (29, -18), (31, -17))):
    put(under, at_db(D.place_hall(lp(smash[j % len(smash)], 6000)), voice_db + dd), T(cc) - .45)
gl = dec(BSB + 'b0471.mp3', 1)[:, 0]; a0, a1 = int(T(21) * SR), int(T(32) * SR); L = a1 - a0
if False:   # 24 Dec: the looped glass clinking rang like bells under the quarrel (Ian) — out
    clink = np.concatenate([gl] * (L // len(gl) + 1))[:L]; e = np.ones(L, np.float32); f = min(int(3 * SR), L // 3)
    e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
    under[a0:a1] += at_db(D.place_hall(lp(clink, 7000) * e)[:L], voice_db - 27)
# 23 Dec (Ian): "during the Potpan monologue more of the background noise of the kitchen and serving area; after this
# we fade, footsteps, and we are out into the hall where the greeting starts" — all well back from the microphone.
# BigSoundBank CC0: plates 1188/1189, cutlery 1193, glasses 1203/1205, frying pan 0145, a stack of plates 1200,
# shaking plates 1199, parquet steps 0376.
k0, k1 = int((T(3) - 2) * SR), int((T(9) + 1.2) * SR); KL = k1 - k0
if KL > 0:
    kb = np.concatenate([dec(BSB + 'b%s.mp3' % n_, 1)[:, 0] for n_ in ('1188', '1193', '1203', '1189')])
    kb = np.concatenate([kb] * (KL // len(kb) + 1))[:KL]
    ke = fio(np.ones(KL, np.float32), 2, 1.6)
    kk = far(kb * ke, 5000, 1.2, .5, seed=21)[:KL]
    under[k0:k1] += at_db(kk, voice_db - 23) * (duck[k0:k1] ** .5)[:, None]
    for n_, t_, sl, dd, pn in (('0145', T(3) + 1.2, (0, 3), -21, -.4), ('1200', T(5) + 2.5, (2, 6), -20, .3),
                               ('1199', T(7) - .2, (0, 3), -21, -.2), ('1205', T(8) + .8, (3, 7), -22, .4)):
        o = dec(BSB + 'b%s.mp3' % n_, 1)[int(sl[0] * SR):int(sl[1] * SR), 0]; o = fio(o, 0, .4)
        put(under, at_db(far(o, 5000, 1.0, .5, pan=pn, seed=int(t_)), voice_db + dd), t_)
fs_ = dec(BSB + 'b0376.mp3', 1)[int(2 * SR):int(5.2 * SR), 0]; fs_ = fio(fs_, .3, .7)
put(under, at_db(far(fs_, 4500, .9, .45, seed=33), voice_db - 17), T(9) + .4)
# 23 Dec (Ian): at "Be quiet, or—" Capulet strikes Tybalt across the face; Tybalt slips on the spilled wine and goes down,
# a cup rolling, while his uncle turns to call "More light, more light!" (BSB CC0: slaps 0597, body fall 2454, tin 0247).
# The slap is on the voices' own plane; the fall and the cup a little further off.
OR_OFF = 19.18                      # "Be quiet, or—" ends this far into Capulet's cue 30 (word times, the fresh take of 24 Dec)
slap = fio(dec(BSB + 'b0597.mp3', 1)[int(2.0 * SR):int(2.5 * SR), 0], .002, .15)
put(under, at_db(far(slap, 8000, .5, .2, pan=.15, seed=41), voice_db - 6), T(30) + OR_OFF + .02)
put(under, at_db(far(fio(dec(BSB + 'b2454.mp3', 1)[:, 0], 0, .3), 6000, .8, .35, pan=.2, seed=42), voice_db - 12), T(30) + OR_OFF + .85)
put(under, at_db(far(fio(dec(BSB + 'b0247.mp3', 1)[:, 0], 0, .4), 6000, .8, .4, pan=.35, seed=43), voice_db - 18), T(30) + OR_OFF + 1.05)
# 23 Dec (Ian: "5. ok I like this") — the party winds down, the opening in reverse: from Benvolio's "Away, be gone" the
# guests say their goodbyes and go, heels on the stairs, carriages leave outside through the open doors; when the hall
# empties the band plays a slow last tune — the hook's melody on a flute over a viol, at half speed — and servants
# clear the tables. All well back from the microphone.
gb = fio(dec(BSB + 'b2968.mp3', 1)[int(70 * SR):int(70 * SR) + int((T(53) + 10 - T(49)) * SR), 0], 3, 6)
put(under, at_db(far(gb, 2600, 1.0, .5, seed=51), voice_db - 25), T(49))
put(under, at_db(far(fio(dec(BSB + 'b2628.mp3', 1)[:int(14 * SR), 0], 1, 3), 4500, .9, .45, pan=-.3, seed=52), voice_db - 22), T(51) + 2)
for f_, t_, dd in (('horses_start.mp3', T(52) + 1.5, -24), ('cart.mp3', T(52) + 3.0, -27), ('horse_walk_up.mp3', T(52) + 9.0, -27)):
    hz = fio(dec(LIB + f_, 1)[:, 0], .3, 3)
    put(under, at_db(far(hz, 2400, 1.0, .5, pan=-.2, seed=int(t_)), voice_db + dd), t_)
c0, c1 = int((T(53) + 2) * SR), int((T(64) + 1) * SR); CL = c1 - c0
if CL > 0:
    cb = np.concatenate([dec(BSB + 'b%s.mp3' % n_, 1)[:, 0] for n_ in ('1200', '1192', '1188')])
    cb = fio(np.concatenate([cb] * (CL // len(cb) + 1))[:CL], 3, 3)
    under[c0:c1] += at_db(far(cb, 5000, 1.2, .5, pan=.3, seed=53)[:CL], voice_db - 27) * (duck[c0:c1] ** .5)[:, None]
# the slow last tune
tb0, tb1 = T(52) + 1.0, T(65) - .5
if tb1 > tb0 + 8:
    BTs = 1.0; HA_ = [(72, 0, .5), (74, .5, .5), (77, 1, 1), (76, 2, .5), (74, 2.5, .5), (72, 3, 1), (71, 4, .5), (74, 4.5, .5), (79, 5, .5), (77, 5.5, .5), (74, 6, 2)]
    HB1_ = [(72, 0, 1), (74, 1, 1), (76, 2, 2), (76, 4, 1), (79, 5, 1), (81, 6, 2)]; HB2_ = [(76, 0, 1), (74, 1, 1), (71, 2, 2), (72, 4, 1), (71, 5, 1), (69, 6, 2)]
    ROOTS = [41, 43, 45, 45, 41, 43, 40, 45]                      # F G Am Am F G E Am, two beats... one per bar of 4 beats
    TL = int((tb1 - tb0 + 4) * SR); tune = np.zeros(TL, np.float32); t = 0.0
    while t < tb1 - tb0:
        for k_, Ls in enumerate((HA_, HB1_, HA_, HB2_)):
            for (m_, bt, du) in Ls:
                at_ = t + (8 * k_ + bt) * BTs
                if at_ < tb1 - tb0: B.put(tune, B.held('flute', m_, du * BTs * .95, xf=.25), at_, .45)
        for k_ in range(8):
            at_ = t + 4 * k_ * BTs
            if at_ < tb1 - tb0: B.put(tune, B.held('vc_sus', ROOTS[k_], 4 * BTs * .98, xf=.6), at_, .5)
        t += 32 * BTs
    tune = fio(tune[:int((tb1 - tb0 + 3) * SR)], 3, 5)
    put(under, at_db(D.place_hall(tune), voice_db - 18), tb0)
# the party in full swing behind the quarrel (Ian, 23 Dec: "during this exchange we should hear drums in the
# background, the party is in full swing"): the band's drums on their own, from across the hall, over the muffled band
a0, a1 = int((T(21) - 1) * SR), int((T(32) + 1) * SR)
if a1 > a0:
    drums_only = np.load('/tmp/party/drums_only.npy', mmap_mode='r'); dr = np.array(drums_only[a0:a1]); dl = len(dr); e = np.ones(dl, np.float32); f = int(2.5 * SR)
    e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
    dr = lp(lp(dr, 1800), 2200) * (e * duck[a0:a1] ** .5)[:, None]
    under[a0:a1] += dr / (rms(dr) + 1e-9) * 10 ** ((voice_db - 13) / 20)
del drums_only
scene += under; scene_out = scene; del under, din, dn2; gc.collect()
mem('under')

# ── join: the opening, then the scene; the opening's lift-off carries over the cut into the wall ─────────────
tail = int(4 * SR)
op = np.load('/tmp/party/opening.npy')
# the cut: the full song falls away to the wall's thump over 2 s as we go into the servants' pantry
fade = np.r_[np.ones(len(op) - tail), np.linspace(1, 0, tail)][:, None]
op = op * fade
out = np.zeros((int(OPEN_L * SR) + NS + int(3 * SR), 2), np.float32)
put(out, op, 0); put(out, scene_out, OPEN_L)
out = out[:int(OPEN_L * SR) + NS + int(1 * SR)]
# master at a fixed gain; round off peaks only
pk = np.abs(out).max(1); lim = .89
gpk = np.minimum(1, lim / np.maximum(pk, 1e-9))
k = int(.004 * SR); g2 = np.convolve(np.pad(gpk, (k, k), 'edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')[:len(out)]
g2 = np.minimum(g2, gpk); out *= g2[:, None]
sf.write('/tmp/party/_o.wav', out, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/party/_o.wav', '-b:a', '160k', OUT], check=True)
nm = []
for n, t in marks:
    if n == 1: nm.append([1, 0.0])
    elif n == 2: nm.append([2, round(OPEN_L, 2)])
    elif n == 12: nm.append([12, round(OPEN_L + DANCE_AT, 2)])
    else: nm.append([n, round(OPEN_L + sh(t), 2)])
json.dump(nm, open(OUTM, 'w'))
print('voice', round(voice_db, 1), 'opening', OPEN_L, 'total', round(len(out) / SR, 1))
