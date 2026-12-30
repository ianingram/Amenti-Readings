# the nightingale far off in the garden, for In the Garden's sheet (BigSoundBank 3086-3088, CC0)
import json, subprocess, numpy as np, soundfile as sf, scipy.signal as S
SR=44100; BT=60/92
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
try:
    import noisereduce as nr
except Exception: nr=None
def bird(n,a=0,b=None):
    x=load(f'/tmp/ng/{n}.mp3')[int(a*SR):int(b*SR) if b else None]
    if nr is not None: x=nr.reduce_noise(y=x,sr=SR,stationary=True,prop_decrease=.85)
    x=S.sosfilt(S.butter(4,1400,'hp',fs=SR,output='sos'),x); x=S.sosfilt(S.butter(2,6500,'lp',fs=SR,output='sos'),x)  # far: highs softened
    f=int(.25*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    # garden: a few wall reflections and a short open tail, the direct sound pulled back
    y=np.zeros(len(x)+int(1.6*SR)); y[:len(x)]+=.55*x
    for d,g in ((.031,.28),(.067,.22),(.104,.17),(.158,.12),(.231,.08)): i=int(d*SR); y[i:i+len(x)]+=g*x
    t=np.arange(int(1.4*SR))/SR; ir=np.random.default_rng(3).standard_normal(len(t))*np.exp(-t/.38)*.05
    r=S.fftconvolve(x,ir); y[:len(r)]+=r[:len(y)]
    st=np.stack([y*.78,y*.55],1)  # off to the left of the balcony, in the trees
    return st
band=load('/home/claude/ngb/band.wav'); hr=np.sqrt(np.mean(band[int(5*SR):int(40*SR)]**2))
def level(y,db): return y*(hr*10**(db/20))/np.sqrt(np.mean(y[np.abs(y).max(1)>np.abs(y).max()*.08]**2))
song=json.load(open('song.json')); song['clips']=[c for c in song['clips'] if c['who']!='S']
parts=[np.zeros((SR,2))]; pos=1.0
for cid,beat,(n,a,b),db,name in (('ng-intro',0.5,('3087',0,None),-13,'nightingale'),
                                 ('ng-answer-1',20.5,('3086',0,2.4),-16,'nightingale, answering'),
                                 ('ng-answer-2',36.0,('3088',0,2.6),-16,'nightingale, answering'),
                                 ('ng-end',[x for x in json.load(open('song.json'))['sections'] if x[1]=='End'][0][0]*4+.5,('3088',0,None),-12,'nightingale')):
    y=level(bird(n,a,b),db); song['clips'].append(dict(id=cid,who='S',beat=beat,at=round(pos,4),len=round(len(y)/SR,3),anchor=0.0,words=[[name,0.0]]))
    parts+= [y,np.zeros((int(.5*SR),2))]; pos+=len(y)/SR+.5
v=np.concatenate(parts); print('peak',round(float(np.abs(v).max()),3),'len',round(len(v)/SR,1)); sf.write('/home/claude/ngb/voices.wav',np.clip(v,-.99,.99),SR)
if not any(r=='S' for r in song['roles']): song['roles']['S']=['Sound effect',4]
import time; song['rev']=time.strftime('%Y%m%d%H%M%S')
json.dump(song,open('song.json','w'),indent=1,ensure_ascii=False)
# a preview: the harp with the bird where the sheet puts it
mix=np.stack([band,band],1)[:int(60*SR)].copy() if band.ndim==1 else band
for c in song['clips']:
    if c['who']!='S': continue
    i=int((c["beat"]*BT+0)*SR); y=v[int(c['at']*SR):int((c['at']+c['len'])*SR)]; j=min(len(mix),i+len(y))
    if j>i: mix[i:j]+=y[:j-i]
sf.write('/home/claude/ngb/preview.wav',np.clip(mix,-.99,.99),SR)
