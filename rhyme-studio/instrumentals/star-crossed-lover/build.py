# Star-Crossed Lover — instrumental (Ian, 1 Jan 2027: "lets move to the next instrumental"; 7.5 min or more, from our own
# music, free). The night of the feast: alone, the band, the dance, the meeting, Tybalt watching, the blast-off, alone again.
# A minor, 120. The lead is the song's own tune (Ian's hook, ep05-party-song.py HA/HB1/HB2) on real recorded instruments
# (VSCO 2 CE, CC0), with a new verse tune. As recorded: the party band (its intro, verses, hooks, build, lift-off, guitar
# solo), the play's love theme (score-lovers, F major), the Prince of Cats guitar for Tybalt, and from Meet Me at Zeno the
# 12-string and the Latin choir (O lux beatissima). Nothing is re-pitched; each piece keeps its own tempo.
# usage: build.py out.mp3|out.flac     sources in /tmp/zi (see prince-of-cats/build.py)
import sys
_src = open('/home/claude/Amenti-Readings/rhyme-studio/instrumentals/prince-of-cats/build.py').read()
exec(_src.split('# ---- the other scores')[0].replace('TOTAL = 580', 'TOTAL = 490').replace('np.zeros((L, 2))', 'np.zeros((L, 2), np.float32)').replace("dec('/tmp/zi/pc-band.mp3')", 'None').replace("dec('/tmp/zi/pc-voices.mp3')", "dec('/tmp/zi/pc-voices.mp3').astype(np.float32)"))                          # the banks, note(), place(), fade(), the clips
exec(_src[_src.index('A4 = 69'):_src.index("SCALE = [57")])            # Tybalt's motifs
from suite_lib import organ_part
HP = bank(f'{V}/Strings/Harp/*.wav')
for k in ('hp', 'vc', 'org', 'vol', 'choir', 'crash'): mix[k] = np.zeros((L, 2), np.float32)
Q = 0.5; BR = 2.0                                                       # a beat and a bar at 120
def rmsdb(x): a = np.abs(x).max(1) > 1e-4; return 20 * np.log10(np.sqrt(np.mean(x[a] ** 2)) + 1e-9)
SRCA = {}
def piece(f, a, d, t0, db, fi=0.03, fo=0.2, track='band'):
    """seconds a..a+d of a recording, brought to its own level (db rms), laid at t0"""
    if f not in SRCA: SRCA[f] = dec(f).astype(np.float32)
    y = SRCA[f][int(a * SR): int((a + d + fo) * SR)].copy(); y *= 10 ** ((db - rmsdb(y)) / 20); place(track, fade(y, fi, fo), t0); return d
SL = '/tmp/zi/src/star-crossed-lover-band-m1.mp3'
def stem(b0, n, t0, db, **k): return piece(SL, b0 * BR, n * BR, t0, db, **k)
HA = [(72, 0, .5), (74, .5, .5), (77, 1, 1), (76, 2, .5), (74, 2.5, .5), (72, 3, 1), (71, 4, .5), (74, 4.5, .5), (79, 5, .5), (77, 5.5, .5), (74, 6, 2)]
HB1 = [(72, 0, 1), (74, 1, 1), (76, 2, 2), (76, 4, 1), (79, 5, 1), (81, 6, 2)]
HB2 = [(76, 0, 1), (74, 1, 1), (71, 2, 2), (72, 4, 1), (71, 5, 1), (69, 6, 2)]
HOOK = [(m, b + 8 * k, d) for k, P_ in enumerate((HA, HB1, HA, HB2)) for m, b, d in P_]
LIFT = [(m, b + 8 * k, d) for k, P_ in enumerate((HB1, HB2)) for m, b, d in P_]
HCH = ['F', 'G', 'Am', 'Am', 'F', 'G', 'E', 'Am']; VCH = ['Am', 'F', 'C', 'G'] * 2
VERSE = [(76, 0, 1.5), (74, 1.5, .5), (72, 2, 1), (69, 3, 1), (72, 4, 1), (77, 5, 1), (76, 6, .5), (74, 6.5, .5), (72, 7, 1),
         (76, 8, 1.5), (79, 9.5, .5), (76, 10, 1), (72, 11, 1), (74, 12, 1.5), (71, 13.5, .5), (74, 14, 2),
         (81, 16, 1), (79, 17, .5), (76, 17.5, .5), (72, 18, 2), (77, 20, 1), (76, 21, 1), (72, 22, 1), (69, 23, 1),
         (79, 24, 1), (76, 25, 1), (72, 26, 1), (76, 27, 1), (74, 28, 2), (71, 30, 1), (74, 31, 1)]
