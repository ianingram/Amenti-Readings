# the far-off flybys (2 Jan 2027): ship small, painting still with a slow push in. usage: flyby4.py NAME|all [frame]
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw
C='/tmp/cand/all/'; FR='/tmp/cand/fr4/'; O='/tmp/cand/out/'; os.makedirs(O,exist_ok=True); w,h=1456,816
sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
# painting, output, seconds, length, x0,x1,y0,y1, end scale, haze colour, haze from,to, push centre
J={'dusk':('ep13-b-stars-2','ep13-b-stars-2-ship',12.5,205,305,860,346,292,.66,(52,64,70),.06,.28,(700,400)),
 'fire':('ep24-fe-free-1','ep24-fe-free-1-ship',10.5,200,992,1330,294,266,.70,(44,58,58),.08,.28,(800,420)),
 'sea':('sky-sea-stars-1','sky-sea-stars-1-ship',11.5,235,330,820,176,136,.66,(40,48,96),.08,.30,(740,400)),
 'roof':('ep07-roof-latte-free-1','ep07-roof-latte-free-1-ship',10.5,205,585,842,98,62,.68,(232,156,116),.26,.44,(700,360))}
def soft(m,r=1): return cv2.GaussianBlur(np.clip(m,0,1).astype('float32'),(0,0),r)
def front(n,A):
    if n=='dusk':
        z=Image.new('L',(w,h),0); ImageDraw.Draw(z).polygon([(271,264),(281,264),(288,318),(306,336),(304,400),(316,405),(312,620),(234,620),(232,405),(245,400),(245,336),(262,318)],fill=255); return soft(np.asarray(z)/255.)
    m=np.zeros((h,w))
    if n=='roof':
        g=cv2.GaussianBlur(A.mean(2).astype('float32'),(0,0),1)
        for x0,y0,x1,y1,t in ((450,125,585,445,120),(925,78,1065,260,150),(1415,80,1456,500,120)): m[y0:y1,x0:x1]=((t-g)/25)[y0:y1,x0:x1]
    return soft(m)
def run(n,only=None):
    p,o,T,L,x0,x1,y0,y1,es,hz,h0,h1,pc=J[n]; A=np.asarray(Image.open(C+p+'.jpg').convert('RGB')).astype('float32'); F=front(n,A)[...,None]
    S=[]
    for q in range(29):
        z=np.asarray(Image.open(f'{FR}{n}/{q:02d}.png')).astype('float32'); z[...,:3]*=z[...,3:]/255; S.append(z)
    gr=np.clip((A-cv2.GaussianBlur(A,(0,0),3))*.35,-4,4); N=int(T*24); out=f'{O}{o}.mp4'
    e=None if only is not None else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-crf','22','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart','-an',out],stdin=subprocess.PIPE)
    for f in range(N):
        if only is not None and f!=only: continue
        u=f/(N-1); t=f/24; yq=28*sm((u-.25)/.85); a=int(yq); b=min(28,a+1); z=S[a]*(1-yq+a)+S[b]*(yq-a)
        k=L*(1-(1-es)*sm(u*.9+.05))/514; z=cv2.GaussianBlur(z,(0,0),max(.3,.42/k))
        x=x0+(x1-x0)*(1.12*u-.12*u*u); y=y0+(y1-y0)*(u*.6+.4*u*u)+.7*np.sin(t*.9)
        M=np.float32([[k,0,x-320*k],[0,k,y-180*k]]); s=cv2.warpAffine(z,M,(w,h),flags=cv2.INTER_LINEAR,borderValue=0)
        al=s[...,3:]/255*.98; hh=h0+(h1-h0)*u; ship=s[...,:3]*.98*(1-hh)+np.array(hz)*hh*al
        R=A*(1-al)+ship+gr*al; lum=np.clip(s[...,:3].max(2)-140,0,115)/115; R=R+cv2.GaussianBlur(s[...,:3]*lum[...,None],(0,0),3.5)*.45; R=R*(1-F)+A*F
        if n=='sea':                                                  # moonlight along her back
            q=al[...,0]; rim=cv2.GaussianBlur(np.clip(q-cv2.warpAffine(q,np.float32([[1,0,1.5],[0,1,7*k/.45]]),(w,h)),0,1),(0,0),1.1)*q; R=R+rim[...,None]*np.array([78,92,122])*(1-.3*u)
        c=1+.035*u; M=np.float32([[c,0,pc[0]*(1-c)],[0,c,pc[1]*(1-c)]]); R=np.clip(cv2.warpAffine(np.clip(R,0,255),M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,255).astype('uint8')
        if f==N//3 or only is not None: Image.fromarray(R).save(f'{O}{o}.jpg',quality=86)
        if e: e.stdin.write(R.tobytes())
    if e: e.stdin.close(); e.wait()
    print(o,N,flush=True)
if __name__=='__main__':
    for n in (J if sys.argv[1]=='all' else [sys.argv[1]]): run(n,int(sys.argv[2]) if len(sys.argv)>2 else None)
