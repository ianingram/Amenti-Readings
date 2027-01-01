# Song two: Juliet's recorded verse onto the sheet (30 Dec 2026, sampler song-two-1), each line where Ian placed it.
# Dry takes, natural pace, cut only at her breaths; the page adds her balcony room. Writes voices.wav and song.json's clips.
import sys, json, time, numpy as np, soundfile as sf, librosa, scipy.signal as sg
sys.path.insert(0,'/home/claude/fakebook'); from align import align
D,OUT=sys.argv[1:3]; SR=44100; S=json.load(open(OUT+'/song.json')); BT=60/S['bpm']
TK={'z1':3,'z3':10,'z4':14,'y1':D[:-1]+'3/03',      # y1: sampler song-two-3 take 3, 'your cousin Mercutio, and meet me at dawn' (Ian)
    'p1':D[:-1]+'6/05','p2':D[:-1]+'6/09',      # Ian's corrections, 31 Dec: 'my cousin, good Mercutio' (rhymes with Romeo), 'Call me thy love and ye know...'
    's1':D[:-1]+'7/03','m1':D[:-1]+'8/03',      # Ian, 31 Dec 01:26: 'standing at the church | of San Zeno'; the verse ends 'if ye will be mine'
    'u1':D[:-1]+'13/16','v1':D[:-1]+'13/02','v7':D[:-1]+'13/07','v9':D[:-1]+'13/09','v10':D[:-1]+'13/10','v11':D[:-1]+'13/11',      # sampler song-two-13
    'd7':D[:-1]+'14/07','n4':D[:-1]+'16/04',      # 'Dominus' said the church way, to rhyme with goose (song-two-14)
    'e4':D[:-1]+'17/04',      # Juliet's last words (sampler song-two-17)
    'h4':D[:-1]+'18/04',      # Ian, 1 Jan 00:35: 'Here is' (song-two-18)
    'q2':D[:-1]+'12/02',      # Ian, 31 Dec 03:07: 'I will meet thee at Zeno. Does the moon also fall?' (sampler song-two-12)
    'j2':D[:-1]+'11/04',      # Ian, 31 Dec 02:12: 'My only love, ye know' (sampler song-two-11)
    'h1':D[:-1]+'5/01','h2':D[:-1]+'5/11',      # his second verse: sampler song-two-5
    'r1':D[:-1]+'4/05','r2':D[:-1]+'4/06','r2b':D[:-1]+'4/10','r3':D[:-1]+'4/12'}      # Romeo's answer: sampler song-two-4, his Heartless Hinds voice