def tune(track, bl, ns, t0, shift=0, pan=0., g=1., stretch=1., q=Q, legato=1.0, att=.03):
    for m, b, d in ns:
        place(track, note(bl, m + shift, d * q * stretch * legato, rel=.25 * max(1, stretch * .8), att=att, vel=(1 if b % 1 == 0 else .88) + rng.normal(0, .04)), t0 + b * q * stretch + rng.normal(0, .006), pan, g)
RT = {'Am': (45, 3), 'F': (41, 4), 'C': (48, 4), 'G': (43, 4), 'E': (40, 4), 'Dm': (50, 3)}
def harp(chs, t0, bar=BR, n=8, g=1., up=12):
    for b, c in enumerate(chs):
        r, th = RT[c]; ts = [r, r + 7, r + 12, r + 12 + th, r + 19, r + 24]; P_ = [0, 2, 3, 4, 5, 4, 3, 2] if n == 8 else [0, 1, 2, 3, 4, 5, 4, 3, 4, 5, 4, 3, 2, 3, 2, 1]
        for k in range(n): place('hp', note(HP, ts[P_[k]] + up, 1.6, rel=1.1, att=.005, vel=.95 if k == 0 else .68 + rng.normal(0, .04)), t0 + b * bar + k * bar / n + rng.normal(0, .008), -.25 + .1 * (k % 3), g)
def low(chs, t0, bar=BR, g=1.):
    for b, c in enumerate(chs): m = RT[c][0]; place('vc', note(VC, m if m >= 43 else m + 12, bar + .1, rel=.6, att=.2, vel=.9), t0 + b * bar, .2, g)
ORG = []
def organ(chs, t0, bar, lev, reg=('bourdon16', 'principal8')):
    for b, c in enumerate(chs):
        r, th = RT[c]; ns = [n + 12 if n < 55 else n for n in (r + 12, r + 12 + th, r + 19)]; ORG.append((t0 + b * bar, bar, ns, [r - 12 if r >= 41 else r], lev, list(reg)))
CRASH = [DR.load(f) for f in sorted(glob.glob(f'{V}/Percussion/cymbal-crash1*.wav'))] or [DR.load(f) for f in sorted(glob.glob(f'{V}/Percussion/susCymb1-hit*.wav'))]
def crash(t0, g=1.): place('crash', DR.norm(CRASH[int(t0) % len(CRASH)])[:int(3.5 * SR)], t0, .2, g)
def runs(t0, chs, track='vn', bl=None, pan=-.2, g=.8, shift=0):
    SC_ = {'Am': [69, 71, 72, 74, 76, 77, 79, 81, 83, 84], 'F': [65, 67, 69, 71, 72, 74, 76, 77, 79, 81], 'G': [67, 69, 71, 72, 74, 76, 77, 79, 81, 83], 'E': [68, 69, 71, 72, 74, 76, 77, 80, 81, 83]}
    for b, c in enumerate(chs):
        s_ = SC_[c]; P_ = [0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 5, 6, 7] if b % 2 == 0 else [9, 8, 7, 6, 7, 6, 5, 4, 5, 4, 3, 2, 3, 2, 1, 0]
        for k, i in enumerate(P_): place(track, note(bl or VN, s_[i] + shift, .12, rel=.08, att=.01, vel=1 if k % 4 == 0 else .75), t0 + b * BR + k * BR / 16 + rng.normal(0, .004), pan, g)
ZS = json.load(open('/home/claude/Amenti-Readings/rhyme-studio/song-two/song.json')); ZC = {c['id']: c for c in ZS['clips']}; ZV = dec('/tmp/zi/voices-86477b8d.mp3').astype(np.float32); ZB = 60 / 104
def zeno(cid, bar0, t0, track, g=1., fi=0., fo=0.):
    c = ZC[cid]; place(track, fade(ZV[int(c['at'] * SR): int((c['at'] + c['len']) * SR)] * 10 ** (c.get('g', 0) / 20), fi, fo), t0 + c['beat'] * ZB - bar0 * 4 * ZB - c.get('anchor', 0), 0, g)
