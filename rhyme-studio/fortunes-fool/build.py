# "Fortune's Fool" — a new song for the fake book from the two III.1 duel strings (Ian, 29 Dec: "take both, make a mix out
#   of them, surprise me"): the second duel's strings ('terror', C minor, slowed to the first duel's pulse, pitch kept),
#   a thunderclap and a timpani roll into the first duel's galloping strings ('pursuit', D minor — the song lifts a whole
#   step), and back to the dark strings to end. A low drum pulse ties it together. 132 bpm, 4/4, a bar = 1.817 s.
import sys, numpy as np, soundfile as sf, subprocess
sys.path.insert(0, '/tmp/band'); import band as B
SR = 44100; BEAT = 0.4543; BAR = 4 * BEAT; S = lambda t: int(round(t * SR))
def rd(f):
    x, sr = sf.read(f, dtype='float32'); x = x if x.ndim == 2 else np.stack([x, x], 1); return x
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
T = rd('/tmp/a20/terror_s.wav'); P = rd('/tmp/a20/pursuit.wav')
T *= 10 ** ((-24 - db(T)) / 20); P *= 10 ** ((-23 - db(P[:S(40)])) / 20)
NB = 58; out = np.zeros((S(NB * BAR + 6), 2), np.float32)
def seg(src, a, nbars, at_bar, fi=.8, fo=.8):
    y = src[S(a):S(a + nbars * BAR + fo)].copy(); n = len(y)
    if fi: y[:S(fi)] *= np.linspace(0, 1, S(fi))[:, None]
    if fo: y[-S(fo):] *= np.linspace(1, 0, S(fo))[:, None]
    i = S(at_bar * BAR); out[i:i + n] += y[:len(out) - i]
P0 = 0.975                                            # the gallop's first downbeat
seg(T, 0.0, 20, 0, fi=3.0)                            # intro + part A: the dark strings
seg(P, P0, 16, 21, fi=.05)                            # part B: the gallop, a whole step up
seg(P, P0 + 16 * BAR, 15, 37, fi=.4)                  # part B2: the gallop's crescendo
seg(T, 20 * BAR, 6, 52, fi=1.0, fo=4.0)               # the dark strings again, to the end
# the break (bar 20): a thunderclap and a timpani roll up into the key change
cr = rd('/tmp/e12src/crack.mp3')[S(.45):S(5.5)]; cr *= 10 ** ((-14 - db(cr[:S(1.5)])) / 20); i = S(20 * BAR - .05); out[i:i + len(cr)] += cr
roll = np.zeros(S(BAR + 1), np.float32)
for k in range(16): B.put(roll, B.perc('Timpani/Timpani1_Hit_v3_rr%d_Sum.wav' % (1 + k % 2), 2, 1.0), (k / 16) * BAR * .95, .15 + .5 * k / 16)
i = S(20 * BAR); out[i:i + len(roll)] += np.stack([roll, roll], 1)[:len(out) - i] * .5
# the pulse: a low drum on 1 and 3 through the dark strings, on every beat (and a shake) under the gallop
pulse = np.zeros(len(out), np.float32)
for bar in range(4, NB):
    if 20 <= bar < 21: continue
    for bt in range(4):
        t = bar * BAR + bt * BEAT
        if bar < 21 or bar >= 52:
            if bt in (0, 2): B.put(pulse, B.perc('Tumba-HitN_v3_rr%d_Sum.wav' % (1 + bt // 2), -4, .6), t, .5 if bar < 52 else .5 * max(0, 1 - (bar - 52) / 6))
        else:
            B.put(pulse, B.perc('BDrumNewhit_v3_rr%d_Sum.wav' % (1 + bt % 2), 0, .7), t, .55 if bt in (0, 2) else .35)
            for h in range(2): B.put(pulse, B.perc('Tamb1-Shake_v1_rr%d_Sum.wav' % (1 + h), 0, .3), t + h * BEAT / 2, .05)
pulse = B.place(pulse, seed=12)[:len(out)] if hasattr(B, 'place') else np.stack([pulse, pulse], 1)
pulse *= 10 ** ((-27 - db(pulse[S(5 * BAR):S(19 * BAR)])) / 20)
out += pulse[:len(out)]
out *= .85 / np.abs(out).max()
sf.write('/home/claude/fb/fool/band.wav', out, SR); sf.write('/home/claude/fb/fool/voices.wav', np.zeros((SR, 2), np.float32), SR)
print('length', round(len(out) / SR, 1))
