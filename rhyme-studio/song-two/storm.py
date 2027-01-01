# Song two's opening (Ian, 31 Dec 2026: "lets start with some rain sound and thunder. to set the mood. start also with a guitar solo 12 string").
# Rain and thunder: BigSoundBank CC0 (1019, 1289) and the band's own thunder (fakebook/fx.py). The 12-string: FreePats' FSS steel-string guitar
# (Gary Campion / FlameStudios; GPL 3 with the exception that lets music made with it be used freely), a real recording of every note; each course
# is two strings, the four low ones with their octave, the two high ones in unison, a few cents and a few milliseconds apart.
# python3 storm.py OUT_DIR STEEL_SAMPLES_DIR -> s-*.wav, storm.json (id, words, beat, anchor, len)
import sys; OUT,ST=sys.argv[1:3]; sys.argv=['x',OUT]
p=open('/home/claude/amenti-readings/rhyme-studio/fakebook/sprites.py').read(); exec(p[:p.index("draw('draw-a'")])
import json,os,librosa,scipy.signal as sg
BEAT=60/104; res=[]; rng=np.random.default_rng(12)
def out(id,word,beat,y,anchor=0.):
    e=np.abs(y).max(1); y=y[:np.flatnonzero(e>.0008)[-1]].copy(); f=int(.1*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; sf.write('%s/%s.wav'%(OUT,id),y,SR); res.append(dict(id=id,word=word,beat=beat,anchor=round(anchor,4),len=round(len(y)/SR,3)))
# rain: there from the first instant, thinner once the band plays, gone under Juliet's second line
n=int(58*BEAT*SR); a=src('b1019',10.,10.+n/SR+.1)[:n]; d=src('b1289',6.,6.+n/SR+.1)[:n]; print('rain',n,len(a),len(d))
fit=lambda x:np.resize(x,n); a=fit(a); d=fit(d)
y=lp(hp(np.stack([a,np.roll(a,int(.61*SR))],1),220),6500); q=np.stack([np.roll(d,int(.37*SR)),d],1); y=y/np.sqrt(np.mean(y**2))+.55*np.clip(lp(hp(q,300),6000)/np.sqrt(np.mean(q**2)),-5,5)
y*=10**(-28.5/20)/np.sqrt(np.mean(y**2)); t=np.arange(n)/SR/BEAT; y*=10**(np.interp(t,[0,1,3,6,8,12,24,40,50,58],[-60,-26,-9,0,0,-3,-5,-9,-14,-40])/20)[:,None]; out('s-rain','rain',0.,y)      # up out of silence over about 3 s
x=src('thunder-far'); z=level(far(lp(x,2500),-.4,.3,1.8,3000),-19.5,.5); z*=10**(np.interp(np.arange(len(z))/SR,[0,3.6,5.5,9],[0,0,-10,-24])/20)[:,None]; out('s-thunder-1','thunder far off',16.,z,pk(x[:4*SR]))
z,l=burst(-15.5,[(0,-50),(.9,-40),(1.2,0),(2.0,-2),(3.0,-9),(5,-15),(8,-24),(12,-60)],.7)      # out of the way of the guitar's first notes
# out('s-thunder-2','thunder',5.5,z,l)      # a nearer roll in bar 2: left out by mistake since 31 Dec 02:19; Ian has worked on the opening without it, so ask him first
x=src('thunder-far'); z=level(far(lp(x,1500),.45,.3,1.8,2200),-26,.5); out('s-thunder-3','thunder, further away',33.,z,pk(x[:4*SR]))
# the 12-string
C={}
def s(m,cents):
    cents-=6 if m<76 else 12      # the recordings sit this much sharp of the band's guitar
    k=(m,cents)
    if k not in C:
        f=next(f for f in ('%s/HV_%d.wav'%(ST,m),'%s/MV_%d.wav'%(ST,m)) if os.path.exists(f)); y,sr=sf.read(f); y=y.mean(1) if y.ndim>1 else y; y=librosa.resample(y,orig_sr=int(round(sr*2**(cents/1200)*100)),target_sr=SR*100); i=int(np.argmax(np.abs(y)>np.abs(y).max()*.06)); y=y[max(0,i-60):]; C[k]=y/np.sqrt(np.mean(y[:int(.4*SR)]**2))*.1
    return C[k].copy()
def ring(y,d):
    if d is None: return y
    k=int(d*SR); r=int(.16*SR); y=y[:k+r]; y[-min(r,len(y)):]*=np.linspace(1,0,min(r,len(y)))**1.5; return y
def course(b,t,m,v,d):
    pr=[(m,-2,0,1.),(m+12,4,.007,.62)] if m<59 else [(m,-3,0,1.),(m+1,-94,.009,.8)] if m<84 else [(m,-3,0,1.),(m-1,107,.009,.8)]   # the second string of a pair is another recording, so the two beat against each other like real strings
    for k,c,dl,g in pr:
        z=ring(s(k,c),d)*v*g; i=int((t+dl+rng.uniform(0,.003))*SR); z=z[:len(b)-i]; p_=(-.18 if dl==0 else .22)+(m-62)*.006; b[i:i+len(z),0]+=z*np.sqrt((1-p_)/2)*1.2; b[i:i+len(z),1]+=z*np.sqrt((1+p_)/2)*1.2
arp=lambda b,ns,v=.6,st=.5,d=2.4:[(b+i*st,[m] if isinstance(m,int) else m,d,v*(1.15 if i==0 else 1)) for i,m in enumerate(ns)]
r16=lambda b,ns,v=.75:[(b+i*.25,[m],.55,v*(1.12 if i%4==0 else 1)) for i,m in enumerate(ns)]
N=arp(8,[[45,52],57,60,64,69,72],.62)+[(11,[76],2.2,.95),(11.5,[74],.9,.7)]+\
  [(12,[50,74],3.,.85)]+arp(12.5,[57,62,65],.55)+[(14,[77],1.6,.95),(14.5,[76],.9,.68),(15,[74],1.1,.75),(15.5,[69],.9,.62)]+\
  [(16,[45,76],3.,.92)]+arp(16.5,[52,57,60],.55)+[(18,[72],1.4,.82),(18.5,[71],.9,.66),(19,[69],1.4,.78),(19.5,[64],1.,.6)]+\
  [(20,[40,71],3.4,.92)]+arp(20.5,[47,52,56],.58)+[(22,[68],1.,.75),(22.5,[71],1.,.8),(23,[76],1.2,.95),(23.5,[74],.8,.75)]+\
  [(24,[45,64,69,76,81],2.6,1.),(25,[79],.8,.82),(25.5,[76],.8,.74),(26,[72],.7,.78),(26.5,[74],.4,.7),(26.75,[76],.4,.74),(27,[72],.8,.76),(27.5,[69],.8,.66)]+\
  [(28,[50,69,74,77],2.6,1.),(29,[81],1.,.95),(29.5,[79],.7,.78),(30,[77],.5,.8),(30.25,[76],.4,.7),(30.5,[74],.7,.72),(31,[77],.8,.86),(31.5,[74],.8,.72)]+\
  [(32,[45,64,72,76],2.6,1.)]+r16(33,(84,81,79,76,81,79,76,74,79,76,74,72),.8)+\
  [(36,[40,59,64,68,76],2.8,1.)]+r16(37,(64,68,71,74,76,74,71,68),.74)+[(39,[71],.8,.78),(39.5,[68],.8,.7),(40,[45,57,64,69],3.4,.5)]
b=np.zeros((int((40-8+9)*BEAT*SR),2)); t0=.05
for bt,ms,d,v in N:
    for k,m in enumerate(sorted(ms)): course(b,t0+(bt-8)*BEAT+k*.016+(0 if bt%1==0 else rng.uniform(-.01,.01)),m,v*rng.uniform(.94,1.05)*(1. if m==max(ms) else .68),d*BEAT)
w=np.stack([room(b[:,c].copy(),.0,.1) if False else b[:,c] for c in (0,1)],1); w=hp(room(w,.22,1.5,5200),85) if False else w
w=hp(globals()['room'](w,.22,1.5,5200),85); w*=10**(-15.5/20)/np.sqrt(np.convolve(w.mean(1)**2,np.ones(5292)/5292,'same').max()); print('12-string peak',round(float(np.abs(w).max()),2)); out('s-12string','12-string solo',8.,w,t0)
# the same 12-string closes the song after Juliet's last words (Ian, 31 Dec 20:41: "a slow flourish with the guitar at the end"): down the A minor pentatonic, slowing, then one slowly rolled A minor
F0=324; F=[(324,[57,76],5.,.85,.03),(325,[74],3.2,.64,0),(326,[72],3.2,.62,0),(327.25,[69],3.8,.66,0),(328.75,[67],3.8,.58,0),(330.5,[64],4.5,.6,0),(333,[45,52,57,60,64,69],14.,.72,.11)]
b=np.zeros((int(30*BEAT*SR),2))
for bt,ms,d,v,rl in F:
    for k,m in enumerate(ms): course(b,t0+(bt-F0)*BEAT+k*rl,m,v*rng.uniform(.95,1.04)*(1. if m==max(ms) else .74),d*BEAT)
w=hp(globals()['room'](b,.26,1.9,4600),85); w*=10**(-18.5/20)/np.sqrt(np.convolve(w.mean(1)**2,np.ones(5292)/5292,'same').max()); out('s-flourish','slow 12-string flourish',float(F0),w,t0)
json.dump(res,open(OUT+'/storm.json','w')); print(res)
