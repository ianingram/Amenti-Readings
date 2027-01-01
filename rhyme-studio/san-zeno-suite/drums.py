# The R&J drum corps (Ian, 1 Jan 2027: "the drum corps marching band sound… two snappy snare drums as Capulet and Paris";
# Tybalt on tenor drums, Lady Montague on the bass drum). Real recorded drums only:
#   Capulet (lead snare, left): VSCO 1 marching snare, our rj-corps-march-* hits (ppp–f, CC0)
#   Paris (second snare, right): VSCO 2 CE Snare2 hits with snares on, rolls and taps (CC0)
#   Tybalt (tenors, centre-left): VSCO 2 CE timpani 3–5, struck and damped short so they speak like tenor toms
#   Lady Montague (bass drum, centre): VSCO 2 CE BDrumNewhit v1–v7 (CC0)
# A 16th-note grid; flams (grace 18 ms before), diddles, accents, fills; a little human timing, never the same twice.
import numpy as np, soundfile as sf, subprocess, glob, os
SR = 44100
rng = np.random.default_rng(11)
V2 = '/home/claude/sgossner/vsco-2-ce/Percussion'
def load(f):
    if f.endswith('.mp3'):
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    else:
        x, sr = sf.read(f, dtype='float32', always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)
    x = x.astype(float); i = np.argmax(np.abs(x).max(1) > 0.02 * np.abs(x).max())
    return x[max(0, i - 40):]
def norm(x): return x / (np.abs(x).max() + 1e-9)
CAP = {}   # Capulet: level -> [samples]
CORPS = os.environ.get('CORPS', '/tmp/dr')
for lv in ('ppp', 'pp', 'p', 'mp', 'f'):
    CAP[lv] = [load(f) for f in sorted(glob.glob(f'{CORPS}/rj-corps-march-{lv}-*.mp3'))]
CAP['click'] = [load(f) for f in sorted(glob.glob(f'{CORPS}/rj-corps-march-click-*.mp3'))]
PAR = {v: [load(f) for f in sorted(glob.glob(f'{V2}/Snare2-HitSN_v{v}_rr*_Sum.wav'))] for v in (1, 3, 5, 7, 9)}
PROLL = {v: load(f'{V2}/Snare2-rollSN_v{v}_rr1_Sum.wav') for v in (1, 3, 5)}
BD = {v: [load(f) for f in sorted(glob.glob(f'{V2}/BDrumNewhit_v{v}_rr*_Sum.wav'))] for v in range(1, 8)}
TEN = {k: [load(f) for f in sorted(glob.glob(f'{V2}/Timpani/Timpani{k}_Hit_v*_Sum.wav'))] for k in (3, 4, 5)}
def damp(x, sec=0.28):
    n = min(len(x), int(sec * SR * 2)); y = x[:n].copy(); env = np.exp(-np.arange(n) / (sec * SR / 3)); return y * env[:, None]
CAPLV = ['ppp', 'pp', 'p', 'mp', 'f']
def capulet(vel):  # vel 0..1
    lv = CAPLV[min(4, int(vel * 5))]; s = CAP[lv][rng.integers(len(CAP[lv]))]; return norm(s) * (0.35 + 0.65 * vel)
def paris(vel):
    v = [1, 3, 5, 7, 9][min(4, int(vel * 5))]; s = PAR[v][rng.integers(len(PAR[v]))]; return norm(s) * (0.35 + 0.65 * vel)
def bass(vel):
    v = 1 + min(6, int(vel * 7)); s = BD[v][rng.integers(len(BD[v]))]; return norm(s) * (0.4 + 0.6 * vel)
def tenor(drum, vel):  # drum 0,1,2 high→low
    k = (5, 4, 3)[drum]; s = TEN[k][rng.integers(len(TEN[k]))]; return norm(damp(s)) * (0.35 + 0.65 * vel)
PAN = {'cap': -0.45, 'par': 0.45, 'ten': -0.15, 'bd': 0.05}
class Line:
    def __init__(self, secs): self.out = np.zeros((int(secs * SR) + SR * 4, 2))
    def hit(self, t, s, who, g=1.0):
        t += rng.normal(0, 0.0035)                 # human timing
        i = int(t * SR); p = PAN[who]; l, r = np.sqrt(0.5 * (1 - p)), np.sqrt(0.5 * (1 + p))
        j = min(len(self.out), i + len(s)); self.out[i:j, 0] += s[:j - i, 0] * l * g; self.out[i:j, 1] += s[:j - i, 1] * r * g
    def roll(self, t, dur, who, v0, v1):
        # a press roll: fast strokes ~ 28/s with a swell from v0 to v1
        n = int(dur * 28)
        for k in range(n):
            f = k / max(1, n - 1); v = v0 + (v1 - v0) * f
            s = capulet(v) if who == 'cap' else paris(v)
            self.hit(t + k / 28 + rng.normal(0, 0.002), s * 0.8, who)
