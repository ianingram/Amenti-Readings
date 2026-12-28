# R&J album · 1 "Heartless Hinds" (words by Ian) · rough test v3 · 28 Dec 2026
# Ian: "I don't like the jazzy beat. Let's use a chord progression to drive this like in Star-Crossed Love, guitars and drums
# keeping time, flutes and strings backing them up … we are trying too hard" · "minor key since this is a duel song … bring in
# the score from the duel to help us".
# A minor, straight 4/4, 120 bpm. Intro: the III.1 falseta, a sword drawn. Verse: the duel's Andalusian descent Am G F E.
# Hook: the Star-Crossed progression F G Am Am F G E Am. Spanish guitar: FreePats (CC0) through ep12-flamenco.py; drums,
# strings, flute: VSCO 2 CE (CC0) through band.py. One line of the rap to two bars, near its natural speed; no pitch change.
import json, numpy as np, soundfile as sf, librosa, scipy.signal as sg, glob
SR=44100; BPM=120.; BEAT=60/BPM; W=json.load(open('/home/claude/words.json')); V='/home/claude/vsco/v/'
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
VERSE=[('a/1',0,[(.48,0),(.80,.6),(2.44,4),(3.36,5.5),(3.64,6)]),
 ('b/1',8,[(.38,0,.06,.25),(1.56,2.5,.06,.25),(2.22,3.5),(3.10,5)]),
 ('c/1',16,[(.22,0),(1.04,1.5),(1.88,3),(2.82,5),(3.36,6,.06,.25)]),
 ('d/2',24,[(.56,0),(1.06,1),(1.70,2),(2.56,4),(3.26,5.5)]),
 ('v3/2',32,[(.54,0),(1.32,1.5),(1.80,2.5),(2.40,3.75)]),
 ('v4/1',40,[(.36,0),(.92,1),(2.14,3,*S),(3.10,5),(3.66,6)]),
 ('g/2',48,[(.42,0),(1.60,2.5),(2.50,4),(3.40,6)]),
 ('h/2',56,[(.48,0,.08,.3),(1.86,2.5),(2.66,4.5,.08,.3),(3.52,6)]),
 ('v7/2',64,[(.40,0),(.94,1),(1.96,3),(2.80,5)]),
 ('v8/1',72,[(1.18,2),(1.92,3.5,.08,.35)],2.44),
 ('k/1',80,[(.20,0),(1.26,2),(1.68,3),(2.54,5),(3.30,6.5)])]
def g(tag,*n):
    for a in W[tag]['w']:
        if any(a[0].lower().startswith(x) for x in n): return a[1]
    raise KeyError((tag,n))
def gl(tag,x): return [a[1] for a in W[tag]['w'] if a[0].lower().startswith(x)][-1]
def hook(tag):
    k=tag.split('-')[0]
    if k=='away': return [(g(tag,'walk'),0),(g(tag,'in'),.75),(g(tag,'one'),2.25),(g(tag,'away'),4,.06,.3)]
    if k=='you':  return [(g(tag,'plague'),0),(g(tag,'me'),1),(gl(tag,'plague'),3),(g(tag,'you'),4.25)]
    return [(.2,0,-.05,.2),(g(tag,'house'),1.5),(g(tag,'capulet'),3),(g(tag,'montague'),5)]
