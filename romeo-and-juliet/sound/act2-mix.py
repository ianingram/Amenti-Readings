import json, sys, numpy as np, librosa, soundfile as sf, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; rng=np.random.default_rng(1597)
def load(f):
    y,_=librosa.load(f,sr=SR,mono=True); y,_=librosa.effects.trim(y,top_db=42); return y.astype(np.float32)
def rms_db(x): return 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
def gain_to(x,db): return x*10**((db-rms_db(x))/20)
def band(x,lo,hi):
    if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x)
    return x
def room(x,taps,tail,wet,direct=1.0):
    out=x*direct; n=len(x)
    for ms,g in taps:
        d=int(ms*SR/1000); y=np.zeros(n+d,np.float32); y[d:]=x*g; out=np.pad(out,(0,max(0,len(y)-len(out)))); out[:len(y)]+=y
    if tail>0:
        L=int(tail*SR); ir=(rng.standard_normal(L)*np.exp(-np.linspace(0,7,L))).astype(np.float32); ir/=np.sqrt(np.sum(ir**2))
        r=fftconvolve(x,ir)[:len(x)+L]*wet; out=np.pad(out,(0,max(0,len(r)-len(out)))); out[:len(r)]+=r
    return out
PLACE={  # where each voice stands
 'near':  dict(lo=110,hi=7000, taps=[(19,.16),(41,.10),(73,.06)], tail=.7, wet=.10, db=-20),
 'above': dict(lo=130,hi=6000, taps=[(12,.22),(29,.12),(61,.07),(97,.04)], tail=.9, wet=.13, db=-21.5),
 'far':   dict(lo=420,hi=3200, taps=[(35,.2),(80,.12)], tail=1.1, wet=.25, db=-31),
 'narrator': dict(lo=90,hi=9000, taps=[(15,.08)], tail=.5, wet=.05, db=-19.5),
 'call':  dict(lo=140,hi=6500, taps=[(23,.18),(52,.12),(101,.07)], tail=1.0, wet=.16, db=-19),
}
def place(y,p):
    P=PLACE[p]; y=band(y,P['lo'],P['hi']); y=gain_to(y,P['db']); return room(y,P['taps'],P['tail'],P['wet'])
def loop(f,n,db):
    y,_=librosa.load(f,sr=SR,mono=True); y=gain_to(y.astype(np.float32),db); reps=int(np.ceil(n/len(y)))+1; xf=int(3*SR)
    out=np.zeros(reps*len(y)+len(y),np.float32); pos=0
    for i in range(reps):
        seg=y.copy(); seg[:xf]*=np.linspace(0,1,xf); seg[-xf:]*=np.linspace(1,0,xf); out[pos:pos+len(seg)]+=seg; pos+=len(seg)-xf
    return out[:n]
def env(n,pts):  # pts: [(t, level)] linear
    t=np.arange(n)/SR; ts=[p[0] for p in pts]; ls=[p[1] for p in pts]; return np.interp(t,ts,ls).astype(np.float32)
def build(plan, out_mp3, bed=None, bed_db=-33, score=None, score_db=-30, score_env=None, lead=2.0, tail=4.0, bed_env=None):
    """plan: list of dicts {n, kind:'line'|'sd', role, files[], place, gap}"""
    t=lead; segs=[]; marks=[]
    for it in plan:
        if it['kind']=='sd':
            marks.append([it['n'],round(t,2)]); t+=it.get('gap',0); continue
        t+=it.get('gap',0); marks.append([it['n'],round(t,2)])
        for k,f in enumerate(it['files']):
            y=place(load(f),it['place']); segs.append((t,y)); dur=len(y)/SR
            core=dur-PLACE[it['place']]['tail']   # the reverb tail overlaps what follows
            t+=core+(0.22 if k<len(it['files'])-1 else 0)
    n=int((t+tail)*SR); mix=np.zeros(n+SR*3,np.float32)
    for s,y in segs:
        i=int(s*SR); mix[i:i+len(y)]+=y[:max(0,len(mix)-i)]
    mix=mix[:n]
    M=dict(marks); T=t+tail
    if bed: mix+=loop(bed,n,bed_db)*env(n,bed_env(M,T) if bed_env else [(0,0),(2.5,1),(T-3,1),(T,0)])
    if score: mix+=loop(score,n,score_db)*env(n,score_env(M,T))
    mix*=10**(-5.2/20)   # match the other recorded scenes (about -28.5 dB RMS)
    pk=np.max(np.abs(mix)); ceil=10**(-1.5/20)
    over=np.abs(mix)>ceil*0.8
    mix=np.where(over,np.sign(mix)*(ceil*0.8+(ceil*0.2)*np.tanh((np.abs(mix)-ceil*0.8)/(ceil*0.2))),mix)
    sf.write('/tmp/rjmix/tmp.wav',mix,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/rjmix/tmp.wav','-ac','2','-b:a','128k',out_mp3],check=True)
    return marks, round(len(mix)/SR,2), round(float(pk),3)
