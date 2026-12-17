import numpy as np, librosa, soundfile as sf, subprocess
from scipy.signal import fftconvolve, butter, sosfilt
SR=44100; BT=60/112
def load(f): y,_=librosa.load(f,sr=SR,mono=True); return y.astype(np.float64)
def ir(rt,bright,seed):
  r=np.random.default_rng(seed); n=int(rt*1.3*SR); t=np.arange(n)/SR
  x=r.standard_normal(n)*np.exp(-6.91*t/rt)
  x=sosfilt(butter(2,bright,'low',fs=SR,output='sos'),x); x=sosfilt(butter(2,180,'high',fs=SR,output='sos'),x)
  for d,g in [(0.019,0.5),(0.041,0.35),(0.067,0.28),(0.103,0.2)]: x[int(d*SR)]+=g*np.abs(x).max()*3
  x[:int(0.012*SR)]=0; return x/np.sqrt((x**2).sum())
ROOMS={'piazza':ir(2.2,7000,41),'vault':ir(4.2,4500,42)}
def rate(y,r): return librosa.resample(y,orig_sr=SR,target_sr=int(SR/r)) if r!=1 else y
def trim(y,th=0.01):
  e=np.abs(y); i=np.where(e>e.max()*th)[0]; return y[max(0,i[0]-200):i[-1]+400]
# ── the key sound: the two real draws, dry; their scrape = blade sliding on blade
drawA=trim(load('449552.mp3')); drawB=trim(load('577619.mp3'))
def scrape(dur,seed):
  r=np.random.default_rng(seed); src=drawA if r.random()<0.5 else drawB
  n=min(len(src),int(dur*SR)); s=r.integers(0,max(1,len(src)-n)); x=src[s:s+n].copy()
  x=rate(x,r.uniform(0.92,1.08)); f=int(0.015*SR); x[:f]*=np.linspace(0,1,f); x[-f*3:]*=np.linspace(1,0,f*3); return x
# ── strikes we have (already in the piazza; used as they are, varied in pitch and weight)
from scipy.signal import iirnotch, filtfilt
RING={'clash':[446,586,892,1172],'parry':[1393,3848,2786],'beat':[521,1436,1042]}
def unbell(y,k,keep=0.06,tau=0.035):
  # keep the impact, choke the ring (Ian, 16 Dec 2026: the clashes sounded like bells)
  i=int(np.argmax(np.abs(y))); y=y[max(0,i-int(0.004*SR)):].copy(); n=len(y); t=np.arange(n)/SR
  env=np.where(t<keep,1.0,np.exp(-(t-keep)/tau)); y=y*env
  for f in RING[k]:
    b,a=iirnotch(f,6,SR); y=filtfilt(b,a,y)
  return y[:int((keep+8*tau)*SR)]
STR={k:unbell(trim(load(f'door-sword-{k}.mp3'),0.002),k) for k in ('clash','parry','beat')}
def strike(kind,seed,g=1.0):
  r=np.random.default_rng(seed); return rate(STR[kind],r.uniform(0.94,1.06))*g*r.uniform(0.85,1.0)
# ── air: slow wide whips and fast close ones, from the swish recordings we have
AIR=[trim(load('src/bsb0128.mp3')),trim(load('door-sword-swish.mp3'),0.02)]
def whip(kind,seed):
  r=np.random.default_rng(seed); x=AIR[r.integers(0,2)]
  if kind=='slow':   # a wide swing a pace or two off: slower, darker, softer
    x=rate(x,r.uniform(0.62,0.75)); x=sosfilt(butter(2,3500,'low',fs=SR,output='sos'),x)*0.55
  else:              # past the ear: quick, bright, near
    x=rate(x,r.uniform(1.15,1.35)); x=sosfilt(butter(2,900,'high',fs=SR,output='sos'),x)*1.0
  f=int(0.01*SR); x[:f]*=np.linspace(0,1,f); x[-f*2:]*=np.linspace(1,0,f*2); return x
