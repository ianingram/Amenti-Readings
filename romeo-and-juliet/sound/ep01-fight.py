# R&J I.1 · 20 Dec 2026 · the brawl rebuilt (Ian: "a broken drum playing badly… no score… as things get out of hand we
# should hear the drums start to roll… listen to Treasure Island… when the magistrate arrives it sounds like strings, not horns").
# From "Do you bite your thumb at us, sir?" (cue 34) to the Prince's first words (cue 68). The October track had the voices and
# its old clatter baked together, so the 24 lines were re-voiced (voice-sampler, brawl directions; Lady Montague = Ian's Sulafat
# take) and everything under them is new: the market crowd that turns into a riot, real swords, clubs, a stall going over,
# the Prince's rockets, and a score in the Treasure Island manner (VSCO 2 CE): a cello pulse and a heartbeat drum under the
# quarrel, a timpani roll into "Draw", side drums, bass drum, timpani and horns in the fight, a hush under Tybalt, the drums
# rolling as the riot grows, a crescendo cut dead by a trumpet-and-horn fanfare for the Prince.
# usage: fight.py <takes dir> <v15.mp3> <out.mp3> <layout.json>
import sys, os, json, glob, re, subprocess, numpy as np, scipy.signal as sg, scipy.io.wavfile as wv
TAKES, SRC, OUTF, LAY = sys.argv[1:5]
HERE = '/home/claude/Amenti-Readings/'
src = open(HERE + 'dracula/sound/build-journey.py').read().split('# ── the form')[0].replace('SR = 48000', 'SR = 44100')
sys.argv = [sys.argv[0], '/tmp/fight/']
exec(src)
rng = np.random.default_rng(1597)
BANK['horn'] = bank('Brass/F Horn/sus/*.wav', r'MOHorn_sus_([A-G]#?\d)_v2')
BANK['tpt'] = bank('Brass/Trumpet/sus/*.wav', r'SHTrumpet_sus_([A-G]#?\d)_v3')
BANK['tpt_st'] = bank('Brass/Trumpet/stac/*.wav', r'SHTrumpet_stac_([A-G]#?\d)_v3_rr1')
for k in ('horn', 'tpt', 'tpt_st'):
    if not BANK[k]: raise SystemExit('empty bank ' + k)

def dec(p, ch=1, af=None):
    a = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    x = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()

# ── 1. the lines, laid out ───────────────────────────────────────────────────────────────────────────────
E = json.load(open(HERE + 'romeo-and-juliet/ep01.json')); mk = dict(map(tuple, E['cues'][0]['marks']))
role = {q['n']: q['role'] for q in E['cues']}
tags = json.load(open(TAKES + '/../sheet.json'))['tags']
take = {n: TAKES + '/%02d.wav' % (i + 1) for i, n in enumerate(tags)}
take[66] = '/tmp/lm/03.wav'                                   # Lady Montague, Sulafat (Ian's pick)
def voice(p):
    y = dec(p, 1, 'highpass=f=100,lowpass=f=6200,lowpass=f=6800')
    w = int(.02 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); on = np.where(e > -45)[0]
    return y[on[0] * w:(on[-1] + 1) * w]
# gaps after each line: quick in the quarrel, ripostes in the insults, room for the action where Shakespeare puts it
GAP = {34: .35, 35: .25, 36: .3, 37: .2, 38: .15, 39: .4, 40: .25, 41: .3, 42: .3, 43: .2, 44: 1.2, 46: .3, 47: .25, 48: .12,
       49: 7.8,                       # [They fight.] (Ian: a beat more before "Part, fools!")
       51: 1.6,                       # [Beats down their swords.] Enter Tybalt
       54: .5, 55: .4,
       56: 8.0,                       # [They fight.] Enter citizens
       59: 3.0,                       # Enter Capulet
       61: .3, 62: .5, 63: 2.0,       # Enter Montague
       65: .25,
       66: 11.0}                      # the riot at its height, the rockets — then the fanfare
