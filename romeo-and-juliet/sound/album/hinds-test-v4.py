# R&J album · "Heartless Hinds" / Two Houses (words by Ian) · rough test v4 · 28 Dec 2026
# Ian: "let's not think of this as a rap … the drums are too much, break beat and jazzy with the bass guitar, it's not
# necessary. Let's just use a minor chord progression and fit the lyrics to a 4/4 time and simple drum line."
# A minor, 4/4, 112 bpm. Am Dm Am E in the verse, Dm Am E Am in the hook. Guitar strums, bass drum on 1 and 3, snare on 2
# and 4. No bass, no fills, no hats. Strings and flute only behind the hook. Every line is two bars, its rhyme on the same beat.
import json, numpy as np, soundfile as sf, librosa, scipy.signal as sg, glob
SR=44100; BPM=112.; BEAT=60/BPM; W=json.load(open('/home/claude/words.json')); V='/home/claude/vsco/v/'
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
def line(tag,ws,fin,stop=None):
    """stressed words of a take -> even places in two bars: the last one on beat `fin`, the rest scaled and snapped to half beats"""
    k=fin/(ws[-1][0]-ws[0][0]); out=[]; last=-1
    for w in ws:
        b=round(2*(w[0]-ws[0][0])*k)/2; b=max(b,last+.5); last=b; out.append((w[0],b,*w[1:]))
    return tag,out,stop
F2=(.06,.28)
VERSE=[(0,line('s-a/3',[(.50,),(1.06,),(2.24,),(3.12,),(3.40,)],6)),(8,line('s-b/3',[(.38,*F2),(1.54,*F2),(2.08,),(2.94,)],5)),
 (16,line('s-c/2',[(.22,),(1.04,),(1.70,),(2.70,),(3.22,*F2)],6)),(24,line('s-d/1',[(.60,),(1.12,),(1.64,),(2.76,),(3.58,)],6)),
 (32,line('s-e/1',[(.56,),(1.32,),(1.98,),(2.60,)],4)),(40,line('s-f/1',[(.42,),(1.30,),(2.32,*F2),(3.12,),(3.58,)],6)),
 (48,line('s-g/2',[(.60,),(1.74,),(2.60,),(3.80,)],6)),(56,line('s-h/1',[(.46,.08,.3),(1.80,),(2.48,.08,.3),(3.34,)],6)),
 (64,line('s-i/1',[(.56,),(1.50,),(2.84,),(4.08,)],6)),(72,line('s-j/1',[(.25,),(1.62,),(2.18,*F2)],4)),
 (80,line('s-k/1',[(.20,),(1.56,),(2.04,),(3.10,),(3.94,)],6))]
def g(tag,*n):
    for a in W[tag]['w']:
        if any(a[0].lower().startswith(x) for x in n): return a[1]
    raise KeyError((tag,n))
def gl(tag,x): return [a[1] for a in W[tag]['w'] if a[0].lower().startswith(x)][-1]
def hook(tag):
    k=tag.replace('s-','').split('-')[0].split('/')[0]
    if k=='away': return [(g(tag,'walk'),0),(g(tag,'in'),.75),(g(tag,'one'),2.25),(g(tag,'away'),4,.06,.3)]
    if k=='you':  return [(g(tag,'plague'),0),(g(tag,'me'),1),(gl(tag,'plague'),3),(g(tag,'you'),4.25)]
    return [(.2,0,-.05,.2),(g(tag,'house'),1.5),(g(tag,'capulet'),3),(g(tag,'montague'),5)]
OFF=16; HK=OFF+96; TAG=HK+64; END=TAG+8; N=int(((END+8)*BEAT+1)*SR)
lead=np.zeros(N); crowd=np.zeros((N,2))
def st(x,p): return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)
VERSE[7][1][1][1]=(1.80,2.5)
for b0,(tag,an,stop) in VERSE: z,t=say(tag,an,stop); put(lead,z,t+(OFF+b0)*BEAT)
VO=['Iapetus','Leda','Alnilam','Fenrir','Sadachbia','Aoede','Algenib','Umbriel']; PN=[-.85,-.6,-.4,-.2,.2,.4,.6,.85]
def piece(tag,a,b,fo=.05):
    y=librosa.load(W[tag]['p'],sr=SR)[0][int(max(0,a-.03)*SR):int(b*SR)]; y=hp(y,95); y[:200]*=np.linspace(0,1,200); f=int(fo*SR); y[-f:]*=np.linspace(1,0,f)
    q=np.abs(y); return y/np.sqrt(np.mean(y[q>.02*q.max()]**2))*.1
