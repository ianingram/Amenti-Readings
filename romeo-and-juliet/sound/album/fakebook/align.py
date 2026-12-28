# exact word starts by CTC forced alignment (wav2vec2, onnx); used by stems.py for every phrase
import numpy as np, json, re, onnxruntime as ort
from huggingface_hub import hf_hub_download
M='Xenova/wav2vec2-base-960h'; V=json.load(open(hf_hub_download(M,'vocab.json'))); S_=ort.InferenceSession(hf_hub_download(M,'onnx/model_quantized.onnx'),providers=['CPUExecutionProvider']); BL=V['<pad>']; SEP=V['|']
def align(y,words):
    """y at 16 kHz; returns [(start, end)] in seconds for each word"""
    y=np.r_[np.zeros(3200,np.float32),y.astype(np.float32),np.zeros(3200,np.float32)]; x=(y-y.mean())/(y.std()+1e-7)
    L=S_.run(None,{S_.get_inputs()[0].name:x[None]})[0][0]; L=L-np.log(np.exp(L-L.max(1,keepdims=True)).sum(1,keepdims=True))-L.max(1,keepdims=True)
    ids=[];own=[]
    for i,w in enumerate(words):
        if i: ids.append(SEP);own.append(-1)
        for ch in re.sub("[^A-Z']","",w.upper().replace('’',"'")): ids.append(V[ch]);own.append(i)
    st=[BL]
    for k in ids: st+=[k,BL]
    n,T=len(st),len(L); D=np.full((T,n),-1e9); P=np.zeros((T,n),int); D[0,0]=L[0,BL]; D[0,1]=L[0,st[1]]
    for t in range(1,T):
        for j in range(n):
            c=[(D[t-1,j],j)]
            if j: c.append((D[t-1,j-1],j-1))
            if j>1 and st[j]!=BL and st[j]!=st[j-2]: c.append((D[t-1,j-2],j-2))
            b=max(c); D[t,j]=b[0]+L[t,st[j]]; P[t,j]=b[1]
    j=n-1 if D[-1,n-1]>D[-1,n-2] else n-2; path=[j]
    for t in range(T-1,0,-1): j=P[t,j]; path.append(j)
    path=path[::-1]; h=len(y)/16000/T; out=[[None,None] for _ in words]
    for t,j in enumerate(path):
        if j%2 and own[j//2]>=0:
            i=own[j//2]; out[i][0]=t if out[i][0] is None else out[i][0]; out[i][1]=t+1
    return [(a*h-.2,b*h-.2) for a,b in out]
if __name__=='__main__':
    import librosa
    S=json.load(open('song.json')); Y,sr=librosa.load('voices.wav',sr=16000); B=60/104; bad=0
    for c in S['clips']:
        if c['who']=='C': continue
        z=Y[int(c['at']*sr):int((c['at']+c['len'])*sr)]; w=[x for x,_ in c['words']]; r=align(z,w)
        d=[round(c['anchor']+t*B-a,2) for (_,t),(a,_) in zip(c['words'],r)]; bad+=sum(abs(x)>.1 for x in d)
        if max(map(abs,d))>.1: print(c['id'],[(a,x) for a,x in zip(w,d)])
    print('marks off by more than 0.1 s:',bad)
    y,_=librosa.load('/home/claude/takes20/03.wav',sr=16000); print([(w,round(a,2),round(b,2)) for w,(a,b) in zip('draw my sword a triple threat'.split(),align(y[int(4.0*sr):],'draw my sword a triple threat'.split()))])
