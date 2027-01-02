# I Dreamt a Dream — instrumental, 8:00 (Ian, 1 Jan 2027: "i dreamt a dream … no need for any new images. 8 min for this
# one"). G major, 108: the bright one. Queen Mab's night, in the order Mercutio tells it: falling asleep, the feast band,
# her hazelnut coach (glockenspiel, pizzicato, bassoon), the gallop through the lovers' heads (the tune as a jig), the
# soldier and the drums near his ear (the corps, trumpets, Spanish guitar), he wakes, swears a prayer (organ and horn),
# sails off to sleep again, the band once more, everyone, and gone as fast as summer rain.
# The tune is our own (romeo-and-juliet/sound/dream.py R_MEL, V_MEL). As recorded: the feast band, the Spanish guitar solo
# from I.4, Treasure Island's voyage theme (G), the Prince of Cats guitar break, the song sounds' rain and thunder.
# New parts: VSCO 2 CE (CC0). Nothing re-pitched. usage: build.py out.mp3|out.flac
import sys
_s = open('/home/claude/Amenti-Readings/rhyme-studio/instrumentals/star-crossed-lover/build.py').read()
_s = _s.split('# ================= the night')[0].replace('Q = 0.5; BR = 2.0', 'Q = 60 / 108; BR = 4 * Q').replace("'TOTAL = 490'", "'TOTAL = 500'")
exec(_s)
for k in ('gl', 'pz', 'bn', 'hn', 'tp', 'gtr', 'sea'): mix[k] = np.zeros((L, 2), np.float32)
GL = bank(f'{V}/Percussion/Glock/*.wav'); PZ = bank(f'{V}/Strings/Cello Section/pizzT/*.wav'); HN = bank(f'{V}/Brass/F Horn/sus/*.wav'); TP = bank(f'{V}/Brass/Trumpet/sus/*.wav')
BN = bank(f'{V}/Woodwinds/Bassoon/sus/*.wav') or bank(f'{V}/Woodwinds/Bassoon/*/*.wav')
RT.update({'Em': (40, 3), 'D': (38, 4), 'G': (43, 4), 'Am': (45, 3), 'C': (48, 4)})
_d = open('/home/claude/Amenti-Readings/romeo-and-juliet/sound/dream.py').read(); exec(_d[_d.index('R_MEL = ['):_d.index('def pc_to')])
RC = ['G', 'Em', 'C', 'D', 'G', 'Em', 'Am', 'G']; VC_ = ['Em', 'C', 'G', 'D', 'Em', 'C', 'Am', 'D']
SL = '/tmp/zi/src/i-dreamt-a-dream-band-m1.mp3'
def cut(mel, a, n): return [(m, b - 4 * a, d) for m, b, d in mel if 4 * a <= b < 4 * (a + n)]
def rain(t0, d, db, fi, fo):
    r = ZV[int(ZC['s-rain']['at'] * SR): int((ZC['s-rain']['at'] + ZC['s-rain']['len']) * SR)]; r = np.concatenate([r, r[SR:], r[SR:]])[:int(d * SR)]; r = r * 10 ** ((db - rmsdb(r)) / 20); place('rain', fade(r, fi, fo), t0)
def pizz(chs, t0, bar=BR, g=1.):
    for b, c in enumerate(chs):
        r, th = RT[c]
        for k, m in enumerate((r, r + 7, r + 12, r + 7)): place('pz', note(PZ, m if m >= 38 else m + 12, .5, rel=.3, att=.003, vel=1 if k == 0 else .7), t0 + b * bar + k * bar / 4, .15, g)
def tabor(n, t0, g=1., full=True):
    for b in range(n):
        tb = t0 + b * BR; KIT.hit(tb, DR.bass(.5 * g), 'bd'); KIT.hit(tb + 2 * Q, DR.bass(.38 * g), 'bd')
        for q in (1, 3): KIT.hit(tb + q * Q, DR.norm(TAM[rng.integers(len(TAM))]) * .45 * g, 'tam')
        if full: [KIT.hit(tb + k * Q / 2, DR.paris((.35 if k in (2, 6) else .12) * g), 'par') for k in range(8)]