#        id   take  from   to    first word on beat   words
L=[('J-1','z1', .20,None, 16.,'Romeo, Romeo, wherefore art thou Romeo?'),
   ('J-2a','y1',.36,'your',24.,'Forswear'),
   ('J-2b','y1','your',3.70, 24.944,'your promise to your cousin Mercutio,'),
   ('J-3','y1',3.86,5.50, 29.5,'and meet me at dawn,'),        # Ian: 29.5
   ('J-4','y1',5.50,None, 32.,'the church of San Zeno.'),
   ('J-5','j2', .20,2.60, 36.,'My only love, ye know'),
   ('J-6','z3',1.72,4.35, None,'sprang from my only hate.'),
   ('J-7','z3',4.50,None, 44.,'Here still I wait'),
   ('J-8','z3',None,None, 48.,'while the hour groweth late,'),
   ('J-9','z4', .18,2.32, 52.,'and the moon mounts the sky,'),
   ('J-10','z4',2.60,4.80,56.,'wherefore or therefore'),
   ('J-11','z4',4.86,None,60.,'to thee I would fly.'),
# Romeo under the balcony, from bar 21. A beat of None = where it falls naturally after the piece before it.
   ('R-1','p1', .20,2.34, 80.,'Juliet, Juliet,'),
   ('R-2','p1',2.36,5.50, 83.,'the world calls me Romeo,'),
   ('R-3','p1',5.70,'good', 88.,'I swore I would stand by my cousin,'),
   ('R-3b','p1','good',None, 92.2,'good Mercutio,'),
   ('R-4','u1', .12,2.24, 95.,"but at dawn I'll be first,"),
   ('R-5b','u1',2.28,None, 99.5,'standing forth at the church'),      # Ian, 31 Dec 17:00
   # 'of San Zeno.' (R-5c, s1 from 4.60) taken out by Ian, 31 Dec 03:07
   ('R-6','q2', .16,2.46, 104.,'Call me thy love, and ye know'),
   ('R-7','q2',2.62,4.42, 108.,'I will meet thee at Zeno.'),
   ('R-8','q2',4.86,None, 112.,'Does the moon also fall?'),
   ('R-9','r3', .24,2.36, 116.,'So let the moon climb,'),
   ('R-10','r3',2.40,4.95, None,'let her have the whole sky,'),
   ('R-11','m1',4.34,None, 124.,'if ye will be mine.'),
# "Hark" (Ian's words, 31 Dec), from bar 37, straight out of the second solo
   ('R-14','h1', .18, .95, 144.,'Hark!'),
   ('R-15','h1',1.00,3.75, 146.,'Beyond what yonder window breaks,'),
   ('R-16','h1',3.80,5.46, 152.,"I'm crying out to heaven,"),
   ('R-17','h1',5.48,None, None,'and raising all of the stakes.'),
   ('R-18','h2', .16,2.20, 160.,'Die, envious moon,'),
   ('R-19','h2',2.25,4.65, 164.,'Juliet is the sun.'),
   ('R-20','h2',4.85,6.68, 168.,'Love giveth me wings,'),
   ('R-21','h2',6.70,None, None,'and poureth my chorus on.'),
# The truce with Tybalt (Ian's verse, 31 Dec 17:49), after the choir's 'Veni sancte Spiritus'; each phrase from the take that sat nearest Romeo's usual voice
   ('R-22','v1', .10,2.02, 208.,'Greetings, cousin Tybalt,'),
   ('R-23','v1',2.20,3.70, 212.,'we can make a truce.'),
   ('R-24','v1',3.86,5.54, 216.,'My heart hath wings,'),
   ('R-25','v1',5.64,7.14, 219.,'and if I let it loose,'),
   ('R-26','v1',7.22,None, 224.,'we can fly into the sky, and you can call me goose.'),
   ('R-27','d7',4.78,None, 232.5,'Spiritus Sanctus Dominus,'),
   ('R-28','n4', .14,2.86, 237.,'meet me at the church of San Zeno.'),      # one breath, one take, so Zeno and portico rhyme (song-two-16); the word cut in three was 'speak and spell' (Ian)
   ('R-29','n4',3.02,5.70, 242.,'Put up thy sword upon the portico,'),
   ('R-30','n4',5.76,None, 247.,'and study war no more.'),
   ('R-31','h4', .14,2.40, 251.812,'Here is much to do with hate.'),
   ('R-32','v7',15.90,17.52,256.,'Good day, gentlemen.'),
   ('R-33','v10',14.38,None,260.,'My Juliet waits.'),
# Juliet has the last words, alone (31 Dec 20:16)
   ('J-12','e4',5.50,None,296.,'Here still I wait.')]
def take(k):
    y,_=librosa.load((TK[k]+'.wav' if isinstance(TK[k],str) else '%s/%02d.wav'%(D,TK[k])),sr=SR); y=sg.sosfilt(sg.butter(2,110,'hp',fs=SR,output='sos'),y.astype(float)); y=sg.sosfilt(sg.butter(2,7500,'lp',fs=SR,output='sos'),y)
    a=np.abs(y)>np.abs(y).max()*.05; return y*10**(-16.5/20)/np.sqrt(np.mean(y[a]**2))