T0 = mk[34]; t = T0; place = {}; lines = {}
order = [n for n in sorted(take) if 34 <= n <= 66]
def tighten(y, maxgap=0.1, tempo=1.25):
    # 21 Dec, Ian: "Clubs, bills and partisans… down with the Capulets — this line is spoken too slowly": the pauses between
    # the cries cut to a breath, then the whole line quickened (pitch kept). The time saved goes to the riot after it.
    w = int(.01 * SR); e = 20 * np.log10(np.sqrt((y[:len(y) // w * w] ** 2).reshape(-1, w).mean(1)) + 1e-9); q = e < e.max() - 30
    keep = np.ones(len(y), bool); i = 0; mg = int(maxgap / .01)
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i > mg: keep[(i + mg // 2) * w:(j - mg // 2) * w] = False
            i = j
        else: i += 1
    z = y[keep].astype(np.float32)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'atempo=%.3f' % tempo, '-f', 'f32le', '-'],
                       input=z.tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()
for n in order:
    y = voice(take[n]); saved = 0.0
    if n == 59: y0 = len(y); y = tighten(y); saved = (y0 - len(y)) / SR; print('cue 59: %.2f s -> %.2f s' % (y0 / SR, len(y) / SR))
    lines[n] = y; place[n] = t; t += len(y) / SR + GAP.get(n, .3) + saved
FAN = t                                                       # the fanfare starts here
FAN_LEN = 5.2
PRINCE = FAN + FAN_LEN + 3.0                                  # the Prince speaks (cue 68)
L = PRINCE + 1.0 - T0
N = int(L * SR); at = lambda x: x - T0
print('region', round(T0, 2), '->', round(PRINCE, 2), 'was', mk[34], '->', mk[68], 'delta', round(PRINCE - mk[68], 2))

# new marks for 34..68 (stage directions take the time of the action they describe)
newmk = {n: round(place[n], 2) for n in place}
end = {n: place[n] + len(lines[n]) / SR for n in place}
newmk[45] = newmk[46]; newmk[50] = round(end[49] + .3, 2); newmk[52] = newmk[53] = newmk[54]
newmk[57] = newmk[58] = newmk[59]; newmk[60] = newmk[61]; newmk[64] = newmk[65]; newmk[67] = newmk[68] = round(PRINCE, 2)

# ── 2. the voices, at a few paces in the square ─────────────────────────────────────────────────────────────
ref = dec(SRC, 1)[int(236.3 * SR):int(242.6 * SR)]           # Sampson, cue 33, as it plays now: the level to match
def vdb(z):
    q = int(.05 * SR); n_ = len(z) // q; d_ = 20 * np.log10(np.sqrt((z[:n_ * q] ** 2).reshape(n_, q).mean(1)) + 1e-9)
    return np.percentile(d_[d_ > d_.max() - 20], 60)
RV = vdb(ref)
VL = np.zeros(N, np.float32); VR = np.zeros(N, np.float32); speech = np.zeros(N, np.float32)
LOUD = {51: 2.5, 59: 3.0, 61: 2.0, 65: 1.5, 66: 3.0, 49: 1.5, 56: 1.0}   # shouts carry over the din
for n in order:
    y = lines[n]; y = y * 10 ** ((RV + LOUD.get(n, 0) - vdb(y)) / 20)
    Ly, Ry = y.copy(), y.copy()
    for d, g in ((0.019, .16), (0.043, .10), (0.071, .06)): k = int(d * SR); Ly[k:] += g * y[:-k]
    for d, g in ((0.024, .15), (0.037, .11), (0.083, .05)): k = int(d * SR); Ry[k:] += g * y[:-k]
    s = int(at(place[n]) * SR); m = min(len(y), N - s)
    VL[s:s + m] += Ly[:m]; VR[s:s + m] += Ry[:m]; speech[s:s + m] = 1
k = int(.25 * SR); c = np.cumsum(np.r_[0, speech]); sp = np.clip((c[k:] - c[:-k]) / k * 1.5, 0, 1); sp = np.r_[sp, np.zeros(N - len(sp))]
duck = lambda db: 10 ** (-db * sp / 20)                       # under speech, music and effects step back

# ── 3. the score ─────────────────────────────────────────────────────────────────────────────────────────────
BPM = 112.0; BEAT = 60 / BPM; BAR = 4 * BEAT
mus = np.zeros(N, np.float32); drums = np.zeros(N, np.float32)
TB = 'Timpani/'
def timp(m, g):
    f, base = (TB + 'Timpani1_Hit_v3_rr1_Sum.wav', 41.5) if m < 48 else (TB + 'Timpani2_Hit_v3_rr1_Sum.wav', 46.6)
    return perc(f, m - base) * g
def troll(m, d, g=1.0, shape=2.0):
    x = perc(TB + 'Rolls/Timpani1_Roll_v5_rr1_Sum.wav', m - 42.4); n = int(d * SR)
    out = np.zeros(n, np.float32); seg = x[int(.3 * SR):max(int(.3 * SR) + int(.8 * SR), len(x) - int(.6 * SR))]
    p = 0; xf = int(.3 * SR); w = np.ones(len(seg)); w[:xf] = np.linspace(0, 1, xf); w[-xf:] = np.linspace(1, 0, xf)
    while p < n: q = min(len(seg), n - p); out[p:p + q] += seg[:q] * w[:q]; p += len(seg) - xf
    return out * np.linspace(.08, 1, n) ** shape * g
def sroll(d, g=1.0, shape=1.6, v=5):
    x = perc('Snare2-rollSN_v%d_rr1_Sum.wav' % v); n = int(d * SR)
    seg = x[int(.2 * SR):len(x) - int(.3 * SR)]; out = np.zeros(n, np.float32); p = 0; xf = int(.25 * SR)
    w = np.ones(len(seg)); w[:xf] = np.linspace(0, 1, xf); w[-xf:] = np.linspace(1, 0, xf)
    while p < n: q = min(len(seg), n - p); out[p:p + q] += seg[:q] * w[:q]; p += len(seg) - xf
    return out * np.linspace(.1, 1, n) ** shape * g
SN = lambda v, rr: perc('Snare2-HitSN_v%d_rr%d_Sum.wav' % (v, rr))
BD = lambda v, rr: perc('BDrumNewhit_v%d_rr%d_Sum.wav' % (v, rr))
TAP = lambda v, rr: perc('Snare2-taps_v%d_rr%d_Sum.wav' % (v, rr))
D2, A1, F2, E2, C2, Bb1 = 38, 33, 41, 40, 36, 34
OST = [D2, D2, F2, D2, E2, D2, C2, A1]                         # the cello's restless eighths, D minor
CHORDS = [(D2, 'm'), (Bb1, ''), (C2, ''), (A1, '')]            # Dm  Bb  C  A
def triad(r, q): return [r, r + (3 if q == 'm' else 4), r + 7]

def bars(t0, t1):
    b = t0
    while b < t1 - 1e-6: yield b; b += BAR

def pulse(t0, t1, g, oct=0, inst='vc_spic'):
    for i, b in enumerate(bars(t0, t1)):
        for e in range(8):
            tt = b + e * BEAT / 2
            if tt >= t1: break
            put(mus, short(inst, OST[e] + oct + (12 if inst == 'vla_spic' else 0), .26, rr=e), at(tt), g * (1.15 if e == 0 else .85))
def heart(t0, t1, g):
    for b in bars(t0, t1):
        put(drums, BD(3, 1), at(b), g); put(drums, BD(2, 2), at(b + BEAT * .55), g * .6)
def march(t0, t1, g, rolls=True):
    for i, b in enumerate(bars(t0, t1)):
        put(drums, BD(5, 1 + i % 2), at(b), g); put(drums, BD(4, 2 - i % 2), at(b + 2 * BEAT), g * .85)
        put(drums, SN(5, 1 + i % 2), at(b + BEAT), g * .6); put(drums, SN(5, 2 - i % 2), at(b + 3 * BEAT), g * .6)
        for e in (1, 3, 5, 7): put(drums, TAP(2, 1 + e % 2), at(b + e * BEAT / 2), g * .25)
        if rolls and i % 2 == 1: put(drums, sroll(BEAT * 2, g * .55, 1.2), at(b + 2 * BEAT))
        if i % 2 == 0: put(drums, timp(D2 if (i // 2) % 2 == 0 else A1 + 12, g * 1.1), at(b))
def horns(t0, t1, g):
    for i, b in enumerate(bars(t0, t1)):
        if i % 2: continue
        r, q = CHORDS[(i // 2) % 4]
        for m in triad(r + 12, q):
            x = held('horn', m + 12, BAR * 1.6); a = int(.04 * SR); x[:a] *= np.linspace(0, 1, a)
            x *= np.r_[np.ones(int(.35 * SR)), np.linspace(1, .45, len(x) - int(.35 * SR))]
            put(mus, x, at(b), g)
def strings_hush(t0, t1, g):
    d = t1 - t0
    for m, gg in ((D2, 1), (D2 + 7, .7), (D2 + 12, .5)):
        x = held('vc_sus' if m < 48 else 'vla_sus', m, d); a = int(2.0 * SR); x[:a] *= np.linspace(0, 1, a)
        put(mus, x, at(t0), g * gg)
    for b in bars(t0, t1 - BAR): put(drums, timp(D2, g * .9), at(b))

S = place
Q_END = place[49]                                              # the quarrel: up to "Draw, if you be men"
F1 = end[49] + .2                                              # the first fight
BEN = place[51]; TYB = place[54]
DUEL = end[56] - .15                                           # "Have at thee, coward!" — the duel
RIOT = place[59]
# A  the quarrel: the cello's pulse, a heartbeat drum, taps creeping in; a timpani roll into the draw
pulse(T0, Q_END, .20); heart(T0, Q_END, .30)
for b in bars(T0 + (Q_END - T0) / 2, Q_END - 1.0):
    for e in (1, 3, 5, 7): put(drums, TAP(1, 1 + e % 2), at(b + e * BEAT / 2), .16)
put(drums, troll(D2, Q_END - place[48] + 2.0, .9), at(place[48] - .6)); put(drums, timp(D2, 1.4), at(end[49] - .9))
# B  the fight: drums, timpani, side drums rolling, horns, cellos and violas driving
march(F1 - 1.0, BEN, .75); pulse(F1 - 1.0, BEN, .32); pulse(F1 - 1.0, BEN, .26, inst='vla_spic'); horns(F1 - 1.0, BEN, .16)
# C  "Part, fools!": the drums thin, a side-drum roll holds the tension, a timpani stroke as Tybalt walks in
pulse(BEN, TYB, .22); put(drums, sroll(TYB - BEN, .45, 1.0), at(BEN)); put(drums, timp(A1 + 12, 1.3), at(TYB - .25))
# D  Tybalt and Benvolio: a hush — low strings, a slow timpani heartbeat
strings_hush(TYB, DUEL, .16)
# E  "Have at thee": the duel bursts in; F the riot — the drums roll in waves and climb
put(drums, troll(D2, 3.0, .6), at(DUEL - 3.0))
march(DUEL, FAN - 10.5, .85); pulse(DUEL, FAN - 10.5, .34); pulse(DUEL, FAN - 10.5, .28, inst='vla_spic'); horns(DUEL, FAN - 10.5, .18)
for b in bars(RIOT, FAN - 12):
    if int((b - RIOT) / BAR) % 4 == 3: put(drums, sroll(BAR, .7, 1.6), at(b))
# G  the height of it: everything climbs on one long roll of timpani and side drums — and stops dead for the fanfare
CL = 10.5
put(drums, troll(D2, CL, 1.6, 2.4), at(FAN - CL)); put(drums, sroll(CL, 1.0, 2.6, v=5), at(FAN - CL))
pulse(FAN - CL, FAN - .05, .38); pulse(FAN - CL, FAN - .05, .30, inst='vla_spic')
for b in bars(FAN - CL, FAN - .1): put(drums, BD(6, 1), at(b), .8)
cut = int(at(FAN - .02) * SR); f = int(.04 * SR)
for buf in (mus, drums): buf[cut:cut + f] *= np.linspace(1, 0, f); buf[cut + f:] = 0
# H  the Prince: a fanfare on trumpets over horns and a timpani roll — D major, bright
fan = np.zeros(N, np.float32)
def tnote(m, d, g, st=False):
    if st: x = short('tpt_st', m, max(d, .18)); return x * g
    x = held('tpt', m, d); a = int(.025 * SR); x[:a] *= np.linspace(0, 1, a); return x * g
fig = [(69, .14, 1), (69, .14, 1), (69, .14, 1), (74, .9, 0), (69, .3, 0), (74, .3, 0), (78, .3, 0), (81, 1.9, 0)]
tt = FAN
for m, d, st in fig:
    put(fan, tnote(m, d + (.02 if st else .1), .55, st), at(tt)); put(fan, tnote(m - 12 + (5 if m == 81 else 0), d + .1, .3, st), at(tt) + .01)
    tt += d + (.02 if st else .04)
for m in (50, 54, 57, 62):                                     # horns sustain D major under the call
    x = held('horn', m + 12, 3.6); a = int(.15 * SR); x[:a] *= np.linspace(0, 1, a); put(fan, x, at(FAN + 1.15), .22)
put(fan, troll(D2, 2.6, .8, 1.0) * np.linspace(1, 0, int(2.6 * SR)) ** .5, at(FAN + 1.15)); put(fan, timp(D2, 1.3), at(FAN + 1.15))
put(fan, timp(A1 + 12, 1.0), at(tt - 1.9)); put(fan, timp(D2, 1.4), at(tt))
fan = reverb(fan, 2.4, .28, 7, 6000)

mus = reverb(mus, 2.0, .22, 3, 5500); drums = reverb(drums, 1.6, .18, 4, 7000)

# ── 4. the square: crowd, then riot; swords, clubs, a stall going over; the rockets ─────────────────────────────
sys.path.insert(0, '/tmp/rj1n/work')
import bed as B
SRB = B.SR
def toSR(x): return sg.resample_poly(x, SR, SRB).astype(np.float32) if SRB != SR else x
tex = toSR(B.texture(L + 1))[:N]
def load(n, lp_=None):
    x = dec('/tmp/fight/src/%s.mp3' % n)
    if lp_: x = lp(x, lp_)
    return x / (np.abs(x).max() + 1e-9)
# riot grains: protest crowds chopped and shuffled so no words survive, darkened
riot_src = np.concatenate([load('b2980', 1700), load('b2982', 1700), load('b3382', 1700)])
riot = np.zeros(N, np.float32); p = 0; f = int(.12 * SR)
while p < N:
    d = int(rng.uniform(.6, 1.8) * SR); o = int(rng.integers(0, len(riot_src) - d)); seg = riot_src[o:o + d].copy()
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f); q = min(d, N - p); riot[p:p + q] += seg[:q]; p += d - f
# the crowd's curve (dB) on the story: buzzing market, a hush as they square up, a roar at the draw, a hush under Tybalt,
# the riot climbing, the hush when the fanfare sounds
K = [(T0, -2), (place[37], -5), (place[42], -7), (Q_END, -8), (end[49], 3), (F1 + 3, 5), (BEN, 2), (TYB, -10), (DUEL - .5, -10),
     (DUEL + 1, 5), (RIOT, 7), (FAN - CL, 6), (FAN - 1, 9), (FAN + .6, -14), (PRINCE, -22)]
kt = np.array([a for a, _ in K]) - T0; kv = np.array([b for _, b in K])
lvl = np.interp(np.arange(N) / SR, kt, kv)
R_ON = np.interp(np.arange(N) / SR, kt, [0, 0, 0, 0, .7, 1, .6, .1, .1, 1, 1, 1, 1, .2, 0])
crowd = tex * 10 ** ((-30.5 + lvl - 6 * sp) / 20) + riot * 10 ** ((-34 + lvl - 6 * sp) / 20) * R_ON
ROCK_ = place[65] + 8.0; tq_ = np.arange(N) / SR + T0
# (21 Dec: no fireworks — Ian: 'get rid of the crackling sounds'; the riot keeps its level)
fx = np.zeros(N, np.float32)
def unbell(x):
    i = int(np.argmax(np.abs(x))); x = x[max(0, i - int(.004 * SR)):].copy(); n = len(x); tt = np.arange(n) / SR
    x *= np.where(tt < .06, 1.0, np.exp(-(tt - .06) / .035))
    for fq in (446, 586, 892, 1172, 1393, 2786, 3848, 521, 1042, 1436):
        b_, a_ = sg.iirnotch(fq, 6, SR); x = sg.filtfilt(b_, a_, x)
    return x[:int(.4 * SR)].astype(np.float32)
STR = [unbell(load(k)) for k in ('sword-clash', 'sword-parry', 'sword-beat')]
cut_ = load('cutlass-clash'); on_ = [.33, .99]; STR += [unbell(cut_[int((o - .02) * SR):int((o + .5) * SR)]) for o in on_]
SW = [load(f'/../../rj1n/src/{k}', 9000) for k in ('0128',)]
drawA = load('/../../rj1n/src/rj-sword-draw-a-v1'); drawB = load('/../../rj1n/src/rj-sword-draw-b-v1')
wood = load('b1025'); wood_on = [.11, .42, .74, 1.07, 1.39, 1.71, 2.03, 2.36, 2.68, 3.01]
def hit(x, tt, db, pan=0.0):
    put(fx, x * 10 ** (db / 20), at(tt))
# 20 Dec (Ian: "the same tinker bell sound… after 'remember thy washing blow'"): no ringing steel at all. Sword-and-buckler
# fighting is heard as blows on the bucklers (wood and leather: dull thuds), blades scraping along each other (the real draws,
# cut short), the air, and the real recorded clashes we have (courter, CC0), each cut to 0.4 s so nothing rings on.
def tick_(x):
    i = int(np.argmax(np.abs(x))); y = x[max(0, i - int(.003 * SR)):i + int(.06 * SR)].copy()
    y *= np.exp(-np.arange(len(y)) / (.012 * SR)); return lp(y.astype(np.float32), 2600)
TICK = []                                                     # the real clashes (Freesound, courter, CC0 — the fencing game's)
for i_, ons in ((0, [.06, .21, .37, .5, .64, .99, 1.08, 1.51]), (1, [.06, .14, .55, .78, .99, 1.22, 1.44]), (2, [.03])):
    xx = load('rj-game-clash-%d-v1' % i_)
    for o in ons:
        y = xx[int(max(0, o - .01) * SR):int((o + .26) * SR)].copy(); f_ = int(.16 * SR); y[-f_:] *= np.linspace(1, 0, f_) ** 2.5
        for r_ in (.86, .95, 1.07, 1.17):                     # each clash at a different pitch: no one note rings through the fight
            TICK.append(sg.resample_poly(y, 100, int(round(100 * r_))).astype(np.float32))
drawA = drawA[:int(1.1 * SR)] * np.r_[np.ones(int(.8 * SR)), np.linspace(1, 0, int(1.1 * SR) - int(.8 * SR))]
drawB = drawB[:int(1.2 * SR)] * np.r_[np.ones(int(.9 * SR)), np.linspace(1, 0, int(1.2 * SR) - int(.9 * SR))]
woodx = load('b1025'); BUCK = []
for o in wood_on[:8]:
    y = woodx[int(o * SR):int((o + .22) * SR)]; BUCK.append(lp(load_semis(y, -4) if False else y, 2200))
SCR = []
for src_ in (drawA, drawB):
    for k in range(4):
        n = int(rng.uniform(.25, .55) * SR); o = int(rng.integers(0, max(1, len(src_) - n))); y = src_[o:o + n].copy()
        f_ = int(.02 * SR); y[:f_] *= np.linspace(0, 1, f_); y[-f_ * 3:] *= np.linspace(1, 0, f_ * 3); SCR.append(lp(y, 5000))
def fight(t0, t1, dens=1.0, db=-17):
    tt = t0
    while tt < t1:
        k = rng.random()
        if k < .45: hit(TICK[rng.integers(0, len(TICK))] * rng.uniform(.6, 1), tt, db)
        elif k < .65: hit(BUCK[rng.integers(0, len(BUCK))] * rng.uniform(.7, 1), tt, db + 1)
        elif k < .78: hit(SCR[rng.integers(0, len(SCR))] * rng.uniform(.6, .9), tt, db - 2)
        else: hit(SW[rng.integers(0, len(SW))] * rng.uniform(.5, .9), tt, db - 4)
        tt += rng.uniform(.35, 1.0) / dens
axe = load('b0536')
def club(tt, db):
    o = wood_on[rng.integers(0, len(wood_on))]; hit(wood[int(o * SR):int((o + .3) * SR)], tt, db)
hit(drawA, place[49] + .4, -12); hit(drawB, place[49] + 1.3, -13)                  # "Draw, if you be men"
fight(end[49] - .2, BEN - .2, 1.2, -16)
crash = load('b1647'); hit(crash, end[49] + 1.4, -18); hit(load('b0516')[int(.4 * SR):int(2.2 * SR)], end[49] + 1.5, -19)  # a stall goes over
for k_, o in (('b1643', 0), ('b1645', .4)): hit(load(k_), end[49] + 1.9 + o, -22)
hit(drawA, TYB - .3, -14)     # Tybalt draws
fight(BEN, BEN + 1.4, 2.0, -15)                                                    # Benvolio beats down their swords
fight(DUEL, RIOT + 1, 1.5, -15)
fight(RIOT, FAN - .3, 1.6, -17)
tt = RIOT
while tt < FAN - .5:
    club(tt, -18); tt += rng.uniform(.5, 1.6)
for k_, tt in (('b2452', RIOT + 4), ('b2456', RIOT + 11), ('b2454', FAN - 6)): hit(load(k_), tt, -20)
fxd = fx * duck(5); np.save("/tmp/fight/fx.npy", fx)
# fireworks: from the first rocket (the board shows the rockets 8 s after Montague's line starts)
fw = load('/../../cb/fw0831')[int(40 * SR):int(64 * SR)]
ROCK = place[65] + 8.0
fwl = np.zeros(N, np.float32); put(fwl, fw, at(ROCK))
tq = np.arange(N) / SR + T0
fwl *= np.interp(tq, [ROCK, ROCK + 1, FAN - .2, FAN + .3, FAN + FAN_LEN, FAN + FAN_LEN + 1, PRINCE - .5, PRINCE], [0, 1, 1, .45, .45, .8, .8, 0]) * 10 ** (1.5 / 20)   # Ian 20 Dec: the rockets must be heard overhead
fwl = (np.tanh(fwl / .6) * .6).astype(np.float32) * 0.0   # 21 Dec, Ian: 'get rid of the crackling sounds' — the fireworks are out

# ── 5. mix ────────────────────────────────────────────────────────────────────────────────────────────────────
M = mus * duck(8) * 10 ** (-3 / 20) + drums * duck(7) * 10 ** (-4 / 20) + fan * 10 ** (-2 / 20)
amb = crowd + fxd + fwl
w_=slice(int(at(ROCK+1)*SR),int(at(FAN-1)*SR)); r_=lambda x: round(float(20*np.log10(np.sqrt(np.mean(x[w_]**2))+1e-9)),1)
print('rockets window dB: fireworks',r_(fwl),'crowd',r_(crowd),'fx',r_(fxd),'music',r_(mus*duck(8)*10**(-3/20)),'drums',r_(drums*duck(7)*10**(-4/20)))
d = int(.011 * SR)
Lm = VL + M + amb; Rm = VR + M * .96 + np.r_[np.zeros(d), amb[:-d]]
reg = np.stack([Lm, Rm], 1)
old = dec(SRC, 2)
a, b = int((T0 - .6) * SR), int(mk[68] * SR)
xf = int(.6 * SR)
head = old[:a + xf].copy(); tail = old[b:].copy()
r_ = np.linspace(0, 1, xf)[:, None]
pre = np.zeros((int(.6 * SR), 2), np.float32)
reg = np.concatenate([pre, reg])
reg[:xf] = head[-xf:] * (1 - r_) + reg[:xf] * r_
out = np.concatenate([head[:-xf], reg[:-int(1.0 * SR)], tail])
pk = np.abs(out).max(); print('peak', round(float(pk), 3))
if pk > .97: out *= .97 / pk
out.astype(np.float32).tofile('/tmp/fight/out.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/fight/out.f32', '-b:a', '128k', OUTF], check=True)
json.dump({'T0': T0, 'old68': mk[68], 'new68': PRINCE, 'delta': PRINCE - mk[68], 'marks': newmk, 'place': place, 'end': end,
           'FAN': FAN, 'ROCK': ROCK}, open(LAY, 'w'), indent=1)
print('fanfare at', round(FAN, 2), 'Prince at', round(PRINCE, 2))
