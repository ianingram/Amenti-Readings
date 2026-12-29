# the sound effects of Heartless Hinds (Ian, 28 Dec 2026): real sword draws, blades through the air, the storm bursting before
# Romeo and again on "let the storm in", light rain, tolling bells after "that's a kill" and at the end. Run inside stems.py.
import librosa as _lb
FXD='/home/claude/sfx/'
def src(f,a=0,b=None): return _lb.load(FXD+f+'.mp3',sr=SR,offset=a,duration=None if b is None else b-a)[0].astype(float)
def pan(x,p): return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)*1.414
def far(x,p,wetq,rt,cut): return hp(room(pan(x,p),wetq,rt,cut),45)
def level(y,db,win=.12):
    m=y.mean(1)**2; k=int(win*SR); c=np.cumsum(np.r_[0,m]); return y*10**(db/20)/np.sqrt((c[k:]-c[:-k]).max()/k)
def fx(id,beat,label,y,peak): add('fx-'+id,'S',beat,[(label,peak)],y,peak)
def pk(x): return int(np.argmax(np.convolve(np.abs(x),np.ones(441)/441,'same')))/SR
pad=lambda x,s: np.r_[x,np.zeros(int(s*SR))]
def draw(id,f,b,p,db=-19):
    x=lp(hp(src(f),250),8500); fx(id,b,'sword drawn',level(far(pad(x,1.2),p,.4,1.3,5500),db),pk(x))
def slash(id,f,b,p,db=-19,rate=1.):
    x=src(f); x=_lb.resample(x,orig_sr=int(SR*rate),target_sr=SR) if rate!=1 else x
    x=lp(hp(x,180),7500); fx(id,b,'blade',level(far(pad(x,.9),p,.35,1.,5000),db),pk(x))
draw('draw-1','rj-sword-draw-a-v1',19.5,-.35,-20)
for k,(b,f,p,db,r) in enumerate([(23.4,'b1795',-.5,-18,1.),(23.95,'b0128',.4,-18,1.),(47.55,'b1796',.45,-18,1.05),(51.65,'b0128',-.4,-17.5,.92),(79.,'b1797',.35,-18,1.),(87.,'b1795',-.35,-18,1.08),(95.6,'b1796',.3,-18,1.05)]): slash('blade-%d'%(k+1),f,b,p,db,r)
def env(n,pts):
    t=np.arange(n)/SR; return 10**(np.interp(t,[a for a,_ in pts],[d for _,d in pts])/20)[:,None]
# far off first, then it breaks over the square just before Romeo speaks
x=src('thunder-far'); y=far(lp(x,2500),-.4,.3,1.8,3000); fx('thunder-far',148.,'thunder far off',level(y,-20.5,.5),pk(x[:4*SR]))
def burst(db,pts,crack):
    a=src('thunder'); b=src('thunder-crash'); pa=pk(a[:2*SR]); pb=1.1; n=int(12*SR); y=np.zeros((n,2)); lead_=1.3
    for s,t,g,p,cut in ((a,lead_-pa,crack,.25,7000),(b,lead_-pb+.12,1.,-.1,4000)):
        z=level(pan(lp(s,cut),p),0,.3)*g; i=int(t*SR); i0=max(0,-i); i=max(0,i); z=z[i0:]; m=min(len(z),n-i); y[i:i+m]+=z[:m]
    y=hp(room(y,.25,1.8,5000),38); y=level(y,db,.3)*env(len(y),pts); return .55*np.tanh(y/.55),lead_
