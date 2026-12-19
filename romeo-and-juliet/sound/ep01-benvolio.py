import numpy as np,subprocess,json,soundfile as sf
SR=44100; TEMPO=1.12; PITCH=2**(2.0/12)
x,sr=sf.read('/tmp/rj1n/work/v1fix.wav',dtype='float32'); assert sr==SR
spans=[(254.46,263.6),(271.77,277.87),(458.39,495.8),(504.03,548.6),(595.27,599.02),(603.36,608.58),(642.01,648.41),(656.43,659.58),(663.06,666.79),(674.61,678.7),(684.84,687.37),(689.42,690.93),(695.55,703.44),(759.27,763.34),(766.71,770.0),(809.35,817.81),(826.56,829.92),(833.35,839.49),(851.79,854.99),(859.94,863.74),(897.13,901.14),(929.59,933.26),(938.29,944.2),(982.5,994.25)]
def rb(seg):
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'rubberband=tempo={TEMPO}:pitch={PITCH:.5f}:formant=preserved:transients=crisp','-f','f32le','-ar',str(SR),'-ac','2','-'],input=seg.astype(np.float32).tobytes(),capture_output=True)
    return np.frombuffer(p.stdout,np.float32).reshape(-1,2).copy()
out=[];prev=0;tmap=[(0.0,0.0)];t_new=0.0
for a,b in spans:
    i0,i1=int(a*SR),min(int(b*SR),len(x))
    out.append(x[prev:i0]); t_new+= (i0-prev)/SR; tmap.append((a,t_new))
    y=rb(x[i0:i1]); f=int(.03*SR)
    # crossfade the edges with the unprocessed neighbours
    if out and len(out[-1])>f: y[:f]=y[:f]*np.linspace(0,1,f)[:,None]+out[-1][-f:]*np.linspace(1,0,f)[:,None]; out[-1]=out[-1][:-f]; t_new-=f/SR
    out.append(y); t_new+=len(y)/SR; prev=i1; tmap.append((b,t_new))
out.append(x[prev:]); t_new+=(len(x)-prev)/SR; tmap.append((len(x)/SR,t_new))
v=np.concatenate(out); sf.write('/tmp/rj1n/work/v1b.wav',v,SR,subtype='PCM_16')
json.dump(tmap,open('/tmp/rj1n/work/tmap.json','w'))
print('old',len(x)/SR,'new',len(v)/SR)
