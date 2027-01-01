# Song two's Latin choir (Ian, 31 Dec 2026: "a choir chorus … to give the song lift", "a latin choir", "but not so close to the mic", "towards the end").
# A real schola: "Veni sancte spiritus", sung by Membeth (Wikimedia Commons, File:Veni.sancte.spiritus.ogg, public domain). Its keynote is a slightly sharp E flat;
# played 5% slower, the way a tape would be, it is D, whose notes are the notes of the song's A minor. Cut only at their breaths; no stretching, no tuning.
#   A  Veni sancte spiritus, / et emitte caelitus / lucis tuae radium.         (Come, and send from heaven a ray of your light.)
#   O  O lux beatissima, reple cordis intima / tuorum fidelium.                (O most blessed light, fill the inmost heart of those who trust you.)
# Strings (VSCO 2 CE, CC0) hold the chords under them. python3 choir.py VENI.mp3 OUT_DIR
import sys,json,numpy as np,librosa,soundfile as sf,scipy.signal as sg,glob,re
V,O=sys.argv[1:3]; SR=44100; B=60/104; rng=np.random.default_rng(4);
R=2**(-.95/12); x,_=librosa.load(V,sr=SR); x=x.astype(float)
bq=lambda y,f,k,n=2: sg.sosfilt(sg.butter(n,f,k,fs=SR,output='sos'),y,axis=0)
def cut(a,b): y=librosa.resample(x[int(a*SR):int(b*SR)],orig_sr=int(round(SR*R)),target_sr=SR); f=int(.05*SR); y[:f]*=np.linspace(0,1,f); f=int(.25*SR); y[-f:]*=np.linspace(1,0,f); return y
#        id  from   to     first vowel  beat   words
L=[('A1', 3.76, 7.80, 3.98,  0,'Veni sancte Spiritus,'),('A2', 7.78,11.98, 7.98,  8,'et emitte caelitus'),('A3',11.94,18.1,12.03, 16,'lucis tuae radium.'),
   ('O1',63.75,71.82,64.05, 52,'O lux beatissima, reple cordis intima'),('O2',71.78,79.2,71.95, 68,'tuorum fidelium.')]
def ir(sec,dc,lpf,seed):          # a stone church: the walls after 40 ms, then a long dark tail
    r=np.random.default_rng(seed); n=int(sec*SR); h=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR/dc)[:,None]; h[:int(.04*SR)]*=np.linspace(0,1,int(.04*SR))[:,None]; h=bq(bq(h,lpf,'lp'),160,'hp'); return h/np.sqrt((h**2).sum(0))
H=ir(4.2,.85,3600,7)
def church(y,direct):
    w=np.stack([sg.fftconvolve(y[:,c],H[:,c]) for c in (0,1)],1); w[:len(y)]+=y*direct; return w
def place(y):                     # the same singers heard from both sides of the nave: a few ms apart, never in the middle of the room
    p=np.zeros((len(y)+int(.03*SR),2)); p[:len(y),0]+=y; d=int(.019*SR); p[d:d+len(y),1]+=y; p[:len(y),1]+=.35*y; p[d:d+len(y),0]+=.35*y; return p
def even(y):                      # their low notes come up towards the high ones, slowly, as a conductor would ask
    e=np.sqrt(np.maximum(sg.fftconvolve(y**2,np.hanning(int(.9*SR))/np.hanning(int(.9*SR)).sum(),'same'),1e-9)); g=(e/.1)**-.62; return y*np.clip(g,.2,6.)*(e>.004)**1.
out=[]; mono=np.zeros(int(90*B*SR))
gain=10**(-26/20)/.1
for id,a,b,v,bt,t in L:
    y=cut(a,b); y=even(bq(bq(y,95,'hp'),3800,'lp')*.1/np.sqrt(np.mean(x[int(64*SR):int(68*SR)]**2))); an=(v-a)/R; i=int((bt*B)*SR); k=y[int(an*SR):]; mono[i:i+len(k)]+=k[:len(mono)-i]
    w=church(place(y),.42)*gain*(1. if id[0]=='O' else .86); e=np.flatnonzero(np.abs(w).max(1)>.0008)[-1]; w=w[:e]; f=int(.3*SR); w[-f:]*=np.linspace(1,0,f)[:,None]
    sf.write('%s/c-%s.wav'%(O,id),w,SR); out.append(dict(id='c-'+id,word=t,beat=bt,anchor=round(an,4),len=round(len(w)/SR,3)))
# which chord fits each bar best
C=librosa.feature.chroma_cqt(y=mono,sr=SR,hop_length=1024); N=['C','C#','D','D#','E','F','F#','G','G#','A','Bb','B']; T={'Am':(9,0,4),'Dm':(2,5,9),'F':(5,9,0),'C':(0,4,7),'G':(7,11,2),'Em':(4,7,11),'E':(4,8,11)}
for bar in range(20):
    m=C[:,int(bar*4*B*SR/1024):int((bar*4+4)*B*SR/1024)].mean(1); m=m/m.max(); print(bar,[N[i] for i in np.argsort(-m)[:4]],sorted(((round(float(sum(m[list(q)])),2),k) for k,q in T.items()),reverse=True)[:4])
