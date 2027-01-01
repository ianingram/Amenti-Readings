# San Zeno score suite v4 (Ian, 1 Jan 2027: "this is an instrumental piece except for the choir so we can stretch it out…
# build it"). About 4 minutes, in the Basilica of San Zeno:
#   0:00 the drum corps cadence (sticks count in, the line builds, a roll and a cut)   0:26 the organ prelude
#   0:50 the Prologue chorus over the organ   1:14 the lovers' theme twice (the second time over an organ pedal)
#   2:14 the west doors open: Verona wakes outside   2:34 the chorus returns   2:56 the drum corps break (the snares trade)
#   3:20 the finale: full organ, the chorus's last lines, snare rolls into the D-major chord   3:44 the doors: the band at dawn
import sys; sys.path.insert(0, '.')
from suite_lib import *
import drums as DR
T = {}
# ---- the drums
BPM = 116; q = 60 / BPM
DL = DR.Line(260)
t = 0.6
for i in range(4): DL.hit(t + i * q, DR.norm(DR.CAP['click'][0]) * 0.8, 'cap')          # sticks count in
T['cadence_end'] = DR.cadence(DL, t + 4 * q, BPM, 10, dyn=lambda b: min(1, 0.45 + 0.08 * b))
BREAK_AT = 200.0 - 12 * 4 * q           # the break lands its last stroke on the finale chord
T['break_end'] = DR.trade(DL, BREAK_AT, BPM, 12)
# the finale: rolls swelling into the chord at 217
DL.roll(212.0, 5.0, 'cap', 0.15, 1.0); DL.roll(212.01, 5.0, 'par', 0.15, 1.0)
for w, f_ in (('cap', DR.capulet), ('par', DR.paris)): DL.hit(217.0, f_(1.0), w)
DL.hit(217.0, DR.bass(1.0), 'bd'); DL.hit(217.0, DR.tenor(2, 1.0), 'ten')
for k in range(3): DL.hit(219.0 + k * 1.6, DR.bass(0.55 - 0.12 * k), 'bd')          # the bass drum tolls the chord away
drums = DL.out
_i=int(BREAK_AT*SR)-SR; drums[:int(26*SR)] *= 0.78; drums[_i:int(201*SR)] *= 1.55   # level the cadence and the break
drums = drums / max(np.sqrt(np.mean(drums[drums.any(1)] ** 2)), 1e-9) * 10 ** (-20 / 20)
# ---- the organ
Dm = [62, 65, 69, 74]; Bb = [62, 65, 70, 74]; Gm = [62, 67, 70, 74]; A = [61, 64, 69, 73]; F = [60, 65, 69, 72]; C = [60, 64, 67, 72]; Dmaj = [62, 66, 69, 74]
soft = ['bourdon16', 'principal8']; mid = ['bourdon16', 'principal8', 'octave4']; full = ['bourdon16', 'principal8', 'octave4', 'fifteenth2', 'mixture']
EV = [
    # the prelude — the organ alone, far in the nave, rising (26–50)
    (26.0, 4.0, Dm, [38, 26], .40, soft), (30.0, 4.0, Bb, [34], .44, soft), (34.0, 4.0, F, [41], .48, mid), (38.0, 4.0, C, [36], .50, mid),
    (42.0, 4.0, Gm, [31], .54, mid), (46.0, 4.0, A, [33, 21], .58, mid),
    # under the chorus (50–74)
    (50.0, 6.0, Dm, [38], .30, soft), (56.0, 6.0, Gm, [31], .30, soft), (62.0, 6.0, A, [33], .30, soft), (68.0, 5.0, Dm, [38], .26, soft),
    # a pedal under the lovers' theme's second pass (106–136)
    (106.0, 30.0, [], [38, 26], .30, soft),
    # the finale (200–224)
    (200.0, 4.0, Dm, [38, 26], .55, mid), (204.0, 4.0, Bb, [34], .60, full), (208.0, 4.0, Gm, [31], .62, full),
    (212.0, 5.0, A, [33, 21], .66, full), (217.0, 6.5, Dmaj, [38, 26], .72, full),
]
organ = norm(organ_part(EV, 232), -19)
S = {'chorus': dec(f'{D}/prologue-chorus-v2.mp3'), 'lovers': dec(f'{D}/score-lovers.mp3'),
     'morning': dec(f'{D}/s1.mp3', 64.3, 34), 'band': dec(f'{D}/s7.mp3', 918, 28)}
S = {k: norm(v) for k, v in S.items()}
door = norm(dec(f'{D}/door0539.mp3'), -26)
def outside(x):
    y = lp(hp(x, 180), 2600) * 0.7
    return inside(y, wet=0.25, dry=0.9)
L = int(262 * SR); out = np.zeros((L, 2))
def put(x, at, g=0.0, fi=1.5, fo=2.0):
    x = x.copy(); fi, fo = int(fi * SR), int(fo * SR)
    if fi: x[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi))[:, None]
    if fo: x[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None]
    i = int(at * SR); j = min(L, i + len(x)); out[i:j] += x[:j - i] * 10 ** (g / 20)
cut = lambda k, a, b: S[k][int(a * SR):int(b * SR)]
put(inside(drums, wet=0.42, dry=0.85), 0, 0, 0, 0)                       # the drum corps, on its riser in the nave
put(inside(organ, wet=1.0, dry=0.3), 0, -2, 0, 4)                         # the organ, deep in the nave
put(inside(cut('chorus', 0, 24.5), .55, .6), 50, 0)                       # the Prologue chorus
lov = np.concatenate([S['lovers'], S['lovers']])                           # the loop twice, seamless
put(inside(lov, .5, .6), 74, 0, 2, 3)                                    # the lovers' theme, from the choir loft
put(door[:int(6 * SR)], 132.5, -4, .2, 1.5)                               # the west doors creak open
put(outside(cut('morning', 12.0, 34)), 134, -3, 3, 3)                     # Verona wakes outside
put(door[int(14 * SR):int(20 * SR)], 153.5, -6, .2, 2)                    # the doors close
put(inside(cut('chorus', 24.5, 46.0), .55, .6), 154, 0)                   # the chorus returns
put(inside(cut('chorus', 46.0, 60.8), .55, .6), 203, 0, 2, 2.5)           # the finale's closing lines
put(door[:int(6 * SR)], 222.5, -6, .2, 1.5)                               # the doors once more, at dawn
put(outside(cut('band', 0, 28)), 224, -1, 3, 6)                           # the band practising outside at dawn
from scipy.ndimage import minimum_filter1d, uniform_filter1d
pk = np.abs(out).max(1); g = uniform_filter1d(minimum_filter1d(np.minimum(1, 0.92 / np.maximum(pk, 1e-9)), int(.01 * SR)), int(.01 * SR)); out *= g[:, None]
end = int(254 * SR); out = out[:end]; fo = int(6 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/rj-score-suite-v4.mp3'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-17:TP=-1.5:LRA=14,alimiter=limit=0.86:attack=2:release=60:level=disabled',
                '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '192k', OUT], input=out.astype(np.float32).tobytes(), check=True)
print({k: round(v, 1) for k, v in T.items()}, 'length', round(len(out) / SR, 1))
