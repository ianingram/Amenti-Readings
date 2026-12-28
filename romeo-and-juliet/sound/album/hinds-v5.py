# R&J album · "Heartless Hinds" / Two Houses (words by Ian) · v5, the whole song, spoken · 28 Dec 2026
# Ian: "I think this will work the best if he speaks the words, letting the lyrics and the music carry the rest. It will come
# together that way without us forcing it. This is how the other pieces work."
# A minor, 4/4, 104 bpm. The couplets are natural spoken takes, NOT stretched: each line only starts on its bar, its first
# stress on beat one. Guitar strums, bass drum 1 and 3, snare 2 and 4, no bass. Strings come in softly halfway through a verse,
# the flute in the hook and the break; the drums stop for "Now the rain's on the stones" and return with the last hook.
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
def say(tag,anch,stop=None):
    """anch: [(word start in seconds, beat, search lo, hi)] -> (audio, beat position of its first sample)"""
    r=W[tag]; y=librosa.load(r['p'],sr=SR)[0]; end=stop or min(len(y)/SR,r['w'][-1][2]+.3)
    s=[onset(y,t,*(q or (-.04,.16))) for t,_,*q in [(a[0],a[1],*a[2:]) for a in anch]]; b=[a[1]*BEAT for a in anch]
    t0=b[0]-s[0]*.92; src=[0]+s+[end]; dst=[0]+[x-t0 for x in b]+[b[-1]-t0+(end-s[-1])]
    rt=[(src[i+1]-src[i])/(dst[i+1]-dst[i]) for i in range(1,len(s))]; rep.append((tag,[round(x,2) for x in rt]))
    z=warp(y,np.array(src),np.array(dst)); f=int(.012*SR); z[:f]*=np.linspace(0,1,f); g=int(.09*SR); z[-g:]*=np.linspace(1,0,g)
    z=hp(z,95); a=np.abs(z); return z/np.sqrt(np.mean(z[a>.02*a.max()]**2))*.1, t0
S=(.06,.3)                                 # for words whose stress falls on the second syllable

import sys, importlib.util
RJ='/home/claude/Amenti-Readings/romeo-and-juliet/sound/'
sys.path.insert(0,RJ); import band as B
B.BANK['flute']={k+12:v for k,v in B.bank('Woodwinds/Flute/susvib/*.wav',r'susvib_([A-G]#?\d)_v1').items()}
sp=importlib.util.spec_from_file_location('flam',RJ+'ep12-flamenco.py'); G=importlib.util.module_from_spec(sp); sp.loader.exec_module(G); G.load(sys.argv[1])

V0=16; H1=V0+96; BRK=H1+32; R0=BRK+16; H2=R0+80; TAG=H2+32; END=TAG+12; N=int(((END+8)*BEAT+1)*SR)
lead=np.zeros(N); crowd=np.zeros((N,2))
def st(x,p): return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)
VO=['Iapetus','Leda','Alnilam','Fenrir','Sadachbia','Aoede','Algenib','Umbriel']; PN=[-.85,-.6,-.4,-.2,.2,.4,.6,.85]
def piece(tag,a,b,fo=.05):
    y=librosa.load(W[tag]['p'],sr=SR)[0][int(max(0,a-.03)*SR):int(b*SR)]; y=hp(y,95); y[:200]*=np.linspace(0,1,200); f=int(fo*SR); y[-f:]*=np.linspace(1,0,f)
    q=np.abs(y); return y/np.sqrt(np.mean(y[q>.02*q.max()]**2))*.1
def g(tag,*n):
    for a in W[tag]['w']:
        if any(a[0].lower().startswith(x) for x in n): return a[1]
    raise KeyError((tag,n))
def gl(tag,x): return [a[1] for a in W[tag]['w'] if a[0].lower().startswith(x)][-1]

def spoken(tag,b,stress,a,e):
    """a natural spoken line, untouched: only its first stress is put on beat b"""
    y=librosa.load(W[tag]['p'],sr=SR)[0]; o=onset(y,stress,-.05,.2); a=max(0,a-.06); e=min(len(y)/SR,e+.12)
    z=hp(y[int(a*SR):int(e*SR)],85); z[:300]*=np.linspace(0,1,300); f=int(.06*SR); z[-f:]*=np.linspace(1,0,f)
    q=np.abs(z); put(lead,z/np.sqrt(np.mean(z[q>.03*q.max()]**2))*.1,b*BEAT-(o-a)); ends.append((tag,round(b/4,1),round((b*BEAT-(o-a)+(e-a))/BEAT/4,2)))
ends=[]
T=[('T1/1',.4,.21,4.55),('T1/1',5.1,4.83,8.55),('T2/1',.25,.29,4.46),('T2/1',5.2,4.84,9.6),('T3/2',.5,.23,2.65),('T3/2',3.2,2.94,6.78),
 ('T4/1',.7,.27,4.71),('T4/1',5.4,4.97,9.34),('T5/2',.4,.2,4.3),('T5/2',5.0,4.94,6.95),('T6/3',.25,.27,5.49)]
