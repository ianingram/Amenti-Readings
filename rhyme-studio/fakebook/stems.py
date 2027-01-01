# Lossless stems and mix of a sketch song, rendered by its own player (OfflineAudioContext). Used for Meet Me at Zeno, 1 Jan 2027.
# Serve a copy of the song folder on :8131 (index.html with "window.__ev=c=>eval(c);" put before "let S,TRAY=[]"; the kit, tray and voices WAVs saved under their .mp3 names; no "audio" in song.json), then run this beside w/.
# The limiter delays the mix by 264 samples: trim that to line it up with the stems.
import base64,numpy as np,soundfile as sf
from playwright.sync_api import sync_playwright
SR=44100; SEC=222
JS='''async([kind,SEC])=>{let s=7;Math.random=()=>{s=(s*16807)%2147483647;return s/2147483647};
 ctx=new OfflineAudioContext(2,SEC*44100,44100);MASTER=null;ROOM=null;RN='';mute=false;nofx=false;srcs=[];bsrc=[];
 if(kind!=='mix'){const g=ctx.createGain();g.gain.value=.82;g.connect(ctx.destination);MASTER=g}
 if(kind==='band'||kind==='mix')sketch(0,0);
 if(kind==='voices'){nofx=true;voices(0,0)} if(kind==='effects'){mute=true;voices(0,0)} if(kind==='mix')voices(0,0);
 const b=await ctx.startRendering();const a=new Float32Array(b.length*2),l=b.getChannelData(0),r=b.getChannelData(1);for(let i=0;i<b.length;i++){a[2*i]=l[i];a[2*i+1]=r[i]}
 window.__o=new Uint8Array(a.buffer);return window.__o.length}'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=b.new_page(); g.on('pageerror',lambda e:print('ERR',e))
    g.goto('http://localhost:8131/?book=1'); g.wait_for_function("document.getElementById('play').textContent==='Play'",timeout=90000); g.wait_for_timeout(800)
    print(g.evaluate("c=>__ev(c)","[D.off,D.pos,D.vol,roomName(),endOf(),ctx.sampleRate,buf.voices.duration,buf.voices.sampleRate]")); R={}
    for k in('band','voices','effects','mix'):
        n=g.evaluate("([c,a])=>__ev('('+c+')')(a)",[JS,[k,SEC]]); o=b''
        for i in range(0,n,3000000): o+=base64.b64decode(g.evaluate("([i])=>{let s='';const u=__o.subarray(i,i+3000000);for(let j=0;j<u.length;j+=8192)s+=String.fromCharCode.apply(null,u.subarray(j,j+8192));return btoa(s)}",[i]))
        R[k]=np.frombuffer(o,'f4').reshape(-1,2); print(k,R[k].shape,'peak',round(float(np.abs(R[k]).max()),3))
S=R['band']+R['voices']+R['effects']; end=np.where(np.abs(R['mix']).max(1)>1e-4)[0][-1]+SR//2; print('ends',end/SR)
m=R['mix']; print('level around the page stop',[(t,round(float(20*np.log10(np.sqrt((m[int(t*SR):int((t+1)*SR)]**2).mean())+1e-9)),1)) for t in(150,195,200,204,206,207,209,212,215)])
k=m.shape[0]; print('sum peak',np.abs(S).max(),'sum vs mix corr',np.corrcoef(S[:end].ravel(),np.roll(m,0,0)[:end].ravel())[0,1], [np.corrcoef(S[1000:end-1000,0],m[1000+d:end-1000+d,0])[0,1].round(5) for d in(264,265,0)])
for n,x in R.items(): sf.write('w/%s.wav'%n,x[:end],SR,subtype='PCM_24')
