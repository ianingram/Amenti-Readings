import numpy as np,subprocess,librosa,scipy.signal as sg,sys
SR=44100; rng=np.random.default_rng(7)
def dec(f,ss=0,t=None,ch=1):
    cmd=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-']
    x=np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
    return x.reshape(-1,ch) if ch>1 else x
def bp(x,lo,hi):
    sos=sg.butter(4,[lo,hi],'band',fs=SR,output='sos'); return sg.sosfilt(sos,x)
def rms(x): return np.sqrt(np.mean(x**2)+1e-12)
def tonal(g):
    S=np.abs(librosa.stft(g[::2].astype(np.float32),n_fft=1024,hop_length=256)); f=librosa.fft_frequencies(sr=SR//2,n_fft=1024)
    b=(f>900)&(f<5000); return np.mean((S[b].max(0)/(np.median(S[b],0)+1e-9))>25)
# --- talk texture: shuffled grains, no words, no whistles, no sharp bursts
srcs=['2728','2729','3378','3379','3380','3381','2968','2969','2970','0684','3515','3516']
pool=[]
for s in srcs:
    raw=dec(f'/tmp/rj1n/src/{s}.mp3'); x=bp(raw,140,1600); x/=rms(x)+1e-9
    i=0; kept=0; n=0
    while i+SR*2<len(x):
        L=int(SR*rng.uniform(0.6,1.8)); g=x[i:i+L]; n+=1
        if np.max(np.abs(g))<7*rms(g) and tonal(raw[i:i+L])<0.15: pool.append(g); kept+=1
        i+=L
    print(s,kept,n,file=sys.stderr)
print('grains',len(pool),file=sys.stderr)
def texture(sec,layers=3):
    out=np.zeros(int(sec*SR))
    for _ in range(layers):
        pos=0
        while pos<len(out):
            g=pool[rng.integers(len(pool))]; L=len(g); fade=int(0.12*SR)
            w=np.ones(L); w[:fade]=np.linspace(0,1,fade); w[-fade:]=np.linspace(1,0,fade)
            e=min(len(out),pos+L); out[pos:e]+=(g*w)[:e-pos]*rng.uniform(.6,1.0)
            pos+=L-fade
    return out/(rms(out)+1e-9)
# --- birds: sparrow chatter and blackbird phrases, coming and going
def birds(sec):
    out=np.zeros(int(sec*SR))
    sp=bp(dec('/tmp/rj1n/src/1068.mp3'),1500,9000); bb=bp(dec('/tmp/rj1n/src/3503.mp3'),1200,9000); aw=bp(dec('/tmp/rj1n/src/0222.mp3'),1800,9000)
    for src,every,ln,g in ((sp,(12,24),(2,4),1.0),(aw,(16,30),(3,5),0.6),(bb,(22,40),(2.5,3.6),0.9)):
        t=rng.uniform(0,6)
        while t<sec:
            L=int(rng.uniform(*ln)*SR); s0=rng.integers(0,max(1,len(src)-L)); seg=src[s0:s0+L].copy()
            f=int(0.3*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
            a=int(t*SR); e=min(len(out),a+len(seg)); out[a:e]+=seg[:e-a]/(rms(seg)+1e-9)*g
            t+=rng.uniform(*every)
    # distance (Ian 19 Dec: birds far off, not at the microphone): air absorbs the highs,
    # the square's walls give a short tail, the dry sound pulled back
    sos=sg.butter(2,4200,'low',fs=SR,output='sos'); out=sg.sosfilt(sos,out)
    n=int(.9*SR); ir=np.exp(-np.arange(n)/(.22*SR))*rng.standard_normal(n)*.05; ir[0]=.35
    return sg.fftconvolve(out,ir)[:len(out)]
# --- a group laugh (two or three people), far off
def group_laugh(seed):
    r=np.random.default_rng(seed)
    a=bp(dec('/tmp/rj1n/src/0490.mp3'),250,3200); b=bp(dec('/tmp/rj1n/src/0475.mp3'),250,3200)
    L=int(2.6*SR); out=np.zeros(L+SR)
    for src,dl,pit in ((a,0,0),(b,r.uniform(.15,.4),r.uniform(-2.5,-1)),(a,r.uniform(.3,.6),r.uniform(1.5,3))):
        s0=r.integers(0,max(1,len(src)-L)); seg=src[s0:s0+L]
        if pit: seg=librosa.effects.pitch_shift(seg.astype(np.float32),sr=SR,n_steps=pit)
        seg=seg/(rms(seg)+1e-9); f=int(.25*SR); seg[:f]*=np.linspace(0,1,f); seg[-int(.8*SR):]*=np.linspace(1,0,int(.8*SR))
        d=int(dl*SR); out[d:d+len(seg)]+=seg[:len(out)-d]*r.uniform(.6,1)
    # distance: small room tail
    ir=np.exp(-np.arange(int(.5*SR))/(.12*SR))*rng.standard_normal(int(.5*SR))*.08; ir[0]=1
    return sg.fftconvolve(out,ir)[:len(out)]