R=[('R1/2',.4,.19,4.04),('R1/2',5.2,4.63,8.64),('R2/1',.4,.24,3.55),('R2/1',4.0,3.98,6.97),('R3/1',.6,.41,4.1),('R3/1',4.8,4.6,8.6),('R4/1',.9,.25,4.79),('R4/1',5.4,5.28,10.78)]
for i,(t,st_,a,e) in enumerate(T): spoken(t,V0+8*i,st_,a,e)
for i,(t,st_,a,e) in enumerate(R): spoken(t,R0+8*i+(4 if i==7 else 0),st_,a,e)
def piece(tag,a,b,fo=.05):
    y=librosa.load(W[tag]['p'],sr=SR)[0][int(max(0,a-.03)*SR):int(b*SR)]; y=hp(y,95); y[:200]*=np.linspace(0,1,200); f=int(fo*SR); y[-f:]*=np.linspace(1,0,f)
    q=np.abs(y); return y/np.sqrt(np.mean(y[q>.02*q.max()]**2))*.1
KEY={'away':lambda t:[g(t,'walk'),g(t,'in'),g(t,'one'),g(t,'away')],'you':lambda t:[g(t,'plague'),g(t,'me'),gl(t,'plague'),g(t,'you')],
     'down':lambda t:[.1,g(t,'house'),g(t,'capulet'),g(t,'montague')]}
SR_={'away':[None,None,None,(.06,.3)],'you':[None]*4,'down':[(-.05,.25),None,None,None]}
def allsay(k,ltag,b,cg=.4):
    y=librosa.load(W[ltag]['p'],sr=SR)[0]; ks=KEY[k](ltag); o=[onset(y,t,*(q or (-.04,.16))) for t,q in zip(ks,SR_[k])]
    spoken(ltag,b,ks[0],W[ltag].get('seg0',.05 if k=='down' else .2),min(len(y)/SR,W[ltag]['w'][-1][2]+.35))
    bt=[(x-o[0])/BEAT for x in o]                          # the crowd speaks with him, on his own timing
    for i,v in enumerate(VO):
        t='%s-%s/1'%(k,v); z,p=say(t,[(w,q)+(r_ or ()) for w,q,r_ in zip(KEY[k](t),bt,SR_[k])]); put(crowd,st(lp(hp(z,170),4600),PN[i]),p+b*BEAT+rng.uniform(.0,.03),cg)
def chorus(b0,names,nm,away,you):
    for h,(k,l) in enumerate((('away',away),('you',you))):
        for side in (0,1):
            b=b0+16*h+4*side; put(lead,piece(names,*nm[2*h+side]),b*BEAT-.03)
            for i,v in enumerate(VO):
                sg4=W['hey-%s/1'%v]['seg'][:4]; home=(i<4)==(side==0); a,e=sg4[(h+i)%4]
                put(crowd,st(lp(hp(piece('hey-%s/1'%v,a,min(e+.12,a+.62)),170),4600),(-1 if side==0 else 1)*rng.uniform(.3,.9) if home else PN[i]*.5),(b+2)*BEAT-.03+rng.uniform(-.006,.022),.62 if home else .26)
        allsay(k,l,b0+16*h+8)
