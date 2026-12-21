# R&J I.3 v2 · Ian 21 Dec 2026: "the end of Act I Scene III should be more musical: the score should build into the ending and fade."
# The lovers' theme (the score's own: F major, 60 bpm, the tune and harp of build-sound.py), arranged to grow from Juliet's
# "I'll look to like" to the end: a harp alone under her and the Servant's rush, violas and then the solo violin with the tune,
# cellos, the violin section and horns joining as Lady Capulet and the Nurse send her to the feast, a timpani roll into the full
# statement just as the Nurse's last line ends, and a last F major chord that fades. Ducked under every voice. VSCO 2 CE (CC0).
import sys, subprocess, numpy as np
sys.path.insert(0, '/tmp/band'); import band as B
SR = B.SR; put = B.put; held = B.held; short = B.short; reverb = B.reverb
B.BANK['horn'] = B.bank('Brass/F Horn/sus/*.wav', r'MOHorn_sus_([A-G]#?\d)_v2')
B.BANK['vln_sus'] = B.BANK['vln_sus'] if B.BANK.get('vln_sus') else B.bank('Strings/Violin Section/susVib/*.wav', r'susVib_([A-G]#?\d)_v1')
def dec(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
v = dec('/tmp/e3/v1.mp3'); N0 = len(v)
BT = 1.0; BAR = 4.0; T0 = 294.6                                    # bar 1 under Juliet's first word
LH = [(41, [53, 57, 60]), (38, [50, 53, 57]), (34, [46, 50, 53]), (36, [48, 52, 55]), (41, [53, 57, 60]), (38, [50, 53, 57]), (34, [46, 50, 53]), (36, [48, 52, 58])]
TUNE = [(0, 72, 2), (2, 74, 1), (3, 72, 1), (4, 69, 3), (7, 67, 1), (8, 65, 2), (10, 69, 2), (12, 70, 3), (15, 69, 1),
        (16, 67, 4), (20, 72, 2), (22, 74, 1), (23, 76, 1), (24, 77, 3), (27, 76, 1), (28, 74, 2), (30, 72, 2)]
CH = LH[:4] + LH + [(41, [53, 57, 60])]                             # 4 bars of harp, the 8-bar theme, the last chord (bar 13)
NB = len(CH); L = NB * BAR + 10; N = int(L * SR)
st = {k: np.zeros(N, np.float32) for k in ('harp', 'vla', 'solo', 'vc', 'vln', 'horn', 'timp')}
for b, (root, tri) in enumerate(CH):
    t = b * BAR; last = b == NB - 1
    if not last:
        for k, m in enumerate([root, tri[0], tri[1], tri[2], tri[1], tri[0], tri[1], tri[2]]):   # the harp: rolled quavers
            put(st['harp'], short('harp', m + 12, 0.9, rr=k), t + k * 0.5, 0.55 if k else 0.7)
    if b >= 4:
        d = BAR * (2.4 if last else 1.0)
        for m in (tri[1] + 12, tri[2] + 12): put(st['vla'], held('vla_sus', m, d), t, 0.22)
    if b >= 6: put(st['vc'], held('vc_sus', root + 12, BAR * (2.4 if last else 1.0)), t, 0.32)
    if b >= 9:
        for m in tri: put(st['horn'], held('horn', m + 12, BAR * (2.4 if last else 1.0)), t, 0.18)
    if last:
        put(st['harp'], short('harp', root + 12, 3.0), t, 0.8)
        for m in [root + 24, tri[0] + 12, tri[1] + 12, tri[2] + 12, tri[2] + 24]: put(st['harp'], short('harp', m, 3.0), t + 0.06 * (m % 4), 0.5)
for st_, m, d in TUNE:                                              # the tune from bar 5
    t = 4 * BAR + st_ * BT
    put(st['solo'], held('solo', m, d * BT * 1.02 + 0.3, xf=.3), t, 0.5)
    if st_ >= 20: put(st['vln'], held('vln_sus', m - 12, d * BT * 1.02 + 0.3, xf=.3), t, 0.3)   # the section joins for the climb
put(st['solo'], held('solo', 77, BAR * 2.2), 12 * BAR, 0.45)          # the violin holds the top of the last chord
put(st['vln'], held('vln_sus', 69, BAR * 2.2), 12 * BAR, 0.3)
# timpani: a roll swelling into bar 10 (the full statement), a soft stroke on the last chord
tm = B.load(B.V + 'Percussion/Timpani/Timpani1_Hit_v1_rr1_Sum.wav', -3.4 + 3)  # tuned toward F
for i in range(int(3.0 / 0.07)):
    tt = 9 * BAR - 3.0 + i * 0.07; put(st['timp'], tm[:int(.4 * SR)], tt, 0.05 + 0.25 * (i / 42) ** 2)
put(st['timp'], B.load(B.V + 'Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav', -3.4 + 3), 12 * BAR, 0.5)
mix = (st['harp'] * 0.9 + st['vla'] * 1.6 + st['solo'] * 1.4 + st['vc'] * 1.3 + st['vln'] * 1.2 + st['horn'] * 1.1 + st['timp'] * 0.8)
mix = reverb(mix, 2.6, 0.3, seed=12, bright=6000)
# the build: soft under Juliet, growing through the Servant and the farewells, full after the last line, then fading
tt = np.arange(N) / SR
g_db = np.interp(tt, [0, 4 * BAR, 8 * BAR, 9 * BAR - 1, 9 * BAR, 12 * BAR, 12 * BAR + 2, 12 * BAR + 10], [-28, -21, -15, -10, -3, -2, -3, -60])
fade_in = np.clip(tt / 2.0, 0, 1)
# duck under the voices (from v1's own speech envelope), only until the last line ends
seg = v[int(T0 * SR):int(T0 * SR) + N].mean(1); seg = np.r_[seg, np.zeros(max(0, N - len(seg)), np.float32)]
bp = B.sg.sosfilt(B.sg.butter(2, [300, 3400], 'band', fs=SR, output='sos'), seg)
w = int(.05 * SR); m_ = len(bp) // w; env = 20 * np.log10(np.sqrt((bp[:m_ * w] ** 2).reshape(m_, w).mean(1)) + 1e-9)
sp = (env > -40).astype(float); k = 12; c = np.cumsum(np.r_[0, sp]); sm = (c[k:] - c[:-k]) / k; sp = np.r_[sm, np.zeros(m_ - len(sm))]
duck = np.interp(tt, np.arange(m_) * .05, sp) * (tt < 9 * BAR)
voice_db = 20 * np.log10(np.sqrt(np.mean(v[int(296 * SR):int(330 * SR)] ** 2)) + 1e-9)
mix_db = 20 * np.log10(np.sqrt(np.mean(mix[int(9 * BAR * SR):int(12 * BAR * SR)] ** 2)) + 1e-9)
mix = mix * 10 ** ((voice_db - mix_db + g_db - 5 * duck) / 20) * fade_in
# assemble: the scene, its tail kept, and room for the music to finish
END = T0 + NB * BAR + 9.5
out = np.zeros((int(END * SR), 2), np.float32); out[:N0] += v
i = int(T0 * SR); n = min(N, len(out) - i)
d = int(.013 * SR)
out[i:i + n, 0] += mix[:n]; out[i + d:i + n, 1] += mix[:n - d]
fo = int(1.0 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
print('voice %.1f dB, score at its height %.1f dB, end %.1f s (was %.1f)' % (voice_db, voice_db - 2, END, N0 / SR), 'peak', round(float(np.abs(out).max()), 3))
np.clip(out, -.99, .99).tofile('/tmp/e3/v2.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/e3/v2.f32', '-b:a', '128k', '/tmp/e3/scene-ep03-v2.mp3'], check=True)
