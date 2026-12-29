# word start times for a known text in a wav: whisper word stamps, matched in order to the given words
import subprocess, numpy as np, re, difflib
from faster_whisper import WhisperModel
_m=None
def starts(f, text, a=0.0, b=None):
    global _m
    if _m is None: _m=WhisperModel('small.en',device='cpu',compute_type='int8')
    cmd=['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(b-a)] if b else [])+['-i',f,'-f','f32le','-ac','1','-ar','16000','-']
    x=np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
    segs,_=_m.transcribe(np.r_[np.zeros(4000,np.float32),x],word_timestamps=True,beam_size=5,initial_prompt=text)
    hw=[(re.sub(r"[^a-z']","",w.word.lower()),w.start-.25+a) for s in segs for w in s.words]
    want=text.split(); wn=[re.sub(r"[^a-z']","",w.lower()) for w in want]
    sm=difflib.SequenceMatcher(None,wn,[h for h,_ in hw]); t=[None]*len(want)
    for i,j,n in sm.get_matching_blocks():
        for k in range(n): t[i+k]=max(a,hw[j+k][1])
    # fill gaps by interpolation
    known=[i for i,v in enumerate(t) if v is not None]
    for i in range(len(t)):
        if t[i] is None:
            lo=max([k for k in known if k<i],default=None); hi=min([k for k in known if k>i],default=None)
            if lo is not None and hi is not None: t[i]=t[lo]+(t[hi]-t[lo])*(i-lo)/(hi-lo)
            elif lo is not None: t[i]=t[lo]+.25*(i-lo)
            elif hi is not None: t[i]=max(a,t[hi]-.25*(hi-i))
            else: t[i]=a+.25*i
    return list(zip(want,t))