t = .6
mark('falling asleep: harp and flute, the tune slow', t)
h2 = [c for c in RC for _ in (0, 1)]; harp(h2, t, g=.8); low(h2[8:], t + 8 * BR, g=.5); tune('fl', FL, R_MEL, t, 0, .1, .55, stretch=2, legato=1.04, att=.08); t += 16 * BR
mark('the feast band: the refrain, violin', t)
stem(3, 12, t, -16.5); tune('vn', VN, R_MEL, t + 2 * BR, 0, -.1, .9); tune('vn', VN, cut(R_MEL, 0, 2), t + 10 * BR, 0, -.1, .8); t += 12 * BR
mark('the verse: flute', t); crash(t, .3)
stem(15, 12, t, -16); tune('fl', FL, V_MEL, t + BR, 0, .15, .95); tune('vn', VN, cut(R_MEL, 0, 3), t + 9 * BR, 0, -.1, .8); t += 12 * BR
mark("Mab's chariot, an empty hazelnut: glockenspiel, pizzicato, bassoon", t)
for rep, (mel, chs) in enumerate(((R_MEL, RC), (V_MEL, VC_), (R_MEL, RC))):
    t0 = t + rep * 8 * BR; tune('gl', GL, mel, t0, 12, .2, .9, att=.002); pizz(chs, t0)
    for b, c in enumerate(chs):                                         # her wagoner, a small grey-coated gnat
        r, th = RT[c]; r += 12 if r < 43 else 0
        for k, (m, d) in enumerate(((r, .5), (r + 7, .5), (r + 12, 1), (r + 7, .5), (r + th, .5))): place('bn', note(BN, m, d * Q * .7, rel=.08, att=.015, vel=.9), t0 + b * BR + (0, .5, 1, 2, 2.5)[k] * Q, -.25, 1.)
    if rep: [place('fl', note(FL, m + 12, .1, rel=.07, att=.01, vel=.55), t0 + b * BR + (3 + k / 4) * Q, .3, .8) for b in range(8) for k, m in enumerate((RT[chs[b]][0] % 12 + 72, RT[chs[b]][0] % 12 + 74, RT[chs[b]][0] % 12 + 76, RT[chs[b]][0] % 12 + 79))]
    if rep == 2: tune('vn', VN, mel, t0, 12, -.2, .45); tabor(8, t0, .7, False)
t += 24 * BR
E8 = .19; B6 = 6 * E8
def tri(b): h, x = divmod(b, 2); return h * 3 + (x if x <= 1 else 1 + 2 * (x - 1))
J = lambda mel: [(m, tri(b), tri(b + d) - tri(b)) for m, b, d in mel]
mark("she gallops through the lovers' heads: the tune as a jig", t); crash(t, .6)
for rep, (mel, chs) in enumerate(((R_MEL, RC), (V_MEL, VC_), (R_MEL, RC), (V_MEL, VC_), (R_MEL, RC))):
    t0 = t + rep * 8 * B6; g = .8 + .07 * rep
    if rep in (0, 2, 4): tune('vn', VN, J(mel), t0, 0 if rep < 4 else 12, -.15, 1., q=E8)
    if rep in (1, 3, 4): tune('fl', FL, J(mel), t0, 12 if rep == 4 else 0, .2, .9, q=E8)
    if rep in (3,): tune('vcm', VC, J(mel), t0, -24, .1, .8, q=E8)
    for b, c in enumerate(chs):
        r, th = RT[c]; r += 12 if r < 43 else 0; tb = t0 + b * B6
        for k, m in enumerate((r, r + 12 + th, r + 19, r + 7, r + 12 + th, r + 24)): place('hp', note(HP, m + 0, .4, rel=.3, att=.004, vel=1 if k in (0, 3) else .7), tb + k * E8, -.2, 1.)
        for k in (0, 3): place('pz', note(PZ, r + (7 if k else 0), .35, rel=.2, att=.003), tb + k * E8, .15, .9)
        KIT.hit(tb, DR.bass(.6 * g), 'bd'); KIT.hit(tb + 3 * E8, DR.bass(.42 * g), 'bd')
        for k in range(6): KIT.hit(tb + k * E8, DR.norm(TAM[rng.integers(len(TAM))]) * (.5 if k in (0, 3) else .28) * g, 'tam')
        if rep > 1: KIT.hit(tb + 2 * E8, DR.paris(.35 * g), 'par'); KIT.hit(tb + 5 * E8, DR.paris(.45 * g), 'par')
        if rep > 2 and b % 2: [KIT.hit(tb + (3 + k * .75) * E8, DR.tenor(k % 3, .6), 'ten') for k in range(4)]