TAM = [DR.load(f) for f in sorted(glob.glob(f'{V}/Percussion/Tamb1-Hit_v*_Sum.wav'))]; DR.PAN.update({'tam': .35})
KIT = DR.Line(TOTAL); CORPS = DR.Line(TOTAL); KIT.out = KIT.out.astype(np.float32); CORPS.out = CORPS.out.astype(np.float32); SEC = []; LOUD = []
def mark(n, t): SEC.append((round(t, 2), n))
# ================= the night =================
t = 1.0
mark('alone: the cello and the harp, the tune slow', t)
h2 = [c for c in HCH for _ in (0, 1)]; harp(h2, t, n=8, g=.9); tune('vcm', VC, HOOK, t, -24 + 12, .1, .62, stretch=2, legato=1.05, att=.1); t += 16 * BR
mark('the feast tunes up: lute and flute', t)
t += stem(0, 12, t, -19.5, fi=.5)
mark('the guests arrive: verse, violin', t); crash(t, .5)
stem(12, 8, t, -17); tune('vn', VN, VERSE, t, 0, -.1); t += 8 * BR
mark('the hook: violin and flute', t)
stem(20, 8, t, -15.5); tune('vn', VN, HOOK, t, 0, -.15); tune('fl', FL, HOOK, t, 12, .2, .7); t += 8 * BR
mark('verse: flute, the cello under', t)
stem(28, 8, t, -16.5); tune('fl', FL, VERSE, t, 12, .15); low(VCH, t, g=.8); t += 8 * BR
mark('the hook: heavy drums', t); crash(t, .8)
stem(36, 8, t, -14); tune('vn', VN, HOOK, t, 12, -.15, .9); tune('vcm', VC, HOOK, t, -12, .1, .8); t += 8 * BR
# the volta: the hook in three (each half bar, two beats become three eighths)
E8 = .215; B6 = 6 * E8
def tri(b): h, x = divmod(b, 2); return h * 3 + (x if x <= 1 else 1 + 2 * (x - 1))
VOL = [(m, tri(b), tri(b + d) - tri(b)) for m, b, d in HOOK]
mark('the volta: the hook as a leaping dance in three', t); crash(t, .4)
for rep in range(3):
    t0 = t + rep * 8 * B6
    if rep != 1: tune('fl', FL, VOL, t0, 12, .2, .95 if rep == 0 else .7, q=E8)
    if rep > 0: tune('vn', VN, VOL, t0, 0 if rep == 1 else 12, -.15, 1., q=E8)
    for b, c in enumerate(HCH):
        r, th = RT[c]; tb = t0 + b * B6
        for k, m in enumerate((r, r + 12 + th, r + 19, r + 7, r + 12 + th, r + 24)): place('hp', note(HP, m + 12, .5, rel=.35, att=.004, vel=1 if k in (0, 3) else .7), tb + k * E8, -.2, 1.1)
        place('vc', note(VC, r if r >= 43 else r + 12, .35, rel=.15, att=.02), tb, .2, .9); place('vc', note(VC, (r if r >= 43 else r + 12) + 7, .3, rel=.15, att=.02), tb + 3 * E8, .2, .7)
        KIT.hit(tb, DR.bass(.6 + .1 * rep), 'bd'); KIT.hit(tb + 3 * E8, DR.bass(.4 + .1 * rep), 'bd')
        for k in range(6): KIT.hit(tb + k * E8, DR.norm(TAM[rng.integers(len(TAM))]) * (.5 if k in (0, 3) else .28), 'tam')
        if rep: KIT.hit(tb + 2 * E8, DR.paris(.3 + .1 * rep), 'par'); KIT.hit(tb + 5 * E8, DR.paris(.4 + .1 * rep), 'par')
        if rep == 2 and b % 2: [KIT.hit(tb + (3 + k * .75) * E8, DR.tenor(k % 3, .6), 'ten') for k in range(4)]