def cadence(line, t0, bpm, bars, dyn=lambda b: 1.0, roll_end=True):
    """A corps cadence: snares in unison with flams and diddles, tenors answering, bass on the pulse."""
    q = 60 / bpm; s16 = q / 4
    # patterns per bar on a 16-step grid: 1 = stroke, 2 = accent, 3 = flam accent, d = diddle (two 32nds)
    SN = ['3.1.2.11d.1.2.1.', '3.11.2d.2.11.d2.', '2.1.2.1.3.1.d.d.', '3..13..13..1d2d.', '3.d.2.d.3.d.2d2d', '2d1d2d1d2.2.3...']
    TN = ['....2.1.....2.1.', '2.1.0.1.2.1.0...', '....0.1.2.1.2...', '2...1...0...2d1d']
    BDp = ['2...1...2...1...', '2.....1.2...1...', '2...1.1.2...1.1.', '2.1.2.1.2.1.2...']
    for b in range(bars):
        tb = t0 + b * 4 * q; d = dyn(b)
        sn = SN[b % len(SN)] if b < bars - 1 or not roll_end else '3.1.2.1.........'
        for k, c in enumerate(sn):
            t = tb + k * s16
            if c == '.': continue
            v = {'1': 0.55, '2': 0.85, '3': 0.95, 'd': 0.5}[c] * d
            if c == '3':                              # flam: a soft grace stroke just before
                line.hit(t - 0.018, capulet(v * 0.4), 'cap'); line.hit(t - 0.016, paris(v * 0.4), 'par')
            if c == 'd':
                for dt in (0, s16 / 2):
                    line.hit(t + dt, capulet(v), 'cap'); line.hit(t + dt + 0.004, paris(v * 0.95), 'par')
                continue
            line.hit(t, capulet(v), 'cap'); line.hit(t + 0.003, paris(v * 0.95), 'par')
        tn = TN[b % len(TN)]
        for k, c in enumerate(tn):
            if c == '.': continue
            t = tb + k * s16
            if c == 'd': line.hit(t, tenor(1, 0.5 * d), 'ten'); line.hit(t + s16 / 2, tenor(2, 0.5 * d), 'ten'); continue
            line.hit(t, tenor(int(c), 0.75 * d), 'ten')
        bp = BDp[b % len(BDp)]
        for k, c in enumerate(bp):
            if c == '.': continue
            line.hit(tb + k * s16, bass((0.9 if c == '2' else 0.6) * d), 'bd')
        if roll_end and b == bars - 1:
            line.roll(tb + 2 * q, 1.5 * q, 'cap', 0.3 * d, 0.95 * d); line.roll(tb + 2 * q + 0.01, 1.5 * q, 'par', 0.3 * d, 0.95 * d)
            tend = tb + 3.5 * q
            line.hit(tend, capulet(1.0), 'cap'); line.hit(tend + 0.004, paris(1.0), 'par'); line.hit(tend, bass(1.0), 'bd'); line.hit(tend, tenor(2, 1.0), 'ten')
    return t0 + bars * 4 * q
def trade(line, t0, bpm, bars):
    """The break: Capulet and Paris trading two-bar licks, Tybalt's tenor runs, Lady Montague's bass holding the pulse."""
    q = 60 / bpm; s16 = q / 4
    LICK = ['3.1d2.1d3.d2d2..', '2d1d2d1d3.3.3...', '3..1d.2.d2.1d3..', '2.2d2.2d2d2d3...']
    RUN = ['0.1.2.0.1.2.0.1.', '2.1.0.2.1.0.2.1.', '0d1d2d0d1d2d0...', '2.1.0.1.2.1.0...']
    for b in range(bars):
        tb = t0 + b * 4 * q
        who = 'cap' if (b // 2) % 2 == 0 else 'par'
        if b >= bars - 2: who = 'both'
        lick = LICK[b % len(LICK)]
        for k, c in enumerate(lick):
            if c == '.': continue
            t = tb + k * s16; v = {'1': 0.55, '2': 0.85, '3': 0.95, 'd': 0.5}[c]
            fn = [capulet] if who == 'cap' else [paris] if who == 'par' else [capulet, paris]
            for f_ in fn:
                w = 'cap' if f_ is capulet else 'par'
                if c == 'd': line.hit(t, f_(v), w); line.hit(t + s16 / 2, f_(v), w)
                else:
                    if c == '3': line.hit(t - 0.018, f_(v * 0.4), w)
                    line.hit(t, f_(v), w)
        if b % 4 == 3 or b >= bars - 2:               # Tybalt's runs every fourth bar and at the end
            for k, c in enumerate(RUN[b % len(RUN)]):
                if c == '.': continue
                t = tb + k * s16
                if c == 'd': line.hit(t, tenor(0, .6), 'ten'); line.hit(t + s16 / 2, tenor(1, .6), 'ten'); continue
                line.hit(t, tenor(int(c), .8), 'ten')
        for k in (0, 8):                              # the bass on 1 and 3, a pickup before the next bar
            line.hit(tb + k * s16, bass(0.85 if k == 0 else 0.65), 'bd')
        line.hit(tb + 14 * s16, bass(0.5), 'bd')
    tend = t0 + bars * 4 * q
    line.roll(tend - 2 * q, 2 * q, 'cap', 0.3, 1.0); line.roll(tend - 2 * q + 0.01, 2 * q, 'par', 0.3, 1.0)
    for w, f_ in (('cap', capulet), ('par', paris)): line.hit(tend, f_(1.0), w)
    line.hit(tend, bass(1.0), 'bd'); line.hit(tend, tenor(2, 1.0), 'ten')
    return tend
if __name__ == '__main__':
    L = Line(60); t = 0.5
    for i in range(4): L.hit(t + i * 60 / 116, norm(CAP['click'][0]) * 0.8, 'cap')   # sticks count in
    e = cadence(L, t + 4 * 60 / 116, 116, 10, dyn=lambda b: min(1, 0.45 + 0.08 * b))
    sf.write('/tmp/drums-test.wav', L.out / np.abs(L.out).max() * 0.8, SR); print('cadence ends', round(e, 2))
