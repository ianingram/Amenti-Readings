# Song two's opening (Ian, 31 Dec 2026: "about 10 seconds of intro for the song and romeo moving about the garden"): four bars with no band.
# Real recordings, BigSoundBank CC0: 1470 crickets, 0426 insects, 2452 a body into the grass, 3216 steps on gravel, 3088 nightingale. All well back from the mic.
# python3 garden.py SFX_DIR OUT_DIR -> g-*.wav, garden.json (id, words, beat, anchor, len)
import sys,json,numpy as np,librosa,soundfile as sf,scipy.signal as sg
X,O=sys.argv[1:3]; SR=44100; B=60/104; rng=np.random.default_rng(6)
ld=lambda n:librosa.load('%s/b%s.mp3'%(X,n),sr=SR)[0].astype(float)
def bp(y,a,b): y=sg.sosfilt(sg.butter(2,a,'hp',fs=SR,output='sos'),y); return sg.sosfilt(sg.butter(2,b,'lp',fs=SR,output='sos'),y)
def lev(y,db): e=np.abs(y); a=e>e.max()*.08; return y*10**(db/20)/np.sqrt(np.mean(y[a]**2))
def pan(y,p): t=(p+1)*np.pi/4; return np.stack([y*np.cos(t),y*np.sin(t)],1)*1.2
def far(y,g=.5,dc=.35):      # open air, a garden wall some way off
    n=int(.9*SR); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR/dc)[:,None]*.02
    for t,a in ((.031,.35),(.057,.28),(.093,.2)): ir[int(t*SR)]+=a
    w=np.stack([sg.fftconvolve(y[:,c],bp(ir[:,c],200,4500)) for c in (0,1)],1); w[:len(y)]+=y*(1-g*.4); return w
out=[]
def put(id,word,beat,y,anchor=0.):
    f=int(.01*SR); y[:f]*=np.linspace(0,1,f)[:,None]; f=int(.08*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; sf.write('%s/%s.wav'%(O,id),y,SR); out.append(dict(id=id,word=word,beat=beat,anchor=round(anchor,4),len=round(len(y)/SR,3)))
# the night, from the first instant to a few bars into the guitar
n=int(36*B*SR); cr=ld('1470'); ins=ld('0426'); L=int(.4*SR)
y=np.stack([lev(bp(cr[SR*5:SR*5+n],1500,6500),-41),lev(bp(cr[SR*47:SR*47+n],1500,6500),-41)],1); i2=lev(bp(ins[SR:],400,7000),-43)[:n]; i2=np.pad(i2,(0,n-len(i2))); y+=np.stack([i2,np.roll(i2,SR)],1)
t=np.arange(n)/SR/B; env=np.interp(t,[0,1.2,8,10,15,18,28,36],[.25,1,1.1,.72,.72,.85,.4,0]); y*=env[:,None]; put('g-night','night garden',0.,y)
z=ld('2452'); put('g-land','over the wall',1.5,far(pan(lev(bp(z,70,1600),-29),-.45)))
# his steps: four, he stops and listens, two more, nearer
s=ld('3216'); e=librosa.onset.onset_detect(y=s,sr=SR,units='time',backtrack=True,delta=.12); e=[q for a,q in zip([-9]+list(e),e) if q-a>.3][1:12]; print('steps',[round(float(q),2) for q in e])
bt=[3.5,4.45,5.35,6.3,7.9,8.7]; w=np.zeros((int(7*B*SR),2))
for k,b in enumerate(bt):
    a=int(e[k]*SR); q=s[a:a+int(.36*SR)].copy(); q*=np.concatenate([np.ones(len(q)//2),np.linspace(1,0,len(q)-len(q)//2)]); q=pan(lev(bp(q,140,2600),-34+k*.7+rng.uniform(-1,1)),-.45+.09*k); i=int((b-3.5)*B*SR); w[i:i+len(q)]+=q
put('g-steps','he moves through the garden',3.5,far(w[:int((8.7-3.5)*B*SR)+int(.45*SR)]))
z=ld('3088'); put('g-bird','nightingale',5.,far(pan(lev(bp(z[int(.6*SR):int(6.4*SR)],900,6000),-41),.6),.8,.5))
json.dump(out,open(O+'/garden.json','w')); print(out)