t += 24 * B6
mark("the lovers meet: the play's love theme", t); crash(t, .25)
t += piece('/tmp/zi/src/score-lovers.mp3', 0, 30.5, t, -18, fi=.4, fo=1.5)
mark('palm to palm: violin and cello, the tune slow', t)
harp(h2, t, n=16, g=.8); low(h2, t, g=.6); tune('vn', VN, HOOK, t, 0, -.1, .62, stretch=2, legato=1.05, att=.08)
tune('vcm', VC, [(64, 4, 4), (62, 12, 4), (60, 20, 4), (59, 24, 2), (57, 28, 4)], t, -12, .15, .42, stretch=2, att=.15); t += 16 * BR
mark('Tybalt watching: the Prince of Cats guitar', t)
T0 = t; PB = '/tmp/zi/pc-band.mp3'; piece(PB, 4 * BAR, 8 * BAR, t, -17.5, fo=.3)
for b, c in enumerate(CH[4:12]):
    ns = MOT['tybalt'][c]; [place('vcm', note(VC, m - 24, d * B * .95, vel=1.), T0 + b * BAR + bt * B, .1, .42) for bt, m, d in ns[(b // 4 + b) % len(ns)]]
    for k in (0, 1.5, 2, 3.5): CORPS.hit(T0 + b * BAR + k * B, DR.tenor(2, .55 + .04 * b), 'ten')
place('thunder', clipaudio('fx-thunder-far'), T0 + 5 * BAR, 0, .8); CORPS.roll(T0 + 7 * BAR + 2 * B, 2 * B, 'cap', .2, .9); t += 8 * BAR
mark('the dance again: verse, violin and flute', t); crash(t, .8)
stem(52, 8, t, -14.5); tune('vn', VN, VERSE, t, 0, -.15); tune('fl', FL, VERSE, t, 12, .2, .6); t += 8 * BR
mark('the hook: the drum corps joins', t); crash(t, .9)
stem(60, 8, t, -13.5); tune('vn', VN, HOOK, t, 12, -.15, .9); tune('fl', FL, HOOK, t, 12, .2, .6); DR.cadence(CORPS, t, 120, 8, dyn=lambda b: .6 + .03 * b, roll_end=True); t += 8 * BR
mark('the corps alone: Capulet and Paris trading', t)
DR.trade(CORPS, t, 120, 8); t += 8 * BR
mark('under the stars: the 12-string', t)
zeno('s-12string', 2, t, 'solo', fo=.5); low(['Am', 'Dm', 'Am', 'E', 'Am', 'Dm', 'Am', 'E'], t, 4 * ZB, .6); t += 8 * 4 * ZB
mark('O lux beatissima: the Latin choir and the organ', t)
zeno('c-O1', 72, t, 'choir'); zeno('c-O2', 72, t, 'choir'); organ([c for c in ZS['chords'][72:79]], t, 4 * ZB, .6, ('bourdon16', 'principal8', 'octave4')); low(ZS['chords'][72:79], t, 4 * ZB, .9)
CORPS.roll(t + 5 * 4 * ZB, 8 * ZB, 'par', .05, .6); t += 7 * 4 * ZB
mark('the build', t)
t += stem(68, 4, t, -16, fo=.05)
mark('the blast-off', t); LOUD.append(t); crash(t, 1.)
stem(72, 8, t, -11); tune('vn', VN, LIFT, t, 12, -.15, .9); tune('vn', VN, LIFT, t + 4 * BR, 12, -.15, .9); tune('fl', FL, LIFT, t + 4 * BR, 12, .2, .6); DR.cadence(CORPS, t, 120, 8, dyn=lambda b: .8, roll_end=True); t += 8 * BR
mark('the guitar solo', t)
stem(80, 8, t, -11); t += 8 * BR
mark('the hall on fire: violin runs over the dance', t); crash(t, .9)
stem(44, 8, t, -12); runs(t, HCH, g=.85); tune('vcm', VC, HOOK, t, -12, .1, .9); DR.cadence(CORPS, t, 120, 8, dyn=lambda b: .7 + .03 * b, roll_end=True); t += 8 * BR
mark('the last hooks: everyone, and the organ', t)
for rep in range(2):
    crash(t, 1.); stem(60, 8, t, -11.5); organ(HCH, t, BR, .7 + .1 * rep, ('bourdon16', 'principal8', 'octave4', 'fifteenth2') + (('mixture',) if rep else ()))
    tune('vn', VN, HOOK, t, 12, -.15, 1.); tune('fl', FL, HOOK, t, 12, .2, .75); tune('vcm', VC, HOOK, t, -12, .1, .8); DR.cadence(CORPS, t, 120, 8, dyn=lambda b: .85 + .02 * b, roll_end=True); t += 8 * BR
LOUD.append(t); crash(t, 1.); place('org', np.zeros((10, 2)), t); ORG.append((t, 5., [57, 60, 64, 69], [33], .7, ['bourdon16', 'principal8', 'octave4']))
mark('the last guest gone: the guitar', t)
stem(88, 3, t + .5, -18, fo=.9); t += 6.3
mark('alone again: violin and harp', t)
harp(h2, t, n=8, g=.8); tune('vn', VN, HOOK, t, 0, -.05, .55, stretch=2.0, legato=1.05, att=.1); low(h2[8:], t + 8 * BR, g=.55); t += 16 * BR
mark('the bell', t)
for k, m in enumerate((45, 57, 64, 69, 72, 76, 81)): place('hp', note(HP, m, 5, rel=3, att=.005, vel=.7), t + .09 * k, -.2, .9)
place('bell', clipaudio('fx-bell-1'), t + 1.5, 0, 1.); place('bell', clipaudio('fx-bell-2'), t + 6.0, 0, .7)
T_END = t + 13
# ================= the mix =================
del VOX, ZV, SC, SRCA; mix['kit'] = KIT.out[:L]; mix['corps'] = CORPS.out[:L]; import gc; gc.collect()
o0 = min(e[0] for e in ORG) - .5                                        # the organ, built in its two stretches to save memory
for part in ([e for e in ORG if e[0] < 330], [e for e in ORG if e[0] >= 330]):
    if part: a_ = part[0][0]; y_ = organ_part([(e[0] - a_,) + tuple(e[1:]) for e in part], max(e[0] + e[1] for e in part) - a_ + 2).astype(np.float32); i_ = int(a_ * SR); y_ = y_[:L - i_]; y_[-int(SR):] *= np.linspace(1, 0, int(SR))[:, None].astype(np.float32); mix['org'][i_:i_ + len(y_)] += y_
lev = {'vn': -20.5, 'fl': -22.5, 'vcm': -20, 'vc': -24, 'hp': -23.5, 'org': -24, 'kit': -21, 'corps': -19.5, 'thunder': -26, 'bell': -26, 'choir': -18.5, 'solo': -18.5, 'crash': -24}
wet = {'band': .15, 'vn': .32, 'fl': .32, 'vcm': .32, 'vc': .35, 'hp': .35, 'org': .8, 'kit': .25, 'corps': .28, 'bell': .6, 'choir': .35, 'solo': .25, 'crash': .2, 'thunder': 0}
out = np.zeros((L + 8 * SR, 2), np.float32)
for k in list(mix):
    x = mix.pop(k)
    if not np.any(x): continue
    if k in lev: x = (x * 10 ** ((lev[k] - rmsdb(x)) / 20)).astype(np.float32)
    w = inside(x, wet=wet[k], dry=.85) if wet.get(k) else x; n_ = min(len(w), len(out)); out[:n_] += w[:n_]; del w, x; gc.collect()
out = out[:int(T_END * SR)]; fo = int(6 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out *= 10 ** (-16.5 / 20) / np.sqrt(np.mean(out ** 2))
OUT = sys.argv[1]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'aresample=176400,alimiter=limit=0.87:level=disabled,aresample=44100', '-ar', '44100',
                *(['-c:a', 'flac'] if OUT.endswith('.flac') else ['-c:a', 'libmp3lame', '-b:a', '192k']), OUT], input=out.astype(np.float32).tobytes(), check=True)
json.dump(SEC, open('/tmp/zi/scl-sections.json', 'w')); print('length', round(T_END, 1))
S_ = SEC + [(T_END, '')]; m_ = out.mean(1)
for (a, n), (b, _) in zip(S_, S_[1:]):
    d = lambda x: round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)), 1); print('%d:%04.1f %6.1f  join %s  %s' % (a // 60, a % 60, d(m_[int(a * SR):int(b * SR)]), [d(m_[int((a + q) * SR):int((a + q + .25) * SR)]) for q in (-.5, -.25, 0, .25) if a + q >= 0], n))
