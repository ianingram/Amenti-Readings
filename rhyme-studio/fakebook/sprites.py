# Rhyme Studio · the shared sounds of every fake book: tray.mp3 (effects to click onto a beat) and kit.mp3 (the sketch band:
# one strum per chord, bass drum, snare; the page plays them in any order, chord and tempo).
# usage: python3 sprites.py OUT_DIR [semitones from A minor, for the bells and the guitar flourishes]
# needs fakebook/stems.py's sandbox (it borrows the guitar, the drums, the room and fx.py's helpers)
import sys, json, subprocess, numpy as np
OUT=sys.argv[1]; TR_=int(sys.argv[2]) if len(sys.argv)>2 else 0
import re
src_=open('/home/claude/hinds/hinds-v5.py').read(); src_=src_[:src_.index('lead=np.zeros(N)')]
sys.argv=['x','/tmp/fpg/wav']; exec(src_)
h5=open('/home/claude/hinds/hinds-v5.py').read(); exec(h5[h5.index('def room('):h5.index('def rmsdb(')])
fxs=open('/home/claude/fakebook/fx.py').read(); clips=[]; audio=[]; pos=0.
def add(id,who,beat,words,y,anchor):
    global pos
    e=np.abs(y).max(1); on=np.where(e>.0012)[0]; y=y[:on[-1]+int(.1*SR)]; f=int(.08*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
    clips.append(dict(k=id.replace('fx-',''),name=words[0][0],at=round(pos,4),len=round(len(y)/SR,3),anchor=round(anchor,3))); audio.append(y); g_=np.zeros((int(.35*SR),2)); audio.append(g_); pos+=(len(y)+len(g_))/SR
FIN=314; H=fxs[:fxs.index("draw('draw-1'")]; exec(H)                       # the helpers only
def cutdef(a,b): exec(fxs[fxs.index(a):fxs.index(b)],globals())
cutdef('def env(','# far off first'); cutdef('def burst(','y,l=burst(-13,'); cutdef('def rain(',"rain('rain-1'"); cutdef('def toll(','for k,(b,s,db)'); cutdef('def flourish(',"flourish('guitar-up'")
def name(n): clips[-1]['name']=n
draw('draw-a','rj-sword-draw-a-v1',0,-.3,-20); name('Sword drawn'); draw('draw-b','rj-sword-draw-b-v1',0,.3,-19.5); name('Sword drawn, second')
for k,(f,p,r,n) in enumerate((('b1795',-.4,1.,'Blade, long'),('b0128',.35,1.,'Blade, quick'),('b1796',.3,.92,'Blade, heavy'))): slash('blade-%d'%k,f,0,p,-17.5,r); name(n)
x=src('thunder-far'); fx('thunder-far',0,'Thunder far off',level(far(lp(x,2500),-.4,.3,1.8,3000),-20.5,.5),pk(x[:4*SR]))
y,l=burst(-13,[(0,-50),(.9,-40),(1.2,0),(2.2,-1),(3.5,-5),(6,-10),(9,-20),(12,-60)],1.); fx('thunder',0,'Thunder',y,l)
y,l=burst(-13.5,[(0,-14),(1.,-8),(1.25,0),(1.5,0),(1.8,-8),(6,-12),(10,-30),(12,-60)],1.1); fx('thunder-short',0,'Thunder before a word',y,l)
rain('rain',0,36,-33,4,7,10.); name('Light rain, 9 bars')
_rs=_lb.resample
def tuned(f): # bells and guitar follow the song's key
    f()
b0=toll
def bell(id,small,db,p,n):
    global src
    s0=src
    if TR_: src=lambda f,a=0,b=None: _rs(s0(f,a,b),orig_sr=int(SR*2**(TR_/12)),target_sr=SR)
    toll(id,0,small,db,p); src=s0; name(n)
bell('bell',0,-19,-.2,'Bell'); bell('bell-small',1,-22,.3,'Bell, small')
flourish('guitar-up',0,[m+TR_ for m in (72,74,76,79,81)]); name('Guitar, going up'); flourish('guitar-down',0,[m+TR_ for m in (79,76,74,72,69)]); name('Guitar, coming down')
# a drum pickup and a soft string swell
z=np.zeros(int(3.2*SR),np.float32)
for i,(q,v) in enumerate(((0,.45),(.5,.5),(1,.6),(1.5,.7),(1.75,.8))): B.put(z,B.perc('Snare2-HitSN_v5_rr%d_Sum.wav'%(1+i%2),0,.5),.05+q*BEAT,v)
B.put(z,B.perc('BDrumNewhit_v5_rr1_Sum.wav',0,1.),.05+2*BEAT,1.); fx('drum-pickup',0,'Drum pickup',level(far(z.astype(float),0,.18,.7,6000),-16),.05+2*BEAT)
z=np.zeros(int(9*SR),np.float32)
for m in (57,60,64): B.put(z,B.held('vla_sus',m+TR_,8*BEAT,xf=.4),.05,.3)
B.put(z,B.held('vln_sus',76+TR_,8*BEAT,xf=.4),.05,.25); t=np.arange(len(z))/SR; z=z*np.clip(t/(4*BEAT),.0,1)**1.5*np.clip((8.4*BEAT-t)/(1.5*BEAT),0,1); fx('strings',0,'Strings rising',level(far(z.astype(float),.15,.45,1.5,4000),-19,.5),.05)
S0=json.load(open('/home/claude/fakebook/song.json')); V,_=sf.read('/home/claude/fakebook/voices.wav')
c=next(c for c in S0['clips'] if c['id']=='hey-114' or c['id']=='hey-112'); add('hey','C',0,[('Crowd: HEY!',0)],V[int(c['at']*SR):int((c['at']+c['len'])*SR)].copy(),c['anchor'])
def save(n,items,A):
    v=np.concatenate(A); sf.write(OUT+'/%s.wav'%n,np.clip(v,-.99,.99),SR); subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'/%s.wav'%n,'-b:a','128k',OUT+'/%s.mp3'%n],check=True)
    json.dump(items,open(OUT+'/%s.json'%n,'w'),ensure_ascii=False,indent=0); print(n,round(len(v)/SR,1),'s peak',round(float(np.abs(v).max()),2)); [print('  ',i) for i in items]