t += 40 * B6
mark("across the soldier's neck: drums near his ear", t); LOUD.append(t); crash(t, .8)
DR.trade(CORPS, t, 108, 8)
for k, b in enumerate((1, 3, 5, 7)): place('blade', clipaudio(['fx-blade-1', 'fx-blade-5', 'fx-blade-3', 'fx-blade-7'][k]), t + b * BR, .3 * (-1) ** k, .7)
t += 8 * BR
mark('the march: trumpets and the corps', t); crash(t, 1.)
DR.cadence(CORPS, t, 108, 8, dyn=lambda b: .75 + .02 * b, roll_end=True); tune('tp', TP, V_MEL, t, -12, .15, 1., legato=.92); tune('hn', HN, [(RT[c][0] + 12 + k_, 4 * b, 3.9) for b, c in enumerate(VC_) for k_ in (0, 7)], t, 0, -.25, .6); low(VC_, t, g=.9); tune('vn', VN, V_MEL, t, 0, -.15, .7); t += 8 * BR
mark('Spanish ladies next: the guitars', t)
piece('/tmp/zi/src/dream-play.flac', 32 * BR, 4 * BR, t, -14, fi=.12, fo=.3, track='gtr'); t += 4 * BR
piece('/tmp/zi/pc-band.mp3', 36 * BAR, 4 * BAR, t, -14, fi=.02, fo=.9, track='gtr'); t += 4 * BAR
mark('he wakes in fright', t)
place('thunder', clipaudio('fx-thunder-1'), t, 0, 1.); CORPS.roll(t + 1.2, 1.6, 'cap', .1, .7); t += 4.0
mark('he swears a prayer or two, and sleeps: organ, horn, cello', t)
organ(h2, t, BR, .3, ('bourdon16', 'principal8')); tune('hn', HN, R_MEL, t, -12, -.1, .36, stretch=2, legato=1., att=.1); tune('vcm', VC, [(m, b, d) for m, b, d in R_MEL if b >= 16], t, -24, .15, .26, stretch=2, att=.15); rain(t + 2, 30, -34, 6, 8); t += 16 * BR
mark('sailing off: the voyage theme', t)
SEA = 42.0; piece('/tmp/zi/src/treasure-island_site_sound_score-mood-voyage.mp3', .3, SEA, t, -14.5, fi=2.5, fo=3, track='sea'); tune('gl', GL, cut(R_MEL, 0, 4), t + SEA - 9.5, 12, .2, .35, stretch=1., att=.002); t += SEA
mark('the band again: the verse, and the drummer', t); crash(t, .4)
stem(27, 8, t, -14.5); tune('fl', FL, cut(V_MEL, 0, 6), t + BR, 0, .15, .9); tune('vn', VN, cut(V_MEL, 0, 6), t + BR, 12, -.15, .5); t += 8 * BR
stem(35, 14, t, -14); tune('vn', VN, cut(V_MEL, 2, 6), t, 0, -.15, .9); tune('fl', FL, cut(R_MEL, 1, 7), t + 6 * BR, 12, .2, .6); tune('vn', VN, cut(R_MEL, 1, 7), t + 6 * BR, 0, -.15, .9); t += 14 * BR
mark('the children of an idle brain: everyone', t); LOUD.append(t)
for rep, (mel, chs, sb) in enumerate(((R_MEL, RC, 5), (V_MEL, VC_, 16), (R_MEL, RC, 5), (R_MEL, RC, 41))):
    crash(t, .9); stem(5 if sb == 41 else sb, 8, t, -12.5); g = .85 + .06 * rep
    tune('vn', VN, mel, t, 12 if rep != 1 else 0, -.15, 1.); tune('fl', FL, mel, t, 12 if rep != 1 else 0, .2, .7); tune('gl', GL, mel, t, 12, .3, .5, att=.002); tune('tp', TP, mel, t, -12, .1, .55 + .1 * rep, legato=.94)
    tune('hn', HN, [(RT[c][0] + 12 + k_, 4 * b, 3.9) for b, c in enumerate(chs) for k_ in (0, 7)], t, 0, -.25, .6); low(chs, t, g=.9)
    if rep > 1: organ(chs, t, BR, .6 + .1 * (rep - 2), ('bourdon16', 'principal8', 'octave4') + (('fifteenth2',) if rep == 3 else ()))
    DR.cadence(CORPS, t, 108, 8, dyn=lambda b, g=g: g, roll_end=True); t += 8 * BR
LOUD.append(t); crash(t, 1.); ORG.append((t, 3.5, [55, 59, 62, 67], [31], .6, ['bourdon16', 'principal8']))
t += 4.2
mark('as thin as air: glockenspiel and harp, the summer rain', t)
rem = 480 - t - 9; st_ = rem / (32 * Q); hb = rem / 16
harp(h2, t, bar=hb, g=.7); tune('gl', GL, R_MEL, t, 12, .15, .5, stretch=st_, att=.002); tune('fl', FL, [(m, b, d) for m, b, d in R_MEL if b >= 16], t, 0, .1, .35, stretch=st_, att=.1); rain(t - 2, 480 - t, -29, 7, 9)
t += rem
mark('gone', t)
for k, m in enumerate((43, 55, 62, 67, 71, 74, 79)): place('hp', note(HP, m, 5, rel=3, att=.005, vel=.65), t + .1 * k, -.2, .8)
place('gl', note(GL, 91, 3, rel=2, att=.002, vel=.5), t + 1.2, .2, .5)
T_END = 480.0
# ================= the mix =================
_m = open('/home/claude/Amenti-Readings/rhyme-studio/instrumentals/star-crossed-lover/build.py').read(); _m = _m[_m.index('# ================= the mix'):]
_m = _m.replace("lev = {'vn': -20.5,", "lev = {'gl': -24, 'pz': -23, 'bn': -24.5, 'hn': -23.5, 'tp': -21.5, 'vn': -20.5,").replace("wet = {'band': .15,", "wet = {'gl': .4, 'pz': .3, 'bn': .3, 'hn': .45, 'tp': .35, 'gtr': .15, 'sea': .1, 'rain': 0, 'blade': .25, 'band': .15,").replace("'thunder': -26", "'thunder': -24, 'blade': -25").replace('330', '400').replace('scl-sections', 'dream-sections')
exec(_m)
