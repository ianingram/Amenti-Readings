# R&J album · 1 "Heartless Hinds" (words by Ian) · rough test · 27 Dec 2026
# Tybalt's verse (Orus) and the hook over drums and bass. A minor, 104 bpm: 2 bars in, 16 verse, 4 hook, 1 out.
# The voices are moved in TIME only (WSOLA between word anchors), never in pitch. Drums and bass: VSCO 2 CE (CC0) + our synthesis.
import json, numpy as np, soundfile as sf, librosa, scipy.signal as sg, glob
SR=44100; BPM=104.; BEAT=60/BPM; W=json.load(open('/home/claude/words.json')); V='/home/claude/vsco/v/'
rng=np.random.default_rng(1597)
def flt(x,f,k,o=2): return sg.sosfilt(sg.butter(o,f,k,fs=SR,output='sos'),x,axis=0)
hp=lambda x,f,o=2:flt(x,f,'high',o); lp=lambda x,f,o=2:flt(x,f,'low',o)
def put(b,x,t,g=1.):
    i=int(round(t*SR))
    if i<0: x=x[-i:];i=0
    n=min(len(x),len(b)-i)
    if n>0:b[i:i+n]+=x[:n]*g
def onset(y,t,lo,hi):                      # the vowel's rise near a transcribed word start
    e=np.abs(sg.sosfiltfilt(sg.butter(2,[150,2500],'band',fs=SR,output='sos'),y)); k=int(.025*SR)
    e=np.convolve(e,np.hanning(k)/k*2,'same'); d=np.gradient(np.log(e+.02*e.max()))
    a=max(0,int((t+lo)*SR)); b=int((t+hi)*SR); return (a+int(np.argmax(d[a:b])))/SR
def warp(y,src,dst):                       # WSOLA along a piecewise-linear time map
    n=int(.046*SR)//2*2; h=n//2; s=int(.009*SR); w=np.hanning(n+1)[:n]
    T=int(dst[-1]*SR); y=np.pad(y,(n+s,2*n+s)); out=np.zeros(T+2*n); nrm=np.zeros(T+2*n); prev=None
    for o in range(0,T,h):
        c=int(np.interp(o/SR,dst,src)*SR)+n+s-h
        if prev is not None:
            ref=y[prev+h:prev+h+n]; seg=y[c-s:c+s+n]
            if len(ref)==n and len(seg)==n+2*s:
                cc=np.correlate(seg,ref,'valid'); en=np.sqrt(np.convolve(seg**2,np.ones(n),'valid'))+1e-6; c=c-s+int(np.argmax(cc/en))
        g=y[c:c+n]
        if len(g)<n: break
        out[o:o+n]+=g*w; nrm[o:o+n]+=w; prev=c
    return (out/np.maximum(nrm,.3))[h:]
rep=[]
def say(tag,anch):
    """anch: [(word start in seconds, beat, search lo, hi)] -> (audio, beat position of its first sample)"""
    r=W[tag]; y=librosa.load(r['p'],sr=SR)[0]; end=min(len(y)/SR,r['w'][-1][2]+.22)
    s=[onset(y,t,*(q or (-.04,.16))) for t,_,*q in [(a[0],a[1],*a[2:]) for a in anch]]; b=[a[1]*BEAT for a in anch]
    t0=b[0]-s[0]*.92; src=[0]+s+[end]; dst=[0]+[x-t0 for x in b]+[b[-1]-t0+(end-s[-1])]
    rt=[(src[i+1]-src[i])/(dst[i+1]-dst[i]) for i in range(1,len(s))]; rep.append((tag,[round(x,2) for x in rt]))
    z=warp(y,np.array(src),np.array(dst)); f=int(.012*SR); z[:f]*=np.linspace(0,1,f); g=int(.09*SR); z[-g:]*=np.linspace(1,0,g)
    z=hp(z,95); a=np.abs(z); return z/np.sqrt(np.mean(z[a>.02*a.max()]**2))*.1, t0
S=(.06,.3)                                 # for words whose stress falls on the second syllable
VERSE=[('v1/1',0,[(.40,0),(.88,1),(2.08,2.5),(2.94,3.5),(3.18,4),(4.08,5.5),(4.52,6.25,.05,.3)]),
 ('v2/2',8,[(.66,0),(1.38,1),(1.96,2),(3.08,4),(4.02,6)]),
 ('v3/2',16,[(.54,0),(1.32,1),(1.80,2),(2.40,3)]),
 ('v4/1',20,[(.36,0),(.92,1),(2.14,3,*S),(3.10,4.25),(3.66,5)]),
 ('v5/1',28,[(.52,0),(1.30,1.5),(2.20,3),(2.58,3.75),(3.24,5)]),
 ('v6/2',28,[(.38,7),(1.10,8.5,*S),(1.88,10)]),
 ('v7/2',40,[(.40,0),(.94,1),(1.96,3),(2.80,4.5)]),
 ('v8/1',48,[(1.18,1.5),(1.92,2.75,.08,.35),(2.56,4),(3.80,6),(4.40,7)]),
 ('v9/1',56,[(.96,1.5),(1.56,2.5),(1.90,3)])]