# the strings: one chord a bar, from nothing in the bar before the choir, fuller for 'O lux beatissima', two bars of A minor to end
VS='/tmp/vsco/Strings/'; NT=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11); BK={}
for sec,pat in (('c','Cello Section/susvib/susvib_*_v3_1.wav'),('v','Viola Section/susvib/*_v2_1.wav'),('n','Violin Section/susVib/*_v1.wav')):
    for f in glob.glob(VS+pat): m=re.search(r'_([A-G])(\d)_v',f); m and BK.setdefault(sec,{}).update({12*(int(m[2])+2)+NT[m[1]]:f})
SC={}
def sus(sec,m):
    if (sec,m) not in SC:
        k=min(BK[sec],key=lambda q:abs(q-m)); y,sr=sf.read(BK[sec][k]); y=y.mean(1) if y.ndim>1 else y; y=librosa.resample(y,orig_sr=int(round(sr*2**((m-k)/12))),target_sr=SR); y=y[np.flatnonzero(np.abs(y)>np.abs(y).max()*.05)[0]:]; SC[sec,m]=y/np.sqrt(np.mean(y[SR//2:2*SR]**2))
    return SC[sec,m]
VO={'E':(40,52,59,64,68),'Am':(45,52,60,64,69),'Dm':(38,50,57,65,69),'F':(41,53,60,65,69),'C':(36,52,60,64,67),'G':(43,50,59,62,67)}
CB=['Am','C','Dm','F','Am','F','C','Dm','Am','F','C','E','Am','F','G','Am','F','F','Dm','C','Dm','Am','Am']; st=np.zeros((int((len(CB)*4+8)*B*SR),2)); i=0
while i<len(CB):
    j=i
    while j<len(CB) and CB[j]==CB[i]: j+=1
    d=int(((j-i)*4+.7)*B*SR)
    for q,m in enumerate(VO[CB[i]]):
        y=sus('c' if q<2 else 'v',m); y=np.resize(y[:int(4*SR)],d) if len(y)<d else y[:d].copy(); a,r=int(.35*SR),int(.45*SR); y[:a]*=np.linspace(0,1,a)**.7; y[-r:]*=np.linspace(1,0,r); p_=(-.45,-.2,.05,.3,.5)[q]; s=int(i*4*B*SR); st[s:s+d,0]+=y*np.sqrt((1-p_)/2)*(1.1 if q<2 else .8); st[s:s+d,1]+=y*np.sqrt((1+p_)/2)*(1.1 if q<2 else .8)
    i=j
st=bq(bq(st,70,'hp'),4200,'lp'); w=np.stack([sg.fftconvolve(st[:,c],H[:,c])[:len(st)] for c in (0,1)],1)*.8+st*.5; w*=10**(-25/20)/np.sqrt(np.mean(w[int(60*B*SR):int(80*B*SR)]**2))
w*=10**(np.interp(np.arange(len(w))/SR/B,[0,4,28,46,52,84,88,92,100],[-22,-6,-6,-5,0,0,-12,-45,-80])/20)[:,None]; w=w[:int(100*B*SR)]; sf.write(O+'/c-strings.wav',w,SR); out.insert(0,dict(id='c-strings',word='strings',beat=-4,anchor=0.,len=round(len(w)/SR,3)))
# more strings from bar 66 (Ian copied the strings there, 31 Dec 19:00): violins above the first ones, on the chords of those bars
V2={'Am':(72,76,81),'Dm':(69,74,77),'F':(69,72,77),'C':(67,72,76),'G':(67,74,79),'E':(68,71,76)}; i=7; st=np.zeros((int(76*B*SR),2))
while i<len(CB):
    j=i
    while j<len(CB) and CB[j]==CB[i]: j+=1
    d=int(((j-i)*4+.7)*B*SR)
    for q,m in enumerate(V2[CB[i]]):
        y=sus('n',m); y=np.resize(y[:int(4*SR)],d) if len(y)<d else y[:d].copy(); a,r=int(.4*SR),int(.5*SR); y[:a]*=np.linspace(0,1,a)**.7; y[-r:]*=np.linspace(1,0,r); p_=(-.35,.1,.45)[q]; s=int((i-7)*4*B*SR); y=y[:len(st)-s]; st[s:s+len(y),0]+=y*np.sqrt((1-p_)/2); st[s:s+len(y),1]+=y*np.sqrt((1+p_)/2)
    i=j
st=bq(bq(st,180,'hp'),5000,'lp'); w=np.stack([sg.fftconvolve(st[:,c],H[:,c])[:len(st)] for c in (0,1)],1)*.8+st*.45; w*=10**(-26/20)/np.sqrt(np.mean(w[int(32*B*SR):int(52*B*SR)]**2)); w*=10**(np.interp(np.arange(len(w))/SR/B,[0,6,18,24,56,60,64,72],[-24,-5,-4,0,0,-12,-45,-80])/20)[:,None]; w=w[:int(72*B*SR)]
sf.write(O+'/c-strings-2.wav',w,SR); out.insert(1,dict(id='c-strings-2',word='violins',beat=24,anchor=0.,len=round(len(w)/SR,3))); json.dump(out,open(O+'/choir.json','w')); print(out)
