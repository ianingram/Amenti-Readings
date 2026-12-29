# fake book stems for "Star-crossed lover" (R&J I.5): runs the live build's song part, keeps the band and each sung line apart
import sys, json, numpy as np, soundfile as sf
src=open('/home/claude/Amenti-Readings/romeo-and-juliet/sound/ep05-party-build-v11.py').read()
head=src.split("vox = vox[:N0 + 2 * SR]")[0]
head=head.replace("vox = np.zeros((N0 + 4 * SR, 2), np.float32)",
 "vox = np.zeros((N0 + 4 * SR, 2), np.float32)\nCL=[]; _put=put\ndef put(buf,x,t):\n    if buf is vox: CL.append((t,np.array(x,np.float32),TAG[0]))\n    _put(buf,x,t)\nTAG=['']\n")
# label the calls
head=head.replace("n = v * 4 + k + 1; y = fit(","n = v * 4 + k + 1; TAG[0]='lead-%02d/%d' % (n, LEAD[n]); y = fit(")
head=head.replace("    y = dec('/tmp/hk2/warped/%s.wav' % tag.replace('/', '-'), 1)[:, 0]; pre = .06","    TAG[0]=tag; y = dec('/tmp/hk2/warped/%s.wav' % tag.replace('/', '-'), 1)[:, 0]; pre = .06")
head=head.replace("    last = int((pre","    TAG[0]='echo'; last = int((pre")
head=head.replace("def crowd_hit(t, big=False, db=VDB):","def crowd_hit(t, big=False, db=VDB):\n    TAG[0]='OH' if big else 'oh'")
sys.argv=['x','a','b','c','d']
g=dict(__name__='stems'); exec(head,g)
gsrc=src[src.index("grng = np.random.default_rng(1222)"):]
gsrc=gsrc[:gsrc.index("G0 = int(80 * BAR * SR)")]
exec(gsrc,g)
band=g['band']; SR=g['SR']; BAR=g['BAR']; g2=g['g2']
G0=int(80*BAR*SR); out=np.zeros((max(len(band),G0+len(g2)),2),np.float32); out[:len(band)]+=band; out[G0:G0+len(g2)]+=g2
pk=np.abs(out).max(); sc=.85/max(pk,np.abs(sum(1 for _ in [0])) and pk)
np.save('scale.npy',np.array([sc]))
sf.write('band.wav',out*sc,SR)
meta=[]; parts=[]; pos=0.
for t,x,tag in g['CL']:
    a=np.abs(x).max(1); on=np.where(a>a.max()*.01)[0]; x=x[:on[-1]+int(.25*SR)]*sc
    meta.append(dict(t=t,tag=tag,at=pos,len=len(x)/SR)); parts+=[x,np.zeros((int(.35*SR),2),np.float32)]; pos+=len(x)/SR+.35
sf.write('voices.wav',np.concatenate(parts),SR)
QA=g['QA']; HK=g['HK']
for m in meta:
    tg=m['tag']; m['text']=QA[tg]['t'] if tg in QA else HK[tg]['t'] if tg in HK else {'echo':'love','oh':'Oh!','OH':'OH!'}[tg]
json.dump(dict(meta=meta,chords=[b['ch'] for b in g['P'].FORM],sections=g['P'].SECTIONS,bpm=g['P'].BPM),open('meta.json','w'),indent=1)
print(len(meta),'clips', len(out)/SR,'s')
