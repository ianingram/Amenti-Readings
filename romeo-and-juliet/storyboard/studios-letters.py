# R&J III.1 · 29 Dec 2026 · Ian: "AMENTI STUDIOS clearly visible and legible": the Midjourney frieze (RJ-ACAD free view, take 3) with its blurred lettering painted out and AMENTI STUDIOS re-cut in Cinzel, gilded, in the frieze's perspective, the rain laid back over it. usage: python3 studios-letters.py out.png (paths inside)
import numpy as np,cv2,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src=np.array(Image.open('/tmp/a28/studios.png').convert('RGB')).astype(np.float32)
H,W=src.shape[:2]
def lower(x): return 540+(x-520)*(-0.65)
def bandh(x): return 90+(x-520)*(70-90)/(1110-520)
# 1) remove the old lettering inside the frieze band
yy,xx=np.mgrid[0:H,0:W]
lo=lower(xx); bh=bandh(xx)
inband=(yy<lo+3)&(yy>lo-bh+6)&(xx>500)&(xx<1115)
r,g,b=src[...,0],src[...,1],src[...,2]
orange=(r>b+4)&inband
m=cv2.dilate(orange.astype(np.uint8)*255,np.ones((5,5),np.uint8))
clean=cv2.inpaint(src.astype(np.uint8),m,9,cv2.INPAINT_TELEA).astype(np.float32)
# 2) the new letters, drawn flat, then put on the frieze in perspective
F=ImageFont.truetype('/tmp/a29/package/files/cinzel-latin-700-normal.woff2',200)
txt='AMENTI STUDIOS'
bb=F.getbbox(txt); tw,th=bb[2]-bb[0],bb[3]-bb[1]
pad=30; TW,TH=tw+2*pad,th+2*pad
flat=Image.new('L',(TW,TH),0); ImageDraw.Draw(flat).text((pad-bb[0],pad-bb[1]),txt,font=F,fill=255)
x0,x1=548,1085
def corners(x,frac_lo,frac_hi,lean):
    l=lower(x); h=bandh(x)
    yb=l-h*frac_lo; yt=l-h*frac_hi
    return (x-lean*(h*(frac_hi-frac_lo))*0, yb),(x+lean*h*(frac_hi-frac_lo), yt)
lean=0.18
(bl,tl)=corners(x0,.10,.80,lean); (br,tr)=corners(x1,.12,.80,lean)
# text box in its own pixels: the glyphs fill pad..TH-pad vertically
s=np.float32([[pad,pad],[pad,TH-pad],[TW-pad,TH-pad],[TW-pad,pad]])
d=np.float32([tl,bl,br,tr])
M=cv2.getPerspectiveTransform(s,d)
A=cv2.warpPerspective(np.array(flat,np.float32)/255,M,(W,H),flags=cv2.INTER_AREA)
A=cv2.GaussianBlur(A,(0,0),0.6)
# carved and gilded: lit edge (from the warm light below right) and shadowed edge
up=np.roll(np.roll(A,-2,0),-1,1); dn=np.roll(np.roll(A,2,0),1,1)
edge_dark=np.clip(A-dn,0,1); edge_lit=np.clip(A-up,0,1)
gold=np.array([214,140,62],np.float32)
lum=cv2.GaussianBlur(clean.mean(2),(0,0),12)/255; light=np.clip(0.55+lum*1.4,0.5,1.35)[...,None]
out=clean*(1-A[...,None])+ (gold*light)*A[...,None]
out=out*(1-0.65*edge_dark[...,None])
out=out+np.array([255,205,140],np.float32)*0.35*edge_lit[...,None]
# a soft dark cut around the letters so they read against the stone
halo=np.clip(cv2.GaussianBlur(A,(0,0),2.2)-A,0,1)
out=out*(1-0.35*halo[...,None])
# 3) the rain falls over the letters again
L=src.mean(2); streak=np.clip(L-cv2.GaussianBlur(L,(0,0),4)-12,0,255)
streak=streak*(inband|(A>0.02))
out=np.clip(out+streak[...,None]*np.array([0.9,0.95,1.0]),0,255)
Image.fromarray(out.astype(np.uint8)).save(sys.argv[1] if len(sys.argv)>1 else 'out.png')