def words(tag,ix): return [W[tag]['w'][i][1] for i in ix]
def hook(tag,k):
    w=W[tag]['w']; g=lambda *n: next(a[1] for a in w if any(a[0].lower().startswith(x) for x in n))
    if k==1: return [(g('art'),0),(g('drawn') if any(a[0].startswith('drawn') for a in w) else g('outdrawn')+.3,1),(g('among'),2,.06,.32),(g('heart'),3),(g('hinds'),4)]
    return [(g('upon'),.75,.05,.3),(g('death'),2),(g('weak'),4),(g('feeb','feve','confeb')+(.25 if any(a[0].startswith('confeb') for a in w) else 0),5),(g('rhym'),6)]
OFF=8; HK=OFF+64; TOT=HK+16+6; N=int((TOT*BEAT+1.5)*SR)
lead=np.zeros(N); crowd=np.zeros((N,2)); dr=np.zeros((N,2)); ba=np.zeros(N)
for tag,b0,an in VERSE: z,t=say(tag,an); put(lead,z,t+(OFF+b0)*BEAT)
for k,b0 in ((1,0),(2,8)):
    z,t=say('h%d-Orus/2'%k,hook('h%d-Orus/2'%k,k)); put(lead,z,t+(HK+b0)*BEAT,.95)
    for j,v in enumerate(('Iapetus/1','Sadachbia/1','Alnilam/1','Fenrir/1','Orus/1')):
        tag='h%d-%s'%(k,v); z,t=say(tag,hook(tag,k)); z=lp(hp(z,180),4200); p=[-.7,.55,-.3,.75,.1][j]
        put(crowd,np.stack([z*np.sqrt((1-p)/2),z*np.sqrt((1+p)/2)],1),t+(HK+b0)*BEAT+rng.uniform(.004,.028),.62)
# drums
def smp(f,d,pit=0):
    y=librosa.load(V+'Percussion/'+f,sr=SR)[0]; y=y[max(0,int(np.argmax(np.abs(y)>.08*np.abs(y).max()))-40):]
    if pit: y=librosa.resample(y,orig_sr=SR,target_sr=int(SR*2**(-pit/12)))
    y=y[:int(d*SR)]; y=y*np.exp(-np.arange(len(y))/SR/(d*.45)); return y/np.abs(y).max()
def syn_kick():
    n=int(.36*SR);t=np.arange(n)/SR;f=48+95*np.exp(-t/.035);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.13)
BD=[smp('BDrumNewhit_v5_rr%d_Sum.wav'%r,.5) for r in (1,2)]; SN=[smp('Snare2-HitSN_v7_rr%d_Sum.wav'%r,.3,-2) for r in (1,2)]
GH=[smp('Snare2-HitSN_v1_rr%d_Sum.wav'%r,.14) for r in (1,2)]; K=syn_kick()
def hat(d=.045): n=int(d*4*SR); return hp(rng.standard_normal(n)*np.exp(-np.arange(n)/SR/d),6500,4)*.35
def clap():
    n=int(.2*SR); x=np.zeros(n)
    for o in (0,.009,.02): i=int(o*SR); x[i:]+=rng.standard_normal(n-i)*np.exp(-np.arange(n-i)/SR/(.012 if o<.02 else .06))
    return lp(hp(x,900),5200)*.3