OFF=16; HK=OFF+96; TAG=HK+64; END=TAG+8; N=int(((END+8)*BEAT+1)*SR)
lead=np.zeros(N); crowd=np.zeros((N,2))
def st(x,p): return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)
for v in VERSE: z,t=say(v[0],v[2],*v[3:]); put(lead,z,t+(OFF+v[1])*BEAT)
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
    tag='%s-Orus/%d'%(k,tk); z,t=say(tag,hook(tag)); put(lead,z,t+b*BEAT,.95)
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
# ── the band ──
TR={'Am':(33,[57,60,64]),'G':(31,[55,59,62]),'F':(29,[57,60,65]),'E':(28,[56,59,64])}
CHS=[(0,c) for c in ('Am','G','F','E')]
bars=['Am','G','F','E']*7+['F','G','Am','Am','F','G','E','Am']*2        # 4 intro, 24 verse, 16 hook
g1=np.zeros(N,np.float32); g2=np.zeros(N,np.float32); dr=np.zeros(N,np.float32); stg=np.zeros(N,np.float32); fl=np.zeros(N,np.float32); lo=np.zeros(N,np.float32)
FAL={'Am':[69,72,71,69],'G':[67,71,69,67],'F':[65,69,67,65],'E':[64,68,65,64]}
for i in range(4):                                        # the duel's falseta, in time
    c=bars[i]; t=i*4*BEAT; G.pick(g2,t,G.CH[c][0],.9)
    for j,m in enumerate(FAL[c]): G.pick(g2,t+(.75+j*.75)*BEAT,m,.8-.05*j)
    if i==3: G.rasg(g1,(15.5)*BEAT-.13,'E',.7,mute=.35)
def strums(b,c,hk):
    pat=((0,1,1.),(1,1,.6),(1.5,0,.45),(2,1,.85),(2.5,0,.45),(3,1,.65),(3.5,0,.5))
    for q,dn,v in pat:
        if q==0 and hk: G.rasg(g1,(b+q)*BEAT-.13,c,.9)
        else: G.strum(g1,(b+q)*BEAT,c,bool(dn),v*(.95 if hk else .8),spread=.009,dur=.9 if q in(0,2) else .45)
