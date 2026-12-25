# R&J III.1 · 25 Dec 2026 · the piazza: Mercutio and Tybalt die — the whole scene baked into one track.
# Ian: "III.1 sound, what do you have in mind for the score?" ... "what about some flamenco guitar?" ... "ok minor key" ...
# "the guitar sounds good. also can we get drumsticks on the pavement, along with the drums ... an authentic, earthy sound
# to the duel" ... "or the side hits on the snare would be the proper thing?"
# Voices: the archive's own takes for every line (fetch_voice.js, cache only), laid out on the player's clock with room for
# the action (the two fights, the exits, the Prince's arrival). Under them:
#   the heat      cicadas, a dog far off, the market murmur; a slow flamenco falseta (FreePats Spanish guitar, CC0)
#   the jests     quick guitar flourishes answering Mercutio
#   Tybalt        a heartbeat drum, quickening; the crowd gathers
#   duel one      guitar compas in twelve + side-stick hits on the snare rim + tenor drums + bass drum (VSCO, CC0) +
#                 real sword draws and clashes (the I.1 set, no ringing); the crowd roars
#   the thrust    everything stops on one muted chord and a heartbeat
#   Mercutio      the guitar's tremolo lament alone; the crowd hushes; thunder far off at the curse; the door
#   Romeo alone   the cicadas go, low cellos, thunder rolling in
#   duel two      the guitar and drums harder and faster, timpani, thunder; Tybalt falls: a hard stop
#   the city      an alarm bell tolling far off, citizens running and shouting
#   the Prince    his horse and guards on the stones, a horn call, the crowd's murmur; low strings under the lament;
#                 a muffled drum march out, the guitar's last phrase
# 25 Dec v2: the rain — the heat breaks as Mercutio dies; a downpour through the second duel, easing under the Prince.
# Every effect sits well back from the mic. usage: ep12-build.py <voice dir (fetch_voice out)> <out.mp3> <marks.json>
import sys, os, json, glob, re, subprocess, importlib.util, numpy as np, scipy.signal as sg, soundfile as sf, librosa
VD, OUT, MOUT = sys.argv[1:4]
SR = 44100; rng = np.random.default_rng(1203)
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('flam', os.path.join(HERE, 'ep12-flamenco.py')); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
G.load('/tmp/fpg/SpanishClassicalGuitar-SFZ-20190618/samples')
VS = '/tmp/vsco/'; V1 = VS + 'VSCO 1 Percussion/drums/'; SRCS = '/tmp/fight/src/'; RJ = '/tmp/rj1n/src/'; E12 = '/tmp/e12src/'; LIB = '/tmp/fix4/lib/'
def dec(p, ch=1):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)
def nrm(x): return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)
def fio(x, a, b):
    x = np.asarray(x, np.float32).copy(); n = len(x); ia = min(n, int(a * SR)); ib = min(n, int(b * SR))
    if ia: x[:ia] *= np.linspace(0, 1, ia)
    if ib: x[n - ib:] *= np.linspace(1, 0, ib)
    return x
def act(x):   # active level of a voice (dB), ignoring pauses
    q = int(.05 * SR); n_ = len(x) // q
    if n_ < 2: return 20 * np.log10(rms(x))
    d_ = 20 * np.log10(np.sqrt((x[:n_ * q] ** 2).reshape(n_, q).mean(1)) + 1e-9); return float(np.percentile(d_[d_ > d_.max() - 20], 60))

# ── 1. the lines on the clock ─────────────────────────────────────────────────────────────────────────────
M = json.load(open(os.path.join(VD, 'manifest.json'))); cues = M['cues']
os.makedirs('/tmp/e12rec', exist_ok=True)
def rec(url):
    f = '/tmp/e12rec/' + url.split('/')[-1]
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-A', 'curl/8.5', '-o', f, url], check=True)
    return dec(f)
LAT, GAP, REC_LAT = .12, .02, .05
LEAD = 7.0                                                     # the heat before the first words: cicadas and the guitar
EXTRA = {3: 5.0, 11: .6, 12: 2.0, 22: .4, 23: 2.0, 30: .3, 31: 1.0, 35: 1.0, 39: 9.0, 41: 3.0, 44: .3, 45: 2.0, 49: .3,
         50: 3.5, 51: 1.0, 52: 1.0, 54: .5, 55: 2.0, 59: .2, 60: 11.0, 61: .3, 64: 3.0, 65: 2.5, 68: .5, 69: 7.0, 79: 11.0}
