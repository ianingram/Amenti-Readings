# fake book stems: "It was the roar of the crowd" (the yard band, end of R&J I.1)
import sys, json, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, '/tmp/band'); import band as B
SR=B.SR; BEAT=B.BEAT; BAR=B.BAR; lp,hp=B.lp,B.hp
def rmsdb(x): return 20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
SEQ=['P','R','V','R2','T']; NB=2+8+8+8+2; L=NB*BAR+3
st=B.score(SEQ,0.0,0.0,L,rng_seed=1600)
dry=B.mixdown(st,{'mel':.9,'pad':2.4,'harp':.55,'bass':1.35,'drum':1.15})
band=B.place(dry,seed=11)[:int(L*SR)]
band=band/10**(rmsdb(band.mean(1)[int(BAR*SR):int((NB-2)*BAR*SR)])/20)*10**(-24/20)
sf.write('band.wav',band.astype(np.float32),SR)
def splace(y,db):
    y=hp(lp(y,7000),140); y=y/(10**(rmsdb(y)/20))*10**(db/20)
    o=np.zeros((len(y)+int(1.0*SR),2),np.float32); o[:len(y)]+=y[:,None]*.8
    for d,gg,pan in ((.019,.3,-.5),(.033,.26,.6),(.052,.2,-.2),(.077,.15,.4)):
        i=int(d*SR); z=lp(y,4500)*gg; o[i:i+len(y),0]+=z*(1-pan)/2*1.4; o[i:i+len(y),1]+=z*(1+pan)/2*1.4
    for ch,sd in ((0,51),(1,58)):
        r_=np.random.default_rng(sd); n=int(1.3*SR); tt=np.arange(n)/SR
        ir=lp(r_.standard_normal(n)*np.exp(-6.91*tt/1.3),3500); ir/=np.sqrt(np.sum(ir**2))
        w=B.sg.fftconvolve(y,ir)[:len(o)]*.2; o[:len(w),ch]+=w
    return o
SING=json.load(open('/tmp/band/singer.json'))
out=[]; meta=[]; pos=0.
for ln in SING:
    r=ln['r']
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',ln['file'],'-af','atempo=%.4f'%(1/r),'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).copy()
    sf.write('raw%d.wav'%len(meta),y,SR)
    z=splace(y,-15.0)
    meta.append(dict(words=ln['words'],b0=ln['b0'],anchor=ln['w0']*r,at=pos,len=len(z)/SR,raw='raw%d.wav'%len(meta)))
    out.append(z); g=np.zeros((int(.35*SR),2),np.float32); out.append(g); pos+=(len(z)+len(g))/SR
sf.write('voices.wav',np.concatenate(out),SR); json.dump(meta,open('meta.json','w'),indent=1)
print('bars',NB,'len',L,'bpm',B.BPM)
