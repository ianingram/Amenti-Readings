# "Check the fake book": puts Ian's placements into the song and mixes the mp3, without rebuilding anything.
# python3 bake.py SONG_DIR WAV_DIR placement.json OUT.mp3      WAV_DIR has band.wav, voices.wav, tray.wav (or the page's mp3s)
# Prints what still has to be recorded. After it: publish song.json, and write the database document back as {rev, off, words left}.
import sys, json, time, os, subprocess, numpy as np, scipy.signal as sg
SR=44100
def load(n):
    f=next(p for p in (WAV+'/%s.wav'%n,WAV+'/%s.mp3'%n,D_+'/%s.mp3'%n) if os.path.exists(p))
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def merge(S,P):
    """the page's rebuild(), as data: cuts and copies become clips of their own, moves and levels are written in"""
    BT=60/S['bpm']; out=[]; todo=[]; pos,cuts,vol,off,words=[P.get(k) or {} for k in ('pos','cuts','vol','off','words')]; n=0
    for c in S['clips']+[dict(c,id=i) for i,c in (P.get('copies') or {}).items()]:
        cu={int(j):v for j,v in (cuts.get(c['id']) or {}).items() if v}; st=[0]+sorted(cu)
        for k,j in enumerate(st):
            last=k+1==len(st); e=len(c['words']) if last else st[k+1]; s0=cu[j] if k else 0; s1=c['len'] if last else cu[e]; ref=c['words'][j][1] if k else 0
            i=c['id'] if not k else '%s~%d'%(c['id'],j); q=dict(id=i,who=c['who'],beat=round(pos.get(i,c['beat']+ref),4),at=round(c['at']+s0,4),len=round(s1-s0,4),anchor=round(c['anchor']+ref*BT-s0,4),words=[[w,round(t-ref,3)] for w,t in c['words'][j:e]])
            if c.get('src','voices')!='voices': q['src']=c['src']
            g=c.get('g',0)+vol.get(i,0)
            if g: q['g']=round(g,2)
            if c.get('silent'): q['silent']=True
            if words.get(i) or c.get('silent'): todo.append((i,c['who'],q['beat'],words.get(i) or ' '.join(w for w,_ in q['words'])))
            if i.startswith('copy-'): q['copied']=c.get('of')
            out.append(q)
    return out,todo,[i for i in off if off[i]]
def lp5(x): return sg.sosfilt(sg.butter(1,5,'low',fs=SR,output='sos'),x)
def mix(S,off,out):
    BT=60/S['bpm']; band=load('band'); src={}; vv=np.zeros_like(band); ss=np.zeros_like(band)
    for c in S['clips']:
        if c.get('silent') or c['id'] in off: continue
        s=c.get('src','voices'); src.setdefault(s,None)
        if src[s] is None: src[s]=load(s)
        z=src[s][int(c['at']*SR):int((c['at']+c['len'])*SR)].copy(); z[:260]*=np.linspace(0,1,260)[:,None]; z[-880:]*=np.linspace(1,0,880)[:,None]; z*=10**(c.get('g',0)/20)
        i=int(round((c['beat']*BT-c['anchor'])*SR)); z=z[max(0,-i):]; i=max(0,i); b=ss if c['who']=='S' else vv; n=min(len(z),len(b)-i); b[i:i+n]+=z[:max(0,n)]
    en=np.sqrt(np.maximum(lp5(vv.mean(1)**2),0)); du=(1-.25*np.minimum(1,en/(.5*np.percentile(en,95)+1e-9)))[:,None]      # his voice leans the band back a little
    M=band*du*10**(1/20)+vv+ss; f=2*SR; M[-f:]*=np.linspace(1,0,f)[:,None]; M*=.9/np.abs(M).max()
    raw=lambda a,extra: subprocess.run(['ffmpeg','-v','info','-nostats','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-']+a+extra,input=M.astype(np.float32).tobytes(),capture_output=True)
    I=float([l for l in raw(['-af','ebur128'],['-f','null','-']).stderr.decode().splitlines() if l.strip().startswith('I:')][-1].split()[1])
    raw(['-af','volume=%.2fdB,alimiter=limit=0.89:level=false'%(-14.5-I)],['-b:a','192k',out]).check_returncode(); return M
if __name__=='__main__':
    D_,WAV,pf,out=sys.argv[1:5]; S=json.load(open(D_+'/song.json')); P=json.load(open(pf)); S['clips'],todo,off=merge(S,P)
    for b,c in (P.get('chords') or {}).items(): S['chords'][int(b)]=c
    M=mix(S,off,out)
    if any(P.get(k) for k in ('pos','cuts','copies','vol','chords')): S['rev']=time.strftime('%Y%m%d%H%M%S')
    json.dump(S,open(D_+'/song.json','w'),ensure_ascii=False); print('rev',S['rev'],'clips',len(S['clips']),'off',off); print('TO RECORD',todo)
    for i,n in (P.get('notes') or {}).items():
        if n: print('NOTE',i,n)