chorus(H1,'names-Orus/2',[(.26,1.15),(1.42,2.4),(3.14,4.05),(4.37,5.27)],'away-Orus/2','you-Orus/2')
chorus(H2,'names-Puck/2',[(.23,1.0),(1.12,1.95),(2.13,2.94),(3.03,3.8)],'away-Puck/2','you-Puck/1')
allsay('down','down-Puck/1',TAG)
# ── the band: a guitar, a bass drum, a snare; strings and a flute behind ──
VC=['Am','Dm','Am','E']; HC=['Dm','Am','E','Am']
TR={'Am':[57,60,64],'Dm':[57,62,65],'E':[56,59,64]}
HM=[(74,77),(76,72),(71,68),(69,None)]
FAL={'Am':[69,72,71,69],'Dm':[65,69,67,65],'E':[64,68,65,64]}
g1=np.zeros(N,np.float32); g2=np.zeros(N,np.float32); dr=np.zeros(N,np.float32); stg=np.zeros(N,np.float32); fl=np.zeros(N,np.float32)
for i in range(END//4):
    b=4*i; hk=H1<=b<BRK or b>=H2; brk=BRK<=b<R0; still=R0+48<=b<H2
    base=H1 if H1<=b<BRK else H2 if b>=H2 else BRK if brk else R0 if b>=R0 else 0; k=(b-base)//4
    c=(HC if hk else VC)[k%4]
    if still and b>=H2-8: c='E'                             # wait on the E before the last hook
    pat=((0,1,.8),) if still else ((0,1,1.),(1,1,.62),(1.5,0,.4),(2,1,.8),(3,1,.62),(3.5,0,.4))
    for q,dn,v in pat: G.strum(g1,(b+q)*BEAT,c,bool(dn),v*(1. if hk else .85),spread=.022 if still else .010,dur=2.2 if still else (1.0 if q in(0,2) else .5))
    if i>=2 and not still:
        r=1+i%2
        for q in (0,2): B.put(dr,B.perc('BDrumNewhit_v5_rr%d_Sum.wav'%r,0,.8),(b+q)*BEAT,.85)
        for q in (1,3): B.put(dr,B.perc('Snare2-HitSN_v5_rr%d_Sum.wav'%r,0,.5),(b+q)*BEAT,.6)
    if b==H2-4:
        for q in (0,1,2,3): B.put(dr,B.perc('BDrumNewhit_v5_rr1_Sum.wav',0,.8),(b+q)*BEAT,.4+.12*q)
    if i<4 or brk:                                          # the duel's guitar phrase
        G.pick(g2,b*BEAT,G.CH[c][0],.8)
        for j,m in enumerate(FAL[c]): G.pick(g2,(b+.75+j*.75)*BEAT,m+(12 if brk else 0),.75-.05*j)
    lv=.2 if hk else .13 if (V0+48<=b<H1 or R0+16<=b<H2) else .11 if brk else 0
    if lv:
        for m in TR[c]: B.put(stg,B.held('vla_sus',m,4*BEAT*.98,xf=.4),b*BEAT,lv)
    if hk:
        a_,b_=HM[k%4]
        for m,q,d in ([(a_,0,1.95),(b_,2,1.95)] if b_ else [(a_,0,3.8)]):
            B.put(fl,B.held('flute',m+12,d*BEAT,xf=.2),(b+q)*BEAT,.5); B.put(stg,B.held('vln_sus',m,d*BEAT,xf=.2),(b+q)*BEAT,.3)
    elif brk: B.put(fl,B.held('flute',{'Am':76,'Dm':77,'E':71}[c],3.8*BEAT,xf=.3),b*BEAT,.4)
G.strum(g1,END*BEAT,'Am',True,1.,spread=.03); B.put(dr,B.perc('BDrumNewhit_v5_rr1_Sum.wav',0,1.),END*BEAT,.85)
for m in TR['Am']: B.put(stg,B.held('vla_sus',m,5*BEAT,xf=.4),END*BEAT,.2)
def room(x,wet,rt=.7,cut=4500):
    x=x if x.ndim==2 else np.stack([x,x],1); n=int(rt*SR); r=np.random.default_rng(5); ir=r.standard_normal((n,2))*np.exp(-6.9*np.arange(n)/SR/rt)[:,None]; ir=lp(ir,cut); ir/=np.sqrt((ir**2).sum(0))
    o=x.copy()
    for c in (0,1): o[:,c]+=wet*sg.oaconvolve(x[:,c],ir[:,c])[:len(x)]
    for d,g,c in ((.019,.16,0),(.027,.14,1),(.041,.1,0),(.058,.08,1)): k=int(d*SR); o[k:,c]+=x[:-k,c]*g*wet*2
    return o
def comp(x,th=.12,ra=3.):
    e=np.sqrt(np.maximum(lp(x**2,14,1),1e-9)); return x*np.minimum(1,(th/e))**(1-1/ra)

def rmsdb(x,m): 
    a=np.abs(x).max(1) if x.ndim>1 else np.abs(x); return x*(10**(m/20)/np.sqrt(np.mean(x[a>.02*a.max()]**2)))
pan=lambda x,p: np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)*1.414
lead=comp(lead); env=np.sqrt(np.maximum(lp(lead**2,5,1),0)); duck=(1-.28*np.minimum(1,env/.08))[:,None]
A=dict(lead=rmsdb(room(lp(lead,10000),.24,.9),-16),crowd=rmsdb(room(crowd,.5,1.2,3500),-20.5),guitar=rmsdb(room(pan(g1,-.12),.24),-20.5)*duck,pick=rmsdb(room(pan(g2,.3),.28),-24)*duck,
 drums=rmsdb(room(dr,.18,.6),-23)*duck,strings=rmsdb(room(pan(stg,.15),.45,1.5),-26)*duck,flute=rmsdb(room(pan(fl,.35),.45,1.5),-28)*duck)
mix=sum(A.values()); mix=hp(mix,40); mix=np.tanh(mix*1.05)/1.05; mix*=.89/np.abs(mix).max(); f=int(2*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('mix5.wav',mix,SR)
print('lines (bar in, bar out):',ends)
print('length %.1f'%(len(mix)/SR),{k:round(v*BEAT,1) for k,v in dict(tybalt=V0,hook1=H1,brk=BRK,romeo=R0,hook2=H2,tag=TAG).items()})
