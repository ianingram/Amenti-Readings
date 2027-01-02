# lay the filmed ship into a painting's clip: grain over her, haze as she goes, a little bloom round her lamps
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0,'/tmp/af'); from ship import paint
from flypath import size, path
SRC,FRD,OUT=sys.argv[1:4]; ONLY=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
w,h=1456,816; P=path(12); cache={}
def spr(f):
    have=sorted(int(x[:4]) for x in os.listdir(FRD) if x.endswith('.png')); a=max([q for q in have if q<=f] or have[:1]); b=min([q for q in have if q>=f] or have[-1:])
    def ld(q):
        if q not in cache:
            z=np.asarray(Image.open(f'{FRD}/{q:04d}.png')).astype(float); z[...,:3]*=z[...,3:]/255; cache[q]=z
        return cache[q]
    u=0 if a==b or ONLY else (f-a)/(b-a); return ld(a)*(1-u)+ld(b)*u
def put(fr,f):
    t=f/24; z=spr(f); k=size(t)/514.; W,H=int(round(640*k)),int(round(360*k))
    ch=[np.asarray(Image.fromarray(z[...,i].astype('float32')).resize((W,H),Image.LANCZOS)) for i in range(4)]; a=np.clip(ch[3],0,255); rgb=np.dstack(ch[:3])/np.maximum(a,1)[...,None]*255
    hz=.22*min(1,max(0,(t-2.5)/8)); rgb=rgb*(1-hz)+np.array([38,46,50])*hz
    sp=Image.fromarray(np.dstack([np.clip(rgb,0,255),a]).astype('uint8'),'RGBA'); x,y=P[f]; o=paint(fr,sp,x,y,.97)
    br=np.clip(rgb.max(2)-150,0,105)/105*(a/255); gl=np.zeros((h,w,3),'float32'); x0,y0=int(x-W/2),int(y-H/2); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(w,x0+W),min(h,y0+H)
    gl[Y0:Y1,X0:X1]=(rgb*br[...,None])[Y0-y0:Y1-y0,X0-x0:X1-x0]; c=slice(0,Y1+40); gb=np.asarray(Image.fromarray(np.clip(gl[c],0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(4))).astype(float)
    o=o.astype(float); o[c]+=gb*.55; return np.clip(o,0,255).astype('uint8')
r=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
e=None if ONLY else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-an',OUT],stdin=subprocess.PIPE)
f=0
while True:
    b=r.stdout.read(w*h*3)
    if len(b)<w*h*3: break
    if ONLY is None or f in ONLY:
        o=put(np.frombuffer(b,np.uint8).reshape(h,w,3).copy(),f)
        if ONLY: Image.fromarray(o).save(f'{OUT}-{f}.png')
        else: e.stdin.write(o.tobytes())
    f+=1
if e: e.stdin.close(); e.wait()
print(f,'frames')