def D(x,b,g,p=0): x=np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)*1.414; put(dr,x,b*BEAT+rng.normal(0,.0025),g*(1+rng.normal(0,.05)))
def kk(b,g=1.): D(K,b,.62*g); D(BD[int(b*2)%2],b,.30*g)
def sn(b,g=1.): D(SN[int(b)%2],b,.52*g,.05)
SW=.07                                     # a little swing on the off 16ths
KP=[(0,2.5),(0,.75,2.5),(0,1.5,2.5),(0,.75,2.5,3.5)]
for bar in range((TOT-6)//4):
    b=bar*4; hk=b>=HK; fill=bar in (1,9,17)
    for q in KP[bar%4]:
        if not(fill and q>2): kk(b+q)
    sn(b+1); 
    if not fill: sn(b+3)
    else:
        for i,q in enumerate((2.5,2.75,3,3.25,3.5,3.75)): sn(b+q,.35+.13*i)
    if bar>=1:
        for i in range(8): D(hat(.10 if (i==7 and bar%2) else .03),b+i*.5,.20 if i%2 else .28,.3)
    if rng.random()<.6: D(GH[bar%2],b+1.75+SW,.13)
    if rng.random()<.5: D(GH[(bar+1)%2],b+2.25+SW,.10)
    if hk:
        for q in (1,3): D(clap(),b+q,.8,-.15); D(clap(),b+q+.02,.5,.4)
        kk(b+3.5,.7)
kk(TOT-6); sn(TOT-6,1.); D(clap(),TOT-6,.8)
# bass: plucked contrabass with a sine under it. A minor
import re
P={}
for f in glob.glob(V+'Strings/Solo Contrabass/Pizz/*_v3_rr1.wav'):
    m=re.search(r'Pizz_([A-G]#?)(\d)_',f); P[librosa.note_to_midi(m[1]+m[2])]=f
C={}
def bass(m,d):
    s=min(P,key=lambda k:abs(k%12-m%12) if abs(k%12-m%12)<6 else 12-abs(k%12-m%12)); 
    if s not in C:
        y=librosa.load(P[s],sr=SR)[0]; y=y[max(0,int(np.argmax(np.abs(y)>.1*np.abs(y).max()))-40):][:SR*2]; f0=np.nanmedian(librosa.pyin(y[:SR],fmin=28,fmax=200,sr=SR)[0]); C[s]=(y/np.abs(y).max(),f0)
    y,f0=C[s]; f=440*2**((m-69)/12); r=f/f0; y=np.interp(np.arange(0,len(y)-1,r),np.arange(len(y)),y); n=int(d*SR); y=np.pad(y,(0,max(0,n-len(y))))[:n]; t=np.arange(n)/SR
    x=.55*lp(y,1400)+.42*np.sin(2*np.pi*f*t)*np.exp(-t/.5)+.10*np.sin(4*np.pi*f*t)*np.exp(-t/.25); q=int(.02*SR); x[-q:]*=np.linspace(1,0,q); x[:60]*=np.linspace(0,1,60); return x
A,Gn,F,E,Cc,Dd=33,31,29,28,36,38
R=[[(0,A,1.2),(1.75,A,.6),(2.5,Cc,.9),(3.5,A,.45)],[(0,A,1.2),(1.5,Gn,.8),(2.5,A,1.3)],[(0,F,1.2),(1.75,F,.6),(2.5,A,.9),(3.5,F,.45)],[(0,E,1.4),(1.75,E,.6),(2.5,Gn,.7),(3.25,Gn+1,.6)]]
H=[[(0,A,.9),(1,A,.9),(2,A,.9),(3,Gn,.9)],[(0,F,1.8),(2,Gn,1.8)],[(0,A,.9),(1,A,.9),(2,Cc,.9),(3,Dd,.9)],[(0,E,1.8),(2,E,.9),(3,Gn+1,.9)]]
for bar in range(1,(TOT-6)//4):
    for q,m,d in (H if bar*4>=HK else R)[(bar-2)%4]: put(ba,bass(m,d*BEAT),(bar*4+q)*BEAT,1)
put(ba,bass(A,4*BEAT),(TOT-6)*BEAT,1.1)
# the room: a small stage in a stone yard, the same walls for everyone
def room(x,wet,rt=.7,cut=4500):
    x=x if x.ndim==2 else np.stack([x,x],1); n=int(rt*SR); r=np.random.default_rng(5); ir=r.standard_normal((n,2))*np.exp(-6.9*np.arange(n)/SR/rt)[:,None]; ir=lp(ir,cut); ir/=np.sqrt((ir**2).sum(0))
    o=x.copy()
    for c in (0,1): o[:,c]+=wet*sg.oaconvolve(x[:,c],ir[:,c])[:len(x)]
    for d,g,c in ((.019,.16,0),(.027,.14,1),(.041,.1,0),(.058,.08,1)): k=int(d*SR); o[k:,c]+=x[:-k,c]*g*wet*2
    return o
def comp(x,th=.12,ra=3.):
    e=np.sqrt(np.maximum(lp(x**2,14,1),1e-9)); return x*np.minimum(1,(th/e))**(1-1/ra)
lead=comp(lead); L=room(lp(lead,9500),.22); Cw=room(crowd,.5,1.1,3500); Dm=room(dr,.10,.5); B2=np.stack([ba,ba],1)
env=np.sqrt(np.maximum(lp(lead**2,6,1),0)); duck=(1-.22*np.minimum(1,env/.08))[:,None]
db=lambda x,m: 20*np.log10(np.sqrt(np.mean(x[np.abs(x).max(1)>1e-3]**2)))
stems=dict(lead=L*1.75,crowd=Cw*1.15,drums=Dm*.78*duck,bass=B2*.50*duck)
for k,v in stems.items(): print(k,'%.1f dB'%db(v,0))
mix=sum(stems.values()); mix=np.tanh(mix*1.15)/1.15; mix*=.89/np.abs(mix).max(); f=int(1.4*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('mix.wav',mix,SR); sf.write('lead.wav',L*1.5,SR)
for t,r in rep: print(t,r)
print('length %.1f s, bar %.2f s'%(len(mix)/SR,4*BEAT))
