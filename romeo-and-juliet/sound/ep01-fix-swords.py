import numpy as np,subprocess,scipy.ndimage as nd,scipy.signal as sg,librosa
SR=44100
def dec(f,ch=2):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
    return x.reshape(-1,ch).copy() if ch>1 else x.copy()
v=dec('/tmp/rj1n/v1.mp3')
# 1. take the ring out of the old sword sounds (tonal peaks that persist), only in the fight regions
R=[(166.5,170.5),(228,265),(286,302),(322,327),(344,348.6)]
for a,b in R:
    i0,i1=int(a*SR),int(b*SR)
    for c in range(2):
        seg=v[i0:i1,c]
        Z=librosa.stft(seg,n_fft=4096,hop_length=512); M=np.abs(Z); D=20*np.log10(M+1e-7)
        med=nd.median_filter(D,size=(41,1))
        f=librosa.fft_frequencies(sr=SR,n_fft=4096)
        mask=(D-med>12)&(f[:,None]>300)&(f[:,None]<7000)
        hi=nd.binary_opening(mask,structure=np.ones((1,22)))       # rings: persist > ~250 ms (voices glide)
        lo=nd.binary_opening(mask,structure=np.ones((1,36)))       # below 1 kHz: > ~420 ms
        mask=np.where(f[:,None]>=1000,hi,lo)
        mask=nd.binary_dilation(mask,structure=np.ones((3,9)))
        g=np.where(mask,10**((med-D)/20),1.0); g=nd.uniform_filter(g,size=(1,3))
        y=librosa.istft(Z*g,hop_length=512,length=len(seg))
        fl=int(.05*SR); w=np.ones(len(y)); w[:fl]=np.linspace(0,1,fl); w[-fl:]=np.linspace(1,0,fl)
        v[i0:i1,c]=seg*(1-w)+y*w
# the old draw at "Draw thy tool" pulled right down
a,b=int(167.55*SR),int(169.7*SR); env=np.ones(b-a)*10**(-14/20); fl=int(.08*SR); env[:fl]=np.linspace(1,env[fl],fl); env[-fl:]=np.linspace(env[-fl],1,fl); v[a:b]*=env[:,None]
# 2. new sounds
def load(n,st=0,lp=None):
    x=dec(f'/tmp/rj1n/src/{n}.mp3',1)
    if st: x=librosa.effects.pitch_shift(x,sr=SR,n_steps=st)
    if lp: x=sg.sosfilt(sg.butter(2,lp,'low',fs=SR,output='sos'),x)
    return x/np.abs(x).max()
n=int(.7*SR); ir=np.exp(-np.arange(n)/(.16*SR))*np.random.default_rng(5).standard_normal(n)*.06; ir[0]=1
def place(x,t,db,pan=0.0,hit=0.0):
    x=sg.fftconvolve(x,ir)[:len(x)+n//2]; x=x/np.abs(x).max()*10**(db/20)
    s=int((t-hit)*SR); L=min(len(x),len(v)-s)
    v[s:s+L,0]+=x[:L]*(1-pan)**.5*1.2; v[s:s+L,1]+=x[:L]*(1+pan)**.5*1.2*0.83
drawB=load('rj-sword-draw-b-v1'); drawB2=load('rj-sword-draw-b-v1',st=1.5)
sw={k:load(k,lp=9000) for k in ['0128','1795','1796','1797','1798']}
chop=load('2069',st=-5,lp=7000); crunch=load('1598',st=-3,lp=8000)
melon=np.zeros(int(1.2*SR)); melon[:len(chop[:int(1.2*SR)])]+=chop[:int(1.2*SR)]; d=int(.01*SR); melon[d:d+len(crunch)]+=0.6*crunch[:len(melon)-d]
# the montage: Sampson's draw, the sword through the air, the melon (all in the gaps between lines)
place(drawB,81.30,-15,-.2,0.40)
place(sw['1795'],87.32,-17,.3,0.34); place(sw['1796'],90.72,-16,-.2,0.34)
place(sw['0128'],95.08,-18,.3,0.14); place(sw['1797'],99.10,-16,-.1,0.25)
place(sw['1798'],107.42,-15,0,0.26); place(melon,107.72,-12,0,0.37)
# "Draw thy tool" ... "My naked weapon is out": a real draw
place(drawB,167.85,-14,.1,0.40)
# "Draw, if you be men. Gregory, remember thy washing blow": two draws after the line
place(drawB,242.95,-14,-.25,0.40); place(drawB2,243.6,-15,.3,0.40)
# cuts through the air in the brawl and the duel
for t,k,p in ((245.3,'1795',-.3),(247.1,'0128',.3),(250.0,'1796',-.2),(252.6,'0128',.2),(288.6,'1797',.2),(291.1,'0128',-.3),(296.2,'1795',.1),(299.0,'0128',-.2)):
    place(sw[k],t,-18,p,0.3)
print('peak',np.abs(v).max())
v=np.clip(v,-.99,.99).astype(np.float32); v.tofile('/tmp/rj1n/work/v1fix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/rj1n/work/v1fix.f32','-c:a','pcm_s16le','/tmp/rj1n/work/v1fix.wav'],check=True)
