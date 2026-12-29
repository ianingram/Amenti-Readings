# python3 check.py SONG_DIR MP3 "((beat from, beat to), ...)" : what a listener can make out in those stretches of the finished mp3
import sys,json,librosa
from faster_whisper import WhisperModel
b=60/json.load(open(sys.argv[1]+'/song.json'))['bpm']*16000; y=librosa.load(sys.argv[2],sr=16000)[0]; W=WhisperModel('small.en',compute_type='int8',local_files_only=True)
for a,z in eval(sys.argv[3]): print('%6.1f'%a,' '.join(s.text for s in W.transcribe(y[int(a*b):int(z*b)])[0]))