def fight(moves,room='piazza',seed=10,wet=0.55):
  r=np.random.default_rng(seed); lead=max(0,-min(m[0] for m in moves))*BT
  L=int((max(m[0] for m in moves)*BT+lead+5)*SR); dry=np.zeros(L); wetbus=np.zeros(L); hit=np.zeros(L)
  for i,(b,kind,a) in enumerate(moves):
    t=int((b*BT+lead+r.normal(0,0.012))*SR); t=max(0,t); s=seed+7*i
    if kind in('clash','parry','beat'): x,bus=strike(kind,s,a.get('g',1)),dry
    elif kind=='scrape': x,bus=scrape(a.get('dur',0.6),s)*a.get('g',0.9),dry
    elif kind=='slow': x,bus=whip('slow',s),dry
    elif kind=='fast': x,bus=whip('fast',s),wetbus     # close: little room
    elif kind=='thrust': x=np.concatenate([whip('fast',s),np.zeros(int(0.06*SR))]); x[-1]=0; bus=wetbus
    n=min(len(x),L-t); bus[t:t+n]+=x[:n]
  H=ROOMS[room]; rv=fftconvolve(dry,H)[:L]; rv*=np.sqrt((dry**2).sum()/((rv**2).sum()+1e-12))
  rv2=fftconvolve(wetbus,H)[:L]; rv2*=np.sqrt((wetbus**2).sum()/((rv2**2).sum()+1e-12))
  out=hit + 0.78*dry+wet*rv + wetbus + 0.15*rv2
  e=np.abs(out); end=np.where(e>e.max()*0.002)[0][-1]+int(0.2*SR); out=out[:end]
  return out/np.abs(out).max()*10**(-3/20)
def write(y,name):
  sf.write(f'out/{name}.wav',y,SR); subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/{name}.wav','-ac','1','-c:a','libmp3lame','-b:a','160k',f'out/{name}.mp3']); print(name,round(len(y)/SR,2),'s')
# ── the choreography of October, the steel now real: parry/beat/clash strikes; wring → the draw's scrape; swish → slow or fast air
merc=[(-1.5,'slow',{}),(-0.6,'fast',{}),(0,'parry',{}),(0.5,'parry',{}),(1,'beat',{}),(1.6,'slow',{}),(2,'parry',{}),(2.25,'parry',{}),(2.5,'parry',{}),
      (2.75,'fast',{}),(3,'clash',{}),(3.2,'scrape',{'dur':0.9}),(4.5,'scrape',{'dur':1.0,'g':1.0}),(5.6,'slow',{}),(6.5,'parry',{}),(7,'beat',{}),(7.5,'parry',{}),
      (7.75,'fast',{}),(8,'clash',{}),(8.8,'slow',{}),(9.5,'parry',{'g':0.5}),(9.75,'fast',{}),(10,'thrust',{})]
romeo=[(-0.9,'slow',{}),(-0.35,'fast',{}),(0,'clash',{}),(0.6,'fast',{}),(1,'clash',{'g':0.95}),(1.5,'slow',{}),(2,'beat',{}),(2.25,'fast',{}),(2.5,'clash',{}),
       (2.7,'scrape',{'dur':0.8}),(3.5,'scrape',{'dur':1.1,'g':1.0}),(4.6,'fast',{}),(5,'clash',{}),(5.5,'beat',{}),(5.7,'fast',{}),(6,'clash',{}),(6.2,'scrape',{'dur':0.5}),
       (7.2,'fast',{}),(7.5,'thrust',{})]
paris=[(-0.8,'slow',{}),(0,'beat',{}),(0.5,'parry',{}),(0.8,'fast',{}),(1,'clash',{}),(1.3,'scrape',{'dur':0.7}),(2.5,'scrape',{'dur':1.0}),(3.4,'slow',{}),
       (4.1,'fast',{}),(4.5,'clash',{}),(5.7,'fast',{}),(6,'thrust',{})]
write(fight(merc,'piazza',10),'fight-mercutio-v3')
write(fight(romeo,'piazza',20),'fight-romeo-tybalt-v3')
write(fight(paris,'vault',30,wet=0.7),'fight-paris-v3')
