# R&J III.1 · 29 Dec 2026 · lightning on Tybalt struck (Ian: "a lightning strobe should accompany the thunder as Tybalt is
#   thunder struck by Romeo's blade"): art/ep12-r-falls-1.jpg with a slow push and a strobe at 2.15 s (the strike, 563.5 s
#   in v6) and a faint one at 4.6 s. usage: ep12-falls-flash.py <still.jpg> <out.mp4>
import numpy as np,subprocess,sys
from PIL import Image
SRC,OUT=sys.argv[1:3]
im=Image.open(SRC).convert('RGB'); W,H=im.size
FPS=24; DUR=9.0; n=int(FPS*DUR)
yy,xx=np.mgrid[0:H,0:W]
wt=((0.6+0.4*(1-yy/H))*(0.75+0.25*np.exp(-((xx-W*.7)/(W*.6))**2)))[...,None].astype(np.float32)
col=np.array([0.88,0.93,1.0],np.float32)
def flash(t):
    v=0
    for t0,a,d in ((2.15,1.0,.07),(2.30,.55,.05),(2.42,.8,.06),(2.6,.25,.25),(4.6,.22,.08),(4.75,.12,.15)):
        if t>=t0: v+=a*np.exp(-(t-t0)/d)
    return min(v,1.0)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','tpad=stop_mode=clone:stop_duration=4,format=yuv420p','-c:v','libx264','-crf','20','-preset','medium','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(n):
    t=i/FPS; z=1+0.035*t/DUR
    w2,h2=W/z,H/z; x0,y0=(W-w2)*.55,(H-h2)*.45
    fr=np.asarray(im.resize((W,H),Image.LANCZOS,box=(x0,y0,x0+w2,y0+h2))).astype(np.float32)/255
    f=flash(t)
    if f>0.003:
        g=f*wt
        lum=fr.mean(2,keepdims=True)
        lit=(lum*0.35+fr*0.65)*col               # cold white light, colour drained a little
        fr=fr*(1-g)+np.clip(lit*(1+4.5*g)+0.2*g,0,1)*g
    p.stdin.write((np.clip(fr,0,1)*255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
