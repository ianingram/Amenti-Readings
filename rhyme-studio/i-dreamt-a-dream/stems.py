# fake book stems for the I.4 dream song: the three parts built from the song's own takes, joined as the play now plays them
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/fb/tools'); import words as W
g={'__name__':'ds'}; exec(open('/tmp/ab/ds.py').read(),g)
D=g['D']; SR=g['SR']; BAR=g['BAR']; BEAT=g['BEAT']; db=g['db']
LN=json.load(open('/home/claude/Amenti-Readings/tools/sampler/rj-i4-dreamsong.json'))['lines']
TXT={n:LN[2*(n-1)][3].rstrip(' —;,').strip() for n in range(1,17)}
parts=[('A',g['A_plan'],g['A_lines'],g['A_END'],True,0.0),('B',g['B_plan'],g['B_lines'],g['B_END'],False,15*BAR),('C',g['C_plan'],g['C_lines'],g['C_END'],False,27*BAR)]
VOC_DB=-17.0
tot=27*BAR+len(g['C_plan'])*BAR+4
band=np.zeros((int(tot*SR),2),np.float32); items=[]
for name,plan,lines,end,setup,off in parts:
    b,voc,vst,_=g['build'](plan,lines,end,setup)
    bs=D.place_hall(b); act=np.abs(voc)>1e-4
    gv=10**((VOC_DB-db(voc[act]))/20); gb=10**((VOC_DB-8.5-db(bs[:len(b)].mean(1)))/20)
    bs=bs*gb
    keep={'A':15*BAR+.45,'B':12*BAR+.3,'C':len(bs)/SR}[name]; bs=bs[:int(keep*SR)].copy()
    f=int((.45 if name=='A' else .6)*SR) if name!='C' else int(2*SR); bs[-f:]*=np.linspace(1,0,f)[:,None]
    i=int(off*SR); n=min(len(bs),len(band)-i); band[i:i+n]+=bs[:n]
    # which line each voice item is
    lab=[]
    if setup: lab=[]
    for (bar,kind,nn) in lines:
        if kind=='L': lab.append(('L',TXT[nn]))
        else: lab+= [('B',{'and':'and so did I!','that':'that dreamers lie!'}[kind])]*2
    if setup: lab+=[('L','Ready, lads? The guests are coming in.')]+[('D','Uno, due, tre, quattro!')]*4
    assert len(lab)==len(vst),(name,len(lab),len(vst))
    for (t,y),(who,txt) in zip(vst,lab): items.append(dict(t=t+off,y=y*gv,who=who,txt=txt))
pk=np.abs(band).max(); sc=.8/pk; band*=sc
sf.write('/home/claude/fb/dream/band.wav',band,SR)
# group: the two band voices of a call-back into one clip; the four counted words into one clip
grp=[]
for it in sorted(items,key=lambda x:x['t']):
    if grp and it['who'] in('B','D') and grp[-1]['who']==it['who'] and it['txt']==grp[-1]['txt'] and it['t']-grp[-1]['parts'][-1]['t']<2.5:
        grp[-1]['parts'].append(it); continue
    grp.append(dict(who=it['who'],txt=it['txt'],parts=[it]))
clips=[]; out=[]; pos=0.
for k,gp in enumerate(grp):
    t0=min(p['t'] for p in gp['parts']); L=max(p['t']+len(p['y'])/SR for p in gp['parts'])-t0
    y=np.zeros((int(L*SR)+10,2),np.float32)
    for p in gp['parts']:
        i=int((p['t']-t0)*SR); y[i:i+len(p['y'])]+=p['y']
    y*=sc; a=np.abs(y).max(1); on=np.where(a>a.max()*.01)[0]; y=y[:on[-1]+int(.3*SR)]
    sf.write('/tmp/_d.wav',y,SR)
    if gp['who']=='D': ws=[(w,p['t']-t0+.03) for w,p in zip(gp['txt'].split(),gp['parts'])]
    else: ws=W.starts('/tmp/_d.wav',gp['txt'])
    an=ws[0][1]
    clips.append(dict(id='dr-%d'%k,who=gp['who'],beat=round((t0+an)/BEAT,3),at=round(pos,4),len=round(len(y)/SR,3),anchor=round(an,3),words=[[w,round((t-an)/BEAT,3)] for w,t in ws]))
    out+=[y,np.zeros((int(.35*SR),2),np.float32)]; pos+=len(y)/SR+.35
sf.write('/home/claude/fb/dream/voices.wav',np.concatenate(out),SR); json.dump(clips,open('/home/claude/fb/dream/clips.json','w'),indent=1)
for c in clips: print(c['who'],c['beat'],' '.join(w for w,_ in c['words']))
print('bars', round(len(band)/SR/BAR,1))