def kit(b,hk,fill=False):
    P=lambda n,q,g,s=0,d=.6: B.put(dr,B.perc(n,s,d),(b+q)*BEAT,g)
    r=1+int(b//4)%2
    for q in ((0,2) if not hk else (0,2,2.5)): P('BDrumNewhit_v5_rr%d_Sum.wav'%r,q,.85,0,.9)
    P('Snare2-HitSN_v5_rr%d_Sum.wav'%r,1,.62)
    if not fill: P('Snare2-HitSN_v5_rr%d_Sum.wav'%(3-r),3,.62)
    else:
        for i in range(8): P('Snare2-HitSN_v%d_rr%d_Sum.wav'%((3,3,5,5,5,7,7,7)[i],1+i%2),2+i*.25,.30+.05*i)
    for i in range(8): P('Tamb1-Hit_v1_rr%d_Sum.wav'%(1+i%2),i*.5,.13 if i%2 else .2,0,.25)
    if hk:
        for q in (0,2): P('Tumba-HitN_v3_rr%d_Sum.wav'%r,q,.4,-3,.5)
def sub(b,m,d,g=1.):
    n=int(d*BEAT*SR); t=np.arange(n)/SR; f=440*2**((m+12-69)/12); x=(np.sin(2*np.pi*f/2*t)*.7+np.sin(2*np.pi*f*t)*.35)*np.minimum(1,t/.008)*np.exp(-t/.7); x[-600:]*=np.linspace(1,0,600); B.put(lo,x.astype(np.float32),b*BEAT,g)
HM=[(69,72),(71,74),(76,None),(72,69),(69,72),(74,71),(68,71),(69,None)]
VF={'Am':72,'G':71,'F':69,'E':68}
for i,c in enumerate(bars):
    b=4*i; hk=b>=HK; r,tr=TR[c]; vb=(b-OFF)//4
    if i>=4:
        strums(b,c,hk); kit(b,hk,fill=b in (OFF+44,HK-4,HK+28,TAG-4))
        G.pick(g2,b*BEAT,r+12,.8); G.pick(g2,(b+2)*BEAT,r+12,.6)
        sub(b,r,1.9); sub(b+2,r,1.8,.85)
        B.put(lo,B.held('vc_sus',r+12,4*BEAT*.98,xf=.35),b*BEAT,.5)
    # the strings hold the chord; softer at the start, fuller from the second half of the verse
    lv=.10 if i<4 else (.16 if vb<8 else .22) if not hk else .26
    for m in tr: B.put(stg,B.held('vla_sus',m,4*BEAT*.98,xf=.4),b*BEAT,lv)
    if vb>=8 or hk: B.put(stg,B.held('vln_sus',tr[1]+12,4*BEAT*.98,xf=.4),b*BEAT,lv*.8)
    # the flute: one long note a bar over the descent, the falseta's turn as an answer; the tune in the hook
    if hk:
        a_,b_=HM[((b-HK)//4)%8]
        for m,q,d in ([(a_,0,1.9),(b_,2,1.9)] if b_ else [(a_,0,3.7)]):
            B.put(fl,B.held('flute',m+12,d*BEAT,xf=.2),(b+q)*BEAT,.5); B.put(stg,B.held('vln_sus',m,d*BEAT,xf=.2),(b+q)*BEAT,.34)
    elif vb>=4: B.put(fl,B.held('flute',VF[c]+12,3.8*BEAT,xf=.3),b*BEAT,.34)
for j,m in enumerate((76,77,76,74,72,71,72,74)): B.put(fl,B.held('flute',m+12,.48*BEAT,xf=.05),(HK-8+j*.5)*BEAT,.5)   # the run up to the hook
for j,m in enumerate((76,77,80,83)): B.put(fl,B.held('flute',m+12,.95*BEAT,xf=.1),(HK-4+j)*BEAT,.5)
for q,c in ((0,'F'),(1.5,'F'),(3,'G'),(5,'E')):             # stop time under "Down with the house…"
    b=TAG+q; G.rasg(g1,b*BEAT-.13,c,1.,mute=.5); B.put(dr,B.perc('BDrumNewhit_v7_rr1_Sum.wav',0,.9),b*BEAT,.95); B.put(dr,B.perc('Snare2-HitSN_v7_rr1_Sum.wav',0,.5),b*BEAT,.6); sub(b,TR[c][0],1.2)
for i in range(6): B.put(dr,B.perc('Snare2-HitSN_v5_rr%d_Sum.wav'%(1+i%2),0,.4),(END-1.5+i*.25)*BEAT,.25+.07*i)
G.rasg(g1,END*BEAT-.13,'Am',1.1); B.put(dr,B.perc('BDrumNewhit_v7_rr2_Sum.wav',0,1.2),END*BEAT,1.); B.put(dr,B.perc('Snare2-HitSN_v7_rr2_Sum.wav',0,.5),END*BEAT,.6); sub(END,33,5)
for m in TR['Am'][1]+[72]: B.put(stg,B.held('vla_sus' if m<70 else 'vln_sus',m,5*BEAT,xf=.4),END*BEAT,.2)
draw=librosa.load('/tmp/fpg/draw.mp3',sr=SR)[0]; draw=lp(draw[:int(1.1*SR)],8000); draw/=np.abs(draw).max(); q=int(.3*SR); draw[-q:]*=np.linspace(1,0,q); fx=np.zeros(N); put(fx,draw,11.6*BEAT,.1)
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
A=dict(lead=rmsdb(room(lp(lead,9500),.2),-17.5),crowd=rmsdb(room(crowd,.5,1.2,3500),-18.5),
 guitar=rmsdb(room(pan(g1,-.35),.22),-21.5)*duck,pick=rmsdb(room(pan(g2,.35),.25),-25)*duck,drums=rmsdb(room(dr,.16,.6),-21)*duck,
 strings=rmsdb(room(pan(stg,.12),.45,1.5),-25.5)*duck,flute=rmsdb(room(pan(fl,.4),.45,1.5),-27)*duck,low=rmsdb(np.stack([lo,lo],1),-23.5),fx=room(fx,.4,1.))
mix=sum(A.values()); mix=hp(mix,32); mix=np.tanh(mix*1.1)/1.1; mix*=.89/np.abs(mix).max(); f=int(2*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('mix3.wav',mix,SR); band=sum(v for k,v in A.items() if k not in('lead','crowd')); sf.write('band3.wav',band*.8/np.abs(band).max(),SR)
bad=[(t,x) for t,r in rep for x in r if not .7<x<1.45]; print('stretches outside .7-1.45:',bad); print('length',len(mix)/SR,'verse',OFF*BEAT,'hook',HK*BEAT,'tag',TAG*BEAT)
