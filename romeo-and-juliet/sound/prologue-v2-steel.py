# R&J landing page · the Prologue with real steel (Ian 20 Dec: "something is off" — the October clashes were tuned bells)
# The old clash and its whistle are taken out of prologue-chorus.mp3 (least squares, then the bell's partials notched
# while it would ring), and real clashes go in at the same instants: two cuts of the recorded clashes (Freesound,
# courter, CC0 — the sword academy's), a blade through the air before each (BigSoundBank 0128), a short stone yard.
import numpy as np, subprocess, scipy.signal as sg
SR = 48000
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(np.float64)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x)
mix = dec('snd/prologue-chorus.mp3'); CL = dec('snd/sword-clash.mp3')[:int(3.6*SR)]; SW = dec('snd/sword-swish.mp3')
def ir(rt, seed, bright=5000):
    r = np.random.default_rng(seed); n = int(rt*SR); tt = np.arange(n)/SR
    h = lp(r.standard_normal(n)*np.exp(-6.91*tt/rt), bright); return h/np.sqrt(np.sum(h**2))
H = ir(2.0, 33)
BT = 60/76; BAR = 4*BT
TC = [(2+l-1)*BAR+3*BT-0.01 for l in (4, 8, 12, 14)]
out = mix.copy()
for tc in TC:
    ts = tc+0.01-0.45*0.55-0.02
    a = int((tc-1.0)*SR); b = int((tc+4.2)*SR); seg = out[a:b]
    best = None
    for off in range(-600, 601, 1):
        i = int(tc*SR)+off-a; r = np.zeros(len(seg)); n = min(len(CL), len(seg)-i); r[i:i+n] = CL[:n]
        c = np.dot(r, seg)/(np.linalg.norm(r)+1e-9)
        if best is None or c > best[0]: best = (c, off)
    off = best[1]
    def place(x, t):
        r = np.zeros(len(seg)); i = int(t*SR)+off-a; n = min(len(x), len(seg)-i); r[i:i+n] = x[:n]; return r
    R = [place(CL, tc), place(SW, ts)]; R += [sg.fftconvolve(R[0], H)[:len(seg)], sg.fftconvolve(R[1], H)[:len(seg)]]
    A = np.stack(R, 1); g, *_ = np.linalg.lstsq(A, seg, rcond=None)
    res = seg-A@g
    # whatever of the bell is left: notch its partials while it would still ring
    y = res.copy()
    for fq in (442, 586, 1219, 1617, 2382, 3170):
        bb, aa = sg.iirnotch(fq, 7, SR); y = sg.filtfilt(bb, aa, y)
    tt = np.arange(len(seg))/SR - 1.0
    w = np.clip((tt+0.05)/0.1, 0, 1)*np.clip((4.0-tt)/0.6, 0, 1)
    out[a:b] = res*(1-w)+y*w
    print('clash at %.2f  offset %d  gains %s' % (tc, off, np.round(g, 3)))
# the real steel
def load(f): x = dec(f); return x/(np.abs(x).max()+1e-9)
TICK = []
for i_, ons in ((0, [.06, .21, .37, .5]), (1, [.06, .14, .55, .78]), (2, [.03])):
    xx = load('snd/rj-game-clash-%d-v1.mp3' % i_)
    for o in ons:
        y = xx[int(max(0, o-.01)*SR):int((o+.3)*SR)].copy(); f_ = int(.18*SR); y[-f_:] *= np.linspace(1, 0, f_)**2.5; TICK.append(y)
AIR = load('src/0128.mp3'); ai = int(np.argmax(np.abs(AIR))); AIR = lp(AIR[max(0, ai-int(.35*SR)):ai+int(.25*SR)], 7000)
AIR_PK = min(ai, int(.35*SR))/SR
rng = np.random.default_rng(1597)
steel = np.zeros(len(out))
def put(x, t, g):
    i = int(t*SR); n = min(len(x), len(steel)-i); steel[i:i+n] += x[:n]*g
for k, tc in enumerate(TC):
    t = tc+0.01
    put(AIR, t-AIR_PK-0.02, .35)                               # the blade through the air…
    a1, a2 = rng.choice(len(TICK), 2, replace=False)
    put(TICK[a1], t, 1.0); put(TICK[a2], t+rng.uniform(.012, .03), .6)   # …and the blades meet
    if k == 3: put(TICK[(a1+3) % len(TICK)], t+.16, .45)       # the couplet's close: a bind and a second meeting
steel = hp(steel, 160)
steel = .8*steel + .22*sg.fftconvolve(steel, ir(1.6, 7, 6000))[:len(steel)]
# match the old clash's attack level
seg = mix[int(TC[0]*SR):int((TC[0]+.25)*SR)]; ref = np.sqrt(np.mean(seg**2))
new = steel[int(TC[0]*SR):int((TC[0]+.25)*SR)]; g_ = ref/(np.sqrt(np.mean(new**2))+1e-12)*0.8
out = out + steel*g_
pk = np.max(np.abs(out)); print('peak', round(pk, 3))
k_ = .85; m_ = np.abs(out) > k_; out[m_] = np.sign(out[m_])*(k_+(0.99-k_)*np.tanh((np.abs(out[m_])-k_)/(0.99-k_)))
out.astype(np.float32).tofile('/tmp/duel/pro2.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','/tmp/duel/pro2.f32','-c:a','libmp3lame','-b:a','192k','/tmp/duel/prologue-chorus-v2.mp3'],check=True)