T={k:take(k) for k in TK}
def marks(k,a,b,ws): z=librosa.resample(T[k][int(a*SR):int(b*SR)],orig_sr=SR,target_sr=16000); return [(a+x,a+y) for x,y in align(z,ws)]
# where "wait" ends and "while" begins
m=marks('z3',4.5,len(T['z3'])/SR,'Here still I wait while the hour groweth late'.split()); y=T['z3']; i=np.arange(int((m[3][0]+.12)*SR),int((m[4][0]+.02)*SR),200); cut=i[np.argmin([np.mean(y[q-300:q+300]**2) for q in i])]/SR
print('wait|while',[tuple(round(q,2) for q in p) for p in m[3:5]],round(cut,3))
yc=marks('y1',.36,3.70,'Forswear your promise to your cousin Mercutio'.split())[1][0]-.03
gm=marks('p1',5.7,len(T['p1'])/SR,'I swore I would stand by my cousin good Mercutio'.split()); y=T['p1']; i=np.arange(int(gm[7][1]*SR),int((gm[8][0]+.03)*SR),200); gd=float(i[np.argmin([np.mean(y[q-300:q+300]**2) for q in i])]/SR); print('cousin|good',round(gd,2))
clips=[]; parts=[np.zeros(int(.3*SR))]; pos=.3
for id,k,a,b,beat,t in L:
    a,b=[yc if q=='your' else gd if q=='good' else q for q in (a,b)]
    if id=='J-7': b=cut
    if id=='J-8': a=cut
    b=b or len(T[k])/SR; ws=t.split(); m=marks(k,a,b,ws); z=T[k][int(a*SR):int(b*SR)].copy(); e=np.flatnonzero(np.abs(z)>.006); z=z[:min(len(z),e[-1]+int(.12*SR))]; f=int(.012*SR); z[:f]*=np.linspace(0,1,f); f=int(.06*SR); z[-f:]*=np.linspace(1,0,f)
    r=np.array([np.sqrt(np.mean(z[q:q+441]**2)) for q in range(0,len(z)-441,441)]); on=np.flatnonzero(r>.05*r.max()); t0=a+on[0]*.01; m[0]=(t0,m[0][1]); end=on[-1]*.01
    if id=='J-6': beat=38.5             # half a beat after Ian's mark, so 'love' can finish
    if beat is None: beat=prev[0]+(t0-prev[1])/BT
    prev=(beat,t0); clips.append(dict(id=id,who=id[0],beat=round(beat,3),at=round(pos,4),len=round(len(z)/SR,3),anchor=round(t0-a,3),words=[[w,round((x-t0)/BT,3)] for w,(x,_) in zip(ws,m)]))
    parts+=[z,np.zeros(int(.35*SR))]; pos+=(len(z)+int(.35*SR))/SR; print('%-5s %.2f-%.2f'%(id,beat,beat+(end-(t0-a))/BT),[(w,round(beat+x,2)) for w,x in clips[-1]['words']])
v=np.concatenate(parts); v=np.stack([v,v],1)
# the guitar solo (solo.py), in two halves
for q in json.load(open('/home/claude/studio/solo/solo.json')):
    z=sf.read('/home/claude/studio/solo/%s.wav'%q['id'])[0]*1.4; q['beat']={'solo-c':128.,'solo-d':136.}.get(q['id'],q['beat']); clips.append(dict(id=q['id'],who='S',beat=q['beat'],at=round(len(v)/SR,4),len=q['len'],anchor=q['anchor'],words=[[dict(a='guitar solo',b='solo climbs',c='second solo',d='solo rolls up')[q['id'][-1]],0.]])); v=np.concatenate([v,z,np.zeros((int(.35*SR),2))])
sf.write(OUT+'/voices.wav',v,SR); print('peak',np.abs(v).max())
# Ian's cuts so far (30 Dec 22:19): 'Romeo, | Romeo, wherefore | art thou Romeo?'
sys.path.insert(0,'/home/claude/amenti-readings/rhyme-studio/fakebook'); from bake import merge
S['clips']=clips; S['clips']=merge(S,{'cuts':{'J-1':{'1':1.2538,'3':2.825},'J-3':{'1':.164},'J-7':{'2':1.0609},'J-5':{'3':1.6961}},'pos':{'J-1~1':18.329,'J-1~3':20.969,'J-3':30,'J-3~1':30.5,'J-6':40,'J-7~2':45.5,'J-5~3':38.685}})[0]
# the opening (storm.py): two bars of rain and thunder, then the 12-string alone for four and over the band for four; the song comes SH beats later
SH=24
for c in S['clips']: c['beat']=round(c['beat']+SH,3)
next(c for c in S['clips'] if c['id']=='J-12')['g']=1.5      # her last words a little nearer the rest of her verse
S['clips'].append(dict(next(c for c in S['clips'] if c['id']=='R-27'),id='R-27b',beat=254.898))      # Ian doubled 'Spiritus Sanctus Dominus', one and a half beats apart, like an echo in the church (1 Jan 00:34)
o=[]
for q in json.load(open('/home/claude/studio/storm/storm.json')):
    z=sf.read('/home/claude/studio/storm/%s.wav'%q['id'])[0]; o.append(dict(id=q['id'],who='S',beat=q['beat'],at=round(len(v)/SR,4),len=q['len'],anchor=q['anchor'],words=[[q['word'],0.]])); v=np.concatenate([v,z,np.zeros((int(.35*SR),2))])