y,l=burst(-13,[(0,0),(1.3,0),(3.2,-2),(4.1,-9),(8,-14),(12,-30)],.9); fx('thunder-1',155.2,'the storm breaks',y,l)
y,l=burst(-13.5,[(0,-50),(.9,-40),(1.2,0),(2.2,-1),(3.5,-5),(6,-10),(9,-20),(12,-60)],1.1); fx('thunder-2',225.,'thunder',y,l)   # Ian moved it to the kill; one beat after the word, so the word is heard
slash('blade-r1','b1797',159.1,-.3,-18); draw('draw-2','rj-sword-draw-b-v1',158.2,.35,-19.5)
slash('blade-r2','b0128',219.75,-.4,-18.5); slash('blade-r3','b1796',225.6,.2,-15.5,.9)
def rain(id,b0,b1,db,fi,fo,o):
    s=(b1-b0)*BEAT; n=int(s*SR); a=src('b1019',o,o+s+.1)[:n]; d=src('b1289',o/3+2,o/3+2+s+.1)[:n]
    y=np.stack([a,np.roll(a,int(.61*SR))],1)
    y=lp(hp(y,220),6500); q=np.stack([np.roll(d,int(.37*SR)),d],1); y=y/np.sqrt(np.mean(y**2))+.55*np.clip(lp(hp(q,300),6000)/np.sqrt(np.mean(q**2)),-5,5)
    y*=10**(db/20)/np.sqrt(np.mean(y**2)); t=np.arange(n)/SR; y*=(np.clip(t/(fi*BEAT),0,1)*np.clip((s-t)/(fo*BEAT),0,1))[:,None]; fx(id,b0,'light rain',y,0.)
rain('rain-1',206,244,-34,5,7,10.); rain('rain-2',272,FIN,-31.5,12,10,95.)
# one bell in D minor, dropped a fourth to A minor (A, C, E: the song's own chord), and its smaller sister an octave up
def toll(id,b,small,db,p):
    x=src('toll-v2'); r=2**(7/12) if small else 2**(-5/12); x=_lb.resample(x,orig_sr=int(SR*r),target_sr=SR)
    if not small: h=_lb.resample(src('toll-v2'),orig_sr=int(SR*2**(7/12)),target_sr=SR); x[:len(h)]+=.35*h
    x=lp(x,3200); x[:200]*=np.linspace(0,1,200); fx(id,b,'bell',level(far(pad(x,1.),p,.45,2.4,3500),db,.4),.03)
for k,(b,s,db) in enumerate([(228,0,-19),(232,1,-23),(236,0,-20),(284,0,-19),(288,1,-23),(292,0,-19.5),(296,1,-24),(300,0,-20.5)]): toll('bell-%d'%(k+1),b,s,db,.3 if s else -.2)

# Ian: "a simple 5 note flourish, minor pentatonic, like what's already in the score ahead of us": the break's guitar, A C D E G.
# The box sits on the LAST note, so that is the one that lands on the beat.
def flourish(id,b,notes,db=-15.5,gap=.2,p=.25):
    y=np.zeros(int((len(notes)*gap+3.2)*BEAT*SR),np.float32); t0=.06; k=len(notes)-1
    for i,m in enumerate(notes): G.pick(y,t0+i*gap*BEAT+(0 if i==k else rng.uniform(-.005,.005)),m,.62+.06*i+(.12 if i==k else 0),dur=2.6*BEAT if i==k else gap*BEAT*1.6)
    z=level(hp(room(pan(y.astype(float),p),.3,1.1,5000),90),db); fx(id,b,'guitar flourish',z,t0+k*gap*BEAT)
flourish('guitar-up',24.,[79,76,74,72,69]); flourish('guitar-down',64.,[79,76,74,72,69])
# Ian's copies: the same recording used again at another beat
def again(id,b,of): c=next(c for c in clips if c['id']=='fx-'+of); clips.append({**c,'id':'fx-'+id,'beat':b,'words':[list(w) for w in c['words']]})
again('draw-3',51.,'draw-1')
again('draw-4',84.,'draw-1'); again('draw-5',99.,'draw-1'); again('draw-6',222.5,'draw-1'); clips[-1]['len']=.95; again('thunder-far-2',145.,'thunder-far')
# Ian meant a copy: the burst after "let the storm in" stays too, dipping for "Now the rain's"
y,l=burst(-13.5,[(0,-14),(1.0,-8),(1.25,0),(1.5,0),(1.8,-8),(6,-12),(10,-30),(12,-60)],1.1); fx('thunder-3',206.3,'thunder',y,l)
