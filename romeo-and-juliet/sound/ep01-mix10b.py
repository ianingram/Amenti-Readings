import sys; sys.path.insert(0,'/tmp/rj1n/work')
from bed import *
v1=dec('/tmp/rj1n/work/v1d.wav',ch=2)
import json as _j
_tm=_j.load(open('/tmp/rj1n/work/tmap.json'))
M=lambda t: float(np.interp(t,[a for a,b in _tm],[b for a,b in _tm]))
M6=lambda t: (M(t-12)+12) if t>158.8 else t
INS=[(112.60,9.0),(146.77,3.0)]
parts=[];prev=0
for at,gap in INS:
    a=int(at*SR); seg=v1[prev:a].copy(); f=int(.04*SR); seg[-f:]*=np.linspace(1,0,f)[:,None]
    parts+= [seg,np.zeros((int(gap*SR),2),np.float32)]; prev=a
tail=v1[prev:].copy(); f=int(.04*SR); tail[:f]*=np.linspace(0,1,f)[:,None]; parts.append(tail)
v=np.concatenate(parts); N=len(v)
sh=sum(g for _,g in INS)
T0,T1,TF=64.66,M(355.83)+sh,6.0
sec=T1+TF-T0+1
tex=texture(sec); bir=birds(sec)
sp=bp(v.mean(1),300,3400); w=int(.05*SR); m=len(sp)//w
envdb=20*np.log10(np.sqrt((sp[:m*w]**2).reshape(m,w).mean(1))+1e-9)
thr=np.percentile(envdb[int(T0*20):int(T1*20)],40)
duck=(envdb>thr).astype(float); k=12; c=np.cumsum(np.r_[0,duck]); duck=(c[k:]-c[:-k])/k; duck=np.r_[duck,np.zeros(m-len(duck))]
duckS=np.interp(np.arange(N)/SR,np.arange(m)*0.05,duck)
a=int(T0*SR); L=len(tex); seg=slice(a,a+L)
# the crowd follows the action (Ian 19 Dec: ebb and flow with it; Tybalt was drowned)
tt=np.arange(L)/SR+T0
K=[(64.7,0),(178,0),(181.5,-5),(247,-6),(249.6,-2),(252.5,4),(264.5,5),(266.5,-6),(274,-9),(275.6,-15),(289.5,-15),(299.5,2),(312,3),(313.7,7),(320,5),(321.4,-4),(341.5,-8),(346.3,-8),(348.0,6),(362,7),(366,0),(380,0)]
Dk=[(64.7,6),(180,9),(247,9),(249.6,4),(266.5,9),(275.6,8),(290,8),(313.7,6),(321.4,11),(344,5),(380,5)]
lvl=np.interp(tt,[M6(k[0]) for k in K],[k[1] for k in K]); dep=np.interp(tt,[M6(d[0]) for d in Dk],[d[1] for d in Dk])
r2=np.random.default_rng(23); ph=r2.uniform(0,6.28,3)
lvl+=1.6*np.sin(2*np.pi*tt/7.3+ph[0])+1.1*np.sin(2*np.pi*tt/11.9+ph[1])+0.8*np.sin(2*np.pi*tt/4.1+ph[2])
k=int(1.2*SR); c=np.cumsum(np.r_[0,lvl]); lv=np.empty_like(lvl); sm=(c[k:]-c[:-k])/k; lv[:len(sm)]=sm; lv[len(sm):]=sm[-1]
bed=tex*10**((-30.5+lv-dep*duckS[seg])/20)+bir*10**((-51.0-3*duckS[seg]+np.minimum(lv,0))/20)
t=np.arange(L)/SR; bed*=np.clip(t/3,0,1)*np.clip((T1+TF-T0-t)/TF,0,1)
for at,seed in ((81.4,3),(179.6+sh,11)):
    lg=group_laugh(seed); lg=lg/(rms(lg)+1e-9)*10**(-38/20); s=int((at-T0)*SR); bed[s:s+len(lg)]+=lg[:L-s]
out=v.copy(); d=int(0.011*SR); out[seg,0]+=bed; out[seg,1]+=np.r_[np.zeros(d),bed[:-d]]
print('peak',np.max(np.abs(out)),'len',N/SR)
out=np.clip(out,-0.99,0.99)
out.astype(np.float32).tofile('/tmp/rj1n/work/v10b.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/rj1n/work/v10b.f32','-b:a','128k','/tmp/rj1n/work/scene-ep01-v10b.mp3'],check=True)