save('tray',clips,audio)
# ── the sketch band ──
G.CH.update({'Em':[40,47,52,55,59,64],'C':[48,52,55,60,64],'D':[50,57,62,66],'A':[45,52,57,61,64],'Bm':[47,54,59,62,66],'B7':[47,51,57,59,66],'Gm':[43,50,55,58,62,67],'Cm':[48,55,60,63,67],'Bb':[46,53,58,62,65]})
kit={}; A2=[]; p=0.
def kadd(k,y):
    global p
    f=int(.05*SR); y=y.copy(); y[-f:]*=np.linspace(1,0,f)[:,None]; kit[k]=[round(p,4),round(len(y)/SR,3)]; A2.extend([y,np.zeros((int(.2*SR),2))]); p+=len(y)/SR+int(.2*SR)/SR
gs=[]
for c in ('Am','Dm','Em','Gm','Cm','Bm','E','E7','A','B7','C','D','F','G','Bb'):
    for dn,d in ((True,2.2),(False,.7)):
        z=np.zeros(int((d+.3)*SR),np.float32); G.strum(z,.01,c,dn,1.,spread=.010,dur=d); gs.append((c+('' if dn else '^'),hp(room(pan(z.astype(float),-.12),.24),40)))
g_=.068/np.sqrt(np.mean(gs[0][1][:int(.6*SR)]**2))
for k,y in gs: kadd(k,y*g_)
for k,f,v in (('bd','BDrumNewhit_v5_rr1_Sum.wav',.17),('sn','Snare2-HitSN_v5_rr1_Sum.wav',.12)):
    y=B.perc(f,0,.8 if k=='bd' else .5); y=hp(room(pan(y.astype(float),0),.18,.6),40); kadd(k,y*v/np.sqrt(np.mean(y[:int(.12*SR)]**2)))
save('kit',kit,A2)
