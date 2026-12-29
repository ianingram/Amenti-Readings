# splits Heartless Hinds v5 into the band alone + one clip per spoken phrase, for the fake book page
import sys, re, json; sys.path.insert(0,'/home/claude/fakebook')
import re, json, numpy as np, subprocess
src=open('/home/claude/hinds/hinds-v5.py').read().replace('1-.28*np.minimum','1-0*np.minimum')
sys.argv=['x','/tmp/fpg/wav']; exec(src)
def gain(x,m):
    a=np.abs(x).max(1); return 10**(m/20)/np.sqrt(np.mean(x[a>.02*a.max()]**2))
GL_=gain(room(lp(lead,10000),.24,.9),-16); GC=gain(room(crowd,.5,1.2,3500),-20.5)
band=hp(sum(v for k,v in A.items() if k not in('lead','crowd')),40)*10**(-1/20)
peak=np.abs(band+hp(A['lead']+A['crowd'],40)[:len(band)]).max(); K=.8/peak
sf.write('band.wav',band*K,SR)
def wet(ld,cr=None):
    y=room(lp(comp(ld),10000),.24,.9)*GL_
    if cr is not None: y=y+room(cr,.5,1.2,3500)*GC
    return hp(y,40)*K
clips=[]; audio=[]; pos=0.
def add(id,who,beat,words,y,anchor):
    """words: [(text, seconds after the clip's start)], anchor: seconds from clip start to the word that sits on `beat`"""
    global pos
    e=np.abs(y).max(1); on=np.where(e>.0012)[0]; y=y[:on[-1]+int(.1*SR)]; f=int(.08*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
    clips.append(dict(id=id,who=who,beat=round(beat,3),at=round(pos,4),len=round(len(y)/SR,3),anchor=round(anchor,3),words=[[w,round((t-anchor)/BEAT,3)] for w,t in words]))
    audio.append(y); g_=np.zeros((int(.35*SR),2)); audio.append(g_); pos+=(len(y)+len(g_))/SR
def quiet(tag,a,b):
    y=librosa.load(W[tag]['p'],sr=SR)[0]; k=int(.03*SR); s=[np.mean(y[i:i+k]**2) for i in range(int(a*SR),int(b*SR),k)]; return a+(int(np.argmin(s))+.5)*.03
def line(tag,b,stress,i0,i1,cuts,text,a,e,starts=None):
    """cut a natural line at its own pauses; every phrase keeps the place it has in v5"""
    y0=librosa.load(W[tag]['p'],sr=SR)[0]; o=onset(y0,stress,-.05,.2); ws=[w[1] for w in W[tag]['w'][i0:i1]]
    if starts: ws=starts
    n=0; edges=[a-.06]+cuts+[e+.12]
    # the rise of each word, so that the page shows where it is really heard
    def rise(t):
        t=max(t,a); return onset(y0,t,-.03,.14) if t+.14<len(y0)/SR else t
    full=y0[int(max(0,a)*SR):int(min(len(y0)/SR,e+.1)*SR)]; q=np.abs(full); lev=.1/np.sqrt(np.mean(full[q>.03*q.max()]**2))
    for k,ph in enumerate(text):
        w=ph.split(); s0,s1=max(0,edges[k]),min(len(y0)/SR,edges[k+1]); z=hp(y0[int(s0*SR):int(s1*SR)],85)*lev; z[:300]*=np.linspace(0,1,300); f=int(.05*SR); z[-f:]*=np.linspace(1,0,f)
        t=[rise(x) for x in ws[n:n+len(w)]]; n+=len(w)
        for j in range(1,len(t)): t[j]=max(t[j],t[j-1]+.07)
        an=o if any(abs(x-o)<.12 for x in t) and k==0 else t[0]
        if k==0: j=min(range(len(t)),key=lambda j:abs(t[j]-o)); t[j]=o; an=o
        add('%s-%d-%d'%(tag.replace('/','.'),i0,k),'T' if tag[0]=='T' or tag[:2] in('NT','LC','PC','WC','SW','VC','FQ','BD','FM','RH','HC','DS','VL','DT','LW','AZ','AT','SX') else 'R',b+(an-o)/BEAT,[(x,v-s0) for x,v in zip(w,t)],wet(np.r_[z,np.zeros(int(1.1*SR))]),an-s0)
    assert n==len(ws),(tag,n,len(ws))
L=V0; S_=R0
line('PC/1',L+0,3.38,0,6,[4.12],["Tybalt,","Prince of Cats,"],3.35,5.67,[3.35,4.35,4.6,4.92])
clips[-1]['beat']=16.847   # Ian's placing
line('DT/3',L+2.895,4.14,9,15,[5.5,5.71],["draw my sword,","a","triple threat."],4.12,6.75,[4.12,4.45,4.7,5.57,5.76,6.28])
clips[-1]['beat']=21.5; clips[:]=[c for c in clips if c['id']!='DT.3-9-1']
line('AZ/1',L+4.7,2.42,0,1,[],["A"],2.40,2.9,[2.40])   # the letter A, said long, as soon as "sword" is over
line('VC/2',L+8,3.2,6,15,[],["I descend from the illustrious house of Veronan Capulet."],2.94,6.9,[2.94,3.16,3.52,3.92,4.12,4.8,5.3,5.6,6.3])
clips[-1]['beat']=24.667   # Ian's placing
line('T2/1',L+16,.25,0,8,[1.02,2.7],["Halt!","Come now, Romeo,","no need to advance,"],.29,4.46)
clips[-2]['beat']=33.   # Ian's placing (28 Dec)
clips[-1]['beat']=35.431   # Ian's placing
line('T2/1',L+24,5.2,8,20,[7.18],["I can see this battle’s over:","I can tell by your stance."],4.84,9.6)
line('T3/2',L+32,.5,0,7,[],["This shall not be a glancing blow,"],.23,2.65)
line('LC/1',L+36,3.74,7,24,[6.45],["Last chance for a handsome foe,","for the house of Romeo is about to be laid low."],3.72,10.99)
c=clips[-1]; c['beat']=56.184   # Ian's placing (28 Dec)
line('VL/3',L+44,4.6,12,18,[quiet('VL/3',5.48,5.68)],["about to be laid","very low."],4.57,6.55)
clips[-1]['beat']=round(63-clips[-1]['words'][-1][1],3)   # "low" on beat four, where Ian put it
line('LW/2',L+46,7.28,0,1,[],["low."],7.24,7.95,[7.26])   # a round O; the old one opened into 'law'
line('T4/1',L+48,.7,0,10,[1.47,2.59],["In a temple,","in a cart,","priest blows his nose,"],.27,4.71)
for c,b in zip(clips[-3:],(65,67,70)): c['beat']=round(b-c['words'][-1][1],3)   # temple, cart, nose on the beat, a little later to make room
clips[-1]['beat']=68.   # "priest" on beat one, to make room
line('TS/3',L+54.75,.3,0,9,[2.82],["like Tiberius, ever serious,","I strike with imperious pose."],.27,5.45)
clips[-1]['beat']=75.15
line('AT/3',L+64,.5,0,11,[1.78],["My name is Tybalt,","and I aim at thy throat."],.24,3.8,[.24,.5,.75,.95,1.93,2.1,2.3,2.6,2.9,3.12])
clips[-1]['beat']=82.308   # Ian's placing
line('FM/3',L+70,2.52,5,13,[3.2],["Capulet,","we don’t forgive and we don’t forget."],2.42,5.96,[2.49,3.38,3.6,4.02,4.45,4.92,5.1,5.4])
clips[-1]['beat']=87.25   # his natural pace; over before bar 24
line('RH/2',L+76,4.76,8,19,[6.85],["Romeo, he will be the next","to fall before the sword."],4.73,8.8)
clips[-1]['beat']=96
line('BD/1',L+84,5.38,10,19,[7.75],["Bow down before the lord,","Tybalt, Prince of Cats."],5.34,10.29,[5.36,5.74,6.2,6.7,7.0,8.01,8.92,9.2,9.5])
clips[-1]['beat']=104   # both where Ian put them
line('HC/2',L+92,5.0,9,15,[],["This is the house of Capulet!"],4.98,7.3)   # bar 28, straight into the hook
line('R1/2',S_+0,.4,0,10,[1.84],["The name is Romeo,","you know how the story goes,"],.19,4.04)
line('R1/2',S_+8,5.2,10,18,[6.03],["you’re a villain","for killing my kinsman Mercutio."],4.63,8.64,[4.7,5.02,5.24,6.12,6.24,6.68,6.96,7.82])
line('NR2/2',S_+16,.44,0,12,[1.93],["You aim at my throat,","but you’ll choke on the same note,"],.23,3.99)
line('NR2/2',S_+23.8,4.45,12,22,[],["you and Mercutio will soon sail on the same boat."],4.42,8.03)
c=clips[-1]; c['beat']=round(S_+29-c['words'][-1][1],3)   # "boat" on a beat
line('NR3/3',S_+32,.44,0,11,[2.15],["I came to you softly,","and I called you my kin,"],.26,4.12)
line('R3/1',S_+40,4.8,11,22,[quiet('R3/1',5.85,6.5)],["you laughed at the peace,","and you let the storm in."],4.6,8.6)
line('R4/1',S_+48,.9,0,11,[quiet('R4/1',2.15,2.9)],["Now the rain’s on the stones","and the crowd’s gone still,"],.25,4.79)
line('NR4/1',S_+56,3.16,6,16,[quiet('NR4/1',3.9,4.3),5.2,6.75],["one verse,","one blade,","Prince of Cats:","that’s a kill."],3.14,8.05,[3.14,3.5,4.2,4.5,5.27,5.5,5.8,6.97,7.35,7.6])
for c,b in zip(clips[-4:],(216,218,220.717,None)): c['beat']=b if b else round(224-c['words'][-1][1],3)   # Ian's placing; "kill" on beat one
# the hook: the leader and the crowd together, as in v5
def hook_line(k,l,b,text):
    global lead,crowd
    lead=np.zeros(int(14*BEAT*SR)); crowd=np.zeros((len(lead),2)); allsay(k,l,3); i=int(1.4*BEAT*SR); y=wet(lead,crowd)[i:]
    y0=librosa.load(W[l]['p'],sr=SR)[0]; o=onset(y0,KEY[k](l)[0],*(SR_[k][0] or (-.04,.16))); t=[onset(y0,w[1],-.03,.14) for w in W[l]['w']]
    if k=='down': t[0]=o
    a=3*BEAT-i/SR; add('%s-%d'%(k,b),'H',b,[(w,a+x-o) for w,x in zip(text.split(),t)],y,a)
def mn(tag,a,b): return quiet(tag,a,b)
SG={'st-Orus/1':[(.25,.55),(1.17,1.64),(2.11,2.53),(3.05,3.49),(3.97,mn('st-Orus/1',4.25,4.5)),(None,4.98)],
 'st-Puck/1':[(.41,.75),(1.26,1.8),(1.97,2.32),(2.53,3.0),(3.39,4.02),(4.18,4.77)],
 'st-Iapetus/1':[(.23,.53),(.96,mn('st-Iapetus/1',1.35,1.6)),(None,mn('st-Iapetus/1',1.95,2.25)),(None,2.64),(2.9,3.5),(3.72,4.28)],
 'st-Sadachbia/1':[(.25,.56),(.94,1.38),(1.7,mn('st-Sadachbia/1',2.0,2.3)),(None,2.65),(2.86,3.43),(3.59,4.2)],
 'st-Alnilam/1':[(.25,.62),(1.13,1.71),(2.25,2.67),(3.21,3.72),(4.22,4.85),(5.21,5.67)],
 'st-Fenrir/1':[(.23,.68),(1.02,1.57),(1.79,mn('st-Fenrir/1',2.05,2.35)),(None,2.64),(2.98,3.65),(3.78,4.45)],
 'st-Algenib/1':[(.23,.72),(1.29,1.93),(2.55,3.11),(3.71,4.3),(4.83,5.46),(5.77,6.6)],
 'st-Umbriel/1':[(.26,.57),(.93,mn('st-Umbriel/1',1.3,1.5)),(None,1.91),(2.17,2.75),(2.91,mn('st-Umbriel/1',3.3,3.55)),(None,4.01)],
 'st-Leda/1':[(.23,.69),(1.04,1.66),(2.09,2.58),(2.87,3.54),(3.79,4.41),(4.73,5.39)],
 'st-Aoede/1':[(.23,.56),(1.01,1.48),(1.99,2.4),(2.82,3.32),(3.69,4.21),(4.42,5.03)]}
ST_B=[0,1,2,4,5,6]
def stomp(l,b):
    """Two! Walk! In! One! Walks! Away! one word to a beat, the leader and the crowd (28 Dec: the spoken line fell off the beat)"""
    global lead,crowd
    lead=np.zeros(int(12*BEAT*SR)); crowd=np.zeros((len(lead),2))
    for i,t in enumerate([l]+['st-%s/1'%v for v in VO]):
        pe=0
        for (a,e),q,n in zip(SG[t],ST_B,range(6)):
            a=pe if a is None else a; pe=e; z=piece(t,a,e+(.08 if n in(0,1,2,3,5) else .02),.06); hit=.17 if n==5 else .035+(.05 if n in(1,4) else 0)
            p=(1+q)*BEAT-hit
            if i==0: put(lead,z,p)
            else: put(crowd,st(lp(hp(z,170),4800),PN[i-1]),p+rng.uniform(-.004,.02),.5)
    y=wet(lead,crowd); i=int(.75*BEAT*SR); add('stomp-%d'%b,'H',b,[(w,(.25+q)*BEAT) for w,q in zip("Two walk in, one walks away!".split(),ST_B)],y[i:],.25*BEAT)
def draw_line(b):
    global lead,crowd
    lead=np.zeros(int(12*BEAT*SR)); crowd=np.zeros((len(lead),2))
    k=lambda t:[(g(t,'draw'),0),(g(t,'blade'),1),(g(t,'see'),3),(g(t,'through','true'),4)]
    z,p=say('dr-Orus/2',k('dr-Orus/2')); put(lead,z,p+2*BEAT)
    for i,v in enumerate(VO): t='dr-%s/1'%v; z,p=say(t,k(t)); put(crowd,st(lp(hp(z,170),4800),PN[i]),p+2*BEAT+rng.uniform(0,.022),.5)
    return wet(lead,crowd)
def names(b0,nm,seg,h,side):
    global lead,crowd
    b=b0+16*h+4*side; w=["Capulet!","Montague!"][side]; z=piece(nm,*seg[2*h+side]); add('name-%d'%b,'H',b,[(w,.03)],wet(np.r_[z,np.zeros(int(1.1*SR))]),.03)
    lead=np.zeros(int(6*BEAT*SR)); crowd=np.zeros((len(lead),2))
    for i,v in enumerate(VO):
        sg4=W['hey-%s/1'%v]['seg'][:4]; home=(i<4)==(side==0); a,e=sg4[(h+i)%4]
        put(crowd,st(lp(hp(piece('hey-%s/1'%v,a,min(e+.12,a+.62)),170),4600),(-1 if side==0 else 1)*rng.uniform(.3,.9) if home else PN[i]*.5),.1-.03+rng.uniform(-.006,.022),.62 if home else .26)
    add('hey-%d'%b,'C',b+2,[("HEY!",.1)],hp(room(crowd,.5,1.2,3500)*GC,40)*K,.1)
for b0,nm,seg,aw,yo in ((H1,'names-Orus/2',[(.26,1.15),(1.42,2.4),(3.14,4.05),(4.37,5.27)],'away-Orus/2','you-Orus/2'),(H2,'names-Puck/2',[(.23,1.0),(1.12,1.95),(2.13,2.94),(3.03,3.8)],'away-Puck/2','you-Puck/1')):
    for h,(k,l,tx) in enumerate((('away',aw,"Two walk in and one walks away!"),('you',yo,"A plague on me and a plague on you!"))):
        for side in (0,1): names(b0,nm,seg,h,side)
        stomp('st-Orus/1' if b0==H1 else 'st-Puck/1',b0+8) if k=='away' else hook_line(k,l,b0+16*h+8,tx)
hook_line('down','down-Puck/1',TAG,"Down with the house of Capulet and Montague!")
FIN=314; band=np.r_[band,np.zeros((max(0,int(FIN*BEAT*SR)-len(band)),2))]; sf.write('band.wav',band*K,SR)   # room for the rain and the bells
exec(open('/home/claude/fakebook/fx.py').read())
v=np.concatenate(audio); print('band peak',np.abs(band*K).max(),'voice peak',np.abs(v).max(),'voices',len(v)/SR); sf.write('voices.wav',np.clip(v,-.99,.99),SR)
chords=[]
for i in range(FIN//4+1):
    b=4*i; hk=H1<=b<BRK or b>=H2; brk=BRK<=b<R0; still=R0+48<=b<H2; base=H1 if H1<=b<BRK else H2 if b>=H2 else BRK if brk else R0 if b>=R0 else 0
    c=(HC if hk else VC)[((b-base)//4)%4]
    if still and b>=H2-8: c='E'
    if b>=END: c='Am'
    chords.append(c)
# Ian's placing of the last "A plague on me", and his cut: "Down with the house of Capulet" | "and Montague!"
for c in clips:
    if c['id']=='you-264': c['beat']=264.776
def split(id,cuts):
    """Ian's cuts: [(word, seconds into the clip, beat, new id)], last cut first"""
    d=next(c for c in clips if c['id']==id)
    for j,k_,bt,nid in cuts:
        r=d['words'][j][1]; clips.insert(clips.index(d)+1,dict(id=nid,who=d['who'],beat=bt,at=round(d['at']+k_,4),len=round(d['len']-k_,3),anchor=round(d['anchor']+r*BEAT-k_,3),words=[[w,round(t-r,3)] for w,t in d['words'][j:]])); d['len']=k_; d['words']=d['words'][:j]
clips[:]=[c for c in clips if c['id']!='RH.2-8-1']; line('SX/1',L+80,3.1,6,11,[],['to fall before the sword!'],3.07,5.35)
next(c for c in clips if c['id']=='FM.3-5-0')['beat']=85.573   # Ian's placing
split('down-272',[(6,2.9545,276.69,'mont-276')])
split('LC.1-7-1',[(10,3.9467,62.,'low-62'),(6,2.1592,60.,'gone')]); clips[:]=[c for c in clips if c['id'] not in('gone','VL.3-12-1','low-62')]   # the rest of the line is the new take below
# the marks: exact word starts (align.py). Only the x's move, never the sound
import librosa as _l, align as _al
_V=_l.resample(np.concatenate(audio).mean(1),orig_sr=SR,target_sr=16000)
for c in clips:
    if c['who'] in 'CS' or c['id'][:5] in('stomp','name-','AZ.1-'): continue
    r=_al.align(_V[int(c['at']*16000):int((c['at']+c['len'])*16000)],[w for w,_ in c['words']]); c['words']=[[w,round((max(0,t-.02)-c['anchor'])/BEAT,3)] for (w,_),(t,_e) in zip(c['words'],r)]
import time
json.dump(dict(rev=time.strftime('%Y%m%d%H%M%S'),bpm=BPM,chords=chords,sections=[[0,'Intro','guitar, drums from bar 3'],[V0//4,'Tybalt',''],[H1//4,'Hook','Tybalt and the crowd'],[BRK//4,'Break','guitar and flute'],[R0//4,'Romeo',''],[(R0+48)//4,'The rain','drums stop'],[H2//4,'Hook','Romeo and the crowd'],[TAG//4,'Tag','everyone'],[END//4,'End','rain and bells']],clips=clips),open('song.json','w'),ensure_ascii=False)
sf.write('voices.wav',np.clip(np.concatenate(audio),-.99,.99),SR)   # again: lines added after the first write must be in it
for f in('band','voices'): subprocess.run(['ffmpeg','-v','error','-y','-i',f+'.wav','-b:a','128k' if f=='band' else '112k',f+'.mp3'],check=True)
for c in clips: print(c['id'],c['who'],c['beat'],[(w,round(c['beat']+x,2)) for w,x in c['words']])

# the finished mix: the band, and every phrase exactly where the page has it
bd=band*K; GN={'LC.1-7-0':1.2,'NR4.1-6-3':1.35}; M=bd.copy(); vv=np.zeros_like(bd); V_=np.concatenate(audio)
def seg(c):
    z=V_[int(c['at']*SR):int((c['at']+c['len'])*SR)].copy(); z[:260]*=np.linspace(0,1,260)[:,None]; z[-880:]*=np.linspace(1,0,880)[:,None]; return z
ss=np.zeros_like(bd)
OFF={'fx-blade-1','fx-blade-2','fx-blade-4'}   # left out where the guitar answers; also off on the page, where Put back restores them
for c in clips:
    if c['id'] not in OFF: put(ss if c['who']=='S' else vv,seg(c),c['beat']*BEAT-c['anchor'],GN.get(c['id'],1.))
en=np.sqrt(np.maximum(lp(vv.mean(1)**2,5,1),0)); du=(1-.25*np.minimum(1,en/(.5*np.percentile(en,95))))[:,None]
M=bd*du*10**(1/20)+vv+ss; sf.write('fxonly.wav',ss,SR); f=int(2*SR); M[-f:]*=np.linspace(1,0,f)[:,None]; sf.write('mix.wav',M*.9/np.abs(M).max(),SR)

