# Song two: Juliet's recorded verse onto the sheet (30 Dec 2026, sampler song-two-1), each line where Ian placed it.
# Dry takes, natural pace, cut only at her breaths; the page adds her balcony room. Writes voices.wav and song.json's clips.
import sys, json, time, numpy as np, soundfile as sf, librosa, scipy.signal as sg
sys.path.insert(0,'/home/claude/fakebook'); from align import align
D,OUT=sys.argv[1:3]; SR=44100; S=json.load(open(OUT+'/song.json')); BT=60/S['bpm']
TK={'z1':3,'z3':10,'z4':14,'y1':D[:-1]+'2/06'}      # y1: sampler song-two-2 take 6, Ian's 'your cousin Benvolino, and meet me at dawn'
#        id   take  from   to    first word on beat   words
L=[('J-1','z1', .20,None, 16.,'Romeo, Romeo, wherefore art thou Romeo?'),
   ('J-2a','y1',.30,'your',24.,'Forswear'),
   ('J-2b','y1','your',3.46, 24.944,'your promise to your cousin Benvolino,'),
   ('J-3','y1',3.46,5.36, 28.95,'and meet me at dawn,'),
   ('J-4','y1',5.36,None, 32.,'the church of San Zeno.'),
   ('J-5','z3', .20,1.72, 36.,'My only love,'),
   ('J-6','z3',1.72,4.35, None,'sprang from my only hate.'),
   ('J-7','z3',4.50,None, 44.,'Here still I wait'),
   ('J-8','z3',None,None, 48.,'while the hour groweth late,'),
   ('J-9','z4', .18,2.32, 52.,'and the moon mounts the sky,'),
   ('J-10','z4',2.60,4.80,56.,'wherefore or therefore'),
   ('J-11','z4',4.86,None,60.,'to thee I would fly.')]
def take(k):
    y,_=librosa.load((TK[k]+'.wav' if isinstance(TK[k],str) else '%s/%02d.wav'%(D,TK[k])),sr=SR); y=sg.sosfilt(sg.butter(2,110,'hp',fs=SR,output='sos'),y.astype(float)); y=sg.sosfilt(sg.butter(2,7500,'lp',fs=SR,output='sos'),y)
    a=np.abs(y)>np.abs(y).max()*.05; return y*10**(-16.5/20)/np.sqrt(np.mean(y[a]**2))
T={k:take(k) for k in TK}
def marks(k,a,b,ws): z=librosa.resample(T[k][int(a*SR):int(b*SR)],orig_sr=SR,target_sr=16000); return [(a+x,a+y) for x,y in align(z,ws)]
# where "wait" ends and "while" begins
m=marks('z3',4.5,len(T['z3'])/SR,'Here still I wait while the hour groweth late'.split()); y=T['z3']; i=np.arange(int((m[3][0]+.12)*SR),int((m[4][0]+.02)*SR),200); cut=i[np.argmin([np.mean(y[q-300:q+300]**2) for q in i])]/SR
print('wait|while',[tuple(round(q,2) for q in p) for p in m[3:5]],round(cut,3))
yc=marks('y1',.3,3.46,'Forswear your promise to your cousin Benvolino'.split())[1][0]-.03
clips=[]; parts=[np.zeros(int(.3*SR))]; pos=.3
for id,k,a,b,beat,t in L:
    a,b=[yc if q=='your' else q for q in (a,b)]
    if id=='J-7': b=cut
    if id=='J-8': a=cut
    b=b or len(T[k])/SR; ws=t.split(); m=marks(k,a,b,ws); z=T[k][int(a*SR):int(b*SR)].copy(); e=np.flatnonzero(np.abs(z)>.006); z=z[:min(len(z),e[-1]+int(.12*SR))]; f=int(.012*SR); z[:f]*=np.linspace(0,1,f); f=int(.06*SR); z[-f:]*=np.linspace(1,0,f)
    r=np.array([np.sqrt(np.mean(z[q:q+441]**2)) for q in range(0,len(z)-441,441)]); on=np.flatnonzero(r>.05*r.max()); t0=a+on[0]*.01; m[0]=(t0,m[0][1]); end=on[-1]*.01
    if id=='J-6': beat=38.5             # half a beat after Ian's mark, so 'love' can finish
    clips.append(dict(id=id,who='J',beat=round(beat,3),at=round(pos,4),len=round(len(z)/SR,3),anchor=round(t0-a,3),words=[[w,round((x-t0)/BT,3)] for w,(x,_) in zip(ws,m)]))
    parts+=[z,np.zeros(int(.35*SR))]; pos+=(len(z)+int(.35*SR))/SR; print('%-5s %.2f-%.2f'%(id,beat,beat+(end-(t0-a))/BT),[(w,round(beat+x,2)) for w,x in clips[-1]['words']])
v=np.concatenate(parts); sf.write(OUT+'/voices.wav',np.stack([v,v],1),SR); print('peak',np.abs(v).max())
# Ian's cuts so far (30 Dec 22:19): 'Romeo, | Romeo, wherefore | art thou Romeo?'
sys.path.insert(0,'/home/claude/amenti-readings/rhyme-studio/fakebook'); from bake import merge
S['clips']=clips; S['clips']=merge(S,{'cuts':{'J-1':{'1':1.2538,'3':2.825}},'pos':{'J-1~1':18.329,'J-1~3':20.969}})[0]
S['voiced']=True; S['room']=1; S['roomset']='little'; S['rev']=time.strftime('%Y%m%d%H%M%S'); json.dump(S,open(OUT+'/song.json','w'),ensure_ascii=False)
