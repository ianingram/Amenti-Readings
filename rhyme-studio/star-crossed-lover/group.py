import json, sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/fb/tools'); import words as W
M=json.load(open('meta.json')); meta=M['meta']; V,SR=sf.read('voices.wav',dtype='float32')
BEAT=60/M['bpm']; BAR=4*BEAT; S=M['sections']
groups=[]
for m in meta:
    if m['tag']=='echo' and groups and groups[-1]['kind']=='line': groups[-1]['parts'].append(m); continue
    if m['tag'] in('oh','OH'):
        bar=int((m['t']+.05-S['do']*BAR)//BAR)
        g=next((x for x in groups if x['kind']=='crowd' and x['bar']==bar),None)
        if g is None: g=dict(kind='crowd',bar=bar,parts=[]); groups.append(g)
        g['parts'].append(m); continue
    groups.append(dict(kind='line',parts=[m]))
clips=[]; out=[]; pos=0.
for gi,g in enumerate(groups):
    t0=min(p['t'] for p in g['parts']); t1=max(p['t']+p['len'] for p in g['parts'])
    y=np.zeros((int((t1-t0)*SR)+10,2),np.float32)
    for p in g['parts']:
        z=V[int(p['at']*SR):int((p['at']+p['len'])*SR)]; i=int((p['t']-t0)*SR); y[i:i+len(z)]+=z[:len(y)-i]
    sf.write('/tmp/_g.wav',y,SR)
    if g['kind']=='crowd':
        ws=[('OH!' if p['tag']=='OH' else 'Oh!', p['t']-t0+.03) for p in g['parts']]; who='C'
    else:
        txt=g['parts'][0]['text']; ws=W.starts('/tmp/_g.wav',txt); who='L' if g['parts'][0]['tag'].startswith('lead') else 'H'
        if who=='H':
            d=ws[0][1]-.06; ws=[(w,max(.06,t-d)) for w,t in ws]
    an=ws[0][1]
    clips.append(dict(id='sc-%d'%gi,who=who,beat=round((t0+an)/BEAT,3),at=round(pos,4),len=round(len(y)/SR,3),anchor=round(an,3),words=[[w,round((t-an)/BEAT,3)] for w,t in ws]))
    out+=[y,np.zeros((int(.35*SR),2),np.float32)]; pos+=len(y)/SR+.35
sf.write('voices.wav',np.concatenate(out),SR)
json.dump(clips,open('clips.json','w'),indent=1)
for c in clips: print(c['who'],c['beat'],' '.join(w for w,_ in c['words'])[:70])
