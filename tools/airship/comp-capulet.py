import sys; sys.path.insert(0,'/home/claude/airship'); sys.path.insert(0,'/tmp/af')
import flypath, math
def size(t): return 190*(1-.45*flypath.sm((t-2)/9))
def path(T,fps=24):
    x,y=250.,150.; P=[]
    for i in range(int(T*fps)+1):
        t=i/fps; P.append((x,y)); k=size(t)/190; x+=36*max(.3,math.cos(math.radians(flypath.yaw(t))))*k/fps; y-=(1.0+3*flypath.sm((t-3)/5))/fps
    return P
flypath.size=size; flypath.path=path; sys.argv=['comp','/tmp/af/hf.mp4','/tmp/af/fr3','/tmp/af/hfship.mp4']+sys.argv[1:]
src=open('/home/claude/airship/comp.py').read()
a="def put(fr,f):"; src=src.replace(a,"def put(fr,f):\n    o0=fr.copy(); o=put_(fr,f); g=np.asarray(Image.fromarray(o0[:420,:330]).convert('L').filter(ImageFilter.GaussianBlur(1.2))).astype(float); m=np.clip((66-g)/16,0,1)[...,None]; o=o.astype(float); o[:420,:330]=o[:420,:330]*(1-m)+o0[:420,:330]*m; return o.astype('uint8')\ndef put_(fr,f):")
exec(src)