T, E_, Y, KIND = {}, {}, {}, {}
t = LEAD
for c in cues:
    n = c['n']; T[n] = t
    if c['kind'] == 'recorded':
        y = rec(c['audio']); Y[n] = [(t + REC_LAT, y)]; t += REC_LAT + len(y) / SR
    else:
        t += LAT; parts = []
        for ch in c['chunks']:
            y = dec(os.path.join(VD, 'voice', ch['file'])); parts.append((t, y)); t += len(y) / SR / ch.get('rate', 1) + ch.get('rest', .3)
        Y[n] = parts
    KIND[n] = 'narr' if c['role'] == 'Stage directions' else 'char'
    E_[n] = t; t += GAP + EXTRA.get(n, 0)
END = t; N = int(END * SR) + SR
D1a, D1b = T[39] - .2, E_[40]                                # duel one: from the stage direction through Romeo's cry
D2a, D2b = T[60] - .1, T[61] - 1.2                             # duel two fills the time after its stage direction
print('scene', round(END, 1), 's')
at = lambda s: int(max(0, s) * SR)
def put(buf, x, s, g=1.0):
    i = at(s); n_ = min(len(x), len(buf) - i)
    if n_ > 0: buf[i:i + n_] += x[:n_] * g

# ── 2. the voices: characters a few paces off in a stone square; the narrator as he reads elsewhere in the book ──
REF = -21.0                                                    # active level for every character line
LOUD = {14: -1, 30: 1.5, 32: 1, 40: 2.5, 42: .5, 53: 1, 57: 2, 61: 2, 62: 1.5, 66: 2, 70: 1.5, 72: 1.5}
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); CR = 100; NC = N // 441 + 2; speech = np.zeros(NC, np.float32)
def ctl(pts):   # a control curve at 100 Hz, stretched to audio rate as float32
    v = np.interp(np.arange(NC) / CR, [a for a, _ in pts], [b for _, b in pts]).astype(np.float32); return np.repeat(v, 441)[:N]
for n, parts in Y.items():
    whole = np.concatenate([p[1] for p in parts])
    if len(whole) < SR * .05 or rms(whole) < 1e-4: continue
    g = 10 ** ((REF + (LOUD.get(n, 0) if KIND[n] == 'char' else -2.0) - act(whole)) / 20)
    for s, y in parts:
        y = y * g
        if KIND[n] == 'char':
            y = lp(hp(y, 110), 7600); L_, R_ = y.copy(), y.copy()
            for d, gg in ((.013, .16), (.029, .10), (.061, .05)): k = int(d * SR); L_[k:] += gg * y[:-k]; R_[k + 40:] += gg * y[:-k - 40]
        else: L_, R_ = y, y
        put(VL, L_, s); put(VR, R_, s); speech[int(s * CR):int((s + len(y) / SR) * CR) + 1] = 1
spc = np.clip(np.convolve(speech, np.ones(30) / 30, 'same') * 1.4, 0, 1).astype(np.float32)
duck = lambda db: np.repeat(np.power(np.float32(10), -db * spc / 20).astype(np.float32), 441)[:N]

# ── 3. the guitar ─────────────────────────────────────────────────────────────────────────────────────────
gtr = np.zeros(N, np.float32)
def falseta(t0, slow=1.0, vel=.8, chords=(('Am', [69, 72, 71, 69]), ('G', [67, 71, 69, 67]), ('F', [65, 69, 67, 65]), ('E', [64, 68, 65, 64]))):
    tt = t0
    for chord, mel in chords:
        G.pick(gtr, tt, G.CH[chord][0], vel)
        for j, m in enumerate(mel): G.pick(gtr, tt + (.35 + j * .42) * slow + rng.random() * .05, m, vel * (.85 - .05 * j))
        tt += 2.4 * slow
    G.strum(gtr, tt, 'E', True, vel * .8, spread=.03); return tt + 2.0
def flourish(t0, vel=.8):                                      # a quick answer to a jest: roll and a bright chord
    G.rasg(gtr, t0, 'Am', vel); G.strum(gtr, t0 + .45, 'E', False, vel * .7, mute=.3); G.strum(gtr, t0 + .7, 'Am', True, vel * .9, spread=.012)
