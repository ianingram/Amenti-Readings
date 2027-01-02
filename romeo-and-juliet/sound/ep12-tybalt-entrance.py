# R&J III.1 · 2 Jan 2027 · v14 over v13 — Tybalt's entrance (Ian: "while Tybalt is roving in his coach we should hear the
#   music start to build before his entrance. 'Here comes the Capulets': introduce some snare drums. He should enter the
#   scene with snare drums and a guitar flourish.")
#   · Heartless Hinds / Prince of Cats from the carriage (v11's layer) no longer stops as "Enter Tybalt" is read (137.4 s):
#     the same band track, placed the same way, is laid in phase over v11's layer from ~112 s so it swells nearer (+9 dB by
#     137.4 s), then carries on past the stage direction and Benvolio, still rising.
#   · On "here comes the Capulets" (143.6 s) the Capulet snares come in, Capulet and Paris: a press roll, then a cadence on
#     the band's beat (104 bpm), approaching from down the street (low-passed far off, opening up), under the two men's words.
#   · Tybalt's entrance: a picked run down A-G-F-E on the nylon guitar (FreePats, as the I.1/III.1 flamenco), then a
#     rasgueado on A minor with a flam accent from both snares and the bass drum on the beat (148.0 s), in the gap after
#     "By my heel, I care not." The band and drums then fall away quickly, so "Follow me close" (149.4 s) is heard clear.
#   · Ducking follows the words (their times from a transcription of v13); nothing outside 110–152 s changes.
#   usage: ep12-tybalt-entrance.py v13.mp3 band-f87ed076.mp3 freepats_samples_dir words.json out.wav   (CORPS=/tmp/dr)
import sys, os, json, subprocess, importlib.util, numpy as np, scipy.signal as sg
V, BAND, FPG, WORDS, OUT = sys.argv[1:6]; SR = 44100; S = lambda t: int(round(t * SR))
HERE = os.path.dirname(os.path.abspath(__file__))
def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
fl = mod('flamenco', os.path.join(HERE, 'ep12-flamenco.py')); fl.load(FPG)
dr = mod('drums', os.path.join(HERE, '../../rhyme-studio/san-zeno-suite/drums.py'))
def dec(p, ch=2):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()
def lp(x, f): return sg.sosfilt(sg.butter(2, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f): return sg.sosfilt(sg.butter(2, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def street(x, wet=.4, seed=9):                                                   # exactly v11's street
    n = S(.8); rng = np.random.default_rng(seed)
    ir = (rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
    y = x * (1 - wet) * .7
    for d, a in ((.021, .3), (.047, .22), (.083, .16), (.131, .1)): k = S(d); y[k:] += x[:-k] * a
    return (y + sg.oaconvolve(x, ir)[:len(x)] * wet).astype(np.float32)
x = dec(V); T0 = 24.5; A, B = 110.0, 152.5; L = S(B - A); tt = np.arange(L) / SR + A
# the band placed as v11 placed it (path and pan continue past 137.4 as the carriage stays near)
PATH = [(24.5, 1.0), (43, .85), (57, .55), (66, .12), (80, .15), (90, .6), (98, .65), (104, .25), (118, .1), (137.4, .05), (152.5, .02)]
dist = np.interp(tt, *zip(*PATH)).astype(np.float32)
lvl = (10 ** (-10 * dist ** 1.3 / 20)).astype(np.float32)
pan = np.interp(tt, [24.5, 60, 72, 84, 96, 137.4, 152.5], [-.5, -.45, 0, .55, .3, .1, .05]).astype(np.float32)
band_full = dec(BAND).mean(1); band_full = band_full / float(np.sqrt(np.mean(band_full[S(10):] ** 2)))
seg = band_full[S(A - T0):S(A - T0) + L]; seg = np.pad(seg, (0, L - len(seg)))
m = hp(seg, 120); a_, b_ = street(lp(m, 900)), street(lp(m, 3400)); y = (a_ * dist + b_ * (1 - dist)) * lvl
placed = np.stack([y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)], 1) * 1.41
# words: duck everything added under them
W = json.load(open(WORDS)); talk = np.zeros(L, np.float32)
for s0, s1 in W:
    i0, i1 = S(max(A, s0 - .08) - A), S(min(B, s1 + .12) - A); talk[max(0, i0):max(0, i1)] = 1
k = S(.12); talk = np.convolve(talk, np.ones(k) / k, 'same').astype(np.float32)
# how loud v11's layer sits (least squares over 126–136.5 s, where the band is near and unchanged)
ref = placed[S(126 - A):S(136.5 - A)]; tgt = x[S(126):S(136.5)]
g_old = float((ref * tgt).sum() / (ref * ref).sum()); print('v11 layer gain %.4f' % g_old)
vref = float(np.sqrt(np.mean(x[S(38):S(125)] ** 2)))
# 1 · the band: swell in phase over the old layer, carry on past 137.4, fall away after the entrance
TE, TF = 137.4, 148.012                                                          # "Enter Tybalt" read; the flourish's accent
db = np.interp(tt, [110, 112, 137.4, 143.6, TF, TF + .25, TF + 1.3], [0, 0, 9, 10, 12, 12, -60])
tot = 10 ** (db / 20)
old = np.where(tt < TE - .6, 1.0, np.clip((TE - tt) / .6, 0, 1)) * (tt >= 24.5 + 3)  # v11's own envelope here
extra = (tot - old) * (1 - .45 * talk)                                           # ~5 dB under the words, as v11
extra[tt < 112] = 0
band = placed * (g_old * extra)[:, None]
# 2 · the Capulet snares: roll in on "here comes the Capulets", a cadence on the band's beat, a fill into the accent
q = 0.57678; beat0 = 124.941                                                     # the band's beat (librosa) on the scene clock
ln = dr.Line(B - A + 1)
t_in = 143.62; k0 = int(np.ceil((t_in - beat0) / q)); tb = beat0 + k0 * q        # first beat after "here" (~143.98 s)
ln.roll(t_in - A, tb - t_in, 'cap', .12, .45); ln.roll(t_in - A + .01, tb - t_in, 'par', .1, .4)
s16 = q / 4; PAT = '3.1.2.1d2.1.2.1.3.1.2d1d2.1.2d2d'                            # two beats of sixteenths, looped
nb = int(round((TF - q - tb) / q))                                               # beats of cadence before the fill
for j in range(nb * 4):
    t = tb + j * s16; c = PAT[j % len(PAT)]; f = j / max(1, nb * 4 - 1); d = .45 + .4 * f
    if c == '.': continue
    v = {'1': .5, '2': .8, '3': .92, 'd': .48}[c] * d
    if c == 'd':
        for dt in (0, s16 / 2): ln.hit(t + dt - A, dr.capulet(v), 'cap'); ln.hit(t + dt + .004 - A, dr.paris(v * .95), 'par')
        continue
    if c == '3': ln.hit(t - .018 - A, dr.capulet(v * .4), 'cap')
    ln.hit(t - A, dr.capulet(v), 'cap'); ln.hit(t + .003 - A, dr.paris(v * .95), 'par')
    if j % 4 == 0: ln.hit(t - A, dr.bass(.45 * d), 'bd')
tfill = TF - q                                                                   # the last beat: both snares roll up
ln.roll(tfill - A, q - .03, 'cap', .4, .95); ln.roll(tfill - A + .008, q - .03, 'par', .35, .95)
ln.hit(TF - .018 - A, dr.capulet(.4), 'cap'); ln.hit(TF - .016 - A, dr.paris(.4), 'par')   # flam
ln.hit(TF - A, dr.capulet(1.0), 'cap'); ln.hit(TF + .004 - A, dr.paris(1.0), 'par')
ln.hit(TF - A, dr.bass(1.0), 'bd'); ln.hit(TF + .01 - A, dr.tenor(2, .9), 'ten')
sn = ln.out[:L].astype(np.float32)
near = np.interp(tt, [143.6, 146.5, TF], [0, .6, 1.0]).astype(np.float32)          # approaching down the street
st2 = lambda z, w: np.stack([street(z[:, c].copy(), w, 21 + c) for c in (0, 1)], 1)
sn = (st2(lp(sn, 2600), .3) * (1 - near)[:, None] + st2(lp(sn, 9000), .18) * near[:, None])
sn_rms = float(np.sqrt(np.mean(sn[S(145 - A):S(147.3 - A)] ** 2))) + 1e-9
sn *= (vref * 10 ** (-5 / 20) / sn_rms) * np.interp(tt, [143.6, 146.5, 147.6, TF + .6], [.55, .8, 1, 1])[:, None]
sn *= (1 - .5 * talk)[:, None]
# 3 · the guitar: a run down A-G-F-E in sixteenths across the last beat, a rasgueado on A minor on the accent
gb = np.zeros(L, np.float32)
for i, mi in enumerate((69, 67, 65, 64)): fl.pick(gb, tfill + i * s16 - A, mi, .85, dur=s16 * 1.6)
fl.rasg(gb, TF - .13 - A, 'Am', 1.0); fl.strum(gb, TF + q - A, 'E', False, .55, dur=.7)
gb = fl.room(gb, .22, 1.6)
gr = float(np.sqrt(np.mean(gb[S(TF - A):S(TF + .6 - A)] ** 2))) + 1e-9
gb *= vref * 10 ** (-1 / 20) / gr
gb *= np.interp(tt, [TF + q, TF + 1.35, TF + 2.2], [1, .35, .12]).astype(np.float32)   # rings under "Follow me close", quietly
gtr = np.stack([gb * np.sqrt(.5 * (1 + .25)), gb * np.sqrt(.5 * (1 - .25))], 1)
snf = sn * np.interp(tt, [TF + .3, TF + 1.4], [1, 0]).astype(np.float32)[:, None]
add = band + snf + gtr
out = x.copy(); win = out[S(A):S(A) + L]; win += add
pk = np.abs(win).max()
if pk > .985:
    over = np.abs(win) > .985; win[over] = np.sign(win[over]) * (.985 + (np.abs(win[over]) - .985) * .2)
for t0_, t1_ in ((126, 136), (140, 142.6), (145.1, 145.7), (TF, TF + .5), (149.4, 151.8)):
    r = float(np.sqrt(np.mean(win[S(t0_ - A):S(t1_ - A)] ** 2))); print('%.1f-%.1f s  %.1f dB vs speech ref' % (t0_, t1_, 20 * np.log10(r / vref)))
print('peak', round(float(pk), 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_f32le', OUT],
               input=out.astype(np.float32).tobytes(), check=True)
