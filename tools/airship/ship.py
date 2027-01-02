# The Amenti airship flyby: her silhouette from moon-racer/plans/airship-drum-side-view.png, painted into a night picture. Free.
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import glob
FONT=(glob.glob('/usr/share/fonts/**/LiberationSerif-Bold.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/DejaVuSerif-Bold.ttf',recursive=True))[0]
SS=8
def sprite(length,name='AMENTI STUDIOS'):
    """RGBA sprite, bow to the right; drawn from the plan's own outline"""
    k=length*SS/1568; X=lambda x:(x-172)*k+20*SS; Y=lambda y:(y-160)*k+20*SS
    W,H=int(1568*k)+40*SS,int(540*k)+40*SS
    top=[(172,397),(178,350),(190,320),(205,300),(260,262),(440,238),(620,234),(880,235),(1150,248),(1330,271),(1500,306),(1620,342),(1695,374),(1740,397)]
    bot=[(x,794-y) for x,y in reversed(top)]
    hull=[(X(x),Y(y)) for x,y in top+bot]
    hm=Image.new('L',(W,H),0); ImageDraw.Draw(hm).polygon(hull,fill=255)
    fm=Image.new('L',(W,H),0); d=ImageDraw.Draw(fm)
    for P in ([(185,168),(270,168),(442,238),(206,318)],[(185,625),(270,625),(442,556),(206,475)],[(178,365),(262,365),(456,390),(456,404),(262,428),(178,428)]): d.polygon([(X(x),Y(y)) for x,y in P],fill=255)
    dm=Image.new('L',(W,H),0); d=ImageDraw.Draw(dm)
    c=[(658,545),(742,594),(775,625),(803,677)]; d.polygon([(X(x),Y(y)) for x,y in c+[(1116,677),(1146,625),(1176,594),(1261,545)]],fill=255)
    yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(0,1,W)[None,:]
    v=np.clip((np.arange(H)[:,None]-Y(234))/(Y(560)-Y(234)),0,1)          # 0 back .. 1 belly
    u=np.clip((np.arange(W)[None,:]-X(172))/(X(1740)-X(172)),0,1)
    rim=np.exp(-(v/.16)**2)*(1-.55*u)                                       # moonlight on her back, stronger toward the stern (the moon is behind her, left)
    glow=np.exp(-((1-v)/.22)**2)*.55                                        # the torches from below
    base=np.array([22,27,31.]); col=base+rim[...,None]*np.array([92,98,80.])+glow[...,None]*np.array([62,34,12.])
    col=col*(1-.10*(np.abs(((u*17)%1)-.5)<.05)[...,None])                   # the envelope's ribs
    a=np.maximum(np.maximum(np.asarray(hm),np.asarray(fm)),np.asarray(dm))/255.
    fin=(np.asarray(fm)>0)&(np.asarray(hm)==0); fy=np.clip((np.arange(H)[:,None]-Y(168))/(Y(318)-Y(168)),0,1)*np.ones((1,W)); up=(fin&(np.arange(H)[:,None]<Y(397))); col[fin]=base*.95; col[up]=base*.9+(1-fy[up])[:,None]*np.array([22,24,19.])
    dr=(np.asarray(dm)>0)&(np.asarray(hm)==0); col[dr]=np.array([30,27,24.])
    im=Image.fromarray(np.dstack([np.clip(col,0,255),a*255]).astype('uint8'),'RGBA'); d=ImageDraw.Draw(im)
    for x,y,w,b in ((742,572,16,.9),(800,572,30,1),(905,572,20,.75),(990,572,34,1),(1092,572,14,.6),(1150,574,20,.85),(838,609,22,.7),(960,609,16,.9),(1048,609,26,.65)):
        d.rounded_rectangle([X(x-w),Y(y-6),X(x+w),Y(y+6)],radius=3*SS*k,fill=(int(236*b),int(164*b),int(78*b),255))
    if name:                                                                # her name in gold along the envelope, lit from below
        f=ImageFont.truetype(FONT,int(106*k)); gap=12*k; ws=[d.textlength(c,font=f) for c in name]; tw=sum(ws)+gap*(len(name)-1); x=X(850)-tw/2
        t=Image.new('L',(W,H),0); td=ImageDraw.Draw(t)
        for c,cw in zip(name,ws): td.text((x,Y(392)),c,font=f,fill=255,anchor='lm'); x+=cw+gap
        halo=t.filter(ImageFilter.GaussianBlur(14*k)); hl=Image.new('RGBA',(W,H),(190,120,40,255)); hl.putalpha(Image.fromarray((np.asarray(halo)*.35*(a>0)).astype('uint8')))
        im.alpha_composite(hl); g=Image.new('RGBA',(W,H),(226,178,92,255)); g.putalpha(t.point(lambda v:int(v*.95))); im.alpha_composite(g)
    return im.resize((W//SS,H//SS),Image.LANCZOS)
def paint(frame,sp,x,y,op=.9,tex=None):
    """composite with the painting's own grain showing through; x,y float = centre"""
    f=frame.astype(float); h,w=f.shape[:2]; s=sp.filter(ImageFilter.GaussianBlur(.55))
    ix,iy=int(np.floor(x-s.width/2)),int(np.floor(y-s.height/2)); fx,fy=x-s.width/2-ix,y-s.height/2-iy
    L=Image.new('RGBA',(s.width+2,s.height+2)); L.paste(s,(0,0)); L=L.transform(L.size,Image.AFFINE,(1,0,-fx,0,1,-fy),Image.BICUBIC); A=np.asarray(L).astype(float)
    x0,y0=max(ix,0),max(iy,0); x1,y1=min(ix+L.width,w),min(iy+L.height,h)
    if x1<=x0 or y1<=y0: return frame
    A=A[y0-iy:y1-iy,x0-ix:x1-ix]; R=f[y0:y1,x0:x1]
    bl=np.asarray(Image.fromarray(frame[y0:y1,x0:x1]).filter(ImageFilter.GaussianBlur(3))).astype(float)
    grain=np.clip((R-bl)*.35,-4,4); a=A[...,3:]/255*op; f[y0:y1,x0:x1]=R*(1-a)+(A[...,:3]+grain)*a; return np.clip(f,0,255).astype('uint8')
def clip(src,out,length,x0,vx,y0,vy,op=.96):
    w,h=1456,816; r=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(w,h),'-r','24','-i','-','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart','-an',out],stdin=subprocess.PIPE)
    sp=sprite(length); n=0
    while True:
        b=r.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        t=n/24; o.stdin.write(paint(np.frombuffer(b,np.uint8).reshape(h,w,3).copy(),sp,x0+vx*t,y0+vy*t+.8*np.sin(t*.9),op).tobytes()); n+=1
    o.stdin.close(); o.wait(); print(n,'frames')
if __name__=='__main__': clip('est.mp4','ship2.mp4',320,80,31,124,-2.2)