NM={1:[(.23,.92),(1.21,2.1),(2.35,3.05),(3.31,4.2)],2:[(.26,.95),(1.42,2.4),(3.14,3.85),(4.37,5.27)]}
def hey(b,side,j):
    for i,v in enumerate(VO):
        sg4=W['hey-%s/1'%v]['seg'][:4]; home=(i<4)==(side==0)
        a,e=sg4[(j+i)%4]; z=lp(hp(piece('hey-%s/1'%v,a,min(e+.12,a+.62)),170),4800)
        put(crowd,st(z,(-1 if side==0 else 1)*rng.uniform(.3,.9) if home else PN[i]*.5),b*BEAT-.03+rng.uniform(-.006,.022),.7 if home else .3)
def allsay(k,b,tk,g=.42):
    tag={'away':'s-away/%d'%(1 if tk==2 else 3),'you':'s-you/%d'%(2 if tk==2 else 1),'down':'s-down/2'}[k]; z,t=say(tag,hook(tag)); put(lead,z,t+b*BEAT,.95)
    for i,v in enumerate(VO):
        tag='%s-%s/1'%(k,v); z,t=say(tag,hook(tag)); put(crowd,st(lp(hp(z,170),4800),PN[i]),t+b*BEAT+rng.uniform(-.004,.022),g)
for ps in (0,1):
    tk=2-ps
    for h,(k,off) in enumerate((('away',0),('you',16))):
        b=HK+32*ps+off
        for side in (0,1):
            put(lead,piece('names-Orus/%d'%tk,*NM[tk][2*h+side]),(b+4*side)*BEAT-.03); hey(b+4*side+2,side,2*ps+h)
        allsay(k,b+8,tk)
allsay('down',TAG,1)
# ── the band: a guitar, a bass drum, a snare ──
bars=['Am','Dm','Am','E']*7+['Dm','Am','E','Am']*5
g1=np.zeros(N,np.float32); dr=np.zeros(N,np.float32); stg=np.zeros(N,np.float32); fl=np.zeros(N,np.float32)
TR={'Am':[57,60,64],'Dm':[57,62,65],'E':[56,59,64]}
HM=[(74,77),(76,72),(71,68),(69,None)]
for i,c in enumerate(bars):
    b=4*i; hk=b>=HK
    if b>=END: break
    for q,dn,v in ((0,1,1.),(1,1,.62),(1.5,0,.4),(2,1,.8),(3,1,.62),(3.5,0,.4)):
        G.strum(g1,(b+q)*BEAT,c,bool(dn),v*(1. if hk else .85),spread=.010,dur=(1.0 if q in(0,2) else .5))
    if i>=2:
        r=1+i%2
        for q in (0,2): B.put(dr,B.perc('BDrumNewhit_v5_rr%d_Sum.wav'%r,0,.8),(b+q)*BEAT,.85)
        for q in (1,3): B.put(dr,B.perc('Snare2-HitSN_v5_rr%d_Sum.wav'%r,0,.5),(b+q)*BEAT,.6)
    if hk:
        for m in TR[c]: B.put(stg,B.held('vla_sus',m,4*BEAT*.98,xf=.4),b*BEAT,.2)
        a_,b_=HM[i%4]
        for m,q,d in ([(a_,0,1.95),(b_,2,1.95)] if b_ else [(a_,0,3.8)]):
            B.put(fl,B.held('flute',m+12,d*BEAT,xf=.2),(b+q)*BEAT,.5); B.put(stg,B.held('vln_sus',m,d*BEAT,xf=.2),(b+q)*BEAT,.3)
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
lead=comp(lead); env=np.sqrt(np.maximum(lp(lead**2,5,1),0)); duck=(1-.2*np.minimum(1,env/.08))[:,None]
A=dict(lead=rmsdb(room(lp(lead,9500),.24,.9),-17),crowd=rmsdb(room(crowd,.5,1.2,3500),-19.5),guitar=rmsdb(room(pan(g1,-.12),.24),-20.5)*duck,
 drums=rmsdb(room(dr,.18,.6),-22.5)*duck,strings=rmsdb(room(pan(stg,.15),.45,1.5),-26)*duck,flute=rmsdb(room(pan(fl,.35),.45,1.5),-28)*duck)
mix=sum(A.values()); mix=hp(mix,40); mix=np.tanh(mix*1.05)/1.05; mix*=.89/np.abs(mix).max(); f=int(2*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('mix4.wav',mix,SR); bk=sum(v for k,v in A.items() if k not in('lead','crowd')); bk=hp(bk,40); bk*=.8/np.abs(bk).max(); bk[-f:]*=np.linspace(1,0,f)[:,None]; sf.write('back4.wav',bk,SR)
for t,r in rep: 
    if t.startswith('s-'): print(t,r)
for b0,(t,an,_) in VERSE: print(t,[a[1] for a in an],end=' ')
print('\nlength',len(mix)/SR,'verse',OFF*BEAT,'hook',HK*BEAT,'tag',TAG*BEAT)