def compas(t0, t1, bpm, vel=1.0, seq=('Am',) * 3 + ('G',) * 3 + ('F',) * 2 + ('E',) * 4, accents=(3, 6, 8, 10, 12)):
    q = 60 / bpm; b = 0; hits = []
    while t0 + b * q < t1:
        tb = t0 + b * q; ch = seq[b % 12]
        if (b % 12) + 1 in accents: G.rasg(gtr, tb - .13, ch, vel); hits.append(tb)
        else: G.strum(gtr, tb, ch, b % 2 == 0, vel * .55, mute=.2)
        b += 1
    return hits
def stop(t0): G.strum(gtr, t0, 'E', True, 1.1, mute=.1)

# ── 4. drums: side-stick on the snare rim, tenor drums, bass drum, timpani (VSCO 2 CE / VSCO 1, CC0) ─────────────
drm = np.zeros(N, np.float32)
def wav(p):
    y, s0 = sf.read(p, dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
    if s0 != SR: y = librosa.resample(y, orig_sr=s0, target_sr=SR)
    return nrm(y)
SIDE = [wav(V1 + 'snare/drum3_marching/snare3_click_%d.wav' % i) for i in (1, 2)] + [wav(V1 + 'snare/drum1/snare1_click%s.wav' % s) for s in ('', '2', '3', '4')]
RIM = [wav(V1 + 'snare/drum3_marching/snare3_rimshot_f_1.wav'), wav(V1 + 'snare/drum1/snare1_rimshot_mf.wav')]
TEN = [wav(p) for p in sorted(glob.glob(V1 + 'tenor/tenor_lower/tenor_f*.wav'))[:4]] + [wav(p) for p in sorted(glob.glob(V1 + 'tenor/tenor_higher/*_f*.wav'))[:3]]
BD = [wav(VS + 'Percussion/BDrumNewhit_v%d_rr%d_Sum.wav' % (v, r)) for v in (3, 5, 7) for r in (1, 2)]
TIMP = wav(VS + 'Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav') if os.path.exists(VS + 'Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav') else wav(glob.glob(VS + 'Percussion/Timpani*')[0])
TAPS = [wav(VS + 'Percussion/Snare2-taps_v%d_rr%d_Sum.wav' % (v, r)) for v in (1, 2) for r in (1, 2)]
def side(s, g=.5): put(drm, SIDE[rng.integers(len(SIDE))] * g * rng.uniform(.8, 1), s + rng.normal(0, .004))
def ten(s, g=.6): put(drm, TEN[rng.integers(len(TEN))] * g * rng.uniform(.85, 1), s)
def bd(s, g=.7): put(drm, BD[rng.integers(len(BD))] * g, s)
def heart(t0, t1, bpm0, bpm1, g=.45):                          # lub-dub on the low drum, quickening
    tt = t0
    while tt < t1:
        bpm = bpm0 + (bpm1 - bpm0) * (tt - t0) / max(1e-3, t1 - t0)
        put(drm, lp(BD[0], 900) * g, tt); put(drm, lp(BD[1], 900) * g * .6, tt + .22 * 60 / bpm)
        tt += 60 / bpm
def corps(t0, t1, bpm, g=1.0, hits=()):
    q = 60 / bpm; b = 0
    while t0 + b * q < t1:
        tb = t0 + b * q; pos = b % 12
        side(tb + q / 2, .38 * g)                                # the side-stick on the off-beats, ticking like steel
        if pos in (2, 5, 7, 9, 11): ten(tb, .55 * g); side(tb, .5 * g)
        if pos in (0, 6): bd(tb, .7 * g)
        b += 1
    for h in hits: put(drm, RIM[rng.integers(len(RIM))] * .55 * g, h)

# ── 5. swords (the I.1 set: real draws, real clashes cut short so nothing rings, scrapes, the air) ──────────────────
fx = np.zeros(N, np.float32)
def ld(p, lpf=None): x = dec(p); x = lp(x, lpf) if lpf else x; return nrm(x)
TICK = []
for i_, ons in ((0, [.06, .21, .37, .5, .64, .99, 1.08, 1.51]), (1, [.06, .14, .55, .78, .99, 1.22, 1.44]), (2, [.03])):
    xx = ld(SRCS + 'rj-game-clash-%d-v1.mp3' % i_)
    for o in ons:
        y = xx[int(max(0, o - .01) * SR):int((o + .26) * SR)].copy(); f_ = int(.16 * SR); y[-f_:] *= np.linspace(1, 0, f_) ** 2.5
        for r_ in (.86, .95, 1.07, 1.17): TICK.append(sg.resample_poly(y, 100, int(round(100 * r_))).astype(np.float32))
drawA = ld(RJ + 'rj-sword-draw-a-v1.mp3'); drawB = ld(RJ + 'rj-sword-draw-b-v1.mp3')
drawA = drawA[:int(1.1 * SR)] * np.r_[np.ones(int(.8 * SR)), np.linspace(1, 0, int(1.1 * SR) - int(.8 * SR))]
drawB = drawB[:int(1.2 * SR)] * np.r_[np.ones(int(.9 * SR)), np.linspace(1, 0, int(1.2 * SR) - int(.9 * SR))]
SCR = []
for src_ in (drawA, drawB):
    for _ in range(4):
        n_ = int(rng.uniform(.25, .55) * SR); o = int(rng.integers(0, max(1, len(src_) - n_))); y = src_[o:o + n_].copy()
        SCR.append(lp(fio(y, .02, .06), 5000))
SW = [ld(RJ + '0128.mp3', 9000)]
def far(x, cut=3500, wet=.4, tail=.8):
    x = lp(hp(np.asarray(x, np.float32), 150), cut); n_ = int(tail * SR)
    ir = (rng.standard_normal(n_) * np.exp(-np.arange(n_) / (n_ / 5))).astype(np.float32); ir /= np.sqrt(np.sum(ir ** 2))
    return (x * (1 - wet * .5) + sg.oaconvolve(x, ir)[:len(x)] * wet).astype(np.float32)
def fight(t0, t1, dens=1.0, db=-19, hits=()):
    tt = t0
    while tt < t1:
        k_ = rng.random()
        if k_ < .55: put(fx, far(TICK[rng.integers(len(TICK))], 6000, .25, .5) * rng.uniform(.6, 1), tt, 10 ** (db / 20))
        elif k_ < .75: put(fx, SCR[rng.integers(len(SCR))] * rng.uniform(.6, .9), tt, 10 ** ((db - 2) / 20))
        else: put(fx, SW[0] * rng.uniform(.5, .9), tt, 10 ** ((db - 5) / 20))
        tt += rng.uniform(.3, .9) / dens
    for h in hits: put(fx, far(TICK[rng.integers(len(TICK))], 6000, .25, .5), h + .02, 10 ** ((db + 1) / 20))

# ── 6. the square: cicadas, the market, the crowd, a dog, thunder, the bell, the door, feet, horses ───────────────────
amb = np.zeros(N, np.float32)
sys.path.insert(0, '/tmp/rj1n/work')
import bed as B
tex = lp(B.texture(END + 2)[:N].astype(np.float32), 1500)
riot_src = np.concatenate([ld(SRCS + 'b2980.mp3', 1700), ld(SRCS + 'b2982.mp3', 1700), ld(SRCS + 'b3382.mp3', 1700)])
riot = np.zeros(N, np.float32); p_ = 0
while p_ < N:
    d = int(rng.uniform(.6, 1.8) * SR); o = int(rng.integers(0, len(riot_src) - d)); seg = fio(riot_src[o:o + d], .12, .12)
    q = min(d, N - p_); riot[p_:p_ + q] += seg[:q]; p_ += d - int(.12 * SR)
riot /= np.float32(np.sqrt(np.mean(riot[::50].astype(np.float64) ** 2)) + 1e-9)
cic = far(lp(ld(E12 + 'b3002.mp3'), 7000), 7000, .3, .6); cic = np.tile(cic, int(N / len(cic)) + 2)[:N]
# the crowd's curve (dB): market murmur, gathering when Tybalt comes, a roar in the duel, the hush, scattering, the city up
K = [(0, -6), (T[12], -6), (T[15], -3), (T[23], -1), (T[31], 1), (T[39], 6), (E_[40], 7), (E_[40] + .2, -14), (T[46], -12), (T[51], -16),
     (T[55], -8), (T[60], 6), (D2b - .3, 8), (D2b + .4, -14), (T[65], 2), (T[69], 0), (T[70] + 2, -10), (END, -14)]
lvl = ctl(K)
R_ON = ctl(list(zip([0, T[31], T[39], E_[40], E_[40] + .2, T[60], D2b, D2b + .4, T[65], T[69] + 3, END], [0, .2, 1, 1, 0, 1, 1, 0, .8, 0, 0])))
LV = np.power(np.float32(10), (lvl - 33) / 20); crowd = tex * LV; crowd += riot * LV * np.float32(10 ** (-4 / 20)) * R_ON; del tex, riot, R_ON, LV, lvl
CI = ctl([(0, 1), (T[51], 1), (T[54], 0), (END, 0)])
amb += cic * np.float32(10 ** (-40 / 20)) * CI; del cic, CI
dog = far(ld(E12 + 'b2353.mp3'), 2600, .5, .9)
put(amb, dog[:int(4 * SR)] * 10 ** (-36 / 20), E_[5] + .8); put(amb, dog[int(6 * SR):int(9 * SR)] * 10 ** (-38 / 20), E_[9] + 1.5)
TH = [far(ld(E12 + 'b%s.mp3' % k), 1800, .5, 1.6) for k in ('3114', '3115', '2718', '3113')]
put(amb, TH[0] * 10 ** (-30 / 20), E_[49] - 1.2)               # far off at the curse
put(amb, TH[2] * 10 ** (-28 / 20), T[52] - 1.0)                # rolling in over Romeo alone
put(amb, TH[1] * 10 ** (-24 / 20), T[60] + .2)                 # the second fight breaks with the storm
put(amb, TH[3] * 10 ** (-31 / 20), T[69] + 4.0)
bell = ld(E12 + 'b0830.mp3'); bell = far(bell[:int(40 * SR)], 3000, .55, 2.0)
bseg = bell[:min(len(bell), at(T[73]) - at(D2b + 2.0))]; bseg = fio(bseg, .5, 8.0)
put(amb, bseg * 10 ** (-33 / 20), D2b + 2.0)                # the city's alarm bell tolling far off
door = far(ld(E12 + 'b0538.mp3')[int(1.0 * SR):int(4.5 * SR)], 2400, .5, .8)
put(amb, door * 10 ** (-36 / 20), E_[50] + 1.2)
steps = far(ld(E12 + 'b1318.mp3'), 2800, .4, .7)
put(amb, fio(steps[int(2 * SR):int(6 * SR)], .2, 1.5) * 10 ** (-36 / 20), T[41] + .3)       # the Capulets running off
put(amb, fio(steps[int(10 * SR):int(13 * SR)], .2, 1.5) * 10 ** (-38 / 20), T[45] + .2)    # the page runs for a surgeon
put(amb, fio(steps[int(20 * SR):int(24 * SR)], .2, 1.5) * 10 ** (-37 / 20), T[64] + .2)    # Romeo runs
put(amb, fio(steps[int(30 * SR):int(36 * SR)], .5, 2.0) * 10 ** (-34 / 20), T[65] - .5)    # the citizens pour in
fall = far(ld(SRCS + 'b2452.mp3'), 2600, .35, .6); put(amb, fall * 10 ** (-28 / 20), D2b - .9)   # Tybalt falls
walk = far(dec(LIB + 'horse_walk_up.mp3'), 2600, .5, 1.0); halt = far(dec(LIB + 'horses_halt.mp3'), 2600, .5, 1.0)
put(amb, fio(walk, 1.5, 1.0) * 10 ** (-34 / 20), T[69] - 1.0); put(amb, halt * 10 ** (-33 / 20), T[69] + len(walk) / SR - 1.8)
put(amb, far(dec(LIB + 'horse_snort.mp3'), 2800, .5, 1.0) * 10 ** (-38 / 20), T[71] + 3)
# the rain (Ian, 25 Dec: "I have a mind to have the duel in the rain"): the heat breaks as Mercutio dies — the first big drops on
# the stones as the thunder rolls in over Romeo alone, a downpour through the second duel, Tybalt's fall and the citizens,
# easing to a steady rain under the Prince (BigSoundBank CC0: summer storm on a terrace 1019, heavy rain 0124, big drops on
# puddles and concrete 1290/1289)
def tilex(x, n, xf=3.0):
    out = np.zeros(n, np.float32); f = int(xf * SR); p_ = 0; w = np.ones(len(x), np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    while p_ < n: q = min(len(x), n - p_); out[p_:p_ + q] += (x * w)[:q]; p_ += len(x) - f
    return out
r0 = at(T[51] - 3); RN = N - r0
storm = tilex(lp(hp(ld(E12 + 'b1019.mp3'), 180), 9000), RN) + tilex(lp(hp(ld(E12 + 'b0124.mp3'), 180), 8000), RN) * .6
drops = tilex(lp(np.r_[ld(E12 + 'b1290.mp3'), ld(E12 + 'b1289.mp3')], 9000), RN)
storm /= np.float32(np.sqrt(np.mean(storm[::40].astype(np.float64) ** 2)) + 1e-9); drops /= np.float32(np.sqrt(np.mean(drops[::40].astype(np.float64) ** 2)) + 1e-9)
RK = [(T[51] - 3, -70), (T[52] - 1, -60), (T[55], -44), (T[57], -36), (T[59], -30), (T[60], -25), (D2b, -24), (T[65], -26), (T[69], -29), (T[73], -32), (END - 6, -34), (END, -70)]
DK = [(T[51] - 3, -70), (T[52] - 1.5, -44), (T[54], -40), (T[57], -40), (T[60], -46), (END, -50)]
rain = np.zeros(N, np.float32)
rain[r0:] = storm * np.power(np.float32(10), ctl(RK)[r0:] / 20) + drops * np.power(np.float32(10), ctl(DK)[r0:] / 20)
del storm, drops
amb = lp(amb, 9000)

# ── 7. the form ───────────────────────────────────────────────────────────────────────────────────────────
falseta(.6, 1.1, .75)                                          # the heat
falseta(E_[3] - 1.0, 1.0, .6, (('Am', [76, 74, 72, 71]), ('E', [71, 68, 69, 68])))
for n in (5, 7, 9, 11): flourish(E_[n] + .05, .7)              # answering Mercutio's jests
heart(T[12] + .5, T[31], 58, 92, .4)                           # Tybalt comes: a heartbeat, quickening
side_t = T[32]
while side_t < T[39]:                                          # the side-stick begins under the taunts
    side(side_t, .22 + .2 * (side_t - T[32]) / max(1, T[39] - T[32])); side_t += 60 / 180 * (2 if side_t < T[36] else 1)
put(fx, drawA, T[31] + .1, 10 ** (-16 / 20)); put(fx, drawB, T[35] + .1, 10 ** (-16 / 20))
hits = compas(D1a, D1b - .3, 180, 1.0); corps(D1a, D1b - .3, 180, 1.0, hits); fight(D1a, D1b - .4, 1.4, -18, hits)
stop(D1b - .25); put(drm, lp(BD[4], 700) * .8, D1b - .25)      # the thrust: one muted chord, one heartbeat
G.tremolo(gtr, E_[44] + .3, 45, [76, 76, 74, 72], 4, 66, .5)   # the lament
G.tremolo(gtr, E_[44] + .3 + 4 * 60 / 66, 41, [72, 71, 69, 69], 4, 66, .45)
G.tremolo(gtr, T[47] + .5, 40, [68, 68, 71, 68], 4, 66, .45)
G.tremolo(gtr, T[47] + .5 + 4 * 60 / 66, 45, [69, 72, 71, 69], 4, 66, .4)
G.tremolo(gtr, E_[49] - 1.0, 41, [69, 69, 68, 68], 3, 60, .4); G.strum(gtr, E_[50] + 1.0, 'E', True, .5, spread=.05)
# low cellos under Romeo alone (the coda's string choir)
VC = {}
for f in glob.glob(VS + 'Strings/Cello Section/susvib/*_v3_1.wav'):
    m = re.search(r'susvib_([A-G]#?)(\d)_v3', f.split('/')[-1])
    if m: VC[12 * (int(m.group(2)) + 1) + G.NOTE[m.group(1)] + 12] = f
def cello(midi, dur):
    k_ = min(VC, key=lambda q: abs(q - midi)); y = wav(VC[k_])
    if midi != k_: y = librosa.resample(y, orig_sr=SR * 2 ** ((midi - k_) / 12), target_sr=SR)
    y = y[:int(dur * SR)]; return fio(np.r_[y, np.zeros(max(0, int(dur * SR) - len(y)), np.float32)], 1.2, 2.0)
strg = np.zeros(N, np.float32)
for m_ in (45, 52, 57): put(strg, cello(m_, E_[54] - T[51] + 2), T[51] - .5, .28)           # A minor, low
for m_ in (40, 47, 52, 56): put(strg, cello(m_, E_[72] - T[72] + 1.5), T[72], .22)          # E under the lament
heart(T[55] + .3, T[59], 84, 120, .45)                          # Tybalt back: the heart racing
side_t = T[57]
while side_t < T[60]: side(side_t, .3); side_t += 60 / 200
hits2 = compas(D2a, D2b, 204, 1.15); corps(D2a, D2b, 204, 1.2, hits2); fight(D2a, D2b, 1.8, -17, hits2)
for h in hits2[::2]: put(drm, TIMP * .55, h)
stop(D2b); put(drm, TIMP * .8, D2b)                             # Tybalt falls: a hard stop
# the Prince: a horn call (VSCO 2 CE F horn) over the crowd as he rides in
HN = {}
for f in glob.glob(VS + 'Brass/F Horn/sus/*_v2_1.wav'):
    m = re.search(r'MOHorn_sus_([A-G]#?)(\d)_v2', f.split('/')[-1])
    if m: HN[12 * (int(m.group(2)) + 1) + G.NOTE[m.group(1)]] = f
def horn(midi, dur):
    k_ = min(HN, key=lambda q: abs(q - midi)); y = wav(HN[k_])
    if midi != k_: y = librosa.resample(y, orig_sr=SR * 2 ** ((midi - k_) / 12), target_sr=SR)
    y = y[:int(dur * SR)]; return fio(y, .04, min(.3, dur / 3))
hn = np.zeros(N, np.float32); tt = T[69] + 1.6
for m_, d in ((57, .35), (57, .18), (62, .5), (66, .5), (69, 1.4)):
    put(hn, horn(m_, d + .15), tt, .5); put(hn, horn(m_ - 12, d + .15), tt + .01, .3); tt += d + .05
for m_ in (50, 57, 62): put(hn, horn(m_, 3.0), tt - 1.3, .2)
hn = far(hn, 5000, .35, 1.8)
# the end: a muffled march out, the guitar's last phrase
tt = T[78] + 2.0
while tt < END - 1:
    for j in range(4): put(drm, lp(TAPS[rng.integers(len(TAPS))], 1500) * .28 * (1 if j else 1.4), tt + j * .5)
    put(drm, lp(BD[2], 700) * .35, tt); tt += 2.0
falseta(E_[79] - 9.0, 1.2, .55, (('Am', [69, 72, 71, 69]), ('F', [65, 69, 67, 65]), ('E', [64, 68, 65, 64])))

# ── 8. the mix ────────────────────────────────────────────────────────────────────────────────────────────
gtr = G.room(gtr, .2, 1.3)
GP = [(0, -27), (D1a - .3, -27), (D1a, -21), (D1b, -21), (D1b + .3, -27), (D2a - .3, -27), (D2a, -19), (D2b + .5, -19), (D2b + .8, -27), (END, -27)]
mus = gtr * np.power(np.float32(10), ctl(GP) / 20) * np.float32(3.2); del gtr
drm2 = G.room(drm, .18, 1.1) * 10 ** (-20 / 20) * 1.6
strg2 = G.room(strg, .3, 2.0) * 10 ** (-24 / 20) * 2.5
fx2 = fx; amb2 = amb; crowd2 = crowd
d6 = duck(6); d4 = duck(4); d3 = duck(3)
bed = mus * d6; bed += crowd2 * d6; del mus, crowd, crowd2, d6
bed += drm2 * d4; bed += strg2 * d4; del d4
bed += fx2 * d3; bed += amb2 * d3; del d3
bed += rain * duck(2); del rain
bed += hn * np.float32(10 ** (-17 / 20))
mix = np.stack([VL + bed * np.float32(.97), VR + bed * np.float32(1.03)], 1); del VL, VR, bed
pk = np.abs(mix).max(); print('peak', round(float(pk), 3))
lim = .93
if pk > lim:
    a_ = np.abs(mix); over = a_ > .8; mix[over] = np.sign(mix[over]) * (.8 + np.tanh((a_[over] - .8) / .2) * .15)
sf.write('/tmp/e12.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/e12.wav', '-b:a', '192k', OUT], check=True)
marks = [[n, round(T[n], 2)] for n in sorted(T)]
json.dump(marks, open(MOUT, 'w'))
json.dump({'T': T, 'E': E_, 'END': END}, open('/tmp/e12-times.json', 'w'))
print('wrote', OUT)