# the storm comes back where Ian copied it (31 Dec 02:29), and the 12-string plays again after 'poureth my chorus on' (he had 199; on the bar at 200)
by={c['id']:c for c in o}
for id,of,b,g in (('s-rain-2','s-rain',84,0),('s-thunder-4','s-thunder-3',90,3),('s-thunder-5','s-thunder-3',155,3),('s-thunder-6','s-thunder-3',165,3),('s-rain-3','s-rain',192,0),('s-12string-2','s-12string',200,0),('s-thunder-7','s-thunder-3',202.5,3)): o.append(dict(by[of],id=id,beat=b,g=g))
# the Latin choir and its strings (choir.py), from bar 60
S['roles']['C']=['Choir',3]
for q in json.load(open('/home/claude/studio/choir/choir.json')):
    z=sf.read('/home/claude/studio/choir/%s.wav'%q['id'])[0]; s_='strings' in q['id']; ws=q['word'].split(); lb=dict(A1=6,A2=6,A3=7,O1=14,O2=8).get(q['id'][2:],0)
    o.append(dict(id=q['id'],who='S' if s_ else 'C',beat=222 if q['id']=='c-A1' else 236+q['beat'],g=-2 if q['id'] in ('c-A2','c-A3') else 0,at=round(len(v)/SR,4),len=q['len'],anchor=q['anchor'],words=[[q['word'],0.]] if s_ else [[w,round(i*lb/len(ws),2)] for i,w in enumerate(ws)])); v=np.concatenate([v,z,np.zeros((int(.35*SR),2))])
# the drums' pickup into 'O lux beatissima', and one far church bell to end, both from the shared tray
ty,_=librosa.load(OUT+'/tray.mp3',sr=SR,mono=False); ty=ty.T.astype(float); tj={q['k']:q for q in json.load(open(OUT+'/tray.json'))}
for id,k,b,w,hz,g in (('s-pickup','drum-pickup',288.,'drum pickup',7000,.6),('s-bell','bell',337.,'church bell, far off',2600,.95)):
    q=tj[k]; z=ty[int(q['at']*SR):int((q['at']+q['len'])*SR)]; z=sg.sosfilt(sg.butter(2,hz,'lp',fs=SR,output='sos'),z,axis=0)*g; f=int(.2*SR); z[-f:]*=np.linspace(1,0,f)[:,None]
    o.append(dict(id=id,who='S',beat=b,at=round(len(v)/SR,4),len=round(len(z)/SR,3),anchor=q['anchor'],words=[[w,0.]])); v=np.concatenate([v,z,np.zeros((int(.35*SR),2))])
S['clips']=o+S['clips']; sf.write(OUT+'/voices.wav',v,SR)
S['voiced']=True; S['chords']=['NC']*2+['Am','Dm','Am','E']*14+['Am','C','Dm','F','Am','F','C','Dm','Am','F','C','E','Am','F','G','Am','F','F','Dm','C','Dm','Am','Am','Am']+['Am']*7; S['rests']={'drums':[[69,72],[79,89]],'guitar':[[71,72],[80,89]]}; S['hits']=[79]; S['bandFrom']=6; S['ease']=[6,9]; S['drumsFrom']=8; S['sections']=[[0,'Rain and thunder',''],[2,'12-string solo',''],[10,'Juliet',''],[22,'Guitar solo',''],[26,'Romeo',''],[38,'Second solo',''],[42,'Romeo: Hark',''],[50,'12-string again',''],[55,'Latin choir',''],[58,'Romeo: the truce',''],[72,'O lux beatissima',''],[79,'Juliet, alone','']]; sys.path.insert(0,'/home/claude/amenti-readings/rhyme-studio/song-two'); from pics import PICS; S['pics']=PICS; S['fadeOut']=348; S['picbase']='https://amenti-media.ingram-ian.workers.dev/m/romeo-and-juliet/site/art/'; S['room']=1; S['roomset']='some'; S['rev']=time.strftime('%Y%m%d%H%M%S'); json.dump(S,open(OUT+'/song.json','w'),ensure_ascii=False)
