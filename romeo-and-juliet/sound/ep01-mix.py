import sys; sys.path.insert(0,'/tmp/rj1n/work')
from ep01_market_bed import *
v1=dec('/tmp/rj1n/work/v1fix.wav',ch=2)
INS=[(112.60,9.0),(146.77,3.0)]
parts=[];prev=0
for at,gap in INS:
    a=int(at*SR); seg=v1[prev:a].copy(); f=int(.04*SR); seg[-f:]*=np.linspace(1,0,f)[:,None]
    parts+= [seg,np.zeros((int(gap*SR),2),np.float32)]; prev=a
tail=v1[prev:].copy(); f=int(.04*SR); tail[:f]*=np.linspace(0,1,f)[:,None]; parts.append(tail)
v=np.concatenate(parts); N=len(v)
sh=sum(g for _,g in INS)
T0,T1,TF=64.66,355.83+sh,6.0
sec=T1+TF-T0+1
tex=texture(sec); bir=birds(sec)
sp=bp(v.mean(1),300,3400); w=int(.05*SR); m=len(sp)//w
envdb=20*np.log10(np.sqrt((sp[:m*w]**2).reshape(m,w).mean(1))+1e-9)
thr=np.percentile(envdb[int(T0*20):int(T1*20)],40)
duck=(envdb>thr).astype(float); k=12; c=np.cumsum(np.r_[0,duck]); duck=(c[k:]-c[:-k])/k; duck=np.r_[duck,np.zeros(m-len(duck))]
duckS=np.interp(np.arange(N)/SR,np.arange(m)*0.05,duck)
a=int(T0*SR); L=len(tex); seg=slice(a,a+L)
bed=tex*10**((-30.5-6*duckS[seg])/20)+bir*10**((-51.0-3*duckS[seg])/20)
t=np.arange(L)/SR; bed*=np.clip(t/3,0,1)*np.clip((T1+TF-T0-t)/TF,0,1)
for at,seed in ((81.4,3),(179.6+sh,11)):
    lg=group_laugh(seed); lg=lg/(rms(lg)+1e-9)*10**(-38/20); s=int((at-T0)*SR); bed[s:s+len(lg)]+=lg[:L-s]
out=v.copy(); d=int(0.011*SR); out[seg,0]+=bed; out[seg,1]+=np.r_[np.zeros(d),bed[:-d]]
print('peak',np.max(np.abs(out)),'len',N/SR)
out=np.clip(out,-0.99,0.99)
out.astype(np.float32).tofile('/tmp/rj1n/work/v6.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/rj1n/work/v6.f32','-b:a','128k','/tmp/rj1n/work/scene-ep01-v6.mp3'],check=True)
